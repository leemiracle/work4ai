<!-- source: DeepWiki mcp.deepwiki.com · repo yzhao062/pyod · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES.txt](CHANGES.txt)
- [README.rst](README.rst)
- [docs/about.rst](docs/about.rst)
- [docs/api_cc.rst](docs/api_cc.rst)
- [docs/index.rst](docs/index.rst)
- [docs/install.rst](docs/install.rst)
- [docs/pubs.rst](docs/pubs.rst)
- [docs/pyod.models.rst](docs/pyod.models.rst)
- [docs/zreferences.bib](docs/zreferences.bib)
- [pyod/__init__.py](pyod/__init__.py)
- [pyod/models/__init__.py](pyod/models/__init__.py)
- [pyod/version.py](pyod/version.py)

</details>



PyOD (Python Outlier Detection) is a comprehensive Python library for detecting anomalies/outliers in multivariate data. It provides a unified, easy-to-use interface for over 50 different detection algorithms, ranging from classical statistical methods to state-of-the-art deep learning approaches.

## Purpose and Scope

PyOD is designed to make outlier detection accessible to both researchers and practitioners through a consistent API. Since its establishment in 2017, it has evolved to become a widely-used tool with over 26 million downloads.

The library serves various domains including:
- Data preprocessing and cleaning
- Fraud detection
- Network intrusion detection
- Medical anomaly detection
- Industrial monitoring
- Scientific research

