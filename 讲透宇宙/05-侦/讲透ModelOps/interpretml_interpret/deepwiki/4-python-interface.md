<!-- source: DeepWiki mcp.deepwiki.com · repo interpretml/interpret · page 4 Python Interface · fetched 2026-11-28 -->

# Python Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/interpret-core/interpret-core.pyproj](python/interpret-core/interpret-core.pyproj)
- [python/interpret-core/interpret/develop.py](python/interpret-core/interpret/develop.py)
- [python/interpret-core/interpret/glassbox/_ebm/_boost.py](python/interpret-core/interpret/glassbox/_ebm/_boost.py)
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py](python/interpret-core/interpret/glassbox/_ebm/_ebm.py)
- [python/interpret-core/interpret/utils/_measure_interactions.py](python/interpret-core/interpret/utils/_measure_interactions.py)
- [python/interpret-core/interpret/utils/_native.py](python/interpret-core/interpret/utils/_native.py)
- [python/interpret-core/interpret/utils/_rank_interactions.py](python/interpret-core/interpret/utils/_rank_interactions.py)
- [python/interpret-core/tests/glassbox/ebm/test_ebm.py](python/interpret-core/tests/glassbox/ebm/test_ebm.py)
- [shared/libebm/inc/libebm.h](shared/libebm/inc/libebm.h)
- [shared/libebm/tests/libebm_test.cpp](shared/libebm/tests/libebm_test.cpp)
- [shared/libebm/tests/libebm_test.hpp](shared/libebm/tests/libebm_test.hpp)

</details>



This document provides an overview of the Python interface for the InterpretML library, explaining how users interact with the interpretable machine learning models through Python. For information about the core C++ implementation, see [Core C++ Implementation (libebm)](#2.1).

## Purpose and Structure

The Python interface of InterpretML serves as a bridge between users and the native C++ implementation, providing a scikit-learn compatible API for training, evaluating, and interpreting machine learning models. It focuses on explainability, allowing users to understand model predictions through global and local explanations.

```mermaid
flowchart TD
    subgraph "Python Interface Architecture"
        direction TB
        
        user["Python User"]
        
        subgraph "Interface Layers"
            pyAPI["Python API\n(interpret package)"]
            nativeBinding["Native Interface\n(interpret.utils._native)"]
            cppImpl["C++ Implementation\n(libebm)"]
        end
        
        subgraph "Core Components"
            explainerTypes["Explainer Types"]
            explainableModels["Explainable Models"]
            visualizations["Visualization System"]
        end
        
        user --> pyAPI
        pyAPI --> nativeBinding
        nativeBinding --> cppImpl
        
        pyAPI --> explainerTypes
        explainerTypes --> explainableModels
        explainableModels --> visualizations
    end
```

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py](python/interpret-core/interpret/glassbox/_ebm/_ebm.py)
- [python/interpret-core/interpret/utils/_native.py](python/interpret-core/interpret/utils/_native.py)
- [python/interpret-core/interpret-core.pyproj](python/interpret-core/interpret-core.pyproj)

## Package Structure

The Python interface is organized around the following key modules:

| Module | Description |
|--------|-------------|
| `interpret.glassbox` | Inherently interpretable models (EBM, Decision Tree, Linear) |
| `interpret.blackbox` | Model-agnostic explainers (SHAP, LIME, PDP) |
| `interpret.greybox` | Model-specific explainers (TreeInterpreter) |
| `interpret.utils` | Utility functions for preprocessing, interactions, etc. |
| `interpret.visual` | Visualization utilities for explanations |
| `interpret.api` | Base classes for the API |
| `interpret.privacy` | Privacy-preserving interpretable models |

Sources:
- [python/interpret-core/interpret-core.pyproj:26-157](python/interpret-core/interpret-core.pyproj:26-157)

## Explainer Types

The Python interface provides three main types of explainers:

```mermaid
flowchart LR
    subgraph "InterpretML Explainer Types"
        direction TB
        
        subgraph "Glassbox Models"
            ebm["ExplainableBoostingMachine\n(Classifier/Regressor)"]
            linear["Linear/Logistic Models"]
            tree["Decision Tree"]
            rules["Decision Rule List"]
        end
        
        subgraph "Blackbox Explainers"
            shap["SHAP"]
            lime["LIME"]
            pdp["Partial Dependence"]
            morris["Morris Sensitivity"]
        end
        
        subgraph "Greybox Explainers"
            treeInt["TreeInterpreter"]
            shapTree["SHAP Tree"]
        end
        
        user["User"] --> glassbox["Glassbox\n(Inherently Interpretable)"]
        user --> blackbox["Blackbox\n(Model-Agnostic)"]
        user --> greybox["Greybox\n(Model-Specific)"]
        
        glassbox --> ebm
        glassbox --> linear
        glassbox --> tree
        glassbox --> rules
        
        blackbox --> shap
        blackbox --> lime
        blackbox --> pdp
        blackbox --> morris
        
        greybox --> treeInt
        greybox --> shapTree
    end
```

