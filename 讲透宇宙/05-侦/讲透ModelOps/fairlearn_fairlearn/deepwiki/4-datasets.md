<!-- source: DeepWiki mcp.deepwiki.com · repo fairlearn/fairlearn · page 4 Datasets · fetched 2026-11-28 -->

# Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/user_guide/datasets/diabetes_hospital_data.rst](docs/user_guide/datasets/diabetes_hospital_data.rst)
- [docs/user_guide/datasets/index.rst](docs/user_guide/datasets/index.rst)
- [docs/user_guide/installation_and_version_guide/v0.5.0.rst](docs/user_guide/installation_and_version_guide/v0.5.0.rst)
- [docs/user_guide/installation_and_version_guide/v0.7.0.rst](docs/user_guide/installation_and_version_guide/v0.7.0.rst)
- [fairlearn/datasets/__init__.py](fairlearn/datasets/__init__.py)
- [fairlearn/datasets/_constants.py](fairlearn/datasets/_constants.py)
- [fairlearn/datasets/_fetch_acs_income.py](fairlearn/datasets/_fetch_acs_income.py)
- [fairlearn/datasets/_fetch_adult.py](fairlearn/datasets/_fetch_adult.py)
- [fairlearn/datasets/_fetch_bank_marketing.py](fairlearn/datasets/_fetch_bank_marketing.py)
- [fairlearn/datasets/_fetch_boston.py](fairlearn/datasets/_fetch_boston.py)
- [fairlearn/datasets/_fetch_credit_card.py](fairlearn/datasets/_fetch_credit_card.py)
- [fairlearn/datasets/_fetch_diabetes_hospital.py](fairlearn/datasets/_fetch_diabetes_hospital.py)
- [fairlearn/utils/_compatibility.py](fairlearn/utils/_compatibility.py)
- [test/unit/datasets/__init__.py](test/unit/datasets/__init__.py)
- [test/unit/datasets/test_datasets.py](test/unit/datasets/test_datasets.py)
- [test/unit/test_random_state.py](test/unit/test_random_state.py)

</details>



## Purpose and Scope

This document describes the datasets module in Fairlearn, which provides standardized access to common benchmark datasets used for fairness research and algorithmic fairness evaluation. The module offers datasets with known fairness concerns to help evaluate and compare different fairness metrics and mitigation techniques.

The datasets module serves as a foundation for testing fairness algorithms with real-world data that exhibits various demographic attributes and potential biases.

## Dataset Module Architecture

The dataset module provides a collection of functions to fetch datasets from public repositories. Each function downloads the dataset if necessary and returns it in a consistent format.

```mermaid
flowchart TD
    A["fairlearn.datasets"] --> B["fetch_adult()"]
    A --> C["fetch_bank_marketing()"]
    A --> D["fetch_boston()"]
    A --> E["fetch_acs_income()"]
    A --> F["fetch_credit_card()"]
    A --> G["fetch_diabetes_hospital()"]
    
    B & C & D & E & F & G --> H["sklearn.datasets.fetch_openml()"]
    
    H --> I["_DOWNLOAD_DIRECTORY_NAME<br/>~/.fairlearn-data"]
```

Sources: [fairlearn/datasets/__init__.py:1-23](), [fairlearn/datasets/_constants.py:1-6]()

## Common API Pattern

All dataset fetch functions follow a consistent API pattern inspired by scikit-learn's `fetch_openml`. This ensures a uniform interface for accessing different datasets.

```python
def fetch_dataset(*, cache=True, data_home=None, as_frame=True, return_X_y=False, **kwargs):
    # Download and process the dataset
    # Return sklearn.utils.Bunch object or (data, target) tuple
```

### Common Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `cache` | bool | `True` | Whether to cache downloaded datasets |
| `data_home` | str | `~/.fairlearn-data` | Custom download and cache folder |
| `as_frame` | bool | `True` | Return data as pandas DataFrame/Series |
| `return_X_y` | bool | `False` | Return (X, y) tuple instead of a Bunch object |

### Return Value

By default, each function returns a scikit-learn `Bunch` object with these attributes:

