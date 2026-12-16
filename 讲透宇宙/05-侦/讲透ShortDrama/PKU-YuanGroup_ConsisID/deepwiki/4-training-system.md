<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-YuanGroup/ConsisID · page 4 Training System · fetched 2026-11-12 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- train.py
- train_multi_rank.sh
- train_single_rank.sh

</details>



This document provides comprehensive information about the training system for ConsisID, which enables fine-tuning or training from scratch the identity-preserving text-to-video generation model. For information about inference and usage of a trained model, see [Inference](#5).

## Overview

The ConsisID training system supports both single-GPU and multi-GPU training configurations, with features for identity preservation training, gradient accumulation, gradient checkpointing, and various optimization strategies. The system is designed to handle video datasets and incorporate face processing for identity preservation.

```mermaid
flowchart TD
    subgraph "Training Initialization"
        A["Configuration Setup"]
        B["Model Loading"]
        C["Face Model Loading"]
        D["Dataset Creation"]
    end

    subgraph "Training Loop"
        E["Data Preparation"]
        F["Face Processing"]
        G["Video Encoding"]
        H["Model Forward Pass"]
        I["Loss Calculation"]
        J["Optimization Step"]
        K["Validation"]
        L["Checkpointing"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K --> L
    L --> E
```

Sources: [train.py:290-1247](). [train_single_rank.sh:1-89](). [train_multi_rank.sh:1-89]().

## Training Configuration

ConsisID supports two primary training modes: single-rank training for single GPU setups and multi-rank training for distributed training across multiple GPUs.

### Single-GPU Training

To run training on a single GPU, use the `train_single_rank.sh` script which configures the environment variables and launches the training process:

```mermaid
flowchart LR
    A["train_single_rank.sh"] -->|"Launches"| B["train.py"]
    B -->|"Loads"| C["Model"]
    B -->|"Configures"| D["Accelerator"]
    B -->|"Creates"| E["Dataset"]
    B -->|"Runs"| F["Training Loop"]
```

Sources: [train_single_rank.sh:1-89](). [train.py:290-350]().

### Multi-GPU Training

For distributed training across multiple GPUs, use the `train_multi_rank.sh` script which configures distributed training:

```mermaid
flowchart LR
    A["train_multi_rank.sh"] -->|"Launches"| B["accelerate launch"]
    B -->|"Using"| C["accelerate_config_machine_multi.yaml"]
    C -->|"Initializes"| D["Distributed Environment"]
    D -->|"Launches"| E["train.py"]
    E -->|"Creates"| F["DistributedDataParallel"]
    F -->|"Runs"| G["Synchronized Training Loop"]
```

Sources: [train_multi_rank.sh:1-89](). [train.py:318-324]().

## Model Initialization

During training initialization, the system loads and configures several components:

1. **Transformer Model**: The core `ConsisIDTransformer3DModel` is loaded from a pretrained checkpoint or initialized from scratch
2. **Text Encoder**: T5EncoderModel for processing text prompts
3. **VAE**: AutoencoderKLCogVideoX for encoding videos into latent space
4. **Face Models**: Optional models for identity preservation

```mermaid
flowchart TD
    A["Model Initialization"]
    A -->|"Load Transformer"| B["ConsisIDTransformer3DModel"]
    A -->|"Load Text Encoder"| C["T5EncoderModel"]
    A -->|"Load VAE"| D["AutoencoderKLCogVideoX"]
    
    subgraph "Face Models (Optional)"
        E["FaceRestoreHelper"]
        F["EVA02-CLIP-L-14-336"]
        G["FaceAnalysis"]
    end
    
    A -->|"If is_train_face"| E
    A -->|"If is_train_face"| F
    A -->|"If is_train_face"| G
    
    H["EMA (Optional)"]
    A -->|"If use_ema"| H
```

Sources: [train.py:357-488](). [train_single_rank.sh:72-74](). [train_multi_rank.sh:72-74]().

## Dataset and Data Loading

The `ConsisID_Dataset` class handles the loading and preprocessing of training data:

```mermaid
flowchart LR
    A["ConsisID_Dataset"] -->|"Loads"| B["Video Data"]
    A -->|"Processes"| C["Video Frames"]
    A -->|"Extracts"| D["Face Information"]
    
    E["DataLoader"] -->|"Batches"| A
    E -->|"Uses"| F["Custom Sampler"]
    F -->|"Random or Sequential"| G["Sampling Strategy"]
    
    H["train.py"] -->|"Creates"| A
    H -->|"Configures"| E
```

The dataset can be configured with multiple parameters:

| Parameter | Description |
|-----------|-------------|
| `instance_data_root` | Path to the training data |
| `height` / `width` | Resolution of video frames |
| `max_num_frames` | Maximum number of frames per video |
| `sample_stride` | Frame sampling interval |
| `skip_frames_start/end` | Number of frames to skip at video start/end |
| `is_train_face` | Whether to train with face identity preservation |
| `is_single_face` | Whether to focus on a single face per video |
| `miss_tolerance` | Maximum number of frames where face can be missing |
| `min_distance` | Minimum distance between sampled frames |

Sources: [train.py:672-707](). [train_single_rank.sh:32-59](). [train_multi_rank.sh:32-59]().

## Optimization Strategy

ConsisID supports multiple optimization strategies to train effectively across different hardware configurations.

### Optimizer Configuration

The system supports several optimizers:

| Optimizer | Description |
|-----------|-------------|
| `AdamW` | Standard AdamW optimizer (default) |
| `Adam` | Standard Adam optimizer |
| `Prodigy` | Prodigy optimizer for faster convergence |
| `8-bit Adam` | Memory-efficient Adam implementation |

```mermaid
flowchart TD
    A["get_optimizer()"]
    A -->|"args.optimizer='adamw'"| B["torch.optim.AdamW"]
    A -->|"args.optimizer='adam'"| C["torch.optim.Adam"]
    A -->|"args.optimizer='prodigy'"| D["prodigyopt.Prodigy"]
    A -->|"args.use_8bit_adam=True"| E["bitsandbytes.optim.Adam8bit/AdamW8bit"]
    
    subgraph "Parameter Groups"
        F["Face Module Params"]
        G["Transformer Params"]
    end
    
    A -->|"If is_diff_lr"| F
    A -->|"If is_diff_lr"| G
```

Sources: [train.py:183-286](). [train_single_rank.sh:43-47](). [train_multi_rank.sh:43-47]().

### Learning Rate Scheduling

The system supports several learning rate schedulers:

```mermaid
flowchart LR
    A["LR Scheduler"] -->|"cosine"| B["Cosine Decay"]
    A -->|"cosine_with_restarts"| C["Cosine with Restarts"]
    A -->|"linear"| D["Linear Decay"]
    A -->|"constant"| E["Constant LR"]
    A -->|"constant_with_warmup"| F["Constant with Warmup"]
    
    G["Warmup Steps"] --> A
    H["Total Steps"] --> A
```

Sources: [train.py:716-733](). [train_single_rank.sh:39-42](). [train_multi_rank.sh:39-42]().

### Advanced Training Features

The system includes several techniques to optimize the training process:

1. **Gradient Checkpointing**: Trades computation for memory by not storing all activations
2. **Gradient Accumulation**: Accumulates gradients over multiple batches before updating weights
3. **Mixed Precision Training**: Uses lower precision (fp16/bf16) to speed up training
4. **EMA**: Exponential Moving Average of model weights for more stable results
5. **LoRA**: Low-Rank Adaptation for parameter-efficient fine-tuning

Sources: [train.py:491-500](). [train_single_rank.sh:30-49](). [train_multi_rank.sh:30-49]().

## Face Processing for Identity Preservation

A key feature of ConsisID is its ability to preserve identity across generated videos. This requires specialized face processing during training:

```mermaid
flowchart TD
    A["Face Processing Pipeline"]
    A -->|"Detect Faces"| B["FaceRestoreHelper"]
    B -->|"Extract Landmarks"| C["Face Landmarks"]
    
    A -->|"Extract Features"| D["EVA02-CLIP Visual Features"]
    A -->|"Extract ID Embedding"| E["InsightFace Embedding"]
    
    F["Process Face Embeddings"] --> G["id_cond"]
    F --> H["id_vit_hidden"]
    F --> I["kps_cond (Optional)"]
    
    A --> F
```

During training, face information is extracted from input frames and used to condition the model generation process, allowing it to maintain consistent identity between reference images and generated videos.

Sources: [train.py:918-1066](). [train_single_rank.sh:72-78](). [train_multi_rank.sh:72-78]().

## Training Loop

The main training loop processes batches of data, computes losses, and updates model parameters:

```mermaid
sequenceDiagram
    participant D as DataLoader
    participant FP as Face Processor
    participant V as VAE
    participant T as Transformer
    participant O as Optimizer
    
    loop For each epoch
        D->>FP: Batch of videos & face images
        FP->>FP: Process face embeddings
        FP->>V: Encode videos & faces
        V->>T: Video latents & face condition
        T->>T: Predict noise residual
        T->>T: Calculate loss
        T->>O: Backpropagate & update weights
        
        alt Validation interval
            T->>T: Generate validation videos
        end
        
        alt Checkpointing interval
            T->>T: Save checkpoint
        end
    end
```

The training process involves several key steps:

1. **Data Preparation**: Load a batch of videos and process face images
2. **Face Embedding Extraction**: Extract identity features from face images
3. **Video Encoding**: Encode video frames into latent space using VAE
4. **Noise Addition**: Add noise to latents according to the diffusion schedule
5. **Model Forward Pass**: Run the transformer to predict the noise residual
6. **Loss Calculation**: Compute the weighted MSE loss (optionally masked)
7. **Optimization**: Backpropagate gradients and update model weights
8. **Validation & Checkpointing**: Periodically generate sample videos and save checkpoints

Sources: [train.py:886-1299](). [train.py:80-180]().

## Validation and Checkpointing

The training system includes validation during training to visualize progress and checkpointing to save model states:

```mermaid
flowchart TD
    A["Training Loop"]
    A -->|"At validation_epochs"| B["log_validation()"]
    B -->|"Generate Videos"| C["Sample Videos"]
    C -->|"Export"| D["MP4 Files"]
    D -->|"Log to"| E["WandB"]
    
    A -->|"At checkpointing_steps"| F["Save Checkpoint"]
    F -->|"Save"| G["Transformer Weights"]
    F -->|"Save"| H["EMA Weights (if used)"]
    F -->|"Save"| I["LoRA Weights (if used)"]
    F -->|"Save"| J["Optimizer State"]
    
    K["Resume Training"] -->|"Load from"| F
```

The validation process generates sample videos using the current model state, allowing visual inspection of model progress. Checkpoints are saved at regular intervals to enable resuming training if interrupted.

Sources: [train.py:80-180](). [train.py:525-616](). [train_single_rank.sh:23-29](). [train_multi_rank.sh:23-29]().

## Running Training Jobs

To train the ConsisID model, follow these steps:

1. **Data Preparation**: Prepare your training data following the format expected by ConsisID_Dataset
2. **Configuration**: Configure training parameters in the training script
3. **Launch Training**: Use the appropriate script based on your hardware configuration

For single-GPU training:
```bash
bash train_single_rank.sh
```

For multi-GPU training:
```bash
bash train_multi_rank.sh
```

The key parameters to configure include:
- Model paths (`MODEL_PATH`, `CONFIG_PATH`)
- Dataset path (`DATASET_PATH`)
- Output path (`OUTPUT_PATH`)
- Training type (`TYPE`: "i2v" for image-to-video)
- Model parameters (face processing, attention dimensions, etc.)

Sources: [train_single_rank.sh:1-89](). [train_multi_rank.sh:1-89]().

---

