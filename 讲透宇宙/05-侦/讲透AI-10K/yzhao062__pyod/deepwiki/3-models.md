<!-- source: DeepWiki mcp.deepwiki.com · repo yzhao062/pyod · page 3 Models · fetched 2026-11-19 -->

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES.txt](CHANGES.txt)
- [README.rst](README.rst)
- [docs/about.rst](docs/about.rst)
- [docs/api_cc.rst](docs/api_cc.rst)
- [docs/figs/ALL.png](docs/figs/ALL.png)
- [docs/index.rst](docs/index.rst)
- [docs/pubs.rst](docs/pubs.rst)
- [docs/pyod.models.rst](docs/pyod.models.rst)
- [docs/zreferences.bib](docs/zreferences.bib)
- [examples/ALL.png](examples/ALL.png)
- [examples/compare_all_models.py](examples/compare_all_models.py)
- [notebooks/Benchmark.ipynb](notebooks/Benchmark.ipynb)
- [notebooks/Compare All Models.ipynb](notebooks/Compare All Models.ipynb)
- [notebooks/Model Combination.ipynb](notebooks/Model Combination.ipynb)
- [notebooks/benchmark.py](notebooks/benchmark.py)
- [pyod/__init__.py](pyod/__init__.py)
- [pyod/models/__init__.py](pyod/models/__init__.py)
- [pyod/models/abod.py](pyod/models/abod.py)
- [pyod/models/combination.py](pyod/models/combination.py)
- [pyod/models/hbos.py](pyod/models/hbos.py)
- [pyod/models/iforest.py](pyod/models/iforest.py)
- [pyod/models/knn.py](pyod/models/knn.py)
- [pyod/models/lof.py](pyod/models/lof.py)
- [pyod/models/ocsvm.py](pyod/models/ocsvm.py)
- [pyod/version.py](pyod/version.py)
- [pypi_build_commands.txt](pypi_build_commands.txt)

</details>



PyOD offers a comprehensive suite of outlier detection algorithms, providing over 40 different models that follow a consistent API. This page provides an overview of the available models, their categories, and how they are structured within the library.

## Overview

PyOD implements multiple types of outlier detection algorithms, ranging from traditional statistical methods to modern deep learning approaches. All detection algorithms inherit from a common base class that ensures a uniform interface.

The library organizes models into several categories based on their underlying methodology:

```mermaid
graph TD
    M["PyOD Models"] --> P["Proximity-Based"]
    M --> L["Linear Models"]
    M --> PR["Probabilistic Models"]
    M --> E["Outlier Ensembles"]
    M --> DL["Deep Learning Models"]
    M --> G["Graph-Based Models"]
    
    P --> P1["KNN, LOF, ABOD"]
    P --> P2["COF, HBOS, CBLOF"]
    P --> P3["SOD, ROD, LOCI"]
    
    L --> L1["PCA, MCD"]
    L --> L2["OCSVM, KPCA"]
    L --> L3["CD, LMDD"]
    
    PR --> PR1["ECOD, COPOD"]
    PR --> PR2["SOS, MAD, GMM"]
    PR --> PR3["KDE, QMCD, Sampling"]
    
    E --> E1["IForest, FB, INNE"]
    E --> E2["LSCP, XGBOD, LODA"]
    E --> E3["SUOD, DIF"]
    
    DL --> DL1["AutoEncoder, VAE"]
    DL --> DL2["DeepSVDD, SO_GAAL"]
    DL --> DL3["MO_GAAL, AnoGAN, ALAD"]
    
    G --> G1["LUNAR, R-Graph"]
```

Sources: [README.rst:348-400](), [docs/index.rst:197-254](), [docs/pyod.models.rst:1-450]()

## Common Model Interface

All detector models in PyOD inherit from the `BaseDetector` class, ensuring a consistent API across different implementations. This design enables users to easily switch between different algorithms without significant code changes.

```mermaid
classDiagram
    class BaseDetector {
        +contamination: float
        +fit(X, y=None): BaseDetector
        +decision_function(X): array
        +predict(X): array
        +predict_proba(X): array
        +predict_confidence(X): array
        +_process_decision_scores(): void
    }
    
    BaseDetector <|-- ProximityModels
    BaseDetector <|-- LinearModels
    BaseDetector <|-- ProbabilisticModels
    BaseDetector <|-- EnsembleModels
    BaseDetector <|-- DeepLearningModels
    BaseDetector <|-- GraphBasedModels
    
    ProximityModels <|-- KNN
    ProximityModels <|-- LOF
    ProximityModels <|-- ABOD
    
    LinearModels <|-- PCA
    LinearModels <|-- OCSVM
    
    ProbabilisticModels <|-- ECOD
    ProbabilisticModels <|-- COPOD
    
    EnsembleModels <|-- IForest
    EnsembleModels <|-- FeatureBagging
    
    DeepLearningModels <|-- AutoEncoder
    DeepLearningModels <|-- VAE
    
    GraphBasedModels <|-- LUNAR
```

