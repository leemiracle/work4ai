<!-- source: DeepWiki mcp.deepwiki.com · repo Lightricks/LTX-2 · extra page Processing Videos and Audio · fetched 2026-11-19 -->

# Processing Videos and Audio

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/scripts/process_videos.py](packages/ltx-trainer/scripts/process_videos.py)

</details>



## Purpose and Scope

This page documents the video and audio preprocessing pipeline implemented in [packages/ltx-trainer/scripts/process_videos.py](), which transforms raw media files into latent representations for training. The script handles loading media from metadata files (CSV/JSON/JSONL), applies resolution bucketing to manage varying aspect ratios, and encodes videos using the Video VAE encoder with 32× spatial and 8× temporal compression. It also supports optional audio extraction and encoding using the Audio VAE encoder.

For text embedding generation, see [5.2.1 Processing Captions](). For orchestrating both video and caption processing together, see [5.2.3 Complete Dataset Processing]().

**Sources:** [packages/ltx-trainer/scripts/process_videos.py:3-13]()

---

## Processing Pipeline Overview

The pipeline follows a multi-stage transformation from raw media files to training-ready latent tensors. It supports both videos and images, with optional audio extraction.

### Code-to-System Mapping: Data Flow

The following diagram maps the logical data flow to specific classes and functions within the `ltx-trainer` package.

```mermaid
graph TB
    subgraph Input["Input Files"]
        MetadataFile["Metadata File<br/>(CSV/JSON/JSONL)"]
        VideoFiles["Video/Image Files<br/>Various formats"]
    end
    
    subgraph MediaDataset["MediaDataset Class [process_videos.py]"]
        LoadPaths["_load_video_paths()<br/>Load file paths from metadata"]
        FilterValid["_filter_valid_videos()<br/>Check min frame requirements"]
        GetBucket["_get_resolution_bucket_for_item()<br/>Match to nearest bucket"]
        ResizeCrop["_resize_and_crop()<br/>Bicubic resize + crop"]
        ExtractAudio["_extract_audio()<br/>_load_audio_from_file()"]
    end
    
    subgraph Encoding["VAE Encoding Logic"]
        CheckTiling{"vae_tiling<br/>enabled?"}
        StandardEncode["encode_video()<br/>Direct VAE encoding"]
        TiledEncode["tiled_encode_video()<br/>512x512 tiles<br/>128px overlap"]
        AudioEncode["encode_audio()<br/>waveform->mel->latents"]
    end
    
    subgraph Output["Output Files"]
        VideoLatents["latents/<br/>video_latents.pt<br/>[C,F',H',W']"]
        AudioLatents["audio_latents/<br/>audio_latents.pt<br/>[C,T,F]"]
        Metadata["Saved metadata:<br/>num_frames, height,<br/>width, fps, duration"]
    end
    
    MetadataFile --> LoadPaths
    VideoFiles --> LoadPaths
    LoadPaths --> FilterValid
    FilterValid --> GetBucket
    GetBucket --> ResizeCrop
    ResizeCrop --> CheckTiling
    VideoFiles --> ExtractAudio
    
    CheckTiling -->|No| StandardEncode
    CheckTiling -->|Yes| TiledEncode
    
    StandardEncode --> VideoLatents
    TiledEncode --> VideoLatents
    ExtractAudio --> AudioEncode
    AudioEncode --> AudioLatents
    
    VideoLatents --> Metadata
    AudioLatents --> Metadata
```

**Pipeline Stages:**

