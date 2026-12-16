<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/tabfm · page 7 Glossary · fetched 2026-11-24 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/tabarena_classification_example.py](examples/tabarena_classification_example.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [tabfm/src/classifier_and_regressor.py](tabfm/src/classifier_and_regressor.py)
- [tabfm/src/classifier_and_regressor_test.py](tabfm/src/classifier_and_regressor_test.py)
- [tabfm/src/jax/model.py](tabfm/src/jax/model.py)
- [tabfm/src/jax/tabfm_v1_0_0.py](tabfm/src/jax/tabfm_v1_0_0.py)
- [tabfm/src/pytorch/model.py](tabfm/src/pytorch/model.py)

</details>



This page provides definitions for codebase-specific terms, architectural components, and domain concepts used within the TabFM repository.

## Core Concepts

### In-Context Learning (ICL)
In the context of TabFM, ICL refers to the model's ability to perform supervised learning (classification or regression) by processing a concatenated sequence of labeled "support" examples and unlabeled "query" examples in a single forward pass. The model "learns" the mapping from features to targets from the context provided in the input tensor, rather than through weight updates.
*   **Implementation**: Handled by the `ICLearning` class which manages 24 transformer blocks [tabfm/src/jax/model.py:1085-1105]().
*   **Data Flow**: The model accepts a 3D tensor where the sequence dimension contains both training rows and the target test rows [tabfm/src/classifier_and_regressor.py:1118-1135]().

### Column-Row-ICL Hierarchy
The TabFM architecture processes tabular data through three distinct attention stages to handle the structural properties of tables (permutation invariance of columns, relationship between rows).

| Stage | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Column Attention** | `ColEmbedding` | Aggregates information across features within a single row using Set Transformers [tabfm/src/jax/model.py:917-945](). |
| **Row Interaction** | `RowInteraction` | Allows rows to communicate, often using a small set of learned `CLS` tokens to summarize row state [tabfm/src/jax/model.py:996-1025](). |
| **ICL Attention** | `ICLearning` | The main predictor stack where support rows and query rows interact to produce final predictions [tabfm/src/jax/model.py:1085-1105](). |

## Codebase Entities

### TabFMClassifier / TabFMRegressor
The primary high-level interfaces that follow the `scikit-learn` API (`fit`, `predict`, `predict_proba`). They wrap the underlying JAX or PyTorch neural networks and handle the complexities of batching, ensembling, and calibration.
*   **Definition**: [tabfm/src/classifier_and_regressor.py:843-850]() (Classifier) and [tabfm/src/classifier_and_regressor.py:1414-1420]() (Regressor).
*   **Ensemble Factory**: Both classes provide a `.ensemble()` class method to instantiate a pre-configured high-performance pipeline [tabfm/src/classifier_and_regressor.py:1020-1054]().

### EnsembleGenerator
A utility class that creates multiple "views" of the input data to improve model robustness. It generates diverse feature sets by applying different normalization methods, feature crosses, and SVD components.
*   **Key Function**: `transform()` produces a dictionary of tensors, one for each normalization method [tabfm/src/classifier_and_regressor.py:734-750]().
*   **Features**: Supports `permute_categorical` to shuffle ordinal encodings and `feat_shuffle_method` to vary column order [tabfm/src/classifier_and_regressor.py:532-555]().

### TransformToNumerical
The first stage of the preprocessing pipeline. It converts a raw `pandas.DataFrame` containing mixed types (numeric, categorical, datetime) into a clean numeric `numpy` array.
*   **Definition**: [tabfm/src/classifier_and_regressor.py:280-300]().
*   **Logic**: Detects datetimes via `_looks_like_datetime` [tabfm/src/classifier_and_regressor.py:230-245]() and uses `CategoricalOrdinalEncoder` for strings [tabfm/src/classifier_and_regressor.py:98-116]().

## Technical Terms

### Induced Self-Attention Block (ISAB)
A memory-efficient attention mechanism used in the column embedding stage. Instead of $O(H^2)$ attention between $H$ features, it uses a smaller set of $I$ "induced" tokens to mediate the interaction, reducing complexity to $O(H \cdot I)$.
*   **Implementation**: `InducedSelfAttentionBlock` [tabfm/src/jax/model.py:488-510]().
*   **PyTorch Port**: `InducedSelfAttentionBlock` [tabfm/src/pytorch/model.py:174-185]().

### PerDimScale
A specialized scaling layer that applies a learned, softplus-constrained weight to each dimension of the head in the attention mechanism. This is a critical component for maintaining numerical parity between backends.
*   **JAX Implementation**: [tabfm/src/jax/model.py:169-180]().
*   **PyTorch Implementation**: [tabfm/src/pytorch/model.py:102-103]() (within `MultiheadAttention`).

### Flash Attention
A memory-efficient attention kernel. TabFM uses it by default for ICL attention to handle long sequences of rows without exceeding GPU/TPU memory.
*   **JAX Dispatch**: Managed via `AttentionImplementation.FLASH` [tabfm/src/jax/model.py:61-66]().
*   **Wrapper**: [tabfm/src/jax/memory_efficient_attention.py:25-40]().

## System Architecture Diagrams

### From Data to Model: Space Mapping
This diagram shows how high-level Python objects are transformed into the specific tensor structures required by the neural network code.

```mermaid
graph TD
    subgraph "Natural Language / Data Space"
        df["pandas.DataFrame (Raw Data)"]
        target["y (Labels/Targets)"]
    end

    subgraph "Code Entity Space (Preprocessing)"
        TTN["TransformToNumerical"]
        EG["EnsembleGenerator"]
        PP["PreprocessingPipeline"]
    end

    subgraph "Code Entity Space (Tensors)"
        XT["X_tensor (B, T, H)"]
        YT["y_tensor (B, T, 1)"]
    end

    df --> TTN
    TTN --> EG
    EG --> PP
    PP --> XT
    target --> YT
    
    XT --> TabFM_Forward["tabfm.src.jax.model.TabFM.predict()"]
    YT --> TabFM_Forward
```
**Sources**: [tabfm/src/classifier_and_regressor.py:1118-1150](), [tabfm/src/jax/model.py:1145-1160]()

### Model Execution Hierarchy
This diagram maps the architectural concepts to the specific classes implementing them in the JAX backend.

```mermaid
graph TD
    subgraph "Input Processing"
        CE["CellEmbedder (tabfm.src.jax.model.CellEmbedder)"]
        FE["Fourier Expansion (tabfm.src.jax.model.FourierFeatures)"]
    end

    subgraph "Hierarchical Attention"
        COL["ColEmbedding (tabfm.src.jax.model.ColEmbedding)"]
        ISAB["InducedSelfAttentionBlock"]
        ROW["RowInteraction (tabfm.src.jax.model.RowInteraction)"]
        ICL["ICLearning (tabfm.src.jax.model.ICLearning)"]
    end

    CE --> FE
    FE --> COL
    COL --> ISAB
    ISAB --> ROW
    ROW --> ICL
    ICL --> Output["Final Logits / Predictions"]
```
**Sources**: [tabfm/src/jax/model.py:917-1105](), [tabfm/src/jax/tabfm_v1_0_0.py:38-64]()

## Abbreviations Table

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **OOF** | Out-of-Fold | Used during ensemble weight optimization (NNLS) to prevent overfitting [tabfm/src/classifier_and_regressor.py:1260-1280](). |
| **NNLS** | Non-Negative Least Squares | The algorithm used to find optimal blending weights for the ensemble [tabfm/src/classifier_and_regressor.py:1294-1305](). |
| **RoPE** | Rotary Positional Embedding | Used in `RowInteraction` to encode the relative order of rows [tabfm/src/jax/model.py:197-215](). |
| **SwiGLU** | Swish-Gated Linear Unit | The activation function used in the transformer Feed-Forward Networks (FFN) [tabfm/src/jax/model.py:418-435](). |
| **TPU** | Tensor Processing Unit | Primary hardware target for the JAX backend, though CUDA is also supported [pyproject.toml:79-82](). |

**Sources**: [tabfm/src/classifier_and_regressor.py:1260-1305](), [tabfm/src/jax/model.py:197-435](), [pyproject.toml:79-82]()