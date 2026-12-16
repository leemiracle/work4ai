<!-- source: DeepWiki mcp.deepwiki.com · repo shap/shap · page 2 Core Components · fetched 2026-11-19 -->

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

