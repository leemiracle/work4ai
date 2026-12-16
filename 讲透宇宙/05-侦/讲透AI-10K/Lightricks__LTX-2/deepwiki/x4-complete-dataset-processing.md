<!-- source: DeepWiki mcp.deepwiki.com · repo Lightricks/LTX-2 · extra page Complete Dataset Processing · fetched 2026-11-19 -->

# Complete Dataset Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/scripts/process_dataset.py](packages/ltx-trainer/scripts/process_dataset.py)

</details>



This page documents the end-to-end dataset preprocessing orchestrator implemented in [packages/ltx-trainer/scripts/process_dataset.py](). This script combines caption processing ([5.2.1]()) and video processing ([5.2.2]()) into a single command for complete dataset preparation, including resolution bucketing, audio extraction, and reference video processing for IC-LoRA training.

The `process_dataset.py` script coordinates the full preprocessing pipeline, manages GPU memory between stages, and provides a unified CLI interface for all preprocessing operations.

---

## Overview and Purpose

The `process_dataset.py` script serves as the primary entry point for dataset preprocessing. It orchestrates multiple preprocessing stages in sequence:

1.  **Caption processing**: Generates text embeddings from captions using the Gemma text encoder.
2.  **Video latent encoding**: Encodes videos to latent representations using the Video VAE.
3.  **Audio extraction and encoding**: Automatically extracts audio from video files or processes dedicated audio columns.
4.  **Reference processing**: Encodes reference videos (e.g., Canny edges) for IC-LoRA training.
5.  **Mask processing**: Downsamples spatial/temporal masks for inpainting or masking tasks.
6.  **Verification decoding**: Reconsturcts media from latents for quality checking.

The script automatically manages GPU memory between stages using the `free_gpu_memory_context()` utility [packages/ltx-trainer/src/ltx_trainer/gpu_utils.py:10-23]() to prevent OOM (Out of Memory) errors when loading different models (Text Encoder vs. VAE) sequentially [packages/ltx-trainer/scripts/process_dataset.py:122-122](), [packages/ltx-trainer/scripts/process_dataset.py:147-147](), [packages/ltx-trainer/scripts/process_dataset.py:186-186]().

**Sources**: [packages/ltx-trainer/scripts/process_dataset.py:3-49](), [packages/ltx-trainer/scripts/process_dataset.py:55-77](), [packages/ltx-trainer/src/ltx_trainer/gpu_utils.py:10-23]()

---

## Convention-Based Column Detection

The script uses a "convention-over-configuration" approach to detect what to process. It calls `detect_dataset_columns()` [packages/ltx-trainer/scripts/process_videos.py:270-281]() and maps found columns to internal roles based on a convention table [packages/ltx-trainer/scripts/process_dataset.py:7-15]():

| Column Name | Internal Role | Output Directory | Encoder |
| :--- | :--- | :--- | :--- |
| `video` / `media_path` | `video` | `latents/` | Video VAE |
| `audio` | `audio` | `audio_latents/` | Audio VAE |
| `reference_video` / `ref_media_path` | `reference_video` | `reference_latents/` | Video VAE |
| `reference_audio` | `reference_audio` | `reference_audio_latents/` | Audio VAE |
| `video_mask` | `video_mask` | `video_masks/` | Downsampling |
| `audio_mask` | `audio_mask` | `audio_masks/` | Downsampling |
| `caption` | `caption` | `conditions/` | Text Encoder |

The script also handles legacy aliases, mapping `media_path` to `video` and `ref_media_path` to `reference_video` [packages/ltx-trainer/scripts/process_dataset.py:52-52]().

**Sources**: [packages/ltx-trainer/scripts/process_dataset.py:7-15](), [packages/ltx-trainer/scripts/process_dataset.py:51-52](), [packages/ltx-trainer/scripts/process_dataset.py:88-89]()

---

## Orchestration Workflow

The pipeline is structured into distinct phases to ensure clean transitions between different model types and memory states.

```mermaid
graph TB
    Start["process_dataset.py:preprocess_dataset()"]
    Detect["process_videos.py:detect_dataset_columns()"]
    Resolve["process_dataset.py:_resolve_columns()"]
    
    subgraph "Stage1[Stage 1: Text Encoder]"
        FreeMem1["gpu_utils.py:free_gpu_memory_context()"]
        S1Func["process_captions.py:compute_captions_embeddings()"]
        SaveEmbed["Save to conditions/"]
    end
    
    subgraph "Stage2[Stage 2: Video/Audio VAE]"
        FreeMem2["gpu_utils.py:free_gpu_memory_context()"]
        S2Func["process_videos.py:compute_latents(video)"]
        AudioCheck{"auto_audio?"}
        S2Audio["process_videos.py:compute_audio_latents()"]
        SaveLatents["Save to latents/"]
        SaveAudioLat["Save to audio_latents/"]
    end
    
    subgraph "Stage3[Stage 3: IC-LoRA Reference]"
        RefCheck{"reference_video?"}
        RefBuckets["process_videos.py:compute_scaled_resolution_buckets()"]
        S3Func["process_videos.py:compute_latents(reference_video)"]
        SaveRef["Save to reference_latents/"]
    end
    
    subgraph "Stage4[Stage 4: Verification]"
        DecodeCheck{"decode flag?"}
        Decoder["decode_latents.py:LatentsDecoder()"]
        DecodeVid["decoder.decode()"]
    end
    
    Start --> Detect
    Detect --> Resolve
    Resolve --> FreeMem1
    FreeMem1 --> S1Func
    S1Func --> SaveEmbed
    SaveEmbed --> FreeMem2
    FreeMem2 --> S2Func
    S2Func --> AudioCheck
    AudioCheck -->|Yes| S2Audio
    AudioCheck -->|No| RefCheck
    S2Audio --> RefCheck
    RefCheck -->|Yes| RefBuckets
    RefBuckets --> S3Func
    S3Func --> SaveRef
    SaveRef --> DecodeCheck
    RefCheck -->|No| DecodeCheck
    DecodeCheck -->|Yes| Decoder
    Decoder --> DecodeVid
    DecodeVid --> End["Complete"]
    DecodeCheck -->|No| End
```

