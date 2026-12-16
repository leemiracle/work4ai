<!-- source: DeepWiki mcp.deepwiki.com · repo shap/shap · page 3 Tree-based Explainers · fetched 2026-11-19 -->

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

