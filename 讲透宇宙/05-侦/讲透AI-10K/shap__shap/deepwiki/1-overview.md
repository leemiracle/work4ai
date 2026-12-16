<!-- source: DeepWiki mcp.deepwiki.com · repo shap/shap · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/Makefile](docs/Makefile)
- [docs/api.rst](docs/api.rst)
- [docs/api_examples.rst](docs/api_examples.rst)
- [docs/conf.py](docs/conf.py)
- [docs/contributing.rst](docs/contributing.rst)
- [docs/index.rst](docs/index.rst)
- [notebooks/api_examples/migrating-to-new-api.ipynb](notebooks/api_examples/migrating-to-new-api.ipynb)
- [notebooks/overviews/An introduction to explainable AI with Shapley values.ipynb](notebooks/overviews/An introduction to explainable AI with Shapley values.ipynb)
- [notebooks/overviews/Explaining quantitative measures of fairness.ipynb](notebooks/overviews/Explaining quantitative measures of fairness.ipynb)
- [shap/__init__.py](shap/__init__.py)
- [shap/datasets.py](shap/datasets.py)

</details>



This document provides a comprehensive overview of the SHAP (SHapley Additive exPlanations) library, its architecture, key components, and intended usage. SHAP is a framework for explaining the predictions of machine learning models using game theory concepts, specifically Shapley values, to attribute feature importance in a theoretically sound manner.

## Introduction to SHAP

SHAP (SHapley Additive exPlanations) is a unified approach to explain the output of any machine learning model using Shapley values from cooperative game theory. The library connects optimal credit allocation with local explanations to provide interpretability for complex machine learning models [README.md:18-20]().

Key aspects of SHAP:

1.  **Model Agnostic**: Can explain any machine learning model using methods like `KernelExplainer` [shap/__init__.py:114]() or `PermutationExplainer` [shap/__init__.py:118]().
2.  **Theoretical Foundation**: Based on game theory's Shapley values, representing the only consistent and locally accurate additive feature attribution method based on expectations [README.md:18-20]().
3.  **Unified Framework**: Unifies several previous explanation methods into a single API [README.md:18-20]().
4.  **Visualization Tools**: Rich visualization capabilities for both global and local explanations via the `shap.plots` module [shap/__init__.py:52-68]().

The SHAP library is organized around a core explanation engine with specialized components for different model types and visualization needs.

Sources: [README.md:18-20](), [shap/__init__.py:1-150]()

## Core Architecture

The SHAP architecture consists of four main subsystems that work together to provide model explanations:

### Overall System Architecture

```mermaid
graph TD
    subgraph "Core_Explanation_Engine"
        Explainer["Explainer Base Class (shap.Explainer)"]
        Explanation["Explanation Object (shap.Explanation)"]
        Algorithm["Algorithm-Specific Explainers"]
        Masker["Maskers (shap.maskers.Masker)"]
    end

    subgraph "Model_Integration"
        Trees["Tree-Based (TreeExplainer)"]
        Deep["Deep Learning (DeepExplainer)"]
        Linear["Linear Models (LinearExplainer)"]
        ModelAgnostic["Model-Agnostic (KernelExplainer)"]
    end

    subgraph "Visualization_System"
        Plots["Plotting Library (shap.plots)"]
        MatplotlibViz["Matplotlib Plots"]
        JSViz["JavaScript (Force Plot)"]
    end

    Explainer --> Algorithm
    Algorithm --> Trees
    Algorithm --> Deep
    Algorithm --> Linear
    Algorithm --> ModelAgnostic
    Algorithm --> Explanation
    Masker --> Algorithm
    Explanation --> Plots
    Plots --> MatplotlibViz
    Plots --> JSViz
```

Sources: [README.md:18-20](), [shap/__init__.py:3-20](), [shap/__init__.py:52-68](), [docs/api.rst:30-41]()

### Data Flow in SHAP

```mermaid
flowchart LR
    subgraph "Input_Space"
        InputData["Input Data (X)"]
        BackgroundData["Background Data"]
    end
    
    subgraph "SHAP_Core_Logic"
        Masker["Masker (shap.maskers)"]
        Explainer["Explainer (__call__)"]
        Explanation["Explanation Object"]
    end
    
    subgraph "Output_Space"
        Plot["Visualization (shap.plots)"]
    end
    
    InputData --> Explainer
    BackgroundData --> Masker
    Masker --> Explainer
    Explainer --> Explanation
    Explanation --> Plot
```

Sources: [shap/__init__.py:11-19](), [notebooks/api_examples/migrating-to-new-api.ipynb:41-43](), [README.md:66-70]()

## Explainer System

The Explainer system forms the backbone of SHAP, with a base `Explainer` class and various specialized implementations for different types of models.

### Explainer Hierarchy

