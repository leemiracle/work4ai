<!-- source: DeepWiki mcp.deepwiki.com · repo Robbyant/lingbot-map · page 7 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [demo.py](demo.py)

</details>



This glossary defines the technical terms, architectural components, and domain-specific concepts used in the LingBot-Map codebase. LingBot-Map is a geometric context transformer designed for streaming 3D reconstruction, utilizing a feed-forward architecture to achieve real-time performance on long sequences.

## 1. Core Architectural Concepts

### Geometric Context Transformer (GCT)
The central model architecture that unifies coordinate grounding and dense geometric cues. It is implemented via a base class `GCTBase` and specialized for streaming tasks.
*   **Implementation**: `GCTBase` provides the skeleton for the encoder-decoder structure, while `GCTStream` handles the stateful KV cache logic [lingbot_map/models/gct_base.py:15-45]().

### Aggregator
The feature extraction backbone of the model. It processes input images into patch embeddings and manages the integration of special tokens.
*   **AggregatorStream**: A streaming-specific variant that handles frame-by-frame feature extraction and maintains causal attention constraints [lingbot_map/models/aggregator.py:214-250]().

### KV Cache (Key-Value Cache)
A memory mechanism used to store historical frame features, allowing the model to attend to past observations without recomputing them.
*   **Paged KV Cache**: Managed by `FlashInferKVCacheManager`, this implementation uses memory paging to efficiently handle long sequences [lingbot_map/layers/flashinfer_kv_cache.py:12-40]().
*   **Keyframe Interval**: A configuration flag (`--keyframe_interval`) that determines which frames are stored in the KV cache. Non-keyframes generate predictions but do not occupy permanent cache space [demo.py:120-127]().

### Prediction Heads
Modules that transform the latent representations from the transformer into specific geometric outputs.
*   **DPTHead**: Produces dense depth maps and 3D point maps [lingbot_map/models/head.py:12-45]().
*   **CameraHead / CameraCausalHead**: Iterative refinement modules that predict camera poses (extrinsics) and intrinsics [lingbot_map/models/head.py:210-255]().

## 2. Technical Definitions & Abbreviations

| Term | Definition |
| :--- | :--- |
| **SE3** | Special Euclidean Group in 3D; represents rigid body transformations (rotation + translation). |
| **RoPE** | Rotary Position Embedding. Used for spatial (2D) and temporal (3D) positional encoding [lingbot_map/layers/rope.py:10-50](). |
| **SDPA** | Scaled Dot-Product Attention. The native PyTorch attention implementation used as a fallback when FlashInfer is unavailable [lingbot_map/layers/attention.py:155-180](). |
| **c2w / w2c** | Camera-to-World and World-to-Camera transformation matrices. |
| **FoV** | Field of View. Part of the pose encoding used to derive camera intrinsics [lingbot_map/utils/pose_enc.py:15-30](). |

## 3. Data Flow & System Mapping

The following diagram bridges the Natural Language concepts to the specific code entities responsible for the streaming reconstruction pipeline.

### Inference Data Flow: Image to 3D
Title: Streaming Inference Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Input Video/Images"]
        B["Feature Extraction"]
        C["Temporal Memory"]
        D["Geometric Prediction"]
    end

    subgraph "Code Entity Space"
        A --> E["load_and_preprocess_images"]
        E --> F["AggregatorStream.forward"]
        F --> G["FlashInferKVCacheManager"]
        G --> H["GCTStream.inference_streaming"]
        H --> I["DPTHead (Depth/Points)"]
        H --> J["CameraCausalHead (Pose)"]
    end

    style A stroke-dasharray: 5 5
    style B stroke-dasharray: 5 5
    style C stroke-dasharray: 5 5
    style D stroke-dasharray: 5 5
```
**Sources**: [demo.py:87-95](), [lingbot_map/models/gct_stream.py:110-150](), [lingbot_map/models/aggregator.py:250-280]().

### Geometric Space Mapping
This diagram illustrates how coordinate systems are handled between the model outputs and the visualization engine.

Title: Coordinate System and Pose Mapping
```mermaid
graph LR
    subgraph "Model Outputs"
        P["pose_enc (absT_quaR_FoV)"]
        D["depth_map"]
    end

    subgraph "Geometry Utilities"
        P --> F1["pose_encoding_to_extri_intri"]
        F1 --> F2["closed_form_inverse_se3_general"]
        D --> F3["unproject_depth_map_to_point_map"]
    end

    subgraph "Visualization (Viser)"
        F2 --> V["PointCloudViewer"]
        F3 --> V
    end
```
**Sources**: [lingbot_map/utils/pose_enc.py:12-45](), [lingbot_map/utils/geometry.py:102-130](), [demo.py:164-190]().

## 4. Domain Concepts

### Pose Encoding (`absT_quaR_FoV`)
A compact representation of camera parameters used by the `CameraHead`. It consists of:
1.  **Absolute Translation (absT)**: 3D position in world space.
2.  **Quaternion Rotation (quaR)**: 4-element unit quaternion for orientation.
3.  **Field of View (FoV)**: Used to reconstruct the intrinsic matrix $K$.
*   **Implementation**: `pose_encoding_to_extri_intri` [lingbot_map/utils/pose_enc.py:85-110]().

### Sky Masking
A post-processing step that uses an ONNX-based segmentation model (`skyseg.onnx`) to identify sky pixels. These pixels are assigned zero confidence to prevent them from appearing in the 3D point cloud reconstruction.
*   **Implementation**: `run_skyseg` in `lingbot_map/vis/sky_segmentation.py` [lingbot_map/vis/sky_segmentation.py:45-70]().

### Windowed Inference
An inference mode (`--mode windowed`) designed for extremely long sequences (e.g., >3000 frames). It limits the active KV cache to a fixed `window_size`, preventing memory exhaustion while maintaining local geometric consistency.
*   **Implementation**: `GCTStreamWindow` class [lingbot_map/models/gct_stream_window.py:10-40]().

## 5. Summary Table of Key Classes

| Class | File Path | Responsibility |
| :--- | :--- | :--- |
| `GCTStream` | `lingbot_map/models/gct_stream.py` | Main entry point for streaming inference logic. |
| `AggregatorStream` | `lingbot_map/models/aggregator.py` | Handles patch embeddings and causal token mixing. |
| `FlashInferKVCacheManager` | `lingbot_map/layers/flashinfer_kv_cache.py` | Low-level GPU memory management for transformer keys/values. |
| `DPTHead` | `lingbot_map/models/head.py` | Dense prediction head for depth and point maps. |
| `PointCloudViewer` | `lingbot_map/vis/point_cloud_viewer.py` | Interactive Viser-based 3D visualization. |

**Sources**: [lingbot_map/models/gct_stream.py:15-30](), [lingbot_map/models/aggregator.py:214-220](), [lingbot_map/layers/flashinfer_kv_cache.py:12-15](), [lingbot_map/models/head.py:12-20](), [lingbot_map/vis/point_cloud_viewer.py:35-50]().