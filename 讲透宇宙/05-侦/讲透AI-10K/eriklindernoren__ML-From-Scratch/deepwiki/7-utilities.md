<!-- source: DeepWiki mcp.deepwiki.com · repo eriklindernoren/ML-From-Scratch · page 7 Utilities · fetched 2026-11-19 -->

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlfromscratch/utils/data_manipulation.py](mlfromscratch/utils/data_manipulation.py)
- [mlfromscratch/utils/data_operation.py](mlfromscratch/utils/data_operation.py)

</details>



## Purpose and Scope

The Utilities module in ML-From-Scratch provides essential helper functions that support the implementation of machine learning algorithms throughout the library. These functions handle common tasks such as data preprocessing, mathematical operations, and performance evaluation that are used across various ML algorithms.

The utilities are organized into two main categories:
1. **Data Manipulation** - Functions for transforming, splitting, and batching datasets
2. **Data Operations** - Statistical measures, distance calculations, and evaluation metrics

For deep learning-specific utilities like activation functions and loss functions, see [Deep Learning Framework](#6).

## Overview of Utility Organization

```mermaid
graph TD
    U["Utilities"] --> DM["Data Manipulation"]
    U --> DO["Data Operations"]
    
    DM --> DT["Data Transformation"]
    DM --> DS["Data Splitting"]
    DM --> BP["Batch Processing"]
    
    DO --> SM["Statistical Measures"]
    DO --> DMS["Distance Metrics"]
    DO --> EM["Evaluation Metrics"]
```

Sources: [mlfromscratch/utils/data_manipulation.py](), [mlfromscratch/utils/data_operation.py]()

## Data Manipulation

The data manipulation utilities provide functions for preparing and transforming datasets for machine learning algorithms. These functions are contained in the `data_manipulation.py` file.

### Data Transformation Functions

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `polynomial_features` | Generates polynomial features from input data | `X`: input data, `degree`: polynomial degree |
| `normalize` | Normalizes dataset using L2 norm | `X`: input data, `axis`: axis along which to normalize |
| `standardize` | Standardizes dataset to zero mean and unit variance | `X`: input data |
| `to_categorical` | Converts nominal labels to one-hot encoded format | `x`: input labels, `n_col`: number of categories |
| `to_nominal` | Converts one-hot encoded data back to nominal values | `x`: one-hot encoded data |
| `make_diagonal` | Creates a diagonal matrix from a vector | `x`: input vector |

Sources: [mlfromscratch/utils/data_manipulation.py:43-167]()

### Data Splitting Functions

```mermaid
flowchart TD
    D["Dataset"] --> |"shuffle_data()"| SD["Shuffled Dataset"]
    SD --> |"train_test_split()"| TR["Training Data"]
    SD --> |"train_test_split()"| TE["Test Data"]
    SD --> |"k_fold_cross_validation_sets()"| KF["K-Fold CV Sets"]
    D --> |"divide_on_feature()"| F1["Feature Split 1"]
    D --> |"divide_on_feature()"| F2["Feature Split 2"]
```

These functions allow for various ways to split datasets for training and evaluation:

- `train_test_split`: Divides data into training and test sets with a specified ratio
- `k_fold_cross_validation_sets`: Creates k sets of training/test data for cross-validation
- `divide_on_feature`: Splits dataset based on threshold value for a specific feature

Sources: [mlfromscratch/utils/data_manipulation.py:28-145]()

### Batch Processing Functions

These functions help with creating batches for training or generating subsets of data:

- `batch_iterator`: Generates batches of data with specified batch size
- `shuffle_data`: Randomly shuffles data samples (with optional seed for reproducibility)
- `get_random_subsets`: Creates random subsets of data (with or without replacement)

Sources: [mlfromscratch/utils/data_manipulation.py:8-82]()

## Data Operations

The data operations utilities provide common mathematical and statistical functions used in machine learning algorithms. These functions are contained in the `data_operation.py` file.

### Statistical Measures

```mermaid
graph LR
    D["Dataset X"] --> V["calculate_variance()"]
    D --> S["calculate_std_dev()"]
    D --> C["calculate_covariance_matrix()"]
    D --> R["calculate_correlation_matrix()"]
    
    L["Labels y"] --> E["calculate_entropy()"]
```

These functions calculate various statistical properties of datasets:

- `calculate_entropy`: Computes entropy of label array (used in decision trees)
- `calculate_variance`: Computes variance of features in dataset
- `calculate_std_dev`: Computes standard deviation of features
- `calculate_covariance_matrix`: Computes covariance matrix for a dataset
- `calculate_correlation_matrix`: Computes correlation matrix for a dataset

Sources: [mlfromscratch/utils/data_operation.py:7-75]()

### Distance Metrics and Evaluation

| Function | Purpose | Use Case |
|----------|---------|----------|
| `euclidean_distance` | Calculates L2 distance between vectors | Used in KNN, K-Means |
| `mean_squared_error` | Calculates MSE between true and predicted values | Regression evaluation |
| `accuracy_score` | Computes classification accuracy | Classification evaluation |

Sources: [mlfromscratch/utils/data_operation.py:19-52]()

## Integration with ML Algorithms

The utility functions serve as building blocks for implementing the various machine learning algorithms in the repository. Here's how they connect to the different ML paradigms:

```mermaid
flowchart LR
    U["Utilities"] --> S["Supervised Learning"]
    U --> US["Unsupervised Learning"]
    U --> D["Deep Learning"]
    
    subgraph "Data Processing"
        SM["Data Splitting"] --> TTS["train_test_split()"]
        DT["Data Transformation"] --> STD["standardize()"]
        DT --> NORM["normalize()"]
        DT --> POLY["polynomial_features()"]
    end
    
    subgraph "Algorithm Operations"
        DIST["Distance Calculations"] --> EUCLID["euclidean_distance()"]
        STAT["Statistical Operations"] --> COV["calculate_covariance_matrix()"]
        STAT --> ENT["calculate_entropy()"]
        EVAL["Evaluation Metrics"] --> MSE["mean_squared_error()"]
        EVAL --> ACC["accuracy_score()"]
    end
    
    SM --> S
    DT --> S
    DT --> US
    DIST --> S
    DIST --> US
    STAT --> S
    STAT --> US
    EVAL --> S
```

Sources: [mlfromscratch/utils/data_manipulation.py](), [mlfromscratch/utils/data_operation.py]()

## Typical Data Flow Using Utilities

The following diagram shows a typical data processing pipeline using utility functions:

```mermaid
flowchart LR
    RD["Raw Data"] --> |"shuffle_data()"| SD["Shuffled Data"]
    SD --> |"train_test_split()"| TD["Training Data"]
    SD --> |"train_test_split()"| VD["Test Data"]
    
    TD --> |"standardize() or normalize()"| NTD["Normalized Training Data"]
    VD --> |"standardize() or normalize()"| NVD["Normalized Test Data"]
    
    NTD --> |"polynomial_features()"| FE["Feature Engineered Data"]
    FE --> |"batch_iterator()"| B["Batched Data"]
    
    B --> MT["Model Training"]
    NVD --> ME["Model Evaluation"]
    
    MT --> |"predict()"| P["Predictions"]
    P --> |"accuracy_score() or mean_squared_error()"| M["Performance Metrics"]
```

Sources: [mlfromscratch/utils/data_manipulation.py](), [mlfromscratch/utils/data_operation.py]()

## Use Cases in ML Algorithms

Different ML algorithms rely on specific utility functions:

| Algorithm Type | Key Utility Functions |
|----------------|----------------------|
| Decision Trees | `calculate_entropy`, `divide_on_feature` |
| K-Nearest Neighbors | `euclidean_distance` |
| Linear/Logistic Regression | `mean_squared_error`, `polynomial_features` |
| Clustering (K-Means) | `euclidean_distance` |
| Principal Component Analysis | `calculate_covariance_matrix` |
| Neural Networks | `batch_iterator`, `to_categorical` |
| Ensemble Methods | `get_random_subsets` |

Sources: [mlfromscratch/utils/data_manipulation.py](), [mlfromscratch/utils/data_operation.py]()

## Implementation Details

### Data Manipulation 

The data manipulation utilities implement common preprocessing tasks:

- `shuffle_data` ([mlfromscratch/utils/data_manipulation.py:8-14]()) uses NumPy's random functionality to shuffle datasets while maintaining correspondence between features and labels.

- `polynomial_features` ([mlfromscratch/utils/data_manipulation.py:43-58]()) generates polynomial features up to a specified degree using combinations with replacement, which is essential for algorithms like Polynomial Regression.

- `standardize` ([mlfromscratch/utils/data_manipulation.py:92-101]()) transforms features to have zero mean and unit variance, handling cases where standard deviation is zero to prevent division by zero errors.

### Data Operations

The data operations utilities implement statistical calculations:

- `calculate_entropy` ([mlfromscratch/utils/data_operation.py:7-16]()) calculates information entropy using the formula `-Σ(p * log2(p))`, which is a core component of decision tree algorithms.

- `calculate_covariance_matrix` ([mlfromscratch/utils/data_operation.py:55-62]()) computes the covariance matrix between features, essential for algorithms like PCA and Gaussian Mixture Models.

- `euclidean_distance` ([mlfromscratch/utils/data_operation.py:40-46]()) implements the L2 distance between vectors, which is fundamental for distance-based algorithms like K-Means and KNN.

Sources: [mlfromscratch/utils/data_manipulation.py](), [mlfromscratch/utils/data_operation.py]()

## Summary

The Utilities module provides a foundation of helper functions that support the implementation of machine learning algorithms throughout the ML-From-Scratch library. By centralizing common data manipulation and mathematical operations, these utilities ensure consistent behavior across different algorithms and reduce code duplication.

The functions can be broadly categorized into:
1. Data manipulation utilities for transforming and preparing datasets
2. Data operation utilities for performing mathematical calculations and evaluations

These utilities serve as the building blocks for implementing the various algorithms in the repository, from basic supervised learning methods to more complex neural networks and deep learning approaches.

---

