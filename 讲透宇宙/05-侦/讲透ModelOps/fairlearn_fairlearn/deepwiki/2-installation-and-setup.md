<!-- source: DeepWiki mcp.deepwiki.com · repo fairlearn/fairlearn · page 2 Installation and Setup · fetched 2026-11-28 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fairlearn/__init__.py](fairlearn/__init__.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [test_othermlpackages/adversarial_fairness.py](test_othermlpackages/adversarial_fairness.py)
- [test_othermlpackages/conda-lightgbm.yaml](test_othermlpackages/conda-lightgbm.yaml)
- [test_othermlpackages/conda-pytorch.yaml](test_othermlpackages/conda-pytorch.yaml)
- [test_othermlpackages/conda-tensorflow.yaml](test_othermlpackages/conda-tensorflow.yaml)
- [test_othermlpackages/conda-xgboost.yaml](test_othermlpackages/conda-xgboost.yaml)
- [test_othermlpackages/package_test_common.py](test_othermlpackages/package_test_common.py)
- [test_othermlpackages/test_pytorch.py](test_othermlpackages/test_pytorch.py)
- [test_othermlpackages/test_tensorflow.py](test_othermlpackages/test_tensorflow.py)
- [test_othermlpackages/test_xgboost.py](test_othermlpackages/test_xgboost.py)

</details>



This document provides detailed instructions for installing the Fairlearn library and setting up your environment to work with its various components. It covers basic installation using pip, advanced setup with optional ML framework integrations, and environment configuration using conda.

For information about using Fairlearn's core components after installation, see [Core Components](#3).

## 1. Basic Installation

Fairlearn can be installed using pip, the Python package installer. The basic installation includes the core functionality for fairness assessment and basic mitigation strategies.

```bash
pip install fairlearn
```

### 1.1 Core Dependencies

Fairlearn has the following core dependencies, as specified in the requirements file:

| Dependency | Minimum Version | Purpose |
|------------|-----------------|---------|
| narwhals | >=1.14.0 | Data handling utilities |
| numpy | >=1.24.4 | Numerical operations |
| pandas | >=2.0.3 | Data manipulation and analysis |
| scikit-learn | >=1.2.1 | ML algorithms and metrics |
| scipy | >=1.9.3 | Scientific computing |

These dependencies enable the core fairness assessment and mitigation functionality of Fairlearn.

Sources: [requirements.txt:1-5]()

### 1.2 Current Version

The current development version is 0.13.0.dev0 as defined in the `__init__.py` file.

Sources: [fairlearn/__init__.py:13-14]()

## 2. Installation for Extended Functionality

Fairlearn integrates with various ML frameworks to provide enhanced functionality. Different components of Fairlearn can leverage these external ML frameworks to expand their capabilities.

### 2.1 Fairlearn Components and ML Framework Dependencies

```mermaid
graph TD
    A["fairlearn Package"] --> B["Assessment"]
    A --> C["Mitigation"]
    A --> D["Datasets"]
    
    B --> B1["metrics.MetricFrame"]
    
    C --> C1["reductions"]
    C --> C2["postprocessing.ThresholdOptimizer"]
    C --> C3["adversarial.AdversarialFairnessClassifier"]
    C --> C4["preprocessing.CorrelationRemover"]
    
    C1 --> C1a["ExponentiatedGradient"]
    C1 --> C1b["GridSearch"]
    
    C3 --> C3a["TensorFlow Backend"]
    C3 --> C3b["PyTorch Backend"]
    
    C1 -.-> E1["scikit-learn Estimators"]
    C1 -.-> E2["XGBoost Estimators"]
    C1 -.-> E3["LightGBM Estimators"]
    C1 -.-> E4["PyTorch Models via skorch"]
    C1 -.-> E5["TensorFlow Models"]
    
    C3a -.-> F1["tensorflow"]
    C3a -.-> F2["keras"]
    
    C3b -.-> F3["torch"]
    C3b -.-> F4["skorch"]
```

The diagram above shows which Fairlearn components can use different ML frameworks. The dashed lines represent optional dependencies that enable extended functionality.

Sources: [fairlearn/__init__.py:4-32](), [test_othermlpackages/test_tensorflow.py:4-62](), [test_othermlpackages/test_pytorch.py:1-120](), [test_othermlpackages/test_xgboost.py:1-31]()

### 2.2 TensorFlow Integration

To use Fairlearn with TensorFlow, especially for `AdversarialFairnessClassifier` with TensorFlow backend:

```bash
pip install tensorflow keras
```

Or using conda:

```bash
conda env create -f test_othermlpackages/conda-tensorflow.yaml
conda activate fairlearn-tensorflow
```

The conda environment includes:
- Python >=3.10
- TensorFlow
- Keras

Example usage:
```python
from fairlearn.adversarial import AdversarialFairnessClassifier

# Create a model with TensorFlow backend
model = AdversarialFairnessClassifier(
    backend="tensorflow",
    predictor_model=[50, "relu"],
    adversary_model=[3, "relu"],
    random_state=123
)
```

Sources: [test_othermlpackages/conda-tensorflow.yaml:1-11](), [test_othermlpackages/test_tensorflow.py:4-62]()

### 2.3 PyTorch Integration

To use Fairlearn with PyTorch, especially for `AdversarialFairnessClassifier` with PyTorch backend:

```bash
pip install torch skorch
```

Or using conda:

```bash
conda env create -f test_othermlpackages/conda-pytorch.yaml
conda activate fairlearn-pytorch
```

The conda environment includes:
- Python <3.13 (due to PyTorch compatibility)
- PyTorch (CPU version)
- skorch (scikit-learn compatible PyTorch wrapper)

Example usage:
```python
from fairlearn.adversarial import AdversarialFairnessClassifier

# Create a model with PyTorch backend
model = AdversarialFairnessClassifier(
    backend="torch",
    predictor_model=[50, "relu"],
    adversary_model=[3, "relu"],
    random_state=123
)
```

Note: The conda environment for PyTorch doesn't include CUDA by default. If you need GPU support, follow the instructions on PyTorch's website.

Sources: [test_othermlpackages/conda-pytorch.yaml:1-18](), [test_othermlpackages/test_pytorch.py:1-120]()

### 2.4 XGBoost Integration

To use Fairlearn's reduction approaches with XGBoost estimators:

```bash
pip install xgboost>=1.7.0 pandas
```

Or using conda:

```bash
conda env create -f test_othermlpackages/conda-xgboost.yaml
conda activate fairlearn-xgboost
```

Example usage:
```python
import xgboost as xgb
from fairlearn.reductions import ExponentiatedGradient, DemographicParity

# Create an XGBoost estimator
estimator = xgb.XGBClassifier()

# Use it with a Fairlearn reduction approach
mitigator = ExponentiatedGradient(estimator, constraints=DemographicParity())
```

Note: XGBoost might not be available for Windows on conda-forge.

Sources: [test_othermlpackages/conda-xgboost.yaml:1-15](), [test_othermlpackages/test_xgboost.py:1-31]()

### 2.5 LightGBM Integration

To use Fairlearn's reduction approaches with LightGBM estimators:

```bash
pip install lightgbm scikit-learn<1.4
```

Or using conda:

```bash
conda env create -f test_othermlpackages/conda-lightgbm.yaml
conda activate fairlearn-lightgbm
```

Example usage:
```python
import lightgbm as lgb
from fairlearn.reductions import ExponentiatedGradient, DemographicParity

# Create a LightGBM estimator
estimator = lgb.LGBMClassifier()

# Use it with a Fairlearn reduction approach
mitigator = ExponentiatedGradient(estimator, constraints=DemographicParity())
```

Sources: [test_othermlpackages/conda-lightgbm.yaml:1-13]()

## 3. Installation and Setup Process

```mermaid
flowchart TD
    A["Start Installation"] --> B{"Choose Installation Path"}
    B --> C["Basic Installation (Core Components)"]
    B --> D["Extended Functionality"]
    
    C --> C1["pip install fairlearn"]
    C1 --> C2{"Import Core Modules"}
    C2 --> C2a["from fairlearn.metrics import MetricFrame"]
    C2 --> C2b["from fairlearn.reductions import ExponentiatedGradient"]
    C2 --> C2c["from fairlearn.postprocessing import ThresholdOptimizer"]
    
    D --> D1{"Choose ML Framework for Integration"}
    
    D1 --> D2["TensorFlow (AdversarialFairness)"]
    D1 --> D3["PyTorch (AdversarialFairness)"]
    D1 --> D4["XGBoost (Reductions)"]
    D1 --> D5["LightGBM (Reductions)"]
    
    D2 --> D2a["conda env create -f test_othermlpackages/conda-tensorflow.yaml"]
    D2a --> D2b["from fairlearn.adversarial import AdversarialFairnessClassifier"]
    D2b --> D2c["model = AdversarialFairnessClassifier(backend='tensorflow')"]
    
    D3 --> D3a["conda env create -f test_othermlpackages/conda-pytorch.yaml"]
    D3a --> D3b["from fairlearn.adversarial import AdversarialFairnessClassifier"]
    D3b --> D3c["model = AdversarialFairnessClassifier(backend='torch')"]
    
    D4 --> D4a["conda env create -f test_othermlpackages/conda-xgboost.yaml"]
    D4a --> D4b["import xgboost as xgb"]
    D4b --> D4c["estimator = xgb.XGBClassifier()"]
    D4c --> D4d["mitigator = ExponentiatedGradient(estimator)"]
    
    D5 --> D5a["conda env create -f test_othermlpackages/conda-lightgbm.yaml"]
    D5a --> D5b["import lightgbm as lgb"]
    D5b --> D5c["estimator = lgb.LGBMClassifier()"]
    D5c --> D5d["mitigator = ExponentiatedGradient(estimator)"]
```

Sources: [test_othermlpackages/package_test_common.py:1-177](), [test_othermlpackages/adversarial_fairness.py:1-203]()

## 4. Verification of Installation

To verify that Fairlearn is installed correctly, run:

```python
import fairlearn
print(fairlearn.__version__)
```

### 4.1 Verifying ML Framework Integration

To verify the integration with a specific ML framework, you can run the appropriate test case:

#### TensorFlow Integration Test

```python
import tensorflow as tf
from fairlearn.adversarial import AdversarialFairnessClassifier

# Create a simple model
model = AdversarialFairnessClassifier(
    backend="tensorflow",
    predictor_model=[10, "relu"],
    adversary_model=[3, "relu"],
    random_state=123
)

# If this executes without errors, TensorFlow integration is working
```

#### PyTorch Integration Test

```python
import torch
from fairlearn.adversarial import AdversarialFairnessClassifier

# Create a simple model
model = AdversarialFairnessClassifier(
    backend="torch",
    predictor_model=[10, "relu"],
    adversary_model=[3, "relu"],
    random_state=123
)

# If this executes without errors, PyTorch integration is working
```

#### XGBoost Integration Test

```python
import xgboost as xgb
from fairlearn.reductions import ExponentiatedGradient, DemographicParity

# Create an XGBoost estimator
estimator = xgb.XGBClassifier()

# Create a mitigator using the estimator
mitigator = ExponentiatedGradient(estimator, constraints=DemographicParity())

# If this executes without errors, XGBoost integration is working
```

#### LightGBM Integration Test

```python
import lightgbm as lgb
from fairlearn.reductions import ExponentiatedGradient, DemographicParity

# Create a LightGBM estimator
estimator = lgb.LGBMClassifier()

# Create a mitigator using the estimator
mitigator = ExponentiatedGradient(estimator, constraints=DemographicParity())

# If this executes without errors, LightGBM integration is working
```

## 5. Logging Configuration

Fairlearn provides optional logging capabilities that can be enabled by setting the `FAIRLEARN_LOGS` environment variable:

```python
import os
os.environ["FAIRLEARN_LOGS"] = "path/to/log/file.log"
import fairlearn
```

This creates a log file at the specified path, which can be useful for debugging or tracking the library's operations.

Sources: [fairlearn/__init__.py:16-32]()

## 6. Python Version Compatibility

Based on the `pyproject.toml` configuration, Fairlearn is compatible with:
- Python 3.8
- Python 3.9
- Python 3.10
- Python 3.11

Sources: [pyproject.toml:3]()

## 7. Troubleshooting

### 7.1 Common Installation Issues

- **PyTorch and Python compatibility**: Ensure you're using Python <3.13 as noted in the `conda-pytorch.yaml` file.
- **XGBoost on Windows**: XGBoost might not be available through conda-forge for Windows. Consider installing it through pip instead.
- **TensorFlow warnings**: You might see deprecation warnings related to message containers when using TensorFlow. These can generally be ignored.

### 7.2 Dependency Conflicts

If you experience dependency conflicts, consider using separate conda environments for different ML framework integrations, as demonstrated by the provided conda YAML files in the repository.

---

