<!-- source: DeepWiki mcp.deepwiki.com · repo yuval-alaluf/restyle-encoder · page 4 Training Pipeline · fetched 2026-11-28 -->

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/mtcnn/mtcnn_pytorch/src/first_stage.py](models/mtcnn/mtcnn_pytorch/src/first_stage.py)
- [options/train_options.py](options/train_options.py)
- [training/coach_restyle_e4e.py](training/coach_restyle_e4e.py)
- [training/coach_restyle_psp.py](training/coach_restyle_psp.py)

</details>



The Training Pipeline is the core process for training the ReStyle encoder models for StyleGAN inversion. This document describes the training workflow, configuration options, and key components used during the training process. For information about inference and using trained models, see [Inference](#5), and for details about the model architectures, see [Model Architecture](#3).

## Overview

The ReStyle training pipeline implements an iterative refinement approach for StyleGAN inversion. The system supports training two types of encoder architectures:

1. ReStyle applied to pSp (Pixel2Style2Pixel)
2. ReStyle applied to e4e (Encoder for Editing)

Each has a dedicated coach that manages the training process with specific optimization strategies.

```mermaid
flowchart TD
    subgraph "ReStyle Training Pipeline"
        A["Training Data"] --> B["Coach"]
        B --> C["Loss Calculation"]
        C --> D["Model Update"]
        D --> E["Validation"]
        E --> B
        
        B --> F["Model Checkpoints"]
        B --> G["TensorBoard Logging"]
        
        subgraph "Coach Types"
            H["coach_restyle_psp.py"]
            I["coach_restyle_e4e.py"]
        end
        
        subgraph "Iterative Refinement"
            J["Average Latent (First Iteration)"] --> K["Forward Pass"]
            K --> L["Previous Output (Next Iteration)"]
            L --> K
        end
    end
```

Sources: [training/coach_restyle_psp.py:21-322](), [training/coach_restyle_e4e.py:24-515](), [README.md:109-218]()

## Coach Architecture

The Coach is the central component that manages the training process. There are two implementations:

1. **ReStyle-pSp Coach**: A simpler implementation focused on basic iterative refinement
2. **ReStyle-e4e Coach**: Extends the basic coach with progressive training and adversarial components

```mermaid
classDiagram
    class Coach {
        +net
        +optimizer
        +train_dataset
        +test_dataset
        +loss_functions
        +train()
        +validate()
        +checkpoint_me()
        +calc_loss()
        +perform_train_iteration_on_batch()
    }
    
    class pSpCoach {
        +perform_train_iteration_on_batch()
        +configure_optimizers()
    }
    
    class e4eCoach {
        +discriminator
        +discriminator_optimizer
        +train_discriminator()
        +check_for_progressive_training_update()
        +perform_train_iteration_on_batch()
        +configure_optimizers()
    }
    
    Coach <|-- pSpCoach
    Coach <|-- e4eCoach
```

Sources: [training/coach_restyle_psp.py:21-30](), [training/coach_restyle_e4e.py:24-34]()

## Training Process

The training process consists of the following key steps:

1. **Initialization**: Set up model, optimizer, datasets, and logging
2. **Training Loop**: Process batches until max_steps is reached
3. **Iteration**: Perform multiple forward passes per batch with iterative refinement
4. **Validation**: Periodically validate on test data
5. **Checkpointing**: Save model at regular intervals and when best performance is achieved

### Iterative Refinement Workflow

The core innovation of ReStyle is its iterative refinement mechanism, which is implemented during the training process:

```mermaid
sequenceDiagram
    participant Input as "Input Image"
    participant Encoder as "ReStyle Encoder"
    participant Generator as "StyleGAN Generator"
    
    Note over Input,Generator: Iteration 1
    Input->>Encoder: Input Image + Average Image
    Encoder->>Encoder: Compute Latent Code
    Encoder->>Generator: Generate Output Image
    
    Note over Input,Generator: Iterations 2...N
    Input->>Encoder: Input Image + Previous Output
    Encoder->>Encoder: Refine Latent Code
    Encoder->>Generator: Generate Refined Output
    
    Note over Input,Generator: Loss Calculation (After Each Iteration)
    Generator->>Encoder: Calculate Losses
    Encoder->>Encoder: Backward Pass
```

Sources: [training/coach_restyle_psp.py:89-113](), [training/coach_restyle_e4e.py:122-146]()

### Training Loop Implementation

The main training loop handles batch processing, optimization, logging, and checkpointing:

```mermaid
flowchart TD
    A["Start Training"] --> B["Load Batch"]
    B --> C["Zero Gradients"]
    C --> D["Perform Iterations on Batch"]
    D --> E["Optimizer Step"]
    E --> F{"Logging Interval?"}
    F -->|Yes| G["Log Images & Metrics"]
    F -->|No| H{"Validation Interval?"}
    G --> H
    H -->|Yes| I["Validate Model"]
    H -->|No| J{"Save Interval?"}
    I --> K{"Best Model?"}
    K -->|Yes| L["Save Best Checkpoint"]
    K -->|No| J
    J -->|Yes| M["Save Regular Checkpoint"]
    J -->|No| N{"Max Steps?"}
    L --> N
    M --> N
    N -->|Yes| O["End Training"]
    N -->|No| P["Increment Step"]
    P --> B
```

Sources: [training/coach_restyle_psp.py:115-154](), [training/coach_restyle_e4e.py:148-195]()

## Loss Functions

The training pipeline uses several loss functions that can be configured through command-line arguments:

| Loss Type | Flag | Purpose | Applicable To |
|-----------|------|---------|---------------|
| LPIPS Loss | `--lpips_lambda` | Perceptual similarity | Both |
| ID Loss | `--id_lambda` | Identity preservation for faces | Both |
| L2 Loss | `--l2_lambda` | Pixel-wise reconstruction | Both |
| W-Norm Loss | `--w_norm_lambda` | Latent space regularization | pSp |
| MoCo Loss | `--moco_lambda` | Feature similarity for non-faces | Both |
| Discriminator Loss | `--w_discriminator_lambda` | Adversarial loss | e4e |
| Delta Regularization | `--delta_norm_lambda` | Control latent space distortion | e4e |

Sources: [training/coach_restyle_psp.py:243-271](), [training/coach_restyle_e4e.py:299-335](), [options/train_options.py:43-52]()

## Progressive Training (e4e Only)

The e4e variant implements progressive training, where the complexity of the latent space representation increases during training:

```mermaid
flowchart LR
    subgraph "Progressive Training Stages"
        A["Stage 0: Single w"] --> B["Stage 1: Two w's"]
        B --> C["Stage 2: Four w's"]
        C --> D["..."]
        D --> E["Stage N: Full w+ Space"]
    end
    
    F["Progressive Steps Config"] --> G["Check for Stage Update"]
    G --> H{"Update Needed?"}
    H -->|Yes| I["Update Encoder Stage"]
    H -->|No| J["Continue Training"]
    
    K["Delta Regularization"] --> L["Control Latent Space Distortion"]
```

Sources: [training/coach_restyle_e4e.py:420-433](), [README.md:195-202]()

## Adversarial Training (e4e Only)

The e4e variant includes an adversarial component with a latent code discriminator:

```mermaid
flowchart TD
    A["Encoder Output (W)"] --> B["Latent Discriminator"]
    B --> C["Adversarial Loss"]
    
    D["Random Latent (Z)"] --> E["StyleGAN Mapping Network"]
    E --> F["Real Latent (W)"]
    F --> B
    
    G["Latent Codes Pool"] --> H["Query for Real/Fake Latents"]
    H --> B
    
    subgraph "Discriminator Training"
        I["Train Discriminator"] --> J["R1 Regularization"]
    end
```

Sources: [training/coach_restyle_e4e.py:440-515](), [README.md:195-202]()

## Training Configuration

Training is configured using command-line arguments defined in `options/train_options.py`. Key configuration parameters include:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `--exp_dir` | Output directory | Required |
| `--dataset_type` | Type of dataset | ffhq_encode |
| `--encoder_type` | Type of encoder | BackboneEncoder |
| `--batch_size` | Training batch size | 4 |
| `--learning_rate` | Optimizer learning rate | 0.0001 |
| `--optim_name` | Optimizer (adam or ranger) | ranger |
| `--n_iters_per_batch` | Iterations per batch | 5 |
| `--max_steps` | Maximum training steps | 500000 |
| `--val_interval` | Validation frequency | 1000 |
| `--save_interval` | Checkpoint frequency | None |

Complete training commands for different scenarios are provided in the README:

### pSp Training Example:
```
python scripts/train_restyle_psp.py \
--dataset_type=ffhq_encode \
--encoder_type=BackboneEncoder \
--exp_dir=experiment/restyle_psp_ffhq_encode \
--workers=8 \
--batch_size=8 \
--test_batch_size=8 \
--test_workers=8 \
--val_interval=5000 \
--save_interval=10000 \
--start_from_latent_avg \
--lpips_lambda=0.8 \
--l2_lambda=1 \
--w_norm_lambda=0 \
--id_lambda=0.1 \
--input_nc=6 \
--n_iters_per_batch=5 \
--output_size=1024 \
--stylegan_weights=pretrained_models/stylegan2-ffhq-config-f.pt
```

### e4e Training Example:
```
python scripts/train_restyle_e4e.py \
--dataset_type ffhq_encode \
--encoder_type ProgressiveBackboneEncoder \
--exp_dir=experiment/restyle_e4e_ffhq_encode \
--workers=8 \
--batch_size=8 \
--test_batch_size=8 \
--test_workers=8 \
--start_from_latent_avg \
--lpips_lambda=0.8 \
--l2_lambda=1 \
--delta_norm_lambda 0.0002 \
--id_lambda 0.1 \
--use_w_pool \
--w_discriminator_lambda 0.1 \
--progressive_start 20000 \
--progressive_step_every 2000 \
--input_nc 6 \
--n_iters_per_batch=5 \
--output_size 1024 \
--stylegan_weights=pretrained_models/stylegan2-ffhq-config-f.pt
```

Sources: [options/train_options.py:1-78](), [README.md:154-217]()

## Domain-Specific Configuration

The training pipeline has specific configurations depending on the domain:

1. **Human Facial Domain (FFHQ)**:
   - Uses IRSE-50 backbone via `BackboneEncoder` or `ProgressiveBackboneEncoder`
   - Uses ID loss for identity preservation (`--id_lambda=0.1`)

2. **Non-Facial Domains (Cars, Churches, etc.)**:
   - Uses ResNet34 backbone via `ResNetBackboneEncoder` or `ResNetProgressiveBackboneEncoder`
   - Uses MoCo-based similarity loss (`--moco_lambda=0.5`, `--id_lambda=0`)

Sources: [README.md:206-216]()

## Training Outputs and Monitoring

During training, the following outputs are generated:

1. **Checkpoints**: Saved to `{exp_dir}/checkpoints/`
   - Regular checkpoints at specified intervals
   - Best model based on validation loss

2. **TensorBoard Logs**: Saved to `{exp_dir}/logs/`
   - Loss metrics
   - Sample image reconstructions showing iterative refinement

3. **Sample Outputs**: Visualizations of the training process
   - Input images
   - Target ground truth images
   - Iterative outputs showing progressive improvement

Sources: [training/coach_restyle_psp.py:177-199](), [training/coach_restyle_e4e.py:218-254](), [training/coach_restyle_psp.py:282-314](), [training/coach_restyle_e4e.py:371-403]()

## Validation Process

The validation process evaluates the model on the test dataset:

1. Run the same iterative refinement process as training
2. Calculate all loss metrics without backpropagation
3. Log validation metrics and sample outputs
4. Compare validation loss with best model so far
5. Save checkpoint if new best model is found

Sources: [training/coach_restyle_psp.py:155-200](), [training/coach_restyle_e4e.py:196-254]()

By properly configuring the training pipeline parameters, users can adapt the ReStyle framework to different domains and scenarios, balancing reconstruction quality with editability of the resulting latent codes.

---

