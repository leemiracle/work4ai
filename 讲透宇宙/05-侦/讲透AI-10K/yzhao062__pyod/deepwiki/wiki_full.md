# Page: Overview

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yaml](.readthedocs.yaml)
- [MANIFEST.in](MANIFEST.in)
- [docs/conf.py](docs/conf.py)
- [docs/install.rst](docs/install.rst)
- [docs/pyod.rst](docs/pyod.rst)
- [docs/requirements.txt](docs/requirements.txt)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This document provides comprehensive instructions for installing PyOD (Python Outlier Detection), a powerful library for anomaly detection. This page covers installation methods, required and optional dependencies, and system requirements to get PyOD running successfully on your system. For information about using PyOD after installation, see [Quick Start](#1.2).

## Installation Methods

PyOD can be installed using any of the following methods:

### Using pip (Recommended)

```bash
# For first-time installation
pip install pyod

# For upgrading to the latest version
pip install --upgrade pyod
```

### Using conda

```bash
conda install -c conda-forge pyod
```

### Installing from Source

```bash
git clone https://github.com/yzhao062/pyod.git
cd pyod
pip install .
```

Sources: [docs/install.rst:4-21]()

## System Requirements

- **Python Version**: 3.8 or higher (supports Python 3.8, 3.9, 3.10, 3.11, 3.12)
- **Operating System**: Cross-platform (Windows, macOS, Linux)

Sources: [docs/install.rst:25](), [setup.py:50-57]()

## Dependencies

PyOD has both required dependencies (installed automatically) and optional dependencies (must be installed separately for specific functionality).

### Required Dependencies

The following libraries are automatically installed when you install PyOD:

| Dependency | Minimum Version | Purpose |
|------------|-----------------|---------|
| numpy | 1.19 | Core numerical operations |
| scipy | 1.5.1 | Scientific computing functions |
| scikit-learn | 0.22.0 | Machine learning algorithms |
| matplotlib | - | Visualization support |
| joblib | - | Parallel computing |
| numba | 0.51 | Code acceleration |

Sources: [docs/install.rst:23-31](), [requirements.txt:1-6]()

### Optional Dependencies

These dependencies are not installed by default but are required for specific models:

| Dependency | Purpose | Required For |
|------------|---------|-------------|
| combo | Combination methods | models/combination.py, FeatureBagging |
| pytorch | Deep learning models | AutoEncoder, VAE, DeepSVDD, etc. |
| suod | Acceleration framework | SUOD model |
| xgboost | Tree-based models | XGBOD |
| pythresh | Threshold optimization | Threshold selection |

Sources: [docs/install.rst:33-39]()

## Dependency Relationships

The following diagram illustrates the relationship between PyOD's core components and their dependencies:

```mermaid
flowchart TD
    subgraph "PyOD Package"
        Core["Core Components"]
        Models["Detection Models"]
        Ensemble["Ensemble Methods"]
        Utils["Utility Functions"]
    end

    subgraph "Required Dependencies"
        NumPy["numpy >= 1.19"]
        SciPy["scipy >= 1.5.1"]
        SKLearn["scikit-learn >= 0.22.0"]
        Matplotlib["matplotlib"]
        Joblib["joblib"]
        Numba["numba >= 0.51"]
    end

    subgraph "Optional Dependencies"
        Combo["combo"]
        PyTorch["pytorch"]
        SUOD["suod"]
        XGBoost["xgboost"]
        PyThresh["pythresh"]
    end

    Core --> NumPy
    Core --> SciPy
    Core --> SKLearn
    Core --> Joblib
    Core --> Numba
    
    Models --> Core
    Models --> NumPy
    Models --> SciPy
    Models --> SKLearn
    
    Utils --> NumPy
    Utils --> Matplotlib
    
    Ensemble --> Models
    Ensemble --> Core
    
    Models -- "Deep Learning Models" --> PyTorch
    Models -- "XGBOD" --> XGBoost
    Ensemble -- "Feature Bagging" --> Combo
    Ensemble -- "SUOD Framework" --> SUOD
    Utils -- "Thresholding" --> PyThresh
```

Sources: [docs/install.rst:23-39](), [requirements.txt:1-6]()

## Installation Process

This diagram illustrates the PyOD installation workflow with different methods:

```mermaid
graph TD
    Start["Start Installation"]
    
    subgraph "Installation Methods"
        PIP["pip install pyod"]
        Conda["conda install -c conda-forge pyod"]
        Source["Install from Source"]
    end
    
    subgraph "Dependency Handling"
        CoreDeps["Install Required Dependencies"]
        OptDeps["Install Optional Dependencies as Needed"]
    end
    
    subgraph "Verification"
        Import["import pyod"]
        Verify["Check Version\nprint(pyod.__version__)"]
    end
    
    Start --> PIP
    Start --> Conda
    Start --> Source
    
    PIP --> CoreDeps
    Conda --> CoreDeps
    Source --> CoreDeps
    
    CoreDeps --> Import
    Import --> Verify
    Verify --> OptDeps
```

Sources: [docs/install.rst:4-21](), [docs/install.rst:23-39]()

## Special Notes for Neural Network Models

PyOD includes several neural network-based outlier detection models implemented in PyTorch. These deep learning libraries are not automatically installed to avoid conflicts with existing installations. If you plan to use neural network-based models such as AutoEncoder, VAE, or DeepSVDD, you need to install PyTorch separately.

```bash
# For CPU-only installation
pip install torch

# For GPU-accelerated installation (check pytorch.org for specific commands based on your CUDA version)
```

Sources: [docs/install.rst:41-43]()

## Verifying Your Installation

After installation, you can verify that PyOD is correctly installed by importing the package and checking its version:

```python
import pyod
print(pyod.__version__)  # Should display the current version
```

You can also verify that specific models are available:

```python
from pyod.models.knn import KNN
from pyod.models.abod import ABOD
# Additional imports based on your needs
```

## Troubleshooting

If you encounter any issues during installation:

1. Ensure your Python version is 3.8 or higher
2. Check that you have the correct permissions to install packages
3. For deep learning models, verify that PyTorch is installed correctly
4. For specific model dependencies, refer to the optional dependencies section above

Sources: [docs/install.rst:23-25]()

---

# Page: Quick Start

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES.txt](CHANGES.txt)
- [README.rst](README.rst)
- [docs/about.rst](docs/about.rst)
- [docs/api_cc.rst](docs/api_cc.rst)
- [docs/index.rst](docs/index.rst)
- [docs/pubs.rst](docs/pubs.rst)
- [docs/pyod.models.rst](docs/pyod.models.rst)
- [docs/zreferences.bib](docs/zreferences.bib)
- [examples/abod_example.py](examples/abod_example.py)
- [examples/cblof_example.py](examples/cblof_example.py)
- [examples/comb_example.py](examples/comb_example.py)
- [examples/feature_bagging_example.py](examples/feature_bagging_example.py)
- [examples/hbos_example.py](examples/hbos_example.py)
- [examples/iforest_example.py](examples/iforest_example.py)
- [examples/knn_example.py](examples/knn_example.py)
- [examples/lof_example.py](examples/lof_example.py)
- [examples/mcd_example.py](examples/mcd_example.py)
- [examples/ocsvm_example.py](examples/ocsvm_example.py)
- [examples/pca_example.py](examples/pca_example.py)
- [examples/sos_example.py](examples/sos_example.py)
- [pyod/version.py](pyod/version.py)

</details>



This document provides a concise introduction to using PyOD for outlier detection tasks. It covers basic installation, essential API usage patterns, and demonstrates how to quickly implement outlier detection with minimal code. For more advanced topics, refer to other sections of this documentation.

## Installation

PyOD can be installed using either pip or conda. It's recommended to use the latest version as the library is frequently updated:

```bash
pip install pyod            # standard installation
pip install --upgrade pyod  # update to the latest version
```

Alternatively, install using conda:

```bash
conda install -c conda-forge pyod
```

Sources: [README.rst:184-194]()

## Basic Workflow

The typical PyOD workflow follows a consistent pattern across all outlier detection algorithms:

```mermaid
flowchart LR
    A["Data Preparation"] --> B["Model Initialization"]
    B --> C["Model Training (fit)"]
    C --> D["Score Computation"]
    D --> E1["Decision Scores"]
    D --> E2["Binary Labels"]
    C --> F["Model Prediction"]
    F --> G1["Test Scores"]
    F --> G2["Test Labels"]
```

Sources: [README.rst:96-105](), [examples/knn_example.py:36-47]()

## Core API Usage Pattern

PyOD implements a scikit-learn compatible API. Below is the fundamental usage pattern shared by all detector models:

```python
# 1. Import a detector
from pyod.models.knn import KNN

# 2. Initialize detector with parameters
clf = KNN()

# 3. Fit the model
clf.fit(X_train)

# 4. Get results on training data
y_train_scores = clf.decision_scores_  # raw outlier scores
y_train_pred = clf.labels_  # binary labels (0: inliers, 1: outliers)

# 5. Predict on new data
y_test_scores = clf.decision_function(X_test)  # outlier scores
y_test_pred = clf.predict(X_test)  # outlier labels (0 or 1)
```

Sources: [README.rst:96-105](), [docs/api_cc.rst:3-17]()

## Detector Selection Guide

PyOD includes over 40 detection algorithms. Below is a classification of the major algorithm types and recommended starting points:

```mermaid
classDiagram
    class "PyOD Detectors" {
    }
    
    "PyOD Detectors" <|-- "Probabilistic Models"
    "PyOD Detectors" <|-- "Linear Models"
    "PyOD Detectors" <|-- "Proximity-Based"
    "PyOD Detectors" <|-- "Ensemble Methods"
    "PyOD Detectors" <|-- "Neural Networks"
    "PyOD Detectors" <|-- "Graph-Based"
    
    class "Probabilistic Models" {
        +ECOD (Recommended)
        +COPOD
        +HBOS
        +GMM
    }
    
    class "Linear Models" {
        +PCA
        +OCSVM
        +MCD
    }
    
    class "Proximity-Based" {
        +KNN
        +LOF
        +ABOD
        +COF
    }
    
    class "Ensemble Methods" {
        +IForest (Recommended)
        +LSCP
        +XGBOD (Supervised)
        +Feature Bagging
    }
    
    class "Neural Networks" {
        +AutoEncoder
        +VAE
        +DeepSVDD
    }
    
    class "Graph-Based" {
        +LUNAR
    }
```

Sources: [README.rst:343-400](), [README.rst:108-113]()

## Complete Example: KNN Outlier Detection

Below is a complete example showing how to use KNN for outlier detection, including data generation, model training, prediction, and evaluation:

```python
# Import required modules
from pyod.models.knn import KNN
from pyod.utils.data import generate_data
from pyod.utils.data import evaluate_print
from pyod.utils.example import visualize

# Generate sample data (replace with your own dataset for real applications)
X_train, X_test, y_train, y_test = generate_data(
    n_train=200,  # training sample size
    n_test=100,   # test sample size
    n_features=2, # number of features
    contamination=0.1,  # percentage of outliers
    random_state=42)

# Initialize and train KNN detector
clf = KNN()
clf.fit(X_train)

# Get predictions and scores
y_train_pred = clf.labels_  # binary labels for training data
y_train_scores = clf.decision_scores_  # outlier scores for training data

y_test_pred = clf.predict(X_test)  # binary labels for test data
y_test_scores = clf.decision_function(X_test)  # outlier scores for test data

# Evaluate performance
print("\nOn Training Data:")
evaluate_print('KNN', y_train, y_train_scores)
print("\nOn Test Data:")
evaluate_print('KNN', y_test, y_test_scores)

# Optional: Visualize results (works only for 2D data)
visualize('KNN', X_train, y_train, X_test, y_test, y_train_pred,
          y_test_pred, show_figure=True, save_figure=False)
```

Sources: [examples/knn_example.py:16-57]()

## PyOD's Core Components and Data Flow

This diagram shows how the key components of PyOD interact during the outlier detection process:

```mermaid
flowchart TB
    subgraph "Data Processing"
        Input["Input Data"] --> DataPrep["Data Preparation"]
        DataPrep --> TrainTest["Train/Test Split"]
    end
    
    subgraph "BaseDetector Framework"
        Init["Model Initialization\n(contamination, n_neighbors, etc.)"]
        Fit["fit(X)"]
        DecisionFunction["decision_function(X)"]
        Predict["predict(X)"]
        PredictProba["predict_proba(X)"]
        
        Init --> Fit
        Fit --> |"decision_scores_"| DecisionFunction
        Fit --> |"labels_"| Predict
        DecisionFunction --> |"scores"| Predict
        DecisionFunction --> |"scores"| PredictProba
    end
    
    subgraph "Evaluation"
        ROC["ROC AUC"]
        PrecisionAtN["Precision @ rank n"]
        DecisionFunction --> ROC
        DecisionFunction --> PrecisionAtN
    end
    
    TrainTest --> |"X_train"| Fit
    TrainTest --> |"X_test"| DecisionFunction
```

Sources: [docs/api_cc.rst:3-17](), [README.rst:225-232]()

## Working with Different Model Types

Here are quick examples of using different types of outlier detectors:

### Probabilistic Model (ECOD - Recommended for Beginners)

```python
from pyod.models.ecod import ECOD
clf = ECOD()  # parameter-free
clf.fit(X_train)
```

### Ensemble Model (Isolation Forest - Robust for Various Data Types)

```python
from pyod.models.iforest import IForest
clf = IForest(n_estimators=100, contamination=0.1, random_state=42)
clf.fit(X_train)
```

### Proximity-Based Model (LOF - Good for Local Patterns)

```python
from pyod.models.lof import LOF
clf = LOF(n_neighbors=20)
clf.fit(X_train)
```

### Neural Network Model (AutoEncoder - For Complex Patterns)

```python
from pyod.models.auto_encoder import AutoEncoder
clf = AutoEncoder(hidden_neurons=[10, 8, 8, 10])
clf.fit(X_train)
```

Sources: [examples/ecod_example.py](), [examples/iforest_example.py:18-40](), [examples/lof_example.py:18-39]()

## Combining Multiple Outlier Detectors

For improved performance, PyOD allows combining multiple detectors:

```mermaid
flowchart LR
    subgraph "Base Detectors"
        D1["Detector 1\n(KNN)"]
        D2["Detector 2\n(LOF)"]
        D3["Detector 3\n(IForest)"]
    end
    
    subgraph "Combination Methods"
        C1["Average"]
        C2["Maximum"]
        C3["AOM (Average of Maximum)"]
        C4["MOA (Maximum of Average)"]
        C5["Median"]
    end
    
    D1 --> |"scores"| C1
    D2 --> |"scores"| C1
    D3 --> |"scores"| C1
    
    D1 --> |"scores"| C2
    D2 --> |"scores"| C2
    D3 --> |"scores"| C2
    
    C1 --> FinalScores["Final Outlier Scores"]
    C2 --> FinalScores
    C3 --> FinalScores
    C4 --> FinalScores
    C5 --> FinalScores
```

Sources: [examples/comb_example.py:1-100]()

## Next Steps

After mastering the basics, you can explore:

1. **Using different algorithms**: Try algorithms suited to your specific data characteristics
2. **Model persistence**: Save and load trained models (see [Model Save & Load](#5.2))
3. **Acceleration techniques**: Use SUOD for handling large-scale detection tasks (see [Fast Train with SUOD](#5.1))
4. **Ensemble methods**: Combine multiple detectors for improved performance
5. **Tuning thresholds**: Set appropriate thresholds for outlier scores (see [Thresholding Outlier Scores](#4.3))

Sources: [README.rst:269-287](), [README.rst:324-337](), [README.rst:297-319]()

---

# Page: Core Architecture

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

# Page: BaseDetector Class

# BaseDetector Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyod/models/base.py](pyod/models/base.py)
- [pyod/models/feature_bagging.py](pyod/models/feature_bagging.py)

</details>



The `BaseDetector` class serves as the foundation for all outlier detection algorithms in the PyOD library. It is an abstract base class that defines the common interface and functionality shared by all detection models. Understanding this class is essential for using PyOD effectively and for developing new detection algorithms.

For information about specific model implementations that inherit from this class, see the [Models](#3) page.

## Overview

The `BaseDetector` class provides a consistent interface for all anomaly detection algorithms in PyOD, ensuring that all detectors share the same API regardless of their underlying algorithms. This standardization makes it easy to switch between different detection methods and combine them in ensemble approaches.

```mermaid
classDiagram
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
    BaseDetector <|-- ProximityBasedModels
    BaseDetector <|-- LinearModels
    BaseDetector <|-- ProbabilisticModels
    BaseDetector <|-- EnsembleMethods
    BaseDetector <|-- DeepLearningModels
    BaseDetector <|-- GraphBasedModels
    
    ProximityBasedModels <|-- KNN
    ProximityBasedModels <|-- LOF
    ProximityBasedModels <|-- ABOD
    
    LinearModels <|-- PCA
    LinearModels <|-- OCSVM
    
    ProbabilisticModels <|-- HBOS
    ProbabilisticModels <|-- COPOD
    
    EnsembleMethods <|-- FeatureBagging
    EnsembleMethods <|-- LSCP
    
    DeepLearningModels <|-- AutoEncoder
    DeepLearningModels <|-- DeepSVDD
    
    GraphBasedModels <|-- LUNAR
```

Sources: [pyod/models/base.py:28-714]()

## Key Parameters and Attributes

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| contamination | float in (0., 0.5) | 0.1 | The proportion of outliers in the data set. Used to define the threshold on the decision function. |

### Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| decision_scores_ | numpy array | The outlier scores of the training data. Higher scores indicate more abnormal instances. |
| threshold_ | float | The threshold for binary classification, calculated based on the contamination parameter. |
| labels_ | numpy array | Binary labels (0 for inliers, 1 for outliers) generated using the threshold. |

Sources: [pyod/models/base.py:32-55]()

## Core Interface

The `BaseDetector` class defines several abstract methods that all detector implementations must provide, as well as numerous concrete methods available to all detectors.

### Abstract Methods

These methods must be implemented by all detector classes:

```mermaid
sequenceDiagram
    participant User
    participant Detector as "BaseDetector Subclass"
    
    User->>Detector: initialize(contamination=0.1)
    User->>Detector: fit(X_train)
    Detector-->>User: fitted_detector
    User->>Detector: decision_function(X_test)
    Detector-->>User: anomaly_scores
```

1. **`__init__(self, contamination=0.1)`**: Constructor method that initializes the detector with the contamination parameter.
2. **`fit(self, X, y=None)`**: Trains the detector on the input data.
3. **`decision_function(self, X)`**: Computes raw anomaly scores for input samples.

Sources: [pyod/models/base.py:58-109]()

### Provided Methods

These methods are implemented in the base class and inherited by all detectors:

1. **`predict(self, X, return_confidence=False)`**: Predicts if samples are outliers (returns 0 for inliers, 1 for outliers).
2. **`predict_proba(self, X, method='linear', return_confidence=False)`**: Returns probability estimates for normal vs. outlier classes.
3. **`predict_confidence(self, X)`**: Predicts the model's confidence in its classifications.
4. **`predict_with_rejection(self, X, T=32, return_stats=False)`**: Allows rejecting low-confidence predictions.
5. **`_predict_rank(self, X, normalized=False)`**: Returns the outlyingness rank of samples.

Sources: [pyod/models/base.py:140-489]()

## Decision Score Processing

A key component of the `BaseDetector` class is the `_process_decision_scores()` method, which converts raw anomaly scores into binary labels:

```mermaid
flowchart TD
    A["decision_scores_"] --> B["Calculate threshold_\nbased on contamination"]
    B --> C["Generate binary labels_\n(scores > threshold = outliers)"]
    C --> D["Calculate statistics\nfor predict_proba"]
```

This method:
1. Sets the `threshold_` attribute based on the `contamination` parameter
2. Generates binary `labels_` by comparing `decision_scores_` with the threshold
3. Calculates statistics needed for probability estimation

Sources: [pyod/models/base.py:558-587]()

## Usage Pattern

The typical workflow for using any PyOD detector follows this pattern:

```mermaid
sequenceDiagram
    participant User
    participant Detector as "BaseDetector Subclass"
    participant Data
    
    User->>Data: load or generate data
    Data-->>User: X_train, X_test
    
    User->>Detector: initialize(contamination=0.1)
    User->>Detector: fit(X_train)
    Note over Detector: Internally calls _process_decision_scores()
    
    User->>Detector: decision_function(X_test)
    Detector-->>User: anomaly_scores
    
    User->>Detector: predict(X_test)
    Detector-->>User: binary_labels (0/1)
    
    User->>Detector: predict_proba(X_test)
    Detector-->>User: class_probabilities
```

Sources: [pyod/models/base.py:140-242]()

## Extended Functionality

### Confidence and Rejection Option

PyOD offers advanced functionality through the `BaseDetector` class that allows models to:

1. **Quantify prediction confidence**: The `predict_confidence` method estimates how consistently the model would make the same prediction if the training set was slightly perturbed.
2. **Reject unreliable predictions**: The `predict_with_rejection` method allows the detector to abstain from making predictions when confidence is too low.

```mermaid
flowchart TD
    A["prediction = predict(X)"] --> B["confidence = predict_confidence(X)"]
    B --> C{"confidence > threshold?"}
    C -->|Yes| D["Return prediction (0/1)"]
    C -->|No| E["Reject prediction (-2)"]
```

Sources: [pyod/models/base.py:244-456]()

### Scikit-Learn Compatibility

The `BaseDetector` class implements several methods to ensure compatibility with scikit-learn's API:

1. **`get_params(self, deep=True)`**: Returns the model's parameters.
2. **`set_params(self, **params)`**: Sets the model's parameters.
3. **`__repr__(self)`**: Returns a string representation of the model.

This compatibility makes PyOD detectors usable within scikit-learn pipelines and utilities.

Sources: [pyod/models/base.py:623-713]()

## Implementing New Detectors

To create a new outlier detection algorithm in PyOD, you must extend the `BaseDetector` class and implement at minimum these three abstract methods:

1. **`__init__(self, contamination=0.1, **kwargs)`**: Initialize your detector with at least the contamination parameter.
2. **`fit(self, X, y=None)`**: Train your detector on input data X.
3. **`decision_function(self, X)`**: Calculate anomaly scores for new data.

At the end of your `fit` method, you should set `self.decision_scores_` and call `self._process_decision_scores()` to generate threshold and labels.

The `FeatureBagging` class provides a good example of implementing a detector that inherits from `BaseDetector`:

Sources: [pyod/models/feature_bagging.py:84-409]()

## Conclusion

The `BaseDetector` class is the cornerstone of PyOD's architecture, providing a consistent interface across all detection algorithms while handling common functionality. By understanding this class, you gain insight into how all PyOD detectors work and how they can be used together.

For more information on the specific API that all detectors share, see [API Reference](#2.2).

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES.txt](CHANGES.txt)
- [README.rst](README.rst)
- [docs/about.rst](docs/about.rst)
- [docs/api_cc.rst](docs/api_cc.rst)
- [docs/index.rst](docs/index.rst)
- [docs/pubs.rst](docs/pubs.rst)
- [docs/pyod.models.rst](docs/pyod.models.rst)
- [docs/zreferences.bib](docs/zreferences.bib)
- [pyod/models/base.py](pyod/models/base.py)
- [pyod/models/feature_bagging.py](pyod/models/feature_bagging.py)
- [pyod/version.py](pyod/version.py)

</details>



This page documents the common Application Programming Interface (API) shared by all PyOD detector models. It provides a comprehensive reference for the core methods and attributes that are consistent across all outlier detection algorithms in PyOD, regardless of their specific implementation details.

For information about specific detection algorithms, see [Models](#3). For examples of using the API in practice, see [Quick Start](#1.2).

## Core API Concept

PyOD provides a consistent interface across all outlier detection algorithms. All detector models in PyOD inherit from the `BaseDetector` class, which defines a standard API that enables users to easily switch between different algorithms while maintaining the same code structure.

```mermaid
flowchart TD
    subgraph "Outlier Detection API Workflow"
        A["1. Initialize Detector"] --> B["2. Fit Model to Data"]
        B --> C["3. Examine Training Results"]
        C --> D["4. Score New Data"]
        D --> E["5. Get Binary Predictions"]
        
        C --> |"decision_scores_"| F["Outlier Scores"]
        C --> |"labels_"| G["Binary Labels"]
        C --> |"threshold_"| H["Decision Threshold"]
        
        D --> |"decision_function()"| I["Raw Anomaly Scores"]
        E --> |"predict()"| J["Binary Predictions"]
        E --> |"predict_proba()"| K["Outlier Probabilities"]
        E --> |"predict_confidence()"| L["Prediction Confidence"]
        E --> |"predict_with_rejection()"| M["Predictions with Rejection"]
    end
```

Sources: [pyod/models/base.py:27-457](), [README.rst:224-241]()

## BaseDetector Class and Inheritance

All detectors in PyOD inherit from the `BaseDetector` abstract base class, providing a unified interface across different algorithm types.

```mermaid
classDiagram
    BaseDetector <|-- ProximityBased
    BaseDetector <|-- LinearModel
    BaseDetector <|-- ProbabilisticModel
    BaseDetector <|-- OutlierEnsemble
    BaseDetector <|-- NeuralNetwork
    BaseDetector <|-- GraphBased
    
    class BaseDetector {
        +contamination: float
        +fit(X, y=None)
        +decision_function(X)
        +predict(X, return_confidence=False)
        +predict_proba(X, method='linear', return_confidence=False)
        +predict_confidence(X)
        +predict_with_rejection(X, T=32, return_stats=False)
        
        # Attributes after fitting
        +decision_scores_: numpy.ndarray
        +threshold_: float
        +labels_: numpy.ndarray
    }
    
    ProximityBased <|-- KNN
    ProximityBased <|-- LOF
    ProximityBased <|-- ABOD
    
    LinearModel <|-- PCA
    LinearModel <|-- OCSVM
    
    ProbabilisticModel <|-- ECOD
    ProbabilisticModel <|-- COPOD
    
    OutlierEnsemble <|-- IForest
    OutlierEnsemble <|-- FeatureBagging
    
    NeuralNetwork <|-- AutoEncoder
    NeuralNetwork <|-- DeepSVDD
    
    GraphBased <|-- LUNAR
```

Sources: [pyod/models/base.py:27-457](), [docs/index.rst:203-254]()

## Core API Methods

All detector models in PyOD implement the following core methods:

### fit(X, y=None)

Fits the detector to the training data.

**Parameters:**
- `X` : numpy array of shape (n_samples, n_features)
  - The input samples for training.
- `y` : Ignored
  - Not used in unsupervised methods, present for API consistency.

**Returns:**
- `self` : object
  - The fitted detector.

**Notes:**
- This method must be called before using any other methods.
- After fitting, attributes like `decision_scores_`, `threshold_`, and `labels_` become available.

Sources: [pyod/models/base.py:71-88]()

### decision_function(X)

Predicts raw anomaly scores for samples using the fitted detector.

**Parameters:**
- `X` : numpy array of shape (n_samples, n_features)
  - The input samples to score.

**Returns:**
- `anomaly_scores` : numpy array of shape (n_samples,)
  - The anomaly score of each input sample. Higher scores indicate more abnormal behavior.

**Notes:**
- The model must be fitted first with `fit()`.
- The specific implementation varies by algorithm, but all detectors ensure that outliers have higher scores.

Sources: [pyod/models/base.py:90-109]()

### predict(X, return_confidence=False)

Predicts if samples are outliers or inliers based on the fitted model.

**Parameters:**
- `X` : numpy array of shape (n_samples, n_features)
  - The input samples.
- `return_confidence` : boolean, optional (default=False)
  - If True, also returns the confidence of prediction.

**Returns:**
- `outlier_labels` : numpy array of shape (n_samples,)
  - Binary labels where 0 indicates inliers and 1 indicates outliers.
- `confidence` : numpy array of shape (n_samples,), optional
  - Only returned if `return_confidence` is True. Represents the model's confidence in the prediction.

**Notes:**
- Internally uses `decision_function()` and compares scores to the `threshold_` value.
- If `contamination` is a PyThresh object, it uses that for thresholding instead.

Sources: [pyod/models/base.py:140-176]()

### predict_proba(X, method='linear', return_confidence=False)

Predicts the probability of samples being outliers.

**Parameters:**
- `X` : numpy array of shape (n_samples, n_features)
  - The input samples.
- `method` : str, optional (default='linear')
  - Probability conversion method. Either 'linear' or 'unify'.
- `return_confidence` : boolean, optional (default=False)
  - If True, also returns the confidence of prediction.

**Returns:**
- `outlier_probability` : numpy array of shape (n_samples, n_classes)
  - Probability of each sample being an outlier, where n_classes is usually 2.
- `confidence` : numpy array of shape (n_samples,), optional
  - Only returned if `return_confidence` is True.

**Notes:**
- 'linear' method uses Min-max scaling to transform scores to [0,1].
- 'unify' method uses statistical normalization with error function.

Sources: [pyod/models/base.py:177-242]()

### predict_confidence(X)

Assesses the model's confidence in making the same prediction under slightly different training conditions.

**Parameters:**
- `X` : numpy array of shape (n_samples, n_features)
  - The input samples.

**Returns:**
- `confidence` : numpy array of shape (n_samples,)
  - For each observation, indicates how consistently the model would make the same prediction if the training set was perturbed. Range [0,1].

**Notes:**
- Uses a Bayesian approach to estimate prediction confidence.
- Helps identify predictions that might be sensitive to small changes in the data.

Sources: [pyod/models/base.py:244-296]()

### predict_with_rejection(X, T=32, return_stats=False, delta=0.1, c_fp=1, c_fn=1, c_r=-1)

Predicts if samples are outliers while allowing the detector to reject making predictions for uncertain cases.

**Parameters:**
- `X` : numpy array of shape (n_samples, n_features)
  - The input samples.
- `T` : int, optional (default=32)
  - Controls the rejection threshold (1-2exp(-T)).
- `return_stats` : bool, optional (default=False)
  - If True, returns additional statistics.
- `delta`, `c_fp`, `c_fn`, `c_r` : Advanced parameters for rejection statistics.

**Returns:**
- `outlier_labels` : numpy array of shape (n_samples,)
  - Labels where 0 indicates inliers, 1 indicates outliers, and -2 indicates rejection.
- Additional statistics (optional) if `return_stats` is True.

**Notes:**
- Rejection option is useful when the cost of making a wrong prediction is high.
- Provides statistical guarantees about rejection rates.

Sources: [pyod/models/base.py:298-363]()

## Key Attributes

After fitting a model, the following attributes become available:

### decision_scores_

Outlier scores of the training data. Higher scores typically indicate more abnormal samples.

- **Type**: numpy array of shape (n_samples,)
- **Created by**: `fit()` method
- **Used by**: Various methods for setting thresholds and generating reports

Sources: [pyod/models/base.py:41-44]()

### threshold_

The threshold value used for converting raw outlier scores to binary labels.

- **Type**: float
- **Created by**: `_process_decision_scores()` method
- **Used by**: `predict()` method for classification
- **Calculation**: Based on the `contamination` parameter, typically set to separate the `n_samples * contamination` most anomalous instances.

Sources: [pyod/models/base.py:45-50]()

### labels_

Binary labels of the training data where 0 indicates inliers and 1 indicates outliers.

- **Type**: numpy array of shape (n_samples,)
- **Created by**: `_process_decision_scores()` method
- **Used by**: Various evaluation methods
- **Calculation**: Determined by comparing `decision_scores_` to `threshold_`

Sources: [pyod/models/base.py:52-55]()

## Data Flow in API Methods

The following diagram illustrates how data flows through the API methods and how they relate to each other:

```mermaid
flowchart TD
    X["Input Data (X)"] --> |"fit(X)"| A["Training Process"]
    A --> B["decision_scores_"]
    B --> |"_process_decision_scores()"| C["threshold_"]
    B --> |"_process_decision_scores()"| D["labels_"]
    
    X2["New Data (X)"] --> |"decision_function(X)"| E["Raw Scores"]
    
    X2 --> |"predict(X)"| F["Binary Prediction"]
    F --> |"Uses threshold_"| C
    F --> |"Uses decision_function()"| E
    
    X2 --> |"predict_proba(X)"| G["Probability Scores"]
    G --> |"Uses decision_function()"| E
    G --> |"Applies transformation"| H["Linear or Unify Method"]
    
    X2 --> |"predict_confidence(X)"| I["Confidence Scores"]
    I --> |"Uses decision_function()"| E
    I --> |"Uses Bayesian approach"| J["Estimates Prediction Stability"]
    
    X2 --> |"predict_with_rejection(X)"| K["Predictions with Rejection"]
    K --> |"Uses predict()"| F
    K --> |"Uses predict_confidence()"| I
    K --> |"Applies rejection threshold"| L["Outputs 0, 1, or -2"]
```

Sources: [pyod/models/base.py:140-363]()

## Using the API: Typical Workflow

Below is a table summarizing the typical workflow for using a PyOD detector:

| Step | Code Example | Description |
|------|--------------|-------------|
| 1. Import | `from pyod.models.knn import KNN` | Import a specific detector class |
| 2. Initialize | `clf = KNN(contamination=0.1)` | Create a detector with parameters |
| 3. Fit | `clf.fit(X_train)` | Train the detector on data |
| 4. Access training results | `y_train_scores = clf.decision_scores_`<br>`y_train_pred = clf.labels_` | Get scores/labels from training |
| 5. Score new data | `y_test_scores = clf.decision_function(X_test)` | Get anomaly scores for new data |
| 6. Get predictions | `y_test_pred = clf.predict(X_test)` | Get binary predictions (0/1) |
| 7. Get probabilities | `y_test_proba = clf.predict_proba(X_test)` | Get outlier probabilities |
| 8. Get confidence | `y_test_conf = clf.predict_confidence(X_test)` | Get prediction confidence |

Sources: [README.rst:97-105](), [README.rst:450-477]()

## Parameter: contamination

One of the most important parameters shared across all PyOD detectors is `contamination`:

- **Definition**: The expected proportion of outliers in the data
- **Valid values**: (0.0, 0.5]
- **Default**: 0.1
- **Usage**: Determines the threshold for separating inliers and outliers
- **Advanced usage**: Can be a PyThresh object for automatic thresholding

Sources: [pyod/models/base.py:33-38](), [pyod/models/base.py:58-68]()

## Advanced API Features

### Using Automatic Thresholding

Instead of specifying a fixed contamination value, PyOD supports automatic thresholding methods through PyThresh:

```python
from pyod.models.knn import KNN
from pyod.models.thresholds import FILTER

# Use automatic thresholding
clf = KNN(contamination=FILTER())
```

Sources: [README.rst:330-335]()

### Handling Uncertain Predictions

The `predict_with_rejection` method allows detectors to abstain from making predictions when uncertain:

```python
# Predict with rejection option
y_pred = clf.predict_with_rejection(X_test)
# -2 indicates rejected predictions (too uncertain)
```

Sources: [pyod/models/base.py:298-363]()

## Implementing New Detectors

When implementing a new detector in PyOD, at minimum you must:

1. Inherit from `BaseDetector`
2. Implement the abstract methods:
   - `__init__` (with at least contamination parameter)
   - `fit`
   - `decision_function`

The remaining methods (`predict`, `predict_proba`, etc.) are inherited from `BaseDetector` and don't need to be overridden unless custom behavior is needed.

Sources: [pyod/models/base.py:27-109]()

---

# Page: Models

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

# Page: Proximity-Based Models

# Proximity-Based Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/abod_example.py](examples/abod_example.py)
- [examples/cblof_example.py](examples/cblof_example.py)
- [examples/comb_example.py](examples/comb_example.py)
- [examples/feature_bagging_example.py](examples/feature_bagging_example.py)
- [examples/hbos_example.py](examples/hbos_example.py)
- [examples/iforest_example.py](examples/iforest_example.py)
- [examples/knn_example.py](examples/knn_example.py)
- [examples/lof_example.py](examples/lof_example.py)
- [examples/mcd_example.py](examples/mcd_example.py)
- [examples/ocsvm_example.py](examples/ocsvm_example.py)
- [examples/pca_example.py](examples/pca_example.py)
- [examples/sod_example.py](examples/sod_example.py)
- [examples/sos_example.py](examples/sos_example.py)
- [pyod/models/abod.py](pyod/models/abod.py)
- [pyod/models/combination.py](pyod/models/combination.py)
- [pyod/models/hbos.py](pyod/models/hbos.py)
- [pyod/models/iforest.py](pyod/models/iforest.py)
- [pyod/models/knn.py](pyod/models/knn.py)
- [pyod/models/lof.py](pyod/models/lof.py)
- [pyod/models/ocsvm.py](pyod/models/ocsvm.py)
- [pyod/models/sod.py](pyod/models/sod.py)
- [pyod/test/test_cof.py](pyod/test/test_cof.py)
- [pyod/test/test_mad.py](pyod/test/test_mad.py)
- [pyod/test/test_sod.py](pyod/test/test_sod.py)
- [pyod/test/test_sos.py](pyod/test/test_sos.py)

</details>



Proximity-Based Models in PyOD are a family of outlier detection algorithms that rely on distance or spatial relationships between data points to identify anomalies. These models operate on the principle that outliers are data points that are distant from or have unusual proximity relationships with other points in the dataset.

This page documents the key proximity-based outlier detection algorithms implemented in PyOD, their underlying principles, and their usage patterns. For information about other model categories like probabilistic models or deep learning-based outlier detection, see corresponding sections in the Models overview [Models](#3).

## Key Proximity-Based Models in PyOD

PyOD implements several proximity-based outlier detection algorithms, each with unique characteristics:

| Model | Description | Key Feature |
|-------|-------------|-------------|
| KNN | k-Nearest Neighbors | Uses distance to k neighbors as outlier score |
| LOF | Local Outlier Factor | Compares local density of points for detection |
| ABOD | Angle-Based Outlier Detection | Uses angle variance for outlier detection |
| COF | Connectivity-based Outlier Factor | Considers chain of nearest neighbors |
| SOD | Subspace Outlier Detection | Detects outliers in relevant subspaces |

Sources: `pyod/models/knn.py`, `pyod/models/lof.py`, `pyod/models/abod.py`, `pyod/models/sod.py`

## Model Architecture and Inheritance

All proximity-based models in PyOD inherit from the BaseDetector class, providing a consistent interface across all models.

### Proximity Models Class Hierarchy

```mermaid
classDiagram
    BaseDetector <|-- KNN
    BaseDetector <|-- LOF
    BaseDetector <|-- ABOD
    BaseDetector <|-- COF
    BaseDetector <|-- SOD

    class BaseDetector {
        +contamination: float
        +fit(X, y=None)
        +decision_function(X)
        +predict(X)
        +predict_proba(X)
        +_process_decision_scores()
    }

    class KNN {
        +n_neighbors: int
        +method: str
        +metric: str
        +_get_dist_by_method()
    }

    class LOF {
        +n_neighbors: int
        +algorithm: str
        +metric: str
    }

    class ABOD {
        +n_neighbors: int
        +method: str
        +_fit_fast()
        +_fit_default()
        +_wcos()
    }

    class COF {
        +n_neighbors: int
        +method: str
    }

    class SOD {
        +n_neighbors: int
        +ref_set: int
        +alpha: float
        +_snn()
    }
```

Sources: `pyod/models/knn.py`, `pyod/models/lof.py`, `pyod/models/abod.py`, `pyod/models/sod.py`

## Algorithm Mechanics

### KNN (k-Nearest Neighbors)

KNN calculates the distance between a point and its k-nearest neighbors to determine outlier scores.

```mermaid
flowchart TD
    A["Input Data X"] --> B["Find k-Nearest Neighbors"]
    B --> C["Calculate Distances to Neighbors"]
    C --> D{{"Scoring Method?"}}
    D -- "largest" --> E["Use distance to kth neighbor"]
    D -- "mean" --> F["Use average of all k distances"]
    D -- "median" --> G["Use median of all k distances"]
    E --> H["Outlier Score"]
    F --> H
    G --> H
    H --> I["Apply Threshold"]
    I --> J["Outlier Labels"]
```

KNN supports three different scoring methods:
- **largest**: Uses the distance to the kth neighbor as the outlier score
- **mean**: Uses the average distance to all k neighbors
- **median**: Uses the median of distances to all k neighbors

The implementation leverages scikit-learn's NearestNeighbors for efficient nearest neighbor search.

Sources: `pyod/models/knn.py:141-278`, `examples/knn_example.py`

### LOF (Local Outlier Factor)

LOF measures the local deviation of density of a point with respect to its neighbors, identifying points with significantly lower density than their neighbors as outliers.

```mermaid
flowchart TD
    A["Input Data X"] --> B["Calculate k-Distance for each point"]
    B --> C["Compute Reachability Distance"]
    C --> D["Calculate Local Reachability Density (LRD)"]
    D --> E["Compute LOF Score (ratio of neighbor LRDs to point's LRD)"]
    E --> F["Invert LOF Scores"]
    F --> G["Apply Threshold"]
    G --> H["Outlier Labels"]
```

In PyOD, LOF is implemented as a wrapper around scikit-learn's LocalOutlierFactor with additional functionalities, particularly ensuring that higher scores consistently indicate outliers.

Sources: `pyod/models/lof.py:19-219`, `examples/lof_example.py`

### ABOD (Angle-Based Outlier Detection)

ABOD uses the variance of angles between pairs of points to detect outliers, based on the principle that points in sparse regions (potential outliers) have a smaller variance of angles.

```mermaid
flowchart TD
    A["Input Data X"] --> B{{"Method?"}}
    B -- "default" --> C["Consider All Points"]
    B -- "fast" --> D["Consider Only k-Nearest Neighbors"]
    C --> E["For each point i"]
    D --> E
    E --> F["Calculate angles between pairs of vectors to point i"]
    F --> G["Compute variance of weighted cosine angles"]
    G --> H["Low variance = Higher Outlier Score"]
    H --> I["Apply Threshold"]
    I --> J["Outlier Labels"]
```

ABOD offers two variants:
- **default**: Uses all training points (O(n³) complexity)
- **fast**: Only considers k-nearest neighbors (O(n²) complexity)

The weighted cosine calculation is optimized using Numba for performance.

Sources: `pyod/models/abod.py:22-308`, `examples/abod_example.py`

### SOD (Subspace Outlier Detection)

SOD detects outliers in varying subspaces of high-dimensional data, making it particularly effective for high-dimensional datasets where outliers may only be visible in specific subspaces.

```mermaid
flowchart TD
    A["Input Data X"] --> B["Calculate Shared Nearest Neighbors (SNN)"]
    B --> C["For each point"]
    C --> D["Identify Reference Set from SNN"]
    D --> E["Determine Relevant Subspace"]
    E --> F["Calculate Outlier Score in Relevant Subspace"]
    F --> G["Apply Threshold"]
    G --> H["Outlier Labels"]
```

SOD works by:
1. Finding shared nearest neighbors using the SNN function
2. For each point, creating a reference set of similar points
3. Identifying the relevant subspace based on variance
4. Calculating outlier scores based on deviation in this subspace

Sources: `pyod/models/sod.py:16-199`, `examples/sod_example.py`

## Common Interface and Usage

All proximity-based models in PyOD share a consistent API inherited from BaseDetector:

### Key Parameters

Most proximity-based models accept these common parameters:

- **contamination**: Proportion of outliers in the dataset (default=0.1)
- **n_neighbors**: Number of neighbors to consider
- **metric**: Distance metric to use (default='minkowski')

Each model also has algorithm-specific parameters:
- **KNN**: method ('largest', 'mean', 'median')
- **ABOD**: method ('fast', 'default')
- **SOD**: ref_set, alpha

### Usage Pattern

The typical usage pattern for all proximity-based models follows this workflow:

```mermaid
sequenceDiagram
    participant User
    participant Model as Proximity Model
    
    User->>Model: Initialize model with parameters
    User->>Model: fit(X_train)
    Model-->>Model: Internal calculations
    Model-->>User: Fitted model
    
    User->>Model: decision_function(X_test)
    Model-->>User: Outlier scores
    
    User->>Model: predict(X_test)
    Model-->>User: Binary labels (0: inliers, 1: outliers)
    
    User->>Model: predict_proba(X_test)
    Model-->>User: Probability of being outlier
```

Example code for using KNN:

```python
from pyod.models.knn import KNN
from pyod.utils.data import generate_data

# Generate sample data
X_train, X_test, y_train, y_test = generate_data(n_train=200, n_test=100, contamination=0.1)

# Create and train detector
clf = KNN(n_neighbors=5, method='largest')
clf.fit(X_train)

# Get predictions
y_test_pred = clf.predict(X_test)  # Binary labels (0: inliers, 1: outliers)
y_test_scores = clf.decision_function(X_test)  # Outlier scores
```

Sources: `examples/knn_example.py`, `examples/lof_example.py`, `examples/abod_example.py`, `examples/sod_example.py`

## Performance Considerations

The computational complexity of proximity-based models varies significantly:

| Model | Time Complexity | Space Complexity | Best Use Case |
|-------|-----------------|------------------|---------------|
| KNN | O(n²) or O(n log n) with tree | O(n) | Small to medium datasets |
| LOF | Similar to KNN | O(n) | Datasets with varying densities |
| ABOD (default) | O(n³) | O(n²) | Small datasets, complex outliers |
| ABOD (fast) | O(n²) | O(n) | Medium datasets, complex outliers |
| SOD | O(n²) | O(n) | High-dimensional data |

Recommendations:
- For large datasets, prefer KNN or LOF with tree-based neighbor search
- For high-dimensional data, SOD is often more effective
- For complex outliers that aren't distinct in Euclidean space, ABOD may perform better

Sources: `pyod/models/knn.py`, `pyod/models/abod.py:140-224`, `pyod/models/sod.py:174-199`

## Model Selection and Combination

Proximity-based models can be combined using ensemble methods in PyOD to improve performance:

```mermaid
flowchart TD
    A["Input Data"] --> B["KNN Model"]
    A --> C["LOF Model"]
    A --> D["ABOD Model"]
    B --> E["Score 1"]
    C --> F["Score 2"]
    D --> G["Score 3"]
    E --> H["Combination Method"]
    F --> H
    G --> H
    H --> I["Average"]
    H --> J["Maximum"]
    H --> K["AOM (Average of Maximums)"]
    H --> L["MOA (Maximum of Averages)"]
    I --> M["Final Decision"]
    J --> M
    K --> M
    L --> M
```

PyOD provides several score combination methods in the `combination` module:
- **average**: Average of all detector scores
- **maximization**: Maximum score across detectors
- **aom**: Average of Maximum (divides detectors into subgroups)
- **moa**: Maximum of Average (complementary to AOM)

Sources: `pyod/models/combination.py:21-177`, `examples/comb_example.py`

## Conclusion

Proximity-based models form a fundamental category of outlier detection algorithms in PyOD. They offer interpretable results and work well across a variety of datasets. The choice of specific model depends on the dataset characteristics, computational constraints, and the nature of outliers being detected.

For complex datasets, considering a combination of proximity-based models or exploring other model categories like probabilistic models or deep learning-based models may yield better results.

---

# Page: Linear Models

# Linear Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/abod_example.py](examples/abod_example.py)
- [examples/cblof_example.py](examples/cblof_example.py)
- [examples/comb_example.py](examples/comb_example.py)
- [examples/feature_bagging_example.py](examples/feature_bagging_example.py)
- [examples/hbos_example.py](examples/hbos_example.py)
- [examples/iforest_example.py](examples/iforest_example.py)
- [examples/knn_example.py](examples/knn_example.py)
- [examples/lof_example.py](examples/lof_example.py)
- [examples/mcd_example.py](examples/mcd_example.py)
- [examples/ocsvm_example.py](examples/ocsvm_example.py)
- [examples/pca_example.py](examples/pca_example.py)
- [examples/sos_example.py](examples/sos_example.py)
- [pyod/models/abod.py](pyod/models/abod.py)
- [pyod/models/combination.py](pyod/models/combination.py)
- [pyod/models/hbos.py](pyod/models/hbos.py)
- [pyod/models/iforest.py](pyod/models/iforest.py)
- [pyod/models/knn.py](pyod/models/knn.py)
- [pyod/models/lof.py](pyod/models/lof.py)
- [pyod/models/ocsvm.py](pyod/models/ocsvm.py)

</details>



## Purpose and Scope

This document covers the linear model-based outlier detection methods implemented in the PyOD library. Linear models in PyOD use linear transformations, projection techniques, or statistical approaches to identify anomalies in multivariate data. This page describes the theory, implementation, and usage of key linear models including PCA, OCSVM, and MCD.

For proximity-based outlier detection methods like KNN and LOF, see [Proximity-Based Models](#3.1). For probabilistic approaches, see [Probabilistic Models](#3.3).

## Overview of Linear Models in PyOD

Linear models in PyOD represent a class of outlier detection algorithms that typically project data into a different space or use statistical measures to identify anomalies. These models generally assume that normal data follows a specific distribution or lies in a specific subspace, while outliers deviate from this structure.

```mermaid
graph TD
    subgraph "Linear Models"
        BaseDet["BaseDetector"]
        PCA["PCA<br/>(Principal Component Analysis)"]
        OCSVM["OCSVM<br/>(One-Class SVM)"]
        MCD["MCD<br/>(Minimum Covariance Determinant)"]
        
        BaseDet --> PCA
        BaseDet --> OCSVM
        BaseDet --> MCD
    end
    
    subgraph "Key Features"
        F1["Dimensionality Reduction"]
        F2["Decision Boundaries"]
        F3["Statistical Distribution"]
        F4["Subspace Projection"]
        F5["Robust Estimation"]
    end
    
    PCA --> F1
    PCA --> F4
    OCSVM --> F2
    MCD --> F3
    MCD --> F5
```

Sources: [pyod/models/ocsvm.py:16-229](), [examples/pca_example.py:1-59](), [examples/mcd_example.py:1-58]()

## Key Linear Models

### PCA (Principal Component Analysis)

PCA detects outliers by measuring the reconstruction error when projecting data to and from a lower-dimensional space. Normal observations with small reconstruction errors are well-represented in the principal component subspace, while outliers typically have larger reconstruction errors.

```mermaid
flowchart TB
    subgraph "PCA Outlier Detection"
        direction TB
        Data["Input Data X"] --> PCA_Transform["Project to Lower<br/>Dimensional Space"]
        PCA_Transform --> Reconstruction["Reconstruct Data"]
        Reconstruction --> Error["Calculate<br/>Reconstruction Error"]
        Error --> Scores["Outlier Scores"]
    end
```

Sources: [examples/pca_example.py:18-38]()

**Key Parameters:**
- `n_components`: Number of principal components to keep for projection
- `contamination`: Expected proportion of outliers in the dataset
- `svd_solver`: Method for computing the SVD ('auto', 'full', 'arpack', 'randomized')

**Usage Example:**
```python
# Initialize PCA detector
clf = PCA(n_components=3)
# Fit the model on training data
clf.fit(X_train)
# Get outlier scores for test data
scores = clf.decision_function(X_test)
```

Sources: [examples/pca_example.py:37-47]()

### OCSVM (One-Class Support Vector Machine)

OCSVM is a boundary-based method that learns a decision function to separate the majority of data points from the origin in feature space. It creates a hyperplane that maximizes the distance from the origin to the closest data points.

```mermaid
flowchart TD
    subgraph "OCSVM Outlier Detection"
        direction TB
        Data["Input Data X"] --> Transform["Kernel<br/>Transformation"]
        Transform --> Boundary["Learn Decision<br/>Boundary"]
        Boundary --> Score["Calculate Distance<br/>to Boundary"]
        Score --> Labels["Outlier Scores"]
    end
```

Sources: [pyod/models/ocsvm.py:16-230]()

**Key Parameters:**
- `kernel`: Kernel type ('linear', 'poly', 'rbf', 'sigmoid')
- `nu`: An upper bound on the fraction of training errors and a lower bound of the fraction of support vectors
- `gamma`: Kernel coefficient for 'rbf', 'poly', and 'sigmoid'
- `contamination`: Expected proportion of outliers in the dataset

**Usage Example:**
```python
# Initialize OCSVM detector
clf = OCSVM(kernel='rbf', nu=0.1)
# Fit the model on training data
clf.fit(X_train)
# Get outlier scores for test data
scores = clf.decision_function(X_test)
```

Sources: [pyod/models/ocsvm.py:114-169](), [examples/ocsvm_example.py:37-47]()

### MCD (Minimum Covariance Determinant)

MCD is a robust estimator of multivariate location and scatter. It identifies outliers by finding the subset of observations whose covariance matrix has the smallest determinant, effectively ignoring potential outliers during covariance estimation.

```mermaid
flowchart TD
    subgraph "MCD Outlier Detection"
        direction TB
        Data["Input Data X"] --> Subset["Find Optimal Subset<br/>of Points"]
        Subset --> Estimate["Estimate Robust<br/>Covariance"]
        Estimate --> Distance["Calculate<br/>Mahalanobis Distance"]
        Distance --> Scores["Outlier Scores"]
    end
```

Sources: [examples/mcd_example.py:1-58]()

**Key Parameters:**
- `support_fraction`: Proportion of data points to be included in the support
- `contamination`: Expected proportion of outliers in the dataset
- `random_state`: Random seed for reproducibility

**Usage Example:**
```python
# Initialize MCD detector
clf = MCD()
# Fit the model on training data
clf.fit(X_train)
# Get outlier scores for test data
scores = clf.decision_function(X_test)
```

Sources: [examples/mcd_example.py:37-47]()

## Implementation Architecture

PyOD implements linear models as wrappers around scikit-learn implementations, adding standardized functionality for outlier detection. All linear models inherit from the `BaseDetector` class, ensuring a consistent API.

```mermaid
classDiagram
    class BaseDetector {
        +contamination: float
        +fit(X, y=None)
        +decision_function(X)
        +predict(X)
        +predict_proba(X)
        +_process_decision_scores()
    }
    
    class PCA {
        +n_components: int
        +whitening: bool
        +svd_solver: str
        +fit(X, y=None)
        +decision_function(X)
    }
    
    class OCSVM {
        +kernel: str
        +nu: float
        +gamma: float
        +detector_: OneClassSVM
        +fit(X, y=None)
        +decision_function(X)
    }
    
    class MCD {
        +support_fraction: float
        +fit(X, y=None)
        +decision_function(X)
    }
    
    BaseDetector <|-- PCA
    BaseDetector <|-- OCSVM
    BaseDetector <|-- MCD
```

Sources: [pyod/models/ocsvm.py:16-231]()

## Common Workflow

All linear models in PyOD follow a consistent workflow pattern, making them interchangeable within applications.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Model as "Linear Model (PCA/OCSVM/MCD)"
    participant Base as "BaseDetector Methods"
    
    User->>Model: Initialize with parameters
    User->>Model: fit(X_train)
    Model->>Base: _set_n_classes(y)
    Model->>Model: Train internal model
    Model->>Base: _process_decision_scores()
    User->>Model: decision_function(X_test)
    Model-->>User: Return outlier scores
    User->>Model: predict(X_test)
    Model-->>User: Return binary labels (0/1)
```

Sources: [pyod/models/ocsvm.py:129-192](), [examples/pca_example.py:37-47](), [examples/ocsvm_example.py:37-47](), [examples/mcd_example.py:37-47]()

## Comparison of Linear Models

The following table compares the key characteristics of linear models in PyOD:

| Model | Principle | Strengths | Limitations | Computational Complexity |
|-------|-----------|-----------|------------|--------------------------|
| PCA   | Reconstruction error in principal component space | Works well with high-dimensional data; Fast computation | Assumes linear structure; Sensitive to scaling | O(min(n²d, nd²)) |
| OCSVM | Decision boundary in kernel space | Can model complex non-linear relationships; Adaptable to different data distributions | Sensitive to parameter selection; Can be computationally expensive | O(n²) to O(n³) depending on kernel |
| MCD   | Robust estimation of covariance | Robust to outliers in training data; Works well for multivariate normal data | Needs sufficient samples; Less effective for high-dimensional data | O(n²d) |

Where n = number of samples and d = number of features

Sources: [pyod/models/ocsvm.py:16-230](), [examples/pca_example.py:1-59](), [examples/mcd_example.py:1-58]()

## Usage Considerations

When using linear models for outlier detection, consider the following:

1. **Data Preprocessing**: Most linear models perform better with standardized data (zero mean, unit variance)

2. **Model Selection**:
   - Use PCA when data is high-dimensional and follows linear subspace structure
   - Use OCSVM when data might have non-linear structure and a clear boundary is expected
   - Use MCD when data follows multivariate normal distribution with some contamination

3. **Parameter Tuning**:
   - For PCA: Select appropriate `n_components` to capture sufficient variance
   - For OCSVM: Kernel type and parameters significantly impact performance
   - For MCD: Adjust `support_fraction` based on expected outlier proportion

4. **Performance Evaluation**: Use metrics like ROC AUC for model comparison, as implemented in PyOD's evaluation utilities.

Sources: [examples/ocsvm_example.py:50-54](), [examples/pca_example.py:50-54](), [examples/mcd_example.py:50-54]()

## Integration with Other PyOD Components

Linear models can be integrated with other PyOD components for enhanced performance:

1. **Ensemble Methods**: Linear models can be combined with other detectors using PyOD's ensemble frameworks like Feature Bagging, SUOD, and LSCP

2. **Score Combination**: Outputs from multiple linear models can be combined using methods from the `combination` module:
   - Average
   - Weighted Average
   - Maximization
   - AOM (Average of Maximums)
   - MOA (Maximum of Averages)

```mermaid
graph TD
    subgraph "Combination Pipeline"
        direction LR
        PCA_Det["PCA Detector"]
        OCSVM_Det["OCSVM Detector"]
        MCD_Det["MCD Detector"]
        
        X["Input Data"] --> PCA_Det
        X --> OCSVM_Det
        X --> MCD_Det
        
        PCA_Det --> S1["Scores_1"]
        OCSVM_Det --> S2["Scores_2"]
        MCD_Det --> S3["Scores_3"]
        
        S1 --> Combine["Combination Method<br/>(average, maximization, etc.)"]
        S2 --> Combine
        S3 --> Combine
        
        Combine --> Final["Final Outlier Scores"]
    end
```

Sources: [pyod/models/combination.py:1-178](), [examples/comb_example.py:76-100]()

---

# Page: Probabilistic Models

# Probabilistic Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/abod_example.py](examples/abod_example.py)
- [examples/cblof_example.py](examples/cblof_example.py)
- [examples/comb_example.py](examples/comb_example.py)
- [examples/copod_example.py](examples/copod_example.py)
- [examples/feature_bagging_example.py](examples/feature_bagging_example.py)
- [examples/hbos_example.py](examples/hbos_example.py)
- [examples/iforest_example.py](examples/iforest_example.py)
- [examples/knn_example.py](examples/knn_example.py)
- [examples/lof_example.py](examples/lof_example.py)
- [examples/mcd_example.py](examples/mcd_example.py)
- [examples/ocsvm_example.py](examples/ocsvm_example.py)
- [examples/pca_example.py](examples/pca_example.py)
- [examples/sos_example.py](examples/sos_example.py)
- [pyod/models/abod.py](pyod/models/abod.py)
- [pyod/models/combination.py](pyod/models/combination.py)
- [pyod/models/copod.py](pyod/models/copod.py)
- [pyod/models/ecod.py](pyod/models/ecod.py)
- [pyod/models/hbos.py](pyod/models/hbos.py)
- [pyod/models/iforest.py](pyod/models/iforest.py)
- [pyod/models/knn.py](pyod/models/knn.py)
- [pyod/models/lof.py](pyod/models/lof.py)
- [pyod/models/ocsvm.py](pyod/models/ocsvm.py)
- [pyod/test/test_copod.py](pyod/test/test_copod.py)
- [pyod/test/test_lmdd.py](pyod/test/test_lmdd.py)

</details>



## Purpose and Overview

This document covers probabilistic outlier detection models in PyOD, which use statistical distributions and probability theory to identify anomalies. Unlike proximity-based methods that rely on distances or linear models that use geometric properties, probabilistic models focus on the likelihood or probability densities of data points. They are generally efficient, interpretable, and require minimal parameter tuning.

The key probabilistic models in PyOD are:
- HBOS (Histogram-based Outlier Detection)
- COPOD (Copula Based Outlier Detector) 
- ECOD (Empirical Cumulative Distribution Functions-based Outlier Detection)
- SOS (Stochastic Outlier Selection)

## Architecture and Workflow

All probabilistic models in PyOD inherit from the BaseDetector class and follow the standard PyOD API.

#### Probabilistic Models in PyOD Architecture

```mermaid
graph TD
    BaseDetector[BaseDetector] --> Probabilistic["Probabilistic Models"]
    BaseDetector --> Proximity["Proximity-Based Models"]
    BaseDetector --> Linear["Linear Models"]
    BaseDetector --> Ensemble["Ensemble Methods"]
    BaseDetector --> DeepLearning["Deep Learning Models"]
    
    Probabilistic --> HBOS["HBOS"]
    Probabilistic --> COPOD["COPOD"]
    Probabilistic --> ECOD["ECOD"]
    Probabilistic --> SOS["SOS"]
```

Sources: [pyod/models/hbos.py]()), [pyod/models/copod.py]()), [pyod/models/ecod.py]())

#### Standard Workflow for Probabilistic Models

```mermaid
sequenceDiagram
    participant User
    participant Model as "Probabilistic Model"
    participant Data as "Data Processing"
    participant Scoring as "Score Calculation"
    
    User->>Model: Initialize(contamination)
    User->>Model: fit(X_train)
    Model->>Data: Extract distribution information
    Model->>Scoring: Calculate outlier scores
    Model-->>User: Fitted model
    
    User->>Model: decision_function(X_test)
    Model->>Data: Process test data
    Model->>Scoring: Calculate test outlier scores
    Model-->>User: Outlier scores
    
    User->>Model: predict(X_test)
    Model->>Scoring: Apply threshold to scores
    Model-->>User: Binary labels (0/1)
```

Sources: [pyod/models/base.py]()), [examples/hbos_example.py:38-47]()), [examples/copod_example.py:38-50]())

## HBOS (Histogram-based Outlier Detection)

HBOS is an efficient unsupervised method that assumes feature independence and calculates outlier scores based on histogram densities.

### Algorithm Overview

```mermaid
graph TD
    Data["Input Data"] --> Split["Split by Dimensions"]
    Split --> Histograms["Build Histograms"]
    Histograms --> BinScores["Calculate Bin Densities"]
    BinScores --> LogScores["Log Transform Densities"]
    LogScores --> Combine["Sum Across Dimensions"]
    Combine --> InvertScores["Invert Scores"]
    InvertScores --> Scores["Final Outlier Scores"]
```

Sources: [pyod/models/hbos.py:83-147]()), [pyod/models/hbos.py:268-301]())

### Key Parameters

- `n_bins`: int or 'auto', default=10
  - Number of bins for histograms
  - 'auto' uses Birge-Rozenblac method for optimal bin selection
- `alpha`: float in (0, 1), default=0.1
  - Regularizer for preventing overflow in log transformation
- `tol`: float in (0, 1), default=0.5
  - Parameter for handling samples falling outside the bins
- `contamination`: float in (0, 0.5), default=0.1
  - Expected proportion of outliers

### Implementation Details

HBOS builds a histogram for each feature and calculates the outlier score as the negative log of the bin height (density). Points in low-density bins receive higher outlier scores. The final score is the sum across all dimensions.

Two versions are supported:
1. Static number of bins: uses the same number for all features
2. Automatic bin selection: uses Birge-Rozenblac method to determine optimal bin count per feature

The implementation includes optimized scoring functions using Numba for performance:
- `_calculate_outlier_scores`: For fixed bin counts
- `_calculate_outlier_scores_auto`: For automatic bin selection

Sources: [pyod/models/hbos.py:19-35]()), [pyod/models/hbos.py:74-82]()), [pyod/models/hbos.py:183-266]()), [pyod/models/hbos.py:268-351]())

### Example Usage

```python
from pyod.models.hbos import HBOS

# Initialize with default parameters
clf = HBOS()
# Or with custom parameters
# clf = HBOS(n_bins='auto', alpha=0.1, tol=0.5, contamination=0.1)

# Fit the model
clf.fit(X_train)

# Get outlier scores
scores = clf.decision_function(X_test)

# Get binary labels (0: inliers, 1: outliers)
labels = clf.predict(X_test)
```

Sources: [examples/hbos_example.py:38-48]())

## COPOD (Copula Based Outlier Detector)

COPOD is a parameter-free outlier detection algorithm based on empirical copula models. It transforms data using empirical cumulative distribution functions (ECDF) to identify outliers.

### Algorithm Overview

```mermaid
graph TD
    Data["Input Data"] --> Split["Split by Dimensions"]
    Split --> LeftECDF["Compute Left-tail ECDF"]
    Split --> RightECDF["Compute Right-tail ECDF"]
    LeftECDF --> LogLeft["Negative Log Transform"]
    RightECDF --> LogRight["Negative Log Transform"]
    LogLeft --> SkewCheck["Apply Skewness Adjustment"]
    LogRight --> SkewCheck
    SkewCheck --> MaxOrAvg["Take Maximum/Average"]
    MaxOrAvg --> Sum["Sum Across Dimensions"]
    Sum --> Scores["Outlier Scores"]
```

Sources: [pyod/models/copod.py:112-147]()), [pyod/models/copod.py:149-201]())

### Key Parameters

- `contamination`: float in (0, 0.5), default=0.1
  - Expected proportion of outliers
- `n_jobs`: int, default=1
  - Number of parallel jobs for computation
  - -1 uses all available cores

### Implementation Details

COPOD works by:
1. Computing empirical CDF (ECDF) values for each data point in each dimension
2. Taking the negative log of these values to get tail probabilities
3. Handling both left and right tails of the distribution
4. Applying skewness-based adjustment to improve detection
5. Combining scores across dimensions

The model has a parallel implementation for faster processing on high-dimensional data using the `n_jobs` parameter.

One unique feature is the `explain_outlier` method that visualizes dimensional contributions to outlier scores, making results more interpretable.

Sources: [pyod/models/copod.py:21-49]()), [pyod/models/copod.py:52-88]()), [pyod/models/copod.py:203-287]())

### Example Usage

```python
from pyod.models.copod import COPOD

# Initialize the detector
clf = COPOD(contamination=0.1)
# Or with parallel processing
# clf = COPOD(contamination=0.1, n_jobs=-1)

# Fit the model
clf.fit(X_train)

# Get outlier scores
scores = clf.decision_function(X_test)

# Get binary labels
labels = clf.predict(X_test)

# Explain why a specific point is an outlier
clf.explain_outlier(ind=5, feature_names=['feature1', 'feature2'])
```

Sources: [examples/copod_example.py:38-50]()), [pyod/models/copod.py:203-287]())

## ECOD (Empirical Cumulative Distribution Functions-based Outlier Detection)

ECOD is similar to COPOD but with differences in how it calculates final scores. It also uses empirical CDFs but has a different approach to combining and maximizing scores.

### Algorithm Overview

```mermaid
graph TD
    Data["Input Data"] --> Split["Split by Dimensions"]
    Split --> LeftECDF["Compute Left-tail ECDF"]
    Split --> RightECDF["Compute Right-tail ECDF"]
    LeftECDF --> LogLeft["Negative Log Transform"]
    RightECDF --> LogRight["Negative Log Transform"]
    LogLeft --> SkewAdj["Apply Skewness Factor"]
    LogRight --> SkewAdj
    SkewAdj --> MaxLR["Take Maximum(Left, Right)"]
    MaxLR --> MaxSkew["Max(SkewScore, MaxLR)"]
    MaxSkew --> Sum["Sum Across Dimensions"]
    Sum --> Scores["Outlier Scores"]
```

Sources: [pyod/models/ecod.py:114-147]()), [pyod/models/ecod.py:149-209]())

### Key Parameters

- `contamination`: float in (0, 0.5), default=0.1
  - Expected proportion of outliers
- `n_jobs`: int, default=1
  - Number of parallel jobs for computation

### Implementation Details

ECOD differs from COPOD in these key aspects:
1. Different strategy for combining left and right tail scores using `maximum()` instead of weighted averaging
2. Uses a two-step maximum operation:
   - First between left and right tail scores
   - Then between this maximum and the skewness-adjusted score
3. May perform better on skewed distributions

Like COPOD, ECOD provides the `explain_outlier` method for interpretability.

Sources: [pyod/models/ecod.py:53-92]()), [pyod/models/ecod.py:139-147]()), [pyod/models/ecod.py:211-295]())

### Example Usage

```python
from pyod.models.ecod import ECOD

# Initialize the detector
clf = ECOD(contamination=0.1)

# Fit the model
clf.fit(X_train)

# Get outlier scores
scores = clf.decision_function(X_test)

# Get binary labels
labels = clf.predict(X_test)
```

Sources: [pyod/models/ecod.py:90-113]())

## SOS (Stochastic Outlier Selection)

SOS is a probabilistic outlier detection method that calculates the probability of a point being an outlier based on stochastic neighbor selection.

### Example Usage

```python
from pyod.models.sos import SOS

# Initialize the detector
clf = SOS(contamination=0.1)

# Fit the model
clf.fit(X_train)

# Get outlier scores
scores = clf.decision_function(X_test)

# Get binary labels
labels = clf.predict(X_test)
```

Sources: [examples/sos_example.py:35-47]())

## Model Comparison and Selection

### Comparison of Probabilistic Models

| Model | Core Method | Time Complexity | Space Complexity | Key Parameters | Best Use Cases |
|-------|-------------|-----------------|------------------|----------------|---------------|
| HBOS  | Histograms  | O(nd)           | O(bd)            | n_bins, alpha, tol | High-dimensional data, speed-critical applications |
| COPOD | Empirical CDFs | O(n²d)       | O(nd)            | n_jobs        | General purpose, interpretable results needed |
| ECOD  | Empirical CDFs | O(n²d)       | O(nd)            | n_jobs        | Skewed data distributions |
| SOS   | Affinity-based | O(n²d)       | O(n²)            | perplexity    | Complex multi-modal distributions |

Where: n = number of samples, d = number of features, b = number of bins

Sources: [pyod/models/hbos.py]()), [pyod/models/copod.py]()), [pyod/models/ecod.py]())

### Selection Guidelines

- **HBOS**: Use when computation speed is critical and features are relatively independent
- **COPOD**: Good general-purpose detector with interpretable results
- **ECOD**: Better option when data has significant skewness
- **SOS**: Consider for complex distributions where simpler methods fail

### Integration with Other PyOD Models

Probabilistic models can be combined with other PyOD detectors using combination functions:

```python
from pyod.models.hbos import HBOS
from pyod.models.copod import COPOD
from pyod.models.combination import average, maximization, aom, moa

# Train multiple detectors
clf1 = HBOS()
clf2 = COPOD()
clf1.fit(X_train)
clf2.fit(X_train)

# Get scores from each detector
scores1 = clf1.decision_function(X_test)
scores2 = clf2.decision_function(X_test)

# Combine scores using different methods
avg_scores = average([scores1, scores2])
max_scores = maximization([scores1, scores2])
aom_scores = aom([scores1, scores2], n_buckets=5)
```

Sources: [pyod/models/combination.py:21-58]()), [pyod/models/combination.py:61-98]()), [pyod/models/combination.py:101-119]()), [examples/comb_example.py:83-96]())

---

# Page: Ensemble Methods

# Ensemble Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/loci_example.py](examples/loci_example.py)
- [examples/lscp_example.py](examples/lscp_example.py)
- [pyod/models/base.py](pyod/models/base.py)
- [pyod/models/feature_bagging.py](pyod/models/feature_bagging.py)
- [pyod/models/loci.py](pyod/models/loci.py)
- [pyod/models/lscp.py](pyod/models/lscp.py)
- [pyod/models/mcd.py](pyod/models/mcd.py)
- [pyod/models/pca.py](pyod/models/pca.py)
- [pyod/models/sos.py](pyod/models/sos.py)
- [pyod/models/xgbod.py](pyod/models/xgbod.py)
- [pyod/test/test_xgbod.py](pyod/test/test_xgbod.py)

</details>



## Overview of Ensemble Methods in PyOD

Ensemble methods in PyOD combine multiple base outlier detectors to improve detection performance. These methods typically address the limitations of individual detectors by leveraging the diversity of multiple models and providing more robust outlier scores. This page covers the three main ensemble methods implemented in PyOD: Feature Bagging, LSCP (Locally Selective Combination in Parallel), and XGBOD (Extreme Gradient Boosting Outlier Detection).

For information about combination methods used to merge outlier scores from multiple detectors, see [Score Combination Methods](#4.3).

Sources: [pyod/models/feature_bagging.py:84-409](), [pyod/models/lscp.py:28-409](), [pyod/models/xgbod.py:35-458]()

## Ensemble Architecture

```mermaid
flowchart TD
    subgraph "PyOD Ensemble Methods"
        BaseDetector["BaseDetector"] --> FeatureBagging["FeatureBagging"]
        BaseDetector --> LSCP["LSCP"]
        BaseDetector --> XGBOD["XGBOD"]
        
        subgraph "Feature Bagging Components"
            FeatureBagging --> |"applies bagging to"| RandomFeatureSubsets["Random Feature Subsets"]
            FeatureBagging --> |"combines via"| Combination["Average/Max Combination"]
        end
        
        subgraph "LSCP Components"
            LSCP --> |"defines"| LocalRegion["Local Region"]
            LSCP --> |"selects"| CompetentDetectors["Competent Detectors"]
            LSCP --> |"uses"| PseudoGroundTruth["Pseudo Ground Truth"]
        end
        
        subgraph "XGBOD Components"
            XGBOD --> |"generates"| UnsupervisedFeatures["Unsupervised Features"]
            XGBOD --> |"creates"| AugmentedSpace["Augmented Feature Space"]
            XGBOD --> |"trains"| XGBoostClassifier["XGBoost Classifier"]
        end
    end
    
    style BaseDetector stroke-width:2px
```

Sources: [pyod/models/base.py:28-714](), [pyod/models/feature_bagging.py:84-409](), [pyod/models/lscp.py:28-409](), [pyod/models/xgbod.py:35-458]()

## Feature Bagging

Feature Bagging is a meta-estimator that fits base detectors on randomly selected feature subsets, then combines their outlier scores. This method increases robustness by introducing diversity through feature sampling.

### Algorithm

1. Generate multiple subsets of features by random sampling
2. Train a base detector on each feature subset
3. Combine the outlier scores from all detectors using average or maximum

### Implementation Details

```mermaid
sequenceDiagram
    participant User
    participant FB as "FeatureBagging"
    participant BaseEst as "Base Estimators"
    participant Combiner as "Score Combiner"
    
    User->>FB: fit(X)
    activate FB
    FB->>FB: _validate_estimator()
    loop for i in n_estimators
        FB->>FB: generate_bagging_indices()
        FB->>BaseEst: fit(X[:, features])
        BaseEst->>FB: trained estimator
    end
    FB->>FB: _get_decision_scores()
    FB->>Combiner: average() or maximization()
    Combiner->>FB: combined_scores
    FB->>FB: _process_decision_scores()
    deactivate FB
    FB->>User: fitted model
    
    User->>FB: decision_function(X)
    activate FB
    FB->>FB: _predict_decision_scores(X)
    FB->>Combiner: average() or maximization()
    Combiner->>FB: combined_scores
    FB->>User: outlier_scores
    deactivate FB
```

### Key Parameters

- `base_estimator`: The base detector to use (defaults to LOF)
- `n_estimators`: Number of base estimators in the ensemble (default=10)
- `max_features`: Number of features to draw for each base estimator (default=1.0)
- `bootstrap_features`: Whether features are drawn with replacement (default=False)
- `combination`: Method to combine scores ('average' or 'max', default='average')

### Example

```python
from pyod.models.feature_bagging import FeatureBagging
from pyod.models.lof import LOF

# Create a feature bagging ensemble with LOF as base detector
clf = FeatureBagging(base_estimator=LOF(n_neighbors=5), 
                     n_estimators=10,
                     combination='max')
clf.fit(X_train)
scores = clf.decision_function(X_test)
```

Sources: [pyod/models/feature_bagging.py:84-409]()

## LSCP (Locally Selective Combination in Parallel)

LSCP is an unsupervised ensemble that dynamically selects competent detectors for each test instance based on its local region. It addresses the issue that not all detectors perform equally well across the entire feature space.

### Algorithm

```mermaid
graph TD
    A["Train Base Detectors"] --> B["Define Local Region for Test Instance"]
    B --> C["Compute Pseudo Ground Truth in Local Region"]
    C --> D["Measure Detector Competence via Correlation"]
    D --> E["Select Most Competent Detectors"]
    E --> F["Average Scores from Selected Detectors"]
    
    subgraph "get_local_region"
        B1["Build KDTree with Feature Subset"]
        B2["Find Nearest Neighbors"]
        B3["Repeat Multiple Iterations"]
        B4["Select Points in Multiple Local Regions"]
        
        B1 --> B2 --> B3 --> B4
    end
    
    subgraph "get_competent_detectors"
        D1["Create Correlation Score Histogram"]
        D2["Find Largest Histogram Bins"]
        D3["Return Detectors in Selected Bins"]
        
        D1 --> D2 --> D3
    end
    
    B --> B1
    D --> D1
```

### Implementation Details

LSCP works by:

1. Training a heterogeneous list of base detectors
2. For each test instance:
   - Defining a local region in the training data through multiple iterations of nearest neighbor searches
   - Calculating the correlation between each detector's scores and a pseudo ground truth in this local region
   - Building a histogram of correlation scores and selecting detectors from the largest bin
   - Taking the average of selected detectors' scores as the final outlier score

### Key Parameters

- `detector_list`: List of base detectors to use in the ensemble
- `local_region_size`: Number of points to consider in each local region iteration (default=30)
- `local_max_features`: Maximum proportion of features to use when defining local regions (default=1.0)
- `n_bins`: Number of bins to use in the histogram for detector selection (default=10)

### Example

```python
from pyod.models.lscp import LSCP
from pyod.models.lof import LOF
from pyod.models.knn import KNN

# Create a list of base detectors
detector_list = [LOF(n_neighbors=5), LOF(n_neighbors=10),
                KNN(n_neighbors=5), KNN(n_neighbors=10)]

# Create LSCP detector with the base detectors
clf = LSCP(detector_list)
clf.fit(X_train)
scores = clf.decision_function(X_test)
```

Sources: [pyod/models/lscp.py:28-409](), [examples/lscp_example.py:1-61]()

## XGBOD (Extreme Gradient Boosting Outlier Detection)

XGBOD is a semi-supervised outlier detection framework that leverages both unsupervised outlier scores and supervised classification capabilities using the XGBoost algorithm.

### Algorithm

```mermaid
graph TD
    A["Initial Data X"] --> B["Train Unsupervised Detectors"]
    B --> C["Generate Outlier Scores"]
    C --> D["Augment Original Features with Outlier Scores"]
    A --> D
    D --> E["Train XGBoost on Augmented Feature Space"]
    E --> F["Predict with XGBoost"]
    
    subgraph "Unsupervised Feature Generation"
        B1["KNN Detectors"]
        B2["LOF Detectors"]
        B3["HBOS Detectors"]
        B4["OCSVM Detectors"]
        B5["IForest Detectors"]
        
        B --> B1
        B --> B2
        B --> B3
        B --> B4
        B --> B5
        
        B1 --> C
        B2 --> C
        B3 --> C
        B4 --> C
        B5 --> C
    end
```

### Implementation Details

XGBOD consists of three main steps:

1. **Unsupervised Feature Extraction**:
   - If no estimators are provided, automatically initializes a diverse set of detectors including KNN, LOF, HBOS, OCSVM, and IForest with different parameters
   - Each detector generates an outlier score for every instance

2. **Feature Space Augmentation**:
   - Concatenates the original features with the newly generated outlier scores
   - Creates an augmented feature space that captures both original characteristics and outlier information

3. **Supervised Classification**:
   - Trains an XGBoost classifier on this augmented feature space
   - Uses the classifier's probability predictions as final outlier scores

### Key Parameters

- `estimator_list`: List of unsupervised detectors (if None, uses default set)
- `standardization_flag_list`: Boolean flags indicating whether to standardize data for each detector
- `max_depth`: Maximum tree depth for XGBoost (default=3)
- `learning_rate`: Boosting learning rate (default=0.1)
- `n_estimators`: Number of boosted trees (default=100)

### Example

```python
from pyod.models.xgbod import XGBOD
from pyod.models.lof import LOF
from pyod.models.iforest import IForest

# Create a XGBOD detector with specific base detectors
estimators = [LOF(), IForest()]
clf = XGBOD(estimator_list=estimators)

# Requires both X and y for fitting (semi-supervised)
clf.fit(X_train, y_train)
scores = clf.decision_function(X_test)
```

Sources: [pyod/models/xgbod.py:35-458](), [pyod/test/test_xgbod.py:1-181]()

## Comparison of Ensemble Methods

The following table summarizes the key characteristics and differences between the ensemble methods in PyOD:

| Feature | Feature Bagging | LSCP | XGBOD |
|---------|----------------|------|-------|
| **Type** | Unsupervised | Unsupervised | Semi-supervised |
| **Diversity Source** | Random feature subsets | Detector selection based on local performance | Multiple detector types |
| **Combination Method** | Average or maximum | Average of selected detectors | XGBoost on augmented features |
| **Detector Selection** | All detectors used | Local competence-based selection | All detectors used |
| **Training Target** | Not used | Not used | Required (y labels) |
| **Computational Complexity** | Medium | High | High |
| **Special Capability** | Works well with high-dimensional data | Adapts to local data structures | Leverages labeled information |

## Integration with BaseDetector

All ensemble methods inherit from the `BaseDetector` class, providing a consistent interface with standard methods:

- `fit(X, y=None)`: Train the detector on input data X
- `decision_function(X)`: Calculate outlier scores for X
- `predict(X)`: Predict if samples are outliers (1) or inliers (0)
- `predict_proba(X)`: Estimate probability of samples being outliers

```mermaid
classDiagram
    BaseDetector <|-- FeatureBagging
    BaseDetector <|-- LSCP
    BaseDetector <|-- XGBOD
    
    class BaseDetector {
        +contamination: float
        +fit(X, y=None)
        +decision_function(X)
        +predict(X)
        +predict_proba(X)
        +_process_decision_scores()
    }
    
    class FeatureBagging {
        +base_estimator
        +n_estimators: int
        +max_features: float/int
        +combination: str
        +estimators_: list
        +estimators_features_: list
    }
    
    class LSCP {
        +detector_list: list
        +local_region_size: int
        +n_bins: int
        +_get_local_region()
        +_get_competent_detectors()
    }
    
    class XGBOD {
        +estimator_list: list
        +clf_: XGBClassifier
        +_generate_new_features()
        +_init_detectors()
    }
```

Sources: [pyod/models/base.py:28-714](), [pyod/models/feature_bagging.py:84-409](), [pyod/models/lscp.py:28-409](), [pyod/models/xgbod.py:35-458]()

## Usage Recommendations

- **Feature Bagging**: Use when you have a specific detector that works well but you want to improve its stability and reduce variance, especially with high-dimensional data.

- **LSCP**: Use when you have multiple detectors and you suspect that different detectors perform better in different regions of your data space. It's particularly effective when the dataset has clusters with different characteristics.

- **XGBOD**: Use when you have labeled examples of outliers and want to leverage this information. It's particularly effective for domain-specific applications where some known outliers exist.

## Conclusion

Ensemble methods in PyOD provide powerful ways to improve outlier detection performance by combining multiple models. Each approach has unique strengths and is designed for different scenarios:

- Feature Bagging introduces diversity through feature subset selection
- LSCP dynamically selects competent detectors based on local data characteristics
- XGBOD leverages both unsupervised detector outputs and supervised learning

By understanding the differences between these methods, users can select the most appropriate ensemble approach for their specific outlier detection tasks.

---

# Page: Deep Learning Models

# Deep Learning Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/deepsvdd_example.py](examples/deepsvdd_example.py)
- [examples/temp_do_not_use.py](examples/temp_do_not_use.py)
- [examples/temp_do_not_use/deprecated_functions.py](examples/temp_do_not_use/deprecated_functions.py)
- [pyod/models/anogan.py](pyod/models/anogan.py)
- [pyod/models/auto_encoder.py](pyod/models/auto_encoder.py)
- [pyod/models/base_dl.py](pyod/models/base_dl.py)
- [pyod/models/cblof.py](pyod/models/cblof.py)
- [pyod/models/deep_svdd.py](pyod/models/deep_svdd.py)
- [pyod/models/gaal_base.py](pyod/models/gaal_base.py)
- [pyod/models/mo_gaal.py](pyod/models/mo_gaal.py)
- [pyod/models/so_gaal.py](pyod/models/so_gaal.py)
- [pyod/models/vae.py](pyod/models/vae.py)
- [pyod/test/test_anogan.py](pyod/test/test_anogan.py)
- [pyod/test/test_base_dl.py](pyod/test/test_base_dl.py)
- [pyod/test/test_deepsvdd.py](pyod/test/test_deepsvdd.py)
- [pyod/test/test_torch_utility.py](pyod/test/test_torch_utility.py)
- [pyod/utils/torch_utility.py](pyod/utils/torch_utility.py)

</details>



This document outlines the deep learning-based outlier detection models implemented in PyOD. These models leverage neural networks and deep learning techniques to identify anomalies in multivariate data. For information about traditional statistical methods, see [Linear Models](#3.2) or [Probabilistic Models](#3.3). For ensemble-based approaches, see [Ensemble Methods](#3.4).

## Overview of Deep Learning-Based Outlier Detection

Deep learning models in PyOD use neural network architectures to learn complex data representations and identify outliers. They can be broadly categorized into:

1. **Autoencoder-based models** - Learn compressed data representations and detect outliers based on reconstruction error
2. **Deep SVDD** - Maps data into a hypersphere with minimal volume to identify outliers
3. **GAN-based models** - Use generative adversarial networks to detect outliers

All deep learning models inherit from the `BaseDeepLearningDetector` class, which provides a common interface and shared functionality.

```mermaid
classDiagram
    class BaseDetector {
        +fit(X, y=None)
        +decision_function(X)
        +predict(X)
        +predict_proba(X)
    }
    
    class BaseDeepLearningDetector {
        +build_model()
        +training_forward()
        +evaluating_forward()
        +train()
        +evaluate()
    }
    
    BaseDetector <|-- BaseDeepLearningDetector
    BaseDeepLearningDetector <|-- AutoEncoder
    BaseDeepLearningDetector <|-- VAE
    BaseDetector <|-- DeepSVDD
    BaseDetector <|-- AnoGAN
    BaseDetector <|-- SO_GAAL
    BaseDetector <|-- MO_GAAL
    
    SO_GAAL --|> "uses" GANBase
    MO_GAAL --|> "uses" GANBase
```

Sources: 
- [pyod/models/base_dl.py:31-436]()
- [pyod/models/auto_encoder.py:20-220]()
- [pyod/models/vae.py:73-340]()
- [pyod/models/deep_svdd.py:146-399]()
- [pyod/models/anogan.py:104-444]()
- [pyod/models/so_gaal.py:58-233]()
- [pyod/models/mo_gaal.py:29-287]()

## BaseDeepLearningDetector Framework

The `BaseDeepLearningDetector` class provides a unified framework for implementing deep learning-based outlier detectors. It handles common tasks such as data preprocessing, model training, and evaluation.

```mermaid
flowchart TD
    subgraph "BaseDeepLearningDetector Framework"
        Init["Initialize Model"] --> Build["build_model()"]
        Build --> Train["train()"]
        Train --> TFwd["training_forward()"]
        Train --> UpdateEpoch["epoch_update()"] 
        Build --> Evaluate["evaluate()"]
        Evaluate --> EFwd["evaluating_forward()"]
        Evaluate --> UpdateDF["decision_function_update()"]
    end
```

Key components of `BaseDeepLearningDetector`:

1. **Abstract Methods** - Subclasses must implement:
   - `build_model()`: Construct the neural network architecture
   - `training_forward()`: Define the forward pass for training
   - `evaluating_forward()`: Define the forward pass for evaluation

2. **Training Process** - Consistent training loop that:
   - Creates a PyTorch DataLoader
   - Trains for a specified number of epochs
   - Calls `training_forward()` for each batch
   - Logs loss metrics
   
3. **Evaluation Process** - Unified evaluation that:
   - Switches model to evaluation mode
   - Processes batches of data
   - Calls `evaluating_forward()` for each batch
   - Returns anomaly scores

Sources:
- [pyod/models/base_dl.py:31-436]()
- [pyod/utils/torch_utility.py:11-46]()

## Autoencoder-Based Models

### AutoEncoder

An Autoencoder is a neural network that learns to compress data into a lower-dimensional representation and then reconstruct it. Outliers typically have higher reconstruction errors.

```mermaid
flowchart LR
    subgraph "AutoEncoder Architecture"
        Input["Input X"] --> Encoder["Encoder Layers"]
        Encoder --> Latent["Latent Representation"]
        Latent --> Decoder["Decoder Layers"]
        Decoder --> Output["Reconstructed X'"]
        Output --> ReconError["Reconstruction Error |X-X'|"]
    end
```

The `AutoEncoder` class implements a configurable autoencoder with:

- Multiple hidden layers with customizable neurons
- Activation functions for hidden and output layers
- Batch normalization and dropout options
- Mean Squared Error (MSE) loss for reconstruction

Key parameters:
- `hidden_neuron_list`: List specifying the number of neurons in hidden layers
- `hidden_activation_name`: Activation function used in hidden layers (default 'relu')
- `batch_norm`: Whether to use batch normalization
- `dropout_rate`: Dropout probability for regularization

Anomaly detection process:
1. Train the autoencoder to minimize reconstruction error on normal data
2. Compute the reconstruction error for new data points
3. Data points with high reconstruction error are flagged as potential outliers

Sources:
- [pyod/models/auto_encoder.py:20-220]()
- [pyod/utils/torch_utility.py:49-150]()

### Variational AutoEncoder (VAE)

The VAE extends the autoencoder approach by introducing a probabilistic encoder that maps inputs to a distribution in latent space rather than a fixed point.

```mermaid
flowchart LR
    subgraph "VAE Architecture"
        Input["Input X"] --> Encoder["Encoder Layers"]
        Encoder --> MuLayer["µ Layer"]
        Encoder --> LogVarLayer["log σ² Layer"]
        MuLayer & LogVarLayer --> Sample["Sample z ~ N(µ,σ²)"]
        Sample --> Decoder["Decoder Layers"]
        Decoder --> Output["Reconstructed X'"]
        Output & Input --> ReconError["Reconstruction Error"]
        MuLayer & LogVarLayer --> KLDiv["KL Divergence"]
        ReconError & KLDiv --> TotalLoss["Total Loss"]
    end
```

The VAE model:
- Encodes input to distribution parameters (mean and log-variance)
- Samples from this distribution using the reparameterization trick
- Decodes the sampled vector to reconstruct the input
- Uses a combined loss function of reconstruction error and KL divergence

Key parameters:
- `beta`: Weight for the KL divergence term (default is 1.0)
- `capacity`: Maximum capacity of the loss bottleneck (for β-VAE variants)
- `latent_dim`: Dimension of the latent space (default is 2)
- `encoder_neuron_list`: Structure of the encoder network
- `decoder_neuron_list`: Structure of the decoder network

Anomaly detection with VAE:
1. Train VAE on normal data to learn a probability distribution
2. For new data, compute reconstruction error
3. High reconstruction error suggests anomalous data

Sources:
- [pyod/models/vae.py:73-340]()
- [pyod/models/vae.py:33-70]()

## Deep SVDD

Deep Support Vector Data Description (DeepSVDD) is a neural network-based approach that maps data to a hypersphere in feature space, minimizing the volume of this hypersphere while enclosing the normal data.

```mermaid
flowchart LR
    subgraph "Deep SVDD Architecture"
        Input["Input X"] --> Network["Neural Network"]
        Network --> Feature["Feature Space"]
        Feature --> Distance["Distance to Center c"]
        Distance --> Score["Anomaly Score"]
        Center["Hypersphere Center c"] --> Distance
    end
```

The DeepSVDD model:
- Trains a neural network to map input data to a feature space
- Minimizes the volume of a hypersphere that encloses the mapped normal data
- Points mapped far from the center of this hypersphere are considered outliers

Key parameters:
- `use_ae`: Whether to use an autoencoder architecture
- `hidden_neurons`: Network architecture specification
- `c`: Hypersphere center (if None, calculated based on first forward pass)

Training process:
1. Initialize the network and hypersphere center
2. Train the network to minimize the mean squared distance to the center
3. Use the distance from the center as the anomaly score

Sources:
- [pyod/models/deep_svdd.py:146-399]()
- [pyod/models/deep_svdd.py:42-142]()
- [pyod/test/test_deepsvdd.py:34-44]()

## GAN-Based Models

### AnoGAN

AnoGAN uses Generative Adversarial Networks (GANs) for anomaly detection. It learns to generate "normal" data and then identifies outliers based on how well they can be reconstructed by the generator.

```mermaid
flowchart TD
    subgraph "AnoGAN Architecture"
        Z["Latent Vector Z"] --> Generator["Generator"]
        Generator --> FakeX["Generated X'"]
        RealX["Real Data X"] --> Discriminator["Discriminator"]
        FakeX --> Discriminator
        
        subgraph "Training Phase"
            Discriminator --> DLoss["Discriminator Loss"]
            Generator --> GLoss["Generator Loss"]
        end
        
        subgraph "Detection Phase"
            Query["Query Sample X"] --> FindZ["Optimize Z to match X"]
            FindZ --> RecError["Reconstruction Error"]
            RecError --> Score["Anomaly Score"]
        end
    end
```

The AnoGAN model:
- Uses a generator to create realistic normal data samples
- Trains a discriminator to distinguish between real and generated samples
- For anomaly detection, finds the closest generated sample to the query
- Uses a combination of reconstruction and discrimination errors as the anomaly score

Key parameters:
- `latent_dim_G`: Dimension of the latent space for the generator
- `G_layers` & `D_layers`: Architecture of generator and discriminator networks
- `epochs_query`: Number of optimization steps to find the latent vector

Detection process:
1. Train the GAN on normal data
2. For a new sample, optimize in latent space to find the closest generatable sample
3. Compute anomaly score based on reconstruction difficulty

Sources:
- [pyod/models/anogan.py:104-444]()
- [pyod/models/anogan.py:31-102]()
- [pyod/test/test_anogan.py:33-35]()

### SO-GAAL and MO-GAAL

Single-Objective and Multiple-Objective Generative Adversarial Active Learning (SO-GAAL and MO-GAAL) are GAN-based approaches specifically designed for outlier detection.

```mermaid
flowchart TD
    subgraph "GAAL Architecture"
        Noise["Random Noise"] --> Generator["Generator"]
        Generator --> Fake["Generated Data"]
        Real["Real Data"] --> Discriminator["Discriminator"]
        Fake --> Discriminator
        Discriminator --> Scores["Outlier Scores"]
        
        subgraph "MO-GAAL Extension"
            Noise1["Noise 1"] --> Generator1["Generator 1"]
            Noise2["Noise 2"] --> Generator2["Generator 2"]
            NoiseK["Noise k"] --> GeneratorK["Generator k"]
            Generator1 & Generator2 & GeneratorK --> CombineFakes["Combined Generated Data"]
            CombineFakes --> Discriminator
        end
    end
```

SO-GAAL:
- Uses a single generator to produce potential outliers
- Trains a discriminator to distinguish between real data and generated outliers
- Uses the discriminator's output as anomaly scores

MO-GAAL:
- Extends SO-GAAL with multiple generators having different objectives
- Each generator focuses on a different region of the data distribution
- Helps prevent mode collapse and improves detection performance

Key parameters:
- `stop_epochs`: Number of training epochs
- `k`: Number of sub-generators (MO-GAAL only)
- `lr_d` & `lr_g`: Learning rates for discriminator and generator

Detection process:
1. Train generators to produce potential outliers
2. Train discriminator to distinguish between real data and generated outliers
3. Use discriminator's output as anomaly scores for new data

Sources:
- [pyod/models/so_gaal.py:58-233]()
- [pyod/models/mo_gaal.py:29-287]()
- [pyod/models/gaal_base.py:19-83]()

## Common Patterns and Usage

All deep learning models in PyOD share a consistent API and usage pattern, following the scikit-learn estimator interface:

```python
# Import the model
from pyod.models.auto_encoder import AutoEncoder

# Initialize with parameters
model = AutoEncoder(hidden_neurons=[64, 32], contamination=0.1)

# Fit the model
model.fit(X_train)

# Get outlier scores and binary labels
scores = model.decision_function(X_test)
labels = model.predict(X_test)
```

```mermaid
sequenceDiagram
    participant User
    participant Model as Deep Learning Model
    participant PyTorch as PyTorch Backend
    
    User->>Model: Initialize with parameters
    User->>Model: fit(X_train)
    Model->>PyTorch: Create DataLoader
    Model->>PyTorch: Build neural network
    Model->>PyTorch: Train for specified epochs
    PyTorch-->>Model: Return trained model
    Model-->>User: Fitted model
    
    User->>Model: decision_function(X_test)
    Model->>PyTorch: Preprocess data
    Model->>PyTorch: Forward pass through model
    PyTorch-->>Model: Network outputs
    Model->>Model: Calculate anomaly scores
    Model-->>User: Outlier scores
    
    User->>Model: predict(X_test)
    Model->>Model: Apply threshold to scores
    Model-->>User: Binary labels (0: normal, 1: outlier)
```

Common parameters across deep learning models:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `contamination` | Expected proportion of outliers | 0.1 |
| `preprocessing` | Whether to standardize input data | True |
| `lr` | Learning rate | 1e-3 |
| `epoch_num` | Number of training epochs | 10-30 |
| `batch_size` | Batch size for training | 32 |
| `optimizer_name` | Optimizer ('adam', 'sgd') | 'adam' |
| `device` | Device to use (CPU/GPU) | Auto-detected |
| `random_state` | Random seed for reproducibility | 42 |

Sources:
- [pyod/models/base_dl.py:104-165]()
- [pyod/models/auto_encoder.py:120-146]()
- [pyod/models/vae.py:204-237]()
- [examples/deepsvdd_example.py:18-56]()

## Implementation Details

### PyTorch Integration

PyOD's deep learning models are implemented using PyTorch. Key utility functions and classes include:

1. **TorchDataset** - Wraps NumPy arrays for use with PyTorch DataLoaders
2. **LinearBlock** - Convenience class for creating neural network layers
3. **Activation Functions** - Helper functions for creating activation layers
4. **Optimization** - Utilities for setting up optimizers and loss functions

The implementation focuses on:
- Flexibility - Models can be customized with different architectures and parameters
- Consistency - Common interface and behaviors across models
- Efficiency - Proper batching and device management

```mermaid
flowchart TD
    subgraph "PyTorch Integration"
        Data["NumPy Data"] --> TorchDataset["TorchDataset"]
        TorchDataset --> DataLoader["DataLoader"]
        
        NetworkDef["Network Definition"] --> LinearBlock["LinearBlock Components"]
        LinearBlock --> Activations["Activation Functions"]
        
        Model["Model Class"] --> BuildModel["build_model()"]
        BuildModel --> ForwardPass["training_forward()"]
        ForwardPass --> Loss["Loss Calculation"]
        Loss --> Backprop["Backpropagation"]
    end
```

Sources:
- [pyod/utils/torch_utility.py:11-46]()
- [pyod/utils/torch_utility.py:49-150]()
- [pyod/utils/torch_utility.py:153-213]()

### GPU Acceleration

Deep learning models in PyOD can leverage GPU acceleration when available:

```python
# Device detection in BaseDeepLearningDetector
self.device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
```

Benefits of GPU acceleration:
- Significantly faster training for large datasets
- Enables training of more complex models
- Reduces overall execution time

To use a specific device, you can set it manually:

```python
model = AutoEncoder(device="cuda:0")  # Use specific GPU
model = AutoEncoder(device="cpu")     # Force CPU usage
```

Sources:
- [pyod/models/base_dl.py:160-166]()
- [pyod/models/anogan.py:221-226]()

## Performance Considerations

When using deep learning models for outlier detection:

1. **Data Size**
   - Deep learning models generally require more data than traditional methods
   - Consider using simpler models for small datasets

2. **Computational Resources**
   - Training deep models is more computationally intensive
   - GPU acceleration can significantly reduce training time

3. **Model Selection**
   - AutoEncoder: Good general-purpose model, works well with image and tabular data
   - VAE: Better for capturing complex distributions, handles uncertainty well
   - Deep SVDD: Effective when normal data forms a compact cluster
   - GAN-based: Can work well with complex data but may be harder to train

4. **Hyperparameter Tuning**
   - Network architecture significantly impacts performance
   - Learning rate and batch size should be adjusted based on data characteristics
   - Consider cross-validation to find optimal contamination level

Sources:
- [examples/deepsvdd_example.py:23-27]()
- [pyod/models/auto_encoder.py:78-91]()
- [pyod/models/vae.py:145-175]()

## Conclusion

Deep learning models in PyOD provide powerful tools for outlier detection, especially when dealing with complex and high-dimensional data. They leverage neural networks to learn intricate data representations and identify anomalies that might be missed by traditional methods. 

While these models offer superior performance in many scenarios, they also require more computational resources and careful hyperparameter tuning. By understanding the strengths and limitations of each approach, users can select the most appropriate model for their specific outlier detection task.

---

# Page: Graph-Based Models

# Graph-Based Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/lunar_example.py](examples/lunar_example.py)
- [examples/mad_example.py](examples/mad_example.py)
- [pyod/models/lunar.py](pyod/models/lunar.py)
- [pyod/models/mad.py](pyod/models/mad.py)
- [pyod/test/test_lunar.py](pyod/test/test_lunar.py)

</details>



This document covers graph-based outlier detection models implemented in the PyOD library. Graph-based methods leverage the structure and relationships between data points to identify anomalies, often using concepts from graph theory and neural networks. For information about other types of outlier detection approaches, see [Proximity-Based Models](#3.1), [Linear Models](#3.2), [Probabilistic Models](#3.3), [Ensemble Methods](#3.4), or [Deep Learning Models](#3.5).

## Introduction to Graph-Based Models

Graph-based models in outlier detection represent data as nodes in a graph, with edges connecting similar or neighboring points. These models identify anomalies by analyzing the structural patterns, connectivity, or density characteristics in the resulting graph representation. They are particularly effective at capturing complex local relationships in the data that may not be apparent in standard feature space.

Currently, PyOD implements the LUNAR algorithm as its primary graph-based outlier detection method.

```mermaid
flowchart TD
    subgraph "PyOD Graph-Based Models"
        BaseDetector["BaseDetector (Abstract Base)"]
        GraphBased["Graph-Based Models Category"]
        LUNAR["LUNAR (Local Unified Neighbor-Aware Representation)"]
        
        BaseDetector --> GraphBased
        GraphBased --> LUNAR
    end
    
    subgraph "Graph Representation Components"
        KNN["K-Nearest Neighbors"]
        NeuralNetworks["Neural Network Scoring"]
        
        KNN --> |"Builds graph structure"| LUNAR
        NeuralNetworks --> |"Scores anomalies"| LUNAR
    end
```

Sources: [pyod/models/lunar.py:108-184]()

## LUNAR Algorithm

LUNAR (Local Unified Neighbor-Aware Representation) is a graph-based outlier detection algorithm that combines concepts from graph analysis and neural networks. It was introduced in the paper "LUNAR: Unifying Local Outlier Detection Methods via Graph Neural Networks" (2022).

### Core Concept

LUNAR constructs a graph using k-nearest neighbors and then employs neural networks to learn appropriate scoring functions based on the distances to these neighbors. This approach effectively unifies and generalizes several distance-based outlier detection methods through learned representations.

```mermaid
flowchart LR
    subgraph "LUNAR Architecture"
        direction LR
        Input["Input Data"] --> KNN["K-Nearest\nNeighbors"]
        KNN --> |"Distance\nVector"| ModelType{"Model Type"}
        ModelType --> |"WEIGHT"| WeightModel["WEIGHT_MODEL"]
        ModelType --> |"SCORE"| ScoreModel["SCORE_MODEL"]
        WeightModel --> |"Weighted Sum\nof Distances"| AnomalyScore["Anomaly Score"]
        ScoreModel --> |"Direct Score"| AnomalyScore
    end
```

Sources: [pyod/models/lunar.py:30-129]()

### Model Types

LUNAR offers two types of neural network models for scoring anomalies:

1. **SCORE_MODEL**: Directly outputs an anomaly score from the k-nearest neighbor distances.
2. **WEIGHT_MODEL**: Outputs weights for each of the k distances, with the anomaly score being the weighted sum.

```mermaid
classDiagram
    class SCORE_MODEL {
        +hidden_size: int
        +network: Sequential
        +forward(x)
    }
    
    class WEIGHT_MODEL {
        +hidden_size: int
        +network: Sequential
        +final_norm: BatchNorm1d
        +forward(x)
    }
    
    class LUNAR {
        +model_type: str
        +n_neighbours: int
        +negative_sampling: str
        +epsilon: float
        +proportion: float
        +n_epochs: int
        +scaler
        +lr: float
        +wd: float
        +val_size: float
        +fit(X, y=None)
        +decision_function(X)
    }
    
    LUNAR --> SCORE_MODEL: uses if model_type="SCORE"
    LUNAR --> WEIGHT_MODEL: uses if model_type="WEIGHT"
```

Sources: [pyod/models/lunar.py:59-105]()

## Implementation Details

### Training Process

LUNAR's training process involves these key steps:

1. **Data Preparation**: Splits the input data into training and validation sets
2. **Negative Sampling**: Generates synthetic anomalies using one of three methods:
   - UNIFORM: Random samples uniformly distributed in feature space
   - SUBSPACE: Adds random noise to a subset of features
   - MIXED: Combination of both approaches
3. **K-Nearest Neighbors**: Computes the k-nearest neighbors for each point
4. **Model Training**: Trains the neural network using normal samples and synthetic anomalies
5. **Scoring**: Applies the trained model to calculate anomaly scores

```mermaid
sequenceDiagram
    participant Data as "Input Data"
    participant Prep as "Data Preparation"
    participant Neg as "Negative Sampling"
    participant KNN as "K-Nearest Neighbors"
    participant NN as "Neural Network"
    participant Eval as "Evaluation"
    
    Data->>Prep: Split training/validation
    Prep->>Neg: Generate synthetic anomalies
    Prep->>KNN: Fit KNN model
    KNN->>KNN: Calculate neighbor distances
    KNN->>NN: Feed distances as features
    NN->>NN: Train to differentiate normal/anomalous
    NN->>Eval: Calculate anomaly scores
    Eval->>Eval: Apply threshold
```

Sources: [pyod/models/lunar.py:191-333](), [pyod/models/lunar.py:30-56]()

### Neural Network Architecture

Both SCORE_MODEL and WEIGHT_MODEL use multi-layer perceptrons with different activation functions and output layers:

- **SCORE_MODEL**: Uses tanh activations and outputs a sigmoid-activated score
- **WEIGHT_MODEL**: Uses ReLU activations, applies softmax to generate weights, and computes a weighted sum

The primary difference is that WEIGHT_MODEL gives interpretable weights to each neighbor distance, while SCORE_MODEL directly maps the distance vector to an anomaly score.

Sources: [pyod/models/lunar.py:59-105]()

## Usage Example

Here's a basic example of using LUNAR for outlier detection:

```python
# Import the model and utility functions
from pyod.models.lunar import LUNAR
from pyod.utils.data import generate_data
from pyod.utils.data import evaluate_print

# Generate sample data
X_train, X_test, y_train, y_test = generate_data(
    n_train=5000, n_test=1000, n_features=100, contamination=0.1)

# Initialize and train the LUNAR detector
# Default uses WEIGHT_MODEL
clf = LUNAR(model_type="WEIGHT", n_neighbours=5, 
            negative_sampling="MIXED", n_epochs=200)
clf.fit(X_train)

# Get predictions on test data
y_test_pred = clf.predict(X_test)
y_test_scores = clf.decision_function(X_test)

# Evaluate the results
evaluate_print("LUNAR", y_test, y_test_scores)
```

Sources: [examples/lunar_example.py:1-52]()

## Key Parameters

The LUNAR implementation offers several parameters to tune the model's behavior:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_type` | str | "WEIGHT" | Type of model to use ("WEIGHT" or "SCORE") |
| `n_neighbours` | int | 5 | Number of neighbors for k-NN graph |
| `negative_sampling` | str | "MIXED" | Type of negative samples ("UNIFORM", "SUBSPACE", or "MIXED") |
| `val_size` | float | 0.1 | Proportion of data used for validation |
| `epsilon` | float | 0.1 | Controls noise level in negative sampling |
| `proportion` | float | 1.0 | Ratio of negative samples to normal samples |
| `n_epochs` | int | 200 | Number of training epochs |
| `lr` | float | 0.001 | Learning rate |
| `wd` | float | 0.1 | Weight decay for regularization |
| `contamination` | float | 0.1 | Expected proportion of outliers |

Sources: [pyod/models/lunar.py:120-184]()

## Integration with PyOD

LUNAR integrates with PyOD's standardized API by inheriting from the `BaseDetector` class, ensuring consistent usage patterns across all detectors in the library. This integration allows seamless switching between different detection methods and compatibility with PyOD's utility functions.

```mermaid
flowchart TD
    subgraph "PyOD Framework Integration"
        BaseDetector["BaseDetector"]
        ModelCategories["Model Categories"]
        GraphBased["Graph-Based Models"]
        LUNAR["LUNAR"]
        PyTorch["PyTorch Dependencies"]
        
        BaseDetector --> ModelCategories
        ModelCategories --> GraphBased
        GraphBased --> LUNAR
        PyTorch --> LUNAR
    end
    
    subgraph "Common API Methods"
        fit["fit(X, y=None)"]
        decision_function["decision_function(X)"]
        predict["predict(X)"]
        
        LUNAR --> fit
        LUNAR --> decision_function
        LUNAR --> predict
    end
```

Sources: [pyod/models/lunar.py:108-114](), [pyod/models/lunar.py:191-368]()

## Comparison with Other Detectors

Graph-based models like LUNAR offer certain advantages over other types of outlier detection methods:

1. **Local Sensitivity**: Like proximity-based methods, they can detect local outliers but with learned rather than hand-crafted scoring functions
2. **Non-linear Capabilities**: Unlike linear models, they can capture complex non-linear relationships in the data
3. **Interpretability**: The WEIGHT_MODEL provides some interpretability by showing the importance of each neighbor
4. **Adaptiveness**: The model learns appropriate distance weightings from the data rather than using fixed formulas

Sources: [pyod/models/lunar.py:108-129]()

## Performance Considerations

When using LUNAR and other graph-based models, consider these performance factors:

1. **Scalability**: K-nearest neighbor computation can be expensive for large datasets
2. **Memory Usage**: Storing the neighbor graph requires substantial memory for large datasets
3. **Training Time**: Neural network training adds computational overhead compared to simpler methods
4. **GPU Acceleration**: The PyTorch implementation can leverage GPU acceleration when available

LUNAR performs well in testing, achieving ROC AUC scores above 0.8 on standard benchmark datasets, as evidenced in the test suite.

Sources: [pyod/test/test_lunar.py:28-59]()

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/pyod.utils.rst](docs/pyod.utils.rst)
- [examples/generate_data_categorical_example.py](examples/generate_data_categorical_example.py)
- [examples/generate_data_cluster_example.py](examples/generate_data_cluster_example.py)
- [pyod/test/test_combination.py](pyod/test/test_combination.py)
- [pyod/test/test_data.py](pyod/test/test_data.py)
- [pyod/test/test_stat_models.py](pyod/test/test_stat_models.py)
- [pyod/test/test_utility.py](pyod/test/test_utility.py)
- [pyod/utils/__init__.py](pyod/utils/__init__.py)
- [pyod/utils/data.py](pyod/utils/data.py)
- [pyod/utils/example.py](pyod/utils/example.py)
- [pyod/utils/stat_models.py](pyod/utils/stat_models.py)
- [pyod/utils/utility.py](pyod/utils/utility.py)

</details>



## Introduction

The PyOD library includes a comprehensive set of utility functions that support various aspects of outlier detection. These utilities provide essential functionality for data generation, evaluation metrics, statistical operations, visualization, and parameter validation. This page documents the various utility modules available in PyOD and explains how they can be used to support outlier detection workflows.

For information on specific detection algorithms, see [Models](3).

Sources: [pyod/utils/__init__.py:1-29]()

## Overview of Utility Modules

PyOD contains several utility modules, each serving a specific purpose in the outlier detection pipeline:

```mermaid
graph TD
    subgraph "PyOD Utility Modules"
        DataUtils["Data Utilities (data.py)"]
        GenUtils["General Utilities (utility.py)"]
        StatUtils["Statistical Utilities (stat_models.py)"]
        ExampleUtils["Example Utilities (example.py)"]
    end
    
    DataUtils --> DataGen["Data Generation Functions"]
    DataUtils --> DataEval["Evaluation Functions"]
    
    GenUtils --> ParamCheck["Parameter Validation"]
    GenUtils --> ScoreProc["Score Processing"]
    GenUtils --> DataPrep["Data Preparation"]
    
    StatUtils --> DistCalc["Distance Calculations"]
    StatUtils --> CorrCalc["Correlation Functions"]
    StatUtils --> EcdfCalc["ECDF Calculations"]
    
    ExampleUtils --> VizFuncs["Visualization Functions"]
```

Sources: [pyod/utils/__init__.py:1-29](), [pyod/utils/utility.py:1-589](), [pyod/utils/data.py:1-652](), [pyod/utils/stat_models.py:1-252](), [pyod/utils/example.py:1-202]()

## Data Generation Utilities

The data generation utilities allow users to create synthetic datasets for testing and benchmarking outlier detection algorithms. These functions provide control over data characteristics, including the number of samples, features, and contamination rate.

### Core Data Generation Functions

```mermaid
flowchart LR
    subgraph "Data Generation Functions"
        generate_data["generate_data()"]
        generate_data_clusters["generate_data_clusters()"]
        generate_data_categorical["generate_data_categorical()"]
    end
    
    generate_data --> params1["Parameters:
    - n_train, n_test
    - n_features
    - contamination
    - random_state"]
    
    generate_data_clusters --> params2["Parameters:
    - n_train, n_test
    - n_clusters
    - n_features
    - contamination
    - size, density
    - dist, random_state"]
    
    generate_data_categorical --> params3["Parameters:
    - n_train, n_test
    - n_features
    - n_informative
    - n_category_in/out
    - contamination
    - random_state"]
```

### Key Data Generation Features

| Function | Description | Key Parameters |
|----------|-------------|----------------|
| `generate_data()` | Generate basic synthetic data with outliers drawn from uniform distribution | `contamination`: % of outliers |
| `generate_data_clusters()` | Generate clustered data with outliers in low-density regions | `n_clusters`, `size`, `density` |
| `generate_data_categorical()` | Generate categorical data with outliers | `n_informative`, `n_category_in/out` |

#### Example Usage

```python
# Generate basic synthetic data
X_train, X_test, y_train, y_test = generate_data(
    n_train=200, n_test=100, n_features=2, contamination=0.1)

# Generate clustered data with variable cluster sizes and densities
X_train, X_test, y_train, y_test = generate_data_clusters(
    n_train=200, n_test=100, n_clusters=3, contamination=0.1,
    size='different', density='different')
```

Sources: [pyod/utils/data.py:113-213](), [pyod/utils/data.py:305-510](), [pyod/utils/data.py:512-652]()

## Evaluation Utilities

PyOD provides several functions for evaluating the performance of outlier detection models:

```mermaid
flowchart TD
    subgraph "Evaluation Utilities"
        evaluate_print["evaluate_print()"]
        precision_n_scores["precision_n_scores()"]
        get_label_n["get_label_n()"]
        score_to_label["score_to_label()"]
    end
    
    evaluate_print --> ROC["Calculates ROC-AUC"]
    evaluate_print --> Precision["Calculates Precision@n"]
    
    precision_n_scores --> get_label_n
    
    get_label_n --> convert["Converts scores to binary labels
    based on top n outlier scores"]
    
    score_to_label --> threshold["Converts scores to binary labels
    based on contamination percentage"]
```

### Evaluation Metrics

| Function | Description | Usage |
|----------|-------------|-------|
| `evaluate_print()` | Calculates and prints ROC-AUC and Precision@n scores | Useful for quick performance assessment |
| `precision_n_scores()` | Calculates precision at n, where n is determined by ground truth | Used to evaluate detection precision |
| `get_label_n()` | Converts raw scores to binary labels based on top n scores | Used for threshold determination |
| `score_to_label()` | Converts scores to binary labels based on outlier fraction | Used for model output interpretation |

Sources: [pyod/utils/data.py:278-302](), [pyod/utils/utility.py:201-229](), [pyod/utils/utility.py:232-277](), [pyod/utils/utility.py:173-198]()

## Statistical Utilities

PyOD implements several statistical functions that are useful for outlier detection algorithms:

```mermaid
flowchart TD
    subgraph "Statistical Utilities"
        distance["pairwise_distances_no_broadcast()"]
        correlation["wpearsonr() & pearsonr_mat()"]
        ecdf["column_ecdf()"]
    end
    
    distance --> rowwise["Row-wise distance calculation
    without broadcasting"]
    
    correlation --> weighted["Weighted Pearson correlation"]
    correlation --> matrix["Pearson correlation matrix"]
    
    ecdf --> empirical["Column-wise empirical 
    cumulative distribution function"]
```

### Key Statistical Functions

| Function | Description | Application |
|----------|-------------|------------|
| `pairwise_distances_no_broadcast()` | Calculate row-wise euclidean distance without broadcasting | Efficient distance calculations |
| `wpearsonr()` | Calculate weighted Pearson correlation | Used in correlation-based methods |
| `pearsonr_mat()` | Calculate row-wise Pearson correlation matrix | Matrix of correlation scores |
| `column_ecdf()` | Column-wise empirical cumulative distribution function | Used in probabilistic methods (e.g., COPOD) |

Sources: [pyod/utils/stat_models.py:22-71](), [pyod/utils/stat_models.py:74-136](), [pyod/utils/stat_models.py:150-185](), [pyod/utils/stat_models.py:188-252]()

## Utility Functions for Parameter and Data Validation

PyOD provides several functions for validating parameters and data integrity:

```mermaid
flowchart TD
    subgraph "Validation Utilities"
        check_parameter["check_parameter()"]
        check_detector["check_detector()"]
        check_consistent_shape["check_consistent_shape()"]
    end
    
    check_parameter --> range["Validates parameter
    within specified range"]
    
    check_detector --> interface["Verifies detector has
    required methods"]
    
    check_consistent_shape --> shapes["Checks data arrays
    have consistent shapes"]
```

### Data and Parameter Validation Functions

| Function | Description | Purpose |
|----------|-------------|---------|
| `check_parameter()` | Validates if a parameter is within a specified range | Parameter validation |
| `check_detector()` | Checks if an object has the required detector methods | Model validation |
| `check_consistent_shape()` | Ensures data arrays have consistent shapes | Data validation |
| `standardizer()` | Performs Z-normalization on input data | Data preprocessing |

Sources: [pyod/utils/utility.py:27-107](), [pyod/utils/utility.py:110-122](), [pyod/utils/data.py:216-275](), [pyod/utils/utility.py:125-170]()

## List and Array Manipulation Utilities

PyOD includes several utility functions for manipulating lists and arrays:

```mermaid
flowchart TD
    subgraph "List & Array Utilities"
        argmaxn["argmaxn()"]
        invert_order["invert_order()"]
        list_ops["get_list_diff()
        get_intersection()
        get_diff_elements()"]
    end
    
    argmaxn --> indices["Returns indices of 
    top n elements"]
    
    invert_order --> reverse["Inverts the order 
    of scores"]
    
    list_ops --> operations["Set operations
    for lists/arrays"]
```

### Array and Score Manipulation Functions

| Function | Description | Usage |
|----------|-------------|-------|
| `argmaxn()` | Return the indices of top n elements | Used for selecting top outliers |
| `invert_order()` | Invert the order of scores | Used when combining detector scores |
| `get_list_diff()` | Get elements in first list but not second | General list manipulation |
| `get_intersection()` | Get overlapping elements between lists | General list manipulation |
| `get_diff_elements()` | Get elements unique to either list | General list manipulation |

Sources: [pyod/utils/utility.py:348-389](), [pyod/utils/utility.py:392-428](), [pyod/utils/utility.py:281-345]()

## Visualization Utilities

PyOD provides functions for visualizing outlier detection results:

```mermaid
flowchart TD
    subgraph "Visualization Utilities"
        visualize["visualize()"]
        data_visualize["data_visualize()"]
    end
    
    visualize --> plot1["Plots:
    - Train ground truth
    - Train prediction 
    - Test ground truth
    - Test prediction"]
    
    data_visualize --> plot2["Visualizes synthetic
    clustered data"]
```

### Visualization Functions

| Function | Description | Features |
|----------|-------------|----------|
| `visualize()` | Visualize model prediction results | Shows ground truth and predictions for train/test sets |
| `data_visualize()` | Visualize synthetic clustered data | Displays inliers and outliers in generated clusters |

Sources: [pyod/utils/example.py:17-131](), [pyod/utils/example.py:133-202]()

## Integration with PyOD Workflow

The utility functions are designed to support the complete outlier detection workflow in PyOD:

```mermaid
sequenceDiagram
    participant User
    participant DataUtil as "Data Utilities"
    participant Detector as "Outlier Detector"
    participant Evaluation as "Evaluation Utilities"
    participant Viz as "Visualization"
    
    User->>DataUtil: generate_data()
    DataUtil-->>User: X_train, X_test, y_train, y_test
    
    User->>Detector: detector.fit(X_train)
    Note over Detector: Internally uses<br/>utility functions
    
    User->>Detector: detector.decision_function(X_test)
    Detector-->>User: outlier_scores
    
    User->>Detector: detector.predict(X_test)
    Detector-->>User: binary_labels
    
    User->>Evaluation: evaluate_print(clf_name, y_test, outlier_scores)
    Evaluation-->>User: ROC AUC, Precision@n
    
    User->>Viz: visualize(results)
    Viz-->>User: Visualization output
```

Sources: [pyod/utils/data.py:113-213](), [pyod/utils/data.py:278-302](), [pyod/utils/example.py:17-131]()

## Ensemble-Related Utilities

Several utility functions specifically support ensemble methods in PyOD:

### Bagging and Sampling Functions

| Function | Description | Application |
|----------|-------------|------------|
| `generate_bagging_indices()` | Generate indices for feature bagging | Used in Feature Bagging ensemble |
| `generate_indices()` | Generate random indices for sampling | General sampling function |
| `get_optimal_n_bins()` | Determine optimal number of bins for histograms | Used in histogram-based methods |

These functions support ensemble methods like Feature Bagging, LSCP, and SUOD described in [Ensemble Methods](3.4).

Sources: [pyod/utils/utility.py:471-512](), [pyod/utils/utility.py:515-548](), [pyod/utils/utility.py:552-588]()

## Example Usage

Here's a typical workflow using PyOD's utilities:

1. Generate synthetic data for testing:
```python
from pyod.utils.data import generate_data
X_train, X_test, y_train, y_test = generate_data(n_train=200, n_test=100, contamination=0.1)
```

2. Train a detector and get predictions:
```python
from pyod.models.knn import KNN
clf = KNN()
clf.fit(X_train)
y_test_scores = clf.decision_function(X_test)
```

3. Evaluate the model performance:
```python
from pyod.utils.data import evaluate_print
evaluate_print("KNN", y_test, y_test_scores)
```

4. Visualize the results:
```python
from pyod.utils.example import visualize
visualize("KNN", X_train, y_train, X_test, y_test, 
          clf.labels_, clf.predict(X_test))
```

Sources: [examples/generate_data_cluster_example.py:1-80](), [examples/generate_data_categorical_example.py:1-49]()

## Summary

The PyOD utility modules provide essential functionality for the complete outlier detection workflow, from data generation to evaluation and visualization. These utilities are designed to work together seamlessly and support all the outlier detection algorithms available in PyOD.

The main utility components are:

1. **Data utilities** - For generating synthetic data and evaluating results
2. **Statistical utilities** - For performing statistical calculations
3. **Validation utilities** - For checking parameters and data integrity
4. **Array manipulation utilities** - For manipulating scores and lists
5. **Visualization utilities** - For visualizing results

These utilities form the foundation for implementing, testing, and evaluating outlier detection algorithms in the PyOD library.

---

# Page: Data Generation

# Data Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/pyod.utils.rst](docs/pyod.utils.rst)
- [examples/generate_data_categorical_example.py](examples/generate_data_categorical_example.py)
- [examples/generate_data_cluster_example.py](examples/generate_data_cluster_example.py)
- [pyod/test/test_data.py](pyod/test/test_data.py)
- [pyod/utils/data.py](pyod/utils/data.py)
- [pyod/utils/example.py](pyod/utils/example.py)

</details>



## Purpose and Scope

This document describes the data generation utilities provided by PyOD for creating synthetic datasets to test and evaluate outlier detection algorithms. These utilities allow users to generate controlled datasets with known outlier distributions, making it easier to benchmark algorithm performance. For information about evaluating detection performance with these datasets, see [Evaluation Metrics](#4.2).

## Overview

PyOD provides three main data generation functions, each designed to create different types of synthetic data with controlled contamination rates (proportion of outliers). These functions help researchers and practitioners test outlier detection algorithms under various data distributions and patterns.

```mermaid
graph TD
    subgraph "PyOD Data Generation Utilities"
        A["generate_data()"] --> D["Standard Data<br>Gaussian inliers<br>Uniform outliers"]
        B["generate_data_clusters()"] --> E["Clustered Data<br>Multiple clusters<br>Varying densities"]
        C["generate_data_categorical()"] --> F["Categorical Data<br>Discrete categories"]
    end
    
    D --> G["Testing<br>Algorithm Performance"]
    E --> G
    F --> G
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [pyod/utils/data.py:113-213](), [pyod/utils/data.py:305-509](), [pyod/utils/data.py:512-652]()

## Standard Data Generation

The `generate_data()` function creates simple synthetic datasets where normal data is generated using a multivariate Gaussian distribution and outliers are generated using a uniform distribution.

### Function Signature and Parameters

```python
generate_data(n_train=1000, n_test=500, n_features=2, contamination=0.1,
              train_only=False, offset=10, behaviour='new',
              random_state=None, n_nan=0, n_inf=0)
```

Key parameters:
- `n_train`: Number of training points to generate (default: 1000)
- `n_test`: Number of test points to generate (default: 500)
- `n_features`: Number of features/dimensions (default: 2)
- `contamination`: Proportion of outliers in the dataset (default: 0.1)
- `train_only`: If True, generate only training data (default: False)
- `random_state`: Controls random seed for reproducibility

Sources: [pyod/utils/data.py:113-213]()

### Data Generation Process

```mermaid
flowchart TD
    A["Initialize random state"] --> B["Calculate number of<br>inliers/outliers"]
    B --> C["Generate training data<br>_generate_data()"]
    C --> D["Return only training data<br>if train_only=True"]
    D --> E["Generate test data<br>_generate_data()"]
    E --> F["Return data in requested format<br>X_train, X_test, y_train, y_test"]
    
    subgraph "_generate_data() internal function"
        G["Generate inliers using<br>Gaussian distribution"] --> H["Generate outliers using<br>uniform distribution"]
        H --> I["Combine data and<br>create labels"]
        I --> J["Handle NaN/inf values<br>if requested"]
    end
```

Sources: [pyod/utils/data.py:28-85](), [pyod/utils/data.py:113-213]()

### Output Format

The function returns data in the format:
- `X_train`: Training features of shape (n_train, n_features)
- `X_test`: Test features of shape (n_test, n_features)
- `y_train`: Training labels of shape (n_train,), where 0 indicates inliers and 1 indicates outliers
- `y_test`: Test labels of shape (n_test,)

## Clustered Data Generation

The `generate_data_clusters()` function creates more complex data patterns with multiple clusters of varying sizes and densities. This is especially useful for testing algorithms against challenging scenarios like low-density regions and global outliers.

### Function Signature and Parameters

```python
generate_data_clusters(n_train=1000, n_test=500, n_clusters=2,
                       n_features=2, contamination=0.1, size='same',
                       density='same', dist=0.25, random_state=None,
                       return_in_clusters=False)
```

Key parameters:
- `n_clusters`: Number of clusters to generate (default: 2)
- `size`: Whether clusters should have the same or different sizes ('same' or 'different')
- `density`: Whether clusters should have the same or different densities ('same' or 'different')
- `dist`: Distance between clusters (0.0 to 1.0, default: 0.25)
- `return_in_clusters`: If True, return data separated by clusters (default: False)

Sources: [pyod/utils/data.py:305-509]()

### Data Structure

```mermaid
graph TD
    subgraph "Clustered Data Generation"
        A["Input Parameters"] --> B["Calculate cluster sizes"]
        B --> C["Calculate cluster densities"]
        C --> D["Generate clusters using make_blobs"]
        D --> E["Add outliers to each cluster"]
        E --> F["Combine clusters"]
        F --> G["Split into train/test sets"]
    end
    
    subgraph "Output Options"
        G --> H["Return combined data<br>X_train, X_test, y_train, y_test"]
        G --> I["Return data by clusters<br>X_clusters, y_clusters"]
    end
```

Sources: [pyod/utils/data.py:305-509]()

## Categorical Data Generation

The `generate_data_categorical()` function creates synthetic categorical data, which is useful for testing algorithms that can handle non-numeric features.

### Function Signature and Parameters

```python
generate_data_categorical(n_train=1000, n_test=500, n_features=2,
                          n_informative=2, n_category_in=2,
                          n_category_out=2, contamination=0.1,
                          shuffle=True, random_state=None)
```

Key parameters:
- `n_informative`: Number of informative features in outlier points (default: 2)
- `n_category_in`: Number of categories in inlier points (default: 2)
- `n_category_out`: Number of categories in outlier points (default: 2)
- `shuffle`: Whether to shuffle inliers for more noise (default: True)

Sources: [pyod/utils/data.py:512-652]()

## Data Visualization

PyOD also provides utilities to visualize generated data, particularly through the `visualize()` and `data_visualize()` functions in the `example.py` module.

```mermaid
flowchart LR
    subgraph "Data Generation"
        A["generate_data()"]
        B["generate_data_clusters()"]
        C["generate_data_categorical()"]
    end
    
    subgraph "Visualization Utilities"
        D["visualize()"]
        E["data_visualize()"]
    end
    
    subgraph "Evaluation"
        F["evaluate_print()"]
    end
    
    A --> D
    B --> E
    C -.-> D
    
    D --> F
    E --> F
```

Sources: [pyod/utils/example.py:17-131](), [pyod/utils/example.py:133-201]()

## Usage Examples

### Standard Data Generation

```python
from pyod.utils.data import generate_data

# Generate data with 10% outliers
X_train, X_test, y_train, y_test = generate_data(
    n_train=200,
    n_test=100,
    n_features=2,
    contamination=0.1,
    random_state=42
)

# X_train shape: (200, 2)
# y_train: binary labels where 0=inlier, 1=outlier
```

### Clustered Data Generation

```python
from pyod.utils.data import generate_data_clusters

# Generate clustered data with varying densities
X_train, X_test, y_train, y_test = generate_data_clusters(
    n_train=200,
    n_test=100,
    n_clusters=3,
    n_features=2,
    size='different',
    density='different',
    contamination=0.1,
    random_state=42
)
```

Sources: [examples/generate_data_cluster_example.py:28-38](), [examples/generate_data_cluster_example.py:46-56]()

### Categorical Data Generation

```python
from pyod.utils.data import generate_data_categorical

# Generate categorical data
X_train, X_test, y_train, y_test = generate_data_categorical(
    n_train=200,
    n_test=50,
    n_category_in=8,
    n_category_out=5,
    n_informative=1,
    n_features=1,
    contamination=0.1,
    shuffle=True,
    random_state=42
)
```

Sources: [examples/generate_data_categorical_example.py:27-32]()

## Code Implementation Details

The data generation functionality is primarily implemented in the `pyod.utils.data` module. The core of the implementation is based on generating controlled distributions with known outlier patterns:

1. For standard data, inliers are generated using Gaussian distributions and outliers using uniform distributions
2. For clustered data, the sklearn's `make_blobs` function is used to create multiple clusters
3. For categorical data, discrete categories are created with different distributions for inliers and outliers

```mermaid
classDiagram
    class DataGenerationFunctions {
        +generate_data()
        +generate_data_clusters()
        +generate_data_categorical()
    }
    
    class HelperFunctions {
        +_generate_data()
        +get_outliers_inliers()
        +check_consistent_shape()
    }
    
    class VisualizationFunctions {
        +visualize()
        +data_visualize()
    }
    
    class EvaluationFunctions {
        +evaluate_print()
    }
    
    DataGenerationFunctions --> HelperFunctions: uses
    DataGenerationFunctions --> VisualizationFunctions: supports
    VisualizationFunctions --> HelperFunctions: uses
    DataGenerationFunctions --> EvaluationFunctions: supports
```

Sources: [pyod/utils/data.py](), [pyod/utils/example.py]()

## Integration in Outlier Detection Workflow

The data generation utilities are typically used as the first step in the outlier detection workflow, providing controlled data to evaluate algorithm performance.

```mermaid
flowchart LR
    A["Data Generation"] --> B["Model Initialization"]
    B --> C["Model Fitting"]
    C --> D["Prediction"]
    D --> E["Evaluation"]
    
    subgraph "Data Generation Step"
        A1["generate_data()"]
        A2["generate_data_clusters()"]
        A3["generate_data_categorical()"]
    end
    
    A --- A1
    A --- A2
    A --- A3
```

Sources: [examples/generate_data_cluster_example.py:58-79]()

## Testing and Validation

The data generation functions include extensive parameter validation to ensure proper usage. The test file `test_data.py` contains comprehensive tests for all data generation functions to ensure their correctness.

Key validations include:
- Checking contamination is between 0 and 0.5
- Validating feature dimensions
- Ensuring proper cluster configuration
- Verifying the actual proportion of outliers matches the requested contamination rate

Sources: [pyod/test/test_data.py:37-54](), [pyod/test/test_data.py:88-106](), [pyod/test/test_data.py:193-212]()

---

# Page: Evaluation Metrics

# Evaluation Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyod/test/test_combination.py](pyod/test/test_combination.py)
- [pyod/test/test_stat_models.py](pyod/test/test_stat_models.py)
- [pyod/test/test_utility.py](pyod/test/test_utility.py)
- [pyod/utils/__init__.py](pyod/utils/__init__.py)
- [pyod/utils/stat_models.py](pyod/utils/stat_models.py)
- [pyod/utils/utility.py](pyod/utils/utility.py)

</details>



## Introduction

The PyOD library provides several utility functions for evaluating outlier detection model performance. These metrics are essential for comparing different algorithms, tuning hyperparameters, and understanding model effectiveness at identifying anomalies. This page documents the evaluation metrics available in PyOD.

For information about data generation utilities for testing, see [Data Generation](#4.1). For combining scores from multiple detectors, see [Score Combination Methods](#4.3).

Sources: [pyod/utils/utility.py:201-229](), [pyod/utils/__init__.py:1-28]()

## Core Evaluation Functions

PyOD provides several functions for converting raw outlier scores to binary labels and evaluating detector performance.

### Converting Outlier Scores to Labels

Raw outlier scores from detection algorithms need to be converted to binary labels (0 for inliers, 1 for outliers) for evaluation. PyOD offers two primary functions for this conversion:

#### score_to_label

Converts scores to labels based on a specified outlier fraction:

```python
from pyod.utils.utility import score_to_label

# Convert raw scores to binary labels, assuming 10% are outliers
binary_labels = score_to_label(outlier_scores, outliers_fraction=0.1)
```

This function uses percentile-based thresholding to identify the top n% of scores as outliers.

#### get_label_n

Assigns label 1 (outlier) to the top n instances with the highest outlier scores:

```python
from pyod.utils.utility import get_label_n

# Convert the top 10 scores to outliers
# If n is not provided, infer from ground truth labels
binary_labels = get_label_n(y, outlier_scores, n=10)
```

Sources: [pyod/utils/utility.py:173-198](), [pyod/utils/utility.py:232-278](), [pyod/test/test_utility.py:185-205]()

### Precision at Rank n

The `precision_n_scores` function calculates how many of the top n ranked instances (by outlier score) are true outliers:

```python
from pyod.utils.utility import precision_n_scores

# Calculate precision at rank n
# If n is not specified, it's inferred from ground truth
precision = precision_n_scores(y_true, outlier_scores, n=None)
```

This metric is particularly useful for imbalanced datasets where outliers are rare, as it focuses on the precision of the most anomalous instances according to the detector.

Sources: [pyod/utils/utility.py:201-229](), [pyod/test/test_utility.py:181-183]()

## Evaluation Process Diagram

```mermaid
graph TD
    RawScores["Raw Outlier Scores"] --> ConvertToLabels["Convert to Binary Labels"]
    ConvertToLabels --> Evaluate["Evaluate Performance"]
    
    ConvertToLabels --> ScoreToLabel["score_to_label()"]
    ConvertToLabels --> GetLabelN["get_label_n()"]
    
    Evaluate --> PrecisionN["precision_n_scores()"]
    Evaluate --> ROC["ROC/AUC (via sklearn)"]
    Evaluate --> AP["Average Precision (via sklearn)"]
```

Sources: [pyod/utils/utility.py:173-229]()

## Statistical Utility Functions

PyOD includes several statistical functions that can be used for more advanced evaluation purposes:

### Pearson Correlation

- `wpearsonr`: Calculates weighted Pearson correlation between two samples.
- `pearsonr_mat`: Calculates a matrix of Pearson correlations (row-wise).

### Distance Calculations

- `pairwise_distances_no_broadcast`: Calculates row-wise Euclidean distance between matrices without broadcasting.

### Empirical Cumulative Distribution Function

- `column_ecdf`: Computes column-wise empirical cumulative distribution function.

Sources: [pyod/utils/stat_models.py:22-252](), [pyod/test/test_stat_models.py:44-116]()

## Evaluation Code Entities

```mermaid
graph LR
    subgraph "Evaluation Concepts"
        PC["Precision Calculation"]
        TH["Thresholding"]
        TS["Top Scoring"]
        OF["Outlier Fraction"]
    end
    
    subgraph "PyOD Utility Functions"
        PNS["precision_n_scores()"]
        GLN["get_label_n()"]
        STL["score_to_label()"]
    end
    
    PC --> PNS
    TS --> GLN
    TH --> GLN
    TH --> STL
    OF --> STL
    
    PNS --> sklearn["sklearn.metrics.precision_score()"]
    GLN --> PNS
```

Sources: [pyod/utils/utility.py:201-278]()

## Typical Evaluation Workflow

```mermaid
sequenceDiagram
    participant User
    participant Detector as "OutlierDetector"
    participant Utils as "pyod.utils.utility"
    participant Metrics as "sklearn.metrics"
    
    User->>Detector: fit(X_train)
    User->>Detector: decision_function(X_test)
    Detector-->>User: outlier_scores
    
    User->>Utils: get_label_n(y_test, outlier_scores)
    Utils-->>User: binary_labels
    
    User->>Utils: precision_n_scores(y_test, outlier_scores)
    Utils->>Utils: get_label_n(y_test, outlier_scores)
    Utils->>Metrics: precision_score(y_test, binary_labels)
    Metrics-->>Utils: precision
    Utils-->>User: precision@n
```

Sources: [pyod/utils/utility.py:201-229](), [pyod/utils/utility.py:232-278]()

## Example Usage

### Basic Evaluation Example

```python
from pyod.models.knn import KNN
from pyod.utils.utility import precision_n_scores
from sklearn.metrics import roc_auc_score

# Assuming X_train, X_test, y_test are available
# Train a KNN outlier detector
clf = KNN()
clf.fit(X_train)

# Get outlier scores
scores = clf.decision_function(X_test)

# Calculate precision@n
precision = precision_n_scores(y_test, scores)

# Calculate ROC-AUC score (using sklearn directly)
auc = roc_auc_score(y_test, scores)

print(f"Precision@n: {precision:.4f}, ROC-AUC: {auc:.4f}")
```

### Comparing Multiple Models

```python
from pyod.models.knn import KNN
from pyod.models.lof import LOF
from pyod.models.iforest import IForest
from pyod.utils.utility import precision_n_scores

# Initialize detectors
models = {
    'KNN': KNN(),
    'LOF': LOF(),
    'IForest': IForest()
}

# Train and evaluate each model
results = {}
for name, clf in models.items():
    clf.fit(X_train)
    scores = clf.decision_function(X_test)
    results[name] = {
        'precision@n': precision_n_scores(y_test, scores),
        'roc_auc': roc_auc_score(y_test, scores)
    }

# Display results in a table format
for name, metrics in results.items():
    print(f"{name}: Precision@n={metrics['precision@n']:.4f}, ROC-AUC={metrics['roc_auc']:.4f}")
```

Sources: [pyod/utils/utility.py:173-229](), [pyod/test/test_utility.py:171-273]()

## Best Practices

### Handling Imbalanced Datasets

Outlier detection datasets are typically imbalanced (few outliers, many inliers). Precision@n is particularly useful in these cases as it focuses on the precision of the top n ranked instances.

### Choosing the Right Evaluation Metrics

- **Precision@n**: When you want to evaluate how many true outliers are in the top n predictions
- **ROC-AUC**: For overall detection performance across all possible thresholds
- **Average Precision**: Alternative to ROC-AUC for imbalanced datasets

### Setting Appropriate Thresholds

When converting scores to labels:
- Use `score_to_label` when you know the approximate fraction of outliers
- Use `get_label_n` when you want to match a specific number of outliers in the ground truth

### Consistent Comparison

For fair comparison between models:
- Use the same evaluation metrics
- Use consistent parameters (e.g., same n value for precision@n)
- Apply the same thresholding strategy
- Consider cross-validation for more robust evaluation

Sources: [pyod/utils/utility.py:201-229](), [pyod/test/test_utility.py:171-273]()

---

# Page: Score Combination Methods

# Score Combination Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/abod_example.py](examples/abod_example.py)
- [examples/cblof_example.py](examples/cblof_example.py)
- [examples/comb_example.py](examples/comb_example.py)
- [examples/feature_bagging_example.py](examples/feature_bagging_example.py)
- [examples/hbos_example.py](examples/hbos_example.py)
- [examples/iforest_example.py](examples/iforest_example.py)
- [examples/knn_example.py](examples/knn_example.py)
- [examples/lof_example.py](examples/lof_example.py)
- [examples/mcd_example.py](examples/mcd_example.py)
- [examples/ocsvm_example.py](examples/ocsvm_example.py)
- [examples/pca_example.py](examples/pca_example.py)
- [examples/sos_example.py](examples/sos_example.py)
- [pyod/models/abod.py](pyod/models/abod.py)
- [pyod/models/combination.py](pyod/models/combination.py)
- [pyod/models/hbos.py](pyod/models/hbos.py)
- [pyod/models/iforest.py](pyod/models/iforest.py)
- [pyod/models/knn.py](pyod/models/knn.py)
- [pyod/models/lof.py](pyod/models/lof.py)
- [pyod/models/ocsvm.py](pyod/models/ocsvm.py)

</details>



## Purpose and Scope

This document details the score combination methods available in PyOD for merging outlier scores from multiple detectors. These methods are essential when employing ensemble approaches to outlier detection, enabling users to leverage the strengths of different algorithms while minimizing their individual weaknesses. For information about ensemble models like Feature Bagging or LSCP, see [Ensemble Methods](#3.4).

## Overview

Score combination methods address a fundamental question in ensemble-based outlier detection: given multiple outlier scores from different detectors, how do we combine them into a single, more reliable score? PyOD provides several combination strategies, each with specific strengths for different scenarios.

```mermaid
flowchart TD
    subgraph "Score Matrix"
        SM["N samples × M detectors"]
    end

    subgraph "Combination Methods"
        AV["average()"]
        WA["average() with weights"]
        MX["maximization()"]
        MD["median()"]
        MV["majority_vote()"]
        AOM["aom()"]
        MOA["moa()"]
    end

    subgraph "Combined Score"
        CS["N samples × 1 score"]
    end

    SM --> AV & WA & MX & MD & MV & AOM & MOA
    AV & WA & MX & MD & MV & AOM & MOA --> CS

    style SM fill:white,stroke:black
    style CS fill:white,stroke:black
```

Sources:
- [pyod/models/combination.py:1-178]()
- [examples/comb_example.py:1-101]()

## Available Combination Methods

PyOD supports the following score combination methods:

### Average

The simplest combination method that computes the mean of all outlier scores. Optionally, weights can be specified for each detector.

```python
average(scores, estimator_weights=None)
```

#### Parameters:
- **scores**: numpy array of shape (n_samples, n_estimators) - Score matrix from multiple estimators
- **estimator_weights**: list of shape (1, n_estimators) - Optional weights for each estimator

Sources:
- [pyod/models/combination.py:101-119]()
- [examples/comb_example.py:82-84]()

### Maximization

Takes the maximum outlier score across all detectors for each sample. This approach is effective when we only need one detector to identify an outlier correctly.

```python
maximization(scores)
```

#### Parameters:
- **scores**: numpy array of shape (n_samples, n_estimators) - Score matrix from multiple estimators

Sources:
- [pyod/models/combination.py:122-137]()
- [examples/comb_example.py:86-88]()

### Median

Takes the median of outlier scores from all detectors. Compared to average, median is more robust to extreme values or poorly performing detectors.

```python
median(scores)
```

#### Parameters:
- **scores**: numpy array of shape (n_samples, n_estimators) - Score matrix from multiple estimators

Sources:
- [pyod/models/combination.py:162-177]()
- [examples/comb_example.py:90-92]()

### Majority Vote

Combines scores using a voting mechanism, where each detector contributes a vote toward the final decision. Optional weights can be specified for each detector.

```python
majority_vote(scores, weights=None)
```

#### Parameters:
- **scores**: numpy array of shape (n_samples, n_estimators) - Score matrix from multiple estimators
- **weights**: numpy array of shape (1, n_estimators) - Optional weights for each estimator

Sources:
- [pyod/models/combination.py:140-159]()

### Average of Maximum (AOM)

More advanced combination method based on the theoretical framework described in Aggarwal and Sathe's paper. AOM divides detectors into subgroups, takes the maximum score within each subgroup, and then averages these maximum scores.

```python
aom(scores, n_buckets=5, method='static', bootstrap_estimators=False, random_state=None)
```

#### Parameters:
- **scores**: numpy array of shape (n_samples, n_estimators) - Score matrix from multiple estimators
- **n_buckets**: int - Number of subgroups to build
- **method**: {'static', 'dynamic'} - Method to build subgroups
- **bootstrap_estimators**: bool - Whether estimators are drawn with replacement
- **random_state**: int, RandomState instance or None - Random state for reproducibility

Sources:
- [pyod/models/combination.py:21-58]()
- [examples/comb_example.py:94-96]()

### Maximization of Average (MOA)

Complement to AOM. MOA divides detectors into subgroups, takes the average score within each subgroup, and then takes the maximum of these average scores.

```python
moa(scores, n_buckets=5, method='static', bootstrap_estimators=False, random_state=None)
```

#### Parameters:
- **scores**: numpy array of shape (n_samples, n_estimators) - Score matrix from multiple estimators
- **n_buckets**: int - Number of subgroups to build
- **method**: {'static', 'dynamic'} - Method to build subgroups
- **bootstrap_estimators**: bool - Whether estimators are drawn with replacement
- **random_state**: int, RandomState instance or None - Random state for reproducibility

Sources:
- [pyod/models/combination.py:61-98]()
- [examples/comb_example.py:98-100]()

## Implementation Details and Dependencies

PyOD's score combination methods are implemented as wrappers around functions from the `combo` package. This dependency needs to be installed separately with `pip install combo`.

```mermaid
classDiagram
    class PyODCombination {
        +aom(scores, n_buckets, method, bootstrap_estimators, random_state)
        +moa(scores, n_buckets, method, bootstrap_estimators, random_state)
        +average(scores, estimator_weights)
        +maximization(scores)
        +majority_vote(scores, weights)
        +median(scores)
    }
    
    class ComboPkg {
        +score_comb.aom()
        +score_comb.moa()
        +score_comb.average()
        +score_comb.maximization()
        +score_comb.majority_vote()
        +score_comb.median()
    }
    
    PyODCombination ..> ComboPkg : "depends on"
```

Sources:
- [pyod/models/combination.py:8-18]()

## Usage Example

The following example demonstrates how to use various score combination methods with 20 kNN detectors with different neighbor settings:

```python
# Initialize 20 base detectors for combination
k_list = [10, 20, 30, ..., 200]
train_scores = np.zeros([X_train.shape[0], n_clf])
test_scores = np.zeros([X_test.shape[0], n_clf])

# Train detectors and collect scores
for i in range(n_clf):
    k = k_list[i]
    clf = KNN(n_neighbors=k, method='largest')
    clf.fit(X_train_norm)
    train_scores[:, i] = clf.decision_scores_
    test_scores[:, i] = clf.decision_function(X_test_norm)

# Normalize scores before combination
train_scores_norm, test_scores_norm = standardizer(train_scores, test_scores)

# Apply different combination methods
y_by_average = average(test_scores_norm)
y_by_maximization = maximization(test_scores_norm)
y_by_median = median(test_scores_norm)
y_by_aom = aom(test_scores_norm, n_buckets=5)
y_by_moa = moa(test_scores_norm, n_buckets=5)
```

Sources:
- [examples/comb_example.py:60-100]()

## Integration with PyOD Workflow

Score combination methods are typically used at the end of an outlier detection workflow, after multiple detectors have been trained and have produced their scores. They play a crucial role in ensemble detection approaches.

```mermaid
sequenceDiagram
    participant User
    participant Detector1 as "Detector 1 (e.g., KNN)"
    participant Detector2 as "Detector 2 (e.g., LOF)"
    participant Detector3 as "Detector 3 (e.g., HBOS)"
    participant Combination as "Score Combination"
    participant Evaluation as "Evaluation"

    User->>Detector1: fit(X_train)
    User->>Detector2: fit(X_train)
    User->>Detector3: fit(X_train)
    
    User->>Detector1: decision_function(X_test)
    Detector1-->>User: scores_1
    User->>Detector2: decision_function(X_test)
    Detector2-->>User: scores_2
    User->>Detector3: decision_function(X_test)
    Detector3-->>User: scores_3
    
    Note over User: Combine scores into matrix
    User->>Combination: aom(scores_matrix)
    Combination-->>User: combined_scores
    
    User->>Evaluation: evaluate_print("Combined", y_test, combined_scores)
    Evaluation-->>User: ROC AUC, Precision@n
```

Sources:
- [examples/comb_example.py:60-100]()
- [pyod/models/combination.py:21-177]()

## Best Practices

1. **Normalize scores** before combination to ensure they're on the same scale
2. **Consider detector diversity** when building ensembles - combining different types of detectors often yields better results
3. **Experiment with different combination methods** for your specific dataset
4. **Use AOM/MOA** for more robust combination when you have many detectors
5. **Consider weighted average** if you have prior knowledge about detector performance

## Related Components

Score combination methods complement other ensemble techniques in PyOD:

| Component | Description | Relationship to Score Combination |
|-----------|-------------|-----------------------------------|
| Feature Bagging | Builds multiple detectors on random feature subsets | Can use score combination methods to merge results |
| LSCP | Locally Selective Combination in Parallel | Uses combination methods at its core |
| XGBOD | Extreme Gradient Boosting Outlier Detection | Uses detector outputs as features |
| SUOD | Scalable Unsupervised Outlier Detection | Can accelerate ensemble methods that use score combination |

Sources:
- [pyod/models/combination.py:1-178]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES.txt](CHANGES.txt)
- [README.rst](README.rst)
- [docs/about.rst](docs/about.rst)
- [docs/api_cc.rst](docs/api_cc.rst)
- [docs/index.rst](docs/index.rst)
- [docs/pubs.rst](docs/pubs.rst)
- [docs/pyod.models.rst](docs/pyod.models.rst)
- [docs/zreferences.bib](docs/zreferences.bib)
- [pyod/version.py](pyod/version.py)

</details>



This page documents the advanced capabilities of PyOD that help users address specific challenges when working with outlier detection at scale, managing trained models, leveraging GPU acceleration, and handling uncertainty in prediction processes. This includes features beyond the basic model training and prediction covered in the API Reference [API Reference](#2.2).

## SUOD for Acceleration

SUOD is a specialized acceleration framework implemented in PyOD for efficient large-scale unsupervised outlier detection. It enables both fast training and prediction when dealing with multiple detection algorithms simultaneously.

### How SUOD Works

SUOD accelerates outlier detection through three key mechanisms:

1. **Parallel processing**: Distributes training and prediction tasks across multiple cores
2. **Balanced scheduling**: Optimizes workload distribution through cost-driven task scheduling
3. **Approximate nearest neighbor**: Uses random projection for dimensionality reduction

```mermaid
graph TD
    subgraph "SUOD Framework"
        SUOD["SUOD Class"] --> BEL["base_estimators_"]
        SUOD --> N_JOBS["n_jobs Parameter"]
        SUOD --> COMBINATION["combination Method"]
        SUOD --> FIT["fit(X)"]
        SUOD --> PREDICT["predict(X)"]

        FIT --> PARALLEL_TRAINING["Parallel Training"]
        PREDICT --> PARALLEL_PREDICT["Parallel Prediction"]
        
        PARALLEL_TRAINING --> COST_PREDICTOR["Cost Predictor"]
        PARALLEL_TRAINING --> TASK_SCHEDULER["Task Scheduler"]
        
        COST_PREDICTOR --> JOBLIBPAR["joblib.Parallel"]
        TASK_SCHEDULER --> JOBLIBPAR
        JOBLIBPAR --> DET1["Detector 1"]
        JOBLIBPAR --> DET2["Detector 2"]
        JOBLIBPAR --> DETN["Detector N"]
    end
```

Sources: [README.rst:297-319]()

### Example Usage

The following demonstrates how to use SUOD to train multiple outlier detection models in parallel:

```python
from pyod.models.suod import SUOD
from pyod.models.lof import LOF
from pyod.models.copod import COPOD
from pyod.models.iforest import IForest

# Initialize a group of outlier detectors for acceleration
detector_list = [LOF(n_neighbors=15), LOF(n_neighbors=20),
                 LOF(n_neighbors=25), LOF(n_neighbors=35),
                 COPOD(), IForest(n_estimators=100),
                 IForest(n_estimators=200)]

# Configure SUOD with parallel processing and score combination method
clf = SUOD(base_estimators=detector_list, n_jobs=2, combination='average',
           verbose=False)

# Use SUOD as you would any outlier detector
clf.fit(X_train)
y_test_pred = clf.predict(X_test)
```

Sources: [README.rst:306-319]()

## Model Persistence

PyOD supports model persistence to save and load trained models for later use, which is crucial for production environments.

### Model Persistence Workflow

```mermaid
flowchart TD
    subgraph "Model Persistence"
        A["Training Phase"] --> B["Trained Model"]
        B --> C["Save Model with joblib.dump()"]
        C --> D["Model File on Disk (.joblib)"]
        D --> E["Load Model with joblib.load()"]
        E --> F["Loaded Model"]
        F --> G["Prediction Phase"]
    end

    subgraph "Key Functions"
        DUMP["joblib.dump(clf, filename)"]
        LOAD["joblib.load(filename)"]
    end

    C --- DUMP
    E --- LOAD
```

Sources: [README.rst:269-291]()

### Basic Save and Load

To save and load models in PyOD, the recommended approach is to use `joblib`:

```python
from joblib import dump, load

# After training a model
# Save the trained model to disk
dump(clf, 'clf.joblib')

# Later, load the model
clf = load('clf.joblib')

# Use the loaded model for prediction
y_test_scores = clf.decision_function(X_test)
```

### Neural Network Considerations

Deep learning models require special attention when saving and loading due to their architecture. As noted in the documentation, there are specific considerations for neural network models in PyOD. These are discussed in GitHub issues [#328](https://github.com/yzhao062/pyod/issues/328#issuecomment-917192704) and [#88](https://github.com/yzhao062/pyod/issues/88#issuecomment-615343139).

Sources: [README.rst:269-291]()

## GPU Acceleration

PyOD Version 2 has significantly expanded its deep learning support by integrating 12 neural models into a PyTorch-based framework. This enables GPU acceleration for these models when PyTorch is configured to use GPU.

### PyOD's Deep Learning Architecture

```mermaid
graph TD
    subgraph "PyOD Deep Learning Architecture"
        BDLE["BaseDetector"] --> BDLDET["BaseDeepLearningDetector"]
        BDLDET --> AE["AutoEncoder"]
        BDLDET --> VAE["Variational AutoEncoder"]
        BDLDET --> DSVDD["DeepSVDD"]
        
        BDLE --> GAN["GAN-based Models"]
        GAN --> ANOGAN["AnoGAN"]
        GAN --> SOGAAL["SO_GAAL"]
        GAN --> MOGAAL["MO_GAAL"]
        GAN --> ALAD["ALAD"]
        
        TDS["TorchDataset"] --- BDLDET
        OPTI["PyTorch Optimizers"] --- BDLDET
        LOSSES["PyTorch Loss Functions"] --- BDLDET
    end
```

Sources: [README.rst:62-66](), [CHANGES.txt:189-199]()

### Enabling GPU Acceleration

When using PyOD's deep learning models, GPU acceleration is automatically available when PyTorch is properly configured with CUDA. Deep learning models in PyOD such as AutoEncoder, VAE, DeepSVDD, and GAN-based models will utilize the GPU if available.

The key classes supporting GPU acceleration include:

- `pyod.models.auto_encoder.AutoEncoder`
- `pyod.models.vae.VAE`
- `pyod.models.deep_svdd.DeepSVDD`
- `pyod.models.so_gaal.SO_GAAL`
- `pyod.models.mo_gaal.MO_GAAL`
- `pyod.models.anogan.AnoGAN`
- `pyod.models.alad.ALAD`
- `pyod.models.ae1svm.AE1SVM`
- `pyod.models.devnet.DevNet`

Sources: [README.rst:62-66](), [CHANGES.txt:189-199](), [docs/pyod.models.rst:38-137]()

## Thresholding Outlier Scores

PyOD provides advanced thresholding methods through integration with PyThresh, which allows for data-driven approaches to set the contamination level rather than using arbitrary values.

### Thresholding Workflow

```mermaid
flowchart TD
    subgraph "Outlier Score Thresholding Process"
        A["Raw Outlier Scores"] --> B["Thresholding Method"]
        B --> C["Binary Labels (0/1)"]
        
        subgraph "Available Thresholding Methods"
            FILTER["FILTER"]
            MAD["MAD"]
            KDE["KDE"]
            MED["MEDIAN"]
            AUTO["AUTO"]
        end
        
        B --- FILTER
        B --- MAD
        B --- KDE
        B --- MED
        B --- AUTO
    end
```

Sources: [README.rst:323-337]()

### Using Thresholding Methods

To use a thresholding method for automatically determining the contamination level:

```python
from pyod.models.knn import KNN
from pyod.models.thresholds import FILTER

# Set the outlier detection method with automatic thresholding
clf = KNN(contamination=FILTER())
clf.fit(X_train)

# Labels are determined using the FILTER thresholding method
```

Various thresholding methods are available through the `pyod.models.thresholds` module, and additional details can be found in the [thresholding documentation](https://github.com/yzhao062/pyod/blob/master/docs/thresholding.rst).

Sources: [README.rst:323-337](), [CHANGES.txt:175]()

## Advanced Prediction Capabilities

PyOD offers advanced prediction capabilities for assessing confidence in predictions and handling uncertain cases.

### Prediction Confidence and Rejection

```mermaid
graph TD
    subgraph "Advanced Prediction Workflow"
        SCORES["decision_scores_"] --> CONF["predict_confidence()"]
        SCORES --> PROBA["predict_proba()"]
        SCORES --> REJ["predict_with_rejection()"]
        
        CONF --> HC["High Confidence Predictions"]
        REJ --> ACCEPT["Accepted Predictions (0/1)"]
        REJ --> REJECT["Rejected Predictions (-2)"]
    end
```

Sources: [README.rst:233-234](), [CHANGES.txt:145,200]()

### Confidence Assessment

PyOD allows assessing the model's confidence in its predictions on a per-sample basis:

```python
# Get both predictions and their confidence scores
y_pred, confidence = clf.predict(X_test, return_confidence=True)

# Higher confidence values (closer to 1) indicate more reliable predictions
# Lower confidence values (closer to 0) indicate less reliable predictions
```

### Rejection Option

The rejection option allows models to abstain from making predictions when they are highly uncertain:

```python
# Get predictions with rejection option
y_pred_with_rejection = clf.predict_with_rejection(X_test)

# In the output:
# 0 = inlier
# 1 = outlier
# -2 = rejected (model abstained from making a prediction)
```

This feature was introduced in PyOD 2.0.3 and is particularly useful in high-stakes applications where making a wrong prediction could be costly.

Sources: [README.rst:233-234](), [CHANGES.txt:200]()

## LLM-powered Model Selection

PyOD 2 introduces an innovative LLM-powered model selection capability that assists users in choosing appropriate outlier detection algorithms for their specific datasets.

```mermaid
flowchart TD
    subgraph "LLM-based Model Selection"
        USER["User Dataset"] --> DATA_CHAR["Dataset Characteristics"]
        DATA_CHAR --> LLM["LLM Reasoning"]
        LLM --> ALG_REC["Algorithm Recommendations"]
        ALG_REC --> MODEL_SEL["Model Selection"]
        MODEL_SEL --> TRAINING["Model Training"]
    end
```

This feature reduces the need for manual tuning and is especially helpful for users with limited experience in outlier detection. The LLM analyzes the dataset characteristics and recommends appropriate detection algorithms based on the data properties.

Sources: [README.rst:62-66](), [docs/index.rst:72-76]()

## Summary of Advanced Features

| Feature | Description | Key Components | When to Use |
|---------|-------------|----------------|------------|
| SUOD Framework | Accelerates training and prediction of multiple detectors | `pyod.models.suod.SUOD` | When using multiple detectors on large datasets |
| Model Persistence | Save and load trained models | `joblib.dump`, `joblib.load` | For production deployment or reusing trained models |
| GPU Acceleration | Leverages GPU for neural-based models | PyTorch-based implementations | When using deep learning models and GPUs are available |
| Thresholding | Data-driven contamination level setting | `pyod.models.thresholds` | When the exact contamination rate is unknown |
| Prediction Confidence | Assesses reliability of predictions | `predict_confidence()` | To evaluate prediction trustworthiness |
| Rejection Option | Abstains from uncertain predictions | `predict_with_rejection()` | In high-stakes applications |
| LLM-powered Selection | AI-guided model selection | PyOD 2 feature | When unsure which algorithm to use |

Sources: [README.rst:62-66,233-234,269-291,297-319,323-337](), [CHANGES.txt:145,175,200]()

---

# Page: Model Persistence

# Model Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES.txt](CHANGES.txt)
- [README.rst](README.rst)
- [docs/about.rst](docs/about.rst)
- [docs/api_cc.rst](docs/api_cc.rst)
- [docs/index.rst](docs/index.rst)
- [docs/pubs.rst](docs/pubs.rst)
- [docs/pyod.models.rst](docs/pyod.models.rst)
- [docs/zreferences.bib](docs/zreferences.bib)
- [pyod/models/auto_encoder.py](pyod/models/auto_encoder.py)
- [pyod/models/base_dl.py](pyod/models/base_dl.py)
- [pyod/models/vae.py](pyod/models/vae.py)
- [pyod/test/test_base_dl.py](pyod/test/test_base_dl.py)
- [pyod/test/test_torch_utility.py](pyod/test/test_torch_utility.py)
- [pyod/utils/torch_utility.py](pyod/utils/torch_utility.py)
- [pyod/version.py](pyod/version.py)

</details>



This section documents how to save and load trained outlier detection models in PyOD. Model persistence is essential for deployment scenarios, sharing models with colleagues, or implementing pipelines where models need to be reused without retraining.

## Overview

PyOD follows a similar approach to scikit-learn for model persistence, providing easy-to-use mechanisms to save your trained detectors and reload them later. This page covers:

- Standard model persistence with joblib and pickle
- Deep learning model persistence
- Best practices and troubleshooting

Note that for information on accelerating model training with SUOD, please see [SUOD for Acceleration](#5.1).

## Standard Persistence Workflow

The diagram below illustrates the typical workflow for model persistence in PyOD:

```mermaid
flowchart LR
    subgraph "Training Phase"
        data["Input Data"] --> training["Model Training"]
        training --> trained["Trained Detector"]
    end
    
    subgraph "Persistence"
        trained --> save["Save Model (dump)"]
        save --> modelFile["Model File (.joblib/.pkl)"]
        modelFile --> load["Load Model (load)"]
        load --> loadedModel["Loaded Detector"]
    end
    
    subgraph "Inference Phase"
        newData["New Data"] --> loadedModel
        loadedModel --> scores["Outlier Scores"]
    end
```

Sources: [README.rst:269-291]()

## Recommended Methods

PyOD supports two primary methods for model persistence:

### Using joblib (Recommended)

Joblib is optimized for handling large NumPy arrays efficiently, making it the preferred method for saving PyOD models.

```python
from joblib import dump, load
from pyod.models.knn import KNN

# Train the model
clf = KNN()
clf.fit(X_train)

# Save the model
dump(clf, 'knn_model.joblib')

# Load the model
loaded_clf = load('knn_model.joblib')

# Use the loaded model
scores = loaded_clf.decision_function(X_test)
```

Sources: [README.rst:279-286]()

### Using pickle

Pickle is a standard Python serialization protocol that can also be used to save PyOD models:

```python
import pickle
from pyod.models.lof import LOF

# Train the model
clf = LOF()
clf.fit(X_train)

# Save the model
with open('lof_model.pkl', 'wb') as f:
    pickle.dump(clf, f)

# Load the model
with open('lof_model.pkl', 'rb') as f:
    loaded_clf = pickle.load(f)

# Use the loaded model
scores = loaded_clf.decision_function(X_test)
```

Sources: [README.rst:269-291]()

## Deep Learning Model Persistence

Deep learning models in PyOD (like AutoEncoder, VAE, DeepSVDD, etc.) require special handling for persistence. PyOD provides built-in save and load methods in the `BaseDeepLearningDetector` class to facilitate this process.

```mermaid
flowchart TD
    subgraph "Deep Learning Model Persistence"
        DLModel["BaseDeepLearningDetector"] --> Save["save(path)"]
        Save --> Serialize["Pickle Serialization"]
        Serialize --> ModelFile["Model File (.pkl)"]
        ModelFile --> Load["load(path)"]
        Load --> Deserialize["Pickle Deserialization"]
        Deserialize --> LoadedModel["Loaded Model"]
    end
    
    subgraph "Model Hierarchy"
        BaseDetector["BaseDetector"] --> BaseDL["BaseDeepLearningDetector"]
        BaseDL --> AE["AutoEncoder"]
        BaseDL --> VAE["VAE"]
        BaseDL --> DeepSVDD["DeepSVDD"]
        BaseDL --> ALAD["ALAD"]
        BaseDL --> AnoGAN["AnoGAN"]
    end
```

Sources: [pyod/models/base_dl.py:320-348](), [pyod/models/auto_encoder.py:1-221](), [pyod/models/vae.py:1-340]()

### Deep Learning Model Save Method

The `save` method in `BaseDeepLearningDetector` serializes the entire detector object using pickle:

```python
from pyod.models.auto_encoder import AutoEncoder

# Train the model
clf = AutoEncoder()
clf.fit(X_train)

# Save the model
clf.save('autoencoder_model.pkl')

# Load the model
loaded_clf = AutoEncoder.load('autoencoder_model.pkl')

# Use the loaded model
scores = loaded_clf.decision_function(X_test)
```

Sources: [pyod/models/base_dl.py:320-333]()

### Deep Learning Model Load Method

The `load` method is a class method that deserializes a saved detector:

```python
@classmethod
def load(cls, path):
    """Load the model from the specified path."""
    with open(path, 'rb') as file:
        detector = pickle.load(file)
    return detector
```

Sources: [pyod/models/base_dl.py:335-348]()

## Implementation Details

The model persistence mechanisms in PyOD are implemented as follows:

### For Standard Models

Standard models rely on scikit-learn's approach to model persistence, using external tools like joblib or pickle to serialize the entire model object.

### For Deep Learning Models

Deep learning models in PyOD implement dedicated save and load methods in the `BaseDeepLearningDetector` class:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `save(path)` | Saves model to disk | Uses pickle to serialize the entire detector object |
| `load(path)` | Loads model from disk | Class method that uses pickle to deserialize a detector |

Sources: [pyod/models/base_dl.py:320-348]()

## Versioning and Compatibility

When saving and loading models, consider these important aspects:

1. **PyOD Version Compatibility**: Models saved with one version of PyOD may not be compatible with other versions. It's best to use the same version for saving and loading.

2. **Python Version Compatibility**: Pickle compatibility can vary between Python versions. Try to use the same Python version for saving and loading.

3. **Dependencies**: Deep learning models require the same deep learning framework (PyTorch) to be available when loading.

Sources: [README.rst:288-291](), [CHANGES.txt:149]()

## Best Practices

1. **Use joblib for standard models**: Joblib is optimized for NumPy arrays and generally performs better than pickle for models with large numpy arrays.

2. **Keep track of model metadata**: Consider saving additional information alongside your model, such as:
   - PyOD version used for training
   - Training data characteristics
   - Model parameters and performance metrics

3. **Versioning model files**: Use a systematic naming convention for your model files that includes version information.

4. **Test loaded models**: Always verify that a loaded model produces the expected results before using it in production.

Sources: [README.rst:269-291]()

## Troubleshooting

### Neural Network Model Challenges

There can be challenges when saving neural network-based models. If you encounter issues, check GitHub issues [#328](https://github.com/yzhao062/pyod/issues/328#issuecomment-917192704) and [#88](https://github.com/yzhao062/pyod/issues/88#issuecomment-615343139) for temporary workarounds.

Potential issues include:
- Missing PyTorch dependencies when loading
- GPU/CPU device mismatches
- Version incompatibilities between saving and loading environments

Sources: [README.rst:288-291]()

### General Troubleshooting Steps

1. Ensure all required libraries are installed in the loading environment
2. Check for version compatibility between saving and loading environments
3. For deep learning models, ensure that the necessary deep learning framework is available
4. If loading a model trained on GPU to a CPU-only environment, special handling may be required

Sources: [README.rst:288-291]()

## Example Implementation Flow

The diagram below shows the complete workflow from model training to persistence and inference:

```mermaid
sequenceDiagram
    participant User
    participant Detector as "PyOD Detector"
    participant Storage as "File Storage"
    
    User->>Detector: create detector (e.g., KNN, LOF, AutoEncoder)
    User->>Detector: fit(X_train)
    Detector-->>User: trained detector
    
    User->>Storage: dump(detector, 'model.joblib') or detector.save('model.pkl')
    
    Note over User,Storage: Later or in another environment
    
    User->>Storage: load('model.joblib') or Detector.load('model.pkl')
    Storage-->>User: loaded detector
    
    User->>Detector: decision_function(X_test)
    Detector-->>User: outlier scores
    
    User->>Detector: predict(X_test)
    Detector-->>User: binary labels (0: inliers, 1: outliers)
```

Sources: [README.rst:269-291](), [pyod/models/base_dl.py:320-348]()

## Summary

Model persistence in PyOD is straightforward for most use cases:

- For standard models, use joblib's `dump` and `load` functions
- For deep learning models, use the built-in `save` and `load` methods
- Be aware of version compatibility and dependencies when saving and loading models
- Follow best practices like proper versioning and metadata tracking

By implementing these practices, you can effectively save, share, and deploy your PyOD models across different environments.

---

# Page: GPU Acceleration

# GPU Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/temp_do_not_use.py](examples/temp_do_not_use.py)
- [examples/temp_do_not_use/deprecated_functions.py](examples/temp_do_not_use/deprecated_functions.py)
- [pyod/models/auto_encoder.py](pyod/models/auto_encoder.py)
- [pyod/models/base_dl.py](pyod/models/base_dl.py)
- [pyod/models/cblof.py](pyod/models/cblof.py)
- [pyod/models/vae.py](pyod/models/vae.py)
- [pyod/test/test_base_dl.py](pyod/test/test_base_dl.py)
- [pyod/test/test_torch_utility.py](pyod/test/test_torch_utility.py)
- [pyod/utils/torch_utility.py](pyod/utils/torch_utility.py)

</details>



This page explains how to leverage GPU acceleration in PyOD to speed up deep learning-based outlier detection models. GPU acceleration can significantly improve training and inference time, especially for large datasets and complex models. For information about other acceleration methods such as SUOD, see [SUOD for Acceleration](#5.1).

## Overview of GPU Support in PyOD

PyOD leverages PyTorch's GPU capabilities to accelerate deep learning-based outlier detection models. All models that inherit from the `BaseDeepLearningDetector` class can utilize GPU acceleration, including AutoEncoder, VAE (Variational AutoEncoder), and other neural network-based models.

```mermaid
flowchart TD
    subgraph "GPU Acceleration Architecture"
        BD["BaseDeepLearningDetector"]
        AE["AutoEncoder"]
        VAE["VariationalAutoEncoder"]
        Other["Other DL Models"]
        
        PyTorch["PyTorch Backend"]
        CUDA["CUDA / ROCm"]
        MPS["MPS (Apple Silicon)"]
        
        BD --> AE
        BD --> VAE
        BD --> Other
        BD --> PyTorch
        PyTorch --> CUDA
        PyTorch --> MPS
    end
```

Sources: [pyod/models/base_dl.py:31-436](), [pyod/models/auto_encoder.py:20-220](), [pyod/models/vae.py:73-340]()

## Models with GPU Support

The following deep learning models in PyOD support GPU acceleration:

| Model | Description | File Path |
|-------|-------------|-----------|
| AutoEncoder | Traditional autoencoder for outlier detection | pyod/models/auto_encoder.py |
| VAE | Variational autoencoder for outlier detection | pyod/models/vae.py |
| DeepSVDD | Deep Support Vector Data Description | - |
| AnoGAN | GAN-based outlier detection | - |
| SO_GAAL/MO_GAAL | Generative Adversarial Active Learning | - |

All these models inherit from `BaseDeepLearningDetector`, which provides the core functionality for GPU acceleration.

## How GPU Acceleration Works

The GPU acceleration in PyOD operates at two levels:

```mermaid
sequenceDiagram
    participant User
    participant Model as "DL Model (AutoEncoder, VAE, etc.)"
    participant BaseDL as "BaseDeepLearningDetector"
    participant PyTorch as "PyTorch"
    participant GPU as "GPU Hardware"
    
    User->>Model: Initialize(device=None)
    Model->>BaseDL: Initialize
    BaseDL->>PyTorch: Detect Available Devices
    PyTorch-->>BaseDL: Return Device (CUDA/MPS/CPU)
    BaseDL->>Model: Set self.device
    
    User->>Model: fit(X_train)
    Model->>BaseDL: build_model()
    BaseDL->>PyTorch: model.to(self.device)
    PyTorch-->>GPU: Load Model to GPU Memory
    
    loop For each epoch
        BaseDL->>PyTorch: Move batch data to device
        PyTorch-->>GPU: data.to(self.device)
        BaseDL->>Model: training_forward(batch_data)
        Model->>GPU: Forward Pass, Loss Calculation, Backpropagation
        GPU-->>Model: Updated Weights
    end
    
    User->>Model: decision_function(X_test)
    BaseDL->>PyTorch: Move batch data to device
    PyTorch-->>GPU: data.to(self.device)
    BaseDL->>Model: evaluating_forward(batch_data)
    Model->>GPU: Forward Pass
    GPU-->>Model: Predictions
    Model-->>User: Anomaly Scores
```

Sources: [pyod/models/base_dl.py:160-166](), [pyod/models/base_dl.py:205-207](), [pyod/models/auto_encoder.py:156-172](), [pyod/models/vae.py:250-266]()

## Using GPU Acceleration

### Automatic Device Selection

By default, the deep learning models in PyOD will automatically select the best available device:

```python
# If device=None, PyOD automatically selects:
# 1. CUDA GPU if available
# 2. CPU otherwise
model = AutoEncoder(contamination=0.1)
```

The device selection logic is implemented in the `BaseDeepLearningDetector` class:

```python
if self.device is None:
    self.device = torch.device(
        "cuda:0" if torch.cuda.is_available() else "cpu")
```

Sources: [pyod/models/base_dl.py:160-165]()

### Explicit Device Selection

You can explicitly specify which device to use:

```python
# Use specific GPU
model = AutoEncoder(contamination=0.1, device="cuda:0")

# Force CPU even if GPU is available
model = AutoEncoder(contamination=0.1, device="cpu")

# Use MPS on Apple Silicon
model = AutoEncoder(contamination=0.1, device="mps")
```

Sources: [pyod/models/auto_encoder.py:49-51](), [pyod/models/vae.py:116-118](), [pyod/models/base_dl.py:70-72]()

## GPU Memory Management

When using GPU acceleration, it's important to manage GPU memory effectively, especially for large datasets:

1. **Batch Size**: Control memory usage by adjusting the `batch_size` parameter
2. **Data Movement**: Data is automatically moved between CPU and GPU as needed

```mermaid
flowchart LR
    subgraph "Memory Management"
        CPUData["CPU Data\nX_train, X_test"]
        DataLoader["TorchDataset\n+ DataLoader"]
        GPUBatch["GPU Batch\ndata.to(device)"]
        GPUModel["Model on GPU\nmodel.to(device)"]
        
        CPUData -->|"batch_size controls\nchunk size"| DataLoader
        DataLoader -->|"Load batch"| GPUBatch
        GPUBatch -->|"Forward/Backward"| GPUModel
        GPUModel -->|"Results/Gradients"| GPUBatch
    end
```

Sources: [pyod/models/base_dl.py:195-197](), [pyod/models/base_dl.py:284-287](), [pyod/utils/torch_utility.py:11-46]()

## Advanced GPU Features

### Model Compilation

PyOD supports PyTorch's model compilation feature for further acceleration (requires PyTorch 2.0+ and Python <3.12):

```python
model = AutoEncoder(
    contamination=0.1,
    use_compile=True,
    compile_mode='default'  # Options: 'default', 'reduce-overhead', 'max-autotune'
)
```

Model compilation can improve performance by optimizing the computational graph for the target hardware.

Sources: [pyod/models/base_dl.py:77-87](), [pyod/models/base_dl.py:214-217]()

### Apple Silicon Support (MPS)

PyOD includes support for Apple's Metal Performance Shaders (MPS) backend for acceleration on Apple Silicon chips:

```python
# To use MPS on Apple Silicon Macs
model = AutoEncoder(contamination=0.1, device="mps")
```

Currently, this requires explicit specification as the automatic selection prioritizes CUDA over MPS.

Sources: [pyod/models/base_dl.py:162-165]()

## Performance Considerations

When using GPU acceleration with PyOD, consider the following factors:

1. **Model Size**: Larger models benefit more from GPU acceleration
2. **Dataset Size**: Large datasets show more significant speedups
3. **Batch Size Trade-offs**:
   - Larger batch sizes typically provide better performance on GPUs
   - Too large batch sizes can cause out-of-memory errors

| Model Complexity | Dataset Size | Recommended Device |
|------------------|--------------|-------------------|
| Small            | Small        | CPU may be faster (avoid transfer overhead) |
| Small            | Large        | GPU with moderate batch size |
| Large            | Small        | GPU with small batch size |
| Large            | Large        | GPU with large batch size |

## Example Usage

Here's a simple example of using GPU acceleration with an AutoEncoder model:

```python
from pyod.models.auto_encoder import AutoEncoder
import numpy as np

# Generate sample data
X_train = np.random.randn(10000, 100)
X_test = np.random.randn(1000, 100)

# Create and train a model with GPU acceleration
model = AutoEncoder(
    contamination=0.1,
    hidden_neuron_list=[64, 32],  # Define model architecture
    batch_size=256,               # Adjust based on GPU memory
    epoch_num=20,                 # Number of training epochs
    device="cuda:0",              # Explicitly use GPU
    verbose=1                     # Show progress bar
)

# Fit the model on training data (utilizes GPU)
model.fit(X_train)

# Get outlier scores for test data (utilizes GPU)
scores = model.decision_function(X_test)

# Get binary labels
predictions = model.predict(X_test)
```

Sources: [pyod/models/auto_encoder.py:120-146](), [examples/temp_do_not_use.py:87]()

## Troubleshooting GPU Acceleration

Common issues and solutions when using GPU acceleration:

1. **CUDA Out of Memory**: 
   - Reduce batch size
   - Simplify model architecture (smaller hidden layers)

2. **Slow Performance**: 
   - Ensure data has been properly normalized
   - Check if batches are properly moved to GPU
   - Consider using model compilation (`use_compile=True`)

3. **PyTorch not finding CUDA**:
   - Verify PyTorch installation with CUDA support
   - Check CUDA drivers are installed and compatible

4. **Device Not Found**:
   - Specify the device index explicitly (`device="cuda:0"`)
   - If using MPS, ensure macOS 12.3+ and PyTorch 1.12+ are installed

Sources: [pyod/models/base_dl.py:167-168](), [pyod/models/base_dl.py:214-217]()

---

# Page: Examples

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/figs/ALL.png](docs/figs/ALL.png)
- [examples/ALL.png](examples/ALL.png)
- [examples/abod_example.py](examples/abod_example.py)
- [examples/cblof_example.py](examples/cblof_example.py)
- [examples/comb_example.py](examples/comb_example.py)
- [examples/compare_all_models.py](examples/compare_all_models.py)
- [examples/feature_bagging_example.py](examples/feature_bagging_example.py)
- [examples/hbos_example.py](examples/hbos_example.py)
- [examples/iforest_example.py](examples/iforest_example.py)
- [examples/knn_example.py](examples/knn_example.py)
- [examples/lof_example.py](examples/lof_example.py)
- [examples/mcd_example.py](examples/mcd_example.py)
- [examples/ocsvm_example.py](examples/ocsvm_example.py)
- [examples/pca_example.py](examples/pca_example.py)
- [examples/sos_example.py](examples/sos_example.py)
- [notebooks/Benchmark.ipynb](notebooks/Benchmark.ipynb)
- [notebooks/Compare All Models.ipynb](notebooks/Compare All Models.ipynb)
- [notebooks/Model Combination.ipynb](notebooks/Model Combination.ipynb)
- [notebooks/benchmark.py](notebooks/benchmark.py)
- [pypi_build_commands.txt](pypi_build_commands.txt)

</details>



This page provides comprehensive examples of how to use PyOD for outlier detection tasks. The examples demonstrate common usage patterns, specific model implementations, comparison techniques, and performance benchmarking. PyOD offers a unified API across multiple outlier detection algorithms, making it easy to experiment with and compare different approaches.

For installation instructions, see page [Installation](#1.1).
For theoretical background on outlier detection algorithms, see [Models](#3).

## Basic Usage Pattern

All PyOD detectors follow a consistent, scikit-learn compatible API. The standard workflow follows these steps:

```mermaid
flowchart TD
    A["Import PyOD detector class"] --> B["Prepare data"]
    B --> C["Initialize detector with parameters"]
    C --> D["Fit model with fit(X_train)"]
    D --> E1["Get labels with labels_ or predict(X_test)"]
    D --> E2["Get scores with decision_scores_ or decision_function(X_test)"]
    E1 --> F["Evaluate detector performance"]
    E2 --> F
    F --> G["Visualize results (optional)"]
```

This pattern applies consistently across all PyOD detectors, as shown in the following example using the KNN detector:

```python
# Import and initialize the detector
from pyod.models.knn import KNN
clf = KNN()

# Fit the model 
clf.fit(X_train)

# Get the prediction results
y_train_pred = clf.labels_  # binary labels (0: inliers, 1: outliers)
y_train_scores = clf.decision_scores_  # raw outlier scores

# Predict on new data
y_test_pred = clf.predict(X_test)  # outlier labels (0 or 1)
y_test_scores = clf.decision_function(X_test)  # outlier scores
```

Sources: [examples/knn_example.py:16-47]()

## Model Categories and Examples

PyOD implements multiple categories of outlier detection algorithms:

```mermaid
flowchart TD
    Root["PyOD Models"] --> ProxBased["Proximity-Based Models"]
    Root --> Linear["Linear Models"]
    Root --> Prob["Probabilistic Models"]
    Root --> Ensemble["Ensemble Methods"]
    Root --> DL["Deep Learning Models"]
    
    ProxBased --> KNN["KNN: K Nearest Neighbors"]
    ProxBased --> LOF["LOF: Local Outlier Factor"]
    ProxBased --> CBLOF["CBLOF: Cluster-Based LOF"]
    ProxBased --> HBOS["HBOS: Histogram-Based OS"]
    
    Linear --> PCA["PCA: Principal Component Analysis"]
    Linear --> MCD["MCD: Minimum Covariance Determinant"]
    Linear --> OCSVM["OCSVM: One-Class SVM"]
    
    Prob --> ABOD["ABOD: Angle-Based OD"]
    Prob --> COPOD["COPOD: Copula-Based OD"]
    Prob --> ECOD["ECOD: Empirical Cumulative Distribution"]
    Prob --> SOS["SOS: Stochastic Outlier Selection"]
    
    Ensemble --> IForest["Isolation Forest"]
    Ensemble --> FB["Feature Bagging"]
    Ensemble --> LSCP["LSCP: Locally Selective Combination"]
    Ensemble --> SUOD["SUOD: Scalable Unsupervised OD"]
    
    DL --> AE["AutoEncoder"]
    DL --> VAE["Variational AutoEncoder"]
    DL --> SO_GAAL["SO_GAAL: Single-Objective GAN"]
    DL --> MO_GAAL["MO_GAAL: Multi-Objective GAN"]
```

Let's examine examples from each major category:

### Proximity-Based Models

These models detect outliers based on their distances to neighboring points.

#### K-Nearest Neighbors (KNN)

KNN identifies outliers by measuring the distance to the k-th nearest neighbor:

```python
from pyod.models.knn import KNN
from pyod.utils.data import generate_data
from pyod.utils.data import evaluate_print
from pyod.utils.example import visualize

# Generate sample data
X_train, X_test, y_train, y_test = generate_data(
    n_train=200, n_test=100, n_features=2, 
    contamination=0.1, random_state=42)

# Initialize and fit the KNN detector
clf = KNN()
clf.fit(X_train)

# Get predictions and evaluate
y_test_pred = clf.predict(X_test)
y_test_scores = clf.decision_function(X_test)
evaluate_print('KNN', y_test, y_test_scores)
```

Sources: [examples/knn_example.py:18-54]()

#### Local Outlier Factor (LOF)

LOF compares the local density of a point with the densities of its neighbors:

```python
from pyod.models.lof import LOF
clf = LOF()
# Same pattern as KNN example
```

Sources: [examples/lof_example.py:18-54]()

### Linear Models

Linear models use linear combinations of features for outlier detection.

#### Principal Component Analysis (PCA)

PCA identifies outliers based on the reconstruction error:

```python
from pyod.models.pca import PCA
clf = PCA(n_components=3)  # Using 3 principal components
# Same pattern as KNN example
```

Sources: [examples/pca_example.py:18-52]()

#### One-Class SVM (OCSVM)

OCSVM learns a decision function for outlier detection:

```python
from pyod.models.ocsvm import OCSVM
clf = OCSVM()
# Same pattern as KNN example
```

Sources: [examples/ocsvm_example.py:18-54]()

### Probabilistic Models

Probabilistic models use statistical approaches to identify outliers.

#### Angle-Based Outlier Detection (ABOD)

ABOD considers the variance of angles between pairs of data points:

```python
from pyod.models.abod import ABOD
clf = ABOD()
# Same pattern as KNN example
```

Sources: [examples/abod_example.py:18-55]()

#### Histogram-Based Outlier Score (HBOS)

HBOS assumes feature independence and calculates scores based on feature histograms:

```python
from pyod.models.hbos import HBOS
clf = HBOS()
# Same pattern as KNN example
```

Sources: [examples/hbos_example.py:19-56]()

### Ensemble Methods

Ensemble methods combine multiple base models to improve detection performance.

#### Isolation Forest

Isolation Forest isolates observations by randomly selecting features and split values:

```python
from pyod.models.iforest import IForest
clf = IForest()
# Same pattern as KNN example

# Isolation Forest also provides feature importance
feature_importance = clf.feature_importances_
```

Sources: [examples/iforest_example.py:18-58]()

#### Feature Bagging

Feature Bagging builds multiple detectors on random feature subsets:

```python
from pyod.models.feature_bagging import FeatureBagging
clf = FeatureBagging(check_estimator=False)
# Same pattern as KNN example
```

Sources: [examples/feature_bagging_example.py:18-54]()

## Comparing Multiple Models

PyOD facilitates comparing different outlier detection algorithms. The `compare_all_models.py` example demonstrates visual model comparison:

```mermaid
flowchart TD
    A["Define detector dictionary"] --> B["Generate synthetic data"]
    B --> C["Loop through detectors"]
    C --> D["Fit detector"]
    D --> E["Get decision scores"]
    E --> F["Calculate threshold"]
    F --> G["Plot decision boundaries"]
    G --> H["Compare visual results"]
```

Here's a simplified version of the comparison process:

```python
classifiers = {
    'Angle-based Outlier Detector (ABOD)': ABOD(contamination=outliers_fraction),
    'K Nearest Neighbors (KNN)': KNN(contamination=outliers_fraction),
    'Isolation Forest': IForest(contamination=outliers_fraction),
    'Local Outlier Factor (LOF)': LOF(contamination=outliers_fraction),
    # More detectors...
}

# Loop through detectors
for clf_name, clf in classifiers.items():
    # Fit the model
    clf.fit(X)
    
    # Get scores and plot decision boundaries
    scores_pred = clf.decision_function(X) * -1
    threshold = percentile(scores_pred, 100 * outliers_fraction)
    
    # Plot results for visual comparison
    Z = clf.decision_function(np.c_[xx.ravel(), yy.ravel()]) * -1
    Z = Z.reshape(xx.shape)
    # Plotting code...
```

Sources: [examples/compare_all_models.py:84-208](), [notebooks/Compare All Models.ipynb:167-201]()

## Benchmarking Models

Benchmarking helps compare detector performance across multiple datasets using standardized metrics. PyOD provides tools for this in `benchmark.py`:

```mermaid
flowchart TD
    A["Load multiple datasets"] --> B["Define detectors to benchmark"]
    B --> C["Set up result tables"]
    C --> D["For each dataset"]
    D --> E["Split train/test data"]
    E --> F["For each detector"]
    F --> G["Fit detector & get predictions"]
    G --> H["Calculate ROC-AUC & Precision@n"]
    H --> I["Record execution time"]
    I --> F
    F --> J["Aggregate results in tables"]
```

The benchmark code follows this pattern:

```python
# Define datasets and detectors
mat_file_list = ['arrhythmia.mat', 'cardio.mat', 'lympho.mat', 'mnist.mat', ...]

classifiers = {
    'ABOD': ABOD(contamination=outliers_fraction),
    'CBLOF': CBLOF(contamination=outliers_fraction),
    # More detectors...
}

# Initialize result tables
roc_df = pd.DataFrame(columns=df_columns)
prn_df = pd.DataFrame(columns=df_columns)
time_df = pd.DataFrame(columns=df_columns)

# Loop through datasets
for mat_file in mat_file_list:
    # Process dataset
    # Split train/test
    # For each detector, fit and evaluate
    for clf_name, clf in classifiers.items():
        t0 = time()
        clf.fit(X_train_norm)
        test_scores = clf.decision_function(X_test_norm)
        t1 = time()
        
        # Record metrics
        roc = roc_auc_score(y_test, test_scores)
        prn = precision_n_scores(y_test, test_scores)
        duration = t1 - t0
```

Sources: [notebooks/benchmark.py:96-287](), [notebooks/Benchmark.ipynb:309-405]()

## Score Combination Methods

PyOD offers methods to combine scores from multiple detectors to improve performance. The `comb_example.py` demonstrates four combination frameworks:

```mermaid
flowchart TD
    A["Generate detector scores"] --> B["Normalize scores"]
    B --> C["Apply combination methods"]
    C --> D1["average()"]
    C --> D2["maximization()"]
    C --> D3["aom() - Average of Maximum"]
    C --> D4["moa() - Maximum of Average"]
    C --> D5["median()"]
    D1 --> E["Evaluate combined performance"]
    D2 --> E
    D3 --> E
    D4 --> E
    D5 --> E
```

The code pattern for combination methods:

```python
# Initialize base detectors
k_list = [10, 20, 30, 40, 50, ...]
train_scores = np.zeros([X_train.shape[0], n_clf])
test_scores = np.zeros([X_test.shape[0], n_clf])

# Get scores from multiple detectors
for i in range(n_clf):
    k = k_list[i]
    clf = KNN(n_neighbors=k, method='largest')
    clf.fit(X_train_norm)
    train_scores[:, i] = clf.decision_scores_
    test_scores[:, i] = clf.decision_function(X_test_norm)

# Normalize scores
train_scores_norm, test_scores_norm = standardizer(train_scores, test_scores)

# Apply combination methods
y_by_average = average(test_scores_norm)
y_by_maximization = maximization(test_scores_norm)
y_by_median = median(test_scores_norm)
y_by_aom = aom(test_scores_norm, n_buckets=5)
y_by_moa = moa(test_scores_norm, n_buckets=5)

# Evaluate each combination method
evaluate_print('Combination by Average', y_test, y_by_average)
```

Sources: [examples/comb_example.py:59-100]()

## PyOD's Core API Components and Data Flow

This diagram shows how PyOD's core components interact when using a detector:

```mermaid
flowchart LR
    subgraph "Data Flow"
        X_train["X_train (features)"] --> fit_method["fit()"]
        X_test["X_test (new data)"] --> predict_method["predict()"]
        X_test --> decision_function_method["decision_function()"]
    end

    subgraph "BaseDetector API"
        fit_method --> decision_scores["decision_scores_"]
        fit_method --> labels["labels_"]
        predict_method --> pred_labels["Predicted Labels (0/1)"]
        decision_function_method --> pred_scores["Outlier Scores"]
    end

    subgraph "Utility Functions"
        decision_scores --> evaluate_print["evaluate_print()"]
        pred_scores --> evaluate_print
        labels --> visualize["visualize()"]
        pred_labels --> visualize
    end
```

Sources: [examples/knn_example.py:36-57](), [examples/lof_example.py:36-57]()

## Visual Model Comparison Example

PyOD includes functionality to visually compare multiple models on the same dataset. The following image shows decision boundaries of 25 different outlier detection algorithms:

![Decision Boundaries of 25 Outlier Detection Algorithms](examples/ALL.png)

Blue regions represent areas classified as inliers, while orange regions are classified as outliers. White points are true inliers, and black points are true outliers. This visualization clearly shows how different algorithms create different decision boundaries when applied to the same data.

Sources: [examples/ALL.png](), [examples/compare_all_models.py:180-210]()

## Model Parameters and Consistency

All PyOD models accept a `contamination` parameter to specify the expected proportion of outliers in the data:

```python
# Default contamination is 0.1 (10% outliers)
contamination = 0.1  
clf = KNN(contamination=contamination)
```

For all examples, useful utility functions include:

1. `generate_data()`: Generates synthetic data with controlled contamination
2. `evaluate_print()`: Evaluates and prints detector performance metrics 
3. `visualize()`: Creates visualizations of detection results

Sources: [examples/knn_example.py:24-35](), [examples/abod_example.py:24-35]()

## Benchmark Datasets

When benchmarking models, PyOD uses several standard datasets:

| Dataset | Samples | Dimensions | Outlier % |
|---------|---------|------------|-----------|
| arrhythmia | 452 | 274 | 14.6% |
| cardio | 1831 | 21 | 9.6% |
| mnist | 7603 | 100 | 9.2% |
| musk | 3062 | 166 | 3.2% |
| optdigits | 5216 | 64 | 2.9% |
| satellite | 6435 | 36 | 31.6% |

Sources: [notebooks/benchmark.py:77-94](), [notebooks/Benchmark.ipynb:309-325]()

---

# Page: Benchmarking Models

# Benchmarking Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/figs/ALL.png](docs/figs/ALL.png)
- [examples/ALL.png](examples/ALL.png)
- [examples/compare_all_models.py](examples/compare_all_models.py)
- [notebooks/Benchmark.ipynb](notebooks/Benchmark.ipynb)
- [notebooks/Compare All Models.ipynb](notebooks/Compare All Models.ipynb)
- [notebooks/Model Combination.ipynb](notebooks/Model Combination.ipynb)
- [notebooks/benchmark.py](notebooks/benchmark.py)
- [pypi_build_commands.txt](pypi_build_commands.txt)

</details>



This page provides a comprehensive guide to benchmarking outlier detection models in PyOD. It covers how to compare different algorithms using standardized metrics, how to visualize their decision boundaries, and how to interpret the results. For information about implementing specific outlier detection algorithms, see [Models](#3).

## Overview of Benchmarking in PyOD

PyOD provides several tools for benchmarking and comparing different outlier detection algorithms. Benchmarking is essential for:

1. Evaluating the performance of different models on various datasets
2. Comparing detection accuracy, precision, and computational efficiency
3. Selecting the most suitable algorithm for a specific application
4. Visualizing decision boundaries of different detection methods

The library offers two main approaches to benchmarking:

1. **Performance Benchmarking**: Evaluating models across standard datasets using metrics like ROC AUC and precision
2. **Visual Comparison**: Visualizing decision boundaries of different algorithms on synthetic data

Sources: [examples/compare_all_models.py:1-44](), [notebooks/benchmark.py:1-24](), [notebooks/Benchmark.ipynb:1-39]()

## Benchmarking Workflow

The following diagram illustrates the typical workflow for benchmarking outlier detection models in PyOD:

```mermaid
flowchart TD
    subgraph DataPrep["Data Preparation"]
        A["Load Datasets"] --> B["Split into Train/Test"]
        B --> C["Standardize Data"]
    end
    
    subgraph ModelEval["Model Evaluation"]
        D["Initialize Detector Models"] --> E["Fit Models on Training Data"]
        E --> F["Calculate Decision Scores"]
        F --> G["Generate Binary Labels"]
    end
    
    subgraph Metrics["Performance Metrics"]
        H["Calculate ROC AUC"] 
        I["Calculate Precision@n"]
        J["Measure Execution Time"]
    end
    
    subgraph Results["Result Visualization"]
        K["Plot Decision Boundaries"]
        L["Generate Comparison Tables"]
        M["Create ROC Curves"]
    end
    
    C --> D
    G --> H
    G --> I
    E --> J
    H --> L
    I --> L
    J --> L
    F --> K
    G --> M
```

Sources: [notebooks/benchmark.py:136-151](), [examples/compare_all_models.py:157-172]()

## Available Benchmarking Tools

PyOD provides two main scripts for benchmarking models:

### 1. Comprehensive Benchmark Script (`benchmark.py`)

This script evaluates multiple outlier detection algorithms across standard benchmark datasets. It calculates metrics such as ROC AUC, precision at n, and execution time.

Key features:
- Evaluates models on 17 benchmark datasets
- Splits data into training (60%) and testing (40%) sets
- Standardizes data before model fitting
- Calculates performance metrics and execution time
- Outputs results as CSV files for further analysis

Usage example:
```python
# The script can be run directly and will evaluate all implemented models
# Results are saved to 'roc.csv', 'prc.csv', and 'time.csv'
```

Sources: [notebooks/benchmark.py:96-132](), [notebooks/benchmark.py:142-267]()

### 2. Visual Comparison Script (`compare_all_models.py`)

This script visualizes the decision boundaries of different outlier detection algorithms on synthetic data, making it easier to understand how different algorithms classify outliers.

Key features:
- Generates synthetic data with controlled outlier proportion
- Fits multiple detection models
- Visualizes decision boundaries in a grid layout
- Shows inliers and outliers with different markers
- Reports the number of classification errors

The script evaluates around 25 different outlier detection models, including:
- Linear models (PCA, MCD, OCSVM)
- Proximity-based models (LOF, KNN, HBOS)
- Probability-based models (ABOD, COPOD, ECOD)
- Ensemble methods (Isolation Forest, Feature Bagging, LSCP)
- Neural network-based models 

Sources: [examples/compare_all_models.py:56-95](), [examples/compare_all_models.py:166-211]()

## Model Comparison Architecture

The following diagram shows the architecture of the model comparison system:

```mermaid
classDiagram
    class BaseDetector {
        +contamination: float
        +fit(X, y=None)
        +decision_function(X)
        +predict(X)
        +predict_proba(X)
    }
    
    class BenchmarkTools {
        +standardizer(X_train, X_test)
        +precision_n_scores(y, y_pred)
        +roc_auc_score(y, y_pred)
    }
    
    class DetectorEvaluator {
        +fit_models()
        +evaluate_models()
        +generate_reports()
    }
    
    class VisualComparator {
        +generate_synthetic_data()
        +visualize_boundaries()
        +plot_comparison()
    }
    
    BaseDetector <|-- LinearModels
    BaseDetector <|-- ProximityBasedModels
    BaseDetector <|-- ProbabilisticModels
    BaseDetector <|-- EnsembleMethods
    BaseDetector <|-- DeepLearningModels
    
    class LinearModels {
        +PCA
        +MCD
        +OCSVM
    }
    
    class ProximityBasedModels {
        +LOF
        +KNN
        +HBOS
        +CBLOF
    }
    
    class ProbabilisticModels {
        +ABOD
        +COPOD
        +ECOD
        +GMM
    }
    
    class EnsembleMethods {
        +IForest
        +FeatureBagging
        +LSCP
        +SUOD
    }
    
    class DeepLearningModels {
        +AutoEncoder
        +VAE
        +DeepSVDD
    }
    
    DetectorEvaluator --> BaseDetector: evaluates
    VisualComparator --> BaseDetector: visualizes
    DetectorEvaluator --> BenchmarkTools: uses
```

Sources: [examples/compare_all_models.py:28-52](), [notebooks/benchmark.py:70-206]()

## Benchmarking Metrics

PyOD uses several metrics to evaluate the performance of outlier detection algorithms:

| Metric | Description | Implementation |
|--------|-------------|----------------|
| ROC AUC | Area under the Receiver Operating Characteristic curve; measures the ability to distinguish between inliers and outliers | `sklearn.metrics.roc_auc_score` |
| Precision@n | Precision at n, where n is the number of outliers; measures the accuracy of top-ranked outlier predictions | `pyod.utils.utility.precision_n_scores` |
| Execution Time | Time taken to train the model and generate predictions | Python's `time` module |

These metrics are calculated for each model on each dataset, allowing for a comprehensive comparison of different approaches.

Sources: [notebooks/benchmark.py:249-273](), [notebooks/Benchmark.ipynb:385-392]()

## Benchmark Datasets

The benchmarking scripts evaluate models on 17 standard datasets from various domains:

| Dataset | #Samples | #Dimensions | Outlier % |
|---------|----------|-------------|-----------|
| arrhythmia | 452 | 274 | 14.6% |
| cardio | 1,831 | 21 | 9.6% |
| glass | 214 | 9 | 4.2% |
| ionosphere | 351 | 33 | 35.9% |
| letter | 1,600 | 32 | 6.3% |
| lympho | 148 | 18 | 4.1% |
| mnist | 7,603 | 100 | 9.2% |
| musk | 3,062 | 166 | 3.2% |
| optdigits | 5,216 | 64 | 2.9% |
| pendigits | 6,870 | 16 | 2.3% |
| pima | 768 | 8 | 34.9% |
| satellite | 6,435 | 36 | 31.6% |
| satimage-2 | 5,803 | 36 | 1.2% |
| shuttle | (varies) | (varies) | (varies) |
| vertebral | (varies) | (varies) | (varies) |
| vowels | (varies) | (varies) | (varies) |
| wbc | (varies) | (varies) | (varies) |

For each dataset, the data is split into 60% for training and 40% for testing.

Sources: [notebooks/benchmark.py:77-94](), [notebooks/Benchmark.ipynb:309-326]()

## Visual Comparison of Models

The `compare_all_models.py` script generates a visual comparison of different models' decision boundaries. Here's how it works:

```mermaid
flowchart LR
    subgraph DataGen["Data Generation"]
        D1["Generate Synthetic Data"]
        D2["Define Inliers & Outliers"]
    end
    
    subgraph ModelApply["Model Application"]
        M1["Initialize Models"]
        M2["Fit Models"]
        M3["Generate Scores"]
        M4["Define Thresholds"]
    end
    
    subgraph Visualization["Visualization"]
        V1["Plot Decision Boundaries"]
        V2["Highlight Outliers"]
        V3["Count Errors"]
    end
    
    D1 --> D2
    D2 --> M1
    M1 --> M2
    M2 --> M3
    M3 --> M4
    M4 --> V1
    V1 --> V2
    V2 --> V3
```

The script generates synthetic data with 25% outliers and applies all implemented models. It then visualizes each model's decision boundary, showing:
- Blue regions for inliers
- Orange regions for outliers
- White dots for true inliers
- Black dots for true outliers

The visualization helps in understanding each algorithm's strengths and limitations at a glance.

Sources: [examples/compare_all_models.py:170-204](), [examples/ALL.png]()

## Benchmark Results Interpretation

When interpreting benchmark results, consider:

1. **Overall Performance**: Higher ROC AUC and Precision@n values indicate better detection performance
2. **Execution Time**: Some models may achieve slightly better results but at much higher computational cost
3. **Dataset Characteristics**: Performance may vary significantly across datasets with different characteristics

Typical observations from benchmarks:
- Ensemble methods like Isolation Forest often provide robust performance across datasets
- Proximity-based models like LOF perform well on spatial data
- Linear models like PCA are computationally efficient but may miss complex anomalies
- Probabilistic models like COPOD and ECOD provide a good balance of accuracy and efficiency

Sources: [notebooks/Benchmark.ipynb:420-641]()

## Adding New Models to Benchmarks

When adding a new model to the PyOD benchmarking framework, follow these steps:

1. Import the new model in the benchmark scripts:
   ```python
   from pyod.models.new_model import NewModel
   ```

2. Add the model to the `classifiers` dictionary:
   ```python
   classifiers = {
       # Existing models...
       'New Model Name': NewModel(contamination=outliers_fraction),
   }
   ```

3. Add the model to the `classifiers_indices` dictionary in `benchmark.py` (for result tracking)

4. Run the benchmarks to ensure the model works properly

5. Update documentation to include the new model in benchmark results

Sources: [pypi_build_commands.txt:18-29](), [notebooks/benchmark.py:142-206]()

## Benchmark Output Examples

The benchmarking scripts generate several output files:

1. **roc.csv**: Contains ROC AUC scores for each model on each dataset
2. **prc.csv**: Contains Precision@n scores for each model on each dataset
3. **time.csv**: Contains execution times for each model on each dataset

These files can be loaded into data analysis tools for further processing or visualization.

For visual comparisons, the script generates a single image (`ALL.png`) showing the decision boundaries of all models side-by-side.

Sources: [notebooks/benchmark.py:289-292](), [examples/ALL.png]()

## Best Practices for Benchmarking

When benchmarking outlier detection models, consider these best practices:

1. **Standardize Data**: Always standardize features before model fitting to ensure fair comparison
2. **Use Multiple Metrics**: Rely on multiple metrics rather than a single one
3. **Consider Statistical Significance**: Run multiple trials when possible to ensure results are statistically significant
4. **Balance Speed and Accuracy**: Consider both detection performance and computational efficiency
5. **Match Models to Data Types**: Some models perform better on specific data characteristics

Remember that no single model is best for all scenarios - the choice depends on the specific application, data characteristics, and performance requirements.

Sources: [notebooks/benchmark.py:355-365](), [notebooks/benchmark.py:139-140]()

---

# Page: Real-World Applications

# Real-World Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/abod_example.py](examples/abod_example.py)
- [examples/cblof_example.py](examples/cblof_example.py)
- [examples/comb_example.py](examples/comb_example.py)
- [examples/feature_bagging_example.py](examples/feature_bagging_example.py)
- [examples/hbos_example.py](examples/hbos_example.py)
- [examples/iforest_example.py](examples/iforest_example.py)
- [examples/knn_example.py](examples/knn_example.py)
- [examples/lof_example.py](examples/lof_example.py)
- [examples/mcd_example.py](examples/mcd_example.py)
- [examples/ocsvm_example.py](examples/ocsvm_example.py)
- [examples/pca_example.py](examples/pca_example.py)
- [examples/sos_example.py](examples/sos_example.py)
- [examples/temp_do_not_use.py](examples/temp_do_not_use.py)
- [examples/temp_do_not_use/deprecated_functions.py](examples/temp_do_not_use/deprecated_functions.py)
- [pyod/models/cblof.py](pyod/models/cblof.py)

</details>



This page documents practical applications of PyOD for anomaly detection across various domains. It provides guidance on implementing outlier detection solutions for real-world problems, including usage patterns, domain-specific considerations, and implementation best practices. For benchmarking and comparing model performance, see [Benchmarking Models](#6.1).

## Application Domains

PyOD can be applied to numerous fields where identifying anomalies is critical. Below are common application domains with specific use cases:

```mermaid
flowchart TD
    OD["PyOD Outlier Detection"]
    
    OD --> FD["Fraud Detection"]
    OD --> ID["Intrusion Detection"]
    OD --> MD["Medical Diagnostics"]
    OD --> QC["Manufacturing QC"]
    OD --> VM["Video Monitoring"]
    OD --> TSA["Time Series Analysis"]
    
    FD --> FD1["Credit Card Fraud"]
    FD --> FD2["Insurance Claims"]
    FD --> FD3["Tax Evasion"]
    
    ID --> ID1["Network Intrusion"]
    ID --> ID2["System Log Analysis"]
    ID --> ID3["API Abuse Detection"]
    
    MD --> MD1["Disease Outbreak"]
    MD --> MD2["Medical Imaging"]
    MD --> MD3["Patient Monitoring"]
    
    QC --> QC1["Defect Detection"]
    QC --> QC2["Process Monitoring"]
    
    VM --> VM1["Surveillance"]
    VM --> VM2["Traffic Monitoring"]
    
    TSA --> TSA1["Sensor Anomalies"]
    TSA --> TSA2["Stock Market"]
    TSA --> TSA3["Equipment Failure"]
```

Sources: [examples/knn_example.py](), [examples/abod_example.py](), [examples/lof_example.py](), [examples/ocsvm_example.py]()

### Financial Fraud Detection

In financial systems, outlier detection identifies suspicious transactions or behaviors:

- **Credit Card Fraud**: Proximity-based models like KNN and LOF detect unusual purchasing patterns
- **Insurance Claims**: Statistical approaches like HBOS identify suspicious claim patterns
- **Stock Market**: Ensemble methods like Feature Bagging and IForest detect market manipulation

The typical workflow involves:
1. Data normalization (financial data often has different scales)
2. Model training with appropriate contamination rates (usually 0.1% to 5%)
3. Post-processing with domain-specific rules

### Cybersecurity

Network intrusion detection systems benefit from outlier detection to identify:

- **Network Traffic Anomalies**: Unusual patterns in network flows, packet sizes, or connection frequencies
- **User Behavior Analysis**: Abnormal login patterns or resource access
- **System Logs**: Irregular sequences in system logs suggesting breach attempts

### Manufacturing and Quality Control

Manufacturing processes use anomaly detection for:

- **Product Quality Monitoring**: Detecting defective products during production
- **Equipment Failure Prediction**: Identifying machine operation patterns that precede failures
- **Process Control**: Maintaining optimal production conditions by detecting deviations

Sources: [examples/feature_bagging_example.py](), [examples/iforest_example.py](), [examples/hbos_example.py]()

## Implementation Patterns

### Basic Implementation Pattern

Most real-world PyOD applications follow this general workflow:

```mermaid
sequenceDiagram
    participant User
    participant Preprocessing as "Data Preprocessing"
    participant PyOD as "PyOD Detector"
    participant Evaluation as "Performance Evaluation"
    participant Deployment as "Production Deployment"
    
    User->>Preprocessing: Raw Data Collection
    Preprocessing->>Preprocessing: Cleaning & Normalization
    Preprocessing->>Preprocessing: Feature Engineering
    Preprocessing->>PyOD: Training Data
    
    PyOD->>PyOD: Initialize Detector (clf = ModelClass())
    PyOD->>PyOD: Model Training (clf.fit(X_train))
    PyOD->>PyOD: Decision Scores (clf.decision_scores_)
    PyOD->>PyOD: Binary Labels (clf.labels_)
    
    PyOD->>Evaluation: Performance Metrics
    Evaluation->>User: ROC AUC, Precision@n reports
    
    User->>Deployment: Model Serialization
    Deployment->>Deployment: Inference Pipeline
    Deployment->>Deployment: Continuous Monitoring
```

Sources: [examples/knn_example.py:23-57](), [examples/abod_example.py:23-57](), [examples/lof_example.py:23-57]()

### Data Preparation for Real-World Data

Real-world data differs from the synthetic examples in PyOD's documentation:

1. **Missing Values**: Handle missing values through imputation or feature engineering
2. **Feature Scaling**: Normalize features since many algorithms are sensitive to scale
3. **Dimensionality Reduction**: For high-dimensional data, consider:
   - Using PCA as a preprocessing step
   - Using inherently robust models like IForest
   - Leveraging SUOD for acceleration with many detectors

Example data preprocessing workflow:

```python
# Real-world data preparation (typical pattern)
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
import numpy as np

# Handle missing values
imputer = SimpleImputer(strategy='mean')
X_imputed = imputer.fit_transform(X_raw)

# Normalize features
scaler = StandardScaler()
X_normalized = scaler.fit_transform(X_imputed)

# Train detector
from pyod.models.knn import KNN
clf = KNN(contamination=0.05)  # Estimated outlier percentage
clf.fit(X_normalized)
```

Sources: [examples/comb_example.py:31-57](), [examples/pca_example.py]()

## Model Selection for Different Applications

The table below provides guidance on which PyOD models work best for specific application characteristics:

| Application Characteristic | Recommended Models | Advantages |
|---------------------------|-------------------|------------|
| High-dimensional data     | IForest, HBOS, PCA, SUOD | Computational efficiency, dimensionality reduction |
| Small training sets       | KNN, LOF, ABOD, CBLOF | Effective with limited training data |
| Interpretability needed   | HBOS, PCA, CBLOF | Provide feature-level insights |
| Real-time detection       | HBOS, IForest, OCSVM | Fast inference time |
| Mixed data types          | IForest, Feature Bagging | Handle different feature types gracefully |
| Noisy data                | Ensemble methods, Combination frameworks | Robust against noise through consensus |
| Clustered data            | CBLOF, HBOS, LOF | Leverage data structure |

Sources: [examples/cblof_example.py](), [examples/iforest_example.py](), [examples/hbos_example.py](), [examples/feature_bagging_example.py]()

## Ensemble Approaches for Complex Applications

For complex real-world problems, ensemble approaches often outperform single models:

```mermaid
flowchart TD
    RD["Raw Data"] --> FE["Feature Engineering"]
    FE --> DT["Data Transformation"]
    
    DT --> D1["Detector 1\n(e.g., KNN)"]
    DT --> D2["Detector 2\n(e.g., IForest)"]
    DT --> D3["Detector 3\n(e.g., HBOS)"]
    DT --> D4["Detector 4\n(e.g., LOF)"]
    DT --> D5["Detector N\n(e.g., OCSVM)"]
    
    D1 --> S1["Scores 1"]
    D2 --> S2["Scores 2"]
    D3 --> S3["Scores 3"]
    D4 --> S4["Scores 4"]
    D5 --> S5["Scores N"]
    
    S1 --> NS1["Normalized Scores 1"]
    S2 --> NS2["Normalized Scores 2"]
    S3 --> NS3["Normalized Scores 3"]
    S4 --> NS4["Normalized Scores 4"]
    S5 --> NS5["Normalized Scores N"]
    
    NS1 --> CM["Combination Method"]
    NS2 --> CM
    NS3 --> CM
    NS4 --> CM
    NS5 --> CM
    
    CM --> FS["Final Scores"]
    FS --> TH["Thresholding"]
    TH --> PL["Predicted Labels"]
```

PyOD provides several combination frameworks for ensembles:

1. **Average**: Simple mean of outlier scores
2. **Maximization**: Take maximum score as the ensemble score
3. **Average of Maximum (AOM)**: Divide detectors into buckets, take maximum within each bucket, then average
4. **Maximum of Average (MOA)**: Divide detectors into buckets, take average within each bucket, then take maximum

Example implementation:

```python
# Ensemble implementation for fraud detection
from pyod.models.knn import KNN
from pyod.models.iforest import IForest
from pyod.models.hbos import HBOS
from pyod.models.combination import aom
from pyod.utils.utility import standardizer

# Train multiple detectors
clf1 = KNN().fit(X_train)
clf2 = IForest().fit(X_train)
clf3 = HBOS().fit(X_train)

# Get and normalize scores
s1 = clf1.decision_scores_
s2 = clf2.decision_scores_
s3 = clf3.decision_scores_

scores = np.vstack([s1, s2, s3]).transpose()
scores_norm = standardizer(scores)

# Combine using AOM
combined_scores = aom(scores_norm, n_buckets=5)
```

Sources: [examples/comb_example.py:60-100](), [examples/feature_bagging_example.py]()

## Domain-Specific Application Examples

### Financial Transaction Monitoring

For credit card fraud detection, a common approach using PyOD is:

1. Feature engineering from transaction data:
   - Transaction amount
   - Time since last transaction
   - Geographical distance from previous transaction
   - Transaction category features
   
2. Model selection:
   - HBOS for quick initial screening
   - KNN or LOF for proximity-based verification
   - Feature Bagging to reduce false positives

3. Performance tuning:
   - Adjusting `contamination` based on known fraud rates
   - Using customized scoring functions for domain knowledge

Sources: [examples/hbos_example.py](), [examples/knn_example.py](), [examples/feature_bagging_example.py]()

### Manufacturing Defect Detection

Quality control in manufacturing benefits from:

1. Feature engineering:
   - Sensor readings from production equipment
   - Visual inspection measurements
   - Time-based process parameters

2. Recommended models:
   - CBLOF for detecting cluster-based anomalies in part dimensions
   - IForest for handling mixed categorical and numerical features
   - Combination methods to reduce false alarms

3. Implementation considerations:
   - Real-time detection requirements may favor faster algorithms
   - Periodic model retraining to adapt to concept drift

Sources: [examples/cblof_example.py](), [examples/iforest_example.py](), [examples/comb_example.py]()

## Performance Considerations for Real-World Deployment

### Scalability and Efficiency

When deploying PyOD in production environments:

1. **Batch processing**: For large historical datasets:
   - SUOD framework for parallel computation
   - Feature Bagging with fewer base estimators
   - HBOS and IForest for computational efficiency

2. **Online/Streaming detection**:
   - Pre-trained models with fast inference (HBOS, IForest)
   - Incremental learning where supported
   - Windowed processing for time series data

3. **Resource constraints**:
   - Model selection based on memory requirements
   - Dimensionality reduction preprocessing
   - Parameter tuning for efficiency-accuracy tradeoffs

Sources: [examples/iforest_example.py](), [examples/hbos_example.py]()

### Evaluation in Practical Settings

Real-world evaluation differs from academic benchmarks:

1. **Imbalanced metrics**: Focus on precision at n, ROC AUC rather than accuracy
2. **Business impact**: Translate statistical performance to business metrics
3. **Continuous monitoring**: Track model drift and performance degradation
4. **Explainability**: For high-stakes decisions, use more interpretable models

Example evaluation approach:

```python
# Practical evaluation in production
from pyod.utils.data import evaluate_print
import numpy as np

# Evaluate on known labels (when available)
evaluate_print("Fraud Detector", y_test, y_scores)

# Track precision at top n% (most relevant for business)
n = int(0.01 * len(y_scores))  # Top 1%
indices = np.argsort(y_scores)[-n:]
top_n_precision = np.sum(y_test[indices]) / n
print(f"Precision@1%: {top_n_precision:.4f}")

# Calculate detection latency (for time-sensitive applications)
detection_times = calculate_detection_times(anomaly_timestamps, alert_timestamps)
print(f"Average detection latency: {np.mean(detection_times):.2f} seconds")
```

Sources: [examples/knn_example.py:49-53](), [examples/abod_example.py:49-53]()

## Conclusion

PyOD offers a comprehensive toolkit for implementing outlier detection in various real-world applications. The key to successful implementation is:

1. Proper data preprocessing tailored to the domain
2. Selecting appropriate models based on data characteristics
3. Using ensemble methods for robust performance
4. Evaluating results in context of the specific application domain
5. Optimizing deployment based on operational constraints

For specific implementation challenges, model selection comparisons, and performance benchmarks, refer to [Benchmarking Models](#6.1).

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/testing-cron.yml](.github/workflows/testing-cron.yml)
- [.github/workflows/testing.yml](.github/workflows/testing.yml)
- [MANIFEST.in](MANIFEST.in)
- [docs/conf.py](docs/conf.py)
- [docs/pyod.rst](docs/pyod.rst)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This document provides essential information for developers who wish to contribute to PyOD (Python Outlier Detection). It covers setting up a development environment, understanding the project architecture, and following the development workflow. For specific details about the testing framework, see [Testing Framework](#7.1), and for contribution guidelines, see [Contributing Guidelines](#7.2).

## Development Environment Setup

### Prerequisites

To contribute to PyOD, you need:

- Python (3.8 or newer supported, up to 3.12)
- Git for version control
- pip for package management
- For macOS developers: libomp (used by some underlying dependencies)

### Setting Up Your Environment

1. Clone the repository:
   ```bash
   git clone https://github.com/yzhao062/pyod.git
   cd pyod
   ```

2. Install dependencies:
   ```bash
   pip install -r docs/requirements.txt
   pip install pytest coverage coveralls
   ```

3. Install the package in development mode:
   ```bash
   pip install -e .
   ```

Sources: [setup.py:39-41](), [.github/workflows/testing.yml:37-43]()

## Project Structure

The PyOD codebase follows a well-organized structure:

```mermaid
graph TD
    subgraph "Repository Structure"
        pyod["pyod/"] --> models["models/"]
        pyod --> utils["utils/"]
        pyod --> test["test/"]
        pyod --> version["version.py"]
        
        root["Repository Root"] --> pyod
        root --> docs["docs/"]
        root --> examples["examples/"]
        root --> gh[".github/"]
        root --> setup["setup.py"]
        root --> manifest["MANIFEST.in"]
        root --> req["requirements.txt"]
        
        docs --> conf["conf.py"]
        docs --> docreq["requirements.txt"]
        docs --> api["API Documentation (.rst)"]
        
        gh --> workflows["workflows/"]
        workflows --> testing["testing.yml"]
        workflows --> cron["testing-cron.yml"]
    end
```

Sources: [setup.py](), [MANIFEST.in](), [docs/conf.py]()

## Development Workflow

### Code Contribution Process

The development workflow follows these key steps:

```mermaid
graph TD
    fork["Fork Repository"] --> clone["Clone Fork"]
    clone --> branch["Create Feature Branch"]
    branch --> implement["Implement Changes"]
    implement --> test["Run Tests"]
    test --> doc["Update Documentation"]
    doc --> pr["Submit Pull Request"]
    pr --> review["Code Review"]
    review --> merge["Merge to Development/Master"]
    
    test -- "If Tests Fail" --> implement
    review -- "Changes Requested" --> implement
```

Sources: [.github/workflows/testing.yml:6-14]()

### Repository Branches

PyOD maintains two primary branches:

- `master`: Stable production code
- `development`: Active development branch

Feature branches should be created from and merged back into the `development` branch.

Sources: [.github/workflows/testing.yml:8-14]()

## Testing Infrastructure

PyOD uses a comprehensive testing framework to ensure code quality:

```mermaid
graph TD
    dev["Developer"] -- "Runs Locally" --> pytest["pytest"]
    pytest --> coverage["coverage"]
    
    pr["Pull Request"] --> githubActions["GitHub Actions CI"]
    push["Push to master/development"] --> githubActions
    schedule["Scheduled Cron Job"] --> githubActions
    
    githubActions --> matrix["Test Matrix"]
    matrix --> os["Operating Systems<br>(Ubuntu, macOS, Windows)"]
    matrix --> pyVersions["Python Versions<br>(3.8, 3.9, 3.10, 3.11)"]
    
    githubActions --> testRun["Test Run"]
    testRun --> results["Test Results"]
    results --> coveralls["Coveralls<br>Coverage Reporting"]
```

### Running Tests Locally

To run tests on your local machine:

```bash
# Run all tests
pytest

# Run with coverage analysis
coverage run --source=pyod -m pytest
coverage report
```

Sources: [.github/workflows/testing.yml:45-54](), [.github/workflows/testing-cron.yml]()

## Documentation System

PyOD uses Sphinx for generating documentation:

```mermaid
graph TD
    docSource["Documentation Source<br>(.rst files)"] --> sphinx["Sphinx Builder"]
    code["Python Code + Docstrings"] --> autodoc["sphinx.ext.autodoc"]
    autodoc --> sphinx
    refs["References<br>(zreferences.bib)"] --> bibtex["sphinxcontrib.bibtex"]
    bibtex --> sphinx
    
    sphinx --> html["HTML Documentation"]
    sphinx --> master["Master Document<br>(index.rst)"]
    
    style["Theme Configuration<br>(furo)"] --> sphinx
```

### Building Documentation

To build the documentation locally:

```bash
cd docs
pip install -r requirements.txt
make html
```

This generates HTML documentation in the `docs/_build/html` directory.

Sources: [docs/conf.py:45-53](), [docs/conf.py:91]()

## Package Distribution

PyOD follows standard Python packaging practices:

1. Package metadata and version information are defined in [setup.py]() and [pyod/version.py]()
2. Distribution contents are controlled by [MANIFEST.in]()
3. The package is available on PyPI and can be installed via pip

### Package Creation

To build a distribution package:

```bash
python setup.py sdist bdist_wheel
```

Sources: [setup.py:26-58](), [MANIFEST.in](), [setup.cfg]()

## Continuous Integration

PyOD uses GitHub Actions for continuous integration:

- Tests run automatically on pull requests and pushes to main branches
- Tests run across multiple operating systems and Python versions
- Code coverage is tracked using Coveralls
- Additional scheduled runs occur regularly to ensure compatibility

The CI configuration ensures PyOD maintains compatibility across:
- Operating Systems: Ubuntu, macOS, Windows
- Python Versions: 3.8, 3.9, 3.10, 3.11

Sources: [.github/workflows/testing.yml](), [.github/workflows/testing-cron.yml:6-9]()

## Dependencies Management

PyOD manages dependencies through:

1. Core dependencies listed in `requirements.txt`
2. Documentation dependencies in `docs/requirements.txt`
3. Test dependencies specified in CI workflows

When contributing new features, make sure to update the appropriate requirements files if introducing new dependencies.

Sources: [setup.py:21-24](), [docs/conf.py]()

## API Documentation

PyOD uses a structured approach to API documentation:

- Main package documentation in [docs/pyod.rst]()
- Models and utilities documented in their respective modules
- Documentation follows NumPy/SciPy docstring conventions

When adding new features, ensure proper documentation with examples and parameter descriptions.

Sources: [docs/pyod.rst]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/testing-cron.yml](.github/workflows/testing-cron.yml)
- [.github/workflows/testing.yml](.github/workflows/testing.yml)
- [pyod/test/test_abod.py](pyod/test/test_abod.py)
- [pyod/test/test_cblof.py](pyod/test/test_cblof.py)
- [pyod/test/test_feature_bagging.py](pyod/test/test_feature_bagging.py)
- [pyod/test/test_hbos.py](pyod/test/test_hbos.py)
- [pyod/test/test_iforest.py](pyod/test/test_iforest.py)
- [pyod/test/test_knn.py](pyod/test/test_knn.py)
- [pyod/test/test_lof.py](pyod/test/test_lof.py)
- [pyod/test/test_mcd.py](pyod/test/test_mcd.py)
- [pyod/test/test_ocsvm.py](pyod/test/test_ocsvm.py)
- [pyod/test/test_pca.py](pyod/test/test_pca.py)

</details>



This document describes the testing framework used in the PyOD library, explaining how tests are organized, executed, and how to write new tests for PyOD models. The testing framework ensures that all outlier detection models in PyOD work correctly and maintain their performance characteristics.

## Testing Architecture

PyOD uses a comprehensive testing framework built on Python's `unittest` module with pytest for test execution. Each outlier detection algorithm has its own dedicated test file in the `pyod/test/` directory, following a consistent pattern.

### Testing Workflow

The diagram below illustrates the overall testing workflow in PyOD:

```mermaid
flowchart TD
    A["Testing Framework"] --> B["Unit Tests"]
    A --> C["Continuous Integration"]
    
    B --> D["Model Tests"]
    B --> E["Utility Tests"]
    
    D --> F["test_knn.py"]
    D --> G["test_lof.py"]
    D --> H["test_iforest.py"]
    D --> I["test_abod.py"]
    D --> J["...other models"]
    
    C --> M["GitHub Actions"]
    M --> N["testing.yml"]
    M --> O["testing-cron.yml"]
    
    N --> P["Run Tests"]
    O --> P
    P --> Q["Coverage Report"]
    Q --> R["Coveralls"]
```

Sources: [.github/workflows/testing.yml:1-56](), [.github/workflows/testing-cron.yml:1-49](), [pyod/test/test_knn.py:1-348]()

### Model Testing Structure

Each model test file follows a similar structure with test classes inheriting from `unittest.TestCase`. The tests are designed to verify both the API conformance and predictive performance of the models.

```mermaid
classDiagram
    class "unittest.TestCase" {
        +setUp()
        +tearDown()
        +assert methods
    }
    
    class "BaseModelTest" {
        +setUp()
        +test_parameters()
        +test_train_scores()
        +test_prediction_scores()
        +test_prediction_labels()
        +test_prediction_proba()
        +test_fit_predict()
        +test_predict_rank()
        +test_model_clone()
        +tearDown()
    }
    
    class "TestKNN" {
        +n_train: int
        +n_test: int
        +contamination: float
        +roc_floor: float
        +X_train, X_test, y_train, y_test
        +clf: KNN
    }
    
    class "TestLOF" {
        +n_train: int
        +n_test: int
        +contamination: float
        +roc_floor: float
        +X_train, X_test, y_train, y_test
        +clf: LOF
    }
    
    class "TestIForest" {
        +n_train: int
        +n_test: int
        +contamination: float
        +roc_floor: float
        +X_train, X_test, y_train, y_test
        +clf: IForest
    }
    
    "unittest.TestCase" <|-- "BaseModelTest"
    "BaseModelTest" <|-- "TestKNN"
    "BaseModelTest" <|-- "TestLOF"
    "BaseModelTest" <|-- "TestIForest"
```

Sources: [pyod/test/test_knn.py:27-142](), [pyod/test/test_lof.py:25-157](), [pyod/test/test_iforest.py:25-171]()

## Test Execution Process

The test execution follows a standard pattern for each model test:

```mermaid
sequenceDiagram
    participant TC as "TestCase"
    participant GD as "generate_data()"
    participant MD as "Model"
    participant AS as "Assertions"
    
    TC->>GD: Generate synthetic data
    GD-->>TC: X_train, X_test, y_train, y_test
    
    TC->>MD: Initialize model(contamination)
    TC->>MD: fit(X_train)
    
    TC->>MD: decision_function(X_test)
    MD-->>TC: decision_scores
    TC->>AS: assert_equal(scores.shape, expected)
    TC->>AS: assert(roc_auc_score >= roc_floor)
    
    TC->>MD: predict(X_test)
    MD-->>TC: labels
    TC->>AS: assert_equal(labels.shape, expected)
    
    TC->>MD: predict_proba(X_test)
    MD-->>TC: probabilities
    TC->>AS: assert(probabilities in [0,1])
    
    TC->>MD: fit_predict(X_train)
    MD-->>TC: labels
    TC->>AS: assert_equal(labels.shape, expected)
```

Sources: [pyod/test/test_knn.py:52-116](), [pyod/test/test_hbos.py:53-116]()

## Running Tests

PyOD uses pytest to execute tests and the coverage package to measure test coverage. The GitHub Actions workflows automate this process for continuous integration.

### Local Test Execution

To run tests locally, use one of the following commands:

```bash
# Run all tests
pytest

# Run tests with coverage
coverage run --source=pyod -m pytest

# Generate coverage report
coverage report
```

### Continuous Integration

PyOD uses GitHub Actions for continuous integration testing with two main workflows:

1. `testing.yml`: Runs on push to master/development branches and on pull requests
2. `testing-cron.yml`: Runs on a schedule (several days a week) for ongoing compatibility checks

Both workflows test across multiple operating systems (Ubuntu, macOS, Windows) and Python versions (3.8, 3.9, 3.10, 3.11).

The CI process follows these steps:
1. Check out the code
2. Set up Python environment
3. Install dependencies
4. Run tests with coverage
5. Submit coverage reports to Coveralls

Sources: [.github/workflows/testing.yml:16-54](), [.github/workflows/testing-cron.yml:12-49]()

## Common Test Methods

The table below describes the standard test methods implemented for each model:

| Test Method | Purpose |
|-------------|---------|
| `test_parameters` | Verify model has all required attributes after fitting |
| `test_train_scores` | Check decision scores are generated for all training samples |
| `test_prediction_scores` | Verify prediction scores on test data and check ROC AUC performance |
| `test_prediction_labels` | Test binary prediction labels have correct shape |
| `test_prediction_proba` | Test probability predictions are within [0,1] range |
| `test_prediction_proba_linear` | Test linear scaling method for probability predictions |
| `test_prediction_proba_unify` | Test unify method for probability predictions |
| `test_prediction_labels_confidence` | Test confidence values returned with predictions |
| `test_fit_predict` | Test combined fit and predict method |
| `test_fit_predict_score` | Test fit, predict, score method with different metrics |
| `test_predict_rank` | Test rank-based predictions |
| `test_predict_rank_normalized` | Test normalized rank-based predictions |
| `test_model_clone` | Test model cloning using sklearn's clone function |

Sources: [pyod/test/test_knn.py:40-139](), [pyod/test/test_hbos.py:38-142](), [pyod/test/test_iforest.py:38-164]()

## Test Structure in Detail

A typical test class starts with a `setUp` method that generates synthetic data and initializes the model:

```python
def setUp(self):
    self.n_train = 200
    self.n_test = 100
    self.contamination = 0.1
    self.roc_floor = 0.8
    self.X_train, self.X_test, self.y_train, self.y_test = generate_data(
        n_train=self.n_train, n_test=self.n_test,
        contamination=self.contamination, random_state=42)

    self.clf = ModelClass(contamination=self.contamination)
    self.clf.fit(self.X_train)
```

Key test methods include:

1. Testing model parameters:
```python
def test_parameters(self):
    assert (hasattr(self.clf, 'decision_scores_') and
            self.clf.decision_scores_ is not None)
    assert (hasattr(self.clf, 'labels_') and
            self.clf.labels_ is not None)
    assert (hasattr(self.clf, 'threshold_') and
            self.clf.threshold_ is not None)
    # Model-specific attributes
```

2. Testing prediction performance:
```python
def test_prediction_scores(self):
    pred_scores = self.clf.decision_function(self.X_test)
    assert_equal(pred_scores.shape[0], self.X_test.shape[0])
    assert (roc_auc_score(self.y_test, pred_scores) >= self.roc_floor)
```

Sources: [pyod/test/test_knn.py:28-38](), [pyod/test/test_knn.py:40-48](), [pyod/test/test_knn.py:55-62]()

## Writing New Tests

When adding a new model to PyOD, a new test file should be created following the established pattern. This ensures that all models meet the same quality and compatibility standards.

### Test File Template

Here's a simplified template for a new model test file:

```python
# -*- coding: utf-8 -*-
import os
import sys
import unittest

from numpy.testing import assert_allclose, assert_array_less, assert_equal, assert_raises
from scipy.stats import rankdata
from sklearn.base import clone
from sklearn.metrics import roc_auc_score

# Temporary solution for relative imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from pyod.models.your_model import YourModel
from pyod.utils.data import generate_data

class TestYourModel(unittest.TestCase):
    def setUp(self):
        # Generate data and initialize model
        
    def test_parameters(self):
        # Test model attributes
        
    def test_train_scores(self):
        # Test training scores
        
    def test_prediction_scores(self):
        # Test prediction scores and performance
        
    # Add other test methods
    
    def tearDown(self):
        pass
```

Sources: [pyod/test/test_knn.py:1-348](), [pyod/test/test_hbos.py:1-280](), [pyod/test/test_iforest.py:1-175]()

## Performance Testing

A key aspect of PyOD testing is validating the predictive performance of each model. All models must meet a minimum performance threshold, typically measured using ROC AUC score:

```python
def test_prediction_scores(self):
    pred_scores = self.clf.decision_function(self.X_test)
    
    # check score shapes
    assert_equal(pred_scores.shape[0], self.X_test.shape[0])
    
    # check performance
    assert (roc_auc_score(self.y_test, pred_scores) >= self.roc_floor)
```

The `roc_floor` is typically set to 0.8, meaning the model should achieve at least 80% ROC AUC on the test data.

Sources: [pyod/test/test_knn.py:55-62](), [pyod/test/test_hbos.py:57-64](), [pyod/test/test_iforest.py:65-72]()

## Test Coverage

PyOD uses the coverage package to measure test coverage. The coverage report shows how much of the codebase is covered by tests, helping identify areas that need additional testing.

The CI workflows automatically run tests with coverage and submit reports to Coveralls for tracking:

```yaml
- name: Test with pytest
  run: |
    coverage run --source=pyod -m pytest

- name: Coverage report
  env:
    GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
    COVERALLS_SERVICE_NAME: github-actions
  run: |
    coveralls --service=github
```

Sources: [.github/workflows/testing.yml:45-54](), [.github/workflows/testing-cron.yml:40-49]()

## Best Practices for Testing

When writing tests for PyOD models, follow these best practices:

1. Use a fixed random seed (`random_state=42`) for reproducible results
2. Test both API conformance and predictive performance
3. Verify that model performance exceeds the minimum threshold (ROC AUC >= 0.8)
4. Test all prediction methods: scores, labels, and probabilities
5. Test edge cases and error handling using `assert_raises`
6. Ensure model compatibility with scikit-learn's `clone` function
7. Keep tests independent and self-contained
8. Use the `generate_data` utility for consistent test data

Sources: [pyod/test/test_knn.py:28-139](), [pyod/test/test_hbos.py:26-142](), [pyod/test/test_iforest.py:26-164]()

## Conclusion

The PyOD testing framework provides a robust system for ensuring the quality and reliability of outlier detection models. It combines unit testing with performance validation and continuous integration to maintain high standards across the library. By following the established patterns in the existing tests, developers can ensure their contributions meet the project's quality guidelines.

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/testing-cron.yml](.github/workflows/testing-cron.yml)
- [.github/workflows/testing.yml](.github/workflows/testing.yml)
- [CHANGES.txt](CHANGES.txt)
- [MANIFEST.in](MANIFEST.in)
- [README.rst](README.rst)
- [docs/about.rst](docs/about.rst)
- [docs/api_cc.rst](docs/api_cc.rst)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/pubs.rst](docs/pubs.rst)
- [docs/pyod.models.rst](docs/pyod.models.rst)
- [docs/pyod.rst](docs/pyod.rst)
- [docs/zreferences.bib](docs/zreferences.bib)
- [pyod/version.py](pyod/version.py)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



## Overview

This document outlines the process and best practices for contributing to PyOD (Python Outlier Detection), a comprehensive Python library for detecting anomalies in multivariate data. These guidelines help ensure code quality, consistency, and seamless integration of new features into the library.

For information on the testing framework, see [Testing Framework](#7.1).

Sources: [README.rst:175-176]()

## Contribution Process

The PyOD contribution process follows standard open-source practices with GitHub. Below is a diagram illustrating the typical workflow:

```mermaid
flowchart TB
    subgraph "Contribution Workflow"
        A["Fork Repository"] --> B["Set Up Environment"]
        B --> C["Create Feature Branch"]
        C --> D["Implement Changes"]
        D --> E["Write Tests"]
        E --> F["Update Documentation"]
        F --> G["Run Tests Locally"]
        G --> H["Submit Pull Request"]
        H --> I["Code Review"]
        I -->|"Changes Requested"| D
        I -->|"Approved"| J["Merge"]
    end
```

Sources: [.github/workflows/testing.yml:1-56](), [.github/workflows/testing-cron.yml:1-50]()

### Setting Up Development Environment

1. Fork the [PyOD repository](https://github.com/yzhao062/pyod)
2. Clone your fork locally
3. Install development dependencies:

```bash
pip install -r docs/requirements.txt
pip install pytest
pip install coverage
```

Note that PyOD supports Python 3.8 and above, as seen in the testing configuration.

Sources: [.github/workflows/testing.yml:22-43](), [setup.py:50-56]()

## Code Style and Documentation

PyOD follows specific code style and documentation guidelines to maintain consistency across the codebase.

### Documentation Format

All documentation should use the numpydoc style for docstrings. This change was implemented in version 0.6.6 of the library:

```mermaid
flowchart LR
    subgraph "Documentation Standards"
        A["Write Code"] --> B["Add Docstrings"]
        B --> C["Follow numpydoc Format"]
        C --> D["Include Examples"]
        D --> E["Update README if needed"]
    end
```

Sources: [CHANGES.txt:48](), [docs/conf.py:45-52]()

### Class Structure

When contributing new algorithms, follow the inheritance pattern established in the library. All outlier detection algorithms inherit from the `BaseDetector` class:

```mermaid
classDiagram
    BaseDetector <|-- NewDetector
    
    class BaseDetector {
        +contamination: float
        +fit(X, y=None)
        +decision_function(X)
        +predict(X)
        +predict_proba(X)
    }
    
    class NewDetector {
        +specific_parameter: type
        +specific_method()
    }
```

Sources: [README.rst:229-234](), [docs/api_cc.rst:4-17]()

## Testing Requirements

PyOD has a comprehensive testing framework to ensure code quality. All contributions should include appropriate tests.

### Testing Structure

1. Use pytest for writing tests
2. Ensure tests cover all code paths
3. Run tests locally before submitting PRs

```bash
coverage run --source=pyod -m pytest
```

The CI pipeline runs tests across multiple operating systems and Python versions to ensure cross-platform compatibility.

Sources: [.github/workflows/testing.yml:45-47](), [.github/workflows/testing-cron.yml:41-43]()

## Inclusion Criteria

PyOD has specific criteria for including new algorithms and features. Understanding these criteria is essential before making contributions.

### Algorithm Inclusion Requirements

1. **Scientific Validity**: The algorithm should be published in a peer-reviewed journal or conference, or be widely recognized in the outlier detection community.
2. **Implementation Quality**: Code should be efficient, well-documented, and follow PyOD's API standards.
3. **Utility**: The algorithm should provide value not already covered by existing implementations.

```mermaid
flowchart TB
    subgraph "Algorithm Inclusion Process"
        A["Identify Novel Algorithm"] --> B["Check Publication Status"]
        B --> C["Verify Uniqueness in PyOD"]
        C --> D["Implement Following API Standards"]
        D --> E["Create Comprehensive Tests"]
        E --> F["Document with Examples"]
        F --> G["Submit Pull Request"]
    end
```

Sources: [README.rst:177-178]()

## Pull Request Guidelines

When submitting a pull request, ensure the following:

1. **Branch Organization**: Create your pull request from your feature branch to PyOD's development branch, not directly to master.
2. **Descriptive Title**: Use a clear, concise title that describes the change.
3. **Detailed Description**: Explain the purpose of the PR and any implementation details.
4. **Linked Issues**: Reference any relevant issues the PR addresses.
5. **Test Results**: Include information about passing tests and coverage.

Sources: [.github/workflows/testing.yml:6-14]()

## Version and Changelog Management

PyOD follows semantic versioning (MAJOR.MINOR.PATCH). When contributing, be aware of how your changes might impact versioning:

- **PATCH**: Bug fixes and minor improvements
- **MINOR**: New features added in a backward-compatible manner
- **MAJOR**: Incompatible API changes

All changes should be recorded in the `CHANGES.txt` file with the appropriate version number.

```mermaid
flowchart LR
    subgraph "Version Management"
        A["Bug Fix"] -->|"Update PATCH"| D["Update CHANGES.txt"]
        B["New Feature"] -->|"Update MINOR"| D
        C["API Change"] -->|"Update MAJOR"| D
    end
```

Sources: [pyod/version.py:1-23](), [CHANGES.txt:1-201]()

## Project Structure

Understanding the project structure helps with making appropriate contributions. PyOD is organized into several key components:

```mermaid
flowchart TB
    subgraph "PyOD Project Structure"
        A["pyod"] --> B["models"]
        A --> C["utils"]
        B --> B1["Individual Detectors"]
        B --> B2["Ensemble Methods"]
        B --> B3["Combination Methods"]
        C --> C1["Data Generation"]
        C --> C2["Evaluation"]
        C --> C3["Visualization"]
    end
```

When adding new functionality, place it in the appropriate location based on this structure.

Sources: [docs/pyod.rst:1-18](), [docs/pyod.models.rst:1-452]()

## Documentation Updates

Documentation is a critical part of PyOD. When contributing, make sure to:

1. Update or create appropriate docstrings for classes and methods
2. Add examples demonstrating usage
3. Update README.rst if necessary
4. Consider adding a notebook example for significant features

The documentation uses Sphinx and is hosted on Read the Docs.

Sources: [docs/conf.py:1-177](), [MANIFEST.in:1-6]()

## Code Maintenance and Review

PyOD maintains high code quality standards through:

1. **Continuous Integration**: Automated testing on multiple platforms and Python versions
2. **Code Coverage**: Monitoring with Coveralls
3. **Maintainability**: Regular code reviews and refactoring

These practices ensure the library remains robust and reliable.

Sources: [.github/workflows/testing.yml:48-54](), [README.rst:36-42]()

## Getting Help

If you need assistance with contributing:

1. Check existing issues on GitHub
2. Create a new issue with specific questions
3. Reach out to the core development team

The community is supportive and aims to help new contributors.

Sources: [docs/about.rst:1-98]()

## Citation and Recognition

Contributors are recognized in the project documentation. Significant contributions may also be acknowledged in research papers related to PyOD.

If your contribution involves a new algorithm, consider providing appropriate citation information for the relevant academic papers.

Sources: [docs/pubs.rst:1-63](), [docs/zreferences.bib:1-552]()