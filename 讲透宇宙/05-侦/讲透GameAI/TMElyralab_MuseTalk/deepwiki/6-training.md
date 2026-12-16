<!-- source: DeepWiki mcp.deepwiki.com · repo TMElyralab/MuseTalk · page 6 Training · fetched 2026-11-12 -->

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- configs/training/gpu.yaml
- configs/training/preprocess.yaml
- configs/training/stage1.yaml
- configs/training/stage2.yaml
- configs/training/syncnet.yaml
- musetalk/utils/utils.py
- scripts/preprocess.py

</details>



This document explains the training pipeline for MuseTalk, a real-time lip-syncing model. It covers data preparation, the two-stage training strategy, and configuration options for optimizing the training process. For information about inference using a trained model, see [Inference Modes](#4) and [Command Line Interface](#5.1).

## 1. Overview of Training Process

MuseTalk employs a two-stage training strategy to achieve a balance between visual quality and lip-sync accuracy. The first stage focuses on visual quality using single frames, while the second stage enhances temporal consistency and lip synchronization across multiple frames.

```mermaid
flowchart TD
    Video["Source Videos"] --> Preprocess["Data Preprocessing"]
    Audio["Audio Files"] --> Preprocess
    
    Preprocess -->|"Processed\nDataset"| Stage1["Stage 1 Training\n(Single-frame focus)"]
    Stage1 -->|"Pretrained\nModel"| Stage2["Stage 2 Training\n(Multi-frame focus)"]
    
    Stage2 --> FinalModel["Final MuseTalk Model"]
    
    subgraph "Stage 1 Components"
        Stage1 --> L1Loss["L1 Loss"]
        Stage1 -.-> VGGLoss["VGG Perceptual Loss"]
    end
    
    subgraph "Stage 2 Components"
        Stage2 --> AllLosses["Combined Losses"]
        AllLosses --> L1Loss2["L1 Loss"]
        AllLosses --> VGGLoss2["VGG Loss"]
        AllLosses --> GANLoss["GAN Loss"]
        AllLosses --> SyncLoss["Sync Loss"]
    end
```

Sources: [configs/training/stage1.yaml](), [configs/training/stage2.yaml]()

## 2. Data Preparation

Before training, you need to prepare your dataset through a preprocessing pipeline that extracts video frames, detects faces, and generates audio features.

```mermaid
flowchart LR
    subgraph "Input Data"
        Videos["Source Videos"]
    end
    
    subgraph "Preprocessing Steps"
        direction TB
        ConvertFPS["Convert to 25 FPS"]
        Segment["Segment into Clips"]
        ExtractAudio["Extract Audio"]
        AnalyzeFaces["Analyze Faces\n(Detection & Landmarks)"]
        GenerateMeta["Generate Metadata"]
        SplitData["Split Train/Val Sets"]
    end
    
    subgraph "Output Data"
        VideoFrames["Video Frames"]
        AudioFeatures["Audio Features"]
        FaceMeta["Face Metadata"]
        TrainList["Training List"]
        ValList["Validation List"]
    end
    
    Videos --> ConvertFPS
    ConvertFPS --> Segment
    Segment --> ExtractAudio
    Segment --> AnalyzeFaces
    AnalyzeFaces --> GenerateMeta
    GenerateMeta --> SplitData
    
    SplitData --> TrainList
    SplitData --> ValList
    ExtractAudio --> AudioFeatures
    AnalyzeFaces --> FaceMeta
    Segment --> VideoFrames
```

Sources: [scripts/preprocess.py:77-325]()

### 2.1 Running the Preprocessing Script

To prepare your dataset, run the preprocessing script with the appropriate configuration:

```bash
python -m scripts.preprocess --config ./configs/training/preprocess.yaml
```

The preprocessing script performs the following operations:

1. **Convert videos to 25 FPS**: Standardizes all videos to the training frame rate
2. **Segment videos**: Splits videos into fixed-length clips (default: 30 seconds)
3. **Extract audio**: Extracts and converts audio to 16kHz WAV format
4. **Analyze faces**: Detects faces and facial landmarks in each frame
5. **Generate metadata**: Creates JSON files with face locations and landmarks
6. **Split data**: Divides the dataset into training and validation sets

Sources: [scripts/preprocess.py:292-325](), [configs/training/preprocess.yaml]()

### 2.2 Preprocessing Configuration

The preprocessing configuration file (`configs/training/preprocess.yaml`) contains essential parameters for data preparation:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `clip_len_second` | Length of each video clip in seconds | 30 |
| `video_root_raw` | Path to source videos | "./dataset/HDTF/source/" |
| `val_list_hdtf` | List of video IDs for validation | [List of IDs] |
| `video_root_25fps` | Output path for 25 FPS videos | "./dataset/HDTF/video_root_25fps/" |
| `video_audio_clip_root` | Output path for video clips and audio | "./dataset/HDTF/video_audio_clip_root/" |
| `meta_root` | Output path for metadata files | "./dataset/HDTF/meta/" |

Sources: [configs/training/preprocess.yaml]()

## 3. Two-Stage Training Process

MuseTalk employs a two-stage training strategy to balance visual quality and lip-sync accuracy. Each stage has different configurations and objectives.

```mermaid
graph TD
    subgraph "Stage 1: Focus on Visual Quality"
        SingleFrame["Single-frame processing\n(n_sample_frames=1)"]
        HighBatch["High batch size\n(train_bs=32)"]
        BasicLoss["Basic L1 loss\n(visual fidelity)"]
    end
    
    subgraph "Stage 2: Focus on Temporal Coherence"
        MultiFrame["Multi-frame processing\n(n_sample_frames=16)"]
        LowBatch["Low batch size\n(train_bs=2)"]
        AdvancedLoss["Advanced losses\n(GAN + Perceptual + Sync)"]
        GradAcc["Gradient accumulation\n(steps=8)"]
    end
    
    Stage1Out["Stage 1 Model\n(unet.pth)"] --> Stage2In["Stage 2 Input\n(random_init_unet=False)"]
    
    SingleFrame --> Stage1Out
    HighBatch --> Stage1Out
    BasicLoss --> Stage1Out
    
    Stage2In --> MultiFrame
    MultiFrame --> Stage2Out["Final Model"]
    LowBatch --> Stage2Out
    AdvancedLoss --> Stage2Out
    GradAcc --> Stage2Out
```

Sources: [configs/training/stage1.yaml](), [configs/training/stage2.yaml]()

### 3.1 Stage 1: Visual Quality Focus

The first training stage emphasizes visual quality by processing single frames with a high batch size.

To start Stage 1 training:

```bash
sh train.sh stage1
```

Key configuration parameters for Stage 1:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `random_init_unet` | True | Start with randomly initialized weights |
| `data.n_sample_frames` | 1 | Process one frame at a time |
| `data.train_bs` | 32 | Larger batch size for stable training |
| `loss_params.l1_loss` | 1.0 | Primary loss for visual quality |
| `loss_params.vgg_loss` | 0.01 | Secondary perceptual loss |
| `loss_params.gan_loss` | 0 | GAN not used in Stage 1 |
| `loss_params.sync_loss` | 0 | Sync not used in Stage 1 |

Sources: [configs/training/stage1.yaml]()

### 3.2 Stage 2: Temporal Consistency Focus

The second stage enhances temporal consistency and lip synchronization by processing multiple consecutive frames and introducing additional loss functions.

To start Stage 2 training:

```bash
sh train.sh stage2
```

Key configuration parameters for Stage 2:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `random_init_unet` | False | Use Stage 1 model as initialization |
| `data.n_sample_frames` | 16 | Process 16 consecutive frames |
| `data.train_bs` | 2 | Smaller batch size due to memory constraints |
| `solver.gradient_accumulation_steps` | 8 | Accumulate gradients to simulate larger batch |
| `loss_params.l1_loss` | 1.0 | Maintain visual quality |
| `loss_params.vgg_loss` | 0.01 | Perceptual loss |
| `loss_params.gan_loss` | 0.01 | Adversarial training for realism |
| `loss_params.sync_loss` | 0.05 | Ensure good lip synchronization |

Sources: [configs/training/stage2.yaml]()

## 4. Loss Functions

MuseTalk uses multiple loss functions to achieve high-quality lip synchronization:

```mermaid
flowchart TD
    subgraph "Training Loss Components"
        L1["L1 Loss\n(Pixel Reconstruction)"]
        VGG["VGG Loss\n(Perceptual Quality)"]
        GAN["GAN Loss\n(Realism)"]
        FM["Feature Matching Loss\n(Stable GAN Training)"]
        Sync["SyncNet Loss\n(Lip Synchronization)"]
    end
    
    Pred["Predicted Frame"] --> L1
    Target["Target Frame"] --> L1
    
    Pred --> VGG
    Target --> VGG
    
    Pred --> GAN
    
    Pred --> FM
    Target --> FM
    
    Pred --> Sync
    Audio["Audio Features"] --> Sync
```

Sources: [configs/training/stage1.yaml:34-42](), [configs/training/stage2.yaml:34-42]()

### 4.1 L1 Loss

L1 loss measures the pixel-wise absolute difference between generated and target frames, ensuring basic visual fidelity. It is used in both training stages.

### 4.2 VGG Perceptual Loss

VGG perceptual loss compares features extracted from multiple layers of a pretrained VGG network, helping to capture semantic and textural similarities beyond pixel-level comparisons.

### 4.3 GAN Loss and Feature Matching

Used in Stage 2, GAN loss employs adversarial training with a discriminator network to improve realism. Feature matching loss compares intermediate features from the discriminator to achieve more stable GAN training.

### 4.4 Sync Loss

Sync loss uses a pretrained SyncNet model to measure the synchronization between generated lip movements and audio features, ensuring accurate lip-sync quality.

Sources: [configs/training/syncnet.yaml]()

## 5. Hardware Requirements and Performance Optimization

Training MuseTalk is computationally intensive, especially for Stage 2. Here are the GPU memory requirements based on testing with NVIDIA H20 GPUs:

### 5.1 Stage 1 Memory Usage

| Batch Size | Gradient Accumulation | Memory per GPU | Recommendation |
|:----------:|:----------------------:|:--------------:|:--------------:|
| 8          | 1                      | ~32GB          |                |
| 16         | 1                      | ~45GB          |                |
| 32         | 1                      | ~74GB          | ✓              |

### 5.2 Stage 2 Memory Usage

| Batch Size | Gradient Accumulation | Memory per GPU | Recommendation |
|:----------:|:----------------------:|:--------------:|:--------------:|
| 1          | 8                      | ~54GB          |                |
| 2          | 2                      | ~80GB          |                |
| 2          | 8                      | ~85GB          | ✓              |

To adjust the GPU configuration for your hardware, modify the `configs/training/gpu.yaml` file:

```yaml
gpu_ids: "0,1,2,3"  # Specify the GPU IDs to use
num_processes: 4     # Should match the number of GPUs
```

If your GPU memory is limited, you can adjust these parameters in the configuration files:

1. **Reduce batch size**: Lower `data.train_bs` and increase `solver.gradient_accumulation_steps`
2. **Reduce frames per sample**: Lower `data.n_sample_frames` in Stage 2
3. **Enable mixed precision**: Set `solver.mixed_precision` to 'fp16' instead of 'fp32'

Sources: [configs/training/gpu.yaml](), [README.md:396-411]()

## 6. Model Checkpoints and Saving

During training, model checkpoints are saved at regular intervals specified by the `checkpointing_steps` parameter (10000 steps for Stage 1, 2000 steps for Stage 2). The training process automatically manages checkpoints and will delete older ones based on the `total_limit` parameter to save disk space.

The final model from Stage 2 will be saved as `unet.pth` which can be used for inference as described in the [Inference Modes](#4) section.

Sources: [musetalk/utils/utils.py:206-243]()

## 7. Troubleshooting and Common Issues

### 7.1 Out of Memory Errors
If you encounter out of memory errors, try:
- Reducing batch size
- Increasing gradient accumulation steps
- Using fewer GPUs with larger memory rather than more GPUs with limited memory
- Enabling gradient checkpointing (already enabled by default)

### 7.2 Training Instability
If training becomes unstable, particularly in Stage 2 with GAN components:
- Reduce the learning rate (`solver.learning_rate`)
- Adjust the loss weights, particularly reducing `loss_params.gan_loss`
- Ensure the Stage 1 model converged properly before starting Stage 2

Sources: [configs/training/stage1.yaml](), [configs/training/stage2.yaml]()

---