**Diagram: End-to-End Processing Pipeline with Code Entity Names**

**Sources**: [packages/ltx-trainer/scripts/process_dataset.py:55-260](), [packages/ltx-trainer/scripts/process_dataset.py:122-122](), [packages/ltx-trainer/scripts/process_dataset.py:147-147](), [packages/ltx-trainer/scripts/process_dataset.py:186-186]()

---

## IC-LoRA Dataset Preparation

For IC-LoRA training, the dataset requires a `reference_video` column. This can be generated using `compute_reference.py` [packages/ltx-trainer/scripts/compute_reference.py:1-9]().

### `compute_reference.py`
This script reads a dataset JSON and computes conditioning signals (like Canny edges) for each video.
*   **Edge Detection**: Uses `cv2.Canny` via `compute_reference()` [packages/ltx-trainer/scripts/compute_reference.py:45-81](). It converts images to grayscale and scales them to `[0, 1]` before processing [packages/ltx-trainer/scripts/compute_reference.py:55-61]().
*   **Metadata Update**: It appends the `reference_video` field to the existing JSON metadata [packages/ltx-trainer/scripts/compute_reference.py:115-139](). It preserves the original file by reading it, modifying the data in memory, and writing it back [packages/ltx-trainer/scripts/compute_reference.py:126-135]().

### Resolution Bucketing for References
In `process_dataset.py`, if a reference video is detected, the script ensures the reference latents match the resolution requirements of the main latents. If `reference_downscale_factor` or `reference_temporal_scale_factor` are used, it applies `compute_scaled_resolution_buckets()` to align the VAE-encoded reference dimensions with the main latent stream [packages/ltx-trainer/scripts/process_dataset.py:176-184]().

**Sources**: [packages/ltx-trainer/scripts/compute_reference.py:45-81](), [packages/ltx-trainer/scripts/compute_reference.py:115-139](), [packages/ltx-trainer/scripts/process_dataset.py:165-184]()

---

## Output Directory Structure and Loading

The script creates a `.precomputed/` directory [packages/ltx-trainer/scripts/process_dataset.py:116-116]() that serves as the root for the `PrecomputedDataset` class.

```mermaid
graph LR
    subgraph "Natural Language Space"
        CSV["Dataset File (JSON/CSV)"]
        VidFiles["Video Files (.mp4)"]
        CapText["Caption Text"]
    end

    subgraph "Code Entity Space"
        Proc["process_dataset.py"]
        LatProc["process_videos.py:compute_latents()"]
        CapProc["process_captions.py:compute_captions_embeddings()"]
        PDataset["datasets.py:PrecomputedDataset"]
        RefProc["compute_reference.py:process_media()"]
    end

    subgraph "Storage (.precomputed/)"
        CondDir["conditions/"]
        LatDir["latents/"]
        RefDir["reference_latents/"]
    end

    CSV --> Proc
    Proc --> LatProc
    Proc --> CapProc
    Proc --> RefProc
    LatProc --> LatDir
    RefProc --> RefDir
    CapProc --> CondDir
    
    CondDir --> PDataset
    LatDir --> PDataset
    RefDir --> PDataset
```

**Diagram: Natural Language to Code Entity Space Mapping**

### `PrecomputedDataset` Class
The `PrecomputedDataset` class [packages/ltx-trainer/src/ltx_trainer/datasets.py:87-107]() is the primary loader for training. It:
1.  **Normalizes Sources**: Maps directory names like `latents` to internal keys like `latent_conditions` and `conditions` to `text_conditions` by default [packages/ltx-trainer/src/ltx_trainer/datasets.py:131-143]().
2.  **Discovers Samples**: Uses a parallel globbing approach in `_discover_samples()` to find `.pt` files across all precomputed directories [packages/ltx-trainer/src/ltx_trainer/datasets.py:158-175]().
3.  **Validation**: Ensures that every sample has a corresponding file in every requested source directory [packages/ltx-trainer/src/ltx_trainer/datasets.py:176-188]().

**Sources**: [packages/ltx-trainer/src/ltx_trainer/datasets.py:87-188](), [packages/ltx-trainer/scripts/process_dataset.py:116-116]()

---

## Verification Decoding

To ensure preprocessing was successful, the `decode` flag in `process_dataset.py` triggers the `LatentsDecoder` [packages/ltx-trainer/scripts/process_dataset.py:24-24](), [packages/ltx-trainer/scripts/process_dataset.py:238-240](). It performs the inverse operation to verify data integrity:
*   **Video**: Decodes `latents/` to `decoded_videos/` [packages/ltx-trainer/scripts/process_dataset.py:243-243]().
*   **Reference**: Decodes `reference_latents/` to `decoded_reference_videos/` [packages/ltx-trainer/scripts/process_dataset.py:248-248]().
*   **Audio**: Decodes `audio_latents/` to `decoded_audio/` [packages/ltx-trainer/scripts/process_dataset.py:253-253]().

**Sources**: [packages/ltx-trainer/scripts/process_dataset.py:238-260](), [packages/ltx-trainer/scripts/process_dataset.py:24-24]()

---

