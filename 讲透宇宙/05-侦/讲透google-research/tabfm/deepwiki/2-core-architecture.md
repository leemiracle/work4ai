<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/tabfm · page 2 Core Architecture · fetched 2026-11-24 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tabfm/__init__.py](tabfm/__init__.py)
- [tabfm/src/jax/tabfm_v1_0_0.py](tabfm/src/jax/tabfm_v1_0_0.py)
- [tabfm/src/pytorch/model.py](tabfm/src/pytorch/model.py)

</details>



TabFM is a foundation model for tabular data built on the **In-Context Learning (ICL)** paradigm. Unlike traditional tabular models that require gradient-based fine-tuning for every new dataset, TabFM performs inference by consuming a "context" of labeled examples (the training set) to predict targets for unlabeled "query" examples (the test set) in a single forward pass.

The architecture is implemented in both JAX/Flax and PyTorch, sharing a hierarchical transformer design that balances the need to model complex feature interactions with the computational constraints of large-scale tabular context.

## In-Context Learning Paradigm

TabFM treats a tabular dataset as a sequence of examples. The input to the model is a set of context rows $(X_{ctx}, Y_{ctx})$ and query rows $(X_{qry})$. The model learns a conditional distribution $P(Y_{qry} | X_{ctx}, Y_{ctx}, X_{qry})$ across the entire context window.

For details on the high-level wrappers that manage this process, see [Scikit-Learn Interface: Classifiers and Regressors](#3).

## Three-Tier Transformer Design

The model processes tabular data through a specialized three-tier transformer architecture. This hierarchy is designed to handle the permutation invariance of features and the varying lengths of tabular context.

### 1. Column Interaction (Feature Space)
Individual cells are first expanded into a high-dimensional space. The `ColEmbedding` module uses a **SetTransformer** (specifically `InducedSelfAttentionBlock` or ISAB) to allow features within a single row to interact. This stage produces a fixed-size representation for each row, regardless of the number of input columns.
*   **Key Component**: `CellEmbedder` (Fourier expansion for numerical values).
*   **Attention**: `InducedSelfAttentionBlock` (ISAB) to keep complexity linear with respect to the number of features.

### 2. Row Interaction (Local Context)
Once column-wise features are aggregated, the model performs row-level attention. This stage uses **Rotary Positional Embeddings (RoPE)** and special `CLS` tokens to capture relationships between nearby rows in the context window.
*   **Key Component**: `RowInteraction` module.
*   **Mechanism**: Uses `row_num_cls` tokens (default 8) to summarize row information.

### 3. ICL Attention (Global Context)
The final tier is the `ICLearning` predictor stack. This is a deep transformer (24 blocks) that performs attention across the entire context sequence. It integrates the embedded query rows with the labeled context rows to produce the final predictions.
*   **Key Component**: `ICLearning` stack.
*   **Depth**: 24 transformer blocks using `RMSNorm`, `SwiGLU` activations, and `PerDimScale`.

For a deep dive into these components, see [Model Architecture: Transformer Design](#2.1).

## System Flow: Data to Prediction

The following diagram illustrates how data flows through the system entities, bridging the scikit-learn API to the underlying transformer blocks.

**TabFM Data Flow Diagram**
```mermaid
graph TD
    subgraph "Scikit-Learn Interface"
        A["TabFMClassifier / TabFMRegressor"] --> B["PreprocessingPipeline"]
        B --> C["EnsembleGenerator"]
    end

    subgraph "Core Architecture (Natural Language to Code)"
        C -->|"Tensors (x, y, mask)"| D["TabFM.forward()"]
        D --> E["CellEmbedder"]
        E --> F["ColEmbedding (ISAB)"]
        F --> G["RowInteraction (RoPE)"]
        G --> H["ICLearning (24 Blocks)"]
        H --> I["Output Head (Logits/Values)"]
    end

    subgraph "Backend Execution"
        I --> J["JAX (model.py)"]
        I --> K["PyTorch (pytorch/model.py)"]
    end
```
Sources: [tabfm/src/classifier_and_regressor.py:1-100](), [tabfm/src/jax/model.py:644-710](), [tabfm/src/pytorch/model.py:15-25]()

## Backend Implementations

TabFM provides two functionally equivalent backends. While they share the same architectural logic, they are optimized for different ecosystems.

### JAX Backend
The primary implementation uses **Flax NNX**. It is optimized for high-performance training and inference on TPUs and GPUs. It utilizes `orbax` for checkpointing and `memory_efficient_attention` (Flash Attention) to handle large context windows.
*   **Factory**: `tabfm.src.jax.tabfm_v1_0_0.load()`
*   **Key Features**: JIT compilation, NamedSharding for multi-device parallelism.

For details, see [JAX Backend](#2.2).

### PyTorch Backend
A faithful port of the JAX architecture to `torch.nn.Module`. This backend is designed for users who prefer the PyTorch ecosystem or require integration with PyTorch-based deployment pipelines. It includes specific numerical parity features like `RoPE` frequency buffers to match JAX outputs exactly.
*   **Factory**: `tabfm.src.pytorch.tabfm_v1_0_0.load()`
*   **Key Features**: Eager execution, FFN/Cell chunking to prevent Out-Of-Memory (OOM) errors on large datasets.

For details, see [PyTorch Backend](#2.3).

**Backend Class Association**
```mermaid
graph LR
    subgraph "JAX Entities"
        J1["tabfm_v1_0_0.load"] --> J2["jax.model.TabFM"]
        J2 --> J3["nnx.Module"]
        J2 --> J4["checkpointing.restore_checkpoint_state"]
    end

    subgraph "PyTorch Entities"
        P1["pytorch.tabfm_v1_0_0.load"] --> P2["pytorch.model.TabFM"]
        P2 --> P3["nn.Module"]
        P2 --> P4["torch_convert.convert"]
    end
```
Sources: [tabfm/src/jax/tabfm_v1_0_0.py:127-165](), [tabfm/src/pytorch/tabfm_v1_0_0.py:60-100](), [tabfm/src/jax/model.py:644-650](), [tabfm/src/pytorch/model.py:343-350]()

## Model Persistence and Checkpoints
Weights for TabFM are hosted on Hugging Face and managed via `orbax`. The system supports loading weights into either the JAX or PyTorch backend, with the latter involving a mechanical weight mapping process to ensure numerical parity.

For details, see [Checkpointing and Model Persistence](#2.4).

Sources: [tabfm/src/jax/tabfm_v1_0_0.py:34-35](), [tabfm/src/jax/checkpointing.py:1-50]()

---

