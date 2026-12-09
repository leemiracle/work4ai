<!-- source: DeepWiki mcp.deepwiki.com · repo goombalab/hnet · page 8 Glossary · fetched 2026-11-28 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hnet/models/config_hnet.py](hnet/models/config_hnet.py)
- [hnet/models/hnet.py](hnet/models/hnet.py)
- [hnet/modules/dc.py](hnet/modules/dc.py)
- [hnet/modules/isotropic.py](hnet/modules/isotropic.py)
- [hnet/modules/mha.py](hnet/modules/mha.py)
- [hnet/modules/utils.py](hnet/modules/utils.py)

</details>



This page provides definitions and technical implementation details for terms, abbreviations, and domain-specific concepts used throughout the H-Net codebase.

## Core Concepts

### Hierarchical Sequence Modeling
H-Net implements a recursive hierarchical structure where a sequence is processed at multiple levels of granularity. Instead of a flat stack of layers, the model is organized into "stages." Each stage can contain an encoder, a sub-model (the "main network"), and a decoder.

*   **Stage**: A level in the hierarchy. `stage_idx` 0 represents the base level (e.g., byte-level). [hnet/models/hnet.py:54-55]()
*   **Innermost Stage**: The deepest level of the hierarchy that does not contain further sub-models. It consists only of a `main_network` of `Isotropic` layers. [hnet/models/hnet.py:65-67]()

### Dynamic Chunking (DC)
The mechanism for end-to-end hierarchical modeling. It allows the model to learn how to group tokens into higher-level units (chunks) dynamically based on the input content, rather than using fixed window sizes. [README.md:14-16]()

### Isotropic Components
Refers to standard, non-hierarchical sequence modeling blocks (Mamba or Attention) that maintain a constant sequence length and dimension throughout their stack. [hnet/modules/isotropic.py:45-47]()

---

## Architectural Components

### RoutingModule
The module responsible for predicting boundaries between chunks. It uses the cosine similarity between the current hidden state and the previous hidden state to determine if a new chunk should begin. [hnet/modules/dc.py:47-49]()

*   **Implementation**: It applies linear projections `q_proj_layer` and `k_proj_layer` to consecutive hidden states and calculates `boundary_prob` using `(1 - cos_sim) / 2`. [hnet/modules/dc.py:53-92]()
*   **Boundary Mask**: A boolean tensor where `True` indicates the end of a chunk. [hnet/modules/dc.py:106]()

### ChunkLayer
The transition module that reduces the sequence length. It selects the hidden states at the indices marked by the `boundary_mask` and passes them to the next stage of the hierarchy. [hnet/modules/dc.py:167-175]()

### DeChunkLayer
The module that expands the sequence length back to the original resolution. It uses an Exponential Moving Average (EMA) to spread the information from the higher-level "chunk" representation across the original token positions. [hnet/modules/dc.py:221-224]()

*   **Implementation**: It utilizes the `mamba_chunk_scan_combined` kernel from the `mamba_ssm` package to perform the expansion efficiently. [hnet/modules/dc.py:254-263]()

### HNetState
A recursive dataclass used during inference to store the state (KV caches, SSM states, and DC states) for all levels of the hierarchy. [hnet/models/hnet.py:34-40]()

---

## Code Entity Space Mapping

### Data Flow Diagram: Hierarchical Processing
The following diagram maps the natural language concept of "Hierarchical Processing" to the specific classes and functions in the `HNet` implementation.

```mermaid
graph TD
    subgraph ["HNet.forward (hnet/models/hnet.py)"]
        A["Input (B, L, D)"] --> B["encoder (Isotropic)"]
        B --> C["routing_module (RoutingModule)"]
        C --> D["chunk_layer (ChunkLayer)"]
        D --> E["main_network (HNet or Isotropic)"]
        E --> F["dechunk_layer (DeChunkLayer)"]
        F --> G["residual_func (STE Residual)"]
        G --> H["decoder (Isotropic)"]
        H --> I["Output (B, L, D)"]
    end

    subgraph ["State Management"]
        J["HNetState"] -.->|"caches"| B
        J -.->|"caches"| E
        J -.->|"caches"| H
        J -.->|"last_hidden"| C
        J -.->|"last_value"| F
    end
```
**Sources:** [hnet/models/hnet.py:34-40](), [hnet/models/hnet.py:43-110]()

### Architecture Layout Mapping
H-Net uses a specific string-based configuration format in `arch_layout` to define the sequence of blocks.

| Symbol | Code Entity | Description |
| :--- | :--- | :--- |
| `m` | `Mamba2Wrapper` | Mamba2 block with a single residual path. |
| `M` | `Mamba2Wrapper` | Mamba2 block with dual residual paths (Pre-norm). |
| `t` | `CausalMHA` | Multi-Head Attention block with a single residual path. |
| `T` | `CausalMHA` | Multi-Head Attention block with dual residual paths. |

```mermaid
graph LR
    subgraph ["Isotropic Layout Parsing (hnet/modules/isotropic.py)"]
        STR["arch_layout: 'm12t2'"] --> PARSE["re.findall"]
        PARSE --> LOOP["Loop over (arch, n_layer)"]
        LOOP --> CB["create_block (hnet/modules/block.py)"]
        CB --> BLK["Block (hnet/modules/block.py)"]
    end
```
**Sources:** [hnet/modules/isotropic.py:62-96](), [hnet/modules/block.py:14-16]()

---

## Technical Abbreviations

*   **STE (Straight-Through Estimator)**: Used in `residual_func` to allow gradients to flow through the discrete chunking decisions. [hnet/models/hnet.py:20-31]()
*   **EMA (Exponential Moving Average)**: The mathematical foundation of the `DeChunkLayer`, implemented via the Mamba scan kernel. [hnet/modules/dc.py:221-224]()
*   **MHA (Multi-Head Attention)**: Implemented using `FlashCausalSelfAttention` for efficient sequence processing. [hnet/modules/mha.py:18-19]()
*   **SSM (State Space Model)**: Refers to the Mamba architecture used as a mixer in the model blocks. [hnet/models/config_hnet.py:14-19]()
*   **RMSNorm**: Root Mean Square Layer Normalization, used as the standard normalization layer. [hnet/modules/isotropic.py:98]()

---

## Utility Functions

### `get_seq_idx`
Generates an index tensor to distinguish between different sequences within a packed batch, ensuring that states (like convolution or SSM states) do not leak across sequence boundaries.
**Sources:** [hnet/modules/utils.py:6-11]()

### `apply_optimization_params`
A helper that attaches metadata to PyTorch parameters (e.g., `lr_multiplier`). This is used to scale learning rates for different stages of the hierarchy.
**Sources:** [hnet/modules/utils.py:20-33](), [hnet/models/hnet.py:150-156]()