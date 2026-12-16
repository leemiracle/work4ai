<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/sam · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to the SAM (Sharpness-Aware Minimization) research framework, a JAX/Flax-based implementation that enables training neural networks with improved generalization through sharpness-aware optimization. The framework supports training from scratch and fine-tuning on multiple datasets including CIFAR-10/100, ImageNet, SVHN, and Fashion-MNIST using various neural network architectures.

This overview covers the conceptual foundation, system architecture, and key capabilities. For detailed setup instructions, see [Getting Started](#2). For implementation specifics of the core SAM algorithm, see [SAM Optimization Algorithm](#3.2). For model architecture details, see [Model Architectures](#3.3).

## What is Sharpness-Aware Minimization?

SAM is an optimization technique that seeks parameters lying in neighborhoods with uniformly low loss, rather than simply minimizing training loss. This approach finds flatter minima in the loss landscape, leading to improved generalization. The algorithm formulates training as a min-max optimization problem:

```
min_θ max_{||ε||≤ρ} L(θ + ε)
```

Where `ρ` (controlled by the `sam_rho` parameter) defines the neighborhood size for the sharpness-aware perturbation.

**Sources:** [README.md:1-88]()

## System Architecture

The SAM framework consists of four main subsystems that coordinate to provide a complete training and evaluation pipeline:

### High-Level Component Architecture

```mermaid
graph TB
    subgraph "Entry Point"
        train["sam.sam_jax.train.py<br/>main()"]
    end
    
    subgraph "Core Training Engine"
        flax_training["sam_jax.training_utils.flax_training<br/>train()"]
        sam_optimizer["SAMOptimizerWrapper<br/>sam_gradient_transformation()"]
    end
    
    subgraph "Model Management"
        load_model["sam_jax.imagenet_models.load_model<br/>load_model_def()<br/>load_checkpoint()"]
        model_defs["Model Definitions<br/>WideResNet<br/>PyramidNet<br/>EfficientNet"]
    end
    
    subgraph "Dataset Pipeline"
        dataset_source["sam_jax.datasets.dataset_source<br/>get_dataset_source()"]
        augmentations["autoaugment/<br/>AutoAugment<br/>RandAugment"]
    end
    
    subgraph "Output Artifacts"
        checkpoints["Model Checkpoints<br/>optimizer_checkpoint.pkl"]
        tensorboard["TensorBoard Logs<br/>training_curves"]
        figures["Performance Visualizations<br/>figures/sam_wide.png"]
    end
    
    train --> flax_training
    train --> load_model
    train --> dataset_source
    
    flax_training --> sam_optimizer
    load_model --> model_defs
    dataset_source --> augmentations
    
    flax_training --> checkpoints
    flax_training --> tensorboard
    sam_optimizer --> figures
```

**Sources:** [README.md:28-38](), system diagrams provided

### SAM Training Workflow

```mermaid
graph TD
    main_entry["train.py main()"] --> config_parse["Flag Parsing<br/>--dataset --model_name<br/>--sam_rho --num_epochs"]
    
    config_parse --> dataset_init["get_dataset_source()<br/>dataset_source.py"]
    config_parse --> model_init["load_model_def()<br/>load_model.py"]
    config_parse --> optimizer_init["SAM Optimizer Creation<br/>sam_rho parameter"]
    
    dataset_init --> train_loop["flax_training.train()"]
    model_init --> train_loop
    optimizer_init --> train_loop
    
    train_loop --> sam_step["SAM Training Step"]
    sam_step --> first_forward["Forward Pass: L(θ)"]
    first_forward --> grad_compute["∇L(θ) computation"]
    grad_compute --> perturbation["ε = ρ * ∇L(θ) / ||∇L(θ)||"]
    perturbation --> second_forward["Forward Pass: L(θ + ε)"]
    second_forward --> sam_grad["SAM Gradient: ∇L(θ + ε)"]
    sam_grad --> param_update["θ ← θ - η * ∇L(θ + ε)"]
    
    param_update --> checkpoint_save["save_checkpoint()"]
    param_update --> tb_logging["TensorBoard logging"]
    
    checkpoint_save --> train_loop
    tb_logging --> train_loop
```

**Sources:** [README.md:28-38](), system diagrams provided

## Core Capabilities

### Supported Models and Datasets

| Dataset | Image Size | Classes | Supported Models | Training Mode |
|---------|------------|---------|------------------|---------------|
| CIFAR-10 | 32×32 | 10 | WideResNet, PyramidNet | From scratch (1800 epochs) |
| CIFAR-100 | 32×32 | 100 | WideResNet, PyramidNet | From scratch (1800 epochs) |
| SVHN | 32×32 | 10 | WideResNet, PyramidNet | From scratch |
| Fashion-MNIST | 28×28 | 10 | WideResNet | From scratch |
| ImageNet | 224×224 | 1000 | EfficientNet, ResNet | Fine-tuning (10 epochs) |

### Command-Line Interface

The framework is accessed through the main training script with configurable parameters:

```bash
python3 -m sam.sam_jax.train --dataset cifar10 --model_name WideResnet28x10 \
--output_dir /tmp/experiment --image_level_augmentations autoaugment \
--num_epochs 1800 --sam_rho 0.05
```

Key parameters include:
- `sam_rho`: Controls SAM perturbation radius (0.05 for CIFAR, 0.1 for ImageNet)
- `dataset`: Target dataset selection
- `model_name`: Neural network architecture
- `image_level_augmentations`: Augmentation strategy (none, basic, autoaugment, aa-only)

**Sources:** [README.md:28-38]()

### Pre-trained Checkpoints

The framework provides FLAX-compatible checkpoints for EfficientNet variants (B0-B8, L2) with different training configurations:
- Baseline preprocessing
- AutoAugment (AA)
- RandAugment (RA) 
- AdvProp + AA
- NoisyStudent + RA

These checkpoints enable fine-tuning workflows for transfer learning scenarios.

**Sources:** [README.md:46-73]()

## Key Technical Innovations

### SAM Algorithm Implementation

The core innovation lies in the two-step gradient computation implemented in the `sam_gradient_transformation()` function. Unlike standard SGD that minimizes `L(θ)`, SAM minimizes `max_{||ε||≤ρ} L(θ + ε)`, requiring:

1. First forward pass to compute `L(θ)` and `∇L(θ)`
2. Perturbation calculation: `ε = ρ * ∇L(θ) / ||∇L(θ)||`
3. Second forward pass to compute `L(θ + ε)`
4. Final gradient computation: `∇L(θ + ε)` for parameter update

This approach finds parameters in flatter regions of the loss landscape, improving generalization.

### JAX/Flax Integration

The implementation leverages JAX's automatic differentiation and Flax's neural network modules for efficient computation. The training pipeline uses JAX's `jit` compilation and supports multi-GPU/TPU training automatically.

### Modular Augmentation Pipeline

The framework implements a two-stage augmentation system:
1. Image-level augmentations (AutoAugment, basic transformations)
2. Batch-level augmentations (Cutout, Mixup, MixCut)

This modular design allows flexible combination of augmentation strategies across different datasets.

**Sources:** [README.md:1-88](), system diagrams provided

## Output and Visualization

Training produces several artifacts:
- Model checkpoints for resuming training or inference
- TensorBoard logs with training curves and metrics
- Performance comparison visualizations demonstrating SAM's effectiveness

The output directory structure organizes results by hyperparameters including learning rate, weight decay, `sam_rho`, and random seed for reproducible experiments.

**Sources:** [README.md:40-45]()

---

