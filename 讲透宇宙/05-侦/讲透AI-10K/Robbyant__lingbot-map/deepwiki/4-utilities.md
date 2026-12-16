<!-- source: DeepWiki mcp.deepwiki.com · repo Robbyant/lingbot-map · page 4 Utilities · fetched 2026-11-19 -->

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo.py](demo.py)

</details>



The `lingbot_map/utils/` directory provides the mathematical and data-processing foundation for the LingBot-Map system. These utilities handle the transformation between raw image data and the geometric representations required by the GCT (Geometric Context Transformer). This includes SE(3) transformations, camera coordinate conversions, specialized pose encodings for neural network regression, and image preprocessing pipelines optimized for Vision Transformer (ViT) architectures.

## Geometry and SE3 Math
The geometry module is responsible for spatial transformations and the projection of depth maps into 3D space. It strictly follows the **OpenCV camera coordinate convention** (X-right, Y-down, Z-forward).

Key functionalities include:
*   **SE(3) Inversion**: High-performance closed-form inversion for $4 \times 4$ transformation matrices.
*   **Point Cloud Generation**: Functions to unproject 2D depth maps into 3D point maps using camera intrinsics.
*   **Coordinate Mapping**: Converting between world coordinates and local camera frames.

For details on coordinate conventions and mathematical implementations, see [Geometry and SE3 Math](#4.1).

**Sources:** [lingbot_map/utils/geometry.py:1-50](), [demo.py:32-32]()

## Pose Encoding
To facilitate stable neural network training, LingBot-Map uses a specialized `absT_quaR_FoV` encoding format rather than raw $4 \times 4$ matrices. This format represents camera states as a combination of absolute translation, quaternion rotation, and Field of View (FoV).

The `pose_enc.py` module provides bidirectional conversion between these encodings and standard extrinsic/intrinsic matrices. It relies on `rotation.py` for robust quaternion math, including Slerp interpolation and conversion to rotation matrices.

For details on the encoding format and pose refinement, see [Pose Encoding](#4.2).

**Sources:** [lingbot_map/utils/pose_enc.py:1-40](), [demo.py:31-31](), [demo.py:166-167]()

## Image Loading and Preprocessing
The loading utilities ensure that input images or video frames are correctly formatted for the GCT model. Because the backbone uses a Vision Transformer, inputs must adhere to specific `patch_size` (typically 14) and `image_size` (typically 518) constraints.

The system supports two primary preprocessing modes:
1.  **Canonical Crop**: Resizes and crops images to the target dimensions while maintaining aspect ratio where possible.
2.  **Center-Pad**: Pads images to a square aspect ratio to avoid distortion of geometric features.

For details on video frame extraction and ViT compatibility, see [Image Loading and Preprocessing](#4.3).

**Sources:** [lingbot_map/utils/load_fn.py:1-60](), [demo.py:33-33](), [demo.py:40-95]()

## Utility System Overview

The following diagram illustrates how utility modules bridge the gap between raw input data and the core model entities.

### Utility Bridge: Data to Code Entities
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Raw Video/Images"]
        Space["3D World Space"]
        Pose["Camera Pose"]
    end

    subgraph "Code Entity Space (lingbot_map/utils/)"
        Load["load_and_preprocess_images"]
        Geom["depth_to_world_coords_points"]
        Enc["pose_encoding_to_extri_intri"]
        Inv["closed_form_inverse_se3_general"]
    end

    Input --> Load
    Load -->|"Tensor [B, C, H, W]"| GCT["GCTStream Model"]
    GCT -->|"pose_enc"| Enc
    Enc -->|"extrinsic (w2c)"| Inv
    Inv -->|"extrinsic (c2w)"| Space
    GCT -->|"depth_map"| Geom
    Geom -->|"world_points"| Space
```
**Sources:** [demo.py:87-95](), [demo.py:166-173](), [lingbot_map/utils/geometry.py:10-30]()

### Transformation Pipeline
The utilities facilitate a specific data flow from raw predictions to visualizable 3D scenes.

| Utility Function | Input | Output | Purpose |
| :--- | :--- | :--- | :--- |
| `load_and_preprocess_images` | Image Paths | `torch.Tensor` | ViT-compatible normalization and cropping. |
| `pose_encoding_to_extri_intri` | `pose_enc` Tensor | `extrinsic`, `intrinsic` | Decodes model outputs into geometric matrices. |
| `closed_form_inverse_se3_general` | $4 \times 4$ Matrix | $4 \times 4$ Matrix | Converts World-to-Camera (w2c) to Camera-to-World (c2w). |
| `unproject_depth_map_to_point_map` | Depth + Intrinsics | 3D Point Map | Converts 2D depth predictions into 3D coordinates. |

**Sources:** [demo.py:164-190](), [lingbot_map/utils/pose_enc.py:10-25](), [lingbot_map/utils/geometry.py:32-45]()

### Coordinate Convention and Flow
```mermaid
graph LR
    subgraph "Camera Coordinate System (OpenCV)"
        Z["Z+ (Forward)"]
        X["X+ (Right)"]
        Y["Y+ (Down)"]
    end

    subgraph "Utility Operations"
        direction TB
        F1["pose_encoding_to_extri_intri"]
        F2["closed_form_inverse_se3_general"]
        F3["depth_to_world_coords_points"]
    end

    F1 -->|"Provides w2c"| F2
    F2 -->|"Provides c2w"| F3
    F3 -->|"Uses OpenCV Convention"| Z
    F3 -->|"Uses OpenCV Convention"| X
    F3 -->|"Uses OpenCV Convention"| Y
```
**Sources:** [lingbot_map/utils/geometry.py:5-20](), [demo.py:168-175]()

---

