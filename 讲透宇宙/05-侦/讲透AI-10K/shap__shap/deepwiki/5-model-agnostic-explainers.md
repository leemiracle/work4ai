<!-- source: DeepWiki mcp.deepwiki.com · repo shap/shap · page 5 Model-agnostic Explainers · fetched 2026-11-19 -->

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

