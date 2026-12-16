<!-- source: DeepWiki mcp.deepwiki.com · repo hpcaitech/Open-Sora · page 5 Training Pipeline · fetched 2026-11-19 -->

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/report_01.md](docs/report_01.md)
- [docs/report_02.md](docs/report_02.md)
- [docs/zh_CN/report_v1.md](docs/zh_CN/report_v1.md)
- [opensora/datasets/pin_memory_cache.py](opensora/datasets/pin_memory_cache.py)
- [opensora/utils/misc.py](opensora/utils/misc.py)

</details>



The Training Pipeline in Open-Sora defines the end-to-end process of training the video generation models. This document explains the data preparation, multi-resolution training strategy, progressive training stages, and optimization techniques employed to efficiently train the ST-DiT (Spatio-Temporal Diffusion Transformer) and VAE (Variational Autoencoder) components of the system. For information about the model architectures themselves, see [Architecture](#2), [Video Compression Network (VAE)](#2.1), and [Spatio-Temporal Diffusion Transformer (ST-DiT)](#2.2).

## Data Processing Pipeline

The data processing pipeline is responsible for preparing high-quality video data for training. It includes several stages from raw video acquisition to training-ready data.

```mermaid
flowchart LR
    RawVideo["Raw Video Data"] --> SceneCutting["Scene Cutting"]
    SceneCutting --> Captioning["Captioning with LLaVA/T5"]
    Captioning --> Scoring["Quality Scoring & Filtering"]
    Scoring --> DatasetCreation["Dataset Creation"]
    
    DatasetCreation --> Metadata["Metadata Storage in Parquet"]
    
    subgraph "Data Quality Filters"
        AestheticFilter["Aesthetic Quality Filter"]
        ContentFilter["Content Appropriateness Filter"]
        DurationFilter["Duration Filter"]
        ResolutionFilter["Resolution Filter"]
    end
    
    Scoring --> AestheticFilter & ContentFilter & DurationFilter & ResolutionFilter
```

Sources: [docs/report_02.md:73-76]()

The Open-Sora team has developed an automatic pipeline for data processing that follows similar principles to the SVD (Stable Video Diffusion) approach. The pipeline consists of:

1. **Scene Cutting**: Videos are segmented into coherent scenes
2. **Captioning**: Using models like LLaVA to generate descriptive captions for each video segment
3. **Quality Scoring & Filtering**: Multiple filtering mechanisms to ensure high-quality data
4. **Dataset Management**: Organizing and storing the processed data efficiently

For Open-Sora 1.1, the training used a dataset with 9.7M videos and 2.6M images for pre-training, and 560K videos and 1.6M images for fine-tuning.

Sources: [docs/report_02.md:77-78]()

## Multi-Resolution Bucketing System

The bucketing system is a core component of the training pipeline that enables efficient training across different video resolutions, aspect ratios, and frame lengths.

```mermaid
flowchart TD
    VideoSample["Input Video Sample"] --> ResolutionCheck["Check Resolution, Frame Count, Aspect Ratio"]
    
    ResolutionCheck --> BucketAllocation["Allocate to Appropriate Bucket"]
    
    subgraph "Bucket System"
        Bucket1["Bucket: 144p, 16 frames, 16:9"]
        Bucket2["Bucket: 240p, 16 frames, 16:9"]
        Bucket3["Bucket: 144p, 32 frames, 16:9"] 
        Bucket4["Bucket: 240p, 32 frames, 16:9"]
        Bucket5["Bucket: 480p, 16 frames, 16:9"]
        Bucket6["Bucket: 480p, 16 frames, 4:3"]
        Bucket7["Bucket: 720p, 8 frames, 16:9"]
        OtherBuckets["...Other Resolution/Frame/Aspect Combinations"]
    end
    
    BucketAllocation --> Bucket1 & Bucket2 & Bucket3 & Bucket4 & Bucket5 & Bucket6 & Bucket7 & OtherBuckets
    
    subgraph "Downsampling Logic"
        KeepProbCheck["Apply Resolution Keep Probability"]
        KeepProbCheck --> KeepOriginal["Keep Original Resolution"] & Downsample["Downsample to Lower Resolution"]
    end
    
    BucketAllocation --> KeepProbCheck
    
    BatchFormation["Form Batches Based on Bucket Configuration"]
    Bucket1 & Bucket2 & Bucket3 & Bucket4 & Bucket5 & Bucket6 & Bucket7 & OtherBuckets --> BatchFormation
    
    BatchFormation --> TrainingLoop["Training Loop"]
```

Sources: [docs/report_02.md:30-46]()

### Bucket Configuration

A bucket is defined as a triplet of `(resolution, num_frame, aspect_ratio)`. The system provides pre-defined aspect ratios for different resolutions that cover most common video aspect ratios.

Each bucket has additional attributes:
- **keep_prob**: The probability of keeping a video at its original resolution (with probability `1-keep_prob` it will be downsampled)
- **batch_size**: The specific batch size for that bucket (allows different batch sizes for different resolution/frame combinations)

This configuration allows:
1. Controlled computational cost through selective downsampling
2. Balanced GPU load through bucket-specific batch sizes
3. Support for multi-stage training by adjusting parameters per stage

Sources: [docs/report_02.md:47-54]()

## Progressive Training Strategy

Open-Sora employs a progressive training strategy where the model is trained in multiple stages, starting with lower resolutions and gradually moving to higher resolutions.

```mermaid
flowchart LR
    subgraph "Progressive Training Stages"
        direction TB
        
        subgraph "Stage 1: Low Resolution"
            Stage1A["Step 1: Image Fine-tuning\n6K steps from PixArt-alpha"]
            Stage1B["Step 2: 144p Video Pretraining\n24K steps with gradient checkpointing"]
            Stage1C["Step 3: 144p Continued Training\n40K steps with smaller batch size"]
            Stage1D["Step 4: 144p Stability Improvement\n17K steps with QK-normalization"]
            
            Stage1A --> Stage1B --> Stage1C --> Stage1D
        end
        
        subgraph "Stage 2: Medium Resolution"
            Stage2["240p and 480p Resolution\n22K steps on all pretraining data"]
        end
        
        subgraph "Stage 3: High Resolution"
            Stage3["480p and 720p Resolution\n4K steps on high-quality data"]
        end
        
        Stage1D --> Stage2 --> Stage3
    end
```

Sources: [docs/report_02.md:92-103]()

### Training Stages Detail

The Open-Sora 1.1 training followed this progressive approach:

1. **Preparation**: Fine-tuning with images of different resolutions from PixArt-alpha-1024 checkpoints (6K steps)
2. **Stage 1**: Low-resolution training in multiple steps
   - Step 1: Pretraining with gradient-checkpointing for 24K steps (4 days on 64 H800 GPUs), mostly 240p resolution
   - Step 2: Continued training with smaller batch size without gradient-checkpointing for 40K steps (2 days), mostly 144p resolution
   - Step 3: Stability improvement with QK-normalization for 17K steps (14 hours), mostly 144p resolution
3. **Stage 2**: Medium-resolution training for 22K steps (1 day), mostly 240p and 480p resolution
4. **Stage 3**: High-resolution training for 4K steps (1 day), mostly 480p and 720p resolution on high-quality data

The entire training process required approximately 9 days on 64 H800 GPUs.

Sources: [docs/report_02.md:94-103]()

## Training Loop Implementation

The training loop includes several key components for handling different resolutions, frame counts, and optimizing performance.

```mermaid
flowchart TD
    Start["Training Loop Start"] --> DataLoading["Data Loading from Bucketed Dataset"]
    DataLoading --> VideoProcessing["Video Processing"]
    VideoProcessing --> TextTokenization["Text Tokenization with T5"]
    
    TextTokenization --> BatchFormation["Batch Formation with Same Resolution"]
    
    BatchFormation --> DiffusionSampling["Diffusion Timestep Sampling"]
    DiffusionSampling --> MaskStrategy["Apply Random Mask Strategy (for I2V/V2V)"]
    
    MaskStrategy --> ForwardPass["Model Forward Pass"]
    ForwardPass --> LossComputation["Loss Computation"]
    LossComputation --> Optimization["Optimization Step"]
    
    Optimization --> Logging["Metrics Logging"]
    Logging --> CheckpointSaving["Checkpoint Saving"]
    
    CheckpointSaving --> EpochEnd{{"Epoch End?"}}
    EpochEnd -- "Yes" --> ResampleBuckets["Resample and Reassign Buckets"]
    EpochEnd -- "No" --> DataLoading
    
    ResampleBuckets --> StageEnd{{"Stage End?"}}
    StageEnd -- "Yes" --> IncreaseResolution["Increase Target Resolution"]
    StageEnd -- "No" --> DataLoading
    
    IncreaseResolution --> DataLoading
```

Sources: [docs/report_01.md:18-21](), [docs/report_02.md:92-103]()

### Memory Management

To handle large video tensors efficiently, the training pipeline includes several memory optimization techniques:

1. **Gradient Checkpointing**: Used in early stages to reduce memory usage at the cost of recomputation
2. **Pin Memory Caching**: Optimizes data transfer between CPU and GPU

```python
class PinMemoryCache:
    # Efficiently manages pinned memory allocation for tensor transfer
    # Reduces overhead of repeatedly allocating and freeing pinned memory
```

Sources: [opensora/datasets/pin_memory_cache.py:7-17]()

### Profiling and Monitoring

The training pipeline includes comprehensive profiling and monitoring tools:

```python
# Timer utilities for performance monitoring
class Timer:
    # Tracks elapsed time with CUDA synchronization

class Timers:
    # Manages multiple timers for different training phases

# Memory tracking functions
def log_cuda_memory(stage):
    # Logs current CUDA memory usage

def log_cuda_max_memory(stage):
    # Logs maximum CUDA memory usage
```

Sources: [opensora/utils/misc.py:259-288](), [opensora/utils/misc.py:43-67]()

## Masked Training for Conditional Generation

In addition to text-to-video generation, Open-Sora supports image-to-video and video-to-video generation through a masking strategy implemented during training.

```mermaid
flowchart TD
    Input["Input Video Frames"] --> MaskStrategy["Apply Random Mask Strategy"]
    
    subgraph "Mask Strategies"
        MaskFirst["Unmask First Frame\n(Image-to-Video)"]
        MaskFirstK["Unmask First K Frames\n(Short Video-to-Video)"]
        MaskLast["Unmask Last Frame\n(Reverse Generation)"]
        MaskRandom["Unmask Random Frames\n(Frame Completion)"]
        MaskFirstLast["Unmask First and Last K Frames\n(Middle Generation)"]
    end
    
    MaskStrategy --> MaskFirst & MaskFirstK & MaskLast & MaskRandom & MaskFirstLast
    
    MaskFirst & MaskFirstK & MaskLast & MaskRandom & MaskFirstLast --> ForwardPass["Model Forward Pass"]
    
    ForwardPass --> Loss["Compute Loss"]
    
    subgraph "Implementation"
        SetTimestepZero["Set Timestep to 0 for Unmasked Frames"]
        KeepTimestepT["Keep Timestep T for Masked Frames"]
    end
    
    MaskStrategy --> SetTimestepZero & KeepTimestepT
```

Sources: [docs/report_02.md:57-67]()

During training, different mask strategies are randomly applied with a certain probability (25% in the final stage of Open-Sora 1.1 training). This teaches the model to handle various conditioning scenarios, enabling:

1. **Image-to-video generation**: By conditioning on the first frame
2. **Video extension**: By conditioning on the first K frames
3. **Frame interpolation**: By conditioning on specific frames
4. **Video-to-video editing**: By conditioning on selected frames

Sources: [docs/report_02.md:60-64]()

## Training Configuration

The training configurations for different stages are stored in separate Python files. These files define the bucket configurations, learning rates, optimization parameters, and other training settings.

| Training Stage | Primary Resolution | Duration (steps) | Batch Size | Key Features |
|----------------|-------------------|------------------|------------|--------------|
| Stage 1 | 144p | 81K total | Varies by bucket | QK-normalization, mask ratio 25% |
| Stage 2 | 240p/480p | 22K | Varies by bucket | Higher resolution, all pretraining data |
| Stage 3 | 480p/720p | 4K | Varies by bucket | Highest resolution, high-quality data only |

Sources: [docs/report_02.md:97-101]()

## Challenges and Limitations

The Open-Sora team identified several limitations in their current training pipeline that inform future improvements:

1. **Generation Failures**: For complex content or long token sequences
2. **Noisy Generation**: Especially for longer videos, potentially due to the lack of a temporal VAE
3. **Time Consistency Issues**: Limited temporal coherence due to insufficient training
4. **Human Generation Quality**: Poor quality for human videos due to limited human data
5. **Aesthetic Quality**: Lower aesthetic scores due to incomplete data filtering
6. **Quality Degradation**: For longer video generation

These limitations are being addressed in ongoing development work.

Sources: [docs/report_02.md:106-114]()

---