Sources:
- [python/interpret-core/interpret-core.pyproj:34-73](python/interpret-core/interpret-core.pyproj:34-73)

## Core Classes and Interfaces

### Native Interface

The `Native` class serves as the bridge between Python and the C++ implementation:

```mermaid
flowchart TD
    subgraph "Native Interface"
        direction TB
        
        native["Native Singleton"]
        
        subgraph "Core Functions"
            rng["Random Number Generation"]
            binning["Data Binning"]
            booster["Boosting Operations"]
            interaction["Interaction Detection"]
            math["Mathematical Operations"]
        end
        
        native --> rng
        native --> binning
        native --> booster
        native --> interaction
        native --> math
    end
```

The `Native` class provides methods for:
- Handling C++ memory and data structures
- Creating and managing boosters and interaction detectors
- Data binning and preprocessing operations
- Mathematical operations (safe summation, mean, etc.)
- Random number generation

Sources:
- [python/interpret-core/interpret/utils/_native.py:20-763](python/interpret-core/interpret/utils/_native.py:20-763)
- [shared/libebm/inc/libebm.h:307-758](shared/libebm/inc/libebm.h:307-758)

### Explainable Boosting Machine (EBM)

The EBM models are the flagship interpretable models in InterpretML:

```mermaid
flowchart TD
    subgraph "EBM Class Hierarchy"
        direction TB
        
        baseEstimator["BaseEstimator (sklearn)"]
        explainerMixin["ExplainerMixin"]
        
        ebmModel["EBMModel"]
        ebmClassifier["ExplainableBoostingClassifier"]
        ebmRegressor["ExplainableBoostingRegressor"]
        dpEbmClassifier["DPExplainableBoostingClassifier"]
        dpEbmRegressor["DPExplainableBoostingRegressor"]
        
        baseEstimator --> ebmModel
        explainerMixin --> ebmModel
        
        ebmModel --> ebmClassifier
        ebmModel --> ebmRegressor
        ebmClassifier --> dpEbmClassifier
        ebmRegressor --> dpEbmRegressor
    end
```

Key EBM classes:
- `EBMModel`: Base class for all EBM models
- `ExplainableBoostingClassifier`: For classification tasks
- `ExplainableBoostingRegressor`: For regression tasks
- `DPExplainableBoostingClassifier`: For privacy-preserving classification
- `DPExplainableBoostingRegressor`: For privacy-preserving regression

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:77-6000](python/interpret-core/interpret/glassbox/_ebm/_ebm.py:77-6000)

### Explanation Classes

The explanation classes handle the representation and visualization of model explanations:

- `EBMExplanation`: For visualizing EBM-specific explanations
- `FeatureValueExplanation`: Base class for feature-based explanations

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:77-222](python/interpret-core/interpret/glassbox/_ebm/_ebm.py:77-222)

## Usage Workflow

The typical workflow for using the Python interface involves the following steps:

```mermaid
flowchart LR
    subgraph "EBM Workflow"
        direction LR
        
        data["Input Data"]
        preprocess["Data Preprocessing"]
        binning["Feature Binning"]
        training["Model Training"]
        fit["Fit EBM Model"]
        explain["Generate Explanations"]
        visualize["Visualize Results"]
        
        data --> preprocess
        preprocess --> binning
        binning --> training
        training --> fit
        fit --> explain
        explain --> visualize
    end
```

### Example Usage

```python
from interpret.glassbox import ExplainableBoostingClassifier
from interpret import show
import numpy as np
from sklearn.model_selection import train_test_split

# Create sample data
X = np.random.rand(1000, 5)
y = (X[:, 0] > 0.5).astype(int)

# Split data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)

# Train EBM model
ebm = ExplainableBoostingClassifier(
    # Basic parameters
    feature_names=['Feature1', 'Feature2', 'Feature3', 'Feature4', 'Feature5'],
    feature_types=['continuous', 'continuous', 'continuous', 'continuous', 'continuous'],
    
    # Training parameters
    max_rounds=100,
    learning_rate=0.01,
    
    # Structure parameters
    max_bins=256,
    max_leaves=3,
    
    # Bagging parameters
    outer_bags=5,
    inner_bags=0,
    validation_size=0.15
)

ebm.fit(X_train, y_train)

# Generate explanations
global_explanation = ebm.explain_global()
local_explanation = ebm.explain_local(X_test[:5], y_test[:5])

# Visualize explanations
show(global_explanation)
show(local_explanation)
```

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:433-6000](python/interpret-core/interpret/glassbox/_ebm/_ebm.py:433-6000)
- [python/interpret-core/tests/glassbox/ebm/test_ebm.py:55-840](python/interpret-core/tests/glassbox/ebm/test_ebm.py:55-840)

