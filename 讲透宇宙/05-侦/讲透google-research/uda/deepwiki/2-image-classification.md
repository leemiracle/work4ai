<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/uda · page 2 Image Classification · fetched 2026-11-24 -->

# Image Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [image/main.py](image/main.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the image classification implementation in the UDA (Unsupervised Data Augmentation) codebase. It covers the architecture, data processing pipeline, model implementations, and training methodology specific to image classification tasks using UDA. 

The image classification component demonstrates UDA's effectiveness on benchmark image datasets including CIFAR-10 and SVHN, showcasing significant improvements with limited labeled data. For text classification implementation, see [Text Classification](#3).

Sources: [README.md:57-104]()

## System Architecture

The image classification system in UDA consists of several interconnected components that work together to implement semi-supervised learning with consistency training. The following diagram illustrates the high-level architecture:

```mermaid
flowchart TD
    subgraph "Image Classification System"
        A["Data Acquisition\ndownload_cifar10.sh\ndownload_svhn.sh"] -->|"Raw Dataset"| B["Preprocessing\npreprocess.py"]
        B -->|"Processed Data"| C["Data Loading\ndata.get_input_fn()"]
        C -->|"Labeled Batches"| D["Training Loop\nmain.py"]
        C -->|"Unlabeled Batches"| E["Augmentation\nRandAugment"]
        E -->|"Augmented Data"| D
        F["Model Architectures"] -->|"Forward Pass"| D
        D -->|"Supervised Loss"| G["Total Loss"]
        D -->|"Consistency Loss"| G
        G -->|"Backpropagation"| D
    end

    subgraph "Model Architectures"
        F1["WideResNet\nwrn.py"]
        F2["ShakeShake\nshake_shake.py"]
        F3["PyramidNet\nshake_drop.py"]
    end
    F1 -.-> F
    F2 -.-> F
    F3 -.-> F
```

Sources: [image/main.py:15-25](), [README.md:57-104]()

## Core Components

### Models

The UDA image classification system supports multiple model architectures that can be selected via configuration:

1. **Wide ResNet (WRN)**: Default architecture with configurable network width
2. **Shake-Shake**: A regularization technique that improves generalization
3. **PyramidNet**: A network architecture with gradually increasing feature map dimensions

The model architecture is selected through the `model_name` flag and constructed in the `build_model` function:

```mermaid
flowchart TD
    A["build_model()"] --> B{"model_name?"}
    B -->|"wrn"| C["build_wrn_model()"]
    B -->|"shake_shake"| D["build_shake_shake_model()"]
    B -->|"pyramid_net"| E["build_shake_drop_model()"]
    C --> F["WRN Architecture\nwrn_size parameter"]
    D --> G["Shake-Shake Architecture\nwiden_factor parameter"]
    E --> H["PyramidNet Architecture"]
    F --> I["Model Logits"]
    G --> I
    H --> I
```

Sources: [image/main.py:221-258]()

### Data Processing Pipeline

The data pipeline for image classification consists of several stages:

1. **Data Acquisition**: Downloads raw dataset files (CIFAR-10 or SVHN)
2. **Preprocessing**: Generates augmented versions of the original images
3. **Data Loading**: Creates input pipelines with labeled and unlabeled batches

The system generates multiple augmented copies of each original image (controlled by the `aug_copy` parameter) to provide diverse unlabeled training examples.

```mermaid
flowchart LR
    A["Original Dataset"] --> B["download_cifar10.sh/download_svhn.sh"]
    B --> C["Raw Dataset"]
    C --> D["preprocess.sh"]
    D --> E["Augmentation\n(aug_copy=100)"]
    E --> F["Processed TFRecords"]
    F --> G["data.get_input_fn()"]
    G --> H["Dataset Iterator"]
    H --> I["Labeled Batch\n(train_batch_size)"]
    H --> J["Unlabeled Batch\n(train_batch_size × unsup_ratio)"]
```

Sources: [README.md:59-77](), [image/main.py:528-561]()

## Training Methodology

