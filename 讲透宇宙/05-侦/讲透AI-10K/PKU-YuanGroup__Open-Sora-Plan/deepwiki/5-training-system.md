<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-YuanGroup/Open-Sora-Plan · page 5 Training System · fetched 2026-11-19 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/T2V.md](docs/T2V.md)
- [opensora/__init__.py](opensora/__init__.py)
- [opensora/sample/caption_refiner.py](opensora/sample/caption_refiner.py)
- [opensora/utils/utils.py](opensora/utils/utils.py)
- [scripts/causalvae/rec_image.sh](scripts/causalvae/rec_image.sh)
- [scripts/text_condition/gpu/sample_t2v_v1_3.sh](scripts/text_condition/gpu/sample_t2v_v1_3.sh)
- [scripts/text_condition/npu/train_t2v_v1_3.sh](scripts/text_condition/npu/train_t2v_v1_3.sh)

</details>



The Training System in Open-Sora-Plan handles the training processes for the various deep learning models that power text-to-video and image-to-video generation. This document explains the architecture, workflows, configurations, and optimizations of the training system. For information about inference and generation, see [Inference System](#6).

## Overview

The Training System manages the complex task of training large diffusion models and variational autoencoders for video generation. It includes components for data processing, model optimization, distributed training, and performance optimization.

```mermaid
flowchart TD
    subgraph "Training System"
        direction TB
        subgraph "Training Workflows"
            T2V["Text-to-Video Training"]
            I2V["Image-to-Video Training"]
            VAE["VAE Training"]
        end
        
        subgraph "Core Components"
            DP["Data Processing"]
            MO["Model Optimization"]
            CP["Checkpointing"]
            MET["Metrics & Logging"]
        end
        
        subgraph "Optimizations"
            DIST["Distributed Training"]
            MP["Mixed Precision"]
            GC["Gradient Checkpointing"]
            EMA["EMA Updates"]
            SP["Sequence Parallelism"]
        end
    end
    
    DATA["Data Pipeline"] --> DP
    DP --> T2V
    DP --> I2V
    DP --> VAE
    
    T2V --> MO
    I2V --> MO
    VAE --> MO
    
    MO --> CP
    MO --> MET
    
    DIST --> MO
    MP --> MO
    GC --> MO
    EMA --> MO
    SP --> MO
    
    CP --> MODELS["Trained Models"]
```

Sources: [opensora/utils/utils.py:72-169](), [scripts/text_condition/npu/train_t2v_v1_3.sh]()

## Training Workflows

The Training System supports three main training workflows, each focused on different components of the video generation pipeline.

### Text-to-Video Training

The text-to-video training workflow teaches diffusion models to generate video content conditioned on text descriptions. It involves:

1. Loading text-video paired data
2. Encoding videos to latent space using a pre-trained VAE
3. Training the diffusion model to predict noise in the latent space
4. Applying conditioning from text embeddings

```mermaid
flowchart LR
    subgraph "Text-to-Video Training"
        direction LR
        DATA["T2V Dataset"] --> PREPROC["Preprocessing"]
        PREPROC --> VAE["VAE Encoder"]
        VAE --> LATENT["Latent Representation"]
        
        TEXT["Text Prompts"] --> TENC["Text Encoder"]
        TENC --> TEMB["Text Embeddings"]
        
        LATENT --> DIFF["Diffusion Training Loop"]
        TEMB --> DIFF
        DIFF --> MODEL["Trained Diffusion Model"]
    end
```

Sources: [docs/T2V.md:58-122](), [scripts/text_condition/npu/train_t2v_v1_3.sh]()

#### Text-to-Video Training Configuration

Training a text-to-video model requires configuring various parameters, including:

| Parameter Category | Key Parameters | Description |
|-------------------|----------------|-------------|
| **Video Properties** | `num_frames`, `max_height`, `max_width` | Controls video duration and resolution |
| **Training Control** | `train_batch_size`, `learning_rate`, `max_train_steps` | Basic training hyperparameters |
| **Model Architecture** | `model`, `text_encoder_name_1`, `ae` | Specifies model architectures to use |
| **Optimizations** | `gradient_checkpointing`, `mixed_precision`, `use_ema` | Performance optimizations |
| **Distributed Training** | `sequence parallelism`, `group_data` | Controls distributed training behavior |
| **Advanced Settings** | `prediction_type`, `snr_gamma`, `rescale_betas_zero_snr` | Fine-tuning of the diffusion process |

Sources: [scripts/text_condition/npu/train_t2v_v1_3.sh](), [docs/T2V.md:65-84]()

### Image-to-Video Training

Image-to-video training teaches models to generate videos conditioned on initial images. This training workflow is structurally similar to text-to-video training but includes additional image conditioning.

### VAE Training

The VAE training workflow teaches models to efficiently compress videos into a latent space and reconstruct them. This is critical for reducing computational requirements during both training and inference of diffusion models.

```mermaid
flowchart LR
    subgraph "VAE Training"
        direction LR
        DATA["Video Frames"] --> ENC["Encoder"]
        ENC --> LATENT["Latent Space"]
        LATENT --> DEC["Decoder"]
        DEC --> RECON["Reconstructed Frames"]
        RECON --> LOSS["Reconstruction Loss"]
        DATA --> LOSS
        LOSS --> OPT["Optimizer"]
        OPT --> ENC
        OPT --> DEC
    end
```

Sources: [scripts/causalvae/rec_image.sh]()

## Training System Architecture

The training system integrates multiple components to facilitate efficient and effective model training:

```mermaid
classDiagram
    class TrainingManager {
        +setup_data_loaders()
        +initialize_models()
        +configure_optimizers()
        +setup_distributed_training()
        +train_loop()
        +save_checkpoints()
    }
    
    class DataModule {
        +load_dataset()
        +setup_samplers()
        +create_dataloaders()
    }
    
    class ModelModule {
        +initialize_model()
        +setup_ema()
        +load_pretrained()
    }
    
    class OptimizationModule {
        +configure_optimizer()
        +setup_lr_scheduler()
        +clip_gradients()
        +update_ema()
    }
    
    class DistributedTrainingModule {
        +setup_distributed()
        +setup_sequence_parallelism()
        +synchronize_parameters()
    }
    
    TrainingManager --> DataModule
    TrainingManager --> ModelModule
    TrainingManager --> OptimizationModule
    TrainingManager --> DistributedTrainingModule
```

Sources: [opensora/utils/utils.py:72-169](), [opensora/utils/utils.py:271-307](), [scripts/text_condition/npu/train_t2v_v1_3.sh]()

## Data Processing for Training

The training system requires properly formatted data for effective training. For text-to-video models, this means paired text captions and video sequences.

### Data Format

Data is specified in a `data.txt` file with each line containing the data root and annotation file path:

```
/path/to/data_root_1,/path/to/data_json_1.json
/path/to/data_root_2,/path/to/data_json_2.json
```

Video annotation files include:
- Path to video file
- Text captions
- Resolution information
- Frame count and FPS
- Optional aesthetic ratings and crop information

Sources: [docs/T2V.md:2-56]()

### Data Processing Pipeline

```mermaid
flowchart TD
    subgraph "Data Processing Pipeline"
        DATA_TXT["data.txt File"] --> DATASET["T2V Dataset Class"]
        DATASET --> SAMPLER["LengthGroupedSampler"]
        SAMPLER --> LOADER["DataLoader"]
        LOADER --> BATCH["Training Batch"]
        BATCH --> PREPROC["Preprocess Batch"]
        PREPROC --> VAE["Encode to Latent"]
        PREPROC --> TEXT_ENC["Encode Text"]
        VAE --> TRAIN["Training Step"]
        TEXT_ENC --> TRAIN
    end
```

Sources: [docs/T2V.md:2-56]()

## Performance Optimizations

The training system includes several optimizations to improve training speed, memory efficiency, and model quality.

### Gradient Checkpointing

Gradient checkpointing trades computation for memory by recomputing intermediate activations during the backward pass rather than storing them.

```python
--gradient_checkpointing
```

Sources: [scripts/text_condition/npu/train_t2v_v1_3.sh:35](), [opensora/utils/utils.py:72-169]()

### Mixed Precision Training

Mixed precision training uses lower precision (FP16 or BF16) where possible to reduce memory usage and increase training speed.

```python
--mixed_precision="bf16"
```

Sources: [scripts/text_condition/npu/train_t2v_v1_3.sh:43](), [opensora/utils/utils.py:188-195]()

### Exponential Moving Average (EMA)

EMA maintains a moving average of model weights, which often results in better generalization and stability.

```python
--use_ema
--ema_start_step 0
--ema_decay 0.9999
```

Sources: [scripts/text_condition/npu/train_t2v_v1_3.sh:48-50](), [opensora/utils/utils.py:271-282]()

### Sequence Parallelism

Sequence parallelism distributes the processing of long sequences across multiple GPUs to enable training with longer video sequences.

```python
--sp_size 8 --train_sp_batch_size 2
```

Sources: [docs/T2V.md:84-85]()

## Distributed Training

The training system supports various distributed training configurations to scale training across multiple GPUs or NPUs.

### Distributed Data Parallel (DDP)

DDP replicates the model across multiple devices and synchronizes gradients during the backward pass.

Sources: [opensora/utils/utils.py:311-344]()

### DeepSpeed Integration

DeepSpeed provides additional optimizations for distributed training, including ZeRO optimization stages.

```python
--config_file scripts/accelerate_configs/deepspeed_zero2_config.yaml
```

Sources: [scripts/text_condition/npu/train_t2v_v1_3.sh:17-18]()

### Hardware Support

The training system supports both NVIDIA GPUs and Huawei NPUs with specialized optimizations for each.

Sources: [scripts/text_condition/npu/train_t2v_v1_3.sh:7-15](), [scripts/text_condition/gpu/sample_t2v_v1_3.sh]()

## Training Progress Monitoring

### Logging and Metrics

The training system logs various metrics to monitor training progress, including:
- Loss values
- Gradient norms
- Learning rates
- Sample generation quality

```python
--report_to="wandb"
```

Sources: [opensora/utils/utils.py:198-239](), [scripts/text_condition/npu/train_t2v_v1_3.sh:44]()

### Checkpointing

Regular checkpointing saves model states to resume training or perform inference.

```python
--checkpointing_steps=500
--resume_from_checkpoint="latest"
```

Sources: [scripts/text_condition/npu/train_t2v_v1_3.sh:45](), [scripts/text_condition/npu/train_t2v_v1_3.sh:51]()

## Advanced Features

### Dynamic Resolution and Duration

The training system supports training with variable video resolutions and durations to improve model generalization.

```python
--drop_short_ratio 0.0
--group_data
```

Sources: [docs/T2V.md:102-123](), [scripts/text_condition/npu/train_t2v_v1_3.sh:54](), [scripts/text_condition/npu/train_t2v_v1_3.sh:61]()

### Caption Refinement

Although primarily used during inference, the caption refiner can be integrated into the training pipeline to improve text conditioning.

Sources: [opensora/sample/caption_refiner.py]()

## Conclusion

The Training System in Open-Sora-Plan provides a comprehensive framework for training diffusion models and VAEs for video generation. It offers flexibility in configuration, extensive optimizations for performance, and support for distributed training across various hardware platforms. By understanding the components and workflows of the training system, developers can effectively train their own models for text-to-video and image-to-video generation.

---

