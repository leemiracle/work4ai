<!-- source: DeepWiki mcp.deepwiki.com · repo shap/shap · page 10 Glossary · fetched 2026-11-19 -->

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