The UDA training methodology for image classification implements semi-supervised learning through consistency training:

```mermaid
flowchart TB
    subgraph "UDA Training Loop"
        A["Input Batches"] --> B["Labeled Data"]
        A --> C["Unlabeled Data"]
        
        B --> D["Model\n(Shared Weights)"]
        D --> E["Supervised Loss"]
        
        C --> F["Original Examples"]
        C --> G["Augmented Examples"]
        
        F --> H["Model\n(Shared Weights)"]
        G --> I["Model\n(Shared Weights)"]
        
        H --> J["Predictions on Original"]
        I --> K["Predictions on Augmented"]
        
        J --> L["Consistency Loss\n(KL Divergence)"]
        K --> L
        
        E --> M["Total Loss\nL = Lsup + unsup_coeff × Lunsup"]
        L --> |"unsup_coeff"| M
        
        M --> N["Optimizer\nMomentum with Cosine Decay"]
        N --> O["Parameter Updates"]
        O --> P["Model\n(Updated Weights)"]
    end
```

Sources: [image/main.py:307-514]()

### Key Training Components

1. **Supervised Loss**: Standard cross-entropy loss on labeled examples
2. **Unsupervised Consistency Loss**: KL divergence between predictions on original and augmented unlabeled examples
3. **Training Signal Annealing (TSA)**: Gradually releases the training signal on labeled examples
4. **Confidence Thresholding**: Masks the consistency loss for examples with low confidence
5. **Softmax Temperature Control**: Adjusts the sharpness of prediction distributions

The following table summarizes key hyperparameters for the UDA image classification training:

| Parameter | Description | Default/Typical Value |
|-----------|-------------|----------------------|
| `sup_size` | Number of supervised examples | 4000 (CIFAR-10), 1000 (SVHN) |
| `aug_copy` | Number of augmented copies | 100 |
| `unsup_ratio` | Ratio of unlabeled to labeled batch size | 7 |
| `unsup_coeff` | Weight of the unsupervised loss | 1.0 |
| `uda_confidence_thresh` | Threshold for confidence masking | Varies (e.g., 0.8) |
| `uda_softmax_temp` | Temperature for softmax | Varies (e.g., 0.4) |
| `tsa` | Training signal annealing schedule | "linear_schedule", "exp_schedule", "log_schedule" |

Sources: [image/main.py:69-102](), [image/main.py:348-386]()

## Implementation Details

### Data Flow During Training

The image classification system processes data through a carefully structured pipeline during training. The following diagram illustrates the data flow in the model function:

```mermaid
flowchart TD
    A["Training Step"] --> B["Input Features"]
    B --> C["Image\n(Labeled)"]
    B --> D["Ori_Image\n(Original Unlabeled)"]
    B --> E["Aug_Image\n(Augmented Unlabeled)"]
    
    C --> F["Concatenate Images"]
    D --> F
    E --> F
    
    F --> G["build_model()\nForward Pass"]
    G --> H["All Logits"]
    
    H --> I["Supervised Logits"]
    H --> J["Original Unlabeled Logits"]
    H --> K["Augmented Unlabeled Logits"]
    
    I --> L["Cross-Entropy Loss"]
    L --> M["Training Signal Annealing\n(if tsa flag is set)"]
    
    J --> N["Softmax Temperature\n(if uda_softmax_temp != -1)"]
    N --> O["KL Divergence"]
    K --> O
    
    O --> P["Confidence Thresholding\n(if uda_confidence_thresh != -1)"]
    
    M --> Q["Total Loss"]
    P --> |"unsup_coeff"| Q
    
    Q --> R["Weight Decay"]
    R --> S["Final Loss for Optimization"]
```

Sources: [image/main.py:308-386]()

### Model Function Components

The core of the implementation is in the `model_fn` function, which handles:

1. **Forward Pass**: Processes labeled and unlabeled examples through the model
2. **Loss Calculation**: Computes supervised and unsupervised losses
3. **Training Operations**: Sets up optimization with learning rate scheduling
4. **Evaluation**: Implements evaluation metrics and hooks

