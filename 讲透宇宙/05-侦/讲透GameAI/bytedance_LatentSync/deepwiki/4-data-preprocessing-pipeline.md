<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/LatentSync · page 4 Data Preprocessing Pipeline · fetched 2026-11-12 -->

# Data Preprocessing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data_processing_pipeline.sh
- preprocess/affine_transform.py
- preprocess/filter_visual_quality.py
- preprocess/sync_av.py

</details>



## Introduction

The Data Preprocessing Pipeline is a critical component of the LatentSync system, responsible for preparing high-quality training data for lip-synchronization models. This document explains the comprehensive process for transforming raw video datasets into well-synchronized, high-resolution, and visually appealing training samples.

For information about how the processed data is used in training, see [Training](#5).

## Pipeline Overview

The preprocessing pipeline consists of sequential filtering and transformation steps that prepare raw video data for training. Each step is implemented as a multi-GPU processing module:

**Core Processing Pipeline**
```mermaid
flowchart TD
    RawVideos["Raw Video Dataset"] --> FilterHighRes["filter_high_resolution.py"]
    FilterHighRes --> DetectShot["detect_shot.py"]
    DetectShot --> AffineTransform["affine_transform_multi_gpus()"]
    AffineTransform --> SyncAV["sync_av_multi_gpus()"]
    SyncAV --> FilterQuality["filter_visual_quality_multi_gpus()"]
    FilterQuality --> HighQualityVideos["high_visual_quality/"]
    
    subgraph "Face Processing"
        VideoProcessor["VideoProcessor.affine_transform_video()"]
        InsightFace["InsightFace Landmarks"]
    end
    
    subgraph "Sync Evaluation"
        SyncNetEval["SyncNetEval"]
        SyncNetDetector["SyncNetDetector"]
        syncnet_eval["syncnet_eval()"]
    end
    
    subgraph "Quality Assessment"
        HyperNet["HyperNet"]
        TargetNet["TargetNet"]
        HyperIQA["HyperIQA Score >= 40"]
    end
    
    AffineTransform --> VideoProcessor
    VideoProcessor --> InsightFace
    
    SyncAV --> SyncNetEval
    SyncAV --> SyncNetDetector
    SyncAV --> syncnet_eval
    
    FilterQuality --> HyperNet
    FilterQuality --> TargetNet
    FilterQuality --> HyperIQA
```

Sources: [preprocess/affine_transform.py:79-104](), [preprocess/sync_av.py:80-104](), [preprocess/filter_visual_quality.py:105-121]()

## Implementation Components

The pipeline is implemented through several Python modules that handle specific preprocessing tasks. Each module supports multi-GPU processing for efficiency:

**Module Architecture**
```mermaid
flowchart TD
    MainPipeline["data_processing_pipeline.sh"] --> AffineModule["preprocess/affine_transform.py"]
    MainPipeline --> SyncModule["preprocess/sync_av.py"]
    MainPipeline --> QualityModule["preprocess/filter_visual_quality.py"]
    
    AffineModule --> affine_transform_multi_gpus["affine_transform_multi_gpus()"]
    affine_transform_multi_gpus --> VideoProcessor["VideoProcessor"]
    affine_transform_multi_gpus --> combine_video_audio["combine_video_audio()"]
    
    SyncModule --> sync_av_multi_gpus["sync_av_multi_gpus()"]
    sync_av_multi_gpus --> SyncNetEval["SyncNetEval"]
    sync_av_multi_gpus --> SyncNetDetector["SyncNetDetector"]
    sync_av_multi_gpus --> adjust_offset["adjust_offset()"]
    
    QualityModule --> filter_visual_quality_multi_gpus["filter_visual_quality_multi_gpus()"]
    filter_visual_quality_multi_gpus --> HyperNet["HyperNet"]
    filter_visual_quality_multi_gpus --> TargetNet["TargetNet"]
    
    subgraph "Multi-GPU Pattern"
        gather_paths["gather_paths()"]
        split_function["split()"]
        ProcessPool["Process Pool"]
    end
    
    affine_transform_multi_gpus --> gather_paths
    sync_av_multi_gpus --> gather_paths
    filter_visual_quality_multi_gpus --> gather_paths
    
    gather_paths --> split_function
    split_function --> ProcessPool
```

Sources: [preprocess/affine_transform.py:26-36](), [preprocess/sync_av.py:28-39](), [preprocess/filter_visual_quality.py:30-41]()

## Processing Steps

### 1. Filtering High Resolution Videos

This step ensures that faces in videos are of sufficient resolution for training.

**Process:**
1. MediaPipe face detection is applied to sample frames from each video
2. Face bounding box dimensions are measured
3. Videos with face dimensions smaller than the specified resolution (default 256×256) are discarded

**Technical Implementation:**
- The `FaceDetector` class uses MediaPipe's `face_detection` module with a minimum detection confidence of 0.5
- Sample frames (first, middle, and last) are extracted from each video
- Videos are kept only if all sampled frames contain faces of sufficient size

Sources: [preprocess/filter_high_resolution.py:37-70]()

### 2. Scene Detection and Segmentation

This step divides videos into coherent segments based on scene changes.

**Process:**
1. PySceneDetect's content-based detection identifies scene boundaries
2. Videos are split at detected scene changes
3. Each segment is saved as a separate video file

**Technical Implementation:**
- The `detect_shot` function uses PySceneDetect with adaptive detection and a threshold of 2
- Output segments are named using the pattern `{original_name}_shot_{scene_number}`
- This ensures each segment contains a single continuous scene, which is important for training consistency

Sources: [preprocess/detect_shot.py:35-40]()

### 3. Face Alignment and Transformation

The `affine_transform.py` module standardizes face position and orientation using the `VideoProcessor` class from the image processing subsystem.

**Process:**
1. The `VideoProcessor.affine_transform_video()` method detects facial landmarks
2. An affine transformation matrix is computed to align faces to a standard position
3. The transformation is applied to all video frames
4. Audio is preserved and recombined using the `combine_video_audio()` function

**Technical Implementation:**
- The `affine_transform_multi_gpus()` function orchestrates multi-GPU processing
- The `func()` worker function processes video batches on individual GPUs
- FFmpeg is used for audio extraction and video reassembly
- Temporary files are managed in process-specific directories

**Face Alignment Processing Flow**
```mermaid
flowchart TD
    gather_video_paths["gather_video_paths()"] --> split_paths["split()"]
    split_paths --> MultiGPU["Multi-GPU Process Pool"]
    
    subgraph "Worker Process (func)"
        VideoProcessor["VideoProcessor(resolution, device)"]
        VideoProcessor --> affine_transform_video["affine_transform_video()"]
        affine_transform_video --> video_frames["Transformed Frames"]
        video_frames --> combine_video_audio["combine_video_audio()"]
        
        subgraph "Audio Processing"
            ffmpeg_extract["ffmpeg audio extraction"]
            ffmpeg_merge["ffmpeg video + audio merge"]
        end
        
        combine_video_audio --> ffmpeg_extract
        combine_video_audio --> ffmpeg_merge
    end
    
    MultiGPU --> VideoProcessor
```

Sources: [preprocess/affine_transform.py:56-71](), [preprocess/affine_transform.py:38-54](), [preprocess/affine_transform.py:79-104]()

### 4. Audio-Visual Synchronization

The `sync_av.py` module evaluates and corrects audio-visual synchronization using SyncNet models.

**Process:**
1. `SyncNetEval` evaluates synchronization between audio and visual speech
2. `SyncNetDetector` performs face detection for sync evaluation
3. `syncnet_eval()` computes AV offset and confidence score
4. Videos with confidence below threshold (default 3) or offset > 6 frames are discarded
5. `adjust_offset()` corrects timing using FFmpeg for acceptable videos

**Technical Implementation:**
- The `sync_av_multi_gpus()` function manages multi-GPU processing
- SyncNet model is loaded from `checkpoints/auxiliary/syncnet_v2.model`
- Temporary directories store detection results and evaluation outputs
- FFmpeg performs audio track offset adjustment with frame-accurate timing

**Synchronization Processing Flow**
```mermaid
flowchart TD
    func["func(sync_conf_threshold, paths, device_id)"] --> LoadModels["Load SyncNet Models"]
    LoadModels --> SyncNetEval["SyncNetEval(device)"]
    LoadModels --> SyncNetDetector["SyncNetDetector(device)"]
    
    SyncNetEval --> syncnet_eval["syncnet_eval()"]
    SyncNetDetector --> syncnet_eval
    
    syncnet_eval --> av_offset["av_offset"]
    syncnet_eval --> conf["confidence"]
    
    av_offset --> ThresholdCheck{"conf >= threshold &\nabs(offset) <= 6"}
    conf --> ThresholdCheck
    
    ThresholdCheck -->|Pass| OffsetCheck{"offset == 0?"}
    ThresholdCheck -->|Fail| Discard["Discard Video"]
    
    OffsetCheck -->|Yes| shutil_copy["shutil.copy()"]
    OffsetCheck -->|No| adjust_offset["adjust_offset()"]
    
    adjust_offset --> ffmpeg["ffmpeg -itsoffset"]
    shutil_copy --> OutputVideo["Synced Video"]
    ffmpeg --> OutputVideo
```

Sources: [preprocess/sync_av.py:47-72](), [preprocess/sync_av.py:42-44](), [preprocess/sync_av.py:80-104]()

### 5. Visual Quality Assessment

The `filter_visual_quality.py` module filters videos based on perceptual quality using HyperIQA models.

**Process:**
1. `read_video()` extracts sample frames (first, middle, last) from each video
2. `HyperNet` generates network parameters for quality assessment
3. `TargetNet` produces quality scores (0-100 scale, higher is better)
4. Videos with scores below threshold (default 40) are kept for training
5. `shutil.copy()` preserves high-quality videos to the output directory

**Technical Implementation:**
- The `filter_visual_quality_multi_gpus()` function manages multi-GPU processing
- HyperIQA model is loaded from `checkpoints/auxiliary/koniq_pretrained.pkl`
- Sample frames undergo torchvision transforms (CenterCrop, Normalize)
- Quality prediction uses the mean score across sample frames

**Quality Assessment Processing Flow**
```mermaid
flowchart TD
    func["func(paths, device_id)"] --> LoadModel["Load HyperNet Model"]
    LoadModel --> koniq_pretrained["koniq_pretrained.pkl"]
    
    func --> ProcessVideo["Process Video"]
    ProcessVideo --> read_video["read_video()"]
    read_video --> SampleFrames["Sample Frames:\nfirst, middle, last"]
    
    SampleFrames --> torchvision_transforms["torchvision.transforms"]
    torchvision_transforms --> CenterCrop["CenterCrop(224)"]
    torchvision_transforms --> Normalize["Normalize(ImageNet)"]
    
    Normalize --> HyperNet["HyperNet(frames)"]
    HyperNet --> paras["Network Parameters"]
    
    paras --> TargetNet["TargetNet(paras)"]
    TargetNet --> target_in_vec["paras['target_in_vec']"]
    target_in_vec --> pred["Quality Prediction"]
    
    pred --> mean_score["pred.mean().item()"]
    mean_score --> QualityThreshold{"score >= 40?"}
    
    QualityThreshold -->|Yes| shutil_copy["shutil.copy()"]
    QualityThreshold -->|No| Discard["Discard Video"]
    
    shutil_copy --> HighQualityOutput["high_visual_quality/"]
```

Sources: [preprocess/filter_visual_quality.py:56-97](), [preprocess/filter_visual_quality.py:44-53](), [preprocess/filter_visual_quality.py:59-72]()

## Pipeline Configuration

The pipeline can be configured through the `data_processing_pipeline.sh` script with the following parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `total_num_workers` | Total number of worker processes | 96 |
| `per_gpu_num_workers` | Number of processes per GPU | 12 |
| `resolution` | Target resolution for face detection and alignment | 256 |
| `sync_conf_threshold` | Minimum sync confidence score | 3 |
| `temp_dir` | Directory for temporary files | temp |
| `input_dir` | Directory containing raw input videos | (required) |

Example configuration:

```bash
python -m preprocess.data_processing_pipeline \
    --total_num_workers 96 \
    --per_gpu_num_workers 12 \
    --resolution 256 \
    --sync_conf_threshold 3 \
    --temp_dir temp \
    --input_dir /path/to/your/raw/videos
```

Sources: [data_processing_pipeline.sh:1-9]()

## Multi-GPU Processing Pattern

All preprocessing modules follow a consistent multi-GPU processing pattern for efficient large-scale video processing:

**Common Multi-GPU Architecture:**

| Component | Function | Purpose |
|-----------|----------|---------|
| `gather_paths()` | Path collection | Recursively collect all video file paths |
| `split()` | Workload distribution | Divide paths across GPU workers |
| `Process` | Worker processes | Individual GPU processing instances |
| `torch.cuda.device_count()` | GPU detection | Determine available GPU resources |

**Multi-GPU Processing Implementation**
```mermaid
flowchart TD
    InputDir["Input Directory"] --> gather_paths["gather_paths()"]
    gather_paths --> GlobalPaths["Global paths[] list"]
    
    GlobalPaths --> torch_cuda_device_count["torch.cuda.device_count()"]
    torch_cuda_device_count --> num_devices["num_devices"]
    
    GlobalPaths --> split_function["split(paths, num_workers * num_devices)"]
    split_function --> SplitPaths["Split Path Lists"]
    
    SplitPaths --> ProcessCreation["Process Creation Loop"]
    
    subgraph "Process Creation"
        ProcessCreation --> GPULoop["for i in range(num_devices)"]
        GPULoop --> WorkerLoop["for j in range(num_workers)"]
        WorkerLoop --> ProcessStart["Process(target=func, args=(paths, device_id))"]
        ProcessStart --> ProcessList["processes.append(process)"]
    end
    
    ProcessList --> ProcessJoin["process.join() for all processes"]
    ProcessJoin --> Complete["Processing Complete"]
    
    subgraph "Worker Function Pattern"
        WorkerFunc["func(paths, device_id)"]
        WorkerFunc --> DeviceSetup["device = f'cuda:{device_id}'"]
        WorkerFunc --> ModelLoad["Load Models on GPU"]
        WorkerFunc --> VideoLoop["for video_input, video_output in paths"]
    end
    
    ProcessStart --> WorkerFunc
```

**Implementation Example from `affine_transform.py`:**
- `affine_transform_multi_gpus()` orchestrates the multi-GPU processing
- `split()` function at [preprocess/affine_transform.py:74-76]() divides workload evenly
- Process creation loop at [preprocess/affine_transform.py:94-101]() spawns workers
- Each worker process operates on a specific GPU with dedicated path subset

Sources: [preprocess/affine_transform.py:79-104](), [preprocess/sync_av.py:80-104](), [preprocess/filter_visual_quality.py:105-121](), [preprocess/affine_transform.py:74-76]()

## Fault Tolerance

The pipeline is designed to be fault-tolerant:

1. Each step creates a new output directory, preserving intermediate results
2. If a process is interrupted, it can be resumed without redoing previous steps
3. Error handling is implemented in each processing function to skip problematic videos
4. The directory structure shows progression through the pipeline:
   - `high_resolution/` → `shot/` → `segmented/` → `affine_transformed/` → `av_synced/` → `high_visual_quality/`

Sources: [README.md:144-147]()

## Output Characteristics

After processing, videos in the final `high_visual_quality` directory have the following characteristics:

- Face resolution of at least 256×256 pixels
- Standard video frame rate of 25 FPS
- Audio sample rate of 16000 Hz
- Coherent segments of 5-10 seconds
- Standardized face position and orientation
- Audio-visual synchronization with confidence score ≥ 3
- Visual quality score ≥ 40 on the HyperIQA scale

These processed videos provide high-quality training data for the LatentSync models.

Sources: [README.md:129-140]()

---