Sources: [pyod/models/base.py](), [docs/api_cc.rst:1-30](), [docs/index.rst:293-309]()

### Key Methods

The following methods are available across all PyOD models:

| Method | Description |
|--------|-------------|
| `fit(X, y=None)` | Fit detector on training data X (y is ignored in unsupervised methods) |
| `decision_function(X)` | Get raw outlier scores for test data X. Higher scores indicate more abnormal data points |
| `predict(X)` | Get binary labels (0: inliers, 1: outliers) for test data X |
| `predict_proba(X)` | Get probability estimates of being outliers for test data X |
| `predict_confidence(X)` | Get model's confidence in its predictions for test data X |

Sources: [docs/api_cc.rst:4-11](), [README.rst:225-236](), [docs/index.rst:295-309]()

### Key Attributes

After fitting, all models provide:

| Attribute | Description |
|-----------|-------------|
| `decision_scores_` | Outlier scores of the training data |
| `labels_` | Binary labels of the training data (0: inliers, 1: outliers) |
| `threshold_` | Threshold used to determine labels from scores |

Sources: [docs/api_cc.rst:13-17](), [README.rst:236-240](), [docs/index.rst:305-309]()

## Model Categories

### Proximity-Based Models

These models detect outliers based on their distance or density relationship to nearby points.

| Model | Description | Key Parameters |
|-------|-------------|----------------|
| KNN | Uses distance to kth nearest neighbor as outlier score | `n_neighbors`, `method` |
| LOF | Local Outlier Factor based on local density deviation | `n_neighbors` |
| ABOD | Angle-Based Outlier Detection using variance of angles | `n_neighbors`, `method` |
| COF | Connectivity-Based Outlier Factor | `n_neighbors` |
| CBLOF | Clustering-Based Local Outlier Factor | `n_clusters`, `alpha`, `beta` |
| HBOS | Histogram-based Outlier Score | `n_bins`, `alpha` |
| SOD | Subspace Outlier Detection for high-dimensional data | `n_neighbors`, `ref_set` |
| LOCI | Local Correlation Integral | `alpha`, `k` |
| ROD | Rotation-based Outlier Detection | - |

Sources: [pyod/models/knn.py:23-278](), [pyod/models/lof.py:19-226](), [pyod/models/abod.py:90-309](), [pyod/models/hbos.py:19-280](), [README.rst:348-379](), [docs/index.rst:223-234]()

### Linear Models

These models use linear methods to separate outliers from normal data.

| Model | Description | Key Parameters |
|-------|-------------|----------------|
| PCA | Principal Component Analysis | `n_components` |
| KPCA | Kernel Principal Component Analysis | `n_components`, `kernel` |
| MCD | Minimum Covariance Determinant | `support_fraction` |
| OCSVM | One-Class Support Vector Machine | `kernel`, `nu` |
| CD | Cook's Distance for regression outliers | - |
| LMDD | Deviation-based Outlier Detection | - |

Sources: [pyod/models/ocsvm.py:16-444](), [README.rst:363-369](), [docs/index.rst:218-223]()

### Probabilistic Models

These models use probability distributions or statistical methods to identify outliers.

| Model | Description | Key Parameters |
|-------|-------------|----------------|
| ECOD | Empirical Cumulative Distribution Functions | - |
| COPOD | Copula-Based Outlier Detection | - |
| SOS | Stochastic Outlier Selection | `perplexity` |
| MAD | Median Absolute Deviation | - |
| QMCD | Quasi-Monte Carlo Discrepancy | - |
| KDE | Kernel Density Estimation | `bandwidth` |
| GMM | Gaussian Mixture Models | `n_components` |
| Sampling | Distance-based detection via sampling | `subset_size` |

Sources: [README.rst:353-363](), [docs/index.rst:207-217]()

### Outlier Ensembles

These models combine multiple base detectors to improve robustness and accuracy.

| Model | Description | Key Parameters |
|-------|-------------|----------------|
| IForest | Isolation Forest | `n_estimators`, `max_samples` |
| INNE | Isolation-based Nearest Neighbor Ensemble | `max_samples` |
| DIF | Deep Isolation Forest | - |
| FeatureBagging | Trains detectors on feature subsets | `n_estimators`, `contamination` |
| LSCP | Locally Selective Combination in Parallel | `detector_list`, `local_region_size` |
| XGBOD | Extreme Boosting Based Outlier Detection | - |
| LODA | Lightweight On-line Detector of Anomalies | `n_bins` |
| SUOD | Scalable Unsupervised Outlier Detection | `base_estimators`, `n_jobs` |

Sources: [pyod/models/iforest.py:49-323](), [README.rst:379-388](), [docs/index.rst:234-242](), [pyod/models/combination.py:1-177]()