Sources: [image/main.py:307-514]()

## Experimental Results

UDA significantly improves image classification performance with limited labeled data. The table below summarizes the error rates achieved on CIFAR-10 and SVHN datasets:

| Dataset | Labeled Examples | Previous SOTA (ICT) | UDA |
|---------|------------------|---------------------|-----|
| CIFAR-10 | 4,000 | 7.66±0.17 | 4.31±0.08 |
| SVHN | 1,000 | 3.53±0.07 | 2.28±0.10 |

The system also demonstrates strong performance with even fewer labeled examples:

| Dataset | Labeled Examples | UDA Accuracy |
|---------|------------------|--------------|
| CIFAR-10 | 4,000 | 95.68±0.08% |
| CIFAR-10 | 2,000 | 95.27±0.14% |
| CIFAR-10 | 1,000 | 95.25±0.10% |
| CIFAR-10 | 500 | 95.20±0.09% |
| CIFAR-10 | 250 | 94.57±0.96% |
| SVHN | 4,000 | 97.72±0.10% |
| SVHN | 2,000 | 97.80±0.06% |
| SVHN | 1,000 | 97.77±0.07% |
| SVHN | 500 | 97.73±0.09% |
| SVHN | 250 | 97.28±0.40% |

Sources: [README.md:18-24](), [README.md:84-104]()

## Usage Guide

### Running CIFAR-10 Experiments

To run image classification experiments on CIFAR-10:

1. **Download and preprocess data**:
   ```
   AUG_COPY=100
   bash scripts/download_cifar10.sh ${AUG_COPY}
   ```
   
   Alternatively, generate augmented examples yourself:
   ```
   AUG_COPY=100
   bash scripts/preprocess.sh --aug_copy=${AUG_COPY}
   ```

2. **Run training**:
   ```
   bash scripts/run_cifar10_gpu.sh --aug_copy=${AUG_COPY}
   ```

Sources: [README.md:59-91]()

### Running SVHN Experiments

For SVHN dataset:

1. **Download and preprocess data**:
   ```
   AUG_COPY=100
   bash scripts/download_svhn.sh ${AUG_COPY}
   ```

2. **Run training**:
   ```
   bash scripts/run_svhn_gpu.sh --aug_copy=${AUG_COPY}
   ```

Sources: [README.md:92-105]()

## Configuration Parameters

The behavior of the image classification system can be customized through various flags:

| Category | Flag | Description |
|----------|------|-------------|
| **Task** | `task_name` | Dataset to use ("cifar10" or "svhn") |
| **Data** | `sup_size` | Number of labeled examples to use |
|  | `aug_copy` | Number of augmented copies per original example |
|  | `data_dir` | Directory containing data files |
| **Training** | `unsup_ratio` | Ratio of unlabeled to labeled batch size |
|  | `train_batch_size` | Batch size for supervised training |
|  | `train_steps` | Total number of training steps |
|  | `model_dir` | Directory to save checkpoints |
| **Model** | `model_name` | Architecture to use ("wrn", "shake_shake_32", etc.) |
|  | `wrn_size` | Size parameter for Wide ResNet |
| **Optimization** | `learning_rate` | Maximum learning rate |
|  | `weight_decay_rate` | Weight decay for regularization |
|  | `warmup_steps` | Steps for linear learning rate warmup |
| **UDA** | `tsa` | Training signal annealing schedule |
|  | `uda_confidence_thresh` | Threshold for consistency loss masking |
|  | `uda_softmax_temp` | Temperature for softmax in consistency loss |
|  | `unsup_coeff` | Weight of unsupervised loss |

Sources: [image/main.py:44-170]()

## Conclusion

The image classification component of UDA demonstrates how semi-supervised learning with consistency training can effectively leverage unlabeled data to improve performance on standard image classification benchmarks. The implementation provides flexibility in model architecture, dataset choice, and training hyperparameters, making it a versatile foundation for semi-supervised learning research.

---

