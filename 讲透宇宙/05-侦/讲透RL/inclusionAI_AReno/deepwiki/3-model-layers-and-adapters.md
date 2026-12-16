<!-- source: DeepWiki mcp.deepwiki.com · repo inclusionAI/AReno · page 3 Model Layers and Adapters · fetched 2026-11-13 -->

# Model Layers and Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [areno/engine/modeling.py](areno/engine/modeling.py)
- [areno/models/__init__.py](areno/models/__init__.py)
- [areno/models/_shared/__init__.py](areno/models/_shared/__init__.py)

</details>



AReno implements a high-performance transformer architecture designed for single-node efficiency and agentic rollout. Instead of relying on generic model loaders, AReno uses a **Model Adapter** system that maps HuggingFace configurations to optimized, AReno-native implementations built from a library of reusable, tensor-parallel (TP) aware layers.

### Architectural Overview

The modeling subsystem is divided into two primary concerns:
1.  **Layer Library**: A collection of `nn.Module` building blocks (e.g., Attention, MLP, RMSNorm) that are optimized for sharded execution across multiple GPUs within a single node.
2.  **Adapter Registry**: A pluggable system that identifies the model architecture from a HuggingFace `config.json` and assembles the corresponding AReno-native model using the layer library.

The engine utilizes `build_model_on_device` to instantiate these models directly on the target device and in the target precision (e.g., BF16/FP16), often bypassing standard initialization overhead via the `skip_torch_init` context manager [[areno/engine/modeling.py:23-33]](), [[areno/engine/modeling.py:35-58]]().

### Layer and Adapter Relationship

The following diagram illustrates how the `ArenoEngine` bridges the gap between high-level HuggingFace configurations and the low-level sharded layers defined in the library.

**Model Construction Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Config)"
        HF_CFG["HF config.json"]
    end

    subgraph "Code Entity Space (Adapter Registry)"
        REGISTRY["areno.models.registry.register_adapter"]
        ADAPTER["ModelAdapter subclass (e.g., LlamaAdapter)"]
        MATCH["ModelAdapter.match_hf_config()"]
    end

    subgraph "Code Entity Space (Layer Library)"
        LIB_ATTN["CausalSelfAttention"]
        LIB_MLP["MLP"]
        LIB_TP["QKVParallelLinear / RowParallelLinear"]
    end

    HF_CFG --> MATCH
    MATCH --> REGISTRY
    REGISTRY --> ADAPTER
    ADAPTER -- "build()" --> LIB_ATTN
    ADAPTER -- "build()" --> LIB_MLP
    LIB_ATTN --> LIB_TP
```
**Sources:** [[areno/models/registry.py:11-30]](), [[areno/models/base.py:5-6]](), [[areno/engine/modeling.py:23-30]]()

---

### Engine Layer Library

The Engine Layer Library provides the fundamental primitives for transformer models. These layers are designed to be "TP-aware," meaning they handle the necessary communication (like `all_reduce` for row-parallel linear layers) internally to support Tensor Parallelism.

Key components include:
*   **Attention Mechanisms**: `CausalSelfAttention` with support for sharded QKV projections and multiple backends (Flash Attention for training/inference and a native fallback).
*   **Linear Layers**: `QKVParallelLinear` for column-parallel sharding of attention heads and `RowParallelLinear` for MLP output projections.
*   **Normalization and Embeddings**: Optimized `RMSNorm`, `RotaryEmbedding` (RoPE), and vocabulary embedding layers.

For a detailed reference of these modules and their parameters, see **[Engine Layer Library (#3.1)](#)**.

---

### Supported Model Families and Adapter Registry

AReno does not use a "one-size-fits-all" model class. Instead, it uses a registry of `ModelAdapter` implementations. When a model path is provided to the engine, the registry iterates through registered adapters to find one that can handle the specific architecture.

**Registry Lookup Logic**
```mermaid
graph LR
    subgraph "Inference/Training Initialization"
        START["Engine Start"]
        BUILD["build_model()"]
    end

    subgraph "Registry Logic"
        REG["Adapter Registry"]
        L_ADAPT["LlamaAdapter"]
        Q_ADAPT["Qwen3Adapter"]
        G_ADAPT["Gemma4Adapter"]
    end

    START --> BUILD
    BUILD -- "Check config.json" --> REG
    REG -- "match_hf_config()" --> L_ADAPT
    REG -- "match_hf_config()" --> Q_ADAPT
    REG -- "match_hf_config()" --> G_ADAPT
```
**Sources:** [[areno/models/__init__.py:8-29]](), [[areno/models/registry.py:11-30]]()

#### Currently Supported Families
The registry includes adapters for several popular model families, ensuring that weights can be loaded directly from HuggingFace safetensors:
*   **Llama**: Standard Llama 2/3 architectures [[areno/models/__init__.py:13]]().
*   **Qwen**: Support for Qwen3, Qwen3.5, and their MoE (Mixture-of-Experts) variants [[areno/models/__init__.py:15-16]]().
*   **Gemma**: Support for Gemma4 [[areno/models/__init__.py:12]]().
*   **Specialized Models**: MiniCPMV4.6 and Bailing (MoE Linear V2) [[areno/models/__init__.py:11-14]]().

For details on how to implement a new adapter or the specifics of weight mapping, see **[Supported Model Families and Adapter Registry (#3.2)](#)**.

---

### Shared Utilities

The modeling system also includes a set of shared helpers in `areno.models._shared` that provide common functionality across different architectures, such as weight loading logic, specific activation functions, or tensor manipulation utilities [[areno/models/_shared/__init__.py:1]](). Additionally, `areno.engine.modeling` provides the `unwrap_model` function to handle `torch.compile` indirections during checkpointing [[areno/engine/modeling.py:66-72]]().

**Sources:**
- `areno/engine/modeling.py` [[23-33, 35-58, 66-72]]()
- `areno/models/__init__.py` [[8-31]]()
- `areno/models/_shared/__init__.py` [[1]]()

---