```mermaid
classDiagram
    class Explainer {
        +__init__(model, masker)
        +__call__(X)
    }
    
    Explainer <|-- TreeExplainer
    Explainer <|-- DeepExplainer
    Explainer <|-- KernelExplainer
    Explainer <|-- LinearExplainer
    Explainer <|-- GradientExplainer
    Explainer <|-- PartitionExplainer
    Explainer <|-- PermutationExplainer
    Explainer <|-- ExactExplainer
    Explainer <|-- SamplingExplainer
    Explainer <|-- GPUTreeExplainer
    Explainer <|-- AdditiveExplainer
    
    TreeExplainer <|-- GPUTreeExplainer
```

All explainers follow a common interface. Since version 0.36.0, the recommended way to generate explanations is by calling the explainer instance directly [notebooks/api_examples/migrating-to-new-api.ipynb:42-43]().

Sources: [shap/__init__.py:7-19](), [docs/api.rst:30-41]()

### Common Explainer Types

| Explainer Type | Description | Best Use Case | Model Compatibility |
|----------------|-------------|---------------|---------------------|
| `TreeExplainer` | High-speed exact algorithm for tree ensembles [README.md:54](). | Tree models | XGBoost, LightGBM, CatBoost, scikit-learn [README.md:54](). |
| `KernelExplainer` | Model-agnostic using SHAP Kernel regression. | Any black-box model | Any model with a `predict` function. |
| `DeepExplainer` | Implements Deep SHAP (DeepLIFT) [shap/__init__.py:109](). | Neural networks | TensorFlow, PyTorch. |
| `LinearExplainer` | Optimized for linear models [shap/__init__.py:115](). | Linear regression | scikit-learn linear models. |
| `GradientExplainer` | Uses Expected Gradients [shap/__init__.py:113](). | Differentiable models | TensorFlow, PyTorch. |
| `PartitionExplainer` | Uses Owen values for hierarchical features. | Correlated features | Tabular, Text, Image. |

Sources: [README.md:54-66](), [shap/__init__.py:7-19](), [docs/api.rst:30-41]()

## Explanation Objects

The `Explanation` class is the standard output container for SHAP results [shap/_explanation.py:3](). It stores attributions and metadata required for downstream plotting.

### Explanation Structure

```mermaid
classDiagram
    class Explanation {
        +values : np.ndarray
        +base_values : np.ndarray
        +data : np.ndarray
        +feature_names : list
        +__getitem__(indices)
    }
    
    class Cohorts {
        +cohorts : dict
    }
    
    Explanation -- Cohorts
```

An `Explanation` object contains:
- `.values`: The SHAP values (feature attributions) [notebooks/api_examples/migrating-to-new-api.ipynb:106-112]().
- `.base_values`: The expected value of the model output (reference) [notebooks/api_examples/migrating-to-new-api.ipynb:114-115]().
- `.data`: The original input data being explained [notebooks/api_examples/migrating-to-new-api.ipynb:117-119]().
- Metadata like `feature_names` and `clustering` for hierarchical visualizations.

Sources: [shap/__init__.py:3](), [notebooks/api_examples/migrating-to-new-api.ipynb:103-138]()

## Masking System

Maskers define how to "hide" features by replacing them with background values [docs/api.rst:77-96]().

*   **`Independent`**: Samples features independently from a background dataset [docs/api.rst:87]().
*   **`Partition`**: Handles feature correlations using a hierarchical clustering tree [docs/api.rst:88]().
*   **`Text`**: Specialized for NLP, masking tokens using a tokenizer [docs/api.rst:94]().
*   **`Image`**: Masks pixels or super-pixels in image data [docs/api.rst:95]().

Sources: [docs/api.rst:77-96](), [shap/utils/__init__.py:131]()

## Visualization System

SHAP provides a variety of plots to visualize explanations [shap/__init__.py:52-68]().

| Plot Type | Purpose | Level |
|-----------|---------|-------|
| `waterfall` | Visualizes the contribution of each feature to a single prediction [README.md:70](). | Local |
| `force` | Interactive plot showing how features "push" the prediction [README.md:81](). | Local/Global |
| `beeswarm` | Summary of feature impacts across the whole dataset [README.md:115](). | Global |
| `scatter` | Shows the effect of a single feature across all samples [README.md:103](). | Global |
| `bar` | Global feature importance based on mean absolute SHAP values [README.md:125](). | Global |
| `text` | Visualizes attributions for NLP models [README.md:148](). | Local |

Sources: [README.md:70-148](), [shap/__init__.py:52-68]()

## API Usage Pattern

The standard workflow involves initializing an explainer and calling it on data to produce an `Explanation` object.

```python
import shap
import xgboost

# 1. Data and Model
X, y = shap.datasets.california()
model = xgboost.XGBRegressor().fit(X, y)

# 2. Explainer Initialization
explainer = shap.Explainer(model) # Automatically selects TreeExplainer [README.md:66]

# 3. Compute SHAP values
explanation = explainer(X) # Returns shap.Explanation object [notebooks/api_examples/migrating-to-new-api.ipynb:128]

# 4. Visualize
shap.plots.beeswarm(explanation) # [README.md:115]
```

Sources: [README.md:56-71](), [notebooks/api_examples/migrating-to-new-api.ipynb:128-138]()

---

