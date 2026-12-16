<!-- source: DeepWiki mcp.deepwiki.com · repo Robbyant/lingbot-map · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo.py](demo.py)

</details>



The **Geometric Context Transformer (GCT)** is a feed-forward 3D foundation model designed for efficient, streaming 3D reconstruction. It unifies coordinate grounding, dense geometric estimation, and long-range drift correction into a single transformer-based framework [README.md:27-31]().

The architecture is built to handle long sequences (exceeding 10,000 frames) at high frame rates (~20 FPS) by leveraging a paged KV cache mechanism and a specialized attention strategy [README.md:30-31]().

### System Overview

The model processes an incoming stream of images and outputs dense geometric information (depth and point maps) alongside camera poses (extrinsics and intrinsics). The system is divided into three primary functional layers:

1.  **Aggregator**: Responsible for patch embedding via DINOv2 and managing the spatial-temporal context through special tokens (camera, register, scale) [lingbot_map/models/gct_stream.py:110-120]().
2.  **Transformer Backbone**: A series of blocks that alternate between intra-frame spatial attention and cross-frame temporal attention. It utilizes **FlashInfer** for paged KV cache management to maintain efficiency over long sequences [README.md:60-67]().
3.  **Prediction Heads**: Task-specific modules that decode the transformer features into geometric primitives: `DPTHead` for dense maps and `CameraHead` (or `CameraCausalHead`) for iterative pose refinement [lingbot_map/models/gct_stream.py:110-120]().

### Component Hierarchy

The following diagram illustrates the relationship between the high-level system components and the specific classes defined in the codebase.

**Diagram: System Component Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Streaming Model"]
        B["Feature Extractor"]
        C["Geometric Heads"]
    end

    subgraph "Code Entity Space"
        A --> GCT["GCTStream (gct_stream.py)"]
        A --> GCTW["GCTStreamWindow (gct_stream_window.py)"]
        
        GCT --> AGG["AggregatorStream (aggregator.py)"]
        GCT --> HEADS["Prediction Heads"]
        
        HEADS --> DPT["DPTHead (dpt_head.py)"]
        HEADS --> CAM["CameraCausalHead (camera_head.py)"]
        
        AGG --> DINO["DINOv2 ViT Backbone"]
    end

    GCT -- "manages" --> KV["FlashInferKVCacheManager"]
```
Sources: [lingbot_map/models/gct_stream.py:110-120](), [demo.py:102-120](), [README.md:27-31]()

---

### GCT Model Hierarchy
The model logic is encapsulated in the `GCTBase` abstract hierarchy. This structure ensures that different inference modes (standard streaming vs. sliding window) share the same underlying transformer logic while specializing their temporal handling.

*   **GCTStream**: The primary class for frame-by-frame streaming with a persistent KV cache. It supports a two-phase inference: scaling frames for global context followed by causal streaming [demo.py:107-120]().
*   **GCTStreamWindow**: A specialized variant for extremely long sequences that uses a sliding window approach to manage memory [demo.py:104-106]().

For details, see [GCT Model Hierarchy](#2.1).

Sources: [demo.py:102-120](), [lingbot_map/models/gct_stream.py:110-120]()

---

### Aggregator: Feature Extraction and Cross-Frame Attention
The `Aggregator` serves as the entry point for image data. It converts raw pixels into patch embeddings and manages the "Special Tokens" that act as anchors for geometric reasoning.

| Component | Responsibility |
| :--- | :--- |
| **DINOv2 Backbone** | Extracts high-level semantic features from image patches. |
| **Special Tokens** | `camera`, `register`, and `scale` tokens that aggregate context across frames. |
| **Frame Blocks** | Process spatial information within a single frame. |
| **Global Blocks** | Aggregate temporal information across the sequence via the KV cache. |

For details, see [Aggregator: Feature Extraction and Cross-Frame Attention](#2.2).

Sources: [lingbot_map/models/gct_stream.py:110-120](), [README.md:29-31]()

---

### Prediction Heads
The features produced by the transformer backbone are passed to three distinct heads to generate the final reconstruction outputs.

**Diagram: Data Flow to Prediction Heads**
```mermaid
graph LR
    subgraph "Transformer Backbone"
        FEAT["Latent Features"]
    end

    subgraph "Prediction Heads"
        FEAT --> DPT["DPTHead"]
        FEAT --> CAM["CameraCausalHead"]
    end

    subgraph "Output Space"
        DPT --> D["Depth Maps"]
        DPT --> P["3D Point Maps"]
        CAM --> PO["Pose Encoding (absT_quaR_FoV)"]
    end

    PO -- "postprocess" --> EXT["Extrinsics (c2w)"]
    PO -- "postprocess" --> INT["Intrinsics"]
```
Sources: [demo.py:164-176](), [lingbot_map/models/gct_stream.py:110-120](), [lingbot_map/utils/pose_enc.py:31-31]()

*   **DPTHead**: Produces dense depth and 3D point maps.
*   **CameraHead / CameraCausalHead**: Performs iterative refinement to predict camera poses in a specialized `absT_quaR_FoV` encoding [demo.py:31-31]().

For details, see [Prediction Heads](#2.3).

Sources: [lingbot_map/models/gct_stream.py:110-120](), [demo.py:164-176]()

---

