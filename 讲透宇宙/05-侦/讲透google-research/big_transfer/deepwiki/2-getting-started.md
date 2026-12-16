<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/big_transfer · page 2 Getting Started · fetched 2026-11-24 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [colabs/big_transfer_tf2.ipynb](colabs/big_transfer_tf2.ipynb)

</details>



This page provides quick start instructions for using Big Transfer (BiT) models, including model downloads, basic usage patterns, and interactive examples. This covers the essential steps to begin fine-tuning BiT models on your datasets using any of the three supported frameworks.

For detailed information about specific framework implementations, see [Framework Implementations](#3). For comprehensive installation and dependency management, see [Installation and Dependencies](#8). For advanced training configuration and hyperparameter tuning, see [Command Line Interface and Training](#5).

## Prerequisites

BiT requires Python 3.6 or higher and supports three deep learning frameworks. Choose one framework and install its dependencies:

```bash
# For TensorFlow 2
pip install -r bit_tf2/requirements.txt

# For PyTorch  
pip install -r bit_pytorch/requirements.txt

# For JAX/Flax
pip install -r bit_jax/requirements.txt
```

The system automatically utilizes all available GPUs for training and supports both single-GPU and multi-GPU setups.

**Sources:** [README.md:21-30]()

## Model Selection and Download

BiT provides two pre-trained model families with multiple architecture variants:

| Model Family | Training Dataset | Use Case |
|--------------|------------------|----------|
| BiT-S | ILSVRC-2012 | Standard transfer learning |
| BiT-M | ImageNet-21k | Enhanced performance with larger pre-training |

### Available Architecture Variants

**Quick Start Architecture Selection**

```mermaid
graph TD
    Start["Select BiT Architecture"]
    
    Speed["Prioritize Speed?"]
    Accuracy["Prioritize Accuracy?"]
    Balanced["Balanced Performance?"]
    
    R50x1["R50x1<br/>ResNet-50 × 1<br/>Fastest"]
    R101x1["R101x1<br/>ResNet-101 × 1<br/>Fast"]
    R152x2["R152x2<br/>ResNet-152 × 2<br/>Balanced"]
    R50x3["R50x3<br/>ResNet-50 × 3<br/>High Accuracy"]
    R152x4["R152x4<br/>ResNet-152 × 4<br/>Highest Accuracy"]
    
    Start --> Speed
    Start --> Balanced  
    Start --> Accuracy
    
    Speed --> R50x1
    Speed --> R101x1
    Balanced --> R152x2
    Accuracy --> R50x3
    Accuracy --> R152x4
```

### Model Download Commands

Download models using `wget` with the following pattern:

```bash
# BiT-M (ImageNet-21k pre-trained) - Recommended
wget https://storage.googleapis.com/bit_models/BiT-M-R50x1.npz     # PyTorch/JAX
wget https://storage.googleapis.com/bit_models/BiT-M-R50x1.h5      # TensorFlow 2

# BiT-S (ILSVRC-2012 pre-trained)  
wget https://storage.googleapis.com/bit_models/BiT-S-R50x1.npz     # PyTorch/JAX
wget https://storage.googleapis.com/bit_models/BiT-S-R50x1.h5      # TensorFlow 2
```

Replace `R50x1` with your chosen architecture: `R101x1`, `R152x2`, `R50x3`, or `R152x4`.

**Sources:** [README.md:33-41](), [README.md:63-69]()

## Basic Training Workflow

The following diagram shows the relationship between model files, CLI commands, and framework implementations:

**BiT Training Pipeline Components**

```mermaid
graph LR
    subgraph "Model Storage"
        NPZ["*.npz files<br/>(PyTorch/JAX)"]
        H5["*.h5 files<br/>(TensorFlow 2)"]
    end
    
    subgraph "CLI Entry Points" 
        PyTorchCLI["bit_pytorch.train"]
        JAXCLI["bit_jax.train"] 
        TF2CLI["bit_tf2.train"]
    end
    
    subgraph "Training Modules"
        PyTorchTrain["bit_pytorch/train.py"]
        JAXTrain["bit_jax/train.py"]
        TF2Train["bit_tf2/train.py"]
    end
    
    subgraph "Shared Components"
        BitHyperRule["bit_hyperrule.py<br/>Hyperparameter rules"]
        BitCommon["bit_common.py<br/>Argument parsing"]
    end
    
    NPZ --> PyTorchCLI
    NPZ --> JAXCLI
    H5 --> TF2CLI
    
    PyTorchCLI --> PyTorchTrain
    JAXCLI --> JAXTrain  
    TF2CLI --> TF2Train
    
    BitHyperRule --> PyTorchTrain
    BitHyperRule --> JAXTrain
    BitHyperRule --> TF2Train
    
    BitCommon --> PyTorchTrain
    BitCommon --> JAXTrain
    BitCommon --> TF2Train
```

## Quick Start Training Commands

All frameworks share a unified command-line interface. The basic training command pattern is:

```bash
python3 -m bit_{pytorch|jax|tf2}.train \
    --name experiment_name \
    --model BiT-M-R50x1 \
    --logdir /tmp/bit_logs \
    --dataset cifar10
```

### Framework-Specific Examples

**PyTorch:**
```bash
python3 -m bit_pytorch.train \
    --name cifar10_pytorch_$(date +%F_%H%M%S) \
    --model BiT-M-R50x1 \
    --logdir /tmp/bit_logs \
    --dataset cifar10
```

**JAX/Flax:**
```bash
python3 -m bit_jax.train \
    --name cifar10_jax_$(date +%F_%H%M%S) \
    --model BiT-M-R50x1 \
    --logdir /tmp/bit_logs \
    --dataset cifar10
```

**TensorFlow 2:**
```bash
python3 -m bit_tf2.train \
    --name cifar10_tf2_$(date +%F_%H%M%S) \
    --model BiT-M-R50x1 \
    --logdir /tmp/bit_logs \
    --dataset cifar10
```

### Few-Shot Learning

For low-data scenarios, use the `--examples_per_class` flag:

```bash
python3 -m bit_pytorch.train \
    --name cifar10_fewshot \
    --model BiT-M-R50x1 \
    --dataset cifar10 \
    --examples_per_class 5
```

**Sources:** [README.md:42-52]()

## Interactive Notebooks

BiT provides Colaboratory notebooks for exploratory use without local setup requirements:

| Framework | Notebook Link |
|-----------|---------------|
| TensorFlow 2 | [big_transfer_tf2.ipynb](https://colab.research.google.com/github/google-research/big_transfer/blob/master/colabs/big_transfer_tf2.ipynb) |
| PyTorch | [big_transfer_pytorch.ipynb](https://colab.research.google.com/github/google-research/big_transfer/blob/master/colabs/big_transfer_pytorch.ipynb) |
| JAX/Flax | [big_transfer_jax.ipynb](https://colab.research.google.com/github/google-research/big_transfer/blob/master/colabs/big_transfer_jax.ipynb) |

These notebooks demonstrate model loading, fine-tuning, and evaluation workflows with pre-configured environments.

For detailed information about using these notebooks, see [Interactive Notebooks](#2.1).

**Sources:** [README.md:16-19]()

## Memory and Performance Optimization

For GPU setups with limited memory, use these optimization strategies:

### Batch Splitting (PyTorch)
```bash
python3 -m bit_pytorch.train \
    --model BiT-M-R50x1 \
    --dataset imagenet2012 \
    --batch_split 4  # Reduces memory by factor of 4
```

### Reduced Batch Size and Learning Rate
```bash
python3 -m bit_pytorch.train \
    --model BiT-M-R50x1 \
    --dataset cifar10 \
    --batch 128 \      # Reduced from default 512
    --base_lr 0.001    # Reduced from default 0.003
```

### Resolution Adjustment
Modify input resolution in `bit_hyperrule.py` to reduce memory consumption and computational requirements.

**Sources:** [README.md:102-114](), [README.md:120-122]()

## Pre-Fine-Tuned Models

For immediate use, BiT provides models already fine-tuned on ILSVRC-2012:

```bash
wget https://storage.googleapis.com/bit_models/BiT-M-R50x1-ILSVRC2012.npz
```

These models achieve competitive ImageNet performance without additional fine-tuning.

**Sources:** [README.md:54-61]()

## Expected Performance

When following the quick start instructions, expect these approximate results on CIFAR datasets using BiT-M-R50x1:

| Dataset | Examples/Class | Expected Accuracy |
|---------|----------------|-------------------|
| CIFAR-10 | 1 (few-shot) | ~54% |
| CIFAR-10 | 5 (few-shot) | ~83% |
| CIFAR-10 | Full dataset | ~97% |
| CIFAR-100 | 1 (few-shot) | ~35-37% |
| CIFAR-100 | 5 (few-shot) | ~65% |
| CIFAR-100 | Full dataset | ~86% |

**Sources:** [README.md:149-158]()

## Next Steps

After completing the quick start:

1. **Explore Advanced Training:** See [Command Line Interface and Training](#5) for comprehensive training options
2. **Framework Deep Dive:** Review [Framework Implementations](#3) for architecture-specific details  
3. **Custom Datasets:** Learn about data pipeline integration in [Data Pipeline and Preprocessing](#6)
4. **Model Architecture:** Understand BiT variants in [Model Architecture and Variants](#4)

---