## Key Methods and Functions

### EBM Model Methods

| Method | Description |
|--------|-------------|
| `fit(X, y, sample_weight=None)` | Trains the EBM model |
| `predict(X)` | Makes predictions for classification/regression |
| `predict_proba(X)` | Generates probability scores for classification |
| `decision_function(X)` | Computes raw model scores |
| `explain_global()` | Creates global explanations of the model |
| `explain_local(X, y=None)` | Creates local explanations for specific samples |
| `eval_terms(X)` | Evaluates individual term contributions for each sample |

### Feature Interaction Detection

The Python interface provides utilities for detecting and ranking feature interactions:

```python
from interpret.utils import measure_interactions

# Measure all pairwise interactions
interactions = measure_interactions(X, y)

# Get the top 5 interactions
top_interactions = measure_interactions(X, y, interactions=5)

# Measure specific interactions
specific_interactions = measure_interactions(X, y, interactions=[(0, 1), (2, 3)])
```

Sources:
- [python/interpret-core/interpret/utils/_measure_interactions.py:33-297](python/interpret-core/interpret/utils/_measure_interactions.py:33-297)
- [python/interpret-core/interpret/utils/_rank_interactions.py:18-80](python/interpret-core/interpret/utils/_rank_interactions.py:18-80)

## Advanced Features

### Customizing Model Parameters

EBM models offer extensive customization options:

| Parameter | Description |
|-----------|-------------|
| `max_bins` | Maximum number of bins for continuous features |
| `max_interaction_bins` | Maximum number of bins for interaction terms |
| `interactions` | Number or list of feature interactions to include |
| `outer_bags` | Number of bagged models for ensembling |
| `inner_bags` | Number of inner bags for stability |
| `learning_rate` | Step size for boosting updates |
| `validation_size` | Fraction of data used for validation |
| `min_samples_leaf` | Minimum samples required for a leaf node |
| `max_leaves` | Maximum leaf nodes in boosting trees |
| `monotone_constraints` | Enforce monotonicity in feature effects |

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:330-436](python/interpret-core/interpret/glassbox/_ebm/_ebm.py:330-436)

### Differential Privacy

InterpretML supports privacy-preserving models through differential privacy:

```python
from interpret.privacy import DPExplainableBoostingClassifier

dp_ebm = DPExplainableBoostingClassifier(
    epsilon=1.0,  # Privacy budget
    delta=1e-5,   # Relaxation parameter
    # Other standard EBM parameters
)
dp_ebm.fit(X_train, y_train)
```

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:225-241](python/interpret-core/interpret/glassbox/_ebm/_ebm.py:225-241)
- [python/interpret-core/tests/glassbox/ebm/test_ebm.py:748-778](python/interpret-core/tests/glassbox/ebm/test_ebm.py:748-778)

### Development Utilities

The `develop` module provides utilities for debugging and development:

```python
import interpret.develop as dev

# Print debug information
dev.print_debug_info()

# Set development options
dev.set_option("purify_boosting", True)

# Get current option value
value = dev.get_option("acceleration")
```

Sources:
- [python/interpret-core/interpret/develop.py:10-241](python/interpret-core/interpret/develop.py:10-241)

## Summary

The Python interface of InterpretML provides a comprehensive set of tools for interpretable machine learning, with the Explainable Boosting Machine (EBM) at its core. It offers a scikit-learn compatible API, extensive customization options, and powerful visualization capabilities, all designed to make model interpretability accessible to data scientists and practitioners.

The interface bridges the gap between the high-performance C++ implementation and the user-friendly Python ecosystem, enabling users to build accurate yet interpretable models with minimal effort.

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py](python/interpret-core/interpret/glassbox/_ebm/_ebm.py)
- [python/interpret-core/interpret/utils/_native.py](python/interpret-core/interpret/utils/_native.py)
- [python/interpret-core/interpret-core.pyproj](python/interpret-core/interpret-core.pyproj)

---