### Deep Learning Models

These models leverage neural networks for outlier detection.

| Model | Description | Key Parameters |
|-------|-------------|----------------|
| AutoEncoder | Uses reconstruction error as outlier score | `hidden_neurons`, `epochs` |
| VAE | Variational AutoEncoder | `encoder_neurons`, `decoder_neurons` |
| Beta-VAE | VAE with disentangled latent space | `gamma`, `capacity` |
| DeepSVDD | Deep One-Class Classification | `hidden_neurons`, `use_bias` |
| SO_GAAL | Single-Objective Generative Adversarial Active Learning | `latent_dim`, `epochs` |
| MO_GAAL | Multiple-Objective Generative Adversarial Active Learning | `k_tentatives`, `stop_epochs` |
| AnoGAN | Anomaly Detection with GANs | `latent_dim` |
| ALAD | Adversarially Learned Anomaly Detection | - |
| DevNet | Deep Anomaly Detection with Deviation Networks | - |
| AE1SVM | Autoencoder-based One-class SVM | - |

Sources: [README.rst:388-399](), [docs/index.rst:243-252](), [CHANGES.txt:190-200]()

### Graph-Based Models

These models use graph representations to detect outliers.

| Model | Description | Key Parameters |
|-------|-------------|----------------|
| LUNAR | Local Outlier Detection via Graph Neural Networks | - |
| R-Graph | Outlier detection by R-graph | - |

Sources: [README.rst:399-400](), [docs/index.rst:253-254](), [CHANGES.txt:168]()

## Model Selection

Choosing the right outlier detection model depends on your data characteristics and requirements. Here are some general guidelines:

```mermaid
flowchart TD
    start["Need to Choose a Model"] --> q1{"Data Dimensionality?"}
    q1 -->|"Low/Medium (< 100)" | q2{"Data Size?"}
    q1 -->|"High (≥ 100)" | high["Consider: ECOD, COPOD, HBOS, IForest, or SOD"]
    
    q2 -->|"Small/Medium (< 10K)" | q3{"Speed Requirements?"}
    q2 -->|"Large (≥ 10K)" | large["Consider: ECOD, HBOS, IForest, or SUOD"]
    
    q3 -->|"Not Critical" | q4{"Explainability Important?"}
    q3 -->|"Critical" | fast["Consider: ECOD, HBOS, IForest"]
    
    q4 -->|"Yes" | explain["Consider: KNN, LOF, ECOD, COPOD"]
    q4 -->|"No" | q5{"Complex Patterns?"}
    
    q5 -->|"Yes" | complex["Consider: Deep Learning Models or Ensemble Methods"]
    q5 -->|"No" | simple["Consider: ECOD, IForest, KNN, LOF"]
```

For beginners, these robust and interpretable options are recommended:

1. **ECOD**: Empirical cumulative distribution-based outlier detection - parameter-free, efficient, and effective
2. **Isolation Forest**: Ensemble method that performs well on many datasets
3. **KNN/LOF**: Proximity-based methods that work well when outliers are in sparse regions

Sources: [README.rst:108-113](), [README.rst:117-122](), [docs/index.rst:117-122]()

## Combining Models

PyOD provides functions for combining scores from multiple detectors to improve performance:

| Combination Method | Function | Description |
|--------------------|----------|-------------|
| Average | `average(scores)` | Simple averaging of scores |
| Weighted Average | `average(scores, weights)` | Weighted averaging of scores |
| Maximization | `maximization(scores)` | Take maximum score per sample |
| AOM | `aom(scores, n_buckets)` | Average of Maximums |
| MOA | `moa(scores, n_buckets)` | Maximum of Averages |
| Median | `median(scores)` | Take median score per sample |
| Majority Vote | `majority_vote(scores)` | Binary voting based on predicted labels |

Sources: [pyod/models/combination.py:20-177](), [README.rst:414-421](), [docs/index.rst:269-275]()

## Model Performance

The ADBench benchmark compares 30 anomaly detection algorithms on 57 benchmark datasets. Among PyOD models, ECOD, COPOD, IForest, and LODA generally show strong overall performance across different datasets.

Sources: [README.rst:246-256](), [docs/index.rst:180-195]()

## Implementation Example

A typical workflow for using a model in PyOD follows this pattern:

```python
# Import the model
from pyod.models.ecod import ECOD

# Initialize detector
clf = ECOD(contamination=0.1)

# Fit on training data
clf.fit(X_train)

# Get outlier scores
y_train_scores = clf.decision_scores_  # Scores for training data
y_test_scores = clf.decision_function(X_test)  # Scores for test data

# Get binary labels
y_test_pred = clf.predict(X_test)  # Binary labels (0: inliers, 1: outliers)
```

Sources: [README.rst:99-105](), [docs/index.rst:107-114](), [README.rst:450-476]()

---

