# Page: LingBot-Map Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This page provides a technical guide for setting up the **LingBot-Map** environment, installing necessary high-performance dependencies, and executing the initial streaming 3D reconstruction demo. LingBot-Map is a feed-forward 3D foundation model designed for efficient streaming reconstruction [README.md:25-31]().

## Environment Setup

LingBot-Map requires a Python 3.10 environment and is optimized for NVIDIA GPUs with CUDA 12.8 support [README.md:42-50]().

### 1. Conda Environment
Initialize a clean environment to manage dependencies:
```bash
conda create -n lingbot-map python=3.10 -y
conda activate lingbot-map
```
Sources: [README.md:41-44]()

### 2. PyTorch Installation
The system is tested with PyTorch 2.9.1 and CUDA 12.8.
```bash
pip install torch==2.9.1 torchvision==0.24.1 --index-url https://download.pytorch.org/whl/cu128
```
Sources: [README.md:46-50]()

### 3. Core Package Installation
Install the `lingbot-map` package in editable mode:
```bash
pip install -e .
```
Sources: [README.md:54-58]()

## Dependency Management

LingBot-Map utilizes specialized libraries for memory-efficient attention and optional visualization.

### FlashInfer (Recommended)
FlashInfer is critical for high-efficiency streaming. It provides a paged KV cache mechanism that allows the model to handle long sequences (up to 10,000+ frames) by managing memory dynamically [README.md:29-31, 60-69]().

```bash
# For CUDA 12.8 + PyTorch 2.9
pip install flashinfer-python -i https://flashinfer.ai/whl/cu128/torch2.9/
```

If FlashInfer is unavailable, the system provides a fallback to PyTorch's native Scaled Dot Product Attention (SDPA) via the `--use_sdpa` flag [README.md:70, 178-183]().

### Visualization and Sky Masking
For interactive 3D viewing and outdoor scene cleaning:
```bash
# Viser-based 3D viewer
pip install -e ".[vis]"

# ONNX Runtime for sky segmentation
pip install onnxruntime-gpu
```
Sources: [README.md:72-77, 142-149]()

## Model Weights

The model requires two primary artifacts: the base checkpoint and the optional sky segmentation model.