- `data`: Feature values (DataFrame or ndarray)
- `target`: Target values (Series or ndarray)
- `feature_names`: List of feature names
- `DESCR`: Dataset description
- `categories`: Mapping of categorical features to values (if applicable)
- `frame`: DataFrame with data and target (if `as_frame=True`)

If `return_X_y=True`, functions return a tuple of `(data, target)`.

Sources: [fairlearn/datasets/_fetch_adult.py:12-111](), [fairlearn/datasets/_fetch_boston.py:14-141]()

## Available Datasets

### Dataset Overview

| Dataset | Samples | Features | Task | Key Sensitive Features | Main Citation |
|---------|---------|----------|------|------------------------|---------------|
| Adult | 48,842 | 14 | Binary Classification | Gender, Race, Age | Kohavi & Becker, 1996 |
| Bank Marketing | 45,211 | 16 | Binary Classification | Age, Marital Status | Moro et al., 2014 |
| Boston Housing | 506 | 13 | Regression | Race (B column) | Harrison & Rubinfeld, 1978 |
| ACS Income | 1,664,500 | 10 | Regression/Classification | Sex, Race | Ding et al., 2021 |
| Credit Card Default | 30,000 | 23 | Binary Classification | Various demographic attributes | Yeh & Lien, 2009 |
| Diabetes Hospital | 101,766 | 24 | Binary Classification | Race, Gender, Age, Insurance | Strack et al., 2014 |

### Adult Dataset

The UCI Adult dataset is used for predicting whether a person makes over $50,000 a year.

- **Function**: `fetch_adult()`
- **Samples**: 48,842
- **Features**: 14 (numeric, categorical)
- **Target**: Binary (>50K, <=50K)
- **Fairness concerns**: Contains sensitive attributes like gender, race, and age

```python
from fairlearn.datasets import fetch_adult
adult_data = fetch_adult()
```

Sources: [fairlearn/datasets/_fetch_adult.py:1-112]()

### Bank Marketing Dataset

The UCI Bank Marketing dataset predicts if a client will subscribe to a term deposit based on marketing campaign information.

- **Function**: `fetch_bank_marketing()`
- **Samples**: 45,211
- **Features**: 16 (numeric, categorical)
- **Target**: Binary ('yes', 'no')
- **Fairness concerns**: Contains demographic information like age and marital status

```python
from fairlearn.datasets import fetch_bank_marketing
bank_data = fetch_bank_marketing()
```

Sources: [fairlearn/datasets/_fetch_bank_marketing.py:1-105]()

### Boston Housing Dataset

The Boston Housing dataset predicts median house values with known fairness issues relating to race.

