<!-- source: DeepWiki mcp.deepwiki.com · repo yzhao062/pyod · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyod/__init__.py](pyod/__init__.py)
- [pyod/models/__init__.py](pyod/models/__init__.py)
- [pyod/models/base.py](pyod/models/base.py)
- [pyod/models/feature_bagging.py](pyod/models/feature_bagging.py)

</details>



This page documents the core architecture of PyOD (Python Outlier Detection), focusing on the foundational design patterns and base components that all outlier detection algorithms use. This document covers the central design principles, the BaseDetector abstract class, and the common workflow shared by all detection models. For specific algorithms, see [Models](#3) and for utility functions, see [Utilities](#4).

## System Overview

PyOD follows a consistent object-oriented architecture where all outlier detection algorithms inherit from a common base class. This ensures a uniform API and enables interoperability between different detection methods.

```mermaid
classDiagram
    BaseDetector <|-- ProximityBasedDetectors
    BaseDetector <|-- LinearModelBasedDetectors
    BaseDetector <|-- ProbabilisticDetectors
    BaseDetector <|-- EnsembleDetectors
    BaseDetector <|-- DeepLearningDetectors
    BaseDetector <|-- GraphBasedDetectors
    
    class BaseDetector {
        +contamination: float
        +decision_scores_: array
        +threshold_: float
        +labels_: array
        +fit(X, y=None)
        +decision_function(X)
        +predict(X)
        +predict_proba(X)
        +_process_decision_scores()
    }
    
    class ProximityBasedDetectors {
        KNN, LOF, ABOD, etc.
    }
    
    class LinearModelBasedDetectors {
        PCA, OCSVM, MCD, etc.
    }
    
    class ProbabilisticDetectors {
        HBOS, COPOD, ECOD, etc.
    }
    
    class EnsembleDetectors {
        IForest, FeatureBagging, LSCP, etc.
    }
    
    class DeepLearningDetectors {
        AutoEncoder, VAE, DeepSVDD, etc.
    }
    
    class GraphBasedDetectors {
        LUNAR, etc.
    }
```

Sources: [pyod/models/base.py:28-56](), [pyod/__init__.py:1-7]()

## BaseDetector Abstract Class

The `BaseDetector` is the foundation of PyOD's architecture. It is an abstract base class that defines the common interface for all outlier detection algorithms. It implements core functionality like score thresholding, binary label generation, and prediction methods, ensuring consistency across all detectors.

### Key Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `contamination` | float | The expected proportion of outliers in the dataset (between 0 and 0.5) |
| `decision_scores_` | numpy array | The outlier scores for training data (higher = more abnormal) |
| `threshold_` | float | The threshold for determining binary labels based on contamination |
| `labels_` | numpy array | Binary labels for training data (0=inlier, 1=outlier) |

Sources: [pyod/models/base.py:58-69](), [pyod/models/base.py:28-56]()

### Abstract Methods

The `BaseDetector` defines several abstract methods that all concrete detector implementations must provide:

```mermaid
flowchart TD
    subgraph "BaseDetector Abstract Methods"
        A["__init__(contamination=0.1)"] --> B["fit(X, y=None)"]
        B --> C["decision_function(X)"]
    end
    
    subgraph "Implemented Methods"
        D["predict(X)"] --> C
        E["predict_proba(X, method)"] --> C
        F["_process_decision_scores()"]
        B --> F
    end
    
    B -.-> G["Sets decision_scores_"]
    G --> F
    F -.-> H["Sets threshold_ and labels_"]
```

Sources: [pyod/models/base.py:58-109]()

## Standard Workflow

All outlier detectors follow a consistent workflow sequence:

```mermaid
sequenceDiagram
    participant User
    participant Detector as "OutlierDetector"
    participant BaseDetector
    
    User->>Detector: initialize(contamination=0.1)
    User->>Detector: fit(X_train)
    
    Detector->>Detector: Model-specific fitting
    Detector->>Detector: Calculate decision_scores_
    Detector->>BaseDetector: _process_decision_scores()
    BaseDetector->>Detector: Calculate threshold_ and labels_
    
    User->>Detector: decision_function(X_test)
    Detector->>User: Return outlier scores
    
    User->>Detector: predict(X_test)
    Detector->>Detector: decision_function(X_test)
    Detector->>User: Return binary labels (0/1)
    
    User->>Detector: predict_proba(X_test)
    Detector->>Detector: decision_function(X_test)
    Detector->>User: Return probability estimates
```

Sources: [pyod/models/base.py:110-243]()

## Decision Scores and Thresholding

A key aspect of the architecture is how outlier scores are processed and thresholds are determined:

1. Each detector produces raw scoring through its `decision_function` method
2. During fitting, scores are stored in `decision_scores_` 
3. The `_process_decision_scores()` method:
   - Sets the `threshold_` based on the contamination parameter
   - Generates binary `labels_` by comparing scores to the threshold
   - Calculates statistics needed for probability estimation

```mermaid
flowchart TD
    A["raw decision scores"] --> B["_process_decision_scores()"]
    B --> C["threshold_"]
    B --> D["labels_"]
    B --> E["statistics for predict_proba()"]
    
    subgraph "Score Processing"
        B
    end
    
    subgraph "Outputs"
        C
        D
        E
    end
```

Sources: [pyod/models/base.py:558-587]()

## Ensemble Integration

The architecture supports ensemble methods where multiple base detectors are combined. The `FeatureBagging` class demonstrates how BaseDetector can be extended for meta-detection:

```mermaid
flowchart TD
    A["BaseDetector"] --> B["FeatureBagging"]
    B --> C["Multiple Base Detectors"]
    C --> D["Decision Score Combination"]
    D --> E["average()"]
    D --> F["maximization()"]
    
    subgraph "Ensemble Components"
        C
        D
    end
```

Sources: [pyod/models/feature_bagging.py:84-409]()

## Advanced Features

The core architecture also supports:

1. **Confidence Estimation**: Through `predict_confidence()` method that quantifies model uncertainty
2. **Rejection Option**: Via `predict_with_rejection()` which allows the model to decline making predictions on uncertain samples
3. **Rank Prediction**: Through `_predict_rank()` for comparing samples relatively
4. **Parameter Management**: Via scikit-learn style `get_params()` and `set_params()` methods

Sources: [pyod/models/base.py:244-296](), [pyod/models/base.py:298-363](), [pyod/models/base.py:459-489](), [pyod/models/base.py:622-702]()

## Extension Points

To create a new outlier detector, developers need to:

1. Inherit from `BaseDetector`
2. Implement the abstract methods:
   - `__init__(contamination=0.1, **kwargs)`
   - `fit(X, y=None)`
   - `decision_function(X)`
3. Ensure scores follow the convention where higher values indicate more abnormal samples

All other functionality like thresholding, prediction, and probability estimation will be inherited from the base class.

Sources: [pyod/models/base.py:28-109]()

---