| Component | Source | File Name |
| :--- | :--- | :--- |
| **GCT Base Model** | [HuggingFace](https://huggingface.co/robbyant/lingbot-map) | `checkpoint.pt` |
| **Sky Segmentation** | [HuggingFace (Auto-download)](https://huggingface.co/JianyuanWang/skyseg/) | `skyseg.onnx` |

Sources: [README.md:78-83, 151-151]()

## Running the Demo

The `demo.py` script serves as the entry point for inference. It initializes the `GCTStream` or `GCTStreamWindow` models and launches a `viser` server for real-time visualization [README.md:84-86, 129-135]().

### Basic Execution Flow
The following diagram illustrates how the `demo.py` script bridges natural language commands to the underlying code entities.

**System Entry and Data Flow**
```mermaid
graph TD
    User["User CLI Command"] -- "--image_folder" --> Demo["demo.py"]
    Demo -- "Initialize" --> GCT["GCTStream (GCTBase)"]
    Demo -- "Load Images" --> LoadFn["load_and_preprocess_images"]
    GCT -- "KV Cache" --> FI["FlashInferKVCacheManager"]
    GCT -- "3D Points" --> Viser["PointCloudViewer (viser)"]
    
    subgraph "Core Entities"
        GCT
        FI
    end
    
    subgraph "Utilities"
        LoadFn
        Viser
    end
```
Sources: [README.md:92-104](), [README.md:129-135]()

### Example Commands

**1. Standard Streaming (Church Scene):**
```bash
python demo.py --model_path /path/to/checkpoint.pt \
    --image_folder example/church --mask_sky
```

**2. Windowed Inference (For very long sequences >3000 frames):**
Uses `GCTStreamWindow` to maintain a sliding window of context, preventing memory overflow on consumer hardware [README.md:129-135]().
```bash
python demo.py --model_path /path/to/checkpoint.pt \
    --video_path video.mp4 --mode windowed --window_size 64
```

### Keyframe Management
To optimize the KV cache, use the `--keyframe_interval` flag. This instructs the `AggregatorStream` to only append every $N$-th frame to the `FlashInferKVCacheManager`, while still generating depth/pose predictions for every frame [README.md:120-128]().

**Inference Architecture Logic**
```mermaid
sequenceDiagram
    participant CLI as demo.py
    participant Model as GCTStream
    participant Cache as FlashInferKVCacheManager
    participant Head as DPTHead
    
    CLI->>Model: inference_streaming(frames)
    Note over Model: Keyframe check (--keyframe_interval)
    Model->>Cache: plan_decode / plan_prefill
    Model->>Cache: append_frame (if keyframe)
    Model->>Head: forward(features)
    Head-->>CLI: return point_map, confidence
```
Sources: [README.md:120-128](), [README.md:29-31]()

## Technical Requirements Summary

| Requirement | Specification |
| :--- | :--- |
| **GPU** | NVIDIA (8GB+ VRAM recommended) |
| **CUDA** | 12.8 |
| **Python** | 3.10 |
| **Resolution** | 518 × 378 (Native) |
| **Performance** | ~20 FPS |

Sources: [README.md:25-31, 42-50]()

---

# Page: Demo Script and CLI Reference

# Demo Script and CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo.py](demo.py)

</details>



The `demo.py` script is the primary entry point for running the LingBot-Map model on custom data. It provides a high-level interface for streaming 3D reconstruction from either image sequences or video files, integrating the GCT model with real-time visualization and post-processing utilities.

## Purpose and Scope

The demo script serves three main functions:
1.  **Data Ingestion**: Handling frame extraction from videos or loading sorted image sequences from directories [demo.py:40-95]().
2.  **Inference Orchestration**: Initializing the `GCTStream` or `GCTStreamWindow` models and managing the streaming inference loop [demo.py:102-133]().
3.  **Visualization and Export**: Launching an interactive `viser` server for real-time point cloud inspection and providing options for sky masking and GLB export [demo.py:193-245]().

## CLI Arguments Reference

The script uses `argparse` to configure the reconstruction pipeline.

### Input/Output Configuration
| Argument | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--model_path` | `str` | None | Path to the `.pt` checkpoint file [demo.py:255](). |
| `--image_folder` | `str` | None | Path to a directory containing image frames [demo.py:257](). |
| `--video_path` | `str` | None | Path to a video file for frame extraction [demo.py:259](). |
| `--fps` | `int` | `10` | Sampling rate when extracting frames from video [demo.py:261](). |
| `--output_dir` | `str` | `"output"` | Directory to save exported GLB or visualization results [demo.py:263](). |

### Model and Inference Settings
| Argument | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--mode` | `str` | `"streaming"` | Inference mode: `streaming` (full history) or `windowed` [demo.py:265](). |
| `--window_size` | `int` | `64` | Context window size for `windowed` mode [demo.py:267](). |
| `--keyframe_interval` | `int` | `1` | Interval for KV cache updates; `1` caches every frame [demo.py:269](). |
| `--use_sdpa` | `flag` | `False` | Force PyTorch SDPA instead of FlashInfer [demo.py:273](). |
| `--image_size` | `int` | `518` | Input image resolution (must be multiple of patch size) [demo.py:275](). |
| `--kv_cache_scale_frames` | `int` | `1` | Number of initial frames used for global scale grounding [demo.py:279](). |

### Visualization Parameters
| Argument | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--port` | `int` | `8080` | Port for the `viser` web interface [demo.py:285](). |
| `--conf_threshold` | `float` | `1.5` | Depth/Point confidence threshold for filtering [demo.py:287](). |
| `--point_size` | `float` | `0.00001` | Size of points in the 3D viewer [demo.py:289](). |
| `--downsample_factor`| `int` | `10` | Spatial downsampling for viewer performance [demo.py:291](). |
| `--mask_sky` | `flag` | `False` | Enable ONNX-based sky segmentation filtering [demo.py:293](). |

Sources: [demo.py:254-300](), [README.md:171-177]()

## Inference Modes and Data Flow

The script supports two distinct inference strategies via the `--mode` flag.

### Streaming Mode (`streaming`)
In this mode, the script uses `GCTStream`. The KV cache grows as the sequence progresses. To maintain memory efficiency over long sequences, the `--keyframe_interval` parameter controls which frames are appended to the permanent KV cache. Non-keyframes are processed to generate 3D outputs but their features are evicted from the cache immediately after the forward pass [demo.py:121-127]().

### Windowed Mode (`windowed`)
For extremely long sequences (>3000 frames), `GCTStreamWindow` is utilized. It maintains a sliding window of the most recent frames in the KV cache, preventing $O(N^2)$ complexity relative to sequence length [demo.py:104-107]().

### Data Flow Diagram: CLI to Model
This diagram maps the CLI input to the specific code entities responsible for processing.

"Data Flow: CLI to Model Entities"
```mermaid
graph TD
    subgraph "CLI Entry"
        A["demo.py --mode"] --> B{"Mode Check"}
    end

    subgraph "Model Instantiation"
        B -- "streaming" --> C["GCTStream (lingbot_map/models/gct_stream.py)"]
        B -- "windowed" --> D["GCTStreamWindow (lingbot_map/models/gct_stream_window.py)"]
    end

    subgraph "Inference Loop"
        C --> E["inference_streaming()"]
        D --> E
        E --> F["AggregatorStream (lingbot_map/models/aggregator.py)"]
        F --> G["FlashInferKVCacheManager (lingbot_map/layers/attention.py)"]
    end

    subgraph "Outputs"
        G --> H["DPTHead (lingbot_map/models/prediction_heads.py)"]
        G --> I["CameraCausalHead (lingbot_map/models/prediction_heads.py)"]
    end
```
Sources: [demo.py:102-133](), [lingbot_map/models/gct_stream.py:10-20](), [lingbot_map/models/gct_stream_window.py:10-20]()

## KV Cache Configuration

The script exposes advanced flags to control the `FlashInferKVCacheManager`.

1.  **Scale Frames**: The `--kv_cache_scale_frames` argument (default: 1) determines how many frames at the start of the sequence are used to establish the global coordinate system and scale. These frames are typically kept in the cache permanently [demo.py:116](), [lingbot_map/models/gct_stream.py:136-140]().
2.  **Special Tokens**: The `kv_cache_cross_frame_special` flag is hardcoded to `True` in the demo, ensuring that camera and register tokens are preserved across frames for temporal consistency [demo.py:117]().
3.  **SDPA Fallback**: If FlashInfer is unavailable or `--use_sdpa` is passed, the model switches from paged KV cache to a standard dictionary-based cache managed by `SDPAAttention` [demo.py:119](), [README.md:178-183]().

Sources: [demo.py:109-120](), [lingbot_map/layers/attention.py:25-50]()

## Sky Masking and Visualization

### Sky Masking Implementation
When `--mask_sky` is enabled, the script invokes `run_skyseg` from `lingbot_map.vis.sky_segmentation`. This uses an ONNX model to generate masks which are then applied to the predicted point maps to zero out points corresponding to the sky [demo.py:228-231]().

**Caching Logic:**
- Masks are saved to `<image_folder>_sky_masks/` by default [README.md:160]().
- Subsequent runs detect existing masks to skip the ONNX inference pass [README.md:165]().

### Interactive Viewer (`viser`)
The `PointCloudViewer` class is initialized with parameters like `--conf_threshold` and `--downsample_factor`. It consumes the `predictions` dictionary and `images` tensor to render the 3D scene [demo.py:240-245]().

"Visualization Entity Mapping"
```mermaid
graph LR
    subgraph "Prediction Output"
        P1["predictions['world_points']"]
        P2["predictions['depth_conf']"]
        P3["predictions['extrinsic']"]
    end

    subgraph "Visualization Logic"
        V1["PointCloudViewer (lingbot_map/vis/point_cloud_viewer.py)"]
        S1["run_skyseg (lingbot_map/vis/sky_segmentation.py)"]
    end

    P1 --> S1
    S1 -- "Masked Points" --> V1
    P2 -- "Filtering" --> V1
    P3 -- "Frustum Rendering" --> V1
```
Sources: [demo.py:215-245](), [lingbot_map/vis/sky_segmentation.py:10-30](), [lingbot_map/vis/point_cloud_viewer.py:15-50]()

## Implementation Details: `load_images`

The `load_images` function in `demo.py` handles the preprocessing pipeline before data reaches the model.

1.  **Video Handling**: Uses `cv2.VideoCapture` and samples frames based on the ratio of source FPS to requested `--fps` [demo.py:52-55]().
2.  **Canonical Crop**: Calls `load_and_preprocess_images` with `mode="crop"`, which resizes and crops images to the dimensions specified by `--image_size` while ensuring compatibility with the ViT `patch_size` [demo.py:87-94]().
3.  **Batching**: Although the model supports batching, the demo script processes a single sequence (batch size 1) and uses `_squeeze_single_batch` to simplify post-processing [demo.py:154-162]().

Sources: [demo.py:40-95](), [lingbot_map/utils/load_fn.py:10-40]()

---

# Page: Core Architecture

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

# Page: GCT Model Hierarchy

# GCT Model Hierarchy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo.py](demo.py)

</details>



The GCT (Geometric Context Transformer) model hierarchy defines the structural framework for streaming 3D reconstruction. It is built upon an abstract base class that enforces a common interface for feature extraction and prediction, while specialized subclasses handle different inference memory patterns (full streaming vs. sliding window).

## Architecture Overview

The hierarchy is rooted in `GCTBase`, which orchestrates the interaction between a ViT-based backbone (Aggregator) and task-specific prediction heads. The system is designed to process image sequences by maintaining a Key-Value (KV) cache of past geometric context, allowing for real-time drift correction and coordinate grounding.

### Class Relationship Diagram

This diagram illustrates how the core classes in the `lingbot_map.models` namespace relate to the functional components of the system.

| Entity | Code Identifier | Role |
| :--- | :--- | :--- |
| **Abstract Base** | `GCTBase` | Defines the `forward` contract and shared modules. |
| **Streaming Implementation** | `GCTStream` | Implements two-phase streaming (Scale + Frame). |
| **Windowed Implementation** | `GCTStreamWindow` | Extends streaming with a sliding window KV cache. |
| **Feature Backbone** | `AggregatorStream` | Handles DINOv2 patch embedding and causal attention. |
| **Prediction Heads** | `DPTHead`, `CameraCausalHead` | Decodes features into depth, points, and poses. |

**Model Hierarchy and Component Wiring**
```mermaid
graph TD
    subgraph "Base Definitions"
        A["GCTBase [lingbot_map/models/gct_base.py]"]
    end

    subgraph "Concrete Implementations"
        B["GCTStream [lingbot_map/models/gct_stream.py]"]
        C["GCTStreamWindow [lingbot_map/models/gct_stream_window.py]"]
    end

    subgraph "Sub-Modules"
        D["AggregatorStream [lingbot_map/models/aggregator.py]"]
        E["DPTHead [lingbot_map/models/head_dpt.py]"]
        F["CameraCausalHead [lingbot_map/models/head_camera.py]"]
    end

    A -- "Inherited by" --> B
    B -- "Inherited by" --> C
    
    A -- "Contains" --> D
    A -- "Contains" --> E
    A -- "Contains" --> F

    style A stroke-dasharray: 5 5
```
Sources: [lingbot_map/models/gct_base.py:15-30](), [lingbot_map/models/gct_stream.py:12-25](), [lingbot_map/models/gct_stream_window.py:8-15]()

---

## GCTBase: The Abstract Foundation

`GCTBase` serves as the architectural blueprint. It initializes the shared components used across all variants, including the DINOv2-based aggregator and the iterative pose refinement heads.

### Constructor Parameters
The base class configures the transformer dimensions and geometric constraints:
* `img_size` / `patch_size`: Defines the input resolution and ViT patch granularity [lingbot_map/models/gct_base.py:23-24]().
* `embed_dim`: The internal hidden dimension (typically 1024 for ViT-L) [lingbot_map/models/gct_base.py:27]().
* `kv_cache_sliding_window`: Controls the maximum history length preserved in memory [lingbot_map/models/gct_base.py:44]().

### Abstract Methods and Contract
Any subclass must implement the following logic to satisfy the `GCTBase` contract:
1. **`inference_streaming`**: The primary entry point for processing sequences frame-by-frame [lingbot_map/models/gct_base.py:118-120]().
2. **Prediction Head Wiring**: The base class automatically routes the output of the `AggregatorStream` into the `DPTHead` (for 3D point maps) and the `CameraCausalHead` (for SE3 camera poses) [lingbot_map/models/gct_base.py:85-110]().

Sources: [lingbot_map/models/gct_base.py:18-125]()

---

## Concrete Subclasses

The hierarchy branches into two main operational modes depending on the sequence length and memory requirements.

### GCTStream: Standard Streaming
`GCTStream` implements the standard streaming logic. It divides inference into two distinct phases:
* **Scale Phase**: Processes initial "scale frames" to establish the global coordinate system and scene scale [lingbot_map/models/gct_stream.py:70-85]().
* **Streaming Phase**: Appends new frames to the KV cache and predicts geometry relative to the accumulated history [lingbot_map/models/gct_stream.py:90-115]().

For details, see [GCTStream: Streaming Inference](#2.1.1).

### GCTStreamWindow: Memory-Efficient Windowing
`GCTStreamWindow` is designed for extremely long sequences (e.g., >3000 frames). It utilizes a sliding window mechanism to evict the oldest frames from the KV cache, preventing linear memory growth while maintaining local geometric consistency.

**Data Flow: Image to 3D Prediction**
```mermaid
sequenceDiagram
    participant I as "Input Images [Tensor]"
    participant A as "AggregatorStream"
    participant K as "FlashInferKVCacheManager"
    participant H as "Prediction Heads"

    I->>A: "Forward(images)"
    A->>K: "append_frame(tokens)"
    K-->>A: "compute_attention(context)"
    A->>H: "Latent Features"
    H->>I: "Depth + Pose + Points"
```
Sources: [lingbot_map/models/gct_stream.py:65-120](), [demo.py:102-133]()

---

## Forward Pass Contract

The `forward` method in the hierarchy is generally used for training or batch processing, while `inference_streaming` is used for deployment. The contract ensures that:
1. **Coordinate Grounding**: The first frame (or scale frames) defines the origin.
2. **Causal Masking**: Information only flows from past frames to the current frame to maintain the streaming property [lingbot_map/models/aggregator.py:145-160]().
3. **KV Cache Lifecycle**: Subclasses are responsible for calling `clean_kv_cache()` to reset the model state between different sequences [lingbot_map/models/gct_stream.py:45-55]().

Sources: [lingbot_map/models/gct_base.py:115-125](), [lingbot_map/models/gct_stream.py:40-60]()

---

# Page: GCTStream: Streaming Inference

# GCTStream: Streaming Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo.py](demo.py)

</details>



This page provides a deep dive into `GCTStream`, the core engine for streaming 3D reconstruction in LingBot-Map. It covers the two-phase inference logic, KV cache management, and the windowed variant for long-sequence processing.

## Overview

The `GCTStream` class implements a causal, frame-by-frame inference mechanism. Unlike traditional global reconstruction models that require the entire sequence at once, `GCTStream` processes video as a continuous stream, maintaining a persistent memory of past frames through a Key-Value (KV) cache. This allows for real-time or near-real-time reconstruction of arbitrary length sequences, bounded by the cache capacity.

Sources: [lingbot_map/models/gct_stream.py:12-14](), [demo.py:4-10]()

---

## Two-Phase Inference: `inference_streaming`

The primary entry point for streaming is the `inference_streaming` method. It operates in two distinct phases: **Scale Frames** and **Streaming Frames**.

### 1. Scale Frames Phase
The model first processes a small set of "scale frames" (typically 3 frames). These frames are used to establish the initial metric scale and coordinate system for the scene.
- **KV Cache Lifecycle**: The KV cache is initialized or reset. The features for these frames are computed and stored as the "global context" that subsequent frames attend to.
- **Implementation**: The method `inference_streaming` identifies if `is_scale_frame` is true for the input batch [lingbot_map/models/gct_stream.py:124-126]().

### 2. Streaming Phase
After the scale frames, the model processes subsequent frames one by one.
- **Causal Attention**: Each new frame attends to the scale frames and a sliding window of previous frames stored in the KV cache.
- **Incremental Updates**: Only the current frame's features are computed. The prediction heads use the updated aggregator state to produce depth, point maps, and camera poses.

### Data Flow Diagram
The following diagram illustrates the flow from image input through the two-phase inference to the final 3D outputs.

**GCTStream Inference Data Flow**
```mermaid
graph TD
    subgraph "Input Space"
        IMG["images (B, T, C, H, W)"]
    end

    subgraph "GCTStream::inference_streaming"
        PH1["Phase 1: Scale Frames"]
        PH2["Phase 2: Frame-by-Frame"]
        KVC["FlashInferKVCacheManager"]
    end

    subgraph "Code Entities"
        AGG["AggregatorStream"]
        DPT["DPTHead"]
        CAM["CameraCausalHead"]
    end

    IMG --> PH1
    IMG --> PH2
    PH1 -->|clean_kv_cache| KVC
    PH2 -->|append_frame| KVC
    
    PH1 & PH2 --> AGG
    AGG -->|features| DPT
    AGG -->|features| CAM
    
    DPT -->|depth/world_points| OUT["Predictions"]
    CAM -->|pose_enc| OUT
```
Sources: [lingbot_map/models/gct_stream.py:102-186](), [lingbot_map/models/aggregator.py:193-210]()

---

## KV Cache Lifecycle and Keyframe Mode

The efficiency of `GCTStream` relies on how it manages the KV cache within the `AggregatorStream`.

### Clean and Skip-Append
- **Clean**: Before starting a new sequence or processing scale frames, `clean_kv_cache()` is called to wipe previous sequence data from the `FlashInferKVCacheManager` [lingbot_map/models/gct_stream.py:125-127]().
- **Skip-Append**: In `keyframe_mode`, not every frame's KV pairs are stored. If `is_keyframe` is `False`, the model performs a forward pass to generate predictions but does not commit the keys and values to the permanent cache [lingbot_map/models/gct_stream.py:136-138](). This allows for high-frequency pose estimation while maintaining a sparse, efficient memory of the scene.

### Keyframe Interval
The `keyframe_interval` parameter (defaulting to 1 in many configurations) determines the frequency of cache updates. In `demo.py`, this is controlled by the `--keyframe_interval` flag [demo.py:8-10]().

| Method | Role | File Reference |
| :--- | :--- | :--- |
| `clean_kv_cache` | Resets the `FlashInfer` paged KV cache. | [lingbot_map/models/gct_stream.py:125]() |
| `inference_streaming` | Coordinates the two-phase forward pass. | [lingbot_map/models/gct_stream.py:102]() |
| `AggregatorStream.forward` | Handles patch embedding and causal attention. | [lingbot_map/models/aggregator.py:236]() |

Sources: [lingbot_map/models/gct_stream.py:102-186](), [lingbot_map/models/aggregator.py:236-300]()

---

## GCTStreamWindow: Windowed Inference

For extremely long sequences (e.g., >500 frames) where a single persistent KV cache might exceed GPU memory or lead to drift, the `GCTStreamWindow` variant is used.

### Implementation Differences
`GCTStreamWindow` (defined in `lingbot_map/models/gct_stream_window.py`) inherits from the same base logic but processes the sequence in overlapping windows.
- **Window Size**: Controlled by `window_size` (e.g., 64 frames).
- **Overlapping Strategy**: It processes a chunk of frames, then shifts the window. This provides a balance between local consistency and global memory constraints [demo.py:12-14]().
- **Usage**: Invoked in `demo.py` when `--mode windowed` is specified [demo.py:104-107]().

**Entity Association: Windowed vs Streaming**
```mermaid
graph LR
    subgraph "CLI Selection (demo.py)"
        MODE{"--mode"}
        S_MODE["streaming"]
        W_MODE["windowed"]
    end

    subgraph "Model Classes"
        GCTS["GCTStream (gct_stream.py)"]
        GCTW["GCTStreamWindow (gct_stream_window.py)"]
    end

    MODE -->|default| S_MODE
    MODE --> W_MODE
    
    S_MODE --> GCTS
    W_MODE --> GCTW
    
    GCTS -->|inherits| GCTB["GCTBase"]
    GCTW -->|inherits| GCTB
```
Sources: [demo.py:104-107](), [lingbot_map/models/gct_stream.py:12-20](), [lingbot_map/models/gct_stream_window.py:1-20]()

---

## Implementation Details

### Constructor Parameters
The `GCTStream` constructor configures the underlying transformer architecture and KV cache behavior:
- `kv_cache_sliding_window`: The number of previous frames to keep in the "local" attention window [lingbot_map/models/gct_stream.py:44]().
- `kv_cache_scale_frames`: The number of frames designated as "scale frames" [lingbot_map/models/gct_stream.py:45]().
- `use_sdpa`: A boolean to fallback to PyTorch's `scaled_dot_product_attention` if `FlashInfer` is unavailable [lingbot_map/models/gct_stream.py:48]().

### Forward Pass Logic
Inside `inference_streaming`, the input tensor `images` of shape `(B, T, C, H, W)` is processed. If `T > 1` and it is not the scale-frame phase, the model loops through the frames, calling the aggregator for each one [lingbot_map/models/gct_stream.py:143-158]().

Sources: [lingbot_map/models/gct_stream.py:22-55](), [lingbot_map/models/gct_stream.py:102-186]()

---

# Page: Aggregator: Feature Extraction and Cross-Frame Attention

# Aggregator: Feature Extraction and Cross-Frame Attention

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo.py](demo.py)

</details>



The Aggregator is the primary feature extraction and spatial-temporal processing engine of the LingBot-Map architecture. It is responsible for transforming raw input images into structured latent representations, managing special tokens (camera, scale, and register tokens), and executing cross-frame attention mechanisms that enable streaming 3D reconstruction.

### Purpose and Scope
The Aggregator subsystem handles:
1.  **ViT-based Patch Embedding**: Converting input images into a grid of visual tokens using a DINOv2-style backbone.
2.  **Special Token Management**: Maintaining learned tokens for camera parameters, scene scale, and register "sink" tokens.
3.  **Hierarchical Attention**: Processing tokens through a sequence of "Frame Blocks" (intra-frame spatial attention) and "Global Blocks" (cross-frame temporal attention).
4.  **Streaming Data Flow**: Supporting causal attention masks and KV cache management to allow O(1) time-complexity inference per new frame.

---

## Aggregator Class Hierarchy

The system utilizes an abstract base class `AggregatorBase` to define the shared architecture, with `AggregatorStream` providing the specific implementation for streaming inference.

### AggregatorBase
Defined in `lingbot_map/models/aggregator.py`, this class serves as the foundation for the feature extractor. It initializes the patch embedding layer, special tokens, and the transformer block stack.

| Component | Code Entity | Description |
| :--- | :--- | :--- |
| **Patch Embedding** | `self.patch_embed` | A `PatchEmbed` layer that splits images into $14 \times 14$ patches [[lingbot_map/models/aggregator.py:35-39]](). |
| **Camera Token** | `self.camera_token` | A learned parameter appended to the patch sequence to represent extrinsic/intrinsic state [[lingbot_map/models/aggregator.py:44-44]](). |
| **Register Tokens** | `self.register_tokens` | Tokens used as "attention sinks" to prevent patch-over-concentration [[lingbot_map/models/aggregator.py:45-45]](). |
| **Scale Token** | `self.scale_token` | A learned token used for global scene scale estimation [[lingbot_map/models/aggregator.py:46-46]](). |

### AggregatorStream
The `AggregatorStream` class extends the base to support streaming operations, specifically managing how tokens are passed to `FlashInfer` or `SDPA` attention mechanisms.

**Key Data Flow: Token Concatenation**
In each forward pass, the Aggregator constructs a composite token sequence for every frame:
`[Camera Token] + [Register Tokens] + [Scale Token] + [Patch Tokens]`
This sequence is then processed through `self.blocks` [[lingbot_map/models/aggregator.py:108-120]]().

### Natural Language to Code Entity Mapping: Aggregator Structure
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Visual Feature Extractor"]
        B["Temporal Context"]
        C["Geometric Anchors"]
    end

    subgraph "Code Entity Space (AggregatorBase)"
        A --> FE["patch_embed: PatchEmbed"]
        B --> GB["global_blocks: ModuleList[Block]"]
        C --> CT["camera_token: Parameter"]
        C --> ST["scale_token: Parameter"]
        C --> RT["register_tokens: Parameter"]
    end

    FE -- "generates" --> PT["Patch Tokens"]
    CT & ST & RT & PT -- "concatenate" --> TS["Token Sequence"]
    TS -- "input to" --> FB["frame_blocks: ModuleList[Block]"]
    FB -- "output to" --> GB
```
Sources: [lingbot_map/models/aggregator.py:23-64](), [lingbot_map/models/aggregator.py:108-120]()

---

## Token Architecture and Special Tokens

The Aggregator uses a specific arrangement of tokens to separate spatial features from geometric metadata.

### 1. Patch Tokens
Images are processed into patches of size `patch_size` (default 14). For an image of $518 \times 378$, this results in $37 \times 27 = 999$ patch tokens [[lingbot_map/models/aggregator.py:35-39]]().

### 2. Special Tokens
*   **Camera Token (`camera_token`)**: The primary interface for the `CameraHead`. It aggregates information from the patches and previous frames to predict the current pose [[lingbot_map/models/aggregator.py:44-44]]().
*   **Register Tokens (`register_tokens`)**: Four tokens (by default) that allow the transformer to "park" attention weights that don't correspond to specific visual features, improving stability [[lingbot_map/models/aggregator.py:45-45]]().
*   **Scale Token (`scale_token`)**: Dedicated to estimating the global translation scale of the trajectory [[lingbot_map/models/aggregator.py:46-46]]().

### Token Indexing and Slicing
The `AggregatorStream` uses internal offsets to extract these tokens after the transformer blocks finish processing:
*   `camera_token`: Index `0`
*   `register_tokens`: Indices `1` to `num_registers`
*   `scale_token`: Index `num_registers + 1`
*   `patch_tokens`: Indices from `num_registers + 2` onwards [[lingbot_map/models/aggregator.py:122-126]]().

---

## Frame Blocks vs. Global Blocks

The transformer architecture is split into two distinct stages to balance computational efficiency with temporal consistency.

### Frame Blocks (`frame_blocks`)
These blocks perform **Intra-frame Attention**. Tokens only attend to other tokens within the *same* frame. This stage is used to refine local spatial features and extract initial geometric cues from the image patches [[lingbot_map/models/aggregator.py:53-56]]().

### Global Blocks (`global_blocks`)
These blocks perform **Cross-frame Attention**. Tokens attend to:
1.  Tokens within the current frame.
2.  Tokens from previous frames stored in the KV cache.

This is where the "Geometric Context" is established, allowing the model to perform drift correction and maintain a consistent 3D world state [[lingbot_map/models/aggregator.py:58-61]]().

### Attention Data Flow
```mermaid
graph LR
    subgraph "Input Frame (t)"
        IMG["Raw Image"] --> PE["PatchEmbed"]
        PE --> T_t["Tokens (t)"]
    end

    subgraph "AggregatorStream.forward()"
        T_t --> FB["frame_blocks (Spatial)"]
        FB --> GB["global_blocks (Temporal)"]
        
        subgraph "KV Cache Interaction"
            KVC["KV Cache (t-1)"] -.-> GB
            GB -.-> KVC_new["KV Cache (t)"]
        end
    end

    GB --> P_out["Patch Features"]
    GB --> C_out["Camera Token"]
    GB --> S_out["Scale Token"]
```
Sources: [lingbot_map/models/aggregator.py:115-120](), [lingbot_map/models/aggregator.py:122-126]()

---

## Causal Streaming Attention Path

In streaming mode (`AggregatorStream`), the attention mechanism must be strictly causal to ensure that frame $N$ only attends to frames $0 \dots N$.

### Implementation Details
1.  **Positional Embedding**: 2D RoPE (Rotary Positional Embedding) is applied to patch tokens to provide spatial context [[lingbot_map/models/aggregator.py:111-112]]().
2.  **KV Cache Lifecycle**: 
    *   During the `global_blocks` execution, the `AggregatorStream` passes a `kv_cache` object to each block [[lingbot_map/models/aggregator.py:118-120]]().
    *   The `kv_cache` (managed by `FlashInferKVCacheManager`) appends the new keys and values for the current frame and retrieves historical context for the attention calculation.
3.  **Special Token Attention**: Special tokens (camera, scale) are often treated differently in the cache to ensure they are always available for cross-frame reasoning, even if patch tokens are evicted from a sliding window [[lingbot_map/models/gct_stream.py:110-117]]().

### Key Functions
| Function | File | Description |
| :--- | :--- | :--- |
| `forward` | `aggregator.py` | Coordinates the embedding, block processing, and token slicing [[lingbot_map/models/aggregator.py:90-131]](). |
| `_init_weights` | `aggregator.py` | Initializes learned parameters and truncates normal distributions for tokens [[lingbot_map/models/aggregator.py:66-88]](). |

Sources: [lingbot_map/models/aggregator.py:90-131](), [lingbot_map/models/gct_stream.py:110-117]()

---

# Page: Prediction Heads

# Prediction Heads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo.py](demo.py)

</details>



Prediction heads in LingBot-Map are specialized modules that process the refined latent features from the Geometric Context Transformer (GCT) to produce geometric and structural outputs. The system employs three primary heads: the `DPTHead` for dense spatial predictions (depth and point maps), and two variants of camera pose heads (`CameraHead` and `CameraCausalHead`) for iterative refinement of extrinsics and intrinsics.

## Architecture Overview

The prediction heads are integrated into the `GCTBase` model architecture. While the Aggregator extracts features and the Transformer layers perform global reasoning, the heads map these high-dimensional tokens back into physical units (meters for depth, $SE(3)$ for poses).

### Data Flow from Transformer to Heads
1.  **Latent Features**: The Transformer output provides a sequence of patch tokens and special tokens (Camera, Register, Scale).
2.  **Head Input**:
    *   `DPTHead` receives spatial patch tokens.
    *   `CameraHead` / `CameraCausalHead` receive the dedicated Camera tokens.
3.  **Refinement**: Pose heads operate iteratively, using a GRU-based update mechanism to refine the initial pose estimates over multiple stages.

### Component Relationship
The following diagram illustrates how the different heads interface with the model's latent space.

**Prediction Head Integration**
```mermaid
graph TD
    subgraph "GCT Model Latents"
        PatchTokens["patch_tokens (B, N, D)"]
        CamTokens["camera_tokens (B, T, D)"]
    end

    subgraph "lingbot_map/models/head.py"
        DPT["DPTHead"]
        CamH["CameraHead / CameraCausalHead"]
    end

    PatchTokens --> DPT
    CamTokens --> CamH

    DPT --> DepthMap["depth (B, T, 1, H, W)"]
    DPT --> PointMap["world_points (B, T, 3, H, W)"]
    DPT --> Conf["confidence (B, T, 1, H, W)"]

    CamH --> PoseEnc["pose_enc (B, T, 10)"]
    PoseEnc -- "pose_encoding_to_extri_intri" --> Extrinsics["Extrinsics (4x4)"]
    PoseEnc -- "pose_encoding_to_extri_intri" --> Intrinsics["Intrinsics (3x3)"]
```
Sources: `[lingbot_map/models/head.py:1-10]()`, `[lingbot_map/models/gct_base.py:112-145]()`, `[lingbot_map/utils/pose_enc.py:45-70]()`

---

## DPTHead: Dense Spatial Prediction

The `DPTHead` (Dense Prediction Transformer Head) is responsible for generating per-pixel depth maps and 3D point maps. It utilizes a multi-stage upsampling architecture to project patch-level features back to the original image resolution.

### Implementation Details
*   **Upsampling**: It uses a series of convolutional layers and pixel-shuffling or bilinear interpolation to reach the target resolution specified by `img_size` `[lingbot_map/models/head.py:15-40]()`.
*   **Outputs**:
    *   **Depth**: A single-channel map representing distance from the camera.
    *   **World Points**: A 3-channel map where each pixel contains $(x, y, z)$ coordinates in the world frame.
    *   **Confidence**: A logit map indicating the model's certainty for each spatial prediction.

### Activation and Normalization
The depth output typically undergoes a specific activation to ensure positive values, while the point map is unconstrained to allow for global coordinate positioning.

Sources: `[lingbot_map/models/head.py:15-85]()`

---

## Camera Pose Heads

LingBot-Map implements two versions of the camera head depending on the inference mode: `CameraHead` for standard processing and `CameraCausalHead` for streaming/causal sequences.

### CameraHead (Standard)
The `CameraHead` performs iterative refinement of the camera parameters. It takes the camera tokens and predicts a 10-dimensional pose encoding vector:
*   **Translation**: 3 components.
*   **Rotation**: 4 components (Quaternion).
*   **FoV/Intrinsics**: 3 components.

**Iterative Update Logic**
```mermaid
graph LR
    subgraph "CameraHead::forward"
        InitPose["Initial Pose (from previous or identity)"]
        Feat["Camera Token Feature"]
        GRU["GRUUpdateBlock"]
        
        Feat & InitPose --> GRU
        GRU --> Delta["Delta Pose"]
        InitPose + Delta --> NewPose["Refined Pose"]
    end
```
Sources: `[lingbot_map/models/head.py:150-200]()`, `[lingbot_map/utils/pose_enc.py:10-30]()`

### CameraCausalHead (Streaming)
The `CameraCausalHead` is designed for the `GCTStream` model. It ensures that the pose prediction for frame $t$ only depends on information from frames $0$ to $t$. This is critical for real-time applications where future frames are unavailable.

*   **State Persistence**: In streaming mode, the head maintains a hidden state for the GRU to carry over temporal context across frame updates `[lingbot_map/models/gct_stream.py:150-180]()`.
*   **Causal Masking**: It works in conjunction with the causal attention masks in the Transformer to prevent information leakage.

Sources: `[lingbot_map/models/head.py:210-250]()`, `[lingbot_map/models/gct_stream.py:140-160]()`

---

## Output Formats and Conversion

The predictions from the heads are often in intermediate formats (like pose encodings) that require conversion for visualization or downstream use.

| Output Key | Shape | Description | Conversion Function |
| :--- | :--- | :--- | :--- |
| `pose_enc` | `(B, T, 10)` | Concatenated Trans, Quat, FoV | `pose_encoding_to_extri_intri` |
| `depth` | `(B, T, 1, H, W)` | Metric depth | N/A |
| `world_points` | `(B, T, 3, H, W)` | 3D coordinates in world frame | `unproject_depth_map_to_point_map` |

### Pose Encoding Conversion
The 10-D `pose_enc` is converted into standard $4 \times 4$ extrinsics and $3 \times 3$ intrinsics using the utility functions in `pose_enc.py`. The conversion handles the transformation from the model's internal representation to the OpenCV camera convention used by the visualizer `[demo.py:164-175]()`.

**Code Reference for Post-processing**
The `postprocess` function in `demo.py` demonstrates how to handle these head outputs:
```python
# From demo.py:164-172
extrinsic, intrinsic = pose_encoding_to_extri_intri(predictions["pose_enc"], images.shape[-2:])

# Convert w2c to c2w
extrinsic_4x4 = torch.zeros((*extrinsic.shape[:-2], 4, 4), ...)
extrinsic_4x4[..., :3, :4] = extrinsic
extrinsic_4x4 = closed_form_inverse_se3_general(extrinsic_4x4)
```

Sources: `[demo.py:164-190]()`, `[lingbot_map/utils/pose_enc.py:45-80]()`, `[lingbot_map/utils/geometry.py:10-40]()`

---

# Page: Transformer Layers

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

# Page: Attention Mechanisms

# Attention Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo.py](demo.py)

</details>



The LingBot-Map architecture utilizes a specialized attention system designed for efficient streaming 3D reconstruction. It supports three distinct implementation strategies to balance performance across different hardware configurations and sequence lengths. The attention system is responsible for processing both spatial information (within a frame) and temporal geometric context (across the streaming sequence).

### Overview of Attention Classes

The codebase provides a unified interface for attention, but selects an implementation based on hardware capability and configuration:

1.  **`FlashInferAttention`**: The primary high-performance implementation. It uses a paged KV cache via the `FlashInfer` library to handle long sequences and complex causal masking without memory fragmentation.
2.  **`SDPAAttention`**: A fallback implementation that uses PyTorch's Scaled Dot-Product Attention (`F.scaled_dot_product_attention`). It manages the KV cache using standard Python dictionaries of tensors.
3.  **`Attention`**: The base standard implementation used when KV caching is not required (e.g., during the initial scaling phase).

| Class | KV Cache Strategy | Backend | Use Case |
| :--- | :--- | :--- | :--- |
| `FlashInferAttention` | Paged (FlashInfer) | CUDA Kernels | Production streaming, long sequences |
| `SDPAAttention` | Tensor Dict | PyTorch SDPA | Fallback for non-CUDA or missing FlashInfer |
| `Attention` | None (Standard) | PyTorch SDPA | Non-streaming / Global context blocks |

Sources: [lingbot_map/layers/attention.py:1-25](), [lingbot_map/layers/attention.py:165-175](), [lingbot_map/layers/attention.py:311-320]()

---

### Two-Phase Forward Logic

The attention mechanism operates in two distinct phases during the `GCTStream` inference lifecycle. This is reflected in the `forward` method of the attention classes which handles both global context (scale frames) and streaming context (current frames).

#### Phase 1: Scale/Global Context
In this phase, the model processes a set of "scale frames" that provide the global geometric anchor for the scene. The attention mechanism computes full or causal attention across these frames to populate the initial KV cache.

#### Phase 2: Streaming Inference
During streaming, only the new frame's tokens are passed as queries. The attention mechanism retrieves the historical context from the KV cache (managed by `FlashInferKVCacheManager` or internal dicts) and appends the new frame's keys and values.

**Attention Data Flow and Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Global Context Phase"]
        B["Streaming Phase"]
        C["KV Cache Eviction"]
    end

    subgraph "Code Entity Space"
        direction TB
        A --> GCTBase["GCTBase.inference_streaming"]
        GCTBase --> InfS["_inference_streaming_impl"]
        
        subgraph "Attention Logic"
            FIA["FlashInferAttention.forward"]
            SDPAA["SDPAAttention.forward"]
            KVM["FlashInferKVCacheManager"]
        end

        InfS -- "Phase 1: Scale Frames" --> FIA
        InfS -- "Phase 2: New Frame" --> FIA
        FIA -- "Get/Update Cache" --> KVM
        KVM -- "Sliding Window" --> Evict["evict_frames"]
    end

    style A stroke-dasharray: 5 5
    style B stroke-dasharray: 5 5
    style C stroke-dasharray: 5 5
```
Sources: [lingbot_map/models/gct_base.py:112-145](), [lingbot_map/layers/attention.py:186-210](), [lingbot_map/layers/attention.py:330-355]()

---

### FlashInferAttention Implementation

`FlashInferAttention` is optimized for streaming by leveraging paged memory management. It interacts directly with the `FlashInferKVCacheManager` to perform attention operations without materializing large causal masks.

#### Key Functions:
*   **`forward`**: Determines if it should run in "append" mode (streaming) or "prefill" mode (initial frames). [lingbot_map/layers/attention.py:186-230]()
*   **`_run_flashinfer_attention`**: The core execution block that calls `kv_cache_manager.compute_attention`. It handles the separation of "patch tokens" and "special tokens" (camera, register, scale). [lingbot_map/layers/attention.py:246-270]()

#### KV Cache Eviction
To maintain a constant memory footprint during long sequences, the system implements a sliding window eviction policy.
*   The `kv_cache_sliding_window` parameter defines the maximum number of frames kept in memory. [demo.py:115-115]()
*   When the limit is reached, `FlashInferKVCacheManager.evict_frames` is called to remove the oldest frame's KV entries from the paged storage. [lingbot_map/layers/attention.py:234-238]()

Sources: [lingbot_map/layers/attention.py:165-275](), [lingbot_map/models/gct_stream.py:45-60]()

---

### SDPAAttention Fallback

When `FlashInfer` is unavailable or `use_sdpa=True` is passed to the model, `SDPAAttention` manages the KV cache using standard PyTorch tensors.

**Implementation Details:**
*   **Storage**: KV pairs are stored in `self.kv_cache`, a dictionary mapping `layer_id` to tensors of shape `[B, num_heads, seq_len, head_dim]`. [lingbot_map/layers/attention.py:332-340]()
*   **Concatenation**: In each streaming step, the new $K$ and $V$ are concatenated to the existing cache: `torch.cat([cached_k, k], dim=2)`. [lingbot_map/layers/attention.py:365-375]()
*   **Masking**: It manually constructs a causal mask that accounts for the relationship between the new query and the historical KV cache. [lingbot_map/layers/attention.py:380-395]()

**Component Interaction Diagram**

```mermaid
sequenceDiagram
    participant GCT as GCTStream
    participant ATT as SDPAAttention
    participant SDPA as F.scaled_dot_product_attention

    GCT->>ATT: forward(x, kv_cache_op='append')
    Note over ATT: Generate K, V for new frame
    ATT->>ATT: concat(cached_kv, new_kv)
    ATT->>ATT: build_causal_mask()
    ATT->>SDPA: compute(Q_new, K_total, V_total, mask)
    SDPA-->>ATT: context_vector
    ATT-->>GCT: output
```
Sources: [lingbot_map/layers/attention.py:311-405](), [lingbot_map/models/gct_stream.py:100-120]()

---

### Summary of Forward Arguments

The attention layers use specific flags to control KV cache behavior during the `forward` pass:

| Argument | Type | Description |
| :--- | :--- | :--- |
| `kv_cache_op` | `str` | `'append'` to add to cache, `'clean'` to reset, `None` for standard attention. |
| `kv_cache_indices` | `Tensor` | Indices for paged mapping in `FlashInfer`. |
| `is_causal` | `bool` | Whether to apply a causal mask (typically `True` for streaming). |
| `rotary_emb` | `Tensor` | RoPE or 3D RoPE embeddings applied to Q and K before attention. |

Sources: [lingbot_map/layers/attention.py:32-55](), [lingbot_map/layers/attention.py:186-200]()

---

# Page: FlashInfer KV Cache Manager

# FlashInfer KV Cache Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo.py](demo.py)

</details>



The `FlashInferKVCacheManager` is a specialized memory and compute manager designed to handle paged Key-Value (KV) caches for streaming transformer inference. It leverages the [FlashInfer](https://github.com/flashinfer-ai/flashinfer) library to provide high-performance attention kernels specifically optimized for varying sequence lengths and paged memory layouts.

In the LingBot-Map architecture, this manager handles the complex lifecycle of tokens across multiple frames, including the distinction between "patch tokens" (spatial image data) and "special tokens" (camera, register, and scale tokens).

## Architecture and Design

The manager implements a **two-stream paged design**. Instead of a monolithic buffer, it manages memory in "pages," allowing for dynamic allocation and eviction without requiring massive contiguous memory reallocations.

### Two-Stream Paged Design
The manager distinguishes between two types of tokens within the transformer layers:
1.  **Patch Pages**: Store the spatial embeddings resulting from the image patchification.
2.  **Special Pages**: Store architectural tokens such as the `[CAM]`, `[REG]`, and `[SCALE]` tokens.

This separation allows the system to apply different eviction policies or sliding window constraints to different token types if necessary.

### Code Entity Mapping: Data Flow
The following diagram illustrates how the `FlashInferKVCacheManager` interacts with the higher-level attention layers and the underlying FlashInfer kernels.

**Diagram: FlashInfer Manager Integration**
```mermaid
graph TD
    subgraph "Layer Space (lingbot_map/layers/)"
        A["FlashInferAttention"] -- "1. compute_attention()" --> B["FlashInferKVCacheManager"]
        A -- "2. append_frame()" --> B
    end

    subgraph "Manager Internal (lingbot_map/layers/flash_infer_kv_cache.py)"
        B --> C["_plan_compute_attention()"]
        B --> D["_run_compute_attention()"]
        B --> E["kv_cache_storage (Paged)"]
    end

    subgraph "External: FlashInfer Library"
        C --> F["BatchPrefillWrapper"]
        D --> G["paged_prefill_with_ragged_kv_cache"]
    end

    E -- "Stores" --> H["Patch Tokens"]
    E -- "Stores" --> I["Special Tokens"]
```
Sources: [lingbot_map/layers/flash_infer_kv_cache.py:20-45](), [lingbot_map/layers/flash_infer_kv_cache.py:160-180]()

## Key Execution Model: Plan and Run

The manager follows a "Plan-then-Run" execution model to minimize overhead during the forward pass. This is critical for the `GCTStream` model which processes frames sequentially.

### 1. Planning (`_plan_compute_attention`)
Before executing the attention kernel, the manager calculates the metadata required by FlashInfer. This includes:
*   Mapping logical sequence indices to physical page indices.
*   Determining the "ragged" offsets for sequences of different lengths.
*   Configuring the `BatchPrefillWrapper` provided by FlashInfer.

### 2. Execution (`_run_compute_attention`)
The actual computation is performed using optimized CUDA kernels. The manager supports both prefill (processing new tokens) and decode (attending to existing tokens) operations within the same paged structure.

Sources: [lingbot_map/layers/flash_infer_kv_cache.py:210-245](), [lingbot_map/layers/flash_infer_kv_cache.py:250-280]()

## Core Methods

| Method | Description |
| :--- | :--- |
| `append_frame` | Adds new K and V tensors for a specific frame into the paged storage. It handles the allocation of new pages if the current capacity is exceeded. |
| `evict_frames` | Removes KV pairs associated with older frames. This is used to implement the sliding window mechanism in `GCTStreamWindow`. |
| `compute_attention` | The main entry point that orchestrates planning and execution of the FlashInfer attention kernels. |
| `get_kv_state` | Returns the current state of the cache, allowing for checkpointing or inspection of the paged memory. |

Sources: [lingbot_map/layers/flash_infer_kv_cache.py:80-110](), [lingbot_map/layers/flash_infer_kv_cache.py:120-150]()

## Memory Management Logic

The manager tracks memory using a `page_table`. When `append_frame` is called, the manager identifies the next available slots in the pre-allocated KV cache tensor.

**Diagram: Paged KV Storage Logic**
```mermaid
sequenceDiagram
    participant A as FlashInferAttention
    participant M as FlashInferKVCacheManager
    participant S as KV Storage (GPU)

    A->>M: append_frame(k, v, frame_id)
    M->>M: Calculate required pages
    M->>M: Update page_table[frame_id]
    M->>S: Write k, v to allocated indices
    A->>M: compute_attention(q, mask)
    M->>M: _plan_compute_attention()
    M->>S: Read KV via paged_prefill kernel
    S-->>A: Return Attention Output
```
Sources: [lingbot_map/layers/flash_infer_kv_cache.py:95-115](), [lingbot_map/layers/flash_infer_kv_cache.py:165-190]()

## Configuration in GCT
The `FlashInferKVCacheManager` is initialized within the `GCTStream` or `GCTStreamWindow` models when the `use_sdpa` flag is set to `False` (defaulting to FlashInfer if available).

Key parameters passed from `demo.py` to the manager include:
*   `kv_cache_sliding_window`: Determines the maximum number of frames kept in the cache before eviction begins [demo.py:115-115]().
*   `kv_cache_scale_frames`: Indicates if special "scale" frames (used for global consistency) should be pinned in the cache and excluded from standard eviction [demo.py:116-116]().

Sources: [demo.py:109-120](), [lingbot_map/layers/flash_infer_kv_cache.py:40-60]()

---

# Page: Positional Embeddings: RoPE and 3D RoPE

# Positional Embeddings: RoPE and 3D RoPE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo.py](demo.py)

</details>



This page details the implementation and application of rotary positional embeddings within the LingBot-Map architecture. The system utilizes a combination of 2D Rotary Positional Embeddings (RoPE) for spatial patch relationships and a specialized 3D RoPE variant for temporal streaming consistency across video frames.

## Overview of Positional Encoding Strategy

LingBot-Map relies on rotary embeddings to inject geometric and temporal context into the transformer layers without using absolute position tokens. This is critical for the "Aggregator" which processes image patches as tokens.

1.  **Spatial Encoding**: `RotaryPositionEmbedding2D` provides fixed 2D sinusoidal rotations for patches within a single frame [lingbot_map/layers/rope.py:75-125]().
2.  **Temporal/Streaming Encoding**: `WanRotaryPosEmbed` extends this to handle a temporal dimension, allowing the model to distinguish between patches at the same spatial location across different frames in a stream [lingbot_map/layers/rope.py:128-196]().
3.  **Application**: These embeddings are applied dynamically during the forward pass using `apply_rotary_emb` [lingbot_map/layers/rope.py:44-72]().

### Data Flow: Embedding Application

The following diagram illustrates how raw queries ($Q$) and keys ($K$) are transformed by positional embeddings before the attention mechanism.

**Positional Embedding Pipeline**
```mermaid
graph TD
    subgraph "Input Preparation"
        A["Q, K (from Linear Projection)"] --> B["Split Heads"]
    end

    subgraph "Rotary Logic [rope.py]"
        B --> C{"3D RoPE Enabled?"}
        C -- "Yes" --> D["WanRotaryPosEmbed"]
        C -- "No" --> E["RotaryPositionEmbedding2D"]
        D --> F["Generate Cos/Sin Frequencies"]
        E --> F
        F --> G["apply_rotary_emb"]
    end

    subgraph "Attention Mechanism [attention.py]"
        G --> H["FlashInfer / SDPA Attention"]
        H --> I["Output Context Vector"]
    end

    style D stroke-width:2px
    style E stroke-width:2px
    style G stroke-width:2px
```
**Sources:** [lingbot_map/layers/rope.py:44-72](), [lingbot_map/layers/attention.py:207-225]()

---

## 2D Rotary Positional Embedding

The `RotaryPositionEmbedding2D` class generates spatial frequencies for a 2D grid of patches. It is primarily used when `enable_3d_rope` is set to `False` in the `GCTStream` configuration [lingbot_map/models/gct_stream.py:53-61]().

### Implementation Details
- **Grid Generation**: It creates a coordinate grid based on the height and width of the input feature map [lingbot_map/layers/rope.py:101-105]().
- **Frequency Calculation**: Frequencies are split between vertical and horizontal dimensions, ensuring that the rotary transformation encodes relative 2D distance [lingbot_map/layers/rope.py:107-113]().

**Sources:** [lingbot_map/layers/rope.py:75-125]()

---

## 3D RoPE (WanRotaryPosEmbed)

For streaming video, spatial 2D embeddings are insufficient as the model needs to track tokens across time. `WanRotaryPosEmbed` introduces a temporal frequency component.

### Components of 3D RoPE
The embedding dimension $D$ is partitioned to represent three axes:
1.  **Height ($H$)**: Encodes vertical patch position.
2.  **Width ($W$)**: Encodes horizontal patch position.
3.  **Time ($T$)**: Encodes the frame index in the stream.

The partition logic is defined in the constructor, where the total embedding dimension is divided among these three components [lingbot_map/layers/rope.py:145-151]().

### Forward Logic in Streaming
During `AggregatorStream.forward`, the `frame_idx` is passed to the RoPE module to ensure that the current frame's patches are rotated correctly relative to previous frames stored in the KV cache [lingbot_map/layers/aggregator.py:348-356]().

**Sources:** [lingbot_map/layers/rope.py:128-196](), [lingbot_map/layers/aggregator.py:348-356]()

---

## Integration in Transformer Blocks

Positional embeddings are applied inside the `Aggregator` blocks. LingBot-Map distinguishes between **Frame Blocks** (processing local frame features) and **Global Blocks** (processing features across the entire sequence).

### Code Entity Mapping: RoPE in Aggregator

The diagram below bridges the architectural concept of positional encoding to the specific code implementations in the `Aggregator` and `Attention` modules.

**RoPE Integration Mapping**
```mermaid
graph LR
    subgraph "AggregatorStream [aggregator.py]"
        FB["Frame Blocks (Block)"]
        GB["Global Blocks (Block)"]
    end

    subgraph "Attention Logic [attention.py]"
        ATT["FlashInferAttention / SDPAAttention"]
        ROT["apply_rotary_emb"]
    end

    subgraph "Embedding Definition [rope.py]"
        R2D["RotaryPositionEmbedding2D"]
        R3D["WanRotaryPosEmbed"]
    end

    FB --> ATT
    GB --> ATT
    ATT --> ROT
    ROT -. "fetches freqs from" .-> R2D
    ROT -. "fetches freqs from" .-> R3D
```

### Key Functions and Call Sites

| Function | Role | Call Site |
| :--- | :--- | :--- |
| `apply_rotary_emb` | Rotates the query and key tensors using precomputed cos/sin values. | [lingbot_map/layers/attention.py:217-224]() |
| `WanRotaryPosEmbed.forward` | Generates the 3D rotary frequencies for a specific frame index. | [lingbot_map/layers/aggregator.py:348-356]() |
| `RotaryPositionEmbedding2D.forward` | Generates 2D frequencies for spatial patches. | [lingbot_map/layers/aggregator.py:343-346]() |

**Sources:** [lingbot_map/layers/attention.py:207-225](), [lingbot_map/layers/aggregator.py:330-360](), [lingbot_map/layers/rope.py:44-72]()

---

## Technical Constraints and Configuration

The behavior of positional embeddings is controlled via the `GCTStream` constructor and the `Aggregator` initialization:

- **Enable 3D RoPE**: Controlled by the `--enable_3d_rope` flag in `demo.py` [demo.py:113]().
- **Base Frequencies**: The 2D RoPE uses a default base of 10,000 [lingbot_map/layers/rope.py:84](), while the 3D variant allows for independent frequency scaling for the temporal dimension [lingbot_map/layers/rope.py:136-140]().
- **DINOv2 Compatibility**: The embeddings are designed to match the patch size (default 14) and image size (default 518) of the DINOv2 backbone [demo.py:41](), [lingbot_map/layers/aggregator.py:220-225]().

**Sources:** [demo.py:102-120](), [lingbot_map/layers/rope.py:75-196](), [lingbot_map/layers/aggregator.py:210-230]()

---

# Page: Utilities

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

# Page: Geometry and SE3 Math

# Geometry and SE3 Math

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo.py](demo.py)

</details>



This page documents the geometric utilities and $SE(3)$ transformation logic used throughout the LingBot-Map codebase. These utilities are primarily located in `lingbot_map/utils/geometry.py` and handle tasks such as camera coordinate transformations, depth-to-point-cloud unprojection, and closed-form $SE(3)$ inversion.

The codebase consistently adopts the **OpenCV camera coordinate convention**:
*   **X-axis**: Points to the right.
*   **Y-axis**: Points down.
*   **Z-axis**: Points forward (optical axis).

### Core Coordinate Transformations

The system relies on converting between 2D image space, 3D camera space, and 3D world space. The transformation flow typically involves unprojecting depth maps using intrinsic matrices and then transforming the resulting points into world space using extrinsic matrices.

#### Key Functions

| Function | Description |
| :--- | :--- |
| `closed_form_inverse_se3` | Efficiently inverts a $4 \times 4$ $SE(3)$ matrix (rigid body transformation). |
| `unproject_depth_map_to_point_map` | Converts a 2D depth map into a 3D point map in camera coordinates. |
| `depth_to_world_coords_points` | High-level wrapper that transforms depth maps directly into world-space point clouds. |

Sources: [lingbot_map/utils/geometry.py:1-100](), [demo.py:164-175]()

---

### $SE(3)$ Inversion and Pose Handling

In LingBot-Map, the model typically predicts **World-to-Camera (W2C)** transformations (extrinsics). For visualization and certain geometric calculations, the **Camera-to-World (C2W)** transformation is required.

The `closed_form_inverse_se3_general` function performs this inversion. Given a matrix $T = \begin{bmatrix} R & t \\ 0 & 1 \end{bmatrix}$, the inverse is calculated as $T^{-1} = \begin{bmatrix} R^T & -R^T t \\ 0 & 1 \end{bmatrix}$.

#### Implementation Flow: Pose Refinement to Extrinsics
The following diagram illustrates how raw model outputs (pose encodings) are converted into usable $SE(3)$ matrices.

**Title: Pose Transformation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Predicted Pose Encoding"]
        B["Camera Extrinsics (W2C)"]
        C["Camera Trajectory (C2W)"]
    end

    subgraph "Code Entity Space"
        A -->|"pose_encoding_to_extri_intri()"| B
        B -->|"closed_form_inverse_se3_general()"| C
        
        style A fill:none,stroke-dasharray: 5 5
        style B fill:none,stroke-dasharray: 5 5
        style C fill:none,stroke-dasharray: 5 5
    end
```
Sources: [demo.py:166-172](), [lingbot_map/utils/geometry.py:32-32]()

---

### Depth Unprojection and Point Clouds

The conversion from a 2D depth map to a 3D point cloud is a fundamental operation for the `DPTHead` and visualization modules.

#### Point Map Generation
The function `unproject_depth_map_to_point_map` [lingbot_map/utils/geometry.py:1-50]() (referenced via utility logic) uses the camera intrinsic matrix $K$:
$$K = \begin{bmatrix} f_x & 0 & c_x \\ 0 & f_y & c_y \\ 0 & 0 & 1 \end{bmatrix}$$
For each pixel $(u, v)$ with depth $d$, the camera-space coordinates $(x, y, z)$ are:
*   $z = d$
*   $x = (u - c_x) \cdot \frac{d}{f_x}$
*   $y = (v - c_y) \cdot \frac{d}{f_y}$

#### World Coordinate Transformation
The function `depth_to_world_coords_points` [lingbot_map/utils/geometry.py:51-100]() takes the camera-space points and applies the C2W extrinsic matrix to project them into a global coordinate system.

**Title: Depth to World Points Data Flow**
```mermaid
graph LR
    subgraph "Input Tensors"
        D["depth_map"]
        K["intrinsic_matrix"]
        E["extrinsic_c2w"]
    end

    subgraph "Geometry Logic"
        D & K -->|"unproject_depth_map_to_point_map"| PC["Camera Space Points"]
        PC & E -->|"depth_to_world_coords_points"| PW["World Space Points"]
    end

    PW -->|"predictions_to_glb"| Out["GLB Export"]
```
Sources: [lingbot_map/vis/glb_export.py:1-50](), [lingbot_map/utils/geometry.py:1-100]()

---

### Rotation Utilities

The geometry module works in tandem with `lingbot_map/utils/rotation.py` to handle various rotation representations. While the internal model often uses quaternions or 6D rotation embeddings, the geometry utilities standardize these into $3 \times 3$ rotation matrices for $SE(3)$ operations.

*   **Quaternions to Matrices**: Used during the decoding of `pose_enc` in `pose_encoding_to_extri_intri` [lingbot_map/utils/pose_enc.py:31-31]().
*   **Normalization**: Ensures rotation matrices remain orthogonal during iterative refinement in the `CameraHead`.

### Usage in Post-processing

In the `demo.py` script, the `postprocess` function coordinates these utilities to prepare data for the `Viser` viewer or GLB export:

1.  **Extract Extrinsics**: Converts raw `pose_enc` to $3 \times 4$ matrices [demo.py:166-166]().
2.  **Invert Pose**: Converts W2C to C2W using `closed_form_inverse_se3_general` [demo.py:172-172]().
3.  **Coordinate Scaling**: Applies `chunk_scales` if the sequence was processed in segments to ensure a consistent global scale [demo.py:148-149]().

Sources: [demo.py:164-190](), [lingbot_map/utils/pose_enc.py:31-31]()

---

# Page: Pose Encoding

# Pose Encoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo.py](demo.py)

</details>



The **Pose Encoding** module defines the compact representation used by the LingBot-Map model to predict and manipulate camera parameters. Instead of directly regressing 4x4 SE(3) matrices, the system utilizes a specialized encoding format—`absT_quaR_FoV`—which combines absolute translation, quaternion rotation, and Field of View (FoV) into a single vector.

The primary logic for these transformations is implemented in `lingbot_map/utils/pose_enc.py`, supported by quaternion and rotation utilities in `lingbot_map/utils/rotation.py`.

## The absT_quaR_FoV Format

The model predicts camera poses in a flattened format of size 8 per frame [lingbot_map/utils/pose_enc.py:11-13]():
1.  **Translation (3):** Absolute XYZ coordinates in the world frame.
2.  **Rotation (4):** Unit quaternion representing the orientation.
3.  **Field of View (1):** A normalized scalar representing the camera's focal length.

### Data Flow: Encoding and Decoding

The system provides bidirectional conversion between raw camera matrices (Extrinsics/Intrinsics) and this encoded format.

| Function | Direction | Description |
| :--- | :--- | :--- |
| `extri_intri_to_pose_encoding` | Matrix $\to$ Vector | Converts 3x4 extrinsics and 3x3 intrinsics into the 8-dim encoding. |
| `pose_encoding_to_extri_intri` | Vector $\to$ Matrix | Decodes the 8-dim vector back into projection and transformation matrices. |

**Sources:** [lingbot_map/utils/pose_enc.py:25-26](), [lingbot_map/utils/pose_enc.py:65-66]()

## System Entity Mapping

The following diagram bridges the mathematical concepts of pose representation with the specific Python functions and data structures used in the codebase.

### Camera State Transformation Map
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Camera Extrinsics (World-to-Camera)"]
        B["Camera Intrinsics (Focal/Principal)"]
        C["Compact Model Representation"]
    end

    subgraph "Code Entity Space (lingbot_map/utils/pose_enc.py)"
        direction LR
        ext["extrinsic (Tensor [B, N, 3, 4])"]
        int["intrinsic (Tensor [B, N, 3, 3])"]
        enc["pose_encoding (Tensor [B, N, 8])"]
        
        func1["extri_intri_to_pose_encoding()"]
        func2["pose_encoding_to_extri_intri()"]
    end

    A --- ext
    B --- int
    C --- enc
    
    ext --> func1
    int --> func1
    func1 --> enc
    
    enc --> func2
    func2 --> ext
    func2 --> int
```
**Sources:** [lingbot_map/utils/pose_enc.py:25-103]()

## Key Implementation Details

### pose_encoding_to_extri_intri
This function decodes the 8-element vector into usable matrices. 
*   **Rotation:** The quaternion (indices 3:7) is converted to a 3x3 rotation matrix using `quaternion_to_matrix` [lingbot_map/utils/pose_enc.py:46]().
*   **Translation:** The translation (indices 0:3) is used directly [lingbot_map/utils/pose_enc.py:45]().
*   **Intrinsics:** The FoV (index 7) is converted back to focal lengths. The principal point is assumed to be at the image center $(w/2, h/2)$ [lingbot_map/utils/pose_enc.py:53-56]().

### extri_intri_to_pose_encoding
This function prepares ground truth or prior data for the model.
*   **Quaternion Extraction:** Uses `matrix_to_quaternion` to convert the rotation component of the extrinsic matrix [lingbot_map/utils/pose_enc.py:86]().
*   **FoV Calculation:** Derived from the focal length $f_x$ and $f_y$ stored in the intrinsic matrix [lingbot_map/utils/pose_enc.py:92-94]().

**Sources:** [lingbot_map/utils/pose_enc.py:25-63](), [lingbot_map/utils/pose_enc.py:65-103]()

## Rotation Utilities

The module `lingbot_map/utils/rotation.py` provides the underlying SO(3) mathematics required for pose manipulation.

### Rotation Logic Flow
The diagram below illustrates how different rotation representations are handled within the utility functions.

```mermaid
graph LR
    subgraph "Rotation Representations"
        Quat["Quaternion [w, x, y, z]"]
        Mat["Rotation Matrix [3, 3]"]
        AA["Axis-Angle / RotVec"]
    end

    subgraph "rotation.py Functions"
        q2m["quaternion_to_matrix()"]
        m2q["matrix_to_quaternion()"]
        m2r["matrix_to_rotation_6d()"]
    end

    Quat -- "Input" --> q2m --> Mat
    Mat -- "Input" --> m2q --> Quat
    Mat -- "Input" --> m2r --> r6d["6D Rotation Representation"]
```
**Sources:** [lingbot_map/utils/rotation.py:1-150]()

### Coordinate Convention
The codebase follows the **OpenCV coordinate convention** (X-right, Y-down, Z-forward) for camera-space operations. When the demo script processes model outputs, it converts the predicted World-to-Camera (w2c) extrinsics into Camera-to-World (c2w) using `closed_form_inverse_se3_general` for visualization purposes [demo.py:168-173]().

**Sources:** [demo.py:165-175](), [lingbot_map/utils/geometry.py:1-50]()

---

# Page: Image Loading and Preprocessing

# Image Loading and Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo.py](demo.py)

</details>



This page documents the image acquisition and preprocessing pipeline in LingBot-Map, primarily contained within `lingbot_map/utils/load_fn.py`. The pipeline is designed to transform raw image files or video streams into normalized tensors compatible with Vision Transformer (ViT) backbones (DINOv2).

## Overview

The preprocessing stage ensures that input images adhere to specific spatial constraints required by the model's patch-based architecture. Key responsibilities include:
*   **Video Decoding**: Extracting frames at a target FPS from video files.
*   **Spatial Normalization**: Resizing and cropping/padding images to be multiples of the `patch_size`.
*   **Tensor Conversion**: Converting images to floating-point tensors and applying ImageNet-style normalization.

## Core Functions and Implementation

The primary entry point for image loading is the `load_images` function in `demo.py`, which orchestrates frame extraction and calls the specialized preprocessing functions in `load_fn.py`.

### Video Frame Extraction
When a video path is provided, the system uses OpenCV to decode frames. It calculates a sampling interval based on the source video's FPS and the user-requested `fps` argument.

| Parameter | Description | Source |
| :--- | :--- | :--- |
| `video_path` | Path to the input `.mp4`, `.avi`, etc. | [demo.py:48-49]() |
| `fps` | Target frames per second for sampling. | [demo.py:40-41]() |
| `interval` | Calculated as `max(1, round(src_fps / fps))`. | [demo.py:55-55]() |

Frames are saved as temporary `.jpg` files in a directory named `{video_name}_frames` before being loaded into memory [demo.py:49-65]().

### Canonical Preprocessing (`load_and_preprocess_images`)
This function implements a "canonical crop" strategy. It resizes the shortest side of the image to the target `image_size` and performs a center crop.

*   **ViT Compatibility**: To ensure the image can be divided into patches, the final dimensions are adjusted to the nearest multiple of `patch_size` [lingbot_map/utils/load_fn.py:44-48]().
*   **Normalization**: Pixels are scaled to $[0, 1]$ and normalized using mean `[0.485, 0.456, 0.406]` and standard deviation `[0.229, 0.224, 0.225]` [lingbot_map/utils/load_fn.py:61-63]().

### Square Preprocessing (`load_and_preprocess_images_square`)
An alternative mode that maintains the aspect ratio by padding the image into a square shape rather than cropping. This is useful for scenes where peripheral information is critical for pose estimation.

Sources: [demo.py:40-95](), [lingbot_map/utils/load_fn.py:12-65]()

## System Flow: From Files to Tensors

The following diagram illustrates the transition from natural language/file system entities to the code entities responsible for processing them.

**Image Processing Pipeline**
```mermaid
graph TD
    subgraph "Natural Language / File Space"
        A["Video File (.mp4)"]
        B["Image Folder (.png/.jpg)"]
    end

    subgraph "Code Entity Space (demo.py)"
        C["load_images()"]
        D["cv2.VideoCapture"]
        E["glob.glob()"]
    end

    subgraph "Code Entity Space (load_fn.py)"
        F["load_and_preprocess_images()"]
        G["PIL.Image.open()"]
        H["torchvision.transforms"]
        I["Final Tensor (B, C, H, W)"]
    end

    A --> D
    B --> E
    D --> C
    E --> C
    C -- "paths" --> F
    F --> G
    G --> H
    H --> I
```
Sources: [demo.py:40-95](), [lingbot_map/utils/load_fn.py:12-30]()

## ViT Constraints and Patching

The GCT model utilizes a DINOv2 backbone which processes images in patches (typically $14 \times 14$). Therefore, the input resolution $(H, W)$ must satisfy:
$$H \pmod{patch\_size} = 0$$
$$W \pmod{patch\_size} = 0$$

The preprocessing logic enforces this by calculating:
`new_h = h - h % patch_size`
`new_w = w - w % patch_size`
[lingbot_map/utils/load_fn.py:47-48]()

**Data Flow and Transformations**
```mermaid
sequenceDiagram
    participant U as User (CLI)
    participant D as demo.py:load_images
    participant L as load_fn.py:load_and_preprocess_images
    participant T as torchvision.transforms

    U->>D: --image_folder path --image_size 518
    D->>L: paths, image_size=518, patch_size=14
    L->>L: Calculate nearest multiple of 14
    L->>T: Resize(shortest_edge=518)
    L->>T: CenterCrop(new_h, new_w)
    L->>T: ToTensor()
    L->>T: Normalize(mean, std)
    L-->>D: torch.Tensor [N, 3, 518, 518]
```
Sources: [demo.py:87-95](), [lingbot_map/utils/load_fn.py:32-65]()

## Summary of Constraints

| Parameter | Default | Requirement |
| :--- | :--- | :--- |
| `image_size` | 518 | Should be a multiple of `patch_size` for optimal performance. |
| `patch_size` | 14 | Defined by the DINOv2 backbone. |
| `interpolation` | BICUBIC | Used during resizing to preserve high-frequency details [lingbot_map/utils/load_fn.py:40-40](). |
| `color_space` | RGB | PIL images are converted to RGB before tensor conversion [lingbot_map/utils/load_fn.py:41-41](). |

Sources: [demo.py:41-41](), [lingbot_map/utils/load_fn.py:40-48]()

---

# Page: Visualization and Export

# Visualization and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo.py](demo.py)

</details>



The `lingbot_map/vis/` subsystem provides the tools necessary to interpret, visualize, and export the 3D reconstructions generated by the GCT model. It includes an interactive browser-based 3D viewer, an ONNX-based sky segmentation pipeline to clean outdoor reconstructions, and utilities for exporting point clouds and camera trajectories to industry-standard 3D formats.

### System Overview

The visualization pipeline typically consumes the output of the `postprocess` and `prepare_for_visualization` functions in `demo.py` [[demo.py:164-191](), [demo.py:193-210]()]. These functions convert the model's raw pose encodings and point maps into world-space coordinates and extrinsics suitable for 3D rendering.

**Visualization and Export Architecture**

```mermaid
graph TD
    subgraph "Inference Output"
        A["predictions['world_points']"]
        B["predictions['world_points_conf']"]
        C["predictions['extrinsic']"]
    end

    subgraph "lingbot_map/vis/"
        D["sky_segmentation.py"]
        E["point_cloud_viewer.py"]
        F["glb_export.py"]
    end

    A --> D
    D -- "Sky Mask" --> E
    D -- "Sky Mask" --> F
    
    B --> E
    C --> E
    
    E -- "Interactive UI" --> G["Viser (Browser)"]
    F -- "3D Asset" --> H[".glb File"]
```
Sources: [lingbot_map/vis/sky_segmentation.py:1-10](), [lingbot_map/vis/point_cloud_viewer.py:1-20](), [lingbot_map/vis/glb_export.py:1-15]()

---

### 5.1 Point Cloud Viewer (Viser)

The `PointCloudViewer` class, located in `lingbot_map/vis/point_cloud_viewer.py`, implements an interactive 3D interface using the [Viser](https://github.com/nerfstudio-project/viser) library. It allows developers to inspect the reconstruction in real-time or post-inference.

**Key Capabilities:**
*   **Dynamic Filtering:** GUI controls for `conf_threshold` to filter low-confidence points and `downsample_factor` to manage rendering performance [[demo.py:171-176]()].
*   **Camera Visualization:** Renders camera frustums for each frame in the sequence based on the predicted extrinsics and intrinsics.
*   **Animation and Export:** Supports frame-by-frame playback of the reconstruction sequence and provides hooks for video export via FFmpeg.

For details, see [Point Cloud Viewer (Viser)](#5.1).

Sources: [lingbot_map/vis/point_cloud_viewer.py:25-60](), [demo.py:171-176]()

---

### 5.2 Sky Segmentation

Outdoor 3D reconstructions often suffer from "floaters" or infinite-depth artifacts caused by the sky. The `lingbot_map/vis/sky_segmentation.py` module addresses this by providing an automated masking pipeline.

**Technical Implementation:**
*   **Model:** Uses a lightweight `skyseg.onnx` model [[README.md:140-151]()].
*   **Workflow:** The `run_skyseg` function processes input images to generate binary masks where the sky is detected. These masks are then used by `apply_sky_segmentation` to nullify points in the 3D point map [[lingbot_map/vis/sky_segmentation.py:80-120]()].
*   **Caching:** To improve performance on repeated runs, masks are cached in a local directory (defaulting to `<image_folder>_sky_masks/`) [[README.md:160-167]()].

For details, see [Sky Segmentation](#5.2).

Sources: [lingbot_map/vis/sky_segmentation.py:15-45](), [README.md:140-167]()

---

### 5.3 GLB 3D Export

For integration with external 3D software (e.g., Blender, Unity), the `lingbot_map/vis/glb_export.py` module provides the `predictions_to_glb` function. This utility converts the internal point map representation into a standard GLB (GL Transmission Format) file.

**Export Features:**
*   **Confidence Filtering:** Uses the model's confidence scores to prune noise before export.
*   **Scene Assembly:** Uses the `trimesh` library to assemble a scene containing the global point cloud and optional camera geometry representing the trajectory [[lingbot_map/vis/glb_export.py:50-85]()].
*   **Prediction Modes:** Supports exporting from either `Pointmap` (direct 3D coordinates) or `Depthmap` (unprojected from depth) outputs.

For details, see [GLB 3D Export](#5.3).

Sources: [lingbot_map/vis/glb_export.py:20-100]()

---

### Code Entity Mapping

The following diagram maps high-level visualization concepts to the specific classes and functions within the `lingbot_map/vis/` subsystem.

**Natural Language to Code Entity Space**

```mermaid
graph LR
    subgraph "Visualization Task"
        T1["Interactive Viewing"]
        T2["Removing Sky Noise"]
        T3["Saving to Disk"]
    end

    subgraph "Code Entities (lingbot_map/vis/)"
        C1["PointCloudViewer"]
        C2["run_skyseg()"]
        C3["apply_sky_segmentation()"]
        C4["predictions_to_glb()"]
    end

    T1 --> C1
    T2 --> C2
    T2 --> C3
    C2 -.->|"caches to"| D1[".npy files"]
    T3 --> C4
```
Sources: [lingbot_map/vis/point_cloud_viewer.py:25-30](), [lingbot_map/vis/sky_segmentation.py:82-85](), [lingbot_map/vis/glb_export.py:22-25]()

---

# Page: Point Cloud Viewer (Viser)

# Point Cloud Viewer (Viser)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo.py](demo.py)

</details>



The `PointCloudViewer` is a high-performance interactive 3D visualization tool built on the [Viser](https://github.com/nerfstudio-project/viser) library. It is designed to visualize the output of the LingBot-Map streaming reconstruction pipeline, providing real-time controls for point cloud density, confidence filtering, and camera trajectory playback.

## Purpose and Scope

The viewer serves as the primary interface for inspecting 3D reconstructions generated by the GCT model. It handles:
*   **Interactive 3D Rendering**: Real-time rendering of point clouds with adjustable point sizes and downsampling.
*   **Confidence Filtering**: Dynamic filtering of points based on the model's predicted confidence maps.
*   **Camera Visualization**: Rendering of camera frustums representing the estimated trajectory.
*   **Playback Animation**: Frame-by-frame animation of the reconstruction process.
*   **Video Export**: High-quality video generation of the 3D scene using FFmpeg.

## Implementation Details

The viewer is implemented in the `PointCloudViewer` class within `lingbot_map/vis/point_cloud_viewer.py` [[lingbot_map/vis/point_cloud_viewer.py:17-19]](). It initializes a Viser server and populates a GUI sidebar with controls that reactively update the 3D scene.

### Key Components

| Component | Code Entity | Description |
| :--- | :--- | :--- |
| **Viser Server** | `viser.ViserServer` | The underlying web-based 3D server [[lingbot_map/vis/point_cloud_viewer.py:34-34]](). |
| **GUI Controls** | `_setup_gui()` | Defines sliders for confidence, point size, and playback [[lingbot_map/vis/point_cloud_viewer.py:53-116]](). |
| **Point Cloud Logic** | `_update_point_cloud()` | Handles point filtering, downsampling, and color mapping [[lingbot_map/vis/point_cloud_viewer.py:214-257]](). |
| **Camera Frustums** | `_update_cameras()` | Visualizes the `c2w` (camera-to-world) extrinsics [[lingbot_map/vis/point_cloud_viewer.py:192-212]](). |

### GUI Controls and Parameters

The viewer provides several interactive elements in the sidebar:
*   **Confidence Threshold**: Filters points based on the `world_points_conf` or `depth_conf` maps [[lingbot_map/vis/point_cloud_viewer.py:64-70]]().
*   **Point Size**: Adjusts the world-space size of rendered points [[lingbot_map/vis/point_cloud_viewer.py:59-62]]().
*   **Downsample Factor**: Reduces point density to improve rendering performance on large scenes [[lingbot_map/vis/point_cloud_viewer.py:72-77]]().
*   **Frame Slider**: Allows manual scrubbing through the sequence frames [[lingbot_map/vis/point_cloud_viewer.py:79-84]]().

**Sources:** `lingbot_map/vis/point_cloud_viewer.py` [[17-116]]()

---

## System Architecture and Data Flow

The following diagram illustrates how the `PointCloudViewer` bridges the gap between the model's predictions and the interactive Viser interface.

### Visualization Data Flow
```mermaid
graph TD
    subgraph "Model Output (predictions dict)"
        A["world_points / depth"]
        B["world_points_conf / depth_conf"]
        C["extrinsic (c2w)"]
        D["intrinsic"]
    end

    subgraph "PointCloudViewer (lingbot_map/vis/point_cloud_viewer.py)"
        E["_update_point_cloud()"]
        F["_update_cameras()"]
        G["_setup_gui()"]
    end

    subgraph "Viser Server Space"
        H["viser.ViserServer"]
        I["GUI: Confidence Slider"]
        J["3D: PointCloudHandle"]
        K["3D: CameraFrustumHandle"]
    end

    A --> E
    B --> E
    C --> F
    D --> F
    
    G --> I
    I -- "on_update" --> E
    E --> J
    F --> K
    H -- "Hosts" --> I
    H -- "Renders" --> J
    H -- "Renders" --> K
```
**Sources:** `lingbot_map/vis/point_cloud_viewer.py` [[34-34]](), [[53-116]](), [[192-257]]()

---

## Core Functions

### Camera Frustum Visualization
The `_update_cameras` method iterates through the extrinsic matrices to place camera frustums in the 3D scene. It uses the canonical OpenCV coordinate system (X-right, Y-down, Z-forward) converted to Viser's format.

*   **Call Site**: Triggered whenever the sequence frame changes or the viewer is initialized [[lingbot_map/vis/point_cloud_viewer.py:168-168]]().
*   **Logic**: It draws a frustum for the current frame and optionally for historical frames to show the trajectory [[lingbot_map/vis/point_cloud_viewer.py:192-212]]().

### Point Cloud Rendering and Filtering
The `_update_point_cloud` function is the most computationally intensive part of the viewer. It performs the following steps:
1.  **Masking**: Combines confidence thresholds and optional sky masks [[lingbot_map/vis/point_cloud_viewer.py:221-228]]().
2.  **Downsampling**: Applies a stride based on the "Downsample Factor" GUI slider [[lingbot_map/vis/point_cloud_viewer.py:230-234]]().
3.  **Colorization**: Maps the original image RGB values to the 3D points [[lingbot_map/vis/point_cloud_viewer.py:245-245]]().

### Video Export (FFmpeg Integration)
The viewer supports exporting the current visualization to a video file via the `export_video` method [[lingbot_map/vis/point_cloud_viewer.py:269-317]]().

*   **Process**: It iterates through the sequence frames, updates the 3D scene, captures a high-resolution render from the Viser server, and pipes the raw bytes into an FFmpeg subprocess [[lingbot_map/vis/point_cloud_viewer.py:302-315]]().
*   **Encoding**: Uses `libx264` with `yuv420p` pixel format for broad compatibility [[lingbot_map/vis/point_cloud_viewer.py:293-298]]().

**Sources:** `lingbot_map/vis/point_cloud_viewer.py` [[192-317]]()

---

## Code Entity Mapping

This diagram maps the high-level visualization concepts to the specific code entities in `point_cloud_viewer.py`.

### Entity Relationship Diagram
```mermaid
classDiagram
    class PointCloudViewer {
        +server: ViserServer
        +predictions: dict
        +images: ndarray
        +_setup_gui()
        +_update_point_cloud()
        +_update_cameras()
        +export_video()
        +run()
    }

    class ViserServer {
        +add_point_cloud()
        +add_camera_frustum()
        +add_gui_slider()
    }

    class FFmpegExport {
        +subprocess.Popen
        +vcodec: libx264
        +pix_fmt: yuv420p
    }

    PointCloudViewer --> ViserServer : manages
    PointCloudViewer ..> FFmpegExport : invokes via export_video()
```
**Sources:** `lingbot_map/vis/point_cloud_viewer.py` [[17-34]](), [[53-116]](), [[269-317]]()

## Usage in Demo Script
The viewer is typically invoked at the end of the `demo.py` execution pipeline. After the model finishes processing the sequence, the `visualize` function is called [[demo.py:228-237]](), which instantiates the `PointCloudViewer` and starts the Viser server loop [[demo.py:234-237]]().

**Sources:** `demo.py` [[228-237]]()

---

# Page: Sky Segmentation

# Sky Segmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo.py](demo.py)

</details>



The sky segmentation subsystem in LingBot-Map provides an automated mechanism for filtering out sky regions from reconstructed 3D point clouds. This is particularly critical for outdoor scenes where the model might otherwise attempt to assign depth values to infinitely distant sky pixels, resulting in visual artifacts and "streaking" in the 3D viewer.

## Overview

The system utilizes a pre-trained ONNX model (`skyseg.onnx`) to generate binary masks for input images. These masks are used to nullify points in the generated point maps and depth maps before they are sent to the visualization or export modules. To optimize performance across multiple runs, the system implements a disk-based caching strategy.

### Key Components
- **`run_skyseg`**: The primary entry point for batch processing images through the ONNX inference engine.
- **`apply_sky_segmentation`**: A utility that applies generated masks to prediction tensors (point maps and confidence maps).
- **Mask Caching**: Automatic storage of `.png` masks in a dedicated directory to skip redundant computation.

Sources: [lingbot_map/vis/sky_segmentation.py:1-15](), [README.md:138-142]()

---

## Technical Implementation

### Data Flow and Entity Mapping
The following diagram illustrates the relationship between the visualization CLI, the sky segmentation logic, and the ONNX runtime.

**Diagram: Sky Segmentation Data Flow**
```mermaid
graph TD
    subgraph "CLI Space (demo.py)"
        A["demo.py --mask_sky"] --> B["load_images()"]
        B --> C["run_skyseg()"]
    end

    subgraph "Inference Space (sky_segmentation.py)"
        C --> D["onnxruntime.InferenceSession"]
        D --> E["skyseg.onnx"]
        E --> F["Generated Masks"]
    end

    subgraph "Point Cloud Filtering"
        F --> G["apply_sky_segmentation()"]
        G --> H["viser.PointCloudViewer"]
        G --> I["glb_export.py"]
    end

    style E stroke-dasharray: 5 5
```
Sources: [demo.py:204-213](), [lingbot_map/vis/sky_segmentation.py:102-110](), [lingbot_map/vis/sky_segmentation.py:165-175]()

### ONNX Model and Inference
The system uses `onnxruntime` to execute `skyseg.onnx`. If the model is not found locally, it is automatically downloaded from a remote repository.

| Parameter | Value | Description |
| :--- | :--- | :--- |
| **Model File** | `skyseg.onnx` | ONNX format segmentation model. |
| **Input Resolution** | 512x512 | Images are resized to this square resolution for the model. |
| **Output** | Softmax Probabilities | The model returns class probabilities; the sky class is extracted. |
| **Threshold** | 0.5 | Binary mask is created where sky probability > 0.5. |

Sources: [lingbot_map/vis/sky_segmentation.py:41-55](), [lingbot_map/vis/sky_segmentation.py:130-145]()

---

## Function Reference

### `run_skyseg`
Processes a list of image paths and returns a batch of binary masks.

- **Caching Logic**: For each image path, the function checks if a mask already exists in `mask_dir`. If it exists, it is loaded from disk [lingbot_map/vis/sky_segmentation.py:112-118]().
- **Batching**: Images not found in the cache are preprocessed (resized to 512x512 and normalized) and passed to the ONNX session in batches [lingbot_map/vis/sky_segmentation.py:125-140]().
- **Visualization**: If `viz_dir` is provided, the function saves a side-by-side comparison of the original image and the generated mask for debugging [lingbot_map/vis/sky_segmentation.py:155-163]().

Sources: [lingbot_map/vis/sky_segmentation.py:102-164]()

### `apply_sky_segmentation`
Applies the generated masks to the model's geometric predictions.

- **Logic**: It iterates through the frames and sets values in `world_points` (point maps) and `world_points_conf` (confidence maps) to zero where the sky mask is active [lingbot_map/vis/sky_segmentation.py:177-185]().
- **Coordinate Space**: This operation happens in the "Pointmap" space before the points are downsampled for the viewer.

Sources: [lingbot_map/vis/sky_segmentation.py:165-186]()

---

## Integration in Reconstruction Pipeline

The sky segmentation is integrated into the `demo.py` workflow via the `--mask_sky` flag.

**Diagram: Integration with Prediction Pipeline**
```mermaid
sequenceDiagram
    participant D as demo.py
    participant M as GCTStream Model
    participant S as sky_segmentation.py
    participant V as PointCloudViewer

    D->>M: inference_streaming(images)
    M-->>D: predictions (world_points, conf)
    Note over D, S: If --mask_sky is enabled
    D->>S: run_skyseg(image_paths)
    S-->>D: sky_masks
    D->>S: apply_sky_segmentation(predictions, sky_masks)
    S-->>D: filtered_predictions
    D->>V: update_view(filtered_predictions)
```
Sources: [demo.py:204-213](), [demo.py:245-255]()

### Caching Strategy
To prevent slow re-computation on large datasets (e.g., the 300+ frame sequences in `example/`), masks are stored in a directory named `<image_folder>_sky_masks` [demo.py:204-208]().

1. **Check**: Does `mask_path` exist for `image_i.png`?
2. **Hit**: Load `mask_i.png` from disk using `cv2.imread` [lingbot_map/vis/sky_segmentation.py:114-118]().
3. **Miss**: Run ONNX inference, then save the result to disk using `cv2.imwrite` [lingbot_map/vis/sky_segmentation.py:148-153]().

Sources: [lingbot_map/vis/sky_segmentation.py:110-155](), [README.md:153-167]()

---

# Page: GLB 3D Export

# GLB 3D Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo.py](demo.py)

</details>



The GLB 3D Export module provides functionality to convert reconstructed 3D scenes into standardized GLB files. This process involves filtering point clouds based on confidence and sky masks, generating camera frustum meshes, and assembling a scene graph using the `trimesh` library.

## Overview and Implementation

The primary entry point for exporting data is the `predictions_to_glb` function located in `lingbot_map/vis/glb_export.py`. This function transforms raw model outputs (point maps or depth maps) into a unified 3D asset.

### Key Capabilities
*   **Confidence Filtering**: Removes low-confidence points based on model-predicted uncertainty [lingbot_map/vis/glb_export.py:100-105]().
*   **Sky Masking**: Integrates with sky segmentation to remove points corresponding to the sky [lingbot_map/vis/glb_export.py:107-113]().
*   **Camera Visualization**: Generates geometric meshes representing the camera's position and field of view for every frame [lingbot_map/vis/glb_export.py:127-142]().
*   **Mode Support**: Supports both `pointmap` (direct 3D coordinates) and `depthmap` (depth values unprojected via intrinsics) [lingbot_map/vis/glb_export.py:73-88]().

### Data Flow: Prediction to GLB
The following diagram illustrates how inference results are processed and converted into a 3D scene.

**GLB Export Data Pipeline**
```mermaid
graph TD
    subgraph "Inference Outputs"
        A["predictions['world_points']"]
        B["predictions['world_points_conf']"]
        C["predictions['extrinsic']"]
        D["predictions['intrinsic']"]
    end

    subgraph "glb_export.py"
        E["predictions_to_glb()"]
        F["Confidence Filter"]
        G["Sky Mask Filter"]
        H["trimesh.Points"]
        I["Camera Mesh Gen"]
    end

    A --> E
    B --> F
    E --> F
    F --> G
    G --> H
    C --> I
    D --> I
    H --> J["trimesh.Scene"]
    I --> J
    J --> K[".glb File"]
```
Sources: [lingbot_map/vis/glb_export.py:53-156]()

## Core Functions

### predictions_to_glb
This function orchestrates the entire export process. It iterates through the sequence of frames, processes the geometry, and aggregates them into a single scene.

*   **Point Selection**: Points are downsampled using a `step` parameter to manage file size [lingbot_map/vis/glb_export.py:92-95]().
*   **Color Mapping**: Image RGB values are mapped to the corresponding 3D points [lingbot_map/vis/glb_export.py:97-98]().
*   **Scene Assembly**: Uses `trimesh.Scene()` to collect all point clouds and camera meshes [lingbot_map/vis/glb_export.py:146-150]().

### Camera Mesh Generation
To visualize the trajectory, the exporter creates a pyramid-shaped mesh for each camera pose.
*   **Logic**: The mesh is defined in the local camera coordinate system and then transformed to world coordinates using the frame's `extrinsic` matrix [lingbot_map/vis/glb_export.py:127-142]().
*   **Extrinsics**: The system expects Camera-to-World (c2w) matrices [lingbot_map/vis/glb_export.py:59-60]().

Sources: [lingbot_map/vis/glb_export.py:53-156]()

## Prediction Modes

The exporter handles two distinct types of geometric outputs from the `Prediction Heads`.

| Mode | Source Tensor | Description |
| :--- | :--- | :--- |
| `pointmap` | `world_points` | Direct 3D coordinates in world space. This is the default and most accurate mode for GCT [lingbot_map/vis/glb_export.py:74-80](). |
| `depthmap` | `depth` | 1D depth values that are unprojected into 3D using `intrinsic` and `extrinsic` matrices [lingbot_map/vis/glb_export.py:82-88](). |

Sources: [lingbot_map/vis/glb_export.py:73-88]()

## Integration with Visualization

The GLB export logic is tightly coupled with the `PointCloudViewer` and the `demo.py` execution flow.

**Natural Language to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Concept"
        N1["Export to 3D File"]
        N2["Filter Sky"]
        N3["Remove Uncertain Points"]
    end

    subgraph "Code Entity Space"
        C1["predictions_to_glb()"]
        C2["apply_sky_segmentation()"]
        C3["conf_threshold"]
    end

    N1 --- C1
    N2 --- C2
    N3 --- C3

    style C1 stroke-dasharray: 5 5
    style C2 stroke-dasharray: 5 5
```

### Usage in Demo
In `demo.py`, the export is triggered if the `--save_glb` flag is provided. It utilizes the `postprocess` results which ensure that poses are already converted to the correct coordinate system [demo.py:164-190]().

```python
# Example trigger in demo.py
if args.save_glb:
    predictions_to_glb(
        predictions, 
        images, 
        output_path="reconstruction.glb",
        conf_threshold=args.conf_threshold
    )
```
Sources: [demo.py:164-190](), [lingbot_map/vis/glb_export.py:53-65]()

## Filtering Logic

Filtering is critical to producing clean 3D assets. The logic follows a boolean mask approach:

1.  **Confidence Mask**: A mask is created where `world_points_conf > conf_threshold` [lingbot_map/vis/glb_export.py:100-105]().
2.  **Sky Mask**: If provided, the mask is updated to exclude indices where the sky is detected (`sky_mask == 0`) [lingbot_map/vis/glb_export.py:107-113]().
3.  **Application**: These masks are combined to index the flattened point and color arrays [lingbot_map/vis/glb_export.py:115-117]().

Sources: [lingbot_map/vis/glb_export.py:100-117]()

---

# Page: Example Datasets

# Example Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/church/000000.png](example/church/000000.png)
- [example/church/000001.png](example/church/000001.png)
- [example/church/000002.png](example/church/000002.png)
- [example/church/000003.png](example/church/000003.png)
- [example/church/000004.png](example/church/000004.png)
- [example/church/000005.png](example/church/000005.png)
- [example/church/000010.png](example/church/000010.png)
- [example/church/000020.png](example/church/000020.png)
- [example/church/000050.png](example/church/000050.png)

</details>



The `example/` directory provides standardized image sequences used to demonstrate the capabilities of LingBot-Map. These datasets represent diverse environments—ranging from architectural landmarks to university campuses—and are used to validate the system's depth estimation, pose tracking, and 3D reconstruction performance.

## Overview of Example Sequences

The repository includes three primary scene categories. Each sequence consists of high-resolution PNG frames with a standardized naming convention (zero-padded 6-digit integers).

| Sequence Name | Path | Frame Count | Description |
| :--- | :--- | :--- | :--- |
| **Church** | `example/church/` | 286 | Close-range architectural sequence of a church exterior. |
| **Oxford** | `example/oxford/` | 320 | Outdoor urban sequence featuring street-level geometry. |
| **University4** | `example/university4/` | 324 | Large-scale campus sequence with complex structures. |

Sources: [example/church/000000.png:1-10](), [example/church/000001.png:1-10](), [example/church/000002.png:1-10](), [example/church/000003.png:1-10](), [example/church/000004.png:1-10](), [example/church/000005.png:1-10](), [example/church/000010.png:1-10](), [example/church/000020.png:1-10](), [example/church/000050.png:1-10]()

## Image Naming and Format

All example datasets follow a strict naming convention required for sequential processing by the `demo.py` script.
*   **Format:** `000XXX.png` (e.g., `000000.png` to `000285.png` for the church sequence).
*   **Resolution:** Frames are typically provided at a resolution compatible with the DINOv2 backbone (multiples of patch size 14).
*   **Loading:** The utility `load_and_preprocess_images` in `lingbot_map/utils/load_fn.py` handles the reading and normalization of these files.

For details on how images are prepared for the model, see [Image Loading and Preprocessing](#4.3).

Sources: [example/church/000000.png:1-10](), [example/church/000001.png:1-10]()

## Data Flow in Demo Execution

The following diagrams illustrate how the example datasets are ingested by the system and mapped to specific code entities during a demo run.

### Dataset Ingestion Diagram
This diagram shows the relationship between the physical files in `example/` and the loading logic.

```mermaid
graph TD
    subgraph "Natural Language Space"
        "Image Sequence"
        "Preprocessed Tensors"
    end

    subgraph "Code Entity Space"
        DIR["example/church/*.png"]
        LOAD["load_and_preprocess_images"]
        MODEL["GCTStream"]
    end

    DIR -->|"Path passed to demo.py"| LOAD
    LOAD -->|"Normalized Tensors"| MODEL
    "Image Sequence" -.-> DIR
    "Preprocessed Tensors" -.-> LOAD
```

### Inference Context Diagram
This diagram bridges the conceptual "Frame Stream" to the internal KV Cache management used when processing example datasets.

```mermaid
graph LR
    subgraph "Natural Language Space"
        "Sequential Frames"
        "Temporal Context"
    end

    subgraph "Code Entity Space"
        FRAME["example/oxford/000XXX.png"]
        KVC["FlashInferKVCacheManager"]
        ATTN["FlashInferAttention"]
    end

    FRAME -->|"inference_streaming"| KVC
    KVC -->|"paged_kv_cache"| ATTN
    "Sequential Frames" -.-> FRAME
    "Temporal Context" -.-> KVC
```

## Usage in Demo Script

To run the LingBot-Map demo on these datasets, point the `--image_dir` argument to the respective folder.

```bash
# Example for the Church sequence
python demo.py --image_dir example/church/ --checkpoint weights/gct_stream.pth
```

For a full reference of CLI arguments available for these datasets, see [Demo Script and CLI Reference](#1.2).

## Detailed Sequence Documentation

The following child pages provide specific details for each dataset, including frame-by-frame characteristics and optimal configuration parameters for inference.

*   **[Church Sequence](#6.1)**: Details the 286-frame architectural sequence, including scene characteristics and specific visualization settings.
*   **[Oxford and University4 Sequences](#6.2)**: Covers the larger 320+ frame outdoor sequences, highlighting the geometric challenges of urban and campus environments.

Sources: [example/church/000000.png:1-10](), [example/church/000010.png:1-10]()

---

# Page: Church Sequence

# Church Sequence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/church/000000.png](example/church/000000.png)
- [example/church/000001.png](example/church/000001.png)
- [example/church/000002.png](example/church/000002.png)
- [example/church/000003.png](example/church/000003.png)
- [example/church/000004.png](example/church/000004.png)

</details>



The Church Sequence is a benchmark dataset provided within the `example/church/` directory of the LingBot-Map codebase. It consists of a high-resolution outdoor image sequence designed to demonstrate the system's capabilities in geometric reconstruction, pose estimation, and point cloud generation for architectural structures.

## Dataset Specifications

The sequence is comprised of 286 PNG frames that capture a 360-degree or multi-angle traversal of a church building. The naming convention follows a zero-padded six-digit integer format (e.g., `000000.png` through `000285.png`).

### Scene Characteristics
*   **Frame Count:** 286 frames [example/church/000000.png:1-10]().
*   **Format:** 24-bit RGB PNG [example/church/000000.png:1-3]().
*   **Geometry:** Features complex architectural details including spires, gothic windows, and stone textures, providing high-frequency features for the DINOv2-based `AggregatorStream` [lingbot_map/models/aggregator.py:58-65]().
*   **Lighting:** Natural outdoor lighting with significant sky regions, making it an ideal candidate for demonstrating the `sky_segmentation` utility [lingbot_map/vis/sky_segmentation.py:11-20]().

## Data Flow and Processing

When the Church sequence is processed, the images are loaded via the `load_fn.py` utilities and passed through the GCT (Geometric Context Transformer) pipeline.

### Sequence Loading Diagram
The following diagram illustrates how the raw PNG files from `example/church/` are ingested by the system components.

**Church Sequence Ingestion Flow**
```mermaid
graph TD
    subgraph "Data Space"
        PNG["example/church/000000.png...000285.png"]
    end

    subgraph "Code Entity Space"
        LPI["load_and_preprocess_images"]
        LPS["load_and_preprocess_images_square"]
        GCT["GCTStream.inference_streaming"]
    end

    PNG --> LPI
    LPI --> GCT
    PNG --> LPS
    LPS --> GCT
```
Sources: [lingbot_map/utils/load_fn.py:10-25](), [lingbot_map/models/gct_model.py:145-160]()

## Recommended Execution

To run the LingBot-Map demo on this specific dataset, use the following `demo.py` invocation. This configuration utilizes the streaming inference mode which is optimized for sequential frame data.

```bash
python demo.py \
    --image_path example/church/ \
    --out_path output/church_result/ \
    --model_type gct_stream \
    --vis_sky_mask \
    --export_glb
```

### Execution Logic Diagram
This diagram maps the CLI arguments to the internal classes and functions that handle the Church sequence data.

**CLI to Architecture Mapping**
```mermaid
graph LR
    subgraph "CLI Arguments"
        IP["--image_path"]
        MT["--model_type gct_stream"]
        VS["--vis_sky_mask"]
    end

    subgraph "System Implementation"
        LD["load_fn.py"]
        GS["GCTStream Class"]
        SS["run_skyseg"]
        PCV["PointCloudViewer"]
    end

    IP --> LD
    MT --> GS
    VS --> SS
    GS --> PCV
    SS --> PCV
```
Sources: [demo.py:15-45](), [lingbot_map/models/gct_model.py:130-140](), [lingbot_map/vis/sky_segmentation.py:45-55]()

## Key Processing Functions

The following table details the primary functions involved in processing the Church sequence:

| Function | File | Description |
| :--- | :--- | :--- |
| `load_and_preprocess_images` | `lingbot_map/utils/load_fn.py` | Handles the canonical cropping and resizing of the church PNGs to ensure compatibility with the ViT patch size [lingbot_map/utils/load_fn.py:15-30](). |
| `inference_streaming` | `lingbot_map/models/gct_model.py` | Iteratively processes the 286 frames, maintaining the KV cache across the architectural traversal [lingbot_map/models/gct_model.py:165-180](). |
| `run_skyseg` | `lingbot_map/vis/sky_segmentation.py` | Generates masks for the sky regions behind the church spires to filter out infinite-depth points [lingbot_map/vis/sky_segmentation.py:48-60](). |
| `unproject_depth_map_to_point_map` | `lingbot_map/utils/geometry.py` | Converts the DPTHead depth outputs into 3D coordinates relative to the camera pose [lingbot_map/utils/geometry.py:85-100](). |

Sources: [lingbot_map/utils/load_fn.py:15-30](), [lingbot_map/models/gct_model.py:165-180](), [lingbot_map/vis/sky_segmentation.py:48-60](), [lingbot_map/utils/geometry.py:85-100]()

---

# Page: Oxford and University4 Sequences

# Oxford and University4 Sequences

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/church/000050.png](example/church/000050.png)
- [example/church/000060.png](example/church/000060.png)
- [example/church/000070.png](example/church/000070.png)
- [example/church/000080.png](example/church/000080.png)
- [example/church/000090.png](example/church/000090.png)

</details>



This page provides technical details for the `example/oxford/` and `example/university4/` datasets. These sequences are designed to demonstrate the LingBot-Map system's performance in large-scale outdoor environments, contrasting with the structural constraints of the church sequence.

## Sequence Overview

The Oxford and University4 sequences represent complex outdoor geometry characterized by varying depths, significant sky regions, and diverse architectural scales.

| Sequence | Frame Count | Scene Type | Key Characteristics |
| :--- | :--- | :--- | :--- |
| **Oxford** | 320 frames | Urban Street | Long-range depth, moving perspective, consistent outdoor lighting. |
| **University4** | 324 frames | Campus/Architecture | Complex facade geometry, foreground vegetation, wide-angle views. |

Sources: [example/oxford/]() (directory structure), [example/university4/]() (directory structure).

## Data Structure and Processing

Both sequences follow the standard LingBot-Map image naming convention where frames are stored as zero-padded PNG files (e.g., `000000.png` through `000323.png`). These images serve as the primary input for the `GCTStream` and `GCTStreamWindow` models.

### Image Loading Flow
The images are ingested via `load_and_preprocess_images` or `load_and_preprocess_images_square` depending on the desired aspect ratio. For outdoor sequences like Oxford, maintaining the original aspect ratio is often preferred to capture wide horizontal contexts.

1.  **Read**: Files are read from the `example/oxford/` or `example/university4/` directories.
2.  **Resize**: Images are resized to a multiple of the ViT `patch_size` (typically 14).
3.  **Normalization**: Pixel values are normalized for the DINOv2 backbone.

Sources: [lingbot_map/utils/load_fn.py:10-45](), [lingbot_map/utils/load_fn.py:48-82]().

## Technical Comparison: Outdoor vs. Church Geometry

The Oxford and University4 sequences differ from the [Church Sequence](6.1.-Church-Sequence) in three technical dimensions:

### 1. Scale and Depth Range
Unlike the relatively enclosed space of the church interior, these sequences involve "infinite" depth (sky) and long-range structures. This requires the `DPTHead` to predict depth maps with a higher dynamic range.

### 2. Sky Masking Requirements
Outdoor sequences utilize the `sky_segmentation.py` utility to prevent the unprojection of sky pixels into 3D space, which would otherwise create "noise" at the boundary of the point cloud.

### 3. Pose Refinement
The `CameraHead` and `CameraCausalHead` must handle larger translational movements compared to the orbiting motion typically seen in the church dataset.

### Natural Language to Code Entity Mapping

The following diagram illustrates how the conceptual data from these sequences is transformed into system entities.

**Sequence Data Flow Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Oxford/University4 Frames"]
        B["Outdoor Geometry"]
        C["Sky Regions"]
    end

    subgraph "Code Entity Space"
        D["load_and_preprocess_images"]
        E["GCTStream.inference_streaming"]
        F["run_skyseg"]
        G["DPTHead (Depth Map)"]
        H["CameraHead (SE3 Pose)"]
    end

    A --> D
    D --> E
    E --> G
    E --> H
    C -- "Filtered by" --> F
    F -- "Masks" --> G
```
Sources: [lingbot_map/utils/load_fn.py:10-15](), [lingbot_map/vis/sky_segmentation.py:32-45](), [lingbot_map/prediction_heads.py:115-130]().

## Inference and Visualization

When running these sequences through `demo.py`, specific parameters are recommended to handle the outdoor scale:

*   **KV Cache Management**: Due to the higher frame counts (320+), the `FlashInferKVCacheManager` is essential to maintain constant memory usage during streaming.
*   **Confidence Thresholding**: In the `PointCloudViewer`, a higher confidence threshold is often applied to Oxford sequences to filter out artifacts from distant, low-texture surfaces.

**System Architecture for Sequence Processing**
```mermaid
sequenceDiagram
    participant D as demo.py
    participant L as load_fn.py
    participant M as GCTStream
    participant K as FlashInferKVCacheManager
    participant V as PointCloudViewer

    D->>L: load_and_preprocess_images(example/oxford/)
    L-->>D: Tensor [N, C, H, W]
    loop Frame by Frame
        D->>M: inference_streaming(frame_i)
        M->>K: append_frame(patch_tokens)
        K-->>M: causal_attention_results
        M-->>D: depth_map, se3_pose
        D->>V: update_viewer(point_cloud)
    end
```
Sources: [demo.py:145-180](), [lingbot_map/layers/flashinfer_kv_cache.py:55-85](), [lingbot_map/gct_model.py:250-300]().

## Recommended Execution

To process the Oxford sequence with sky masking and the interactive viewer:

```bash
python demo.py --image_path example/oxford/ --sky_mask --vis_pcd
```

To process the University4 sequence using the windowed streaming approach:

```bash
python demo.py --image_path example/university4/ --model_type windowed --window_size 16
```

Sources: [demo.py:20-60]().

---

# Page: Glossary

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