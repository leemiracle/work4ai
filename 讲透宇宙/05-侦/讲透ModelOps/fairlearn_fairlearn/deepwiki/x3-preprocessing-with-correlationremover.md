<!-- source: DeepWiki mcp.deepwiki.com · repo fairlearn/fairlearn · extra page Preprocessing with CorrelationRemover · fetched 2026-11-28 -->

# Preprocessing with CorrelationRemover

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/user_guide/installation_and_version_guide/v0.13.0.rst](docs/user_guide/installation_and_version_guide/v0.13.0.rst)
- [fairlearn/preprocessing/_correlation_remover.py](fairlearn/preprocessing/_correlation_remover.py)
- [test/conftest.py](test/conftest.py)
- [test/unit/preprocessing/linear_dep_remover/test_sklearn_compat.py](test/unit/preprocessing/linear_dep_remover/test_sklearn_compat.py)

</details>



## Purpose and Overview

This document explains how to use the `CorrelationRemover` class, a preprocessing transformer in Fairlearn that reduces correlations between sensitive features and other features in your dataset. This preprocessing approach can be used before training a machine learning model to mitigate bias by removing linear associations between protected attributes and other features.

For information about other mitigation approaches, see the general [Fairness Mitigation Approaches](#3.2).

Sources: [fairlearn/preprocessing/_correlation_remover.py:14-85]()

## What is Correlation Remover?

`CorrelationRemover` is a scikit-learn compatible transformer that filters out correlations between sensitive features and other features in a dataset while retaining as much information as possible. It applies linear transformations to the non-sensitive features to remove their correlation with the sensitive ones.

This preprocessing technique can be an important first step in fairness mitigation, particularly when you want to ensure that your model doesn't implicitly use protected attributes through correlated proxy variables.

### Where CorrelationRemover Fits in the Fairlearn Ecosystem

```mermaid
flowchart TD
    A["Input Data (X, y, sensitive_features)"] --> B["Preprocessing"]
    B --> C["CorrelationRemover"]
    C --> D["Transformed Data (X')"]
    D --> E["Model Training"]
    E --> F["Fairness Assessment"]
    F --> G["Additional Mitigation"]
    G --> E
    
    style A fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
```

Sources: [fairlearn/preprocessing/_correlation_remover.py:14-85]()

## How CorrelationRemover Works

The `CorrelationRemover` uses linear regression to find and remove correlations between sensitive features and other features in your dataset. The process works as follows:

```mermaid
flowchart LR
    A["Input Dataset"] --> B["Split Features"]
    B --> C["Sensitive Features"]
    B --> D["Non-sensitive Features"]
    C --> E["Center Sensitive Features"]
    E --> F["Least Squares Regression"]
    D --> F
    F --> G["Compute Residuals"]
    G --> H["Alpha Blending"]
    H --> I["Transformed Features"]
    
    style A fill:#f9f9f9,stroke:#333
    style I fill:#f9f9f9,stroke:#333
```

1. **Split Features**: The dataset is split into sensitive and non-sensitive features
2. **Center Sensitive Features**: Sensitive features are centered by subtracting their means
3. **Least Squares Regression**: For each non-sensitive feature, calculate optimal weights that predict it from the sensitive features
4. **Compute Residuals**: Subtract the sensitive feature projections from the non-sensitive features
5. **Alpha Blending**: Apply the alpha parameter to control how much correlation is removed

Sources: [fairlearn/preprocessing/_correlation_remover.py:92-95](), [fairlearn/preprocessing/_correlation_remover.py:126-151]()

## Mathematical Background

The correlation removal process can be described mathematically. Assuming we have:

- Original dataset **X**
- Sensitive features **S**
- Non-sensitive features **Z**

The goal is to remove correlations between **S** and **Z**.

For each non-sensitive feature **z_j**, we compute optimal weights **w_j*** that minimize:

```
min_w || z_j - (S - 1_n × s̄ᵀ) w ||²
```

Where **s̄** is the mean of the sensitive features and **1_n** is an all-ones vector.

The transformed non-sensitive features **Z*** are computed as:

```
Z* = Z - (S - 1_n × s̄ᵀ) W*
```

The final transformation applies the alpha parameter for control:

```
X_transformed = α × X_filtered + (1-α) × X_original
```

Sources: [fairlearn/preprocessing/_correlation_remover.py:34-77]()

## Usage Examples

### Basic Usage with NumPy Arrays

```python
from fairlearn.preprocessing import CorrelationRemover
import numpy as np

# Example data with 3 features, first column is sensitive
X = np.array([
    [0, 1, 2],
    [1, 2, 3],
    [0, 1, 3],
    [1, 3, 4]
])

# Create and fit the transformer
transformer = CorrelationRemover(sensitive_feature_ids=[0])
transformer.fit(X)

# Transform the data
X_transformed = transformer.fit_transform(X)
```

### Usage with Pandas DataFrames

```python
from fairlearn.preprocessing import CorrelationRemover
import pandas as pd

# Example data with sensitive feature 'gender'
data = {
    'gender': [0, 1, 0, 1],
    'income': [50000, 60000, 45000, 70000],
    'education': [12, 16, 10, 17]
}
X = pd.DataFrame(data)

# Remove correlation with the 'gender' column
transformer = CorrelationRemover(sensitive_feature_ids=['gender'])
X_transformed = transformer.fit_transform(X)
```

### Controlling Correlation Removal with Alpha

```python
# Complete correlation removal (default)
remover_full = CorrelationRemover(sensitive_feature_ids=[0], alpha=1.0)

# Partial correlation removal (50%)
remover_partial = CorrelationRemover(sensitive_feature_ids=[0], alpha=0.5)

# No correlation removal
remover_none = CorrelationRemover(sensitive_feature_ids=[0], alpha=0.0)
```

Sources: [test/unit/preprocessing/linear_dep_remover/test_sklearn_compat.py:25-43](), [test/unit/preprocessing/linear_dep_remover/test_sklearn_compat.py:46-53](), [test/unit/preprocessing/linear_dep_remover/test_sklearn_compat.py:56-68]()

## API Details

### CorrelationRemover

```mermaid
classDiagram
    class CorrelationRemover {
        +sensitive_feature_ids: Iterable
        +alpha: float
        +fit(X, y=None)
        +transform(X)
        -_split_X(X)
        -_create_lookup(X)
        -_check_sensitive_features_in_X(X)
    }
    class BaseEstimator {
        +get_params()
        +set_params()
    }
    class TransformerMixin {
        +fit_transform(X, y=None)
    }
    BaseEstimator <|-- CorrelationRemover
    TransformerMixin <|-- CorrelationRemover
```

### Constructor Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `sensitive_feature_ids` | list | List of columns to filter out correlation with. Can be integers (for numpy arrays) or strings (for pandas DataFrames). |
| `alpha` | float | Parameter to control how much to filter. 1.0 (default) means filter out all correlation, 0.0 means don't apply any filtering. |

### Methods

| Method | Description |
|--------|-------------|
| `fit(X, y=None)` | Learns the projection required to make the dataset uncorrelated with sensitive columns. |
| `transform(X)` | Transforms X by applying the correlation remover. |
| `fit_transform(X, y=None)` | Convenience method that performs fit followed by transform. |

Sources: [fairlearn/preprocessing/_correlation_remover.py:87-90](), [fairlearn/preprocessing/_correlation_remover.py:110-135](), [fairlearn/preprocessing/_correlation_remover.py:137-153]()

## Implementation Details

### Data Format Support

The `CorrelationRemover` supports:

- NumPy arrays
- Pandas DataFrames
- Other DataFrame-like objects (Polars, PyArrow) through Narwhals library

The implementation determines the feature format using the Narwhals library, which allows for working with different types of dataframes in a consistent way.

Sources: [fairlearn/preprocessing/_correlation_remover.py:98-108](), [docs/user_guide/installation_and_version_guide/v0.13.0.rst:15]()

### Error Handling

The `CorrelationRemover` performs validation to ensure:

- The provided sensitive feature IDs exist in the input data
- The number of features is consistent between fit and transform calls

When errors are detected, descriptive error messages are provided to guide troubleshooting.

Sources: [fairlearn/preprocessing/_correlation_remover.py:155-171](), [test/unit/preprocessing/linear_dep_remover/test_sklearn_compat.py:86-129]()

## Limitations and Considerations

### Statistical Limitations

It's important to understand that removing linear correlation does not necessarily remove all statistical dependence between variables. `CorrelationRemover` only addresses linear relationships between features and may not capture complex non-linear relationships.

The implementation notes specify that this approach is most appropriate as a preprocessing step for (generalized) linear models, where linear relationships between features are most relevant.

### Performance Considerations

The correlation removal process involves solving a least squares regression problem for each non-sensitive feature. For datasets with a large number of features, this can be computationally intensive. The implementation uses NumPy's `lstsq` function which provides efficient computation.

Sources: [fairlearn/preprocessing/_correlation_remover.py:79-81](), [fairlearn/preprocessing/_correlation_remover.py:132]()

## Related Components

For more comprehensive fairness mitigation, consider combining `CorrelationRemover` with other techniques:

- [Reductions Approach](#3.2.1) - For in-processing mitigation
- [Postprocessing with ThresholdOptimizer](#3.2.2) - For post-processing approaches
- [Adversarial Approach](#3.2.3) - For more complex in-processing mitigation

Sources: [fairlearn/preprocessing/_correlation_remover.py:14-85]()

---

