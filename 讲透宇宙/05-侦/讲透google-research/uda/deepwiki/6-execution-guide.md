<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/uda · page 6 Execution Guide · fetched 2026-11-24 -->

# Execution Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [image/scripts/run_cifar10_gpu.sh](image/scripts/run_cifar10_gpu.sh)
- [image/scripts/run_svhn_gpu.sh](image/scripts/run_svhn_gpu.sh)

</details>



## Purpose and Scope

This guide provides comprehensive instructions for executing experiments with UDA (Unsupervised Data Augmentation) across different datasets and hardware setups. It covers the complete workflow from data preparation to model training and evaluation for both image and text classification tasks. For information about model architectures, see [Model Architectures](#4), and for details on the training pipeline, refer to [Training Pipeline](#5).

## System Requirements and Installation

Before running UDA experiments, ensure your environment meets these requirements:

- Python 2.7
- TensorFlow 1.13
- Additional dependencies

```bash
# Install required dependencies
pip install --user absl-py

# For back translation (if needed)
pip install --user nltk
python -c "import nltk; nltk.download('punkt')"
pip install --user tensor2tensor==1.13.4
```

Sources: [README.md:50-55](), [README.md:165-171]()

## Execution Workflow Overview

The UDA codebase supports multiple execution paths depending on the task type (image vs. text) and hardware platform (GPU vs. TPU).

```mermaid
flowchart TD
    subgraph "UDA Execution Workflow"
        A["Start"] --> B{"Task Type"}
        
        B -->|"Image Classification"| C["Data Acquisition"]
        C --> D["Preprocessing"]
        D --> E{"Hardware"}
        E -->|"GPU"| F["Run GPU Scripts"]
        E -->|"TPU"| G["Run TPU Scripts"]
        
        B -->|"Text Classification"| H["Data Download"]
        H --> I["Text Preprocessing"]
        I --> J{"Hardware"}
        J -->|"GPU"| K["Run GPU Scripts"]
        J -->|"TPU"| L["Run TPU Scripts"]
        
        B -->|"Back Translation"| M["Setup Translation Models"]
        M --> N["Run Back Translation Pipeline"]
    end
```

Sources: [README.md:39-47](), [README.md:57-106](), [README.md:107-161](), [README.md:163-198]()

## Image Classification Execution

### Data Preparation

For image classification tasks, you must first download and preprocess the datasets:

```mermaid
flowchart LR
    subgraph "Image Data Preparation"
        A["Dataset Selection"] --> B{"CIFAR-10 or SVHN"}
        B -->|"CIFAR-10"| C["download_cifar10.sh"]
        B -->|"SVHN"| D["download_svhn.sh"]
        C --> E["preprocess.sh"]
        D --> E
        E --> F["Augmented Data Ready"]
    end
```

Execute the following commands from the `image` directory:

```bash
# For CIFAR-10
AUG_COPY=100  # Number of augmentations per example
bash scripts/download_cifar10.sh ${AUG_COPY}

# For SVHN
bash scripts/download_svhn.sh ${AUG_COPY}

# Alternative: Generate augmentations yourself
bash scripts/preprocess.sh --aug_copy=${AUG_COPY}
```

**Note:** Setting `AUG_COPY=100` requires approximately 120GB of disk space. You can reduce this value (e.g., to 30) to save space.

Sources: [README.md:59-77]()

### Running CIFAR-10 Experiments on GPU

The following command runs UDA on CIFAR-10 with varying numbers of labeled examples:

```bash
# Run from image directory
bash scripts/run_cifar10_gpu.sh
```

This script runs experiments with 250, 500, 1000, 2000, and 4000 labeled examples sequentially, with the following expected accuracies:

| Labeled Examples | Expected Accuracy |
|------------------|------------------|
| 4000             | 95.68 ± 0.08     |
| 2000             | 95.27 ± 0.14     |
| 1000             | 95.25 ± 0.10     |
| 500              | 95.20 ± 0.09     |
| 250              | 94.57 ± 0.96     |

The script executes `main.py` with these key parameters:
- Unsupervised to supervised ratio: 7
- Training batch size: 64
- Confidence threshold: 0.8
- Softmax temperature: 0.4

Sources: [README.md:79-91](), [image/scripts/run_cifar10_gpu.sh:19-42]()

### Running SVHN Experiments on GPU

Similarly, for SVHN dataset:

```bash
# Run from image directory
bash scripts/run_svhn_gpu.sh
```

This script also runs experiments with varying labeled examples, with the following expected accuracies:

| Labeled Examples | Expected Accuracy |
|------------------|------------------|
| 4000             | 97.72 ± 0.10     |
| 2000             | 97.80 ± 0.06     |
| 1000             | 97.77 ± 0.07     |
| 500              | 97.73 ± 0.09     |
| 250              | 97.28 ± 0.40     |

The configuration parameters are similar to those for CIFAR-10.

Sources: [README.md:92-105](), [image/scripts/run_svhn_gpu.sh:19-42]()

### Running on TPU

For TPU execution of CIFAR-10, use:

```bash
# Run from image directory
bash scripts/run_cifar10_tpu_8_core.sh
```

Sources: [README.md:46-47]()

## Text Classification Execution

### Data Preparation and GPU Execution

For text classification tasks, execute the following from the `text` directory:

```mermaid
flowchart TD
    subgraph "Text Classification Workflow"
        A["download.sh"] --> B["Download Data & BERT Checkpoints"]
        B --> C["prepro.sh"]
        C --> D{"Training Type"}
        D -->|"Supervised Baseline"| E["run_base.sh"]
        D -->|"UDA"| F["run_base_uda.sh"]
        F --> G["GPU Model with ~90% Accuracy"]
    end
```

```bash
# Set sequence length based on available GPU memory
MAX_SEQ_LENGTH=128

# Download data and BERT checkpoints
bash scripts/download.sh

# Preprocess data
bash scripts/prepro.sh --max_seq_length=${MAX_SEQ_LENGTH}

# Run baseline (supervised only, ~68% accuracy)
bash scripts/run_base.sh --max_seq_length=${MAX_SEQ_LENGTH}

# Run UDA (~90% accuracy)
bash scripts/run_base_uda.sh --train_batch_size=8 --max_seq_length=${MAX_SEQ_LENGTH}
```

**Note:** Text classification with BERT is memory-intensive. Adjust `MAX_SEQ_LENGTH` and `train_batch_size` based on your GPU memory.

Sources: [README.md:107-142]()

### TPU Execution for SOTA Performance

For optimal performance using Cloud TPU v3-32 Pod:

```bash
# Set a larger sequence length for better performance
MAX_SEQ_LENGTH=512

# Download data and BERT checkpoints
bash scripts/download.sh

# Preprocess with longer sequence length
bash scripts/prepro.sh --max_seq_length=${MAX_SEQ_LENGTH}

# Run UDA with BERT-large for 95.3-95.9% accuracy
bash train_large_ft_uda_tpu.sh
```

Sources: [README.md:144-161]()

## Back Translation Execution

The back translation pipeline is used for text data augmentation:

```mermaid
flowchart LR
    subgraph "Back Translation Pipeline"
        A["Input Text"] --> B["split_paragraphs.py"]
        B --> C["EN → FR Translation"]
        C --> D["FR → EN Translation"]
        D --> E["sent_to_paragraph.py"]
        E --> F["Augmented Text"]
    end
```

To run the back translation system:

```bash
# From back_translate directory
bash download.sh
bash run.sh
```

### Customizing Back Translation

Key parameters to adjust:
- `sampling_temp`: Controls diversity and quality of paraphrases
  - Higher values (0.8-0.9): More diversity but potentially lower quality
  - Lower values (0.6-0.7): Higher quality but less diversity
- `replicas` and `worker_id`: For parallelizing large files

Sources: [README.md:163-198]()

## Hyperparameter Guidelines

The following table summarizes recommended hyperparameter settings for UDA:

| Parameter | Recommendation |
|-----------|---------------|
| `unsup_coeff` | Set to 1.0 for balancing supervised and unsupervised objectives |
| Learning rate | Use lower than for supervised learning |
| `uda_softmax_temp` | Default 0.4, adjust for very small datasets |
| `uda_confidence_thresh` | Default 0.8, adjust for very small datasets |
| Unsupervised batch size | Task-dependent, often larger is better (e.g., 160 for CIFAR-10) |

Sources: [README.md:201-218]()

## Advanced Configuration

For advanced users, the following diagram shows the key configuration parameters for both image and text classification tasks:

```mermaid
flowchart TD
    subgraph "UDA Configuration Parameters"
        A["main.py Parameters"] --> B{"Task Type"}
        
        B -->|"Image"| C["Image Classification"]
        C --> C1["--task_name: cifar10/svhn"]
        C --> C2["--sup_size: #labeled examples"]
        C --> C3["--unsup_ratio: ratio of unlabeled to labeled"]
        C --> C4["--train_batch_size"]
        C --> C5["--uda_confidence_thresh"]
        C --> C6["--uda_softmax_temp"]
        
        B -->|"Text"| D["Text Classification"]
        D --> D1["--train_batch_size"]
        D --> D2["--max_seq_length"]
        D --> D3["--raw_data_dir"]
        D --> D4["--vocab_file"]
        D --> D5["--bert_config_file"]
        D --> D6["--init_checkpoint"]
    end
```

Sources: [image/scripts/run_cifar10_gpu.sh:28-41](), [image/scripts/run_svhn_gpu.sh:28-41](), [README.md:126-140]()

---

