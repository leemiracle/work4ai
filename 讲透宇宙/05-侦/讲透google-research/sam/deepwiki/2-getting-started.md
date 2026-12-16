<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/sam · page 2 Getting Started · fetched 2026-11-24 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [sam_jax/train.py](sam_jax/train.py)

</details>



This document provides practical guidance for setting up and running SAM (Sharpness-Aware Minimization) experiments. It covers command-line usage, configuration options, and basic workflow for training neural networks with the SAM optimization algorithm.

For detailed information about the SAM algorithm implementation, see [SAM Optimization Algorithm](#3.2). For information about supported model architectures and datasets, see [Model Architectures](#3.3) and [Dataset Processing](#3.4).

## Prerequisites and Installation

The SAM framework requires Python 3 with JAX/Flax and TensorFlow dependencies. All required packages are specified in the requirements file.

### System Requirements

| Component | Requirement |
|-----------|-------------|
| Python | 3.x |
| Hardware | GPU/TPU support via JAX |
| Memory | Varies by model and batch size |
| Storage | Space for checkpoints and TensorBoard logs |

### Installation Steps

1. Clone the repository from `https://github.com/google-research/sam`
2. Install dependencies: `pip install -r requirements.txt`
3. Verify JAX can detect available accelerators

**Key Dependencies:**
- `jax==0.2.6` and `jaxlib==0.1.57` for core computation
- `flax==0.2.2` for neural network framework  
- `tensorflow==2.3.1` for data loading and TensorBoard
- `tensorflow-datasets==4.1.0` for dataset management

Sources: [requirements.txt:1-63]()

## Quick Start Example

The simplest way to start training is with a CIFAR-10 experiment using default settings:

```bash
python3 -m sam.sam_jax.train --dataset cifar10 --model_name WideResnet28x10 \
--output_dir /tmp/my_experiment --image_level_augmentations autoaugment \
--num_epochs 1800 --sam_rho 0.05
```

This command trains a WideResNet-28x10 model on CIFAR-10 with SAM optimization (`sam_rho=0.05`) and AutoAugment data augmentation for 1800 epochs.

Sources: [README.md:30-34]()

## Command-Line Interface Architecture

The training system is orchestrated through the main training module with extensive command-line configuration options.

```mermaid
graph TD
    CLI["python3 -m sam.sam_jax.train"] --> main["train.py main()"]
    
    main --> flags_processing["FLAGS processing"]
    flags_processing --> dataset_selection["Dataset Selection"]
    flags_processing --> model_selection["Model Selection"] 
    flags_processing --> training_config["Training Configuration"]
    
    dataset_selection --> dataset_cifar10["dataset_source_lib.Cifar10"]
    dataset_selection --> dataset_cifar100["dataset_source_lib.Cifar100"]
    dataset_selection --> dataset_imagenet["dataset_source_imagenet.Imagenet"]
    dataset_selection --> dataset_svhn["dataset_source_lib.SVHN"]
    dataset_selection --> dataset_fashion["dataset_source_lib.FashionMnist"]
    
    model_selection --> load_imagenet_model["load_imagenet_model.get_model()"]
    model_selection --> load_model["load_model.get_model()"]
    
    training_config --> flax_training["flax_training.train()"]
    
    dataset_cifar10 --> flax_training
    dataset_cifar100 --> flax_training
    dataset_imagenet --> flax_training
    dataset_svhn --> flax_training
    dataset_fashion --> flax_training
    
    load_imagenet_model --> flax_training
    load_model --> flax_training
```

Sources: [sam_jax/train.py:70-177]()

## Essential Configuration Options

The training system accepts numerous command-line flags that control dataset selection, model architecture, training parameters, and augmentation strategies.

### Core Training Flags

| Flag | Options | Description |
|------|---------|-------------|
| `--dataset` | `cifar10`, `cifar100`, `fashion_mnist`, `svhn`, `imagenet` | Dataset selection |
| `--model_name` | `WideResnet28x10`, `Pyramid_ShakeDrop`, `efficientnet-b0` to `efficientnet-l2` | Model architecture |
| `--num_epochs` | Integer (default: 200) | Training duration |
| `--batch_size` | Integer (default: 128) | Global batch size across all devices |
| `--sam_rho` | Float | SAM perturbation radius (0.0 = standard SGD) |

### Data Augmentation Configuration

```mermaid
graph LR
    image_aug["--image_level_augmentations"] --> none_img["none"]
    image_aug --> basic_img["basic"]
    image_aug --> autoaugment_img["autoaugment"]
    image_aug --> aa_only["aa-only"]
    
    batch_aug["--batch_level_augmentations"] --> none_batch["none"]
    batch_aug --> cutout["cutout"] 
    batch_aug --> mixup["mixup"]
    batch_aug --> mixcut["mixcut"]
    
    none_img --> dataset_source["dataset_source creation"]
    basic_img --> dataset_source
    autoaugment_img --> dataset_source
    aa_only --> dataset_source
    
    none_batch --> dataset_source
    cutout --> dataset_source
    mixup --> dataset_source
    mixcut --> dataset_source
```

### Flag Processing and Validation

The system performs device detection and batch size validation before training begins:

```mermaid
graph TD
    flags["Command-line FLAGS"] --> device_check["jax.local_device_count()"]
    device_check --> batch_validation["batch_size % num_devices == 0"]
    batch_validation --> local_batch["local_batch_size = batch_size // num_devices"]
    
    flags --> output_path["output_dir path generation"]
    output_path --> path_components["lr_ + wd_ + rho_ + seed_"]
    path_components --> final_output["final output directory"]
    
    local_batch --> training_start["Training initialization"]
    final_output --> training_start
```

Sources: [sam_jax/train.py:35-68](), [sam_jax/train.py:86-106]()

## Training Output Structure

The training system automatically organizes outputs in a structured directory hierarchy and provides comprehensive logging.

### Output Directory Organization

The system creates organized output directories that include hyperparameter information:

```
/output_dir/
├── lr_{learning_rate}/
│   └── wd_{weight_decay}/
│       └── rho_{sam_rho}/
│           └── seed_{run_seed}/
│               ├── checkpoints/
│               ├── tensorboard_events
│               └── training_logs
```

### TensorBoard Integration

Training metrics are automatically logged for visualization:
- Training and validation loss curves
- Accuracy metrics
- Learning rate schedules  
- SAM-specific metrics (when `sam_rho > 0`)

To view training progress:
```bash
tensorboard --logdir /path/to/output_dir
```

Sources: [sam_jax/train.py:86-96](), [README.md:41-44]()

## Common Training Scenarios

### CIFAR Experiments from Scratch

For CIFAR-10/100 with traditional architectures and long training:

```bash
# WideResNet with SAM and AutoAugment
python3 -m sam.sam_jax.train --dataset cifar10 --model_name WideResnet28x10 \
--num_epochs 1800 --sam_rho 0.05 --image_level_augmentations autoaugment

# PyramidNet with ShakeDrop
python3 -m sam.sam_jax.train --dataset cifar100 --model_name Pyramid_ShakeDrop \
--num_epochs 1800 --sam_rho 0.05 --batch_level_augmentations cutout
```

### ImageNet Fine-tuning

For ImageNet experiments with pre-trained EfficientNet models:

```bash
python3 -m sam.sam_jax.train --dataset imagenet --model_name efficientnet-b0 \
--from_pretrained_checkpoint true \
--efficientnet_checkpoint_path /path/to/checkpoint \
--num_epochs 10 --sam_rho 0.1 --learning_rate 0.1
```

### Baseline Comparisons (No SAM)

To run baseline experiments without SAM optimization:

```bash
python3 -m sam.sam_jax.train --dataset cifar10 --model_name WideResnet28x10 \
--sam_rho 0.0 --num_epochs 1800
```

Sources: [README.md:26-34](), [README.md:67-73]()

## Hardware Considerations

### Multi-Device Training

The system automatically utilizes all available GPUs/TPUs:
- Batch size is distributed across devices
- Global batch size must be divisible by device count
- Training scales automatically with available hardware

### Memory Management

- TensorFlow GPU memory allocation is disabled for JAX compatibility
- Batch size should be adjusted based on available GPU memory
- Checkpointing prevents memory accumulation during long training runs

Sources: [sam_jax/train.py:73-74](), [sam_jax/train.py:101-106](), [README.md:36]()

---