- **Function**: `fetch_boston()`
- **Samples**: 506
- **Features**: 13 (numeric)
- **Target**: Continuous (median value in $1000's)
- **Fairness concerns**: Contains a column `B` derived from the proportion of Black people in a neighborhood
- **Note**: By default, the function raises a `DataFairnessWarning` to alert users to the fairness issues

```python
from fairlearn.datasets import fetch_boston
# With warning about fairness issues
boston_data = fetch_boston()
# Suppress the warning
boston_data_no_warn = fetch_boston(warn=False)
```

Sources: [fairlearn/datasets/_fetch_boston.py:1-142]()

### ACS Income Dataset

The ACS Income dataset from American Community Survey data predicts income levels.

- **Function**: `fetch_acs_income()`
- **Samples**: 1,664,500
- **Features**: 10 (numeric, categorical)
- **Target**: Annual income (can be thresholded for binary classification)
- **Fairness concerns**: Contains demographic attributes including sex and race
- **Unique feature**: Can filter data by US states

```python
from fairlearn.datasets import fetch_acs_income
# All states
acs_data = fetch_acs_income()
# Only California and New York
acs_ca_ny = fetch_acs_income(states=["CA", "NY"])
```

Sources: [fairlearn/datasets/_fetch_acs_income.py:1-209]()

### Credit Card Default Dataset

The 'Default of Credit Card clients' dataset predicts credit card defaults.

- **Function**: `fetch_credit_card()`
- **Samples**: 30,000
- **Features**: 23 (real)
- **Target**: Binary (default: 1, non-default: 0)
- **Fairness concerns**: Contains attributes that could lead to biased lending decisions

```python
from fairlearn.datasets import fetch_credit_card
credit_data = fetch_credit_card()
```

Sources: [fairlearn/datasets/_fetch_credit_card.py:1-94]()

### Diabetes Hospital Dataset

The preprocessed Diabetes 130-Hospitals dataset predicts patient readmission within 30 days.

- **Function**: `fetch_diabetes_hospital()`
- **Samples**: 101,766
- **Features**: 24 (numeric, categorical, string)
- **Target**: Binary (readmitted within 30 days: True/False)
- **Fairness concerns**: Contains sensitive attributes like race, gender, age, and insurance status
- **Note**: Currently requires `as_frame=True` due to OpenML dataset issues

```python
from fairlearn.datasets import fetch_diabetes_hospital
diabetes_data = fetch_diabetes_hospital()
```

Sources: [fairlearn/datasets/_fetch_diabetes_hospital.py:1-110](), [test/unit/datasets/test_datasets.py:70-76]()

## Fairness Concerns in Datasets

The following diagram maps datasets to their sensitive attributes and potential fairness concerns:

```mermaid
graph TD
    A["Fairlearn Datasets"] --> B["Adult Dataset"]
    A --> C["Bank Marketing Dataset"]
    A --> D["Boston Housing Dataset"]
    A --> E["ACS Income Dataset"]
    A --> F["Credit Card Default Dataset"]
    A --> G["Diabetes Hospital Dataset"]
    
    B --> B1["Sensitive Attributes: Gender, Race, Age"]
    C --> C1["Demographic Information: Age, Marital Status"]
    D --> D1["Race-Related Features: B column (proportion of Black people)"]
    E --> E1["Demographic Information: Sex, Race, Age"]
    F --> F1["Potential Demographic Bias"]
    G --> G1["Sensitive Attributes: Race, Gender, Age, Insurance"]
    
    B1 & C1 & D1 & E1 & F1 & G1 --> H1["Demographic Parity Concerns"]
    B1 & E1 & G1 --> H2["Equalized Odds Concerns"]
    D1 --> H3["Historical Bias Concerns"]
    F1 & G1 --> H4["Group Fairness Concerns"]
```

Sources: [fairlearn/datasets/_fetch_boston.py:36-40](), [docs/user_guide/datasets/diabetes_hospital_data.rst:48-52]()

## Integration with Fairlearn Components

The datasets module is designed to work seamlessly with other Fairlearn components, particularly the metrics and mitigation algorithms.

```mermaid
flowchart TD
    A["fairlearn.datasets"] --> B["fetch_datasets()"]
    
    B --> C["Dataset"]
    
    C --> D["fairlearn.metrics.MetricFrame"]
    C --> E["fairlearn.reductions"]
    C --> F["fairlearn.postprocessing"]
    
    D --> D1["Fairness Assessment"]
    E --> E1["In-processing Mitigation"]
    F --> F1["Post-processing Mitigation"]
    
    D1 --> G["Identified Fairness Issues"]
    
    G --> E1
    G --> F1
    
    E1 & F1 --> H["Mitigated Model"]
    
    H --> D1
```

This diagram illustrates the typical workflow:
1. Fetch a dataset using the `fairlearn.datasets` module
2. Assess fairness using `MetricFrame` from `fairlearn.metrics`
3. If fairness issues are identified, apply mitigation techniques from `fairlearn.reductions` or `fairlearn.postprocessing`
4. Re-evaluate the mitigated model to verify improvements

Sources: [test/unit/test_random_state.py:13-66]()

## Implementation Details

The dataset functions in Fairlearn are implemented as thin wrappers around scikit-learn's `fetch_openml` function. Each function specifies a particular dataset ID on OpenML and handles any dataset-specific parameters or transformations.

For example, the `fetch_acs_income` function supports filtering by state codes [fairlearn/datasets/_fetch_acs_income.py:154-169](), while `fetch_boston` adds a warning about fairness issues [fairlearn/datasets/_fetch_boston.py:126-128]().

All datasets are downloaded to a common location defined by `_DOWNLOAD_DIRECTORY_NAME` in [fairlearn/datasets/_constants.py:5](), which defaults to `~/.fairlearn-data`.

Sources: [fairlearn/datasets/_constants.py:1-6](), [fairlearn/datasets/_fetch_adult.py:104-111]()

---

