<!-- source: DeepWiki mcp.deepwiki.com · repo scikit-learn/scikit-learn · page 3 Data Processing & Feature Engineering · fetched 2026-11-19 -->

# Data Processing & Feature Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/modules/preprocessing.rst](doc/modules/preprocessing.rst)
- [doc/whats_new/v0.24.rst](doc/whats_new/v0.24.rst)
- [doc/whats_new/v1.0.rst](doc/whats_new/v1.0.rst)
- [sklearn/preprocessing/_data.py](sklearn/preprocessing/_data.py)
- [sklearn/preprocessing/_encoders.py](sklearn/preprocessing/_encoders.py)
- [sklearn/preprocessing/tests/test_data.py](sklearn/preprocessing/tests/test_data.py)
- [sklearn/preprocessing/tests/test_encoders.py](sklearn/preprocessing/tests/test_encoders.py)
- [sklearn/utils/extmath.py](sklearn/utils/extmath.py)
- [sklearn/utils/fixes.py](sklearn/utils/fixes.py)
- [sklearn/utils/tests/test_extmath.py](sklearn/utils/tests/test_extmath.py)
- [sklearn/utils/tests/test_fixes.py](sklearn/utils/tests/test_fixes.py)

</details>



This page provides an overview of scikit-learn's preprocessing and feature engineering capabilities. The `sklearn.preprocessing` module provides transformers that convert raw data into representations suitable for machine learning algorithms.

## Overview

The preprocessing system is organized into several subsystems:

- **Data Preprocessing & Scaling** (see page [Data Preprocessing & Scaling](#3.1)): Standardization, normalization, and scaling transformers for numerical features.
- **Categorical Feature Encoding** (see page [Categorical Feature Encoding](#3.2)): Encoders for converting categorical variables to numerical representations.
- **Kernel Approximation** (see page [Kernel Approximation](#3.3)): Non-linear feature mapping via random basis functions.
- **Pipelines & Composition** (see page [Pipelines & Composition](#3.4)): Tools for combining transformers into preprocessing workflows.
- **Feature Extraction** (see page [Feature Extraction](#3.5)): Converting text or dictionary data into numerical feature vectors.
- **Feature Selection** (see page [Feature Selection](#3.6)): Reducing dimensionality by selecting the most informative features.

All preprocessing transformers follow the standard estimator API with `fit()`, `transform()`, and `fit_transform()` methods, inheriting from `BaseEstimator` and `TransformerMixin` [sklearn/preprocessing/_data.py:12-18]().

## Architecture Overview

### Transformer Class Hierarchy

**Transformer Class Hierarchy**

```mermaid
graph TB
    BaseEstimator["BaseEstimator<br/>sklearn.base"]
    TransformerMixin["TransformerMixin<br/>sklearn.base"]
    OneToOneFeatureMixin["OneToOneFeatureMixin<br/>sklearn.base"]
    ClassNamePrefixFeaturesOutMixin["ClassNamePrefixFeaturesOutMixin<br/>sklearn.base"]
    
    subgraph "Scaling Transformers"
        StandardScaler["StandardScaler<br/>sklearn.preprocessing._data"]
        MinMaxScaler["MinMaxScaler<br/>sklearn.preprocessing._data"]
        MaxAbsScaler["MaxAbsScaler<br/>sklearn.preprocessing._data"]
        RobustScaler["RobustScaler<br/>sklearn.preprocessing._data"]
    end
    
    subgraph "Encoding Transformers"
        BaseEncoder["_BaseEncoder<br/>sklearn.preprocessing._encoders"]
        OneHotEncoder["OneHotEncoder<br/>sklearn.preprocessing._encoders"]
        OrdinalEncoder["OrdinalEncoder<br/>sklearn.preprocessing._encoders"]
    end
    
    subgraph "Mathematical Utilities"
        Binarizer["Binarizer<br/>sklearn.preprocessing._data"]
        Normalizer["Normalizer<br/>sklearn.preprocessing._data"]
    end
    
    BaseEstimator --> StandardScaler
    TransformerMixin --> StandardScaler
    OneToOneFeatureMixin --> StandardScaler
    
    BaseEstimator --> MinMaxScaler
    TransformerMixin --> MinMaxScaler
    OneToOneFeatureMixin --> MinMaxScaler
    
    BaseEstimator --> BaseEncoder
    TransformerMixin --> BaseEncoder
    BaseEncoder --> OneHotEncoder
    BaseEncoder --> OrdinalEncoder
    
    BaseEstimator --> Normalizer
    TransformerMixin --> Normalizer
    ClassNamePrefixFeaturesOutMixin --> Normalizer
```

Sources: [sklearn/preprocessing/_data.py:12-18](), [sklearn/preprocessing/_data.py:61-70](), [sklearn/preprocessing/_encoders.py:11-16](), [sklearn/preprocessing/_encoders.py:33]()

### Module Organization

The preprocessing functionality is organized across multiple files in `sklearn/preprocessing/`:

| File | Primary Classes | Purpose |
|------|----------------|---------|
| `_data.py` | `StandardScaler`, `MinMaxScaler`, `MaxAbsScaler`, `RobustScaler`, `Normalizer`, `Binarizer` | Numerical feature scaling and normalization [sklearn/preprocessing/_data.py:60-80]() |
| `_encoders.py` | `OneHotEncoder`, `OrdinalEncoder`, `_BaseEncoder` | Categorical feature encoding [sklearn/preprocessing/_encoders.py:30-33]() |
| `_discretization.py` | `KBinsDiscretizer` | Continuous feature binning |
| `_polynomial.py` | `PolynomialFeatures`, `SplineTransformer` | Polynomial and spline feature generation |

## Preprocessing Workflow

**Typical Preprocessing Pipeline**

```mermaid
graph LR
    RawData["Raw Data<br/>X: array-like"]
    
    subgraph "Input Validation"
        CheckArray["check_array()<br/>sklearn.utils.validation"]
        ValidateData["validate_data()<br/>sklearn.utils.validation"]
    end
    
    subgraph "Numerical Processing"
        Scale["StandardScaler.fit_transform()"]
        ScaleFunc["scale() utility"]
    end
    
    subgraph "Categorical Processing"
        BaseFit["_BaseEncoder._fit()"]
        Encode["OneHotEncoder.transform()"]
    end
    
    subgraph "Output"
        Transformed["X_transformed<br/>ndarray or sparse matrix"]
        FeatureNames["get_feature_names_out()"]
    end
    
    RawData --> CheckArray
    CheckArray --> ValidateData
    ValidateData --> Scale
    ValidateData --> BaseFit
    
    Scale --> Transformed
    BaseFit --> Encode
    Encode --> Transformed
    
    Scale --> FeatureNames
    Encode --> FeatureNames
```

Sources: [sklearn/preprocessing/_data.py:146-208](), [sklearn/preprocessing/_encoders.py:77-185](), [sklearn/utils/validation.py:50-56]()

## Component Overview

### Data Scaling

Scalers transform numerical features to standard ranges or distributions. Common scalers include:

- **`StandardScaler`**: Standardizes features by removing mean and scaling to unit variance. It uses `_incremental_mean_and_var` for efficient computation [sklearn/preprocessing/_data.py:39](). Supports sparse matrices when `with_mean=False` [sklearn/preprocessing/_data.py:189-194]().
- **`MinMaxScaler`**: Scales features to a specified range (default [0, 1]). It leverages `min_max_axis` for sparse data [sklearn/preprocessing/_data.py:44]().
- **`MaxAbsScaler`**: Scales by maximum absolute value to range [-1, 1]. Designed for sparse data preservation [sklearn/preprocessing/_data.py:63]().
- **`RobustScaler`**: Uses median and interquartile ranges, making it robust to outliers [sklearn/preprocessing/_data.py:69]().

For detailed documentation, see page [Data Preprocessing & Scaling](#3.1).

Sources: [sklearn/preprocessing/_data.py:60-80](), [doc/modules/preprocessing.rst:23-110]()

### Categorical Encoding

Encoders convert categorical features to numerical representations:

- **`OneHotEncoder`**: Creates binary columns for each category. It inherits from `_BaseEncoder` [sklearn/preprocessing/_encoders.py:33]() and supports `handle_unknown='ignore'` to handle unseen categories during transform [sklearn/preprocessing/tests/test_encoders.py:65-71]().
- **`OrdinalEncoder`**: Maps categories to integer ordinals. It validates strategies via `handle_unknown` [doc/whats_new/v0.24.rst:123-126]().

The `_BaseEncoder` provides shared logic for category discovery via `_unique` and `_get_counts` [sklearn/preprocessing/_encoders.py:18]().

For detailed documentation, see page [Categorical Feature Encoding](#3.2).

Sources: [sklearn/preprocessing/_encoders.py:30-33](), [doc/modules/preprocessing.rst:412-420]()

## Key Implementation Patterns

### Sparse Data Handling

Many transformers support sparse matrices to avoid memory exhaustion:

**Sparse Processing Logic**

```mermaid
graph TD
    Input["Input X<br/>sparse matrix"]
    
    subgraph "sklearn.utils.sparsefuncs"
        MeanVar["mean_variance_axis()<br/>Compute stats"]
        InplaceScale["inplace_column_scale()<br/>Scale columns"]
        RowNorm["inplace_csr_row_normalize_l2()"]
    end
    
    Input --> MeanVar
    MeanVar --> InplaceScale
    InplaceScale --> Output["Transformed Sparse X"]
```

Key sparse utilities used in `_data.py`:
- `mean_variance_axis()`: Computes mean and variance along an axis [sklearn/preprocessing/_data.py:43]().
- `inplace_column_scale()`: Scales columns of a sparse matrix in-place [sklearn/preprocessing/_data.py:42]().
- `safe_sparse_dot()`: Handles dot products between sparse and dense operands [sklearn/utils/extmath.py:166-194]().

Sources: [sklearn/preprocessing/_data.py:38-49](), [sklearn/utils/extmath.py:60-85]()

### Input Validation and Feature Names

Transformers use consistent validation patterns to ensure data integrity:

- **`validate_data`**: The primary method for input validation in estimators [sklearn/preprocessing/_data.py:55]().
- **`get_feature_names_out`**: All transformers implement this to track feature transformations through pipelines [sklearn/preprocessing/tests/test_encoders.py:126-157]().

Sources: [sklearn/preprocessing/_encoders.py:24-28](), [sklearn/preprocessing/_data.py:50-56]()

---

