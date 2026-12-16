# Page: Overview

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

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shap/_explanation.py](shap/_explanation.py)
- [shap/explainers/_additive.py](shap/explainers/_additive.py)
- [shap/explainers/_exact.py](shap/explainers/_exact.py)
- [shap/explainers/_explainer.py](shap/explainers/_explainer.py)
- [shap/explainers/_partition.py](shap/explainers/_partition.py)
- [shap/explainers/_permutation.py](shap/explainers/_permutation.py)
- [shap/maskers/__init__.py](shap/maskers/__init__.py)
- [shap/maskers/_fixed_composite.py](shap/maskers/_fixed_composite.py)
- [shap/maskers/_output_composite.py](shap/maskers/_output_composite.py)
- [shap/maskers/_tabular.py](shap/maskers/_tabular.py)
- [shap/utils/__init__.py](shap/utils/__init__.py)
- [shap/utils/_general.py](shap/utils/_general.py)
- [shap/utils/_masked_model.py](shap/utils/_masked_model.py)
- [tests/test_explanation.py](tests/test_explanation.py)
- [tests/utils/test_general.py](tests/utils/test_general.py)

</details>



This page documents the fundamental architecture and key components of the SHAP library. It provides an overview of how the core systems interact to enable model explanation. This document focuses on the underlying structure rather than the specific algorithms; for details on individual explanation methods, see the dedicated pages like [Tree-based Explainers](#3) or [Model-agnostic Explainers](#5).

## Architecture Overview

SHAP's architecture is built around a central design that separates the explanation process into distinct components, allowing for extensibility while maintaining a consistent interface.

```mermaid
graph TD
    subgraph "Core Components"
        Explainer["Explainer Base Class"]
        Explanation["Explanation Object"]
        Masker["Masker System"]
        Model["Model Wrapper"]
    end

    subgraph "Algorithm-Specific Explainers"
        Tree["TreeExplainer"]
        Kernel["KernelExplainer"]
        Partition["PartitionExplainer"]
        Deep["DeepExplainer"]
        Linear["LinearExplainer"]
        Permutation["PermutationExplainer"]
        Exact["ExactExplainer"]
        Additive["AdditiveExplainer"]
    end

    Explainer --> Tree
    Explainer --> Kernel
    Explainer --> Partition
    Explainer --> Deep
    Explainer --> Linear
    Explainer --> Permutation
    Explainer --> Exact
    Explainer --> Additive

    Explainer -- "uses" --> Masker
    Explainer -- "uses" --> Model
    Explainer -- "produces" --> Explanation
```

Sources:
- [shap/explainers/_explainer.py:22-28]()
- [shap/_explanation.py:96-106]()

## Explainer Base Class

The `Explainer` class serves as the primary interface to the SHAP library and forms the foundation for all explanation algorithms. It handles:

1. Processing model inputs and maskers [shap/explainers/_explainer.py:97-133]()
2. Automatic algorithm selection based on model and data type [shap/explainers/_explainer.py:174-202]()
3. Dispatching to specific algorithm implementations [shap/explainers/_explainer.py:212-290]()
4. Managing common explanation functionality and serialization [shap/explainers/_explainer.py:22-48]()

For details, see [Explainer Base Class](#2.1).

```mermaid
classDiagram
    class Explainer {
        +model: Any
        +masker: Any
        +link: function
        +feature_names: list
        +__init__(model, masker, link, algorithm)
        +__call__(*args) Explanation
        +explain_row(*row_args) dict
    }
    
    Explainer <|-- TreeExplainer
    Explainer <|-- KernelExplainer
    Explainer <|-- PartitionExplainer
    Explainer <|-- DeepExplainer
    Explainer <|-- LinearExplainer
    Explainer <|-- PermutationExplainer
    Explainer <|-- ExactExplainer
    Explainer <|-- AdditiveExplainer
    
    note for Explainer "shap.explainers._explainer.Explainer"
```

Sources:
- [shap/explainers/_explainer.py:22-150]()
- [shap/explainers/_partition.py:17-18]()
- [shap/explainers/_permutation.py:16-17]()
- [shap/explainers/_exact.py:24-25]()
- [shap/explainers/_additive.py:10-11]()

## Explanation Objects

The `Explanation` class is a core data structure that holds SHAP values and provides a rich interface for manipulating them. It implements a custom data model that supports NumPy-style operations and advanced slicing.

For details, see [Explanation Objects](#2.2).

```mermaid
classDiagram
    class Explanation {
        +values: npt.NDArray
        +base_values: npt.NDArray
        +data: npt.NDArray
        +feature_names: Alias
        +op_history: list~OpHistoryItem~
        +__init__(values, base_values, data)
        +__getitem__(item) Explanation
        +abs() Explanation
    }
    
    class OpHistoryItem {
        +name: str
        +prev_shape: tuple
        +args: tuple
    }
    
    Explanation "1" *-- "many" OpHistoryItem : tracks
    
    note for Explanation "shap._explanation.Explanation"
```

Sources:
- [shap/_explanation.py:28-37]()
- [shap/_explanation.py:96-125]()
- [shap/_explanation.py:180-200]()

## Masking System

The masking system is responsible for "hiding" features by replacing them with background values. This defines how features are perturbed when calculating SHAP values for different data types.

For details, see [Masking System](#2.3).

| Masker Type | File Reference | Purpose |
|-------------|----------------|---------|
| `Independent` | [shap/maskers/_tabular.py:16-108]() | Treats tabular features as independent by integrating over background data. |
| `Partition` | [shap/explainers/_partition.py:49-138]() | Respects feature correlations using hierarchical clustering. |
| `FixedComposite` | [shap/maskers/_fixed_composite.py:7-40]() | Outputs both masked and original data as a pair. |
| `Tabular` | [shap/maskers/_tabular.py:16-44]() | Base class for tabular data masking with support for background sampling. |

Sources:
- [shap/maskers/_tabular.py:16-108]()
- [shap/maskers/_fixed_composite.py:7-40]()

## MaskedModel: Bridging Models and Maskers

A crucial component connecting the explainer, model, and masker is the `MaskedModel` utility class. It combines a model and masker to create a binary set function that can be called to mask out any set of inputs.

```mermaid
graph TD
    subgraph "MaskedModel [shap.utils._masked_model.MaskedModel]"
        MM_Call["__call__(masks)"]
        MM_Full["_full_masking_call()"]
        MM_Delta["_delta_masking_call()"]
    end
    
    subgraph "Components"
        Model["model [shap.models.Model]"]
        Masker["masker [shap.maskers.Masker]"]
    end
    
    MM_Call --> MM_Full
    MM_Call --> MM_Delta
    MM_Full -- "invokes" --> Masker
    MM_Full -- "evaluates" --> Model
```

Sources:
- [shap/utils/_masked_model.py:11-51]()
- [shap/utils/_masked_model.py:53-67]()
- [shap/utils/_masked_model.py:69-145]()

The `MaskedModel` class plays a critical role in performance optimization by tracking which inputs vary from the background and supporting delta masking for efficiency [shap/utils/_masked_model.py:12-18](). It is used extensively by explainers like `PermutationExplainer` [shap/explainers/_permutation.py:145]() and `ExactExplainer` [shap/explainers/_exact.py:134]().

Sources:
- [shap/utils/_masked_model.py:11-67]()
- [shap/explainers/_permutation.py:145-146]()
- [shap/explainers/_exact.py:134-135]()

---

# Page: Explainer Base Class

# Explainer Base Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shap/explainers/_additive.py](shap/explainers/_additive.py)
- [shap/explainers/_exact.py](shap/explainers/_exact.py)
- [shap/explainers/_explainer.py](shap/explainers/_explainer.py)
- [shap/explainers/_partition.py](shap/explainers/_partition.py)
- [shap/explainers/_permutation.py](shap/explainers/_permutation.py)
- [shap/maskers/_tabular.py](shap/maskers/_tabular.py)
- [shap/models/_transformers_pipeline.py](shap/models/_transformers_pipeline.py)
- [shap/utils/_masked_model.py](shap/utils/_masked_model.py)
- [tests/explainers/conftest.py](tests/explainers/conftest.py)
- [tests/explainers/test_explainer.py](tests/explainers/test_explainer.py)
- [tests/explainers/test_partition.py](tests/explainers/test_partition.py)
- [tests/models/test_teacher_forcing_logits.py](tests/models/test_teacher_forcing_logits.py)
- [tests/models/test_text_generation.py](tests/models/test_text_generation.py)

</details>



The Explainer Base Class is the foundation of SHAP's explanation system, providing a unified interface for all algorithm-specific explainers. It serves as an abstract base class that handles common functionality like model wrapping, masker initialization, and result processing, while delegating algorithm-specific logic to its subclasses.

## Overview and Role in SHAP Architecture

The `Explainer` class, defined in `shap/explainers/_explainer.py`, sits at the core of SHAP's architecture. It inherits from `Serializable` [shap/explainers/_explainer.py:22]() and serves as the primary entry point for users. It connects all key components of the system, orchestrating the interaction between models, maskers, and explanation algorithms.

### Code Entity Relationship Diagram

This diagram bridges the conceptual "Explainer" with the specific classes and file entities that implement the system.

```mermaid
classDiagram
    class Explainer {
        <<shap.explainers._explainer.Explainer>>
        +model: Any
        +masker: Any
        +link: Callable
        +__init__(model, masker, link, algorithm, ...)
        +__call__(*args, max_evals, ...)
        +explain_row(*row_args, ...)
        +save(out_file)
    }
    
    class Serializable {
        <<shap._serializable.Serializable>>
    }

    class MaskedModel {
        <<shap.utils._masked_model.MaskedModel>>
        +model
        +masker
        +__call__(masks)
    }

    Explainer --|> Serializable : inherits
    Explainer ..> MaskedModel : creates in explain_row()
    
    Explainer <|-- TreeExplainer : shap.explainers._tree
    Explainer <|-- PermutationExplainer : shap.explainers._permutation
    Explainer <|-- PartitionExplainer : shap.explainers._partition
    Explainer <|-- ExactExplainer : shap.explainers._exact
    Explainer <|-- AdditiveExplainer : shap.explainers._additive
```

Sources: [shap/explainers/_explainer.py:22-48](), [shap/utils/_masked_model.py:11-22](), [shap/explainers/_partition.py:17-19](), [shap/explainers/_permutation.py:16-18]()

## Initialization and Algorithm Selection

The `Explainer` constructor `__init__` implements a factory-like pattern to select the appropriate subclass based on the `algorithm` parameter and input types [shap/explainers/_explainer.py:37-48]().

### Algorithm Selection Logic

The algorithm selection process follows these steps:
1. If `algorithm` is specified (e.g., "tree", "permutation"), the constructor attempts to return an instance of that specific subclass [shap/explainers/_explainer.py:77-85]().
2. If `algorithm="auto"`, SHAP attempts to select the optimal algorithm:
   - For tree-based models (XGBoost, LightGBM, CatBoost): `TreeExplainer` [shap/explainers/_explainer.py:202-210]().
   - For linear models: `LinearExplainer` [shap/explainers/_explainer.py:223-228]().
   - For additive models (like EBM): `AdditiveExplainer` [shap/explainers/_explainer.py:231-235]().
   - For other models with a small number of features: `ExactExplainer` [shap/explainers/_explainer.py:251-255]().
   - For models with a `Partition` masker: `PartitionExplainer` [shap/explainers/_explainer.py:246-249]().
   - Default fallback: `PermutationExplainer` [shap/explainers/_explainer.py:257-260]().

Sources: [shap/explainers/_explainer.py:37-265]()

## Masker Processing and Model Wrapping

The `Explainer` intelligently processes different types of masker inputs to ensure they conform to the SHAP `Masker` interface.

| Input Type | Resulting Masker Entity | Implementation Logic |
|:---|:---|:---|
| `pd.DataFrame` / `np.ndarray` | `Independent` or `Partition` | [shap/explainers/_explainer.py:102-108]() |
| `transformers.Tokenizer` | `Text` | [shap/explainers/_explainer.py:109-116]() |
| `list` or `tuple` | `Composite` | [shap/explainers/_explainer.py:117-118]() |
| `dict` with "mean" | `Independent` | [shap/explainers/_explainer.py:119-120]() |

### Model Wrapping Logic
If the model is a `transformers.pipelines.Pipeline`, the explainer extracts the internal model and tokenizer to wrap them in a `shap.models.TransformersPipeline` or `shap.models.TeacherForcing` model [shap/explainers/_explainer.py:136-147]().

Sources: [shap/explainers/_explainer.py:101-156]()

## Explanation Workflow

The main explanation workflow is implemented in the `__call__` method [shap/explainers/_explainer.py:294](). This method handles data normalization, batching, and progress reporting before delegating to `explain_row`.

### Data Flow from Input to Explanation

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        User["User calls explainer(X)"]
    end

    subgraph "Code Entity Space"
        Call["Explainer.__call__"]
        Row["Explainer.explain_row"]
        MM["shap.utils.MaskedModel"]
        Algo["Algorithm Logic (e.g. Permutation)"]
        Exp["shap.Explanation"]
    end

    User --> Call
    Call --> Row
    Row --> MM
    MM -- "Perturbs features" --> Algo
    Algo -- "Calculates phi" --> Row
    Row -- "Returns dict" --> Call
    Call -- "Aggregates" --> Exp
```

The `explain_row` method is the primary abstract method implemented by subclasses:
- **PermutationExplainer**: Iterates through permutations using `MaskedModel` [shap/explainers/_permutation.py:132-145]().
- **PartitionExplainer**: Uses a recursive Owen value calculation over a clustering tree [shap/explainers/_partition.py:18-33]().
- **ExactExplainer**: Uses Gray codes to evaluate all $2^n$ coalitions [shap/explainers/_exact.py:25-33]().

Sources: [shap/explainers/_explainer.py:294-476](), [shap/explainers/_permutation.py:132-165](), [shap/explainers/_partition.py:17-37](), [shap/explainers/_exact.py:121-134]()

## The MaskedModel Utility

A critical internal component used by the base `Explainer` (and most model-agnostic subclasses) is `shap.utils.MaskedModel` [shap/utils/_masked_model.py:11]().

It serves as a wrapper that combines:
1. The **Model** to be explained [shap/utils/_masked_model.py:23]().
2. The **Masker** used to hide features [shap/utils/_masked_model.py:24]().
3. The **Current Input** sample being explained [shap/utils/_masked_model.py:27]().

`MaskedModel` optimizes evaluations by tracking `invariants` (features that don't change relative to the background) to avoid redundant model calls [shap/utils/_masked_model.py:30-35](). It also supports "delta masking," which allows maskers to update only the changed features between sequential evaluations [shap/utils/_masked_model.py:56-57]().

Sources: [shap/utils/_masked_model.py:11-57](), [shap/maskers/_tabular.py:117-136]()

## Serialization

The `Explainer` class inherits from `Serializable` and provides a standard `save` and `load` interface [shap/explainers/_explainer.py:503-528]().

- **`save(out_file, ...)`**: Uses a `Serializer` to write the explainer state, including the model and masker, to a persistent format [shap/explainers/_explainer.py:503-514]().
- **`load(in_file, ...)`**: Uses a `Deserializer` to reconstruct the explainer object and its internal components [shap/explainers/_explainer.py:516-528]().

Sources: [shap/explainers/_explainer.py:503-528](), [shap/_serializable.py:13]()

---

# Page: Explanation Objects

# Explanation Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shap/__init__.py](shap/__init__.py)
- [shap/_explanation.py](shap/_explanation.py)
- [shap/datasets.py](shap/datasets.py)
- [tests/test_explanation.py](tests/test_explanation.py)

</details>



## Purpose and Scope

This document details the `Explanation` class, which serves as the core data container in SHAP. Explanation objects encapsulate SHAP values along with associated metadata such as base values, input data, and feature names. They act as a standardized output format for all SHAP explainers and provide a unified interface for downstream operations including visualization and analysis.

For information about how explainers generate these objects, see [Explainer Base Class](2.1). For information about the masking system that generates the perturbations used to create explanations, see [Masking System](2.3).

## Structure and Design

The `Explanation` class is implemented as a sliceable set of parallel arrays that maintain alignment during operations. It employs a metaclass pattern to enable both instance methods and class-level operation chaining via the `OpChain` utility.

### Code Entity Space Mapping

The following diagram maps the high-level concepts of an explanation to the specific Python classes and attributes that implement them.

```mermaid
classDiagram
    class MetaExplanation {
        <<metaclass>>
        +__getitem__(item) OpChain
        +abs OpChain
        +argsort OpChain
        +flip OpChain
        +sum OpChain
        +mean OpChain
    }
    
    class Explanation {
        +values: npt.NDArray
        +base_values: Obj
        +data: list
        +feature_names: Alias
        +output_names: Alias
        +op_history: list[OpHistoryItem]
        +compute_time: float
        +__getitem__(item)
        +abs()
        +mean(axis)
        +sum(axis, grouping)
        +hstack(other)
        +cohorts(cohorts)
    }
    
    class Slicer {
        +__getitem__(item)
    }
    
    class OpChain {
        +_ops: list
        +apply(obj)
        +__call__(*args, **kwargs)
    }
    
    class OpHistoryItem {
        +name: str
        +prev_shape: tuple
        +args: tuple
        +kwargs: dict
    }
    
    class Cohorts {
        +cohorts: dict[str, Explanation]
        +__getattr__(name)
    }
    
    MetaExplanation <|-- Explanation : uses as metaclass
    Explanation "1" *-- "1" Slicer : internal _s [shap/_explanation.py:180]
    Explanation "1" *-- "n" OpHistoryItem : tracks [shap/_explanation.py:126]
    Explanation ..> OpChain : produces via MetaExplanation [shap/_explanation.py:42]
    Explanation ..> Cohorts : produces via .cohorts() [shap/_explanation.py:694]
```

Sources: [shap/_explanation.py:29-126](), [shap/_explanation.py:180-193](), [shap/utils/_general.py:280-334]()

## Core Components

### Key Properties

An `Explanation` object contains several key properties that can be accessed directly. Many of these are wrapped in `slicer.Obj` or `slicer.Alias` to ensure that when the `Explanation` is sliced, the metadata is sliced accordingly.

| Property | Description | Implementation |
|----------|-------------|----------------|
| `.values` | The SHAP values (feature attributions). | `npt.NDArray` [shap/_explanation.py:110]() |
| `.base_values` | The expected value of the model output (E[f(x)]). | `slicer.Obj` [shap/_explanation.py:173-179]() |
| `.data` | The original input features for the instances being explained. | `list` / `np.ndarray` [shap/_explanation.py:183]() |
| `.feature_names` | Names of the input features. | `slicer.Alias` [shap/_explanation.py:145-152]() |
| `.output_names` | Names for model outputs (e.g., class labels). | `slicer.Alias` [shap/_explanation.py:154-161]() |
| `.op_history` | A list of transformations applied to this object. | `list[OpHistoryItem]` [shap/_explanation.py:126]() |

Sources: [shap/_explanation.py:108-193](), [shap/_explanation.py:245-298]()

### Operation History

Each `Explanation` object maintains an operation history in its `op_history` attribute. This tracks operations like `.abs`, `.mean()`, or slicing, allowing for full provenance of the data.

```python
# Defined in shap/_explanation.py:29-37
@dataclass
class OpHistoryItem:
    name: str
    prev_shape: tuple[int, ...]
    args: tuple[Any, ...] = ()
    kwargs: dict[str, Any] = field(default_factory=dict)
    collapsed_instances: bool = False
```

Sources: [shap/_explanation.py:29-37](), [tests/test_explanation.py:130-154]()

## Data Flow and Operation System

The `Explanation` class employs a sophisticated data handling system that uses the `Slicer` library for parallel array manipulation.

```mermaid
flowchart LR
    subgraph "Input Space"
        Values["values (SHAP)"]
        Data["data (Features)"]
        Base["base_values"]
    end
    
    subgraph "Code Entity: Explanation Object"
        SlicerObj["Slicer (self._s)"]
        OpHistory["op_history"]
    end
    
    subgraph "Transformation (OpChain)"
        Abs[".abs"]
        Mean[".mean(0)"]
        Slice["[0:5]"]
    end
    
    Values & Data & Base --> SlicerObj
    SlicerObj --> Abs --> Mean --> Slice
    Slice --> Final["New Explanation Object"]
    
    Abs -.-> OpHistory
    Mean -.-> OpHistory
    Slice -.-> OpHistory
```

Sources: [shap/_explanation.py:180-193](), [shap/_explanation.py:312-420](), [shap/utils/_general.py:280-334]()

### Operation Chains (`OpChain`)

The `OpChain` class enables creating templates of chained operations without executing them immediately. This is facilitated by the `MetaExplanation` metaclass, which allows calling `Explanation.abs` (the class) to return an `OpChain` rather than executing an instance method.

*   **Instance Method**: `exp.abs` returns a new `Explanation` with absolute values. [shap/_explanation.py:633]()
*   **Class Property**: `Explanation.abs` returns an `OpChain` representing the `abs` operation. [shap/_explanation.py:46]()

Sources: [shap/_explanation.py:39-95](), [shap/utils/_general.py:280-334]()

## Core Functionality

### Indexing and Slicing

The `__getitem__` method delegates to `self._s.__getitem__(item)`. It handles:
1.  Standard integer/slice indexing.
2.  String-based indexing (using `feature_names` or `output_names`). [shap/_explanation.py:326]()
3.  `OpChain` application. [shap/_explanation.py:314]()
4.  Boolean masking using another `Explanation` object's values. [shap/_explanation.py:318]()

Sources: [shap/_explanation.py:312-420](), [tests/test_explanation.py:98-128]()

### Mathematical Operations

`Explanation` objects support binary operators (`__add__`, `__sub__`, `__mul__`, `__truediv__`). These operations are applied element-wise to the `.values` and `.base_values` arrays, while preserving `.data` where applicable.

Sources: [shap/_explanation.py:454-492](), [tests/test_explanation.py:130-154]()

### Cohort Analysis

The `cohorts` method allows grouping an `Explanation` into multiple sub-explanations.
*   **Automatic**: Passing an integer `n` uses a `DecisionTreeRegressor` to find `n` clusters in the data. [shap/_explanation.py:682]()
*   **Manual**: Passing a dictionary of labels to `Explanation` objects or `OpChain` objects.

The `Cohorts` class (defined in `shap/_explanation.py:851`) acts as a container that dispatches attribute access and method calls to all underlying `Explanation` objects simultaneously.

Sources: [shap/_explanation.py:679-704](), [shap/_explanation.py:851-949](), [tests/test_explanation.py:173-219]()

## Technical Implementation Notes

### Square Array Ambiguity
When an `Explanation` contains a square array (e.g., 5 samples and 5 features), indexing becomes ambiguous. The implementation gives higher priority to `axis=1` for `feature_names` in square arrays to align with the standard `(samples, features)` convention.

Sources: [shap/_explanation.py:145-152](), [tests/test_explanation.py:98-128]()

### Multi-Output Detection
The `compute_output_dims` function [shap/_explanation.py:775]() determines which dimensions of the `values` array correspond to model outputs versus features. This is critical for slicing multi-class explanations where the shape might be `(samples, features, classes)`.

Sources: [shap/_explanation.py:137](), [shap/_explanation.py:775-807]()

---

# Page: Masking System

# Masking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shap/explainers/_additive.py](shap/explainers/_additive.py)
- [shap/explainers/_exact.py](shap/explainers/_exact.py)
- [shap/explainers/_explainer.py](shap/explainers/_explainer.py)
- [shap/explainers/_partition.py](shap/explainers/_partition.py)
- [shap/explainers/_permutation.py](shap/explainers/_permutation.py)
- [shap/maskers/__init__.py](shap/maskers/__init__.py)
- [shap/maskers/_fixed.py](shap/maskers/_fixed.py)
- [shap/maskers/_fixed_composite.py](shap/maskers/_fixed_composite.py)
- [shap/maskers/_image.py](shap/maskers/_image.py)
- [shap/maskers/_masker.py](shap/maskers/_masker.py)
- [shap/maskers/_output_composite.py](shap/maskers/_output_composite.py)
- [shap/maskers/_tabular.py](shap/maskers/_tabular.py)
- [shap/models/_model.py](shap/models/_model.py)
- [shap/utils/__init__.py](shap/utils/__init__.py)
- [shap/utils/_general.py](shap/utils/_general.py)
- [shap/utils/_masked_model.py](shap/utils/_masked_model.py)
- [tests/maskers/test_composite.py](tests/maskers/test_composite.py)
- [tests/maskers/test_fixed.py](tests/maskers/test_fixed.py)
- [tests/maskers/test_fixed_composite.py](tests/maskers/test_fixed_composite.py)
- [tests/maskers/test_image.py](tests/maskers/test_image.py)
- [tests/maskers/test_masker.py](tests/maskers/test_masker.py)
- [tests/maskers/test_masker_with_explainers.py](tests/maskers/test_masker_with_explainers.py)
- [tests/maskers/test_output_composite.py](tests/maskers/test_output_composite.py)
- [tests/maskers/test_tabular.py](tests/maskers/test_tabular.py)
- [tests/maskers/test_text.py](tests/maskers/test_text.py)
- [tests/utils/test_general.py](tests/utils/test_general.py)

</details>



The SHAP Masking System is a core component of the SHAP library that enables feature attribution by defining how features are perturbed when computing Shapley values. It acts as a bridge between explainers and the underlying models, providing a consistent interface for handling different data types (tabular, text, images) during the explanation process. This page documents the architecture, functionality, and implementation details of the masking system.

For information about Explanation Objects that store the results from masking operations, see [Explanation Objects](#2.2).

## Core Concepts

In SHAP, a "masker" defines how to hide or replace certain features when generating explanations. Masking is a fundamental operation that allows SHAP to measure the impact of different feature combinations on model outputs. When features are "masked out", they are typically replaced with values from a background dataset or other meaningful defaults.

Key concepts of the masking system include:

1.  **Masking Operation**: The process of replacing certain features with background values.
2.  **Background Data**: Reference values used when features are masked out.
3.  **Feature Coalitions**: Groups of features that are masked or unmasked together.
4.  **Hierarchical Clustering**: Organizing features into natural groups for more informative explanations.
5.  **Delta Masking**: An optimization technique to avoid redundant model evaluations.

```mermaid
flowchart TD
    subgraph "Masking System Core Concepts"
        A["Input Data"] --> B["shap.maskers.Masker"]
        C["Background Data"] --> B
        B --> D["Masked Data"]
        D --> E["shap.models.Model"]
        E --> F["Output"]
        
        B -- "Determines how\nfeatures are replaced" --> G["Masking Strategy"]
        G -- "Simple replacement" --> H["shap.maskers.Independent"]
        G -- "Structure-aware" --> I["shap.maskers.Partition"]
        G -- "Token-based" --> J["shap.maskers.Text"]
        G -- "Pixel-based" --> K["shap.maskers.Image"]
    end
```

Sources: [shap/explainers/_explainer.py:57-69](), [shap/utils/_masked_model.py:11-18]()

## Masker Architecture

The masking system is built around the base `Masker` class with specialized implementations for different data types. Every masker implements a common interface that explainers can use regardless of the data type being explained.

### Base Masker Interface

All maskers implement a common calling interface via `__call__`. This consistent interface allows explainers to work with any type of data without needing to know the specific details of how features are masked.

```mermaid
classDiagram
    class Masker {
        <<Abstract>>
        +__call__(mask, x)
        +shape(x)
        +mask_shapes(x)
        +feature_names(x)
        +invariants(x)
        +clustering
    }
    
    class Tabular {
        +__init__(data, max_samples, clustering)
        +invariants(x)
        +supports_delta_masking
    }
    
    class Text {
        +tokenizer
        +mask_token
        +collapse_mask_token
    }
    
    class Image {
        +mask_value
        +blur_kernel
        +inpaint()
    }
    
    Masker <|-- Tabular
    Masker <|-- Text
    Masker <|-- Image
    Tabular <|-- Independent
    Tabular <|-- Partition
    
    class Independent {
        +__init__(data, max_samples)
    }
    
    class Partition {
        +__init__(data, max_samples, clustering)
        +clustering
    }
```

Sources: [shap/maskers/_masker.py:5-10](), [shap/maskers/_tabular.py:16-108](), [shap/maskers/_image.py:19-74]()

## Masker Types

### Tabular Masker
The `Tabular` masker handles tabular data by integrating over a background dataset. It supports `Independent` masking (standard Shapley) and `Partition` masking (Owen values via hierarchical clustering). It also implements `invariants` to detect features that do not vary from the background, allowing the `MaskedModel` to skip redundant evaluations.

Sources: [shap/maskers/_tabular.py:19-108](), [shap/maskers/_tabular.py:159-165]()

### Text Masker
The `Text` masker handles NLP data. It wraps a tokenizer and supports masking specific tokens or spans. It can collapse consecutive mask tokens and handles prefix/suffix tokens (like `[CLS]` or `[SEP]`) automatically.

Sources: [shap/maskers/_text.py:16-110](), [tests/maskers/test_text.py:19-55]()

### Image Masker
The `Image` masker supports various masking strategies:
*   **Blurring**: Replaces regions with a blurred version of the original image using `cv2.blur`.
*   **Inpainting**: Uses `cv2.inpaint` (Telea or Navier-Stokes) to fill masked regions.
*   **Constant**: Replaces regions with a fixed background color or image.

It automatically builds a partition tree for the image based on axis-aligned splits to enable hierarchical explanations.

Sources: [shap/maskers/_image.py:19-64](), [shap/maskers/_image.py:135-150]()

### Composite Maskers
*   **FixedComposite**: Wraps a masker to output both the masked data and the original arguments as a pair.
*   **Composite**: Handles multiple inputs by applying different maskers to different parts of the model input.

Sources: [shap/maskers/_fixed_composite.py:7-50](), [shap/explainers/_explainer.py:117-118]()

## Integration via MaskedModel

The `MaskedModel` class is the primary utility that bridges the gap between the `Explainer`, the `Masker`, and the `Model`. It creates a binary set function $f(S)$ where $S$ is a subset of features.

### Delta Masking Optimization
`MaskedModel` implements "delta masking," which allows maskers to update only the features that have changed since the last call. This is encoded using a special integer array where positive values represent toggling a feature.

```python
# Delta masking logic in MaskedModel
if getattr(self.masker, "supports_delta_masking", False):
    return self._delta_masking_call(masks, zero_index=zero_index, batch_size=batch_size)
```

Sources: [shap/utils/_masked_model.py:11-27](), [shap/utils/_masked_model.py:54-67]()

### Data Flow in MaskedModel
1.  **Initialization**: Receives model, masker, link function, and the current row `*args`.
2.  **Invariants**: Calls `masker.invariants(*args)` to identify features that match the background.
3.  **Call**: Receives a binary mask.
4.  **Masking**: Calls `masker(mask, *args)` to generate perturbed samples.
5.  **Model Eval**: Passes perturbed samples to `self.model(*joined_masked_inputs)`.
6.  **Link**: Applies the link function (e.g., `logit`) to the model outputs.

Sources: [shap/utils/_masked_model.py:22-51](), [shap/utils/_masked_model.py:141-150]()

## Implementation in Explainers

When an `Explainer` is initialized, it dispatches to the correct masker based on the input data type.

| Input Type | Default Masker | Logic |
| :--- | :--- | :--- |
| `pd.DataFrame` | `Independent` / `Partition` | [shap/explainers/_explainer.py:102-108]() |
| `Tokenizer` | `Text` | [shap/explainers/_explainer.py:109-116]() |
| `list` of maskers | `Composite` | [shap/explainers/_explainer.py:117-118]() |

### Exact and Partition Explainers
These explainers rely heavily on the masker's structure:
*   **ExactExplainer**: Uses Gray codes to minimize the number of feature flips when iterating through all $2^n$ combinations.
*   **PartitionExplainer**: Uses the `masker.clustering` attribute to traverse a partition tree, computing Owen values recursively.

Sources: [shap/explainers/_exact.py:87-89](), [shap/explainers/_partition.py:117-120]()

## Diagram: Natural Language to Code Entity Mapping

This diagram maps conceptual masking tasks to the specific classes and methods that handle them in the codebase.

```mermaid
flowchart LR
    subgraph "Conceptual Task"
        T1["Hide Tabular Feature"]
        T2["Blur Image Region"]
        T3["Replace Text Token"]
        T4["Optimize Evaluations"]
    end

    subgraph "Code Entity Space"
        C1["shap.maskers.Tabular.__call__"]
        C2["shap.maskers.Image.blur_kernel"]
        C3["shap.maskers.Text.mask_token"]
        C4["shap.utils.MaskedModel._delta_masking_call"]
    end

    T1 --> C1
    T2 --> C2
    T3 --> C3
    T4 --> C4
```

Sources: [shap/maskers/_tabular.py:109](), [shap/maskers/_image.py:61](), [shap/maskers/_text.py:23](), [shap/utils/_masked_model.py:193]()

## Performance Considerations

1.  **Background Size**: The `Tabular` masker subsamples background data to `max_samples` (default 100) to keep the number of model evaluations per mask manageable.
2.  **Linearization**: `MaskedModel` can linearize the link function to maintain additivity when using a non-linear link with multiple background samples.
3.  **Immutable Outputs**: Maskers like `Image` set `self.immutable_outputs = True` to signal that their returned arrays won't be modified, allowing `MaskedModel` to skip defensive deep copies.

Sources: [shap/maskers/_tabular.py:19-32](), [shap/utils/_masked_model.py:147-150](), [shap/maskers/_image.py:73-74]()

---

# Page: Tree-based Explainers

# Tree-based Explainers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shap/cext/_cext.cc](shap/cext/_cext.cc)
- [shap/cext/_cext_gpu.cc](shap/cext/_cext_gpu.cc)
- [shap/cext/_cext_gpu.cu](shap/cext/_cext_gpu.cu)
- [shap/cext/gpu_treeshap.h](shap/cext/gpu_treeshap.h)
- [shap/cext/tree_shap.h](shap/cext/tree_shap.h)
- [shap/explainers/_gpu_tree.py](shap/explainers/_gpu_tree.py)
- [shap/explainers/_linear.py](shap/explainers/_linear.py)
- [shap/explainers/_tree.py](shap/explainers/_tree.py)
- [tests/explainers/test_gpu_tree.py](tests/explainers/test_gpu_tree.py)
- [tests/explainers/test_linear.py](tests/explainers/test_linear.py)
- [tests/explainers/test_tree.py](tests/explainers/test_tree.py)

</details>



Tree-based explainers are a specialized component of the SHAP library that provide fast and exact computation of SHAP values for tree ensemble models. Unlike model-agnostic explainers (see [Model-agnostic Explainers](#5)), tree-based explainers leverage the specific structure of tree models to efficiently compute SHAP values, resulting in significantly faster explanations.

## Overview

The Tree SHAP algorithm computes exact SHAP values for tree-based models by efficiently traversing the tree structure. This enables exact computation of Shapley values in polynomial time rather than the exponential time required by model-agnostic approaches.

```mermaid
flowchart TB
    subgraph "SHAP Library"
        Explainer["Explainer (Base Class)"]
        
        subgraph "Tree-based Explainers"
            TreeExplainer["TreeExplainer"]
            GPUTreeExplainer["GPUTreeExplainer"]
            TreeExplainer --> GPUTreeExplainer
        end
        
        subgraph "Other Explainers"
            KernelExplainer["KernelExplainer"]
            LinearExplainer["LinearExplainer"]
            DeepExplainer["DeepExplainer"]
        end
        
        Explainer --> TreeExplainer
        Explainer --> KernelExplainer
        Explainer --> LinearExplainer
        Explainer --> DeepExplainer
    end
    
    subgraph "Tree-based Models"
        XGBoost["XGBoost"]
        LightGBM["LightGBM"]
        CatBoost["CatBoost"]
        ScikitLearn["Scikit-learn Trees"]
        PySpark["PySpark Trees"]
        Other["Other Tree Models"]
    end
    
    TreeExplainer -.- XGBoost
    TreeExplainer -.- LightGBM
    TreeExplainer -.- CatBoost
    TreeExplainer -.- ScikitLearn
    TreeExplainer -.- PySpark
    TreeExplainer -.- Other
```

Sources: [shap/explainers/_tree.py:115-183](), [shap/explainers/_explainer.py:1-50]()

## Key Concepts

### TreeExplainer Class

The `TreeExplainer` class is the main implementation of Tree SHAP. It accepts tree-based models from various libraries and efficiently computes SHAP values by analyzing the tree structure and tracking paths taken by instances. For details, see [TreeExplainer](#3.1).

```mermaid
classDiagram
    class Explainer {
        +__init__(model, masker)
        +__call__(X)
        +shap_values(X)
    }
    
    class TreeExplainer {
        +model: TreeEnsemble
        +feature_perturbation: str
        +expected_value: float/list
        +__init__(model, data, model_output, feature_perturbation)
        +shap_values(X, tree_limit, approximate)
        +shap_interaction_values(X)
    }
    
    class GPUTreeExplainer {
        +shap_values(X, tree_limit, approximate)
        +shap_interaction_values(X)
    }
    
    Explainer <|-- TreeExplainer
    TreeExplainer <|-- GPUTreeExplainer
```

Sources: [shap/explainers/_tree.py:115-329](), [shap/explainers/_gpu_tree.py:19-29]()

### Feature Perturbation Modes

Tree SHAP supports different feature perturbation modes that determine how to handle feature dependencies:

- **Tree-path dependent**: (Default when no background data is provided) Uses the tree structure to determine feature importance based on path probabilities recorded in the model [shap/explainers/_tree.py:177-180]().
- **Interventional**: (Default when background data is provided) Breaks feature dependencies using a background dataset, following causal inference rules [shap/explainers/_tree.py:172-176]().

```mermaid
flowchart LR
    start["Feature Perturbation Mode"]
    auto["Auto (default)"]
    tpd["Tree-path dependent"]
    int["Interventional"]
    
    start --> auto
    auto --> hasData{"Background\ndata provided?"}
    hasData -- Yes --> int
    hasData -- No --> tpd
    start --> tpd
    start --> int
    
    subgraph "Characteristics"
        tpdChar["- No background data needed\n- Uses tree structure\n- Fast computation\n- Respects tree dependencies"]
        intChar["- Requires background data\n- Causal interpretation\n- Background samples determine\n  feature distributions"]
    end
    
    tpd -.-> tpdChar
    int -.-> intChar
```

Sources: [shap/explainers/_tree.py:167-195](), [shap/explainers/_tree.py:52-56]()

## Implementation Details

The Tree SHAP implementation utilizes high-level Python code for model parsing and low-level C++/CUDA code for performance:

- **Python layer**: Handles model parsing (e.g., XGBoost, LightGBM), validation, and the `TreeEnsemble` wrapper [shap/explainers/_tree.py:750-850]().
- **C++ extensions**: Provide efficient implementations of core Tree SHAP algorithms in `tree_shap.h` [shap/cext/tree_shap.h:1-20]().
- **CUDA extensions**: Enable GPU acceleration via `_cext_gpu.cu` and `gpu_treeshap.h`. For details, see [GPU Acceleration](#3.2).

```mermaid
flowchart TB
    subgraph "TreeExplainer"
        py["Python Interface"]
        validate["Input Validation"]
        parse["Model Parsing"]
        format["Result Formatting"]
    end
    
    subgraph "Core Algorithm"
        cext["C++ Extension\n(_cext.dense_tree_shap)"]
        gpu["CUDA Extension\n(_cext_gpu.dense_tree_shap)"]
    end
    
    py --> validate
    validate --> parse
    parse --> cext
    parse --> gpu
    cext --> format
    gpu --> format
    
    model[("ML Model\n(XGBoost, LightGBM,\nCatBoost, etc.)")] --> parse
    data[("Input Data\nBackground Data")] --> validate
    format --> results[("SHAP Values")]
```

Sources: [shap/cext/tree_shap.h:32-56](), [shap/cext/_cext.cc:113-142](), [shap/cext/_cext_gpu.cu:173-184]()

## Model Support and Integration

Tree SHAP supports a wide range of tree-based model implementations. The `TreeExplainer` constructor automatically detects the model type and uses the appropriate parser [shap/explainers/_tree.py:149-156]().

| Model Library | Support Level | Native Support | Implementation Note |
|---------------|--------------|----------------|-----------------|
| XGBoost       | Full         | Yes            | Requires XGBoost >= 1.6 [shap/explainers/_tree.py:94-96]() |
| LightGBM      | Full         | Yes            | Supported via internal booster [tests/explainers/test_gpu_tree.py:133-143]() |
| CatBoost      | Full         | Yes            | Supported via `CatBoostPool` [shap/explainers/_gpu_tree.py:34-35]() |
| scikit-learn  | Full         | No             | Covers RandomForest, GradientBoosting, etc. [tests/explainers/test_tree.py:11-14]() |
| PySpark       | Full         | No             | Supported if PySpark is installed [shap/explainers/_tree.py:38-41]() |
| NGBoost       | Full         | No             | Validated via TreeEnsemble [tests/explainers/test_tree.py:180-197]() |

Sources: [shap/explainers/_tree.py:149-156](), [tests/explainers/test_tree.py:47-60]()

## Algorithm Details

The Tree SHAP algorithm works by recursively traversing the tree structure and tracking path weights based on feature splits.

```mermaid
flowchart TD
    subgraph "Tree SHAP Algorithm"
        direction TB
        start["Start with input instance"] --> recursive["Recursively traverse trees"]
        recursive --> track["Track conditional paths"]
        track --> extend["Extend paths with feature conditions"]
        extend --> unwind["Unwind paths when needed"]
        unwind --> compute["Compute feature contributions"]
        compute --> aggregate["Aggregate over all trees"]
        aggregate --> result["Final SHAP values"]
    end
    
    subgraph "Key Data Structures"
        direction LR
        pe["PathElement:\n- feature_index\n- zero_fraction\n- one_fraction\n- pweight"]
        te["TreeEnsemble:\n- children_left/right\n- features\n- thresholds\n- values\n- node_sample_weight"]
    end
    
    recursive -.-> pe
    recursive -.-> te
```

Sources: [shap/cext/tree_shap.h:133-141](), [shap/cext/tree_shap.h:32-56]()

## GPU Acceleration

For large datasets, `GPUTreeExplainer` provides GPU-accelerated computation using CUDA. It extracts tree paths into a format suitable for parallel execution on the device. For details, see [GPU Acceleration](#3.2).

```mermaid
flowchart TB
    start["Input: Instance + Model"] --> convert["Convert to GPU format"]
    convert --> paths["Extract tree paths"]
    paths --> launch["Launch GPU kernels"]
    launch --> compute["Parallel computation of SHAP values"]
    compute --> gather["Gather results"]
    gather --> output["SHAP values"]
    
    subgraph "GPU Memory"
        direction TB
        data["Device vectors\nfor data"]
        tpaths["Tree paths\nrepresentation"]
        results["SHAP values\nbuffer"]
    end
    
    convert -.-> data
    paths -.-> tpaths
    compute -.-> results
```

Sources: [shap/explainers/_gpu_tree.py:78-100](), [shap/cext/_cext_gpu.cu:100-114]()

## Example Usage

The API is consistent regardless of the underlying model library.

```python
import xgboost
import shap

# Train a model
X, y = shap.datasets.california(n_points=500)
model = xgboost.train({"learning_rate": 0.01}, xgboost.DMatrix(X, label=y), 100)

# Create an explainer
explainer = shap.TreeExplainer(model)

# Compute SHAP values
shap_values = explainer.shap_values(X)
```

Sources: [tests/explainers/test_tree.py:47-60]()

## Feature Interactions

Tree-based explainers can compute SHAP interaction values, decomposing effects into direct and interaction terms. This is currently supported for `model_output="raw"` and `tree_path_dependent` perturbation [shap/explainers/_gpu_tree.py:144-150]().

```python
# Compute SHAP interaction values
interaction_values = explainer.shap_interaction_values(X)
```

Sources: [shap/explainers/_gpu_tree.py:108-180](), [tests/explainers/test_tree.py:154-160]()

## Limitations and Considerations

1. **Large Background Data**: Using `feature_perturbation="interventional"` with >1000 background samples may lead to slow runtimes [tests/explainers/test_tree.py:33-44]().
2. **Categorical Splits**: Native categorical splits in XGBoost are not yet supported in some Tree SHAP paths [shap/explainers/_tree.py:107-112]().
3. **GPU Support**: `GPUTreeExplainer` requires the CUDA extension to be built during installation [shap/explainers/_gpu_tree.py:13-16]().

Sources: [tests/explainers/test_tree.py:33-44](), [shap/explainers/_tree.py:107-112](), [shap/explainers/_gpu_tree.py:13-16]()

---

# Page: TreeExplainer

# TreeExplainer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/tabular_examples/tree_based_models/Basic SHAP Interaction Value Example in XGBoost.ipynb](notebooks/tabular_examples/tree_based_models/Basic SHAP Interaction Value Example in XGBoost.ipynb)
- [notebooks/tabular_examples/tree_based_models/Census income classification with LightGBM.ipynb](notebooks/tabular_examples/tree_based_models/Census income classification with LightGBM.ipynb)
- [notebooks/tabular_examples/tree_based_models/Census income classification with XGBoost.ipynb](notebooks/tabular_examples/tree_based_models/Census income classification with XGBoost.ipynb)
- [notebooks/tabular_examples/tree_based_models/Example of loading a custom tree model into SHAP.ipynb](notebooks/tabular_examples/tree_based_models/Example of loading a custom tree model into SHAP.ipynb)
- [notebooks/tabular_examples/tree_based_models/Explaining a simple OR function.ipynb](notebooks/tabular_examples/tree_based_models/Explaining a simple OR function.ipynb)
- [notebooks/tabular_examples/tree_based_models/Explaining the Loss of a Model.ipynb](notebooks/tabular_examples/tree_based_models/Explaining the Loss of a Model.ipynb)
- [notebooks/tabular_examples/tree_based_models/Fitting a Linear Simulation with XGBoost.ipynb](notebooks/tabular_examples/tree_based_models/Fitting a Linear Simulation with XGBoost.ipynb)
- [notebooks/tabular_examples/tree_based_models/Force Plot Colors.ipynb](notebooks/tabular_examples/tree_based_models/Force Plot Colors.ipynb)
- [notebooks/tabular_examples/tree_based_models/Front page example (XGBoost).ipynb](notebooks/tabular_examples/tree_based_models/Front page example (XGBoost).ipynb)
- [notebooks/tabular_examples/tree_based_models/League of Legends Win Prediction with XGBoost.ipynb](notebooks/tabular_examples/tree_based_models/League of Legends Win Prediction with XGBoost.ipynb)
- [notebooks/tabular_examples/tree_based_models/Scatter Density vs. Violin Plot Comparison.ipynb](notebooks/tabular_examples/tree_based_models/Scatter Density vs. Violin Plot Comparison.ipynb)
- [notebooks/tabular_examples/tree_based_models/Understanding Tree SHAP for Simple Models.ipynb](notebooks/tabular_examples/tree_based_models/Understanding Tree SHAP for Simple Models.ipynb)
- [shap/explainers/_linear.py](shap/explainers/_linear.py)
- [shap/explainers/_tree.py](shap/explainers/_tree.py)
- [tests/explainers/test_linear.py](tests/explainers/test_linear.py)
- [tests/explainers/test_tree.py](tests/explainers/test_tree.py)

</details>



TreeExplainer is a fast implementation of Tree SHAP, an algorithm specifically designed to compute SHAP values for tree-based machine learning models. It provides exact computation of SHAP values for tree ensembles with optimized implementations for popular libraries like XGBoost, LightGBM, CatBoost, and scikit-learn's tree-based models.

This page documents the TreeExplainer class, how it works, its parameters, and usage patterns. For model-agnostic approaches, see [Model-agnostic Explainers](#5), and for deep learning models, see [Deep Learning Explainers](#4).

## Key Features

- Fast, exact computation of SHAP values for tree-based models. [shap/explainers/_tree.py:118-121]()
- Native integration with XGBoost, LightGBM, CatBoost and scikit-learn trees. [shap/explainers/_tree.py:153-156]()
- Support for different feature perturbation approaches (Interventional vs Tree Path Dependent). [shap/explainers/_tree.py:167-182]()
- Support for different model output transformations (Probability, Log Loss). [shap/explainers/_tree.py:184-205]()
- Ability to compute feature interaction values. [shap/explainers/_tree.py:555-560]()
- GPU acceleration available (see [GPU Acceleration](#3.2)).

Sources: [shap/explainers/_tree.py:113-127]()

## Architecture Overview

```mermaid
graph TD
    subgraph "TreeExplainer Architecture"
        TE["TreeExplainer"]
        Tree["TreeEnsemble"]
        CTree["_cext (C Extension)"]
        XGBI["XGBoost Integration"]
        LGBI["LightGBM Integration"]
        CBI["CatBoost Integration"]
        SKLI["Scikit-learn Integration"]
    end

    TE -->|"model parameter"| Tree
    Tree -->|"fast traversal"| CTree
    Tree -->|"native call"| XGBI
    Tree -->|"native call"| LGBI
    Tree -->|"native call"| CBI
    Tree -->|"model parsing"| SKLI
    
    subgraph "Core API Methods"
        SHV["shap_values()"]
        SIV["shap_interaction_values()"]
        Call["__call__()"]
    end
    
    TE --> SHV
    TE --> SIV
    TE --> Call
```

TreeExplainer integrates directly with tree-based model libraries and uses optimized C++ extensions (`_cext`) for performance. [shap/explainers/_tree.py:34-36]() For supported model types, it can use native SHAP value computation methods from those libraries or parse them into an internal `TreeEnsemble` object. [shap/explainers/_tree.py:679-685]()

Sources: [shap/explainers/_tree.py:113-127](), [shap/explainers/_tree.py:34-36](), [shap/explainers/_tree.py:679-685]()

## Feature Perturbation Modes

TreeExplainer supports two key approaches to handling feature perturbation:

```mermaid
flowchart LR
    subgraph "feature_perturbation_codes"
        direction TB
        TP["tree_path_dependent (1)"] -->|"No background data needed"| TPEx["Uses training samples at each leaf to represent background"]
        INT["interventional (0)"] -->|"Background data required"| IEx["Samples features independently from background data"]
    end
    
    AUTO["auto (default)"] -->|"If background data provided"| INT
    AUTO -->|"If no background provided"| TP
```

- **tree_path_dependent**: No background dataset is required. It uses the number of training examples that went down each leaf (recorded in the model object) to represent the background distribution. [shap/explainers/_tree.py:177-180]()
- **interventional**: Requires a background dataset. Dependencies between features are handled according to causal inference rules. The runtime scales linearly with the size of the background dataset. [shap/explainers/_tree.py:172-176]()
- **auto**: Default setting that selects "interventional" if background data is provided, otherwise uses "tree_path_dependent". [shap/explainers/_tree.py:181-183]()

Sources: [shap/explainers/_tree.py:52-56](), [shap/explainers/_tree.py:167-182]()

## Model Output Types

TreeExplainer can explain different types of model outputs via the `model_output` parameter: [shap/explainers/_tree.py:184-205]()

| Output Type | Description | Requirements |
|-------------|-------------|-------------|
| `raw` | Raw model outputs (default margin). | Works with all modes. |
| `probability` | Transformed to probability space. | Requires `feature_perturbation="interventional"`. |
| `log_loss` | Explains the natural log of the model's loss. | Requires `feature_perturbation="interventional"`. |

When using `model_output="probability"`, TreeExplainer applies the appropriate transformation (e.g., logistic) to the sum of SHAP values to ensure they sum to the model's probability output. [shap/explainers/_tree.py:45-50]()

Sources: [shap/explainers/_tree.py:184-205](), [shap/explainers/_tree.py:45-50]()

## Supported Models and Integrations

TreeExplainer handles a wide range of tree-based models by parsing them into a unified structure. [shap/explainers/_tree.py:679-685]()

### Native Integrations

- **XGBoost**: Supports `xgboost.Booster` and `XGBModel`. Requires XGBoost >= 1.6. [shap/explainers/_tree.py:94-96]()
- **LightGBM**: Supports `lightgbm.Booster` and `LGBMModel`.
- **CatBoost**: Supports `CatBoost`, `CatBoostClassifier`, and `CatBoostRegressor`.
- **Scikit-learn**: Supports `RandomForest`, `ExtraTrees`, `GradientBoosting`, `DecisionTree`, and `HistGradientBoosting`. [tests/explainers/test_tree.py:99-102]()
- **Other**: Supports `PySpark` trees, `GPBoost`, and `NGBoost`. [tests/explainers/test_tree.py:181-186]()

Sources: [shap/explainers/_tree.py:679-700](), [tests/explainers/test_tree.py:47-59](), [tests/explainers/test_tree.py:93-104]()

## Data Flow and Processing

```mermaid
flowchart TD
    subgraph "TreeExplainer Execution Pipeline"
        direction TB
        Input["model, data, model_output"] --> Init["TreeExplainer.__init__"]
        Init --> Parse["TreeEnsemble(model)"]
        Parse --> Loop["Iterate over input X"]
        Loop --> CEXT["_cext.tree_shap"]
        CEXT --> Result["SHAP values / Explanation object"]
    end
```

The diagram shows how TreeExplainer processes a model. The model is first parsed into a `TreeEnsemble` internal object, which extracts weights, thresholds, and features. [shap/explainers/_tree.py:679-685]() The actual calculation is then dispatched to the C++ extension `_cext`. [shap/explainers/_tree.py:34-36]()

Sources: [shap/explainers/_tree.py:137-271](), [shap/explainers/_tree.py:679-685]()

## Implementation Details

### TreeEnsemble Structure
The `TreeEnsemble` class is the internal representation used by TreeExplainer. It stores trees as flat arrays to be passed to C++. [shap/explainers/_tree.py:756-770]()

Key attributes include:
- `children_left` / `children_right`: Indices of child nodes. [tests/explainers/test_tree.py:130-131]()
- `features`: The feature index used for the split at each node. [tests/explainers/test_tree.py:129]()
- `thresholds`: The value used for the split. [tests/explainers/test_tree.py:139]()
- `values`: The leaf values (or expected values at internal nodes). [tests/explainers/test_tree.py:133]()
- `node_sample_weight`: The number of training samples reaching each node. [tests/explainers/test_tree.py:142-143]()

Sources: [shap/explainers/_tree.py:756-800](), [tests/explainers/test_tree.py:125-151]()

### Algorithm Description
Tree SHAP computes the exact Shapley values by leveraging the recursive nature of trees. In `tree_path_dependent` mode, it calculates the conditional expectation $E[f(x)|x_S]$ by following the tree paths and weighting branches by `node_sample_weight`. [tests/explainers/test_tree.py:125-151]()

Sources: [tests/explainers/test_tree.py:125-151]()

## Performance Optimization

1. **C++ Extensions**: The core algorithm is implemented in C++ (`_cext`) to handle the exponential complexity of Shapley values in polynomial time for trees. [shap/explainers/_tree.py:34-36]()
2. **Native Library Calls**: For XGBoost and LightGBM, TreeExplainer can call their internal SHAP implementations directly.
3. **Background Subsampling**: When `interventional` mode is used, TreeExplainer warns if the background dataset is too large (>1000 samples) and suggests subsampling to maintain performance. [tests/explainers/test_tree.py:33-44]()

Sources: [shap/explainers/_tree.py:34-36](), [tests/explainers/test_tree.py:33-44]()

## Common Pitfalls

- **Categorical Splits**: XGBoost categorical splits are not yet supported in the internal TreeExplainer parser for `interventional` mode. [shap/explainers/_tree.py:107-112]()
- **Memory Usage**: Explaining very deep trees or ensembles with thousands of trees can consume significant memory during the C++ traversal.
- **Large Background Data**: Passing a background dataset with thousands of rows in `interventional` mode significantly slows down computation as SHAP values are computed per background sample. [tests/explainers/test_tree.py:43-44]()

Sources: [shap/explainers/_tree.py:107-112](), [tests/explainers/test_tree.py:33-44]()

## Example Code

Using `TreeExplainer` with a scikit-learn `RandomForestRegressor`:

```python
import sklearn.ensemble
import shap

# Train model
X, y = shap.datasets.california(n_points=500)
model = sklearn.ensemble.RandomForestRegressor(n_estimators=10)
model.fit(X, y)

# Explain the model
explainer = shap.TreeExplainer(model)
shap_values = explainer.shap_values(X)

# Visualize first prediction
shap.force_plot(explainer.expected_value, shap_values[0, :], X.iloc[0, :])
```

Sources: [tests/explainers/test_tree.py:93-111]()

---

# Page: GPU Acceleration

# GPU Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shap/cext/_cext.cc](shap/cext/_cext.cc)
- [shap/cext/_cext_gpu.cc](shap/cext/_cext_gpu.cc)
- [shap/cext/_cext_gpu.cu](shap/cext/_cext_gpu.cu)
- [shap/cext/gpu_treeshap.h](shap/cext/gpu_treeshap.h)
- [shap/cext/tree_shap.h](shap/cext/tree_shap.h)
- [shap/explainers/_gpu_tree.py](shap/explainers/_gpu_tree.py)
- [tests/README.md](tests/README.md)
- [tests/explainers/test_gpu_tree.py](tests/explainers/test_gpu_tree.py)
- [tests/gpu_tree_tests.ipynb](tests/gpu_tree_tests.ipynb)

</details>



This page documents the GPU-accelerated implementation of Tree SHAP in the SHAP library. GPU acceleration provides significant performance improvements when computing SHAP values for tree-based models, especially for large datasets. For more general information about tree-based explainers, see [TreeExplainer](#3.1).

## Overview

The `GPUTreeExplainer` is an experimental GPU-accelerated version of the `TreeExplainer` class [shap/explainers/_gpu_tree.py:19-27](). It implements the same interface as `TreeExplainer` but utilizes CUDA-based computation to parallelize the calculation of SHAP values. This acceleration can provide orders of magnitude faster computation, particularly for large models and datasets.

The implementation leverages a custom CUDA TreeSHAP algorithm developed by NVIDIA, which has been integrated into the SHAP library. The GPU acceleration supports both regular SHAP values and interaction values computation.

Sources: [shap/explainers/_gpu_tree.py:19-27](), [shap/cext/_cext_gpu.cu:1-15](), [shap/cext/gpu_treeshap.h:1-15]()

## Architecture

The GPU acceleration system is structured in multiple layers:

1.  **Python Interface**: The `GPUTreeExplainer` class inherits from `TreeExplainer` [shap/explainers/_gpu_tree.py:19]() and overrides methods like `shap_values()` [shap/explainers/_gpu_tree.py:29]() and `shap_interaction_values()` [shap/explainers/_gpu_tree.py:108]() to utilize GPU computation.
2.  **C/C++ Bridge**: The `_cext_gpu` module provides a bridge between Python and the CUDA implementation [shap/cext/_cext_gpu.cc:18-34]().
3.  **CUDA Implementation**: The actual GPU-accelerated computation is implemented in CUDA files, centered around the `dense_tree_shap_gpu` function [shap/cext/_cext_gpu.cc:51-52]().

### Code Entity Relationship Diagram

This diagram bridges the Python user-facing classes to the underlying CUDA implementation entities.

Title: GPU TreeSHAP Architecture
```mermaid
graph TB
    subgraph "Python Layer [shap/explainers/_gpu_tree.py]"
        GPUTreeExplainer["GPUTreeExplainer"]
        TreeExplainer["TreeExplainer"]
    end
    
    subgraph "C/C++ Bridge Layer [shap/cext/_cext_gpu.cc]"
        cext_gpu["_cext_gpu module"]
        py_dense_tree_shap["_cext_dense_tree_shap"]
    end
    
    subgraph "CUDA Implementation Layer [shap/cext/_cext_gpu.cu]"
        dense_tree_shap_gpu["dense_tree_shap_gpu"]
        ExtractPaths["ExtractPaths"]
        DeviceExplanationDataset["DeviceExplanationDataset"]
    end

    subgraph "Core Algorithm [shap/cext/gpu_treeshap.h]"
        GPUTreeShap["gpu_treeshap::GPUTreeShap"]
    end
    
    GPUTreeExplainer -->|"inherits from"| TreeExplainer
    GPUTreeExplainer -->|"calls"| py_dense_tree_shap
    py_dense_tree_shap -->|"invokes"| dense_tree_shap_gpu
    dense_tree_shap_gpu -->|"calls"| ExtractPaths
    dense_tree_shap_gpu -->|"instantiates"| DeviceExplanationDataset
    dense_tree_shap_gpu -->|"executes"| GPUTreeShap
```
Sources: [shap/explainers/_gpu_tree.py:19-27](), [shap/cext/_cext_gpu.cc:10-52](), [shap/cext/_cext_gpu.cu:100-114](), [shap/cext/_cext_gpu.cu:173-184](), [shap/cext/gpu_treeshap.h:39-40]()

## Implementation Details

The GPU implementation follows these key steps:

1.  **Path Extraction**: Tree models are converted into a collection of paths from root to leaf nodes using `ExtractPaths` [shap/cext/_cext_gpu.cu:100-114](). This involves recursing through the `TreeEnsemble` structure [shap/cext/tree_shap.h:32-104]().
2.  **Data Transfer**: Input data is transferred to the GPU memory using the `DeviceExplanationDataset` class [shap/cext/_cext_gpu.cu:116-142]().
3.  **GPU Computation**: The SHAP values are computed using parallel GPU threads via the `GPUTreeShap` function [shap/cext/gpu_treeshap.h:39-40]().

Title: Data Flow from Model to GPU SHAP Values
```mermaid
flowchart TD
    subgraph "Model Processing [shap/cext/_cext_gpu.cu]"
        direction LR
        TreeEnsemble["TreeEnsemble (Host)"] --> ExtractPaths["ExtractPaths()"]
        ExtractPaths --> TreePaths["std::vector&lt;PathElement&gt;"]
    end
    
    subgraph "GPU Memory Management [shap/cext/_cext_gpu.cu]"
        direction LR
        X["Input Matrix (X)"] --> DeviceExplanationDataset["DeviceExplanationDataset"]
        DeviceExplanationDataset --> DenseDatasetWrapper["DenseDatasetWrapper (Device)"]
    end
    
    subgraph "CUDA Kernel Execution [shap/cext/gpu_treeshap.h]"
        direction LR
        TreePaths --> GPUTreeShap["GPUTreeShap Kernel"]
        DenseDatasetWrapper --> GPUTreeShap
        GPUTreeShap --> phis["thrust::device_vector&lt;float&gt; phis"]
    end
```
Sources: [shap/cext/_cext_gpu.cu:100-114](), [shap/cext/_cext_gpu.cu:116-171](), [shap/cext/_cext_gpu.cu:181-184](), [shap/cext/gpu_treeshap.h:85-120]()

## Usage

To use GPU acceleration, replace `TreeExplainer` with `GPUTreeExplainer`. The API is designed to be a drop-in replacement [shap/explainers/_gpu_tree.py:19-27]().

```python
# Create GPU explainer
explainer = shap.GPUTreeExplainer(model)

# Calculate SHAP values on GPU
shap_values = explainer.shap_values(X)
```

Sources: [tests/explainers/test_gpu_tree.py:28-29](), [shap/explainers/_gpu_tree.py:29-65]()

### Supported Models

`GPUTreeExplainer` supports various tree-based models by parsing them into the common `TreeEnsemble` format [shap/cext/tree_shap.h:32-104]().

| Model Type | Supported | Notes |
| :--- | :--- | :--- |
| XGBoost | ✓ | Both Booster and Scikit-Learn API [tests/explainers/test_gpu_tree.py:62-111]() |
| LightGBM | ✓ | Both native and Scikit-Learn API [tests/explainers/test_gpu_tree.py:133-179]() |
| Scikit-Learn | ✓ | RandomForest, ExtraTrees [tests/explainers/test_gpu_tree.py:181-201]() |
| CatBoost | ✓ | Supported, but categorical features in XGBoost/GPU are currently restricted [shap/explainers/_gpu_tree.py:73]() |

Sources: [tests/explainers/test_gpu_tree.py:202-214](), [shap/explainers/_gpu_tree.py:72-73]()

## Feature Perturbation Modes

The implementation supports two primary perturbation modes:

1.  **Tree Path Dependent**: Uses the `dense_tree_path_dependent_gpu` function [shap/cext/_cext_gpu.cu:173](). This mode follows the tree paths and uses node weights (sample counts) to represent the background distribution [shap/cext/_cext_gpu.cu:79-80]().
2.  **Interventional**: Uses the `dense_tree_independent_gpu` function [shap/cext/_cext_gpu.cu:219](). This mode requires a background dataset and handles feature dependencies by marginalizing over the background data [shap/cext/_cext_gpu.cu:221-236]().

Sources: [shap/explainers/_gpu_tree.py:97](), [shap/cext/_cext_gpu.cu:173-268]()

## Interaction Values

`GPUTreeExplainer` supports computing SHAP interaction values via the `shap_interaction_values` method [shap/explainers/_gpu_tree.py:108]().

*   **Constraint**: Only `model_output = "raw"` is supported [shap/explainers/_gpu_tree.py:144-145]().
*   **Constraint**: `feature_perturbation="interventional"` is not yet supported for interactions [shap/explainers/_gpu_tree.py:146-150]().
*   **Implementation**: It calls the `dense_tree_shap` C extension with the `interactions` boolean set to `True` [shap/explainers/_gpu_tree.py:177](), which triggers the `dense_tree_interactions_gpu` logic in CUDA [shap/cext/_cext_gpu.cu:270-317]().

Sources: [shap/explainers/_gpu_tree.py:108-180](), [shap/cext/_cext_gpu.cu:270-317]()

## Requirements and Installation

*   **Hardware**: Requires an NVIDIA GPU.
*   **Build Environment**: The `CUDA_PATH` environment variable must be defined during installation [shap/explainers/_gpu_tree.py:19-21]().
*   **Extension**: Requires the `_cext_gpu` extension, which is compiled from `_cext_gpu.cu` and `_cext_gpu.cc` [shap/explainers/_gpu_tree.py:13-16]().
*   **Verification**: The library uses `assert_import("cext_gpu")` to ensure the CUDA module is available before execution [shap/explainers/_gpu_tree.py:77]().

Sources: [shap/explainers/_gpu_tree.py:13-21](), [shap/explainers/_gpu_tree.py:77](), [tests/README.md:3-7]()

## Limitations

*   **Categorical Features**: `GPUTreeExplainer` explicitly raises `NotImplementedError` for XGBoost models using categorical features [shap/explainers/_gpu_tree.py:73](), [tests/explainers/test_gpu_tree.py:124-126]().
*   **Approximate Option**: The `approximate` parameter is not supported in `GPUTreeExplainer.shap_values` [shap/explainers/_gpu_tree.py:66-67]().
*   **Transformations**: Interaction values are only supported for `identity` (raw) transforms [shap/explainers/_gpu_tree.py:144-145](), [shap/explainers/_gpu_tree.py:151]().

Sources: [shap/explainers/_gpu_tree.py:66-73](), [shap/explainers/_gpu_tree.py:144-151](), [tests/explainers/test_gpu_tree.py:124-126]()

---

# Page: Deep Learning Explainers

# Deep Learning Explainers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/genomic_examples/DeepExplainer Genomics Example.ipynb](notebooks/genomic_examples/DeepExplainer Genomics Example.ipynb)
- [notebooks/image_examples/image_classification/Explain MobilenetV2 using the Partition explainer (PyTorch).ipynb](notebooks/image_examples/image_classification/Explain MobilenetV2 using the Partition explainer (PyTorch).ipynb)
- [notebooks/image_examples/image_classification/Explain an Intermediate Layer of VGG16 on ImageNet (PyTorch).ipynb](notebooks/image_examples/image_classification/Explain an Intermediate Layer of VGG16 on ImageNet (PyTorch).ipynb)
- [notebooks/image_examples/image_classification/Explain an Intermediate Layer of VGG16 on ImageNet.ipynb](notebooks/image_examples/image_classification/Explain an Intermediate Layer of VGG16 on ImageNet.ipynb)
- [notebooks/image_examples/image_classification/Front Page DeepExplainer MNIST Example.ipynb](notebooks/image_examples/image_classification/Front Page DeepExplainer MNIST Example.ipynb)
- [notebooks/image_examples/image_classification/Multi-class ResNet50 on ImageNet (TensorFlow)-checkpoint.ipynb](notebooks/image_examples/image_classification/Multi-class ResNet50 on ImageNet (TensorFlow)-checkpoint.ipynb)
- [notebooks/image_examples/image_classification/Multi-class ResNet50 on ImageNet (TensorFlow).ipynb](notebooks/image_examples/image_classification/Multi-class ResNet50 on ImageNet (TensorFlow).ipynb)
- [notebooks/text_examples/sentiment_analysis/Keras LSTM for IMDB Sentiment Classification.ipynb](notebooks/text_examples/sentiment_analysis/Keras LSTM for IMDB Sentiment Classification.ipynb)
- [shap/explainers/_deep/__init__.py](shap/explainers/_deep/__init__.py)
- [shap/explainers/_deep/deep_pytorch.py](shap/explainers/_deep/deep_pytorch.py)
- [shap/explainers/_deep/deep_tf.py](shap/explainers/_deep/deep_tf.py)
- [shap/explainers/_deep/deep_utils.py](shap/explainers/_deep/deep_utils.py)
- [shap/explainers/_gradient.py](shap/explainers/_gradient.py)
- [tests/explainers/test_deep.py](tests/explainers/test_deep.py)
- [tests/explainers/test_gradient.py](tests/explainers/test_gradient.py)

</details>



Deep Learning Explainers are specialized components in the SHAP library designed to explain predictions from neural network models. These explainers enable attribution of output predictions to input features for models built with deep learning frameworks like TensorFlow/Keras and PyTorch. 

For model-agnostic explanation methods that can work with any model type (including deep learning models), see [Model-agnostic Explainers](#5). For explainers specific to tree-based models, see [Tree-based Explainers](#3).

Sources: [shap/explainers/_deep/__init__.py:7-164]()

## Theory and Key Concepts

Deep Learning Explainers implement an enhanced version of the DeepLIFT algorithm (Deep SHAP) to approximate SHAP values for neural networks. The approach combines insights from DeepLIFT (Shrikumar, Greenside, and Kundaje, 2017) with Shapley values sampling techniques to deliver explanations that sum up to the difference between the expected model output and the current model output.

Unlike standard DeepLIFT, Deep Explainers integrate over many background samples to better approximate conditional expectations, similar to how Kernel SHAP works. This results in more accurate Shapley values for deep learning models.

```mermaid
flowchart TD
    subgraph "Deep Learning Explanation Methods"
        DeepLIFT["DeepLIFT
        (Original Algorithm)"]
        ShapValues["Shapley Values
        (Theoretical Framework)"]
        IntegratedGradients["Integrated Gradients"]
        
        DeepLIFT --> DeepSHAP
        ShapValues --> DeepSHAP
        IntegratedGradients -.-> GradientExplainer
    end
    
    subgraph "SHAP Deep Learning Explainers"
        DeepSHAP["Deep SHAP
        (DeepExplainer)"]
        GradientExplainer
    end
    
    DeepSHAP -- "similar<br>concepts" --> GradientExplainer
    
    DeepSHAP --> AttributionValues["SHAP Values for
    Deep Learning Models"]
    GradientExplainer --> AttributionValues
```

Sources: [shap/explainers/_deep/__init__.py:8-16](), [shap/explainers/_gradient.py:23-32]()

## Architecture Overview

The Deep Learning Explainers consist of two main classes:

1. **DeepExplainer**: Implements DeepLIFT-based approach for approximating SHAP values. For details, see [DeepExplainer](#4.1).
2. **GradientExplainer**: Uses expected gradients (extension of integrated gradients) for attribution. For details, see [GradientExplainer](#4.2).

Both explainers detect the underlying framework (TensorFlow or PyTorch) and delegate computation to framework-specific implementations:

```mermaid
classDiagram
    class Explainer {
        <<Abstract Base Class>>
        +__call__(X)
        +shap_values(X)
    }
    
    class DeepExplainer {
        +__init__(model, data)
        +shap_values(X, ranked_outputs, output_rank_order)
        -explainer: TFDeep|PyTorchDeep
        -expected_value
    }
    
    class GradientExplainer {
        +__init__(model, data, session, batch_size, local_smoothing)
        +shap_values(X, nsamples, ranked_outputs)
        -explainer: _TFGradient|_PyTorchGradient
    }
    
    class TFDeep {
        -model_inputs
        -model_output
        -data
        -gradient(i)
    }
    
    class PyTorchDeep {
        -model
        -data
        -add_handles()
        -gradient(idx, inputs)
    }
    
    class _TFGradient {
        -model_inputs
        -model_output
        -gradient(i)
    }
    
    class _PyTorchGradient {
        -model
        -data
        -gradient(idx, inputs)
    }
    
    Explainer <|-- DeepExplainer
    Explainer <|-- GradientExplainer
    
    DeepExplainer --> TFDeep: TensorFlow
    DeepExplainer --> PyTorchDeep: PyTorch
    
    GradientExplainer --> _TFGradient: TensorFlow
    GradientExplainer --> _PyTorchGradient: PyTorch
```

The library automatically detects the framework based on the model's type and delegates to the appropriate implementation.

Sources: [shap/explainers/_deep/__init__.py:7-164](), [shap/explainers/_gradient.py:22-128]()

## Framework Integration

Deep Learning Explainers support both TensorFlow/Keras and PyTorch through specialized implementations that understand each framework's computational graph structure and gradient computation mechanisms.

```mermaid
flowchart TD
    subgraph "User API"
        DeepExplainer["DeepExplainer(model, data)"]
        GradientExplainer["GradientExplainer(model, data)"]
    end
    
    subgraph "Framework Detection"
        FrameworkCheck{"Framework Check"}
    end
    
    subgraph "TensorFlow Implementation"
        TFDeep["TFDeep"]
        TFGradient["_TFGradient"]
        TFOps["TF Op Handlers"]
        TFDeep --> TFOps
    end
    
    subgraph "PyTorch Implementation"
        PyTorchDeep["PyTorchDeep"]
        PyTorchGradient["_PyTorchGradient"]
        ForwardHooks["Forward Hooks"]
        BackwardHooks["Backward Hooks"]
        PyTorchDeep --> ForwardHooks
        PyTorchDeep --> BackwardHooks
    end
    
    DeepExplainer --> FrameworkCheck
    GradientExplainer --> FrameworkCheck
    
    FrameworkCheck -->|TensorFlow| TFDeep
    FrameworkCheck -->|PyTorch| PyTorchDeep
    FrameworkCheck -->|TensorFlow| TFGradient
    FrameworkCheck -->|PyTorch| PyTorchGradient
```

### Framework Detection

The explainers detect which framework is being used through a check of the model's API, specifically looking for `named_parameters()` which is characteristic of PyTorch `nn.Module` objects.

Sources: [shap/explainers/_deep/__init__.py:71-85](), [shap/explainers/_gradient.py:75-88]()

## DeepExplainer

`DeepExplainer` is an enhanced version of the DeepLIFT algorithm (Deep SHAP). It estimates SHAP values such that they sum up to the difference between the expected model output on the background samples and the current model output ($f(x) - E[f(x)]$).

It supports:
- **TensorFlow**: Uses `TFDeep` which handles graph and eager execution, including custom gradient recording via `custom_record_gradient` for specific operations like `ResourceGather`.
- **PyTorch**: Uses `PyTorchDeep` which utilizes forward and backward hooks to implement DeepLIFT rules. It supports explaining intermediate layers by passing a `(model, layer)` tuple.

For details, see [DeepExplainer](#4.1).

Sources: [shap/explainers/_deep/__init__.py:7-22](), [shap/explainers/_deep/deep_tf.py:25-49](), [shap/explainers/_deep/deep_pytorch.py:10-48]()

## Gradient Explainer

`GradientExplainer` implements Expected Gradients, which is an extension of Integrated Gradients. It reformulates the path integral as an expectation over background samples. This leads to attributions that converge to the difference between the expected model output and the current output.

Key features:
- **Local Smoothing**: Supports a `local_smoothing` parameter to add noise to the input, helping to smooth out local gradient fluctuations.
- **Path Sampling**: Samples reference values from the background dataset to approximate the expectation.

For details, see [GradientExplainer](#4.2).

Sources: [shap/explainers/_gradient.py:22-50]()

## Comparison of Deep Learning Explainers

| Feature | DeepExplainer | GradientExplainer |
|---------|---------------|-------------------|
| **Theoretical basis** | DeepLIFT / Deep SHAP | Expected Gradients |
| **Computation approach** | Modified backpropagation | Sampling and Gradient Integration |
| **Speed** | Generally Faster | Slower (requires multiple samples) |
| **Framework support** | TensorFlow, PyTorch | TensorFlow, PyTorch |
| **Intermediate layers** | Yes (via model/layer tuple) | Yes (via model/layer tuple) |

Sources: [shap/explainers/_deep/__init__.py:7-164](), [shap/explainers/_gradient.py:22-128]()

## Usage Examples

### TensorFlow/Keras Usage

```python
import shap
import tensorflow as tf

# Create a model and select background data
model = tf.keras.models.Sequential([...])
background = x_train[:100]

# Initialize and explain
explainer = shap.DeepExplainer(model, background)
shap_values = explainer.shap_values(x_test[:10])
```

Sources: [tests/explainers/test_deep.py:42-43](), [tests/explainers/test_gradient.py:98-99]()

### PyTorch Usage

```python
import shap
import torch

# Initialize with model and background tensor
explainer = shap.DeepExplainer(model, background_tensor)
shap_values = explainer.shap_values(test_tensor)

# Explaining an intermediate layer
explainer = shap.DeepExplainer((model, model.conv2), background_tensor)
```

Sources: [shap/explainers/_deep/__init__.py:41-46](), [shap/explainers/_deep/deep_pytorch.py:29-34]()

## Additivity Checking

Both explainers rely on the additivity property. The utility `_check_additivity` is used to verify that the sum of SHAP values (plus the expected value) matches the model's output within a specific tolerance ($10^{-2}$).

Sources: [shap/explainers/_deep/deep_utils.py:4-31]()

---

# Page: DeepExplainer

# DeepExplainer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shap/explainers/_deep/__init__.py](shap/explainers/_deep/__init__.py)
- [shap/explainers/_deep/deep_pytorch.py](shap/explainers/_deep/deep_pytorch.py)
- [shap/explainers/_deep/deep_tf.py](shap/explainers/_deep/deep_tf.py)
- [shap/explainers/_deep/deep_utils.py](shap/explainers/_deep/deep_utils.py)
- [shap/explainers/_gradient.py](shap/explainers/_gradient.py)
- [tests/explainers/test_deep.py](tests/explainers/test_deep.py)
- [tests/explainers/test_gradient.py](tests/explainers/test_gradient.py)

</details>



`DeepExplainer` implements the Deep SHAP algorithm, which is an enhanced version of the DeepLIFT algorithm designed to approximate SHAP values for deep learning models. It supports both TensorFlow and PyTorch backends, utilizing a combination of backpropagation and background data integration to estimate feature attributions.

The core principle of Deep SHAP is to approximate the conditional expectations of SHAP values by integrating over a selection of background samples. This ensures that the resulting attributions sum up to the difference between the model's output for a specific input and the expected model output over the background dataset: $f(x) - E[f(x)]$ [shap/explainers/_deep/__init__.py:8-17]().

### High-Level Architecture

The `DeepExplainer` class acts as a factory that dispatches the implementation to either `TFDeep` or `PyTorchDeep` based on the provided model type [shap/explainers/_deep/__init__.py:71-97]().

#### DeepExplainer Class Diagram
This diagram shows the relationship between the user-facing `DeepExplainer` and the framework-specific implementation classes.

```mermaid
classDiagram
    class Explainer {
        <<abstract>>
    }
    class DeepExplainer {
        +__init__(model, data, session, learning_phase_flags)
        +shap_values(X)
        +__call__(X)
    }
    class TFDeep {
        +__init__(model, data, session, learning_phase_flags)
        +shap_values(X)
    }
    class PyTorchDeep {
        +__init__(model, data)
        +shap_values(X)
    }

    Explainer <|-- DeepExplainer
    DeepExplainer o-- TFDeep : dispatches to
    DeepExplainer o-- PyTorchDeep : dispatches to
```
Sources: [shap/explainers/_deep/__init__.py:7-101](), [shap/explainers/_deep/deep_tf.py:49](), [shap/explainers/_deep/deep_pytorch.py:10]()

---

### TensorFlow Implementation (`TFDeep`)

The TensorFlow implementation uses `tf.gradients` (or custom gradient recording in eager mode) to implement backpropagation. It is inspired by the gradient-based implementation approach proposed by Ancona et al. [shap/explainers/_deep/deep_tf.py:49-53]().

#### Key Components:
- **Graph and Session Management**: In non-eager mode, it identifies the graph and session, and specifically looks for "learning phase" flags (common in Keras) to ensure the model is in inference mode (e.g., disabling dropout/batch norm) [shap/explainers/_deep/deep_tf.py:130-146]().
- **Gradient Overriding**: For certain operations like `ResourceGather`, SHAP overrides the standard gradient recording using `custom_record_gradient` to prevent pruning and ensure proper backpropagation through embedding layers [shap/explainers/_deep/deep_tf.py:25-46]().
- **Op Handlers**: The explainer maps various TensorFlow operations to specific SHAP gradient rules to approximate Shapley values.

Sources: [shap/explainers/_deep/deep_tf.py:25-146]()

---

### PyTorch Implementation (`PyTorchDeep`)

The PyTorch implementation utilizes forward and backward hooks to intercept data and modify gradients according to DeepLIFT rules [shap/explainers/_deep/deep_pytorch.py:62-78]().

#### Data Flow and Gradient Overriding
The implementation follows these steps:
1. **Hook Registration**: It recursively traverses the `nn.Module` and registers a `forward_hook` (`add_interim_values`) and a `full_backward_hook` (`deeplift_grad`) on leaf modules [shap/explainers/_deep/deep_pytorch.py:66-78]().
2. **Forward Pass**: During the forward pass, input and output values for each layer are cached as attributes (`child.x` and `child.y`) [shap/explainers/_deep/deep_pytorch.py:80-95]().
3. **Backward Pass**: The `deeplift_grad` function applies the specific DeepLIFT attribution rules to the gradients as they flow back through the network [shap/explainers/_deep/deep_pytorch.py:166]().

#### Interim Layer Explanations
`PyTorchDeep` supports explaining the model with respect to an internal layer rather than the raw inputs. This is triggered by passing a tuple `(model, layer)` to the constructor [shap/explainers/_deep/deep_pytorch.py:29-35](). When this mode is active:
- The `data` provided must correspond to the model's inputs.
- The explainer captures the input to the target `layer` using a temporary hook [shap/explainers/_deep/deep_pytorch.py:38-47]().
- The SHAP values are computed for the activations of that specific layer [shap/explainers/_deep/deep_pytorch.py:105-117]().

Sources: [shap/explainers/_deep/deep_pytorch.py:10-117]()

---

### Deep SHAP Algorithm Logic

The `shap_values` method in both backends follows a similar execution flow to integrate over the background dataset.

#### Deep SHAP Execution Flow
This diagram bridges the algorithm steps to the code entities in `deep_pytorch.py` and `deep_tf.py`.

```mermaid
sequenceDiagram
    participant User
    participant DE as DeepExplainer
    participant Backend as TFDeep/PyTorchDeep
    participant Model

    User->>DE: shap_values(X)
    DE->>Backend: shap_values(X)
    
    loop For each output class (if ranked_outputs)
        loop For each sample in X
            Backend->>Backend: Select background samples from self.data
            Backend->>Model: Forward pass (cache activations)
            Note over Backend, Model: hooks: add_interim_values
            Backend->>Model: Backward pass (DeepLIFT gradients)
            Note over Backend, Model: hooks: deeplift_grad
            Backend->>Backend: Average gradients across background samples
        end
    end
    
    Backend->>Backend: _check_additivity()
    Backend-->>DE: attributions
    DE-->>User: shap_values
```
Sources: [shap/explainers/_deep/__init__.py:120-155](), [shap/explainers/_deep/deep_pytorch.py:130-185](), [shap/explainers/_deep/deep_utils.py:4-32]()

### Additivity and Validation

A critical part of the Deep SHAP implementation is the additivity check. The utility function `_check_additivity` ensures that the sum of SHAP values plus the `expected_value` matches the model's actual output within a tolerance (default $1e-2$) [shap/explainers/_deep/deep_utils.py:4-32](). If this check fails, it usually indicates that an operator in the model's computation graph is not fully supported by the SHAP gradient rules [shap/explainers/_deep/deep_utils.py:26-31]().

Sources: [shap/explainers/_deep/deep_utils.py:4-32]()

### Comparison with GradientExplainer

While `DeepExplainer` uses DeepLIFT rules to backpropagate attributions, `GradientExplainer` uses the "Expected Gradients" approach, which is an extension of Integrated Gradients.
- **DeepExplainer**: Uses specific per-node rules (DeepLIFT) to handle non-linearities [shap/explainers/_deep/__init__.py:12-17]().
- **GradientExplainer**: Integrates standard gradients over a straight-line path between the background samples and the input [shap/explainers/_gradient.py:25-32]().

Sources: [shap/explainers/_deep/__init__.py:8-17](), [shap/explainers/_gradient.py:22-38]()

---

# Page: GradientExplainer

# GradientExplainer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/artwork/gradient_imagenet_plot.png](docs/artwork/gradient_imagenet_plot.png)
- [docs/artwork/iris_dataset.png](docs/artwork/iris_dataset.png)
- [docs/artwork/iris_instance.png](docs/artwork/iris_instance.png)
- [docs/artwork/mnist_image_plot.png](docs/artwork/mnist_image_plot.png)
- [docs/notebooks/gradient_explainer/Explain an Intermediate Layer of VGG16 on ImageNet.html](docs/notebooks/gradient_explainer/Explain an Intermediate Layer of VGG16 on ImageNet.html)
- [shap/explainers/_deep/__init__.py](shap/explainers/_deep/__init__.py)
- [shap/explainers/_deep/deep_pytorch.py](shap/explainers/_deep/deep_pytorch.py)
- [shap/explainers/_deep/deep_tf.py](shap/explainers/_deep/deep_tf.py)
- [shap/explainers/_deep/deep_utils.py](shap/explainers/_deep/deep_utils.py)
- [shap/explainers/_gradient.py](shap/explainers/_gradient.py)
- [tests/explainers/test_deep.py](tests/explainers/test_deep.py)
- [tests/explainers/test_gradient.py](tests/explainers/test_gradient.py)

</details>



The `GradientExplainer` class implements the **Expected Gradients** algorithm, which is an extension of **Integrated Gradients** [shap/explainers/_gradient.py:22-32](). It is designed for differentiable models (primarily deep learning frameworks like TensorFlow and PyTorch) and approximates SHAP values by reformulating the path integral of Integrated Gradients as an expectation over a background dataset [shap/explainers/_gradient.py:23-32]().

## Architecture and Data Flow

`GradientExplainer` acts as a high-level wrapper that dispatches to framework-specific backends based on the model type provided during initialization [shap/explainers/_gradient.py:75-97]().

### Component Interaction Diagram
This diagram maps the high-level Explainer API to the internal backend classes.

```mermaid
graph TD
    subgraph "Explainer Interface"
        A["GradientExplainer.__init__"] --> B{"Framework Detection"}
        C["GradientExplainer.shap_values"] --> D["self.explainer.shap_values"]
    end

    subgraph "Backends"
        B -- "torch.nn.Module" --> E["_PyTorchGradient"]
        B -- "tf.keras.Model / tf.Graph" --> F["_TFGradient"]
    end

    subgraph "Core Logic"
        E --> G["Path Sampling"]
        F --> G
        G --> H["Local Smoothing"]
        H --> I["Gradient Integration"]
    end
```
Sources: [shap/explainers/_gradient.py:43-97](), [shap/explainers/_gradient.py:120-167]()

## Implementation Details

### Expected Gradients Algorithm
Unlike standard Integrated Gradients, which requires a single reference (baseline) value, Expected Gradients integrates over a distribution of reference values sampled from a background dataset `data` [shap/explainers/_gradient.py:23-32](). This approach ensures that the attributions sum to the difference between the model's current output and its expected output over the background set [shap/explainers/_gradient.py:30-32]().

### Path Sampling and Integration
The explainer computes gradients along a straight-line path between a background sample $x'$ and the input $x$. 
1. **Reference Selection**: Samples $n$ background points from the provided `data` [shap/explainers/_gradient.py:109-110]().
2. **Interpolation**: Generates points along the path $x' + \alpha(x - x')$ where $\alpha \in [0, 1]$.
3. **Gradient Computation**: Calculates the gradient of the model output with respect to the inputs at these interpolated points.
4. **Summation**: Aggregates these gradients to produce SHAP values.

### Local Smoothing
If `local_smoothing > 0`, the explainer adds Gaussian noise to the inputs during the integration process [shap/explainers/_gradient.py:49](). This helps smooth out sharp local fluctuations in the gradient, leading to more robust attributions.

## Framework Backends

`GradientExplainer` supports both TensorFlow and PyTorch. It detects the framework by checking for specific methods like `named_parameters()` (PyTorch) or by inspecting the model's structure [shap/explainers/_gradient.py:75-87]().

### TensorFlow Backend (`_TFGradient`)
*   Supports both TensorFlow 1.x (graph mode) and TensorFlow 2.x (eager mode) [shap/explainers/_gradient.py:58-60]().
*   Uses `tf.gradients` or `tf.GradientTape` depending on the execution context [shap/explainers/_deep/deep_tf.py:50-53]().
*   Handles multi-input and multi-output models by wrapping them in appropriate TensorFlow operations [shap/explainers/_gradient.py:58-60]().

### PyTorch Backend (`_PyTorchGradient`)
*   Accepts `torch.nn.Module` objects [shap/explainers/_gradient.py:62-63]().
*   Can explain intermediate layers if a tuple `(model, layer)` is passed [shap/explainers/_gradient.py:64-67]().
*   Utilizes `torch.autograd.grad` to compute the necessary gradients [shap/explainers/_deep/deep_pytorch.py:108-114]().

### Code Entity Mapping
The following diagram bridges the natural language concepts to the specific code entities in the `shap` repository.

```mermaid
graph LR
    subgraph "Code Entities"
        GE["GradientExplainer"]
        TFG["_TFGradient"]
        PTG["_PyTorchGradient"]
        SV["shap_values()"]
    end

    subgraph "Logical Concepts"
        EG["Expected Gradients"]
        LS["Local Smoothing"]
        PS["Path Sampling"]
    end

    GE -- "implements" --> EG
    GE -- "uses" --> TFG
    GE -- "uses" --> PTG
    SV -- "parameter" --> LS
    SV -- "logic" --> PS
```
Sources: [shap/explainers/_gradient.py:22-50](), [shap/explainers/_gradient.py:94-97](), [shap/explainers/_gradient.py:120-128]()

## Usage and Parameters

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `model` | `Any` | The model to be explained (TF/Keras/PyTorch) [shap/explainers/_gradient.py:55-67](). |
| `data` | `Array-like` | Background dataset used for integration [shap/explainers/_gradient.py:68-71](). |
| `batch_size` | `int` | Number of samples processed in a single gradient pass [shap/explainers/_gradient.py:48](). |
| `local_smoothing` | `float` | Standard deviation of noise added for local smoothing [shap/explainers/_gradient.py:49](). |
| `nsamples` | `int` | Number of background samples to use for the expectation [shap/explainers/_gradient.py:109-110](). |

### Multi-Output Handling
For models with multiple outputs (e.g., classification), `GradientExplainer` can explain all outputs or a subset of "top" outputs using the `ranked_outputs` parameter [shap/explainers/_gradient.py:139-145](). Ranking can be based on `max`, `min`, or `max_abs` values [shap/explainers/_gradient.py:147-149]().

Sources: [shap/explainers/_gradient.py:22-167](), [shap/explainers/_deep/deep_tf.py:49-143](), [shap/explainers/_deep/deep_pytorch.py:10-128]().

---

# Page: Model-agnostic Explainers

# Model-agnostic Explainers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/tabular_examples/model_agnostic/Simple California Demo.ipynb](notebooks/tabular_examples/model_agnostic/Simple California Demo.ipynb)
- [notebooks/tabular_examples/neural_networks/Census income classification with Keras.ipynb](notebooks/tabular_examples/neural_networks/Census income classification with Keras.ipynb)
- [shap/_serializable.py](shap/_serializable.py)
- [shap/explainers/__init__.py](shap/explainers/__init__.py)
- [shap/explainers/_additive.py](shap/explainers/_additive.py)
- [shap/explainers/_coalition.py](shap/explainers/_coalition.py)
- [shap/explainers/_exact.py](shap/explainers/_exact.py)
- [shap/explainers/_explainer.py](shap/explainers/_explainer.py)
- [shap/explainers/_kernel.py](shap/explainers/_kernel.py)
- [shap/explainers/_partition.py](shap/explainers/_partition.py)
- [shap/explainers/_permutation.py](shap/explainers/_permutation.py)
- [shap/explainers/_sampling.py](shap/explainers/_sampling.py)
- [shap/maskers/_tabular.py](shap/maskers/_tabular.py)
- [shap/utils/_legacy.py](shap/utils/_legacy.py)
- [shap/utils/_masked_model.py](shap/utils/_masked_model.py)
- [shap/utils/transformers.py](shap/utils/transformers.py)
- [tests/explainers/common.py](tests/explainers/common.py)
- [tests/explainers/test_coalition.py](tests/explainers/test_coalition.py)
- [tests/explainers/test_exact.py](tests/explainers/test_exact.py)
- [tests/explainers/test_kernel.py](tests/explainers/test_kernel.py)
- [tests/explainers/test_permutation.py](tests/explainers/test_permutation.py)
- [tests/explainers/test_sampling.py](tests/explainers/test_sampling.py)
- [tests/shap_values_baselines/test_exact_test_tabular_single_output_auto_masker_minimal_baseline.npz](tests/shap_values_baselines/test_exact_test_tabular_single_output_auto_masker_minimal_baseline.npz)
- [tests/shap_values_baselines/test_exact_test_tabular_single_output_auto_masker_single_value_baseline.npz](tests/shap_values_baselines/test_exact_test_tabular_single_output_auto_masker_single_value_baseline.npz)

</details>



Model-agnostic explainers are a key component of the SHAP (SHapley Additive exPlanations) library that can explain the output of any machine learning model, regardless of its internal structure. Unlike model-specific explainers such as `TreeExplainer` or `DeepExplainer`, these explainers treat the model as a "black box" and only require the ability to execute the model with different inputs to generate explanations [shap/explainers/_explainer.py:22-28]().

## Overview

Model-agnostic explainers use various sampling and approximation techniques to estimate SHAP values without requiring knowledge of the model's internal structure. While they are more computationally intensive than model-specific explainers, they offer the significant advantage of being able to work with any model.

### High-Level Explainer Architecture

The following diagram maps the high-level concepts to the specific code entities responsible for model-agnostic estimation.

```mermaid
flowchart TD
    subgraph "Explainer Interface [shap/explainers/_explainer.py]"
        E["Explainer (Base Class)"]
    end
    
    subgraph "Agnostic Algorithms"
        KE["KernelExplainer [shap/explainers/_kernel.py]"]
        PE["PermutationExplainer [shap/explainers/_permutation.py]"]
        PTE["PartitionExplainer [shap/explainers/_partition.py]"]
        EE["ExactExplainer [shap/explainers/_exact.py]"]
        SE["SamplingExplainer [shap/explainers/_sampling.py]"]
    end
    
    subgraph "Perturbation Engine"
        MM["MaskedModel [shap/utils/_masked_model.py]"]
        M["Masker [shap/maskers/_masker.py]"]
    end

    E -- "subclasses" --> AgnosticAlgorithms
    KE & PE & PTE & EE & SE -- "uses" --> MM
    MM -- "calls" --> M
```
Sources: [shap/explainers/_explainer.py:22-48](), [shap/utils/_masked_model.py:11-20](), [shap/explainers/_kernel.py:41-48](), [shap/explainers/_permutation.py:16-31]()

## Key Model-Agnostic Algorithms

### KernelExplainer and SamplingExplainer
The `KernelExplainer` uses a special weighted linear regression to compute Shapley values. It is the most general explainer in SHAP but can be computationally expensive for high-dimensional data [shap/explainers/_kernel.py:41-48](). `SamplingExplainer` is an extension that assumes feature independence and is more efficient for large background datasets [shap/explainers/_sampling.py:16-25]().

For details, see [KernelExplainer and SamplingExplainer](#5.1).

### PermutationExplainer
The `PermutationExplainer` approximates Shapley values by iterating through permutations of the inputs. It uses antithetic sampling (forward and backward passes) to guarantee local accuracy (additivity) [shap/explainers/_permutation.py:16-26]().

For details, see [PartitionExplainer and ExactExplainer](#5.2).

### PartitionExplainer
The `PartitionExplainer` uses a hierarchical clustering of features to compute Owen values recursively. This method is particularly effective for handling highly correlated features and offers quadratic runtime instead of exponential [shap/explainers/_partition.py:17-37]().

For details, see [PartitionExplainer and ExactExplainer](#5.2).

### ExactExplainer
The `ExactExplainer` computes SHAP values via an optimized exact enumeration of all possible feature subsets. It uses Gray code ordering to minimize the number of model evaluations by changing only one feature at a time [shap/explainers/_exact.py:24-37]().

For details, see [PartitionExplainer and ExactExplainer](#5.2).

## Masking and Model Interaction

Model-agnostic explainers rely on the `MaskedModel` utility to interact with the target function. The `MaskedModel` combines the user's model, a `masker` object, and the current input to create a binary set function [shap/utils/_masked_model.py:11-18]().

### Data Flow: From Model to Explanation

The following diagram illustrates how model-agnostic explainers bridge the gap between raw model predictions and the `Explanation` object.

```mermaid
sequenceDiagram
    participant User as User Code
    participant EXP as Explainer Subclass
    participant MM as MaskedModel [shap/utils/_masked_model.py]
    participant M as Masker [shap/maskers/_tabular.py]
    participant MOD as Model Function

    User->>EXP: __call__(X)
    EXP->>MM: init(model, masker, x)
    loop Sampling/Enumeration
        EXP->>MM: __call__(binary_mask)
        MM->>M: __call__(mask, x)
        M-->>MM: masked_samples
        MM->>MOD: predict(masked_samples)
        MOD-->>MM: raw_outputs
        MM-->>EXP: averaged_output
    end
    EXP-->>User: Explanation Object [shap/_explanation.py]
```
Sources: [shap/utils/_masked_model.py:53-67](), [shap/maskers/_tabular.py:109-149](), [shap/explainers/_explainer.py:204-211]()

## Comparison of Agnostic Explainers

| Explainer | Mathematical Basis | Complexity | Best For |
| :--- | :--- | :--- | :--- |
| **Kernel** | Weighted Linear Regression | Exponential | General black-box models |
| **Permutation** | Antithetic Sampling | Sampling-based | Fast approximations |
| **Partition** | Owen Values (Recursive) | Quadratic | Correlated features / Hierarchy |
| **Exact** | Gray Code Enumeration | $2^N$ | Small feature sets (< 15) |
| **Sampling** | IME (Independence assumption) | Sampling-based | Large background datasets |

Sources: [shap/explainers/_kernel.py:41-48](), [shap/explainers/_permutation.py:16-26](), [shap/explainers/_partition.py:17-37](), [shap/explainers/_exact.py:24-37](), [shap/explainers/_sampling.py:16-25]()

## Usage with the Explainer Factory

While you can instantiate these classes directly, the base `Explainer` class acts as a factory. By setting `algorithm="auto"`, SHAP will attempt to choose the most efficient agnostic algorithm based on the provided `model` and `masker` [shap/explainers/_explainer.py:77-85]().

```python
# The factory pattern in _explainer.py:102-133
explainer = shap.Explainer(model, masker, algorithm="permutation")
```
Sources: [shap/explainers/_explainer.py:42](), [shap/explainers/_explainer.py:77-85]()

---

# Page: KernelExplainer and SamplingExplainer

# KernelExplainer and SamplingExplainer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/tabular_examples/model_agnostic/Census income classification with scikit-learn.ipynb](notebooks/tabular_examples/model_agnostic/Census income classification with scikit-learn.ipynb)
- [notebooks/tabular_examples/model_agnostic/Multioutput Regression SHAP.ipynb](notebooks/tabular_examples/model_agnostic/Multioutput Regression SHAP.ipynb)
- [notebooks/tabular_examples/model_agnostic/Simple Kernel SHAP.ipynb](notebooks/tabular_examples/model_agnostic/Simple Kernel SHAP.ipynb)
- [notebooks/tabular_examples/model_agnostic/Squashing Effect.ipynb](notebooks/tabular_examples/model_agnostic/Squashing Effect.ipynb)
- [shap/_serializable.py](shap/_serializable.py)
- [shap/explainers/_kernel.py](shap/explainers/_kernel.py)
- [shap/explainers/_sampling.py](shap/explainers/_sampling.py)
- [shap/utils/_legacy.py](shap/utils/_legacy.py)
- [shap/utils/transformers.py](shap/utils/transformers.py)
- [tests/explainers/common.py](tests/explainers/common.py)
- [tests/explainers/test_kernel.py](tests/explainers/test_kernel.py)
- [tests/explainers/test_sampling.py](tests/explainers/test_sampling.py)

</details>



This page documents the model-agnostic explanation algorithms in SHAP that treat models as black boxes. It specifically covers the `KernelExplainer`, which implements the Kernel SHAP method, and the `SamplingExplainer`, along with associated utility functions.

## KernelExplainer

`KernelExplainer` is a method-agnostic explainer that uses a specially weighted linear regression to compute the importance of each feature [shap/explainers/_kernel.py:42-47](). It approximates Shapley values by perturbing feature subsets and observing the change in model output [shap/explainers/_kernel.py:57-64]().

### Implementation Logic

The algorithm follows these primary steps:
1.  **Initialization**: It standardizes the model and background data using utility functions like `convert_to_model` and `convert_to_data` [shap/explainers/_kernel.py:131-135]().
2.  **Symmetry and Mapping**: It identifies features that vary between the instance being explained and the background dataset [shap/explainers/_kernel.py:493-496]().
3.  **Weighted Regression**: It generates a set of binary masks (coalitions). For each mask, it constructs a synthetic data point by combining the instance and background data, then queries the model [shap/explainers/_kernel.py:615-625]().
4.  **Shapley Kernel**: Weights are assigned to these samples using the Shapley Kernel formula:
    $$\pi_{x}(z') = \frac{(M-1)}{(M \text{ choose } |z'|) |z'| (M - |z'|)}$$
    where $M$ is the number of features [shap/explainers/_kernel.py:44-47]().
5.  **L1 Regularization**: Optionally applies Lasso regression (via `sklearn.linear_model.Lasso`) to enforce sparsity in the explanations if specified by `l1_reg` [shap/explainers/_kernel.py:106, 928-940]().

### System Architecture: KernelExplainer Data Flow

The following diagram bridges the mathematical concept of Kernel SHAP to the code entities that execute the transformation.

**KernelExplainer Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User Model & Background Data"]
        Coalition["Feature Subsets (Masks)"]
        Regression["Weighted Linear Regression"]
        Values["Shapley Values"]
    end

    subgraph "Code Entity Space (shap/explainers/_kernel.py)"
        KE_Init["KernelExplainer.__init__"]
        KE_Expl["KernelExplainer.explain"]
        ConvModel["convert_to_model"]
        ConvData["convert_to_data"]
        Run["KernelExplainer.run"]
        AddSample["KernelExplainer.add_sample"]
        Solve["KernelExplainer.solve"]
    end

    Input --> KE_Init
    KE_Init --> ConvModel
    KE_Init --> ConvData
    KE_Expl --> Run
    Run --> AddSample
    AddSample --> Coalition
    Coalition --> Solve
    Solve --> Regression
    Regression --> Values
```
Sources: [shap/explainers/_kernel.py:41-116](), [shap/explainers/_kernel.py:481-510](), [shap/explainers/_kernel.py:578-610]().

## SamplingExplainer

`SamplingExplainer` is an extension of the Shapley sampling values method (also known as IME) [shap/explainers/_sampling.py:17-19](). It is designed for scenarios with large background datasets where `KernelExplainer` might be computationally prohibitive, as it samples from the background data rather than integrating over it entirely [shap/explainers/_sampling.py:20-24, 39-42]().

*   **Inheritance**: It inherits from `KernelExplainer` [shap/explainers/_sampling.py:16]().
*   **Mechanism**: It computes SHAP values under the assumption of feature independence [shap/explainers/_sampling.py:20-21]().
*   **Constraint**: It currently only supports the "identity" link function [shap/explainers/_sampling.py:57-59]().

Sources: [shap/explainers/_sampling.py:16-43](), [shap/explainers/_sampling.py:57-59]().

## Legacy Utility and Transformers

The `KernelExplainer` relies heavily on legacy utility functions and specialized handlers for modern frameworks like HuggingFace Transformers.

### Legacy Data Structures (`_legacy.py`)
These classes manage the internal representation of data and models during the regression process:
*   **`DenseData` / `SparseData`**: Wrappers for background datasets that include weights for integration [shap/utils/_legacy.py:161-201]().
*   **`Instance`**: Represents the specific observation being explained [shap/utils/_legacy.py:54-58]().
*   **`kmeans`**: A utility to summarize large background datasets into `k` representative samples to speed up Kernel SHAP [shap/utils/_legacy.py:10-51]().

### Transformers Integration (`transformers.py`)
Provides helpers for explaining NLP models:
*   **`is_transformers_lm`**: Detects if a model is a HuggingFace `PreTrainedModel` or `TFPreTrainedModel` [shap/utils/transformers.py:11-25]().
*   **`parse_prefix_suffix_for_tokenizer`**: Determines special tokens (BOS/EOS) to correctly slice encoded strings during feature perturbation [shap/utils/transformers.py:28-71]().

**Legacy Utility Interaction**
```mermaid
graph LR
    subgraph "Utility Layer (shap/utils/_legacy.py)"
        CD["convert_to_data"]
        CM["convert_to_model"]
        CI["convert_to_instance"]
        DD["DenseData"]
        MD["Model"]
    end

    subgraph "Explainer Layer"
        KE["KernelExplainer"]
    end

    KE -- calls --> CD
    KE -- calls --> CM
    KE -- calls --> CI
    CD -- creates --> DD
    CM -- creates --> MD
```
Sources: [shap/explainers/_kernel.py:25-35](), [shap/utils/_legacy.py:104-131](), [shap/utils/_legacy.py:173-201]().

## Key API Methods

| Method | Class | Description |
| :--- | :--- | :--- |
| `shap_values(X)` | `KernelExplainer` | The primary entry point. Returns a list or array of SHAP values for the input `X` [shap/explainers/_kernel.py:214-230](). |
| `explain(instance)` | `KernelExplainer` | Internal method that performs the actual regression for a single instance [shap/explainers/_kernel.py:481-510](). |
| `__call__(X)` | `SamplingExplainer` | Modern API wrapper that returns an `Explanation` object [shap/explainers/_sampling.py:61-77](). |
| `sampling_estimate` | `SamplingExplainer` | Estimates the effect of a feature by sampling permutations [shap/explainers/_sampling.py:179-200](). |

Sources: [shap/explainers/_kernel.py:214-230](), [shap/explainers/_sampling.py:61-77]().

---

# Page: PartitionExplainer and ExactExplainer

# PartitionExplainer and ExactExplainer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/tabular_examples/model_agnostic/Simple California Demo.ipynb](notebooks/tabular_examples/model_agnostic/Simple California Demo.ipynb)
- [notebooks/tabular_examples/neural_networks/Census income classification with Keras.ipynb](notebooks/tabular_examples/neural_networks/Census income classification with Keras.ipynb)
- [shap/explainers/__init__.py](shap/explainers/__init__.py)
- [shap/explainers/_additive.py](shap/explainers/_additive.py)
- [shap/explainers/_coalition.py](shap/explainers/_coalition.py)
- [shap/explainers/_exact.py](shap/explainers/_exact.py)
- [shap/explainers/_explainer.py](shap/explainers/_explainer.py)
- [shap/explainers/_partition.py](shap/explainers/_partition.py)
- [shap/explainers/_permutation.py](shap/explainers/_permutation.py)
- [shap/maskers/_tabular.py](shap/maskers/_tabular.py)
- [shap/models/_transformers_pipeline.py](shap/models/_transformers_pipeline.py)
- [shap/utils/_masked_model.py](shap/utils/_masked_model.py)
- [tests/explainers/test_coalition.py](tests/explainers/test_coalition.py)
- [tests/explainers/test_exact.py](tests/explainers/test_exact.py)
- [tests/explainers/test_explainer.py](tests/explainers/test_explainer.py)
- [tests/explainers/test_partition.py](tests/explainers/test_partition.py)
- [tests/explainers/test_permutation.py](tests/explainers/test_permutation.py)
- [tests/models/test_teacher_forcing_logits.py](tests/models/test_teacher_forcing_logits.py)
- [tests/models/test_text_generation.py](tests/models/test_text_generation.py)
- [tests/shap_values_baselines/test_exact_test_tabular_single_output_auto_masker_minimal_baseline.npz](tests/shap_values_baselines/test_exact_test_tabular_single_output_auto_masker_minimal_baseline.npz)
- [tests/shap_values_baselines/test_exact_test_tabular_single_output_auto_masker_single_value_baseline.npz](tests/shap_values_baselines/test_exact_test_tabular_single_output_auto_masker_single_value_baseline.npz)

</details>



This page documents the model-agnostic explainers in the SHAP library that leverage structured enumeration or hierarchical decomposition to compute Shapley values. These include `PartitionExplainer`, `ExactExplainer`, `PermutationExplainer`, and `AdditiveExplainer`.

## PartitionExplainer

`PartitionExplainer` computes Shapley values recursively through a hierarchy of features defined by a partition tree [shap/explainers/_partition.py:18-21](). This approach yields **Owen values**, which are a generalization of Shapley values for games with coalition structures [shap/explainers/_partition.py:21-22]().

### Key Characteristics
- **Efficiency**: With a balanced partition tree, it achieves quadratic exact runtime $O(M^2)$ relative to the number of features $M$, avoiding the exponential complexity of exact Shapley computation [shap/explainers/_partition.py:25-27]().
- **Correlation Handling**: By grouping correlated features in the hierarchy, the explainer accounts for dependencies. The total credit assigned to a group of features remains stable regardless of internal correlation structures [shap/explainers/_partition.py:28-33]().
- **Recursive Implementation**: It uses a recursive algorithm to attribute differences in model outputs across the tree nodes [shap/explainers/_partition.py:20-21]().

### Data Flow and Initialization
The explainer requires a `masker` with a `.clustering` attribute (typically produced by `shap.utils.hclust`) [shap/explainers/_partition.py:117-120](). During initialization, it pre-computes a mask matrix if the clustering is static [shap/explainers/_partition.py:136-138]().

### PartitionExplainer Logic
The following diagram illustrates the relationship between the `PartitionExplainer` and the underlying masking system.

**PartitionExplainer System Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserModel["Target Model"]
        FeatureHierarchy["Feature Partition Tree"]
    end

    subgraph "Code Entity Space"
        PE["PartitionExplainer (shap/explainers/_partition.py)"]
        MM["MaskedModel (shap/utils/_masked_model.py)"]
        M["Partition Masker (shap/maskers/_tabular.py)"]
        HC["hclust (shap/utils/_clustering.py)"]
    end

    UserModel --> PE
    FeatureHierarchy --> HC
    HC --> M
    M --> PE
    PE --> MM
    MM -->|evaluates| UserModel
```
Sources: [shap/explainers/_partition.py:49-98](), [shap/maskers/_tabular.py:79-90](), [shap/utils/_masked_model.py:11-27]()

---

## ExactExplainer

`ExactExplainer` computes SHAP values via exhaustive enumeration of all $2^M$ possible feature subsets [shap/explainers/_exact.py:25-26](). 

### Optimization Techniques
To minimize model evaluations, `ExactExplainer` employs:
1. **Gray Codes**: For standard Shapley values, it orders subsets using Gray codes to ensure only one feature changes between sequential evaluations [shap/explainers/_exact.py:30-31]().
2. **Greedy Sorting**: For Owen values (hierarchical structures), it uses a greedy method to minimize sequential differences [shap/explainers/_exact.py:31-32]().
3. **Caching**: It caches Gray code patterns to avoid redundant generation [shap/explainers/_exact.py:91-92]().

### Usage Constraints
- **Standard SHAP**: Recommended for models with $< 15$ varying features [shap/explainers/_exact.py:27-28]().
- **Owen Values**: Recommended for models with $< 100$ varying features when using hierarchical clustering [shap/explainers/_exact.py:28-30]().

Sources: [shap/explainers/_exact.py:24-37](), [shap/explainers/_exact.py:116-119]()

---

## PermutationExplainer

`PermutationExplainer` approximates Shapley values by iterating through permutations of inputs [shap/explainers/_permutation.py:17-18]().

### Antithetic Sampling
The explainer guarantees local accuracy (additivity) by processing permutations in both forward and reverse directions [shap/explainers/_permutation.py:19-21](). This "antithetic sampling" provides exact SHAP values for models with up to second-order interactions in a single pass [shap/explainers/_permutation.py:21-22]().

### Implementation Details
- **MaskedModel Integration**: It wraps the model and masker into a `MaskedModel` instance for the current row [shap/explainers/_permutation.py:145]().
- **Varying Inputs**: It identifies which features actually differ from the background to skip redundant calculations via `fm.varying_inputs()` [shap/explainers/_permutation.py:164]().

**Permutation Sampling Flow**
```mermaid
graph LR
    subgraph "Execution Loop"
        Row["explain_row"] --> MM["MaskedModel"]
        MM --> P["Generate Permutation"]
        P --> FWD["Forward Pass"]
        P --> REV["Reverse Pass (Antithetic)"]
        FWD --> Accum["Accumulate Phi"]
        REV --> Accum
    end
```
Sources: [shap/explainers/_permutation.py:132-150](), [shap/explainers/_permutation.py:163-175]()

---

## AdditiveExplainer

`AdditiveExplainer` is a specialized, high-speed explainer for **Generalized Additive Models (GAMs)** [shap/explainers/_additive.py:10-11]().

### Implementation Logic
It assumes the model contains only first-order effects. It calculates SHAP values by:
1. Computing a `_zero_offset` (base value) [shap/explainers/_additive.py:78]().
2. Computing per-feature offsets by toggling individual features against the background [shap/explainers/_additive.py:79-81]().
3. Summing these offsets to determine the `expected_value` [shap/explainers/_additive.py:83]().

### Supported Models
It specifically integrates with `interpret.glassbox.ExplainableBoostingClassifier` (EBMs), provided they have no interaction terms [shap/explainers/_additive.py:49-51](), [shap/explainers/_additive.py:115-117]().

Sources: [shap/explainers/_additive.py:10-16](), [shap/explainers/_additive.py:72-84]()

---

## MaskedModel Utility

All model-agnostic explainers rely on the `MaskedModel` class to manage the interaction between the model, the masker, and the background data [shap/utils/_masked_model.py:11-18]().

| Feature | Description | File Reference |
|:---|:---|:---|
| **Delta Masking** | Efficiently updates only changed features instead of re-masking everything. | [shap/utils/_masked_model.py:55-57]() |
| **Invariants** | Skips evaluation if masked features are identical to background values. | [shap/utils/_masked_model.py:30-33]() |
| **Link Linearization** | Linearizes non-linear link functions (e.g., logit) to maintain additivity. | [shap/utils/_masked_model.py:147-150]() |

Sources: [shap/utils/_masked_model.py:11-53]()

---

# Page: Visualization System

# Visualization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [javascript/index.jsx](javascript/index.jsx)
- [javascript/package-lock.json](javascript/package-lock.json)
- [javascript/package.json](javascript/package.json)
- [javascript/webpack.config.js](javascript/webpack.config.js)
- [shap/plots/_bar.py](shap/plots/_bar.py)
- [shap/plots/_beeswarm.py](shap/plots/_beeswarm.py)
- [shap/plots/_heatmap.py](shap/plots/_heatmap.py)
- [shap/plots/_image.py](shap/plots/_image.py)
- [shap/plots/_text.py](shap/plots/_text.py)
- [shap/plots/_violin.py](shap/plots/_violin.py)
- [shap/plots/_waterfall.py](shap/plots/_waterfall.py)
- [shap/plots/resources/bundle.js](shap/plots/resources/bundle.js)

</details>



The Visualization System is a core component of the SHAP library that renders SHAP values in various formats to help users interpret and understand model predictions. It provides both static plots using Matplotlib and interactive visualizations with JavaScript for use in notebook environments. The visualization system transforms complex SHAP value explanations into intuitive visual representations that make model behavior more interpretable.

## System Architecture

The SHAP Visualization System consists of two main rendering backends (Matplotlib and JavaScript) and multiple plot types specialized for different use cases and data types.

```mermaid
flowchart TD
    subgraph "Explanation Data"
        Explanation["Explanation Object<br/>- values<br/>- base_values<br/>- data<br/>- feature_names"]
    end

    subgraph "Visualization System"
        direction TB
        PlotFunctions["Plot Functions"]
        CommonUtils["Common Utilities<br/>- colors<br/>- labels<br/>- data formatting"]
        
        subgraph "Rendering Backends"
            MatplotlibBackend["Matplotlib Backend<br/>(Static Plots)"]
            JavaScriptBackend["JavaScript Backend<br/>(Interactive Plots)"]
        end

        PlotFunctions --> CommonUtils
        PlotFunctions --> MatplotlibBackend
        PlotFunctions --> JavaScriptBackend
    end

    subgraph "Visualization Types"
        GlobalExplanations["Global Explanations<br/>(Dataset-Level)"]
        LocalExplanations["Local Explanations<br/>(Instance-Level)"]
        SpecializedVisualizations["Special Data Types<br/>(Text, Image)"]
    end

    Explanation --> PlotFunctions
    MatplotlibBackend --> GlobalExplanations
    MatplotlibBackend --> LocalExplanations
    MatplotlibBackend --> SpecializedVisualizations
    JavaScriptBackend --> LocalExplanations
    JavaScriptBackend --> SpecializedVisualizations
```

Sources: 
- [shap/plots/_beeswarm.py:1-518]()
- [shap/plots/_image.py:1-596]()
- [shap/plots/_text.py:1-647]()

## Visualization Plot Types

The SHAP library provides various plot types optimized for different explanation scenarios. For a comprehensive guide on each plot type, see [Plot Types](#6.1).

```mermaid
classDiagram
    class ExplanationPlots {
        Transforms Explanation objects into visual representations
    }
    
    class GlobalExplanations {
        Shows overall feature importance
        across entire dataset
    }
    
    class LocalExplanations {
        Explains individual predictions
        Shows feature contributions
    }
    
    class SpecialDataTypes {
        Visualizes non-tabular data
    }
    
    ExplanationPlots --> GlobalExplanations
    ExplanationPlots --> LocalExplanations
    ExplanationPlots --> SpecialDataTypes
    
    GlobalExplanations --> beeswarm["beeswarm()"]
    GlobalExplanations --> bar["bar()"]
    GlobalExplanations --> violin["violin()"]
    GlobalExplanations --> heatmap["heatmap()"]
    
    LocalExplanations --> waterfall["waterfall()"]
    LocalExplanations --> force["force()"]
    LocalExplanations --> decision_plot["decision_plot()"]
    
    SpecialDataTypes --> image["image()"]
    SpecialDataTypes --> text["text()"]
```

Sources:
- [shap/plots/_beeswarm.py:40-108]()
- [shap/plots/_bar.py:22-77]()
- [shap/plots/_waterfall.py:16-45]()
- [shap/plots/_violin.py:25-105]()
- [shap/plots/_heatmap.py:11-72]()
- [shap/plots/_image.py:27-83]()
- [shap/plots/_text.py:31-84]()

## Matplotlib-based Visualizations

Most SHAP visualizations are built on Matplotlib, providing static but highly customizable plots. These functions typically accept a multi-row or single-row `Explanation` object and render it according to specific visualization logic.

### Key Static Plots

| Plot Type | Function | Purpose |
|-----------|----------|---------|
| **Beeswarm** | `beeswarm()` | Shows distribution of SHAP values per feature, colored by feature value [shap/plots/_beeswarm.py:40-108](). |
| **Bar** | `bar()` | Creates global feature importance (mean absolute SHAP) or local importance plots [shap/plots/_bar.py:22-77](). |
| **Waterfall** | `waterfall()` | Explains a single prediction by showing how features move the model from the base value [shap/plots/_waterfall.py:16-45](). |
| **Violin** | `violin()` | Shows the density distribution of SHAP values for each feature [shap/plots/_violin.py:25-105](). |
| **Heatmap** | `heatmap()` | Visualizes population substructure using supervised clustering of explanations [shap/plots/_heatmap.py:11-72](). |

For detailed parameters and usage examples of these static plots, see [Plot Types](#6.1).

Sources:
- [shap/plots/_beeswarm.py:109-133]()
- [shap/plots/_bar.py:80-111]()
- [shap/plots/_waterfall.py:52-66]()
- [shap/plots/_heatmap.py:74-98]()

## JavaScript-based Visualizations

For interactive displays in Jupyter notebooks or HTML exports, SHAP utilizes a JavaScript backend. These visualizations are built using React and D3.js.

### Interactive Components

The JavaScript system is centered around the `force` plot, which provides an interactive view of feature contributions. The system uses a webpack build pipeline to bundle React components into a `bundle.js` file [javascript/webpack.config.js:1-54]().

*   **`AdditiveForceVisualizer`**: Renders a single instance explanation with interactive hover effects [javascript/index.jsx:5-13]().
*   **`AdditiveForceArrayVisualizer`**: Renders multiple instances stacked together, allowing for exploration of patterns across a dataset [javascript/index.jsx:6-13]().

For details on the JavaScript build process and interactive component architecture, see [JavaScript Visualizations](#6.2).

Sources:
- [javascript/package.json:1-40]()
- [javascript/index.jsx:1-24]()
- [shap/plots/resources/bundle.js:1-2]()

## Special Data Type Visualizations

The SHAP visualization system includes specialized plots for non-tabular data such as images and text.

### Image Visualizations
The `image()` function overlays SHAP values on input images. It can handle multi-channel data and grayscale conversions, using color maps (defaulting to `red_transparent_blue`) to indicate positive and negative feature importance [shap/plots/_image.py:27-136]().

### Text Visualizations
The `text()` function produces interactive HTML where tokens are highlighted and colored. Users can click on tokens to toggle the display of the specific SHAP values assigned to them [shap/plots/_text.py:31-84]().

Sources:
- [shap/plots/_image.py:85-136]()
- [shap/plots/_text.py:86-143]()

## Common Utilities

The visualization system shares several utility modules:
*   **`shap.plots.colors`**: Provides standard color maps like `red_blue` and `red_white_blue` [shap/plots/_heatmap.py:6-17]().
*   **`shap.plots._labels`**: Contains localized strings and template labels for plot axes and legends [shap/plots/_beeswarm.py:23-55]().
*   **`shap.plots._utils`**: Shared logic for sorting, clustering (e.g., `convert_ordering`), and handling dendrogram coordinates [shap/plots/_bar.py:14-14]().

Sources:
- [shap/plots/_beeswarm.py:22-30]()
- [shap/plots/_bar.py:10-15]()
- [shap/plots/_heatmap.py:5-9]()

---

# Page: Plot Types

# Plot Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/api_examples/explainers/GPUTree.ipynb](notebooks/api_examples/explainers/GPUTree.ipynb)
- [notebooks/api_examples/explainers/Permutation.ipynb](notebooks/api_examples/explainers/Permutation.ipynb)
- [notebooks/api_examples/plots/bar.ipynb](notebooks/api_examples/plots/bar.ipynb)
- [notebooks/api_examples/plots/beeswarm.ipynb](notebooks/api_examples/plots/beeswarm.ipynb)
- [notebooks/api_examples/plots/heatmap.ipynb](notebooks/api_examples/plots/heatmap.ipynb)
- [notebooks/api_examples/plots/image.ipynb](notebooks/api_examples/plots/image.ipynb)
- [notebooks/api_examples/plots/scatter.ipynb](notebooks/api_examples/plots/scatter.ipynb)
- [notebooks/api_examples/plots/text.ipynb](notebooks/api_examples/plots/text.ipynb)
- [notebooks/api_examples/plots/violin.ipynb](notebooks/api_examples/plots/violin.ipynb)
- [shap/actions/__init__.py](shap/actions/__init__.py)
- [shap/plots/__init__.py](shap/plots/__init__.py)
- [shap/plots/_bar.py](shap/plots/_bar.py)
- [shap/plots/_beeswarm.py](shap/plots/_beeswarm.py)
- [shap/plots/_decision.py](shap/plots/_decision.py)
- [shap/plots/_embedding.py](shap/plots/_embedding.py)
- [shap/plots/_force.py](shap/plots/_force.py)
- [shap/plots/_force_matplotlib.py](shap/plots/_force_matplotlib.py)
- [shap/plots/_group_difference.py](shap/plots/_group_difference.py)
- [shap/plots/_heatmap.py](shap/plots/_heatmap.py)
- [shap/plots/_image.py](shap/plots/_image.py)
- [shap/plots/_monitoring.py](shap/plots/_monitoring.py)
- [shap/plots/_partial_dependence.py](shap/plots/_partial_dependence.py)
- [shap/plots/_scatter.py](shap/plots/_scatter.py)
- [shap/plots/_style.py](shap/plots/_style.py)
- [shap/plots/_text.py](shap/plots/_text.py)
- [shap/plots/_utils.py](shap/plots/_utils.py)
- [shap/plots/_violin.py](shap/plots/_violin.py)
- [shap/plots/_waterfall.py](shap/plots/_waterfall.py)
- [shap/plots/colors/__init__.py](shap/plots/colors/__init__.py)
- [shap/plots/colors/_colorconv.py](shap/plots/colors/_colorconv.py)
- [shap/plots/colors/_colors.py](shap/plots/colors/_colors.py)
- [shap/utils/_types.py](shap/utils/_types.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/maskers/test_custom.py](tests/maskers/test_custom.py)
- [tests/plots/baseline/test_beeswarm_no_group_remaining.png](tests/plots/baseline/test_beeswarm_no_group_remaining.png)
- [tests/plots/baseline/test_force_array_js.png](tests/plots/baseline/test_force_array_js.png)
- [tests/plots/baseline/test_force_js.png](tests/plots/baseline/test_force_js.png)
- [tests/plots/baseline/test_scatter_categorical.png](tests/plots/baseline/test_scatter_categorical.png)
- [tests/plots/baseline/test_summary_bar_multiclass.png](tests/plots/baseline/test_summary_bar_multiclass.png)
- [tests/plots/baseline/test_summary_multiclass_explanation.png](tests/plots/baseline/test_summary_multiclass_explanation.png)
- [tests/plots/baseline/test_summary_violin_regression.png](tests/plots/baseline/test_summary_violin_regression.png)
- [tests/plots/conftest.py](tests/plots/conftest.py)
- [tests/plots/test_bar.py](tests/plots/test_bar.py)
- [tests/plots/test_beeswarm.py](tests/plots/test_beeswarm.py)
- [tests/plots/test_decision.py](tests/plots/test_decision.py)
- [tests/plots/test_dependence.py](tests/plots/test_dependence.py)
- [tests/plots/test_dependence_string_features.py](tests/plots/test_dependence_string_features.py)
- [tests/plots/test_force.py](tests/plots/test_force.py)
- [tests/plots/test_force_js.py](tests/plots/test_force_js.py)
- [tests/plots/test_image.py](tests/plots/test_image.py)
- [tests/plots/test_scatter.py](tests/plots/test_scatter.py)
- [tests/plots/test_summary.py](tests/plots/test_summary.py)
- [tests/plots/test_violin.py](tests/plots/test_violin.py)
- [tests/plots/test_waterfall.py](tests/plots/test_waterfall.py)

</details>



This page documents the visualization components available in the SHAP library. These plotting functions are designed to help users interpret and understand model explanations by visualizing SHAP values in different ways. Each plot type serves a specific purpose and provides insights into how features contribute to model predictions.

For information about the underlying explanation system, see [Explanation Objects](2.2).
For information about JavaScript visualizations, see [JavaScript Visualizations](6.2).

## Plot Categories Overview

SHAP offers several plot types that can be categorized based on their primary purpose:

```mermaid
flowchart TD
    Explanation["shap.Explanation"] --> GlobalPlots["Global Explanation Plots"]
    Explanation --> LocalPlots["Local Explanation Plots"]
    Explanation --> SpecialDataPlots["Special Data Type Plots"]
    Explanation --> FeaturePlots["Feature Relationship Plots"]
    
    GlobalPlots --> Beeswarm["shap.plots.beeswarm()"]
    GlobalPlots --> Bar["shap.plots.bar()"]
    GlobalPlots --> Violin["shap.plots.violin()"]
    GlobalPlots --> Heatmap["shap.plots.heatmap()"]
    
    LocalPlots --> Waterfall["shap.plots.waterfall()"]
    LocalPlots --> Force["shap.plots.force()"]
    LocalPlots --> Decision["shap.plots.decision()"]
    
    SpecialDataPlots --> Image["shap.plots.image()"]
    SpecialDataPlots --> Text["shap.plots.text()"]
    
    FeaturePlots --> Scatter["shap.plots.scatter()"]
    FeaturePlots --> PartDep["shap.plots.partial_dependence()"]
    
    style Explanation fill:#f8f8f8,stroke:#000
```

Sources: [shap/plots/_beeswarm.py:40-57](), [shap/plots/_bar.py:22-31](), [shap/plots/_violin.py:25-48](), [shap/plots/_waterfall.py:16-45](), [shap/plots/_image.py:27-39](), [shap/plots/_text.py:31-40](), [shap/plots/_scatter.py:23-41](), [shap/plots/_force.py:30-45](), [shap/plots/_decision.py:166-213](), [shap/plots/_heatmap.py:11-21]()

## Global Explanation Plots

Global explanation plots help understand model behavior across an entire dataset. They show which features are most important for the model overall.

### Beeswarm Plot

The beeswarm plot displays the distribution of SHAP values for each feature across multiple instances. Each dot represents the SHAP value for a feature in a specific instance. Features are ordered by importance.

```python
shap.plots.beeswarm(shap_values, max_display=10, order=shap.Explanation.abs.mean(0))
```

Key parameters:
- `shap_values`: An `Explanation` object containing a matrix of SHAP values (# samples x # features) [shap/plots/_beeswarm.py:62-64]().
- `max_display`: How many top features to include in the plot (default 10) [shap/plots/_beeswarm.py:66-68]().
- `order`: Sorting order, defaults to `Explanation.abs.mean(0)` [shap/plots/_beeswarm.py:43-43]().
- `group_remaining_features`: If True, sums SHAP values of features beyond `max_display` into a single row [shap/plots/_beeswarm.py:94-96]().

Sources: [shap/plots/_beeswarm.py:40-108](), [shap/plots/_beeswarm.py:113-124]()

### Bar Plot

The bar plot shows aggregate feature importance. It can handle single instances (local), multiple instances (global), or cohorts (comparison).

```python
shap.plots.bar(shap_values, max_display=10)
```

Key behaviors:
- **Global**: Passing a multi-row `Explanation` creates a global feature importance plot by taking the mean absolute value [shap/plots/_bar.py:37-38](), [shap/plots/_bar.py:104-106]().
- **Local**: Passing a single row (e.g., `shap_values[0]`) creates a local importance plot [shap/plots/_bar.py:40-41]().
- **Cohorts**: Passing a `shap.Cohorts` object or a dictionary of `Explanation` objects creates a grouped bar plot for comparison [shap/plots/_bar.py:43-45](), [shap/plots/_bar.py:82-85]().

Sources: [shap/plots/_bar.py:22-131]()

### Heatmap Plot

The heatmap plot visualizes SHAP values across multiple instances, showing patterns in feature effects using supervised clustering.

```python
shap.plots.heatmap(shap_values, instance_order=shap.Explanation.hclust(), max_display=10)
```

Implementation details:
- By default, it clusters instances using `shap.utils.hclust_ordering` to show population substructure [shap/plots/_heatmap.py:28-29]().
- It plots an $f(x)$ line chart (sum of SHAP values) above the heatmap to show total model output per instance [shap/plots/_heatmap.py:154-161]().
- A bar plot on the right spine shows the global importance of each feature [shap/plots/_heatmap.py:163-171]().

Sources: [shap/plots/_heatmap.py:11-72](), [shap/plots/_heatmap.py:73-130]()

## Local Explanation Plots

### Waterfall Plot

The waterfall plot shows how each feature contributes to a single prediction, starting from the `base_values` (expected value) and ending at $f(x)$ [shap/plots/_waterfall.py:19-22]().

Key parameters:
- `shap_values`: Must be a **one-dimensional** `Explanation` object [shap/plots/_waterfall.py:30-31]().
- `max_display`: Smallest magnitude features are grouped into an "other features" row if they exceed this limit [shap/plots/_waterfall.py:24-27]().

Sources: [shap/plots/_waterfall.py:16-66](), [shap/plots/_waterfall.py:149-151]()

### Force Plot

Visualizes SHAP values with an additive force layout. It supports both interactive JavaScript and static Matplotlib outputs.

```python
shap.plots.force(base_value, shap_values, features, matplotlib=True)
```

Implementation logic:
- If `matplotlib=True`, it calls `shap.plots._force_matplotlib.draw_additive_plot` [shap/plots/_force.py:23-23]().
- If `matplotlib=False`, it generates a JavaScript visualization (see [JavaScript Visualizations](6.2)) [shap/plots/_force.py:78-81]().
- It requires the `base_value` (expected value) as the first parameter [shap/plots/_force.py:51-54]().

Sources: [shap/plots/_force.py:30-97](), [shap/plots/_force.py:98-136]()

## Special Data Type Plots

### Image Plot

Visualizes SHAP values for image inputs, highlighting pixel contributions.

```python
shap.plots.image(shap_values, pixel_values, labels)
```

Data Flow:
1. Accepts an `Explanation` object or raw arrays [shap/plots/_image.py:85-86]().
2. If multi-channel non-RGB data is provided, it uses `kmeans` to create a 3-channel visualization [shap/plots/_image.py:151-160]().
3. It uses a custom colormap `colors.red_transparent_blue` by default [shap/plots/_image.py:36-36]().
4. SHAP values are overlaid on grayscale or RGB versions of the input images [shap/plots/_image.py:148-167]().

Sources: [shap/plots/_image.py:27-103](), [shap/plots/_image.py:132-177]()

### Text Plot

Interactive HTML-based visualization for text explanations.

- **Interaction**: Users can click on tokens to toggle the display of SHAP values [shap/plots/_text.py:43-44]().
- **Grouping**: Uses a `grouping_threshold` to visualize entire chunks if substring effects are small [shap/plots/_text.py:56-61]().
- **Implementation**: Generates a UUID for the HTML/JS container to avoid conflicts in notebooks [shap/plots/_text.py:98-98]().

Sources: [shap/plots/_text.py:31-84](), [shap/plots/_text.py:175-195]()

## Feature Relationship Plots

### Scatter Plot

Shows the relationship between a feature value and its SHAP value.

```python
shap.plots.scatter(shap_values[:, "Feature A"], color=shap_values[:, "Feature B"])
```

- **Interactions**: If `color` is an `Explanation` object, SHAP automatically picks the feature with the strongest interaction using `shap.utils.approximate_interactions` [shap/plots/_scatter.py:65-70]().
- **Categorical Data**: Includes `x_jitter` support to improve readability for discrete features [shap/plots/_scatter.py:81-84]().
- **Density**: Displays a light histogram along the x-axis by default [shap/plots/_scatter.py:75-79]().

Sources: [shap/plots/_scatter.py:23-130](), [shap/plots/_scatter.py:135-146]()

## System Architecture: Plotting Pipeline

The following diagram bridges the high-level plot functions with the underlying data processing utilities.

```mermaid
flowchart LR
    subgraph NaturalLanguage["User API"]
        BeeswarmCall["shap.plots.beeswarm()"]
        BarCall["shap.plots.bar()"]
        HeatmapCall["shap.plots.heatmap()"]
    end

    subgraph CodeEntity["Internal Logic (shap.plots._utils)"]
        ConvOrd["convert_ordering()"]
        GetSort["get_sort_order()"]
        MergeNodes["merge_nodes()"]
        Dendro["dendrogram_coords()"]
    end

    subgraph DataStructures["Data Handling"]
        ExpObj["shap.Explanation"]
        OpChain["shap.utils.OpChain"]
    end

    BeeswarmCall --> ConvOrd
    BarCall --> ConvOrd
    HeatmapCall --> ConvOrd
    
    ConvOrd --> OpChain
    OpChain --> ExpObj
    
    BarCall --> GetSort
    BarCall --> MergeNodes
    BarCall --> Dendro
```

Sources: [shap/plots/_utils.py:31-39](), [shap/plots/_utils.py:42-80](), [shap/plots/_utils.py:83-132](), [shap/plots/_utils.py:135-145](), [shap/plots/_bar.py:14-14](), [shap/plots/_beeswarm.py:24-30]()

## Implementation Details: Summary Plots

Summary plots (Beeswarm and Violin) share significant logic regarding how they handle multi-output vs single-output data.

| Feature | Beeswarm (`_beeswarm.py`) | Violin (`_violin.py`) |
| :--- | :--- | :--- |
| **Input Type** | Requires `Explanation` [shap/plots/_beeswarm.py:109]() | `Explanation` or `ndarray` [shap/plots/_violin.py:53]() |
| **Sorting** | `convert_ordering` [shap/plots/_beeswarm.py:143]() | `np.argsort` on magnitudes [shap/plots/_violin.py:175]() |
| **Coloring** | `colors.red_blue` (default) [shap/plots/_beeswarm.py:159]() | `colors.blue_rgb` or cmap [shap/plots/_violin.py:136]() |
| **Outliers** | Individual dots [shap/plots/_beeswarm.py:58]() | Points in "violin" mode [shap/plots/_violin.py:63]() |

Sources: [shap/plots/_beeswarm.py:109-163](), [shap/plots/_violin.py:109-151](), [shap/plots/_violin.py:173-179]()

---

# Page: JavaScript Visualizations

# JavaScript Visualizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/test_js.yml](.github/workflows/test_js.yml)
- [data/a1a.svmlight](data/a1a.svmlight)
- [javascript/.npmignore](javascript/.npmignore)
- [javascript/Makefile](javascript/Makefile)
- [javascript/README.md](javascript/README.md)
- [javascript/babel.config.js](javascript/babel.config.js)
- [javascript/index.jsx](javascript/index.jsx)
- [javascript/jest.config.js](javascript/jest.config.js)
- [javascript/package-lock.json](javascript/package-lock.json)
- [javascript/package.json](javascript/package.json)
- [javascript/test_bundle.js](javascript/test_bundle.js)
- [javascript/tests/__snapshots__/render.spec.jsx.snap](javascript/tests/__snapshots__/render.spec.jsx.snap)
- [javascript/tests/render.spec.jsx](javascript/tests/render.spec.jsx)
- [javascript/visualizers/AdditiveForceArrayVisualizer.jsx](javascript/visualizers/AdditiveForceArrayVisualizer.jsx)
- [javascript/visualizers/AdditiveForceVisualizer.jsx](javascript/visualizers/AdditiveForceVisualizer.jsx)
- [javascript/visualizers/SimpleListVisualizer.jsx](javascript/visualizers/SimpleListVisualizer.jsx)
- [javascript/visualizers/color-set.js](javascript/visualizers/color-set.js)
- [javascript/visualizers/index.jsx](javascript/visualizers/index.jsx)
- [javascript/webpack.config.js](javascript/webpack.config.js)
- [shap/plots/resources/bundle.js](shap/plots/resources/bundle.js)

</details>



This document describes the JavaScript-based interactive visualization system used in SHAP for displaying model explanations. It covers the architecture, components, the webpack build pipeline, and how the system integrates with Jupyter/HTML outputs.

## Overview

SHAP's JavaScript visualizations provide interactive, browser-based representations of model explanations. These visualizations are primarily built using **React** and **D3.js**, allowing users to explore and interact with explanations. The system is designed to work in Jupyter notebooks as well as standalone web applications by embedding a pre-compiled `bundle.js`.

```mermaid
graph TD
    subgraph "Python Environment"
        Expl["Explanation Object"]
        ForcePlot["shap.plots.force()"]
    end
    
    subgraph "Build Pipeline"
        JSX["React/JSX Source"]
        Webpack["Webpack + Babel"]
        Bundle["bundle.js"]
    end
    
    subgraph "Browser / Jupyter"
        Global["window.SHAP"]
        AFV["AdditiveForceVisualizer"]
        AFAV["AdditiveForceArrayVisualizer"]
    end
    
    Expl --> ForcePlot
    JSX --> Webpack
    Webpack --> Bundle
    Bundle -- "Embedded in HTML" --> Global
    ForcePlot -- "Serializes Data" --> Global
    Global --> AFV
    Global --> AFAV
```
Sources: [javascript/index.jsx:1-24](), [javascript/webpack.config.js:26-54](), [shap/plots/resources/bundle.js:1-5]()

## Core Components

The JavaScript visualization system consists of several React components exposed via a global `SHAP` object on the `window` scope.

### AdditiveForceVisualizer
This component creates interactive force plots for individual predictions. It visualizes how features contribute to moving the prediction from a `baseValue` to the final output value.

*   **Data Flow**: Receives `features`, `baseValue`, and `link` function via props [javascript/visualizers/AdditiveForceVisualizer.jsx:159-171]().
*   **Rendering**: Uses D3 `scaleLinear` to map feature effects to horizontal positions and `axisBottom` for the coordinate system [javascript/visualizers/AdditiveForceVisualizer.jsx:138-145]().
*   **Interactivity**: Implements tooltips and hover effects via `hoverLabel` and `hoverLabelBacking` elements [javascript/visualizers/AdditiveForceVisualizer.jsx:45-78]().

### AdditiveForceArrayVisualizer
An extension of the force plot designed to visualize multiple predictions simultaneously, enabling comparison across different instances.

*   **Layout**: Organizes multiple force plots vertically. It calculates the `nearestExpIndex` based on mouse position to provide details on demand [javascript/visualizers/AdditiveForceArrayVisualizer.jsx:177-202]().
*   **Customization**: Supports custom color maps via `plot_cmap` and time-based x-axis formatting if `ordering_keys_time_format` is provided [javascript/visualizers/AdditiveForceArrayVisualizer.jsx:90-114]().
*   **Scaling**: Uses a `scaleLinear` for the x-axis and y-axis, with the y-axis typically representing the model output or specific feature effects [javascript/visualizers/AdditiveForceArrayVisualizer.jsx:131-146]().

### SimpleListVisualizer
A basic list-based representation of feature contributions [javascript/index.jsx:4-13]().

```mermaid
classDiagram
    class AdditiveForceVisualizer {
        +props features
        +props baseValue
        +props link
        +draw()
        +mouseMoved()
    }
    class AdditiveForceArrayVisualizer {
        +props explanations
        +props plot_cmap
        +internalDraw()
        +mouseMoved()
    }
    class window_SHAP {
        +AdditiveForceVisualizer
        +AdditiveForceArrayVisualizer
        +React
        +ReactDOM
    }
    window_SHAP o-- AdditiveForceVisualizer
    window_SHAP o-- AdditiveForceArrayVisualizer
```
Sources: [javascript/index.jsx:10-24](), [javascript/visualizers/AdditiveForceVisualizer.jsx:19-25](), [javascript/visualizers/AdditiveForceArrayVisualizer.jsx:26-35]()

## Build Pipeline and Integration

The JavaScript source is located in the `/javascript` directory and must be compiled into a single bundle for use by the Python library.

### Webpack Configuration
The build process is managed by **Webpack** and **Babel**.
*   **Transpilation**: `babel-loader` uses `@babel/preset-env` and `@babel/preset-react` to convert JSX and modern JS into a compatible format [javascript/webpack.config.js:13-20]().
*   **Output**: The primary entry point is `index.jsx`, which bundles all visualizers into `build/bundle.js` [javascript/webpack.config.js:28-35]().
*   **Library Target**: A secondary build target exports the visualizers as a `commonjs2` library for use in other JS environments [javascript/webpack.config.js:43-53]().

### Embedding in Python
The compiled `bundle.js` is stored in `shap/plots/resources/bundle.js` [shap/plots/resources/bundle.js:1-5](). When `shap.plots.force()` is called in a Jupyter notebook:
1.  The Python code generates an HTML container.
2.  The contents of `bundle.js` are injected into the output cell (or linked if hosted).
3.  The explanation data is serialized to JSON and passed to the `window.SHAP.ReactDom.render` method [javascript/index.jsx:17-23]().

### CI/CD Verification
A GitHub Action `test_js.yml` ensures that the committed `bundle.js` in the Python resources matches the result of a fresh `npm run build` from the source JSX files. This prevents the source and the shipped bundle from drifting [ .github/workflows/test_js.yml:33-47]().

Sources: [javascript/package.json:10-15](), [javascript/webpack.config.js:1-54](), [.github/workflows/test_js.yml:5-31]()

## Implementation Details

### Data Flow and Scaling
The visualizers use D3 to transform raw SHAP values into visual coordinates.

| Step | Function/Logic | File Reference |
| :--- | :--- | :--- |
| **Link Function** | Converts raw SHAP sums to model output (e.g., logit to probability). | [AdditiveForceVisualizer.jsx:164-171]() |
| **Domain Calculation** | Determines the axis limits based on the maximum positive/negative effects. | [AdditiveForceVisualizer.jsx:181-186]() |
| **Coordinate Mapping** | `scaleLinear` maps effects to pixel widths. | [AdditiveForceArrayVisualizer.jsx:131-137]() |
| **Debouncing** | `redraw` is debounced to 200ms to handle window resize events efficiently. | [AdditiveForceArrayVisualizer.jsx:34]() |

### Color Mapping
The system uses a set of default colors (typically red for positive influence, blue for negative) defined in `color-set.js`. Users can override these by passing a `plot_cmap` string or an array of hex codes [javascript/visualizers/AdditiveForceVisualizer.jsx:82-98]().

```mermaid
flowchart LR
    subgraph "Data Transformation"
        Raw["Raw SHAP Values"]
        Base["Base Value"]
        Link["Link Function"]
        Output["Scaled Output"]
    end
    
    subgraph "D3 Rendering"
        Scale["d3.scaleLinear"]
        Axis["d3.axisBottom"]
        Path["d3.line / d3.shape"]
    end
    
    Raw --> Link
    Base --> Link
    Link --> Output
    Output --> Scale
    Scale --> Axis
    Scale --> Path
```
Sources: [javascript/visualizers/AdditiveForceVisualizer.jsx:164-195](), [javascript/visualizers/AdditiveForceArrayVisualizer.jsx:131-146]()

## Testing
JavaScript components are tested using **Jest** and **React Testing Library**.
*   **Snapshots**: `render.spec.jsx` uses Jest snapshots to ensure the SVG structure remains consistent [javascript/tests/__snapshots__/render.spec.jsx.snap:1-136]().
*   **Environment**: Tests run in a `jsdom` environment to simulate a browser [javascript/jest.config.js:7-8]().
*   **D3 Mapping**: Specific module mappings are required in `jest.config.js` to handle D3's ESM distribution [javascript/jest.config.js:2-6]().

Sources: [javascript/package.json:33-38](), [javascript/jest.config.js:1-9](), [javascript/tests/render.spec.jsx:1-20]()

---

# Page: Model Integration

# Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shap/explainers/_linear.py](shap/explainers/_linear.py)
- [shap/explainers/_tree.py](shap/explainers/_tree.py)
- [shap/maskers/_fixed.py](shap/maskers/_fixed.py)
- [shap/maskers/_image.py](shap/maskers/_image.py)
- [shap/maskers/_masker.py](shap/maskers/_masker.py)
- [shap/maskers/_text.py](shap/maskers/_text.py)
- [shap/models/__init__.py](shap/models/__init__.py)
- [shap/models/_model.py](shap/models/_model.py)
- [shap/models/_teacher_forcing.py](shap/models/_teacher_forcing.py)
- [shap/models/_text_generation.py](shap/models/_text_generation.py)
- [shap/models/_topk_lm.py](shap/models/_topk_lm.py)
- [shap/models/_transformers_pipeline.py](shap/models/_transformers_pipeline.py)
- [tests/explainers/test_explainer.py](tests/explainers/test_explainer.py)
- [tests/explainers/test_linear.py](tests/explainers/test_linear.py)
- [tests/explainers/test_partition.py](tests/explainers/test_partition.py)
- [tests/explainers/test_tree.py](tests/explainers/test_tree.py)
- [tests/models/test_teacher_forcing_logits.py](tests/models/test_teacher_forcing_logits.py)
- [tests/models/test_text_generation.py](tests/models/test_text_generation.py)

</details>



## Purpose and Scope

This document explains how SHAP integrates with different machine learning model frameworks and types. It covers the integration mechanisms, supported model types, and how to use SHAP with various ML libraries. This is a high-level overview; for specific implementation details, refer to the child pages for [LinearExplainer](#7.1) and [NLP and Text Model Integration](#7.2).

## Model Integration Architecture

SHAP is designed to integrate with a wide variety of machine learning models through specialized interfaces. The integration architecture connects ML models to the appropriate explainers, allowing SHAP to efficiently compute explanations with optimizations for specific model architectures.

### Model Integration Overview

```mermaid
graph TD
    subgraph "ML_Models"
        TreeModels["Tree-based Models"]
        DeepModels["Deep Learning Models"]
        NLPModels["NLP Models"]
        LinearModels["Linear Models"]
        CustomModels["Custom Models"]
    end

    subgraph "SHAP_Explainers"
        TreeExp["TreeExplainer"]
        DeepExp["DeepExplainer"]
        GradExp["GradientExplainer"]
        LinearExp["LinearExplainer"]
        KernelExp["KernelExplainer"]
    end

    TreeModels --> TreeExp
    DeepModels --> DeepExp
    DeepModels --> GradExp
    LinearModels --> LinearExp
    NLPModels --> KernelExp
    CustomModels --> KernelExp
```

Sources:
- [shap/explainers/_tree.py:115-127]()
- [shap/explainers/_linear.py:20-31]()
- [shap/models/__init__.py:1-14]()

## Explainer Selection Process

The integration process typically follows a factory pattern where the base `Explainer` class attempts to dispatch the model to the most efficient specialized explainer based on the model type.

```mermaid
sequenceDiagram
    participant User
    participant Explainer as "shap.Explainer"
    participant Dispatcher as "Explainer.__init__"
    participant Specialized as "Tree/Linear/Deep Explainer"

    User->>Explainer: Explainer(model, masker)
    Explainer->>Dispatcher: Identify model type
    alt Model is XGBoost/LightGBM
        Dispatcher->>Specialized: Instantiate TreeExplainer
    else Model is sklearn.linear_model
        Dispatcher->>Specialized: Instantiate LinearExplainer
    else Model is Black-box
        Dispatcher->>Specialized: Instantiate Permutation/KernelExplainer
    end
    Specialized-->>User: Return specialized explainer instance
```

Sources:
- [tests/explainers/test_explainer.py:9-19]()
- [tests/explainers/test_explainer.py:84-93]()

## Tree-based Model Integration

SHAP provides highly optimized support for tree-based models through the `TreeExplainer` class, which implements the Tree SHAP algorithm for efficient computation of exact SHAP values [shap/explainers/_tree.py:115-127]().

### Supported Tree-based Models
- **XGBoost**: Supported via `xgboost.train` or `XGBRegressor/Classifier` [tests/explainers/test_tree.py:47-59]().
- **LightGBM**: Integrated with C++ extensions for performance.
- **CatBoost**: Supported via native model parsing.
- **scikit-learn**: Supports `RandomForest`, `ExtraTrees`, `GradientBoosting`, and `DecisionTree` [tests/explainers/test_tree.py:93-108]().
- **PySpark**: Support for Spark MLlib tree models [shap/explainers/_tree.py:38-41]().

Sources:
- [shap/explainers/_tree.py:115-160]()
- [tests/explainers/test_tree.py:47-108]()

## Linear Model Integration

For linear models, SHAP provides `LinearExplainer` which can compute SHAP values analytically. It handles feature correlations through covariance-based transformations or assumes independence for interventional values [shap/explainers/_linear.py:21-31]().

For details, see [LinearExplainer](#7.1).

Sources:
- [shap/explainers/_linear.py:20-90]()
- [tests/explainers/test_linear.py:60-72]()

## Natural Language Model Integration

SHAP has extensive support for natural language models, particularly those from the Hugging Face `transformers` library. This integration uses a stack of specialized model wrappers and maskers to handle the discrete nature of text data.

### NLP Stack Architecture

```mermaid
graph LR
    subgraph "Code Entity Space"
        TM["shap.maskers.Text"]
        TF["shap.models.TeacherForcing"]
        TG["shap.models.TextGeneration"]
        TP["shap.models.TransformersPipeline"]
    end

    subgraph "Natural Language Space"
        Token["Tokenization"]
        Logits["Log-Odds / Probabilities"]
        Gen["Sequence Generation"]
    end

    TM -.-> Token
    TF -.-> Logits
    TG -.-> Gen
    TP -.-> Gen
```

For details, see [NLP and Text Model Integration](#7.2).

Sources:
- [shap/models/_text_generation.py:10-14]()
- [shap/models/_teacher_forcing.py:16-22]()
- [shap/maskers/_text.py:16-23]()

## Model Wrapper Classes

SHAP provides several model wrapper classes in the `shap.models` module to standardize the interface between different frameworks and SHAP explainers:

| Class Name | Purpose |
|------------|---------|
| `Model` | The base class that wraps any callable to ensure output is a numpy array [shap/models/_model.py:12-29](). |
| `TeacherForcing` | Generates scores (log odds) using teacher forcing for text-to-text models [shap/models/_teacher_forcing.py:16-22](). |
| `TextGeneration` | Generates target sentences/ids using a base transformer model or function [shap/models/_text_generation.py:10-14](). |
| `TopKLM` | Computes log odds for the top-k tokens in Causal/Masked Language Models [shap/models/_topk_lm.py:10-11](). |
| `TransformersPipeline` | High-level wrapper for Hugging Face `transformers.pipeline` objects. |

Sources:
- [shap/models/__init__.py:1-14]()
- [shap/models/_model.py:12-30]()
- [shap/models/_teacher_forcing.py:16-54]()

## Image Model Integration

For computer vision, SHAP integrates through the `Image` masker, which supports various background types such as blurring or inpainting to hide regions of an image during the explanation process [shap/maskers/_image.py:19-33]().

```python
# Example of Image Masker Integration
masker = shap.maskers.Image("blur(10,10)", shape=input_shape)
```

Sources:
- [shap/maskers/_image.py:19-64]()

## Integration Summary

| Model Type | Primary Explainer | Alternative / Agnostic |
|------------|-------------------|------------------------|
| **Trees** | `TreeExplainer` | `PermutationExplainer` |
| **Linear** | `LinearExplainer` | `KernelExplainer` |
| **NLP** | `Explainer` + `Text` masker | `PartitionExplainer` |
| **Deep Learning** | `DeepExplainer` / `GradientExplainer` | `KernelExplainer` |
| **Custom/Black-box** | `KernelExplainer` | `PermutationExplainer` |

Sources:
- [shap/explainers/_tree.py:115-148]()
- [shap/explainers/_linear.py:20-50]()
- [tests/explainers/test_explainer.py:9-19]()

---

# Page: LinearExplainer

# LinearExplainer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/benchmarks/tabular/Benchmark XGBoost explanations.ipynb](notebooks/benchmarks/tabular/Benchmark XGBoost explanations.ipynb)
- [notebooks/tabular_examples/linear_models/Explaining a model that uses standardized features.ipynb](notebooks/tabular_examples/linear_models/Explaining a model that uses standardized features.ipynb)
- [notebooks/tabular_examples/linear_models/Sentiment Analysis with Logistic Regression.ipynb](notebooks/tabular_examples/linear_models/Sentiment Analysis with Logistic Regression.ipynb)
- [notebooks/tabular_examples/tree_based_models/Python Version of Tree SHAP.ipynb](notebooks/tabular_examples/tree_based_models/Python Version of Tree SHAP.ipynb)
- [notebooks/tabular_examples/tree_based_models/tree_shap_paper/Tree SHAP in Python.ipynb](notebooks/tabular_examples/tree_based_models/tree_shap_paper/Tree SHAP in Python.ipynb)
- [shap/explainers/_linear.py](shap/explainers/_linear.py)
- [shap/explainers/_tree.py](shap/explainers/_tree.py)
- [shap/explainers/other/__init__.py](shap/explainers/other/__init__.py)
- [shap/explainers/pytree.py](shap/explainers/pytree.py)
- [tests/explainers/test_linear.py](tests/explainers/test_linear.py)
- [tests/explainers/test_tree.py](tests/explainers/test_tree.py)

</details>



The `LinearExplainer` is a specialized explainer designed to compute SHAP values for linear models. It is optimized to handle the mathematical structure of linear equations, providing exact SHAP values when features are independent and offering sophisticated methods to account for feature correlations.

## Overview and Purpose

`LinearExplainer` implements the analytical solution for Shapley values in linear models. For a linear model defined as $f(x) = \sum \beta_i x_i + \text{intercept}$, the interventional SHAP value for feature $i$ is simply:
$$\phi_i = \beta_i(x_i - E[x_i])$$

Beyond simple independent feature assumptions, `LinearExplainer` supports:
*   **Correlation Handling**: It can account for feature correlations by estimating a transformation matrix based on the covariance of the background data.
*   **scikit-learn Integration**: It automatically parses coefficients and intercepts from various scikit-learn linear estimators (e.g., `LinearRegression`, `LogisticRegression`, `Ridge`).
*   **Support for Sparse Data**: It can process `scipy.sparse` matrices for high-dimensional linear models like those used in text sentiment analysis.

Sources: [shap/explainers/_linear.py:21-32](), [shap/explainers/_linear.py:153-153]()

## Class Architecture and Data Flow

The `LinearExplainer` inherits from the base `Explainer` class. It operates by first parsing the model's coefficients and then determining the appropriate transformation to apply to the input features based on the provided `masker`.

### System Mapping: Logic to Code Entities

The following diagram maps the logical flow of initializing and using a `LinearExplainer` to the specific code entities involved.

**LinearExplainer Data Flow**
```mermaid
graph TD
    Input["User Input (Model, Data)"] --> Init["LinearExplainer.__init__"]
    Init --> Parse["LinearExplainer._parse_model"]
    Parse --> Coef["self.coef & self.intercept"]
    
    Init --> MaskerLogic["Masker Selection"]
    MaskerLogic --> Ind["maskers.Independent"]
    MaskerLogic --> Imp["maskers.Impute"]
    
    Data["Background Data"] --> Cov["Covariance/Mean Estimation"]
    Cov --> Trans["Transformation Matrix (avg_proj)"]
    
    Explain["explainer(X)"] --> SHAP["LinearExplainer.explain_row"]
    SHAP --> Final["SHAP Values"]

    subgraph "Entity Mapping"
        Init --- L1["shap/explainers/_linear.py"]
        Parse --- L2["shap/explainers/_linear.py"]
        Ind --- M1["shap/maskers/_independent.py"]
        Imp --- M2["shap/maskers/_impute.py"]
    end
```
Sources: [shap/explainers/_linear.py:20-148](), [shap/explainers/_linear.py:153-153]()

## Feature Perturbation Modes

The behavior of `LinearExplainer` is governed by the `feature_perturbation` setting, which is now largely managed through the choice of `masker`.

| Mode | Masker Type | Description |
| :--- | :--- | :--- |
| **interventional** | `Independent` / `Partition` | Breaks dependencies between features. Stays "true to the model" by only giving credit to features explicitly used in the linear equation. |
| **correlation_dependent** | `Impute` | Respects correlations. If two features are highly correlated, they share credit even if the model only uses one of them. |

### Covariance-based Transform Estimation
When `feature_perturbation="correlation_dependent"` is used (via an `Impute` masker), the explainer uses sampling to estimate a transformation matrix. This matrix transforms the raw feature differences into SHAP values that account for the data distribution's covariance.

Sources: [shap/explainers/_linear.py:62-83](), [shap/explainers/_linear.py:156-162]()

## Implementation Details

### Model Parsing
The private method `_parse_model` is responsible for extracting coefficients (`coef_`) and intercepts (`intercept_`) from various model types.
*   **scikit-learn**: It detects attributes like `model.coef_` and `model.intercept_`.
*   **Manual**: Users can pass a tuple of `(coefficients, intercept)` directly.

Sources: [shap/explainers/_linear.py:153-153](), [tests/explainers/test_linear.py:35-41]()

### Handling Collinearity
In the "correlation dependent" mode, `LinearExplainer` effectively distributes credit among collinear features. For example, if two features are perfectly correlated ($r=1.0$) and the model only uses the first one, both features will receive 50% of the SHAP value attribution.

Sources: [tests/explainers/test_linear.py:15-23](), [tests/explainers/test_linear.py:120-132]()

### Mathematical Flow for Explanations
The explainer computes the expected value of the model based on the provided background data mean. For a new sample $x$, the SHAP values are calculated by applying the pre-computed projection matrix to the difference $(x - \text{mean})$.

**Entity Relationship: LinearExplainer and Maskers**
```mermaid
classDiagram
    class Explainer {
        <<abstract>>
        +__call__(X)
    }
    class LinearExplainer {
        +coef: ndarray
        +intercept: float
        +avg_proj: ndarray
        -_parse_model(model)
        +explain_row(x)
    }
    class Masker {
        <<interface>>
    }
    class Independent {
        +mean: ndarray
    }
    class Impute {
        +mean: ndarray
        +cov: ndarray
    }

    Explainer <|-- LinearExplainer
    LinearExplainer --> Masker : uses
    Masker <|-- Independent
    Masker <|-- Impute
```
Sources: [shap/explainers/_linear.py:20-148](), [shap/explainers/_linear.py:156-162]()

## Integration with scikit-learn
`LinearExplainer` is designed to be a drop-in explainer for standard scikit-learn workflows. It supports:
1.  **Regression**: `Ridge`, `Lasso`, `ElasticNet`, `LinearRegression`.
2.  **Classification**: `LogisticRegression` (outputs SHAP values in log-odds space).
3.  **Multi-target**: Supports models with multi-dimensional outputs (e.g., multi-label classification).

Sources: [tests/explainers/test_linear.py:60-72](), [tests/explainers/test_linear.py:103-118](), [tests/explainers/test_linear.py:181-199]()

---

# Page: NLP and Text Model Integration

# NLP and Text Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/text_examples/language_modelling/Language Modeling Explanation Demo.ipynb](notebooks/text_examples/language_modelling/Language Modeling Explanation Demo.ipynb)
- [notebooks/text_examples/question_answering/Explaining a Question Answering Transformers Model.ipynb](notebooks/text_examples/question_answering/Explaining a Question Answering Transformers Model.ipynb)
- [notebooks/text_examples/sentiment_analysis/Emotion classification multiclass example.ipynb](notebooks/text_examples/sentiment_analysis/Emotion classification multiclass example.ipynb)
- [notebooks/text_examples/sentiment_analysis/Positive vs. Negative Sentiment Classification.ipynb](notebooks/text_examples/sentiment_analysis/Positive vs. Negative Sentiment Classification.ipynb)
- [notebooks/text_examples/sentiment_analysis/Using custom functions and tokenizers.ipynb](notebooks/text_examples/sentiment_analysis/Using custom functions and tokenizers.ipynb)
- [notebooks/text_examples/summarization/Abstractive Summarization Explanation Demo.ipynb](notebooks/text_examples/summarization/Abstractive Summarization Explanation Demo.ipynb)
- [notebooks/text_examples/text_generation/Open Ended GPT2 Text Generation Explanations.ipynb](notebooks/text_examples/text_generation/Open Ended GPT2 Text Generation Explanations.ipynb)
- [notebooks/text_examples/translation/Machine Translation Explanations.ipynb](notebooks/text_examples/translation/Machine Translation Explanations.ipynb)
- [shap/maskers/_text.py](shap/maskers/_text.py)
- [shap/models/__init__.py](shap/models/__init__.py)
- [shap/models/_teacher_forcing.py](shap/models/_teacher_forcing.py)
- [shap/models/_text_generation.py](shap/models/_text_generation.py)
- [shap/models/_topk_lm.py](shap/models/_topk_lm.py)
- [shap/models/_transformers_pipeline.py](shap/models/_transformers_pipeline.py)
- [tests/explainers/test_explainer.py](tests/explainers/test_explainer.py)
- [tests/explainers/test_partition.py](tests/explainers/test_partition.py)
- [tests/models/test_teacher_forcing_logits.py](tests/models/test_teacher_forcing_logits.py)
- [tests/models/test_text_generation.py](tests/models/test_text_generation.py)

</details>



This section documents the specialized stack within SHAP for explaining Natural Language Processing (NLP) models, specifically focusing on integrations with the Hugging Face `transformers` ecosystem. The integration covers text-specific masking, model wrapping for different tasks (classification, generation, translation), and handling the internal logic of teacher forcing and top-k language modeling.

## Text Masking and Tokenization

The core of SHAP's NLP support is the `Text` masker. Unlike tabular maskers that operate on feature indices, the `Text` masker interacts with tokenizers to perturb strings while maintaining valid sequence structures.

### `shap.maskers.Text` Implementation
The `Text` class handles the conversion between raw strings and masked representations. It supports both "string" and "token_ids" output types [shap/maskers/_text.py:21-23]().

*   **Tokenizer Compatibility**: It accepts any callable tokenizer that follows the Hugging Face `PreTrainedTokenizerBase` API (returning `input_ids` and either `offset_mapping` or a `decode` method) [shap/maskers/_text.py:30-34]().
*   **Masking Logic**: When tokens are masked, they are replaced by a `mask_token` (e.g., `...` or `[MASK]`). The `collapse_mask_token` parameter determines if consecutive masked tokens are replaced by a single mask token [shap/maskers/_text.py:41-44]().
*   **Special Token Preservation**: It automatically identifies and preserves prefix/suffix tokens (like `[CLS]` or `[SEP]`) using `parse_prefix_suffix_for_tokenizer` [shap/maskers/_text.py:64-67]().

### Natural Language to Code Mapping: Masking Flow
The following diagram illustrates how a raw text input is processed through the SHAP masking system.

**Text Masking Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        InputText["'I love SHAP'"]
    end

    subgraph "Code Entity Space: shap.maskers._text"
        MaskerInstance["Text(tokenizer)"]
        TokenizeCall["tokenizer(s)"]
        UpdateCache["_update_s_cache(s)"]
        MaskCall["__call__(mask, s)"]
    end

    InputText --> MaskerInstance
    MaskerInstance --> TokenizeCall
    TokenizeCall --> UpdateCache
    UpdateCache --> MaskCall
    MaskCall --> Output["Masked String / IDs"]
```
Sources: [shap/maskers/_text.py:25-110](), [shap/maskers/_text.py:111-160]()

---

## Model Wrappers for NLP Tasks

SHAP provides several specialized `Model` subclasses to handle the unique output formats of NLP models, such as log-odds for specific tokens or generated sequences.

### `TransformersPipeline`
The `TransformersPipeline` class wraps Hugging Face `pipeline` objects. It standardizes the output from lists of dictionaries (standard for pipelines) into numpy tensors that SHAP explainers can process [shap/models/_transformers_pipeline.py:7-13]().

*   **Label Mapping**: It extracts `label2id` and `id2label` from the model configuration to ensure consistent indexing [shap/models/_transformers_pipeline.py:21-26]().
*   **Logit Conversion**: If `rescale_to_logits=True`, it applies the logit function to the pipeline's probability scores [shap/models/_transformers_pipeline.py:39-40]().

### `TextGeneration`
The `TextGeneration` model is used for models that produce new sequences (e.g., GPT-2, BART). It manages the generation of target sentences and caches them to avoid redundant computation during the explanation process [shap/models/_text_generation.py:10-14]().

*   **Agnostic Support**: It can wrap both native `transformers` models and arbitrary python functions [shap/models/_text_generation.py:52-60]().
*   **Target Caching**: It stores the generated `target_X` for the current input `X` to ensure the explainer evaluates the correct output tokens [shap/models/_text_generation.py:80-96]().

### `TeacherForcing`
`TeacherForcing` is a specialized model wrapper used primarily for sequence-to-sequence tasks like translation or summarization. It computes the log-odds of a specific target sequence given a masked input [shap/models/_teacher_forcing.py:16-22]().

*   **Log-Odds Computation**: It calculates the probability of each token in the target sequence using the model's logits, typically in a "one-vs-all" log-odds format [shap/models/_teacher_forcing.py:129-130]().
*   **Similarity Models**: In model-agnostic cases, it can use a separate `similarity_model` to approximate the likelihood of the generated text [shap/models/_teacher_forcing.py:79-86]().

### `TopKLM`
The `TopKLM` model explains why a language model predicted certain tokens as the most likely next words. It identifies the top-k tokens and computes log-odds for those specific positions [shap/models/_topk_lm.py:10-13]().

Sources: [shap/models/_transformers_pipeline.py:7-41](), [shap/models/_text_generation.py:10-96](), [shap/models/_teacher_forcing.py:16-136](), [shap/models/_topk_lm.py:10-65]()

---

## The NLP Explanation Stack

The integration between maskers and models is often automated via the `Explainer` factory. When a Hugging Face pipeline or model is passed to `shap.Explainer`, it dispatches to the appropriate wrapper and masker.

### Component Interaction Diagram
This diagram shows the relationship between the user-facing `Explainer` and the internal NLP components.

**NLP Explanation Stack Architecture**
```mermaid
graph LR
    subgraph "User Interface"
        EX["Explainer(model, masker)"]
    end

    subgraph "Model Wrappers (shap.models)"
        TP["TransformersPipeline"]
        TF["TeacherForcing"]
        TG["TextGeneration"]
        TK["TopKLM"]
    end

    subgraph "Masking (shap.maskers)"
        TM["Text Masker"]
        FC["FixedComposite"]
        OC["OutputComposite"]
    end

    EX --> TP
    EX --> TF
    EX --> TG
    EX --> TK
    
    TF -.-> TG
    TG -.-> TM
    TP -.-> TM
```
Sources: [shap/models/__init__.py:1-13](), [tests/explainers/test_explainer.py:29-83](), [shap/models/_teacher_forcing.py:75-80]()

### Implementation Details: Data Flow for Seq2Seq
When explaining a translation model:
1.  The `TextGeneration` model generates a target translation for the input sentence [shap/models/_text_generation.py:93]().
2.  The `TeacherForcing` wrapper takes this target and the `Text` masker [shap/models/_teacher_forcing.py:75]().
3.  For each perturbation, the `Text` masker hides words in the source sentence [shap/maskers/_text.py:111]().
4.  The `TeacherForcing` model computes how the probability of the *original* target translation changes based on the masked source [shap/models/_teacher_forcing.py:129-130]().

### Summary of Key Classes

| Class | Role | Key Functionality |
| :--- | :--- | :--- |
| `Text` | Masker | Handles tokenization, masking, and string reconstruction. |
| `TransformersPipeline` | Model | Wraps HF pipelines; converts dict outputs to tensors. |
| `TeacherForcing` | Model | Computes log-odds of a fixed target sequence. |
| `TextGeneration` | Model | Generates target sequences for explanation. |
| `TopKLM` | Model | Explains the top-k predicted tokens in a Language Model. |

Sources: [shap/maskers/_text.py:16](), [shap/models/_transformers_pipeline.py:7](), [shap/models/_teacher_forcing.py:16](), [shap/models/_text_generation.py:10](), [shap/models/_topk_lm.py:10]()

---

# Page: Datasets and Examples

# Datasets and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/NHANESI_X.csv](data/NHANESI_X.csv)
- [data/NHANESI_y.csv](data/NHANESI_y.csv)
- [docs/benchmarks.rst](docs/benchmarks.rst)
- [docs/image_examples.rst](docs/image_examples.rst)
- [docs/tabular_examples.rst](docs/tabular_examples.rst)
- [docs/text_examples.rst](docs/text_examples.rst)
- [docs/user_studies/sickness_scores/Approve Hits.ipynb](docs/user_studies/sickness_scores/Approve Hits.ipynb)
- [notebooks/image_examples/image_classification/Explain MobilenetV2 using the Partition explainer (PyTorch).ipynb](notebooks/image_examples/image_classification/Explain MobilenetV2 using the Partition explainer (PyTorch).ipynb)
- [notebooks/image_examples/image_classification/Explain an Intermediate Layer of VGG16 on ImageNet (PyTorch).ipynb](notebooks/image_examples/image_classification/Explain an Intermediate Layer of VGG16 on ImageNet (PyTorch).ipynb)
- [notebooks/image_examples/image_classification/Explain an Intermediate Layer of VGG16 on ImageNet.ipynb](notebooks/image_examples/image_classification/Explain an Intermediate Layer of VGG16 on ImageNet.ipynb)
- [notebooks/image_examples/image_classification/Front Page DeepExplainer MNIST Example.ipynb](notebooks/image_examples/image_classification/Front Page DeepExplainer MNIST Example.ipynb)
- [notebooks/image_examples/image_classification/Multi-class ResNet50 on ImageNet (TensorFlow)-checkpoint.ipynb](notebooks/image_examples/image_classification/Multi-class ResNet50 on ImageNet (TensorFlow)-checkpoint.ipynb)
- [notebooks/image_examples/image_classification/Multi-class ResNet50 on ImageNet (TensorFlow).ipynb](notebooks/image_examples/image_classification/Multi-class ResNet50 on ImageNet (TensorFlow).ipynb)
- [notebooks/tabular_examples/tree_based_models/Basic SHAP Interaction Value Example in XGBoost.ipynb](notebooks/tabular_examples/tree_based_models/Basic SHAP Interaction Value Example in XGBoost.ipynb)
- [notebooks/tabular_examples/tree_based_models/Census income classification with LightGBM.ipynb](notebooks/tabular_examples/tree_based_models/Census income classification with LightGBM.ipynb)
- [notebooks/tabular_examples/tree_based_models/Census income classification with XGBoost.ipynb](notebooks/tabular_examples/tree_based_models/Census income classification with XGBoost.ipynb)
- [notebooks/tabular_examples/tree_based_models/Explaining a simple OR function.ipynb](notebooks/tabular_examples/tree_based_models/Explaining a simple OR function.ipynb)
- [notebooks/tabular_examples/tree_based_models/Fitting a Linear Simulation with XGBoost.ipynb](notebooks/tabular_examples/tree_based_models/Fitting a Linear Simulation with XGBoost.ipynb)
- [notebooks/tabular_examples/tree_based_models/Force Plot Colors.ipynb](notebooks/tabular_examples/tree_based_models/Force Plot Colors.ipynb)
- [notebooks/tabular_examples/tree_based_models/Front page example (XGBoost).ipynb](notebooks/tabular_examples/tree_based_models/Front page example (XGBoost).ipynb)
- [notebooks/tabular_examples/tree_based_models/League of Legends Win Prediction with XGBoost.ipynb](notebooks/tabular_examples/tree_based_models/League of Legends Win Prediction with XGBoost.ipynb)
- [notebooks/tabular_examples/tree_based_models/Scatter Density vs. Violin Plot Comparison.ipynb](notebooks/tabular_examples/tree_based_models/Scatter Density vs. Violin Plot Comparison.ipynb)
- [notebooks/tabular_examples/tree_based_models/tree_shap_paper/Figure 7 - Airline Tweet Sentiment Analysis.ipynb](notebooks/tabular_examples/tree_based_models/tree_shap_paper/Figure 7 - Airline Tweet Sentiment Analysis.ipynb)
- [notebooks/tabular_examples/tree_based_models/tree_shap_paper/Performance comparison copy.ipynb](notebooks/tabular_examples/tree_based_models/tree_shap_paper/Performance comparison copy.ipynb)
- [notebooks/text_examples/language_modelling/Language Modeling Explanation Demo.ipynb](notebooks/text_examples/language_modelling/Language Modeling Explanation Demo.ipynb)
- [notebooks/text_examples/question_answering/Explaining a Question Answering Transformers Model.ipynb](notebooks/text_examples/question_answering/Explaining a Question Answering Transformers Model.ipynb)
- [notebooks/text_examples/sentiment_analysis/Emotion classification multiclass example.ipynb](notebooks/text_examples/sentiment_analysis/Emotion classification multiclass example.ipynb)
- [notebooks/text_examples/sentiment_analysis/Positive vs. Negative Sentiment Classification.ipynb](notebooks/text_examples/sentiment_analysis/Positive vs. Negative Sentiment Classification.ipynb)
- [notebooks/text_examples/sentiment_analysis/Using custom functions and tokenizers.ipynb](notebooks/text_examples/sentiment_analysis/Using custom functions and tokenizers.ipynb)
- [notebooks/text_examples/summarization/Abstractive Summarization Explanation Demo.ipynb](notebooks/text_examples/summarization/Abstractive Summarization Explanation Demo.ipynb)
- [notebooks/text_examples/text_generation/Open Ended GPT2 Text Generation Explanations.ipynb](notebooks/text_examples/text_generation/Open Ended GPT2 Text Generation Explanations.ipynb)
- [notebooks/text_examples/translation/Machine Translation Explanations.ipynb](notebooks/text_examples/translation/Machine Translation Explanations.ipynb)
- [shap/__init__.py](shap/__init__.py)
- [shap/datasets.py](shap/datasets.py)

</details>



## Purpose and Scope

This document provides a technical overview of the dataset utilities and example patterns within the SHAP library. It details the `shap.datasets` module, the caching mechanism, and common usage patterns across tabular, text, and image domains. These utilities facilitate the reproduction of examples and the benchmarking of explanation methods. For information about the core explanation algorithms, see [Core Components](#2).

## Dataset Module Overview

The `shap.datasets` module provides standardized access to a variety of datasets used for demonstrating model explanations. It includes functions to fetch data from scikit-learn, the UCI repository, and SHAP's own data repository on GitHub.

```mermaid
graph TD
    subgraph "shap.datasets Module"
        datasetsModule["shap.datasets"]
        
        tabular["Tabular Data Functions"]
        image["Image Data Functions"]
        text["Text Data Functions"]
        synthetic["Synthetic Data Functions"]
        
        datasetsModule --> tabular
        datasetsModule --> image
        datasetsModule --> text
        datasetsModule --> synthetic
        
        tabular --> california["california()"]
        tabular --> iris["iris()"]
        tabular --> adult["adult()"]
        tabular --> diabetes["diabetes()"]
        tabular --> linnerud["linnerud()"]
        tabular --> communities["communitiesandcrime()"]
        tabular --> nhanesi["nhanesi()"]
        
        image --> imagenet["imagenet50()"]
        
        text --> imdb["imdb()"]
        
        synthetic --> corrgroups["corrgroups60()"]
        synthetic --> indlinear["independentlinear60()"]
        
        cache["cache()"] --- datasetsModule
    end
```

Sources: [shap/datasets.py:1-15](), [shap/datasets.py:701-714]()

## Available Datasets

### Tabular Datasets
Tabular datasets are returned as `pandas.DataFrame` for features and `numpy.ndarray` for targets, unless otherwise specified.

| Function | Description | Source/Task |
|----------|-------------|-------------|
| `california()` | California housing data | `sklearn.datasets.fetch_california_housing` (Regression) |
| `iris()` | Classic iris flower dataset | `sklearn.datasets.load_iris` (Classification) |
| `adult()` | 1994 Census income data | UCI Repository (Binary Classification) |
| `diabetes()` | Diabetes progression | `sklearn.datasets.load_diabetes` (Regression) |
| `linnerud()` | Exercise/Physiological data | `sklearn.datasets.load_linnerud` (Multi-target Regression) |
| `communitiesandcrime()` | Violent crime prediction | UCI Repository (Regression) |
| `nhanesi()` | NHANES I survival data | NHANES (Survival Analysis) |

Sources: [shap/datasets.py:64-115](), [shap/datasets.py:118-161](), [shap/datasets.py:207-257](), [shap/datasets.py:353-388](), [shap/datasets.py:465-494]()

### Image and Text Datasets

| Function | Description | Return Types |
|----------|-------------|--------------|
| `imagenet50()` | 50 representative ImageNet images | `(np.ndarray, np.ndarray)` |
| `imdb()` | Classic movie reviews | `(list[str], np.ndarray)` |

Sources: [shap/datasets.py:19-61](), [shap/datasets.py:164-204]()

## Data Flow and Caching

The library utilizes a centralized caching system to manage external data downloads. The `github_data_url` points to the master branch of the SHAP repository.

### Natural Language Space to Code Entity Space: Caching

```mermaid
graph TD
    subgraph "Data Acquisition System"
        CallSite["User calls shap.datasets.imagenet50()"]
        CacheFn["shap.datasets.cache()"]
        URL["github_data_url"]
        LocalDisk["~/.cache/shap/"]
        URLRetrieve["urllib.request.urlretrieve"]

        CallSite -->|"requests URL"| CacheFn
        URL -->|"base URL"| CacheFn
        CacheFn -->|"checks existence"| LocalDisk
        CacheFn -->|"if missing"| URLRetrieve
        URLRetrieve -->|"downloads to"| LocalDisk
    end
```

Sources: [shap/datasets.py:16-17](), [shap/datasets.py:701-714]()

### Implementation Pattern
Most dataset functions follow a pattern of fetching raw data, converting to DataFrames, and optionally sampling via `shap.utils.sample`.

```python
def california(n_points: int | None = None) -> tuple[pd.DataFrame, np.ndarray]:
    d = sklearn.datasets.fetch_california_housing()
    df = pd.DataFrame(data=d.data, columns=d.feature_names)
    target: np.ndarray = d.target
    if n_points is not None:
        df = shap.utils.sample(df, n_points, random_state=0)
        target = shap.utils.sample(target, n_points, random_state=0)
    return df, target
```

Sources: [shap/datasets.py:64-115]()

## Domain Examples

### Tabular: Tree-based Models
Examples often demonstrate `TreeExplainer` on datasets like `diabetes` or `adult`. For instance, explaining an XGBoost model on the diabetes dataset typically involves extracting SHAP values and generating a `summary_plot` (beeswarm) or `violin_plot`.

Sources: [notebooks/tabular_examples/tree_based_models/Scatter Density vs. Violin Plot Comparison.ipynb:23-27]()

### Text: NLP Explanations
Text examples utilize the `PartitionExplainer` or `Explainer` interface with HuggingFace `transformers`.

```mermaid
graph TD
    subgraph "Text Explanation Entity Map"
        Model["transformers.pipeline"]
        Wrapper["shap.models.TopKLM"]
        Masker["shap.maskers.Text"]
        Explainer["shap.Explainer"]
        Viz["shap.plots.text"]

        Model --> Wrapper
        Wrapper --> Explainer
        Masker --> Explainer
        Explainer -->|"generates"| SHAPValues["shap.Explanation"]
        SHAPValues --> Viz
    end
```

Sources: [notebooks/text_examples/language_modelling/Language Modeling Explanation Demo.ipynb:58-98](), [notebooks/text_examples/sentiment_analysis/Positive vs. Negative Sentiment Classification.ipynb:113-114]()

### Image: Computer Vision
Image examples demonstrate `DeepExplainer` (for Keras/TensorFlow) or `PartitionExplainer` (for PyTorch) using `imagenet50`.

*   **DeepExplainer (MNIST):** Explains a CNN by passing a background dataset to `shap.DeepExplainer`. [notebooks/image_examples/image_classification/Front Page DeepExplainer MNIST Example.ipynb:1-9]()
*   **PartitionExplainer (MobileNetV2):** Uses a blur masker (`shap.maskers.Image`) to hierarchically explain image features. [notebooks/image_examples/image_classification/Explain MobilenetV2 using the Partition explainer (PyTorch).ipynb:215-228]()

## Example Usage Patterns

### Question Answering
Explaining a Question Answering model requires wrapping the model to handle start and end logits. The `output_names` property is often dynamically attached to the model function to map SHAP values back to tokens.

Sources: [notebooks/text_examples/question_answering/Explaining a Question Answering Transformers Model.ipynb:31-69]()

### Summarization
Abstractive summarization explanations use `shap.Explainer(model, tokenizer)` which defaults to a `PartitionExplainer` to handle the text-to-text generation mapping.

Sources: [notebooks/text_examples/summarization/Abstractive Summarization Explanation Demo.ipynb:98-145]()

### Summary of Dataset Functions

| Category | Functions |
|----------|-----------|
| **Standard Tabular** | `california`, `diabetes`, `iris`, `adult`, `linnerud` |
| **Specialized Tabular** | `communitiesandcrime`, `nhanesi` |
| **Text** | `imdb` |
| **Image** | `imagenet50` |
| **Synthetic** | `corrgroups60`, `independentlinear60` |

Sources: [shap/datasets.py:19-695]()

---

# Page: Development and Benchmarking

# Development and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature-request.yml](.github/ISSUE_TEMPLATE/feature-request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/build_wheels.yml](.github/workflows/build_wheels.yml)
- [.github/workflows/run_tests.yml](.github/workflows/run_tests.yml)
- [.github/workflows/stale_issues.yml](.github/workflows/stale_issues.yml)
- [.readthedocs.yml](.readthedocs.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/genomic_examples.rst](docs/genomic_examples.rst)
- [docs/release_notes.rst](docs/release_notes.rst)
- [docs/requirements-docs.txt](docs/requirements-docs.txt)
- [pyproject.toml](pyproject.toml)
- [requirements.ci.txt](requirements.ci.txt)
- [shap/benchmark/__init__.py](shap/benchmark/__init__.py)
- [shap/benchmark/experiments.py](shap/benchmark/experiments.py)
- [shap/benchmark/measures.py](shap/benchmark/measures.py)
- [shap/benchmark/methods.py](shap/benchmark/methods.py)
- [shap/benchmark/metrics.py](shap/benchmark/metrics.py)
- [shap/benchmark/models.py](shap/benchmark/models.py)
- [shap/benchmark/plots.py](shap/benchmark/plots.py)
- [shap/utils/_show_progress.py](shap/utils/_show_progress.py)
- [tests/plots/__init__.py](tests/plots/__init__.py)

</details>



This page provides a high-level guide for developers contributing to the SHAP library and using its benchmarking system. It covers the infrastructure for building, testing, and evaluating explanation methods.

## Development Environment Setup

### Prerequisites and Dependencies

SHAP requires Python 3.12 or later [pyproject.toml:21](). The build system is powered by `scikit-build-core` and `nanobind` to manage C++ and CUDA extensions [pyproject.toml:1-11]().

```mermaid
flowchart LR
    shap["SHAP Library"]
    
    subgraph "Core Dependencies"
        numpy["numpy >= 2.0"]
        scipy["scipy"]
        sklearn["scikit-learn"]
        pandas["pandas"]
        numba["numba"]
        slicer["slicer == 0.0.8"]
    end
    
    subgraph "Development Extras"
        test["test-core: pytest, mypy, pytest-mpl"]
        docs["docs: sphinx, nbsphinx, myst-parser"]
        viz["plots: matplotlib, ipython"]
    end
    
    shap --> "Core Dependencies"
    shap -.-> "Development Extras"
```

Sources: [pyproject.toml:1-35](), [pyproject.toml:54-104]()

### Setting Up for Development

To set up a local environment, it is recommended to use a compiler (GCC on Linux, mingw64 on Windows) and install the package in editable mode [CONTRIBUTING.MD:103-122]().

```bash
# Install with testing and plotting dependencies
pip install --editable '.[test,plots,docs]'

# Set up pre-commit hooks
pip install pre-commit
pre-commit install
```

Sources: [CONTRIBUTING.MD:103-149](), [pyproject.toml:122-123]()

## Building and Testing

### Build System
SHAP uses `scikit-build-core` as the build backend [pyproject.toml:11](). The project includes C++ and CUDA extensions for performance, particularly for tree-based models. Versioning is handled dynamically via `setuptools-scm` [pyproject.toml:6]().

For details, see [Building and Testing](#9.1).

Sources: [pyproject.toml:1-11](), [pyproject.toml:156-164]()

### CI/CD and Testing Infrastructure
SHAP employs a robust CI/CD pipeline using GitHub Actions to ensure cross-platform compatibility and code quality.

```mermaid
flowchart TD
    subgraph "Quality Assurance (GitHub Actions)"
        lint["ruff check"]
        types["mypy"]
        unit["pytest"]
        visual["pytest-mpl (Image Comparison)"]
    end
    
    subgraph "Build & Distribution"
        cibuild["cibuildwheel"]
        pypi["PyPI / TestPyPI"]
    end
    
    lint --> unit
    types --> unit
    unit --> visual
    visual --> cibuild
    cibuild --> pypi
```

The testing suite uses `pytest` and includes a specialized data caching strategy to avoid redundant downloads during CI runs [run_tests.yml:27-55](). Visualizations are verified using `pytest-mpl` [run_tests.yml:156-160]().

Sources: [.github/workflows/run_tests.yml:1-172](), [.github/workflows/build_wheels.yml:1-102](), [pyproject.toml:166-208]()

## Benchmarking System

The SHAP benchmarking system provides a standardized framework for comparing different explanation methods across various models and datasets.

### Benchmarking Architecture

The system is organized into experiments that combine models, methods, and metrics.

```mermaid
graph TD
    subgraph "shap.benchmark"
        models["models.py<br>(KerasWrap, corrgroups60__*)"]
        methods["methods.py<br>(linear_shap_corr, tree_shap_*)"]
        metrics["metrics.py<br>(runtime, local_accuracy)"]
        experiments["experiments.py<br>(run_experiment)"]
        plots["plots.py<br>(plot_grids)"]
    end

    experiments --> models
    experiments --> methods
    experiments --> metrics
    experiments --> plots
```

For details, see [Benchmarking](#9.2).

Sources: [shap/benchmark/experiments.py:11-12](), [shap/benchmark/methods.py:1-15]()

### Key Components

*   **Models**: Standardized model generators for datasets like `corrgroups60`, `cric`, and `independentlinear60` [shap/benchmark/models.py:33-183]().
*   **Methods**: Wrappers for SHAP explainers (e.g., `TreeExplainer`, `DeepExplainer`) and baselines like `LIME` or `Saabas` [shap/benchmark/methods.py:17-165]().
*   **Metrics**: Quantitative measures including `runtime`, `local_accuracy`, and feature perturbation tests like `keep_positive_mask` or `remove_negative_resample` [shap/benchmark/metrics.py:22-217]().
*   **Experiments**: A registry of pre-defined experiment configurations [shap/benchmark/experiments.py:168-201]().

Sources: [shap/benchmark/experiments.py:1-223](), [shap/benchmark/methods.py:1-166](), [shap/benchmark/metrics.py:1-219](), [shap/benchmark/models.py:1-220]()

### Execution and Visualization
Benchmarks can be run sequentially or in parallel [shap/benchmark/experiments.py:9](). Results are typically cached to disk as pickle files [shap/benchmark/experiments.py:220-223](). Visualization is handled via `plot_grids` and `plot_curve` to produce comparative reports [shap/benchmark/plots.py:249-612]().

Sources: [shap/benchmark/experiments.py:216-240](), [shap/benchmark/plots.py:11-13]()

---

# Page: Building and Testing

# Building and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature-request.yml](.github/ISSUE_TEMPLATE/feature-request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/build_wheels.yml](.github/workflows/build_wheels.yml)
- [.github/workflows/run_notebooks.yml](.github/workflows/run_notebooks.yml)
- [.github/workflows/run_tests.yml](.github/workflows/run_tests.yml)
- [.github/workflows/stale_issues.yml](.github/workflows/stale_issues.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.readthedocs.yml](.readthedocs.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/genomic_examples.rst](docs/genomic_examples.rst)
- [docs/release_notes.rst](docs/release_notes.rst)
- [docs/requirements-docs.txt](docs/requirements-docs.txt)
- [notebooks/image_examples/image_classification/PyTorch Deep Explainer MNIST example.ipynb](notebooks/image_examples/image_classification/PyTorch Deep Explainer MNIST example.ipynb)
- [notebooks/tabular_examples/tree_based_models/NHANES I Survival Model.ipynb](notebooks/tabular_examples/tree_based_models/NHANES I Survival Model.ipynb)
- [pyproject.toml](pyproject.toml)
- [requirements.ci.txt](requirements.ci.txt)
- [requirements.txt](requirements.txt)
- [scripts/run_notebooks_timeouts.py](scripts/run_notebooks_timeouts.py)
- [shap/benchmark/_explanation_error.py](shap/benchmark/_explanation_error.py)
- [shap/benchmark/_sequential.py](shap/benchmark/_sequential.py)
- [shap/utils/_show_progress.py](shap/utils/_show_progress.py)
- [tests/plots/__init__.py](tests/plots/__init__.py)

</details>



This document provides a comprehensive guide for developers who want to build and test the SHAP library. It covers the modern build system, dependency management, testing infrastructure, and continuous integration pipelines.

## Build System

SHAP uses a modern Python build system centered around `scikit-build-core` to manage its C++ and CUDA extensions.

```mermaid
graph TD
    subgraph "Build System Components"
        A["pyproject.toml"] -- "specifies" --> B["scikit-build-core"]
        B -- "invokes" --> C["CMake"]
        C -- "compiles" --> D["C++ Extensions (.cpp, .cc)"]
        C -- "compiles" --> E["CUDA Extensions (.cu)"]
        A -- "metadata" --> F["setuptools-scm"]
        F -- "generates" --> G["Version String"]
        D & E & G -- "bundled into" --> H["Python Wheel / sdist"]
    end
```

The build backend is defined as `scikit_build_core.build` [pyproject.toml:11-11](). It handles the compilation of high-performance components like the Tree SHAP C++ implementation and CUDA kernels. Key build requirements include:
*   **scikit-build-core**: The primary build backend [pyproject.toml:5-5]().
*   **nanobind**: Used for creating efficient Python bindings for C++ code [pyproject.toml:9-9]().
*   **setuptools-scm**: Dynamically extracts the version number from Git tags [pyproject.toml:6-6]().

### Build-time Dependency Management
The build process is sensitive to specific files. The `tool.uv` configuration specifies cache keys for C++ headers (`.h`), source files (`.cc`, `.cpp`), CUDA files (`.cu`), and the `CMakeLists.txt` file to ensure builds are re-triggered when core logic changes [pyproject.toml:156-164]().

Sources:
[pyproject.toml:1-11](), [pyproject.toml:156-164]()

## Dependency Management

SHAP categorizes dependencies into several groups to allow for flexible installation:

| Group | Key Dependencies | Purpose |
| :--- | :--- | :--- |
| **Core** | `numpy`, `scipy`, `scikit-learn`, `pandas`, `numba`, `tqdm` | Essential runtime functionality [pyproject.toml:22-35](). |
| **Plots** | `matplotlib`, `ipython` | Static visualization support [pyproject.toml:55-55](). |
| **Test** | `pytest`, `xgboost`, `lightgbm`, `catboost`, `torch`, `tensorflow` | Full test suite with various ML frameworks [pyproject.toml:80-104](). |
| **Docs** | `sphinx`, `nbsphinx`, `myst-parser`, `numpydoc` | Documentation generation [pyproject.toml:62-73](). |

### Version Constraints
*   **NumPy 2.0**: SHAP requires `numpy>=2.0` for building wheels to ensure ABI compatibility [pyproject.toml:7-7]().
*   **Numba/LLVM**: Specific constraints are applied for macOS x86_64 to maintain compatibility with older wheel support [pyproject.toml:30-33]().
*   **Python**: Requires `python >= 3.12` [pyproject.toml:21-21]().

Sources:
[pyproject.toml:13-104]()

## Testing Infrastructure

SHAP utilizes `pytest` as its primary testing framework, augmented by specialized plugins for visual and static analysis.

```mermaid
graph LR
    subgraph "Testing Stack"
        P["pytest"] --> P1["Unit Tests"]
        P --> P2["pytest-mpl (Visual Regression)"]
        P --> P3["pytest-cov (Coverage)"]
        M["mypy"] --> M1["Static Type Checking"]
        R["ruff"] --> R1["Linting & Formatting"]
        S["nbcheckorder"] --> S1["Notebook Cell Integrity"]
    end
```

### Unit and Integration Tests
Tests are executed using `pytest --import-mode=append` to ensure the installed package is tested rather than the local source tree [.github/workflows/run_tests.yml:156-160]().

### Visual Regression Testing
For plots, SHAP uses `pytest-mpl`. This captures generated plots and compares them against baseline images. During CI failures, the `mpl-results` are uploaded as artifacts for inspection [.github/workflows/run_tests.yml:161-167]().

### Static Analysis
*   **Type Checking**: `mypy` is configured with strict overrides. Many modules like `_tree`, `_linear`, and `_explainer` are now fully type-checked [pyproject.toml:166-208]().
*   **Linting**: `ruff` is used for high-performance linting and formatting via pre-commit hooks [.pre-commit-config.yaml:7-14]().

Sources:
[pyproject.toml:166-213](), [.pre-commit-config.yaml:7-31](), [.github/workflows/run_tests.yml:152-167]()

## Data Caching Strategy

To avoid hitting network rate limits (like 403 errors on macOS) and to speed up CI, SHAP implements a two-stage data caching strategy.

```mermaid
sequenceDiagram
    participant CI as GitHub Actions
    participant P as tests/datasets_to_cache.py
    participant S as /tmp/test_data_cache
    participant T as Pytest Environment

    CI->>P: Run Pre-download
    P->>S: Store sklearn & shap datasets
    CI->>S: Upload Artifact (test-data-cache)
    Note over CI, T: In run_tests job
    CI->>S: Download Artifact
    CI->>T: Restore to ~/scikit_learn_data
    CI->>T: Restore to shap/cached_data
```

1.  **Preparation**: The `prepare_data` job runs `tests/datasets_to_cache.py` to fetch datasets like `california`, `diabetes`, and `adult` [.github/workflows/run_tests.yml:27-42]().
2.  **Unified Cache**: Datasets from both `scikit-learn` and SHAP's internal `cached_data` are moved to a unified directory [.github/workflows/run_tests.yml:43-48]().
3.  **Restoration**: During the `run_tests` job, the artifact is downloaded and the data is moved into the environment's `site-packages/shap/cached_data` directory [.github/workflows/run_tests.yml:123-146]().

Sources:
[.github/workflows/run_tests.yml:27-55](), [.github/workflows/run_tests.yml:123-151]()

## CI/CD Workflows

### GitHub Actions
*   **run_tests.yml**: Executes the test matrix across Linux, Windows, and macOS for Python 3.12, 3.13, and 3.14 [.github/workflows/run_tests.yml:56-81]().
*   **run_notebooks.yml**: Validates the documentation notebooks using `scripts/run_notebooks_timeouts.py` [.github/workflows/run_notebooks.yml:25-41](). This script manages notebooks that are allowed to fail or timeout due to heavy resource usage [scripts/run_notebooks_timeouts.py:11-68]().
*   **build_wheels.yml**: Uses `cibuildwheel` to produce binary distributions for multiple architectures, including `aarch64` (ARM) and `x86_64` [.github/workflows/build_wheels.yml:81-87]().

### JavaScript Pipeline
If files in `javascript/` change, the CI triggers a Node.js build using `npm run build` to update the `bundle.js` used for interactive visualizations [.github/workflows/run_tests.yml:95-108]().

Sources:
[.github/workflows/run_tests.yml:1-167](), [.github/workflows/build_wheels.yml:1-102](), [scripts/run_notebooks_timeouts.py:1-68]()

---

# Page: Benchmarking

# Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [notebooks/benchmarks/image/Image Multiclass Classification Benchmark Demo.ipynb](notebooks/benchmarks/image/Image Multiclass Classification Benchmark Demo.ipynb)
- [notebooks/benchmarks/others/Benchmark Debug Mode.ipynb](notebooks/benchmarks/others/Benchmark Debug Mode.ipynb)
- [notebooks/benchmarks/tabular/Tabular Prediction Benchmark Demo.ipynb](notebooks/benchmarks/tabular/Tabular Prediction Benchmark Demo.ipynb)
- [notebooks/benchmarks/text/Abstractive Summarization Benchmark Demo.ipynb](notebooks/benchmarks/text/Abstractive Summarization Benchmark Demo.ipynb)
- [notebooks/benchmarks/text/Machine Translation Benchmark Demo.ipynb](notebooks/benchmarks/text/Machine Translation Benchmark Demo.ipynb)
- [notebooks/benchmarks/text/Text Emotion Multiclass Classification Benchmark Demo.ipynb](notebooks/benchmarks/text/Text Emotion Multiclass Classification Benchmark Demo.ipynb)
- [shap/actions/_action.py](shap/actions/_action.py)
- [shap/actions/_optimizer.py](shap/actions/_optimizer.py)
- [shap/benchmark/__init__.py](shap/benchmark/__init__.py)
- [shap/benchmark/_compute.py](shap/benchmark/_compute.py)
- [shap/benchmark/_explanation_error.py](shap/benchmark/_explanation_error.py)
- [shap/benchmark/_result.py](shap/benchmark/_result.py)
- [shap/benchmark/_sequential.py](shap/benchmark/_sequential.py)
- [shap/benchmark/experiments.py](shap/benchmark/experiments.py)
- [shap/benchmark/measures.py](shap/benchmark/measures.py)
- [shap/benchmark/methods.py](shap/benchmark/methods.py)
- [shap/benchmark/metrics.py](shap/benchmark/metrics.py)
- [shap/benchmark/models.py](shap/benchmark/models.py)
- [shap/benchmark/plots.py](shap/benchmark/plots.py)
- [shap/plots/_benchmark.py](shap/plots/_benchmark.py)
- [shap/utils/_exceptions.py](shap/utils/_exceptions.py)
- [tests/benchmark/perturbation.py](tests/benchmark/perturbation.py)
- [tests/plots/test_style.py](tests/plots/test_style.py)

</details>



This page documents the benchmarking system in SHAP, which provides utilities for quantitatively evaluating and comparing various explanation methods. The benchmarking framework enables users to measure explanation quality, performance, and consistency across different models and datasets.

For general information on the overall SHAP framework, see [Overview](#1). For specifics on testing and building SHAP, see [Building and Testing](#9.1).

## Overview of the Benchmarking System

The SHAP benchmarking framework is designed to provide standardized tools for evaluating explanation methods across multiple dimensions. It allows researchers and practitioners to:

1. Compare different explanation techniques using consistent metrics.
2. Evaluate explanation accuracy, runtime efficiency, and theoretical properties.
3. Generate visualizations to communicate benchmark results.
4. Distribute benchmark execution across multiple machines or processes.

### Pipeline Data Flow

The following diagram bridges the "Natural Language Space" of benchmark concepts to the "Code Entity Space" by mapping system components to their respective classes and modules.

```mermaid
flowchart TD
    subgraph "Execution Pipeline"
        Config["Experiment Config (List)"] -- "run_experiment()" --> Runner["shap.benchmark.experiments"]
        Runner -- "getattr(methods, ...)" --> Meth["shap.benchmark.methods"]
        Runner -- "getattr(metrics, ...)" --> Metr["shap.benchmark.metrics"]
        Metr -- "calls" --> Meas["shap.benchmark.measures"]
    end

    subgraph "Data Entities"
        Meth -- "returns" --> Attr["Attributions (np.ndarray)"]
        Metr -- "returns" --> Res["Result (BenchmarkResult)"]
    end

    subgraph "Visualization"
        Res --> Plots["shap.benchmark.plots"]
        Plots --> Curve["plot_curve()"]
        Plots --> Grid["plot_grids()"]
    end
```

Sources:
- [shap/benchmark/experiments.py:203-254]()
- [shap/benchmark/methods.py:1-15]()
- [shap/benchmark/metrics.py:9-10]()
- [shap/benchmark/plots.py:11-12]()

## Key Benchmark Components

### Benchmark Experiments
Experiments are the core of the benchmarking system. An experiment is a 4-tuple: `[dataset_name, model_name, method_name, metric_name]` [shap/benchmark/experiments.py:217-217](). Predefined lists like `regression_metrics` [shap/benchmark/experiments.py:20-42]() and `tree_regress_methods` [shap/benchmark/experiments.py:110-126]() are used to generate thousands of experiment combinations stored in `_experiments` [shap/benchmark/experiments.py:168-201]().

### Explanation Methods
The `methods.py` module defines wrappers that standardize various explanation techniques into a common interface. Each method takes a `model` and `data` and returns an attribution function [shap/benchmark/methods.py:17-165]().

| Method Name | Implementation | Perturbation Mode |
|:---|:---|:---|
| `linear_shap_corr` | `LinearExplainer` | `correlation_dependent` [shap/benchmark/methods.py:19-19]() |
| `tree_shap_independent_200` | `TreeExplainer` | `interventional` [shap/benchmark/methods.py:70-70]() |
| `kernel_shap_1000_meanref` | `KernelExplainer` | `kmeans(data, 1)` [shap/benchmark/methods.py:45-45]() |
| `deep_shap` | `DeepExplainer` | DeepLIFT [shap/benchmark/methods.py:136-149]() |

### Evaluation Metrics and Measures
Metrics are high-level evaluation functions in `metrics.py` that often rely on low-level `measures.py` to perform feature perturbations.

*   **`runtime`**: Measures seconds per 1k samples [shap/benchmark/metrics.py:22-54]().
*   **`local_accuracy`**: Validates the efficiency property (attributions sum to $f(x) - E[f(x)]$) [shap/benchmark/metrics.py:56-71]().
*   **`consistency_guarantees`**: A hardcoded lookup of theoretical properties for each method [shap/benchmark/metrics.py:74-103]().
*   **Sequential Perturbation Metrics**: Functions like `keep_positive_mask` or `remove_negative_resample` [shap/benchmark/metrics.py:111-216]() use the following strategies from `measures.py`:
    *   `remove_mask`: Sets features to mean values [shap/benchmark/measures.py:76-96]().
    *   `remove_resample`: Replaces features with resampled background values [shap/benchmark/measures.py:138-165]().
    *   `remove_retrain`: Retrains the model without the specified features (computationally expensive) [shap/benchmark/measures.py:11-73]().

### Model Generators
The `models.py` module provides factory functions for standard models tuned to specific benchmark datasets.
*   **`KerasWrap`**: A utility class that handles weight resets and scaling for neural networks during repetitive fitting in `retrain` benchmarks [shap/benchmark/models.py:7-31]().
*   **Model Factories**: Examples include `corrgroups60__gbm` (XGBoost) [shap/benchmark/models.py:57-62]() and `cric__lasso` (Logistic Regression with L1) [shap/benchmark/models.py:125-132]().

## Specialized Benchmark Classes

### Sequential Masker
The `SequentialMasker` provides a streamlined API for evaluating tabular, text, or image explanations by sequentially "keeping" or "removing" features based on attribution rank [shap/benchmark/_sequential.py:16-52]().

```mermaid
classDiagram
    class SequentialMasker {
        +mask_type: str
        +sort_order: str
        +batch_size: int
        +__call__(explanation, name)
    }
    class SequentialPerturbation {
        +model: Callable
        +masker: Masker
        +sort_order_map: Callable
        +__call__(name, explanation, *model_args)
    }
    class MaskedModel {
        <<Utility>>
        +__call__(masks)
    }
    SequentialMasker *-- SequentialPerturbation
    SequentialPerturbation ..> MaskedModel : creates
```
Sources:
- [shap/benchmark/_sequential.py:16-174]()
- [shap/utils/masked_model.py]() (referenced via [shap/benchmark/_sequential.py:11]())

### Explanation Error
The `ExplanationError` class measures the standard deviation of the discrepancy between the model output predicted by an attribution and the actual model output across random feature permutations [shap/benchmark/_explanation_error.py:14-27](). It uses `partition_tree_shuffle` to respect hierarchical clustering if a masker provides it [shap/benchmark/_explanation_error.py:148-148]().

## Result Storage and Visualization

### BenchmarkResult
The `BenchmarkResult` class (documented in `_result.py`) encapsulates the outcome of a benchmark, including the scalar value and the data for curve plots (e.g., $x$ as fraction of features, $y$ as model output) [shap/benchmark/_result.py]().

### Plotting System
The `plots.py` module contains logic to render benchmark data.
*   **`metadata`**: A dictionary containing display names, axis labels, and sort orders for different metrics [shap/benchmark/plots.py:22-218]().
*   **`benchmark_color_map`**: Standardized hex codes for methods (e.g., Tree SHAP is `#1E88E5`) [shap/benchmark/plots.py:220-230]().

## Running Benchmarks

### Execution Flow
Benchmarks can be run locally via `run_experiments` [shap/benchmark/experiments.py:247-254]() or remotely via SSH using `run_remote_experiments` [shap/benchmark/experiments.py:335-386]().

1.  **Cache Check**: The system generates a `cache_id` from the experiment tuple [shap/benchmark/experiments.py:220-221]().
2.  **Dispatch**: If not cached, it calls `getattr(metrics, metric_name)` [shap/benchmark/experiments.py:241-241]().
3.  **Persistence**: Results are saved as `.pickle` files in the `cache_dir` [shap/benchmark/experiments.py:221-223]().

Sources:
- [shap/benchmark/experiments.py:216-245]()
- [shap/benchmark/metrics.py:1-10]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_wheels.yml](.github/workflows/build_wheels.yml)
- [.github/workflows/run_tests.yml](.github/workflows/run_tests.yml)
- [.readthedocs.yml](.readthedocs.yml)
- [README.md](README.md)
- [docs/Makefile](docs/Makefile)
- [docs/api.rst](docs/api.rst)
- [docs/api_examples.rst](docs/api_examples.rst)
- [docs/conf.py](docs/conf.py)
- [docs/contributing.rst](docs/contributing.rst)
- [docs/index.rst](docs/index.rst)
- [docs/requirements-docs.txt](docs/requirements-docs.txt)
- [javascript/index.jsx](javascript/index.jsx)
- [javascript/package-lock.json](javascript/package-lock.json)
- [javascript/package.json](javascript/package.json)
- [javascript/webpack.config.js](javascript/webpack.config.js)
- [notebooks/api_examples/migrating-to-new-api.ipynb](notebooks/api_examples/migrating-to-new-api.ipynb)
- [pyproject.toml](pyproject.toml)
- [requirements.ci.txt](requirements.ci.txt)
- [shap/_explanation.py](shap/_explanation.py)
- [shap/explainers/_additive.py](shap/explainers/_additive.py)
- [shap/explainers/_exact.py](shap/explainers/_exact.py)
- [shap/explainers/_explainer.py](shap/explainers/_explainer.py)
- [shap/explainers/_linear.py](shap/explainers/_linear.py)
- [shap/explainers/_partition.py](shap/explainers/_partition.py)
- [shap/explainers/_permutation.py](shap/explainers/_permutation.py)
- [shap/explainers/_tree.py](shap/explainers/_tree.py)
- [shap/links.py](shap/links.py)
- [shap/maskers/_tabular.py](shap/maskers/_tabular.py)
- [shap/maskers/_text.py](shap/maskers/_text.py)
- [shap/models/__init__.py](shap/models/__init__.py)
- [shap/models/_teacher_forcing.py](shap/models/_teacher_forcing.py)
- [shap/models/_text_generation.py](shap/models/_text_generation.py)
- [shap/models/_topk_lm.py](shap/models/_topk_lm.py)
- [shap/plots/_bar.py](shap/plots/_bar.py)
- [shap/plots/_beeswarm.py](shap/plots/_beeswarm.py)
- [shap/plots/_heatmap.py](shap/plots/_heatmap.py)
- [shap/plots/_violin.py](shap/plots/_violin.py)
- [shap/plots/_waterfall.py](shap/plots/_waterfall.py)
- [shap/plots/resources/bundle.js](shap/plots/resources/bundle.js)
- [shap/utils/_masked_model.py](shap/utils/_masked_model.py)
- [shap/utils/_show_progress.py](shap/utils/_show_progress.py)
- [tests/explainers/test_linear.py](tests/explainers/test_linear.py)
- [tests/explainers/test_tree.py](tests/explainers/test_tree.py)
- [tests/test_explanation.py](tests/test_explanation.py)

</details>



This glossary provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the SHAP library. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow within the repository.

## Core Concepts

### Shapley Values
The mathematical foundation of the library. SHAP (SHapley Additive exPlanations) assigns each feature an importance value for a particular prediction by calculating the average marginal contribution of a feature value across all possible coalitions of features [README.md:18-20]().

### Explanation Object
The primary data container in the new SHAP API. It is a sliceable object that encapsulates SHAP values, base values (expected values), the original data, and metadata like feature names [shap/_explanation.py:96-125]().
*   **`.values`**: The calculated SHAP values (feature attributions) [shap/_explanation.py:110]().
*   **`.base_values`**: The reference value (usually the mean model output over the background dataset) [shap/_explanation.py:111]().
*   **`.data`**: The input features for which the explanation was generated [shap/_explanation.py:112]().
*   **`OpChain`**: A mechanism to track transformations (like `.abs`, `.mean()`, or slicing) applied to an `Explanation` object to support lazy evaluation and historical tracking [shap/_explanation.py:22-95]().

### Explainer
The base class and factory interface for all SHAP explanation algorithms. It dispatches to specific implementations (Tree, Linear, Deep, etc.) based on the model type and user preference [shap/explainers/_explainer.py:22-48]().

---

## Masking System

The masking system is responsible for "hiding" features to simulate their absence during the calculation of Shapley values.

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Masker** | Abstract base or utility that defines how to perturb data. | [shap/maskers/_masker.py]() |
| **Independent** | Masks features by replacing them with values from a background dataset, assuming feature independence. | [shap/explainers/_explainer.py:108]() |
| **Partition** | Uses a hierarchical clustering (dendrogram) to mask groups of features together, maintaining correlation structures. | [shap/explainers/_partition.py:17-37]() |
| **Text Masker** | Handles tokenization and replaces tokens with a `mask_token` (e.g., "...") or `mask_token_id`. | [shap/maskers/_text.py:16-45]() |
| **MaskedModel** | A wrapper that combines a model and a masker to evaluate the model on masked inputs. | [shap/explainers/_partition.py:13]() |

**Sources:** [shap/explainers/_explainer.py:102-134](), [shap/maskers/_text.py:16-110](), [shap/explainers/_partition.py:17-37]()

---

## Algorithm Specifics

### Tree SHAP
A high-speed, exact algorithm for tree ensembles (XGBoost, LightGBM, CatBoost, scikit-learn).
*   **`feature_perturbation`**:
    *   `"tree_path_dependent"`: Follows the tree structure and uses training sample counts in leaves as the background distribution [shap/explainers/_tree.py:178-183]().
    *   `"interventional"`: Uses a provided background dataset to integrate out features [shap/explainers/_tree.py:172-177]().
*   **`TreeEnsemble`**: A unified internal representation of different tree model formats to be processed by the C++ backend [shap/explainers/_tree.py:76-86]().

### Partition SHAP
An algorithm that computes Owen values by recursively explaining a hierarchy of features. It has quadratic runtime relative to the number of features [shap/explainers/_partition.py:17-37]().

### Owen Values
A generalization of Shapley values for games with a coalition structure (hierarchy). In SHAP, these are produced when using a `PartitionExplainer` with a clustering tree [shap/explainers/_partition.py:20-22]().

---

## Natural Language Processing (NLP)

SHAP provides specialized entities for explaining Transformer-based models.

### Text Generation Entities
*   **`TextGeneration` Model**: A wrapper for models that output sequences. It handles the logic of generating target tokens for explanation [shap/models/_text_generation.py:10-40]().
*   **`TeacherForcing`**: A model wrapper used during the explanation of sequence-to-sequence models where the target sequence is fixed [shap/models/_teacher_forcing.py]().
*   **`TopKLM`**: A model wrapper that restricts the output space to the top K most likely tokens [shap/models/_topk_lm.py]().

**Sources:** [shap/models/_text_generation.py:10-65](), [shap/maskers/_text.py:16-60]()

---

## Visualization & UI

### JS Bundle
SHAP uses a React/D3-based frontend for interactive plots like the `force_plot`.
*   **`bundle.js`**: The compiled JavaScript asset located in `shap/plots/resources/`. It is built using Webpack from the `javascript/` directory [shap/plots/resources/bundle.js](), [.github/workflows/run_tests.yml:101-108]().
*   **`initjs()`**: A utility to load the required JavaScript into a Jupyter notebook environment [tests/explainers/test_tree.py:51]().

### Plot Types
*   **Beeswarm**: A summary plot showing the distribution of SHAP values for each feature across all samples [shap/plots/_beeswarm.py:40-57]().
*   **Waterfall**: Visualizes how individual feature contributions sum up from the base value to the final prediction for a single instance [shap/plots/_waterfall.py]().

---

## System Architecture Diagrams

### From Natural Language Space to Code Entities (Model Selection)

This diagram illustrates how user-provided models are mapped to internal SHAP classes.

```mermaid
graph TD
    UserModel["'User Model (e.g., XGBoost, Transformers)'"] -- "Passed to" --> ExplainerFactory["shap.Explainer()"]
    
    subgraph "Internal Dispatch Logic [shap/explainers/_explainer.py]"
        ExplainerFactory --> IsTree{Is Tree Model?}
        IsTree -- "Yes" --> TreeExp["shap.TreeExplainer"]
        IsTree -- "No" --> IsLM{Is Transformer LM?}
        IsLM -- "Yes" --> TextMask["shap.maskers.Text"]
        TextMask --> PartExp["shap.PartitionExplainer"]
        IsLM -- "No" --> LinearExp["shap.LinearExplainer"]
    end

    subgraph "Model Wrappers [shap/models/]"
        PartExp --> TFModel["shap.models.TeacherForcing"]
        PartExp --> TGModel["shap.models.TextGeneration"]
    end
```
**Sources:** [shap/explainers/_explainer.py:49-147](), [shap/explainers/_tree.py:115-148](), [shap/models/_text_generation.py:10-41]()

### Explanation Data Flow

The following diagram shows the lifecycle of an explanation from computation to visualization.

```mermaid
graph LR
    subgraph "Computation Phase"
        Input["X (Data)"] --> ExpObj["shap.Explainer"]
        ExpObj --> Calc["_cext (C++ Extension)"]
        Calc --> RawVals["SHAP Values"]
    end

    subgraph "Data Encapsulation [shap/_explanation.py]"
        RawVals --> ExplanationClass["Explanation Object"]
        ExplanationClass -- ".abs" --> OpChain["OpChain (Lazy Transform)"]
    end

    subgraph "Visualization [shap/plots/]"
        ExplanationClass --> Beeswarm["_beeswarm.py"]
        ExplanationClass --> Waterfall["_waterfall.py"]
        ExplanationClass --> JSPlot["bundle.js (D3/React)"]
    end
```
**Sources:** [shap/_explanation.py:96-125](), [shap/explainers/_tree.py:115-122](), [shap/plots/_beeswarm.py:40-64]()

---

## Technical Abbreviations

*   **CEXT**: C-Extension. Refers to the compiled C++ code in `shap/cext/` that implements high-performance Tree SHAP [shap/explainers/_tree.py:34-36]().
*   **Owen Values**: The specific type of additive feature attribution calculated when features are grouped hierarchically [shap/explainers/_partition.py:20-22]().
*   **SPEC 0**: The scientific Python standard for minimum supported versions of dependencies (NumPy, SciPy, etc.) followed by SHAP [README.md:44-46]().
*   **uv**: The package manager/installer used in CI/CD workflows for fast dependency resolution [pyproject.toml:156-164]().

**Sources:** [README.md:1-50](), [pyproject.toml:1-50](), [shap/explainers/_tree.py:1-50]()