| Stage | Component | Input | Output |
|-------|-----------|-------|--------|
| 1. Load Metadata | `MediaDataset._load_video_paths()` [packages/ltx-trainer/scripts/process_videos.py:125]() | CSV/JSON/JSONL file | List of video file paths |
| 2. Filter Videos | `MediaDataset._filter_valid_videos()` [packages/ltx-trainer/scripts/process_videos.py:131]() | Video paths | Paths with sufficient frames |
| 3. Bucket Matching | `MediaDataset._get_resolution_bucket_for_item()` [packages/ltx-trainer/scripts/process_videos.py:358-382]() | Video dimensions | Target (F, H, W) bucket |
| 4. Resize & Crop | `MediaDataset._resize_and_crop()` [packages/ltx-trainer/scripts/process_videos.py:384-432]() | Raw video tensor | Resized tensor [C, F, H, W] |
| 5. Video Encoding | `encode_video()` [packages/ltx-trainer/scripts/process_videos.py:609-666]() or `tiled_encode_video()` [packages/ltx-trainer/scripts/process_videos.py:669-821]() | Preprocessed video | Latents [B, C, F', H', W'] |
| 6. Audio Extraction | `MediaDataset._extract_audio()` [packages/ltx-trainer/scripts/process_videos.py:198-210]() | Video file | Waveform [channels, samples] |
| 7. Audio Encoding | `encode_audio()` [packages/ltx-trainer/scripts/process_videos.py:824-871]() | Waveform + sample rate | Latents [C, T, F] |
| 8. Save Latents | `compute_latents()` [packages/ltx-trainer/scripts/process_videos.py:435-607]() | Encoded tensors | .pt files with metadata |

**Sources:** [packages/ltx-trainer/scripts/process_videos.py:83-871]()

---

## Resolution Bucketing

Resolution bucketing enables efficient training with videos of varying aspect ratios and durations by grouping similar videos together. Each bucket is specified as `(frames, height, width)` where height and width must be multiples of 32 (`VAE_SPATIAL_FACTOR` [packages/ltx-trainer/scripts/process_videos.py:62]()) and frames must follow the `8k + 1` pattern (`VAE_TEMPORAL_FACTOR` [packages/ltx-trainer/scripts/process_videos.py:63]()).

### Bucket Matching Logic

The `_get_resolution_bucket_for_item()` method [packages/ltx-trainer/scripts/process_videos.py:358-382]() uses a lexicographic distance function to assign a video to the optimal bucket.

```mermaid
graph TB
    subgraph Matching["Bucket Matching [MediaDataset._get_resolution_bucket_for_item]"]
        VideoInput["Input Video<br/>[C, F, H, W]"]
        FilterBuckets["Filter buckets where<br/>bucket_frames <= video_frames"]
        DistanceFunc["distance() lambda<br/>Lexicographic key:<br/>1. aspect ratio diff (log scale)<br/>2. -bucket_frames (prefer more)<br/>3. -(bucket_H * bucket_W) (prefer larger)"]
        NearestBucket["Nearest bucket<br/>(target_F, target_H, target_W)"]
    end
    
    subgraph Resizing["Resize & Crop [MediaDataset._resize_and_crop]"]
        CalcAspect["Calculate aspect ratios:<br/>current_AR = W/H<br/>target_AR = target_W/target_H"]
        ResizeDecision{"current_AR > target_AR?"}
        ScaleByHeight["Scale by height:<br/>new_W = W * target_H / H"]
        ScaleByWidth["Scale by width:<br/>new_H = H * target_W / W"]
        ApplyResize["resize() with<br/>InterpolationMode.BICUBIC"]
        CropMode{"reshape_mode?"}
        CenterCrop["Center crop:<br/>top = delta_h // 2<br/>left = delta_w // 2"]
        RandomCrop["Random crop:<br/>top = random(0, delta_h)<br/>left = random(0, delta_w)"]
        FinalCrop["crop() to exact<br/>(target_H, target_W)"]
    end

    VideoInput --> FilterBuckets
    FilterBuckets --> DistanceFunc
    DistanceFunc --> NearestBucket
    NearestBucket --> CalcAspect
    CalcAspect --> ResizeDecision
    ResizeDecision -->|Yes| ScaleByHeight
    ResizeDecision -->|No| ScaleByWidth
    ApplyResize --> CropMode
    CropMode -->|center| CenterCrop
    CropMode -->|random| RandomCrop
```

**Bucket Distance Criteria:**
1. **Primary:** Minimize aspect ratio difference in log scale: `abs(math.log(w / h) - math.log(bucket_w / bucket_h))` [packages/ltx-trainer/scripts/process_videos.py:368]().
2. **Secondary:** Prefer buckets with more frames: `-bucket_f` [packages/ltx-trainer/scripts/process_videos.py:369]().
3. **Tertiary:** Prefer buckets with larger spatial area: `-(bucket_h * bucket_w)` [packages/ltx-trainer/scripts/process_videos.py:370]().

**Sources:** [packages/ltx-trainer/scripts/process_videos.py:358-382](), [packages/ltx-trainer/scripts/process_videos.py:384-432]()

---

## MediaDataset Class

The `MediaDataset` class [packages/ltx-trainer/scripts/process_videos.py:83-433]() implements the PyTorch `Dataset` interface for loading and preprocessing videos and images. It handles multiple input formats and performs on-the-fly resizing, cropping, and audio extraction.

### Key Implementation Details

- **Path Loading:** Supports CSV, JSON, and JSONL formats via `_load_video_paths()` [packages/ltx-trainer/scripts/process_videos.py:125]().
- **Filtering:** `_filter_valid_videos()` [packages/ltx-trainer/scripts/process_videos.py:131]() uses `get_video_frame_count()` [packages/ltx-trainer/src/ltx_trainer/video_utils.py:18-42]() to ensure videos meet the minimum frame requirement of at least one bucket.
- **Image Handling:** Images (detected by suffix [packages/ltx-trainer/scripts/process_videos.py:159]()) are processed via `_preprocess_image()` [packages/ltx-trainer/scripts/process_videos.py:278-313](), which adds a singleton frame dimension and sets `fps=1.0`.
- **Temporal Subsampling:** Supports `temporal_subsample_factor` [packages/ltx-trainer/scripts/process_videos.py:122](). When > 1, it keeps frame 0 and then takes every Nth frame to align with VAE temporal requirements.

**Sources:** [packages/ltx-trainer/scripts/process_videos.py:83-313](), [packages/ltx-trainer/src/ltx_trainer/video_utils.py:18-42]()

---

## Video Encoding

Video encoding transforms preprocessed video tensors into latent representations using the Video VAE encoder.

### Tiled Encoding for Memory Efficiency

For high-resolution videos that exceed VRAM, `tiled_encode_video()` [packages/ltx-trainer/scripts/process_videos.py:669-821]() implements spatial tiling.

- **Tile Parameters:** `DEFAULT_TILE_SIZE = 512` [packages/ltx-trainer/scripts/process_videos.py:69]() and `DEFAULT_TILE_OVERLAP = 128` [packages/ltx-trainer/scripts/process_videos.py:70]().
- **Feathering:** Uses a linear feathering mask [packages/ltx-trainer/scripts/process_videos.py:757-780]() to blend overlapping regions.
- **Normalization:** The accumulated latents are divided by a `weight_mask` [packages/ltx-trainer/scripts/process_videos.py:812]() to ensure consistent brightness/values across tile boundaries.

**Sources:** [packages/ltx-trainer/scripts/process_videos.py:669-821]()

---

## Audio Processing

When `with_audio=True` [packages/ltx-trainer/scripts/process_videos.py:101](), the pipeline extracts audio tracks and encodes them using the `AudioVAE`.

### Audio Extraction and Alignment

Audio is extracted using `_load_audio_from_file()` called within `_extract_audio()` [packages/ltx-trainer/scripts/process_videos.py:198-210]() and aligned with the video duration:
1. **Target Duration:** Calculated as `media_tensor.shape[1] / fps` [packages/ltx-trainer/scripts/process_videos.py:171]().
2. **Trimming/Padding:** The waveform is trimmed or zero-padded to match the `target_duration` [packages/ltx-trainer/scripts/process_videos.py:206-207]().

### Latent Encoding

Audio latents are produced via `encode_audio()` [packages/ltx-trainer/scripts/process_videos.py:824-871]():
1. **Mel Spectrogram:** The `AudioProcessor.waveform_to_mel()` [packages/ltx-trainer/scripts/process_videos.py:840]() method converts the waveform to a mel-scaled spectrogram.
2. **VAE Pass:** The `audio_vae_encoder` [packages/ltx-trainer/scripts/process_videos.py:846]() compresses the spectrogram into latents with `AUDIO_LATENT_CHANNELS = 8` [packages/ltx-trainer/scripts/process_videos.py:66]() and `AUDIO_FREQUENCY_BINS = 16` [packages/ltx-trainer/scripts/process_videos.py:67]().

**Sources:** [packages/ltx-trainer/scripts/process_videos.py:198-210](), [packages/ltx-trainer/scripts/process_videos.py:824-871]()

---

## Scene Detection

The script `packages/ltx-trainer/src/ltx_trainer/utils/split_scenes.py` provides utility for scene detection using `PySceneDetect`.

- **`get_scene_list(video_path, threshold=27.0)`**: Uses `ContentDetector` to identify frame indices where hard cuts occur.
- **`split_video_into_scenes(video_path, threshold=27.0)`**: Returns a list of tuples `(start_frame, end_frame)` for each detected scene.

**Sources:** [packages/ltx-trainer/src/ltx_trainer/video_utils.py:1-42]() (for video reading logic used in splitting).

---

## Output Format

The script saves encoded latents as `.pt` files containing a dictionary of tensors and metadata.

| Modality | File Path Pattern | Key Contents |
| :--- | :--- | :--- |
| **Video** | `latents/{rel_path}.pt` | `latents` [C, F, H, W], `num_frames`, `height`, `width`, `fps` |
| **Audio** | `audio_latents/{rel_path}.pt` | `latents` [C, T, F], `num_time_steps`, `frequency_bins`, `duration` |

**Sources:** [packages/ltx-trainer/scripts/process_videos.py:548-606]()

---

