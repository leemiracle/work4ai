<!-- source: DeepWiki mcp.deepwiki.com · repo Robbyant/lingbot-map · page 3 Transformer Layers · fetched 2026-11-19 -->

# Transformer Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo.py](demo.py)

</details>



The `lingbot_map/layers/` directory contains the modular building blocks used to construct the GCT (Geometric Context Transformer) architecture. These layers handle the core computations of the transformer, including spatial-temporal attention, positional encoding, and KV cache management for efficient streaming inference.

The architecture relies on a specialized attention system that supports both standard scaled dot-product attention (SDPA) and a high-performance paged KV cache implementation via FlashInfer.

### Core Components

The transformer layers are organized into three primary functional areas:

| Component | Class / Module | Responsibility |
| :--- | :--- | :--- |
| **Attention** | `Attention`, `FlashInferAttention`, `SDPAAttention` | Implements multi-head attention with support for causal masking and KV caching. |
| **KV Management** | `FlashInferKVCacheManager` | Manages GPU memory for keys and values using a two-stream paged architecture. |
| **Positional Embedding** | `RotaryPositionEmbedding2D`, `WanRotaryPosEmbed` | Applies 2D and 3D Rotary Positional Embeddings (RoPE) to patches and frames. |

### System Hierarchy and Data Flow

The following diagram illustrates how the layer modules interact during a streaming forward pass. The `AggregatorStream` coordinates these layers to process incoming video frames while maintaining historical context in the KV cache.

**Transformer Layer Interaction Diagram**
```mermaid
graph TD
    subgraph "AggregatorStream [lingbot_map/models/aggregator.py]"
        direction TB
        A["Block (Frame/Global)"]
    end

    subgraph "Attention Logic [lingbot_map/layers/attention.py]"
        B["FlashInferAttention"]
        C["SDPAAttention"]
    end

    subgraph "Memory Management [lingbot_map/layers/kv_cache.py]"
        D["FlashInferKVCacheManager"]
    end

    subgraph "Positional Encoding [lingbot_map/layers/rope.py]"
        E["RotaryPositionEmbedding2D"]
        F["WanRotaryPosEmbed"]
    end

    A -->|"calls"| B
    A -->|"calls"| C
    B -->|"requests cache"| D
    A -->|"apply_rotary_emb"| E
    A -->|"apply_rotary_emb"| F
```
Sources: [lingbot_map/models/aggregator.py:1-50](), [lingbot_map/layers/attention.py:10-30](), [lingbot_map/layers/kv_cache.py:15-40]()

---

### [Attention Mechanisms](#3.1)

The codebase provides multiple attention implementations to balance compatibility and performance. The primary interface is the `Attention` class [lingbot_map/layers/attention.py:122](), which acts as a wrapper.

*   **FlashInferAttention**: The high-performance path. It uses paged KV caching to handle long sequences and streaming frames without recomputing previous keys and values. It supports a two-phase execution: `plan` (pre-allocating resources) and `run` (executing the kernel).
*   **SDPAAttention**: A fallback implementation using standard PyTorch `scaled_dot_product_attention`. It stores the KV cache in a Python dictionary, making it compatible with environments where FlashInfer is unavailable.

For details on implementation and the two-phase forward logic, see [Attention Mechanisms](#3.1).

Sources: [lingbot_map/layers/attention.py:122-250](), [lingbot_map/layers/attention.py:274-350]()

---

### [FlashInfer KV Cache Manager](#3.2)

The `FlashInferKVCacheManager` [lingbot_map/layers/kv_cache.py:154]() is the backbone of the streaming engine. It manages a "two-stream" paged design:
1.  **Patch Pages**: Store the dense spatial features of each frame.
2.  **Special Pages**: Store global tokens (e.g., camera, register, and scale tokens).

The manager handles `append_frame` operations for new data and `evict_frames` for sliding-window memory management, ensuring the GPU memory footprint remains constant during long-duration streaming.

For details on the paged memory layout and eviction strategies, see [FlashInfer KV Cache Manager](#3.2).

Sources: [lingbot_map/layers/kv_cache.py:154-300](), [lingbot_map/layers/kv_cache.py:447-500]()

---

### [Positional Embeddings: RoPE and 3D RoPE](#3.3)

To maintain geometric consistency across spatial and temporal dimensions, LingBot-Map uses Rotary Positional Embeddings (RoPE).

*   **RotaryPositionEmbedding2D**: Applied within a single frame to encode the 2D spatial arrangement of patches [lingbot_map/layers/rope.py:12]().
*   **WanRotaryPosEmbed**: A 3D variant used in streaming contexts to encode the temporal progression of frames alongside their spatial dimensions [lingbot_map/layers/rope.py:118]().

These embeddings are applied via the `apply_rotary_emb` function, which rotates query and key vectors in the frequency domain before the attention operation.

For details on the mathematical application and configuration, see [Positional Embeddings: RoPE and 3D RoPE](#3.3).

Sources: [lingbot_map/layers/rope.py:12-60](), [lingbot_map/layers/rope.py:118-180]()

---

### Layer Integration in GCT

The `GCTStream` model initializes these layers based on the provided configuration. For example, the choice between `use_sdpa` (standard attention) or FlashInfer is determined during model construction in `demo.py`.

**Code-to-System Mapping**
```mermaid
graph LR
    subgraph "Configuration [demo.py]"
        CFG["args.use_sdpa"]
    end

    subgraph "Model Factory [lingbot_map/models/gct_stream.py]"
        M["GCTStream.__init__"]
    end

    subgraph "Layer Instances [lingbot_map/layers/]"
        ATT["Attention (class)"]
        KVM["FlashInferKVCacheManager (class)"]
        ROPE["WanRotaryPosEmbed (class)"]
    end

    CFG --> M
    M -->|"instantiates"| ATT
    M -->|"instantiates"| KVM
    M -->|"instantiates"| ROPE
```
Sources: [demo.py:110-120](), [lingbot_map/models/gct_stream.py:40-100]()

---

