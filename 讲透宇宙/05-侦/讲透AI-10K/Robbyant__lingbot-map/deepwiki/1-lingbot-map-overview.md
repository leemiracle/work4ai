<!-- source: DeepWiki mcp.deepwiki.com · repo Robbyant/lingbot-map · page 1 LingBot-Map Overview · fetched 2026-11-19 -->

# LingBot-Map Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE.txt](LICENSE.txt)
- [README.md](README.md)
- [assets/teaser.png](assets/teaser.png)

</details>



LingBot-Map is a feed-forward 3D foundation model designed for high-efficiency **streaming 3D reconstruction**. It unifies coordinate grounding, dense geometric cues, and long-range drift correction into a single streaming framework. By leveraging a **Geometric Context Transformer (GCT)**, the system can process long video sequences (exceeding 10,000 frames) at approximately 20 FPS on standard hardware.

## Key Capabilities

*   **Streaming Inference:** Unlike iterative optimization-based approaches, LingBot-Map uses a feed-forward architecture with paged KV cache attention, enabling real-time processing of live camera feeds or long videos [README.md:27-31]().
*   **Unified Geometric Modeling:** The GCT architecture integrates anchor context, pose-reference windows, and trajectory memory to maintain global consistency while reconstructing local geometry [README.md:29-29]().
*   **Robust Output:** The system generates dense depth maps, 3D point maps, and refined camera poses [lingbot_map/models/gct.py:15-25]().
*   **Efficiency:** Optimized with `FlashInfer` for paged KV cache management, allowing stable inference over extremely long sequences without memory exhaustion [README.md:30-30]().

## Architecture Summary

The system is built around the `GCTBase` model, which orchestrates the transformation of 2D image patches into 3D spatial representations. The architecture follows a modular design:

1.  **Aggregator:** Extracts features using a DINOv2 backbone and manages the causal streaming attention path [lingbot_map/models/aggregator.py:12-20]().
2.  **Transformer Layers:** Implements custom attention mechanisms (Standard SDPA or FlashInfer) and 3D Rotary Position Embeddings (RoPE) [lingbot_map/layers/attention.py:10-30]().
3.  **Prediction Heads:** Decodes transformer outputs into specific geometric products:
    *   `DPTHead`: Dense depth and 3D point maps [lingbot_map/models/head.py:102-110]().
    *   `CameraHead` / `CameraCausalHead`: Iterative camera pose refinement [lingbot_map/models/head.py:12-25]().

### System Data Flow: Image to 3D Point Cloud

The following diagram illustrates how raw image data transitions from "Natural Language Space" (Input/Output concepts) to "Code Entity Space" (specific classes and functions).

**Title: LingBot-Map Data Pipeline**
```mermaid
graph TD
    subgraph "Input Space"
        A["Image/Video Frame"] 
    end

    subgraph "Code Entity Space (lingbot_map)"
        B["load_and_preprocess_images()"] --> C["AggregatorStream"]
        C --> D["GCTStream.forward()"]
        
        subgraph "Transformer Core"
            D --> E["FlashInferKVCacheManager"]
            D --> F["WanRotaryPosEmbed (3D RoPE)"]
        end
        
        D --> G["DPTHead"]
        D --> H["CameraCausalHead"]
    end

    subgraph "Output Space"
        G --> I["PointMap / DepthMap"]
        H --> J["Refined SE3 Pose"]
        I --> K["viser.PointCloudViewer"]
    end

    style B fill:none,stroke-width:2px
    style D fill:none,stroke-width:2px
    style G fill:none,stroke-width:2px
```
Sources: [lingbot_map/utils/load_fn.py:11-25](), [lingbot_map/models/gct.py:85-110](), [lingbot_map/models/aggregator.py:125-140](), [lingbot_map/vis/point_cloud_viewer.py:15-30]()

## Inference Modes

LingBot-Map supports two primary modes of operation depending on sequence length and memory constraints:

| Mode | Class | Best For | Description |
| :--- | :--- | :--- | :--- |
| **Streaming** | `GCTStream` | Real-time / Medium sequences | Processes frames one-by-one, maintaining a growing KV cache [lingbot_map/models/gct.py:85-90](). |
| **Windowed** | `GCTStreamWindow` | Extremely long sequences (>3000 frames) | Uses a sliding window approach to limit the memory footprint of the KV cache [lingbot_map/models/gct.py:255-265](). |

For a detailed breakdown of CLI arguments for these modes, see [Demo Script and CLI Reference](#1.2).

## High-Level Component Interaction

The relationship between the geometric processing logic and the underlying hardware-accelerated layers is shown below:

**Title: Geometric Context Transformer Component Map**
```mermaid
graph LR
    subgraph "Geometry Logic"
        GCT["GCTStream"]
        GEO["geometry.py"]
    end

    subgraph "Layer Implementation"
        ATT["FlashInferAttention"]
        ROPE["RotaryPositionEmbedding2D"]
        KV["FlashInferKVCacheManager"]
    end

    GCT --> ATT
    GCT --> ROPE
    ATT --> KV
    GCT -.-> GEO
```
Sources: [lingbot_map/models/gct.py:35-60](), [lingbot_map/layers/attention.py:205-220](), [lingbot_map/utils/geometry.py:1-50]()

## Licensing

This project is released under the **Apache License 2.0**. However, please note that the repository also contains a `LICENSE.txt` referring to **Creative Commons Attribution-NonCommercial 4.0 International**, which may apply to specific model weights or assets [LICENSE.txt:1-60](), [README.md:185-187]().

---

## Child Pages

*   [Getting Started](#1.1)
    Step-by-step guide for setting up the environment, installing dependencies (CUDA 12.8, FlashInfer, onnxruntime), downloading model weights, and running the demo script for the first time.
*   [Demo Script and CLI Reference](#1.2)
    Detailed reference for `demo.py`: all CLI arguments, inference modes (streaming vs. windowed), KV cache configuration flags, sky masking options, and visualization parameters.

---