For installation details, see [Installation](#1.1). For a quick introduction to using PyOD, see [Quick Start](#1.2).

Sources: [README.rst:60-67](), [docs/index.rst:70-87]()

## System Architecture

PyOD follows a modular architecture with these key components:

### PyOD System Overview

```mermaid
graph TD
    subgraph "PyOD Library"
        BaseDetector["BaseDetector"]
        Models["Detection Algorithms"]
        Ensembles["Ensemble Methods"]
        Utils["Utility Functions"]
    end
    
    BaseDetector --> Models
    BaseDetector --> Ensembles
    
    subgraph "Detection Algorithms"
        Probabilistic["Probabilistic Models"]
        Linear["Linear Models"]
        Proximity["Proximity-Based Models"]
        DL["Deep Learning Models"]
        Graph["Graph-Based Models"]
    end
    
    Models --> Probabilistic
    Models --> Linear
    Models --> Proximity
    Models --> DL
    Models --> Graph
    
    subgraph "Ensemble Methods"
        FB["FeatureBagging"]
        LSCP["LSCP"]
        SUOD["SUOD"]
        XGBOD["XGBOD"]
        Combination["Score Combination"]
    end
    
    Ensembles --> FB
    Ensembles --> LSCP
    Ensembles --> SUOD
    Ensembles --> XGBOD
    Ensembles --> Combination
    
    subgraph "Utility Functions"
        Data["Data Generation"]
        Eval["Evaluation Metrics"]
        Thresh["Thresholding"]
        Persist["Model Persistence"]
    end
    
    Utils --> Data
    Utils --> Eval
    Utils --> Thresh
    Utils --> Persist
```

Sources: [README.rst:84-103](), [docs/index.rst:98-104]()

### Core Class Hierarchy

```mermaid
classDiagram
    class BaseDetector {
        +contamination: float
        +fit(X, y=None)
        +decision_function(X)
        +predict(X)
        +predict_proba(X)
        +predict_confidence(X)
        +predict_with_rejection(X)
        +decision_scores_
        +labels_
    }
    
    BaseDetector <|-- ECOD
    BaseDetector <|-- COPOD
    BaseDetector <|-- LOF
    BaseDetector <|-- KNN
    BaseDetector <|-- IForest
    BaseDetector <|-- AutoEncoder
    BaseDetector <|-- LUNAR
    BaseDetector <|-- SUOD
    
    note for BaseDetector "All models inherit from BaseDetector"
```

Sources: [docs/api_cc.rst:4-17](), [README.rst:227-234]()

## Detection Algorithm Categories

PyOD implements several types of outlier detection algorithms, organized into these categories:

| Category | Description | Notable Models |
|----------|-------------|----------------|
| Probabilistic | Uses statistical distributions and probability models | ECOD, COPOD, ABOD, MAD, SOS |
| Linear | Based on linear methods | PCA, KPCA, MCD, OCSVM |
| Proximity-Based | Detects outliers using distance/density metrics | LOF, KNN, COF, HBOS |
| Ensemble | Combines multiple base detectors | IForest, LSCP, SUOD, XGBOD |
| Neural Networks | Deep learning based approaches | AutoEncoder, VAE, DeepSVDD, AnoGAN |
| Graph-Based | Utilizes graph structures | LUNAR, R-Graph |

Sources: [README.rst:349-400](), [docs/index.rst:205-254]()

## Outlier Detection Workflow

Using PyOD follows this standard pattern:

### Typical Usage Sequence

```mermaid
sequenceDiagram
    participant User
    participant Detector as "Outlier Detector"
    participant Utils as "Utility Functions"
    
    User->>Detector: Initialize detector (clf = ECOD())
    User->>Detector: Train detector (clf.fit(X_train))
    Note over Detector: Fits model to data
    
    User->>Detector: Get outlier scores (clf.decision_function(X_test))
    Detector->>User: Returns decision_scores
    
    User->>Detector: Get binary predictions (clf.predict(X_test))
    Detector->>User: Returns binary labels (0: inlier, 1: outlier)
    
    User->>Utils: Evaluate results (evaluate_print(clf_name, y_test, scores))
    Utils->>User: Returns performance metrics
```

Sources: [README.rst:456-476](), [docs/index.rst:107-114]()

## Core API

All detector models in PyOD share a consistent API inherited from the BaseDetector class:

### Key Methods

- `fit(X, y=None)`: Train the detector on data X
- `decision_function(X)`: Get raw outlier scores for samples in X
- `predict(X)`: Get binary labels (0: inlier, 1: outlier) for samples in X
- `predict_proba(X, method='linear')`: Get probability of each sample being an outlier
- `predict_confidence(X)`: Assess model's confidence in its predictions
- `predict_with_rejection(X)`: Allow rejection of uncertain predictions

### Key Attributes

- `decision_scores_`: Outlier scores of the training data
- `labels_`: Binary labels of the training data (0: inlier, 1: outlier)

Sources: [README.rst:227-240](), [docs/api_cc.rst:4-17]()

## Advanced Features

PyOD provides several advanced features:

### Model Persistence

Models can be saved and loaded using standard tools:

```python
from joblib import dump, load

# Save the model
dump(clf, 'clf.joblib')
# Load the model
clf = load('clf.joblib')
```

Sources: [README.rst:275-287]()

### Acceleration with SUOD

For large-scale outlier detection, PyOD offers the SUOD framework:

```python
from pyod.models.suod import SUOD

# Initialize multiple detectors
detector_list = [LOF(), COPOD(), IForest()]

# Create SUOD model
clf = SUOD(base_estimators=detector_list, n_jobs=2, combination='average')
```

Sources: [README.rst:301-319]()

### Automatic Thresholding

PyOD supports data-driven approaches for setting contamination levels:

```python
from pyod.models.knn import KNN
from pyod.models.thresholds import FILTER

# Use FILTER method for thresholding
clf = KNN(contamination=FILTER())
```

Sources: [README.rst:326-335]()

## Implementation Timeline

PyOD has evolved significantly over time:

- **2017-2019 (v0.x)**: Initial framework development, core algorithms
- **2020-2023 (v1.x)**: Expanded algorithm collection, optimizations
- **2024 (v2.x)**: PyTorch integration for deep learning models, LLM-powered model selection

The current version is 2.0.3 as defined in [pyod/version.py:23]().

Sources: [CHANGES.txt:1-201](), [pyod/version.py:23]()

## Summary

PyOD provides a comprehensive toolkit for outlier detection with consistent interfaces across all algorithms. Its modular design makes it easy to experiment with different detection methods while maintaining the same workflow. The library supports a wide range of applications from simple data cleaning to complex anomaly detection in various domains.

For more details on specific algorithms, see [Models](#3), and for information about utility functions, see [Utilities](#4).

---

