<!-- source: DeepWiki mcp.deepwiki.com · repo MarcoMeter/episodic-transformer-memory-ppo · extra page Positional Encoding and Memory Indexing · fetched 2026-12-07 -->

# Positional Encoding and Memory Indexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [buffer.py](buffer.py)
- [enjoy.py](enjoy.py)
- [transformer.py](transformer.py)

</details>



This page details how the Episodic Transformer provides temporal context to its attention mechanism and how it manages the sliding window of past experiences (memories) during both training and inference.

## Positional Encoding

To allow the Transformer to distinguish between different time steps within its memory window, the system supports two types of positional encodings: Sinusoidal (relative) and Learned (absolute).

### Sinusoidal Position
The `SinusoidalPosition` class implements relative positional encoding. It generates a fixed pattern of sine and cosine waves at different frequencies, which are added to the input embeddings. This allows the model to attend to tokens based on their relative distance.

- **Implementation**: It pre-calculates inverse frequencies and registers them as a buffer [transformer.py:174-180]().
- **Forward Pass**: It generates a grid of positions and computes the sin/cos components, which are then added to the input tensor `x` [transformer.py:182-192]().

### Learned Positional Embeddings
Alternatively, the `Transformer` class can use learned embeddings via `nn.Embedding`. This treats each position in the memory window as a unique index that the model learns to represent during training [transformer.py:214-216]().

### Entity Mapping: Positional Logic
The following diagram maps the mathematical concept of positional encoding to the specific classes and logic in the codebase.

**Positional Encoding Data Flow**
```mermaid
graph TD
    subgraph "Logic Space"
        A["Relative Temporal Context"]
        B["Absolute Temporal Context"]
    end

    subgraph "Code Entity Space (transformer.py)"
        C["SinusoidalPosition Class"]
        D["nn.Embedding (learned)"]
        E["Transformer.forward()"]
    end

    A --> C
    B --> D
    C --> E
    D --> E
    E -- "Add to" --> F["Input Embeddings"]
```
Sources: [transformer.py:174-192](), [transformer.py:214-216](), [transformer.py:255-263]()

---

## Memory Indexing and Sliding Window

The Transformer maintains an "episodic memory" that grows with the episode length. However, the attention mechanism only looks at a fixed-size window defined by `memory_length`.

### Sliding Window Construction
The `memory_indices` tensor is responsible for selecting the correct slice of the past for any given time step $t$.

1.  **Initial Repetitions**: For the first few steps (where $t < \text{memory\_length}$), the window is padded or repeated to maintain a consistent shape [enjoy.py:25-27]().
2.  **Sliding Logic**: As $t$ increases, the window shifts. The `memory_indices` are pre-calculated to provide a range from $[t - \text{memory\_length} + 1, t]$ [enjoy.py:26]().
3.  **Buffer Storage**: During training, these indices are stored in the `Buffer` to allow for efficient mini-batch sampling [buffer.py:47]().

### Memory Masking
To prevent the model from "looking into the future" during training (causality) and to handle the padding of the sliding window, a `memory_mask` is used.

- **Causal Mask**: A lower-triangular mask created using `torch.tril` with a diagonal offset of -1 [enjoy.py:21]().
- **Attention Integration**: In `MultiHeadAttention`, this mask is used to fill future or invalid indices with a very low value (`-1e20`), effectively zeroing out the attention weights after the softmax [transformer.py:65-66]().

### Data Flow: Memory Retrieval
This diagram illustrates how indices and masks are used to retrieve context from the episodic memory during inference.

**Memory Retrieval Mechanism**
```mermaid
graph LR
    subgraph "Inference Loop (enjoy.py)"
        T["Time step t"]
        MI["memory_indices[t]"]
        MM["memory_mask[t]"]
    end

    subgraph "Storage (Buffer / Memory Tensor)"
        MEM["Episodic Memory Tensor"]
    end

    subgraph "Model Forward (transformer.py)"
        ATT["MultiHeadAttention"]
    end

    T --> MI
    T --> MM
    MI -- "Slice" --> MEM
    MEM -- "in_memory" --> ATT
    MM -- "mask" --> ATT
```
Sources: [enjoy.py:21-28](), [enjoy.py:69-71](), [transformer.py:31-44](), [buffer.py:42-47]()

---

## Technical Summary Table

| Component | Logic Reference | Primary Purpose |
| :--- | :--- | :--- |
| **SinusoidalPosition** | [transformer.py:174]() | Provides relative temporal distance information. |
| **memory_indices** | [enjoy.py:26](), [buffer.py:47]() | Pre-calculated indices for the sliding window slice. |
| **memory_mask** | [enjoy.py:21](), [buffer.py:43]() | Causal lower-triangular mask to ensure temporal consistency. |
| **memory_length** | [buffer.py:25]() | Configurable hyperparameter defining the Transformer's context window. |
| **init_transformer_memory** | [enjoy.py:9]() | Helper function to pre-allocate memory and indexing tensors. |

Sources: [transformer.py:174-192](), [enjoy.py:9-28](), [buffer.py:25-47]()

---

