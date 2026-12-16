<!-- source: DeepWiki mcp.deepwiki.com · repo Robbyant/lingbot-map · extra page GCTStream: Streaming Inference · fetched 2026-11-19 -->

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

