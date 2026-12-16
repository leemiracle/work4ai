<!-- source: DeepWiki mcp.deepwiki.com · repo shap/shap · page 7 Model Integration · fetched 2026-11-19 -->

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

