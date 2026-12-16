# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive technical overview of the Unsupervised Data Augmentation (UDA) system, a semi-supervised learning method that achieves state-of-the-art results on various language and vision tasks while requiring significantly fewer labeled examples.

## Purpose and Scope

The UDA codebase implements a semi-supervised learning approach that leverages unlabeled data by enforcing consistency between predictions on original and augmented versions of the same examples. This repository contains implementations for both image classification (CIFAR-10, SVHN) and text classification tasks, along with supporting code for data augmentation techniques like RandAugment for images and back translation for text.

For more detailed information about the core concepts behind UDA, see [Core Concepts](#1.1).

Sources: [README.md:3-7]()

## High-Level Architecture

UDA consists of two main implementation tracks - image classification and text classification - sharing the same core methodology but with domain-specific augmentation techniques and model architectures.

```mermaid
flowchart TD
    subgraph "UDA System Architecture"
        A["UDA Core Method"] --> B["Image Classification Pipeline"]
        A --> C["Text Classification Pipeline"]
        
        B --> D["CIFAR-10 Implementation"]
        B --> E["SVHN Implementation"]
        
        C --> F["BERT-based Classification"]
        
        D --> G["RandAugment"]
        E --> G
        
        F --> H["Back Translation Augmentation"]
        F --> I["Word-level Augmentation"]
    end
```

Sources: [README.md:39-44]()

## Framework Components

The UDA implementation consists of the following key components:

| Component | Purpose | Implementation Files |
|-----------|---------|----------------------|
| Image Classification | Semi-supervised image classification using UDA | `image/` directory |
| Text Classification | Semi-supervised text classification using UDA | `text/` directory |
| Back Translation | Text augmentation system for paraphrasing | `back_translate/` directory |
| Core UDA Method | Implementation of consistency training, confidence thresholding | Implemented in training scripts |

Sources: [README.md:39-47]()

## Core Methodology

UDA works by combining a supervised loss on labeled data with an unsupervised consistency loss on unlabeled data. The consistency loss encourages the model to produce similar predictions for an original example and its augmented version.

```mermaid
flowchart LR
    subgraph "UDA Training Process"
        A["Training Data"] --> B{"Split"}
        B --> C["Labeled Data"]
        B --> D["Unlabeled Data"]
        
        C --> E["Supervised Loss"]
        
        D --> F["Original Examples"]
        D --> G["Augmentation\n(RandAugment/Back Translation)"]
        G --> H["Augmented Examples"]
        
        F --> I["Prediction"]
        H --> J["Prediction"]
        
        I --> K["Consistency Loss"]
        J --> K
        
        E --> L["Total Loss = Supervised Loss + unsup_coeff × Consistency Loss"]
        K --> L
    end
```

Sources: [README.md:33-36](), [README.md:206-210]()

## Image Classification Implementation

The image classification pipeline supports CIFAR-10 and SVHN datasets and leverages RandAugment for data augmentation. The system generates multiple augmented versions of each original example to create a diverse set of training data.

```mermaid
flowchart TD
    subgraph "Image Classification Pipeline"
        A["download_cifar10.sh/\ndownload_svhn.sh"] --> B["Data Acquisition"]
        B --> C["preprocess.sh"]
        C --> D["Augmented Examples\n(100 per original)"]
        D --> E["Training Scripts\n(run_cifar10_gpu.sh/\nrun_svhn_gpu.sh)"]
        E --> F["Model Training\nwith UDA"]
        F --> G["Evaluation"]
        
        H["RandAugment"] --> C
    end
```

Sources: [README.md:57-105]()

### Performance Highlights

UDA significantly outperforms previous state-of-the-art methods on image classification tasks with limited labeled data:

| Dataset | Number of Labeled Examples | Previous SOTA Error | UDA Error |
|---------|----------------------------|---------------------|-----------|
| CIFAR-10 | 4,000 | 7.66±0.17 (ICT) | 4.31±0.08 |
| SVHN | 1,000 | 3.53±0.07 (ICT) | 2.28±0.10 |

Sources: [README.md:18-24]()

## Text Classification Implementation

The text classification pipeline is based on BERT and uses back translation as the primary augmentation technique. The system can run on both GPUs and Cloud TPUs, with different configurations based on available memory.

```mermaid
flowchart TD
    subgraph "Text Classification Pipeline"
        A["download.sh"] --> B["Data Acquisition"]
        B --> C["prepro.sh"]
        C --> D["Preprocessed Data"]
        D --> E1["run_base_uda.sh\n(GPU)"]
        D --> E2["train_large_ft_uda_tpu.sh\n(TPU)"]
        E1 --> F["UDA Training"]
        E2 --> F
        F --> G["Evaluation"]
    end
```

Sources: [README.md:107-161]()

### Performance Highlights

With UDA, a model trained on just 20 labeled examples outperforms the previous state-of-the-art trained on 25,000 labeled examples on the IMDb dataset:

| Model | Number of Labeled Examples | Error Rate |
|-------|----------------------------|------------|
| Mixed VAT (Previous SOTA) | 25,000 | 4.32 |
| BERT | 25,000 | 4.51 |
| UDA | 20 | 4.20 |

Sources: [README.md:9-16]()

## Back Translation System

The back translation system translates text from English to French and back to English, creating paraphrased versions that preserve semantic meaning while varying the expression. This serves as a powerful augmentation technique for text data.

```mermaid
flowchart LR
    subgraph "Back Translation Pipeline"
        A["Input Text"] --> B["split_paragraphs.py"]
        B --> C["Sentences"]
        C --> D["run.sh"]
        D --> E["English → French\nTranslation"]
        E --> F["French → English\nTranslation"]
        F --> G["sent_to_paragraph.py"]
        G --> H["Paraphrased Text"]
    end
```

Sources: [README.md:163-198]()

## Code Structure

The UDA codebase is organized into three main directories:

```
uda/
├── image/              # Image classification implementation
│   ├── scripts/        # Scripts for data download, preprocessing, and training
│   └── ...             # Model definitions and training code
├── text/               # Text classification implementation
│   ├── scripts/        # Scripts for data download, preprocessing, and training
│   └── ...             # BERT-based implementation of UDA
└── back_translate/     # Back translation augmentation system
    ├── download.sh     # Script to download translation models
    ├── run.sh          # Script to run the back translation pipeline
    └── ...             # Supporting Python scripts
```

Sources: [README.md:39-44]()

## Hardware Support

The UDA codebase is designed to work with both GPUs and Google Cloud TPUs:

1. **GPU Implementation**:
   - Supports memory-efficient configurations for text classification
   - Provides batch size recommendations based on available GPU memory

2. **TPU Implementation**:
   - Includes scripts for running on TPU v3-32 Pod for best performance
   - Supports training with larger sequence lengths and batch sizes

Sources: [README.md:46-47](), [README.md:112-161]()

## Hyperparameter Guidelines

The UDA system provides several hyperparameters that can be tuned to optimize performance:

1. **General Guidelines**:
   - `unsup_coeff`: Weight for unsupervised objective, recommended value is 1
   - Lower learning rate than pure supervised learning
   - Larger batch sizes for the unsupervised objective often improve performance

2. **Text Augmentation**:
   - `sampling_temp`: Controls diversity and quality of paraphrases (recommended range: 0.6-0.9)
   - Higher values increase diversity but may reduce quality

3. **Task-Specific**:
   - `uda_softmax_temp` and `uda_confidence_thresh`: Important for extremely small datasets
   - Affect the confidence-based masking and softmax temperature control

Sources: [README.md:184-218]()

## Conclusion

UDA provides a powerful semi-supervised learning framework that significantly reduces the need for labeled data while achieving state-of-the-art results. The implementation supports both image and text classification tasks, with domain-specific augmentation techniques and model architectures. The codebase is designed to work efficiently on both GPUs and TPUs, making it accessible for various hardware configurations.

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [image/main.py](image/main.py)

</details>



This page explains the foundational concepts behind Unsupervised Data Augmentation (UDA), a semi-supervised learning method that utilizes unlabeled data to improve model performance. We cover the key mechanisms including consistency training, confidence thresholding, and training signal annealing that enable UDA to achieve state-of-the-art results with minimal labeled data.

For specific implementations of UDA for image classification, see [Image Classification](#2), and for text classification, see [Text Classification](#3).

## Semi-Supervised Learning Framework

UDA is a semi-supervised learning technique that leverages both labeled and unlabeled data. The fundamental innovation is its ability to extract useful training signals from unlabeled examples by enforcing consistency between predictions on original data and their augmented versions.

```mermaid
flowchart LR
    subgraph "UDA Training Framework"
        A[["Dataset"]] --> B{"Split"}
        B --> C[["Labeled Data"]]
        B --> D[["Unlabeled Data"]]
        
        C --> |"sup_labels, sup_logits"| E["Supervised Loss"]
        E --> |"Cross Entropy"| L
        
        D --> F["Original Examples"]
        D --> G["Augmentation"]
        G --> H["Augmented Examples"]
        
        F --> |"ori_logits"| I["Predictions on Original"]
        H --> |"aug_logits"| J["Predictions on Augmented"]
        
        I --> K["Consistency Loss"]
        J --> K
        
        K --> |"unsup_coeff"| L["Total Loss"]
        
        L --> M["Model Update"]
    end
```

Sources: [main.py:330-386](), [README.md:33-36]()

## Consistency Training

The core idea of UDA is consistency training - enforcing consistent predictions between original unlabeled examples and their augmented versions. This is implemented through KL divergence loss between the prediction distributions.

```mermaid
flowchart TD
    subgraph "Consistency Loss Calculation"
        A[["Original Unlabeled Example"]] --> B["Model"]
        B --> |"ori_logits"| C["Original Predictions"]
        
        A --> D["Augmentation"]
        D --> |"augmented example"| E["Model"]
        E --> |"aug_logits"| F["Augmented Predictions"]
        
        C --> |"stop_gradient"| G["Fixed Target Distribution"]
        F --> H["KL Divergence"]
        G --> H
        
        H --> I["Consistency Loss"]
    end
```

The consistency loss is computed using KL divergence between the original prediction (treated as a fixed target) and the prediction on the augmented example:

Sources: [main.py:261-267](), [main.py:363-366]()

## Confidence Thresholding

UDA implements confidence thresholding to apply the unsupervised loss only on examples where the model's prediction confidence exceeds a specified threshold. This prevents reinforcement of incorrect predictions.

```mermaid
flowchart LR
    subgraph "Confidence Thresholding"
        A[["Original Prediction"]] --> B["Compute Max Probability"]
        B --> C{"Probability > Threshold?"}
        C -->|"Yes"| D["Apply Consistency Loss"]
        C -->|"No"| E["Ignore Example"]
        
        F[["uda_confidence_thresh"]] --> C
    end
```

Sources: [main.py:367-375]()

## Training Signal Annealing (TSA)

TSA gradually releases the training signals of labeled examples as training progresses. It masks out examples where the model's prediction is already confident, focusing training on examples the model is still uncertain about.

```mermaid
flowchart TD
    subgraph "Training Signal Annealing"
        A[["Supervised Example"]] --> B["Model Prediction"]
        B --> C["Compute Correct Label Probability"]
        
        D["Global Step"] --> E["TSA Threshold Scheduler"]
        E --> |"threshold"| F{"Probability > Threshold?"}
        
        C --> F
        F -->|"Yes"| G["Mask Out Example"]
        F -->|"No"| H["Keep Example for Training"]
        
        I[["tsa Schedule Type"]] --> E
    end
```

The threshold is increased during training according to one of three schedules:
- Linear schedule: Increases linearly from 1/num_classes to 1
- Exponential schedule: Increases exponentially
- Logarithmic schedule: Increases logarithmically

Sources: [main.py:178-190](), [main.py:270-290]()

## Softmax Temperature Control

UDA can adjust the softmax temperature when generating target predictions for unlabeled data. This controls the sharpness of the probability distribution used as targets.

```mermaid
flowchart LR
    subgraph "Softmax Temperature Control"
        A[["Original Logits"]] --> B{"uda_softmax_temp != -1?"}
        B -->|"Yes"| C["Scale Logits by Temperature"]
        B -->|"No"| D["Use Original Logits"]
        
        C --> E["Softmax for Target Distribution"]
        D --> E
        
        F[["uda_softmax_temp"]] --> C
    end
```

Sources: [main.py:352-355]()

## Overall Loss Calculation

The total loss in UDA combines supervised loss from labeled examples and unsupervised consistency loss from unlabeled examples:

| Component | Formula | Description |
|-----------|---------|-------------|
| Supervised Loss | Cross-entropy loss | Standard classification loss on labeled examples |
| Unsupervised Loss | KL(p(original) \|\| p(augmented)) | Consistency loss between original and augmented predictions |
| Total Loss | Supervised Loss + unsup_coeff * Unsupervised Loss | Weighted combination with unsup_coeff controlling the contribution of unsupervised loss |

Sources: [main.py:334-345](), [main.py:384-386]()

## UDA Training Algorithm

Here's a step-by-step representation of the UDA training algorithm:

```mermaid
flowchart TD
    A[["Start Training"]] --> B["Load Batch of Labeled and Unlabeled Data"]
    B --> C["Forward Pass"]
    C --> D["Compute Supervised Loss on Labeled Data"]
    C --> E["Apply TSA if Enabled"]
    C --> F["Compute Consistency Loss on Unlabeled Data"]
    F --> G["Apply Confidence Thresholding if Enabled"]
    
    D --> H["Total Loss = Supervised Loss"]
    G --> I["Total Loss += unsup_coeff * Unsupervised Loss"]
    
    H --> I
    I --> J["Apply Weight Decay"]
    J --> K["Update Model Parameters"]
    K --> L{"Training Complete?"}
    L -->|"No"| B
    L -->|"Yes"| M["End Training"]
```

Sources: [main.py:308-513]()

## Data Processing

UDA requires specific data processing to create pairs of original and augmented examples:

```mermaid
flowchart LR
    subgraph "Data Processing for UDA"
        A[["Dataset"]] --> B["Split into Labeled/Unlabeled"]
        
        B --> C["Labeled Data"]
        C --> D["Model Input"]
        
        B --> E["Unlabeled Data"]
        E --> F["Original Examples"]
        F --> D
        
        E --> G["Apply Data Augmentation"]
        G --> H["Augmented Examples"]
        H --> D
    end
```

For image classification, RandAugment is used for data augmentation, while for text classification, back translation is the primary augmentation method.

Sources: [main.py:516-535](), [README.md:58-77](), [README.md:163-193]()

## Code Structure

The core UDA implementation is found in `main.py` with these key functions:

| Function | Purpose |
|----------|---------|
| `get_tsa_threshold` | Implements the Training Signal Annealing scheduler |
| `_kl_divergence_with_logits` | Calculates KL divergence for consistency loss |
| `anneal_sup_loss` | Applies TSA to supervised loss |
| `model_fn` | Main model function implementing the UDA algorithm |

Sources: [main.py:178-190](), [main.py:261-267](), [main.py:270-290](), [main.py:308-513]()

## Hyperparameters

UDA's performance can be tuned using these key hyperparameters:

| Hyperparameter | Description | Default Value |
|----------------|-------------|---------------|
| `unsup_ratio` | Ratio of unlabeled to labeled batch size | Varies by task |
| `unsup_coeff` | Weight of unsupervised loss in total loss | 1 |
| `tsa` | Training Signal Annealing schedule | "" (disabled) |
| `uda_confidence_thresh` | Threshold for confidence-based masking | -1 (disabled) |
| `uda_softmax_temp` | Temperature for softmax when generating target distributions | -1 (use normal softmax) |

Sources: [main.py:69-103](), [README.md:201-218]()

---

# Page: Image Classification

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

# Page: CIFAR-10 Experiments

# CIFAR-10 Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [image/main.py](image/main.py)
- [image/scripts/download_cifar10.sh](image/scripts/download_cifar10.sh)
- [image/scripts/run_cifar10_gpu.sh](image/scripts/run_cifar10_gpu.sh)

</details>



This document details how to conduct image classification experiments on the CIFAR-10 dataset using Unsupervised Data Augmentation (UDA). It covers data preparation, execution of experiments, configuration parameters, and expected results. For SVHN experiments, see [SVHN Experiments](#2.2).

## Overview of CIFAR-10 Experiments

CIFAR-10 experiments in UDA demonstrate the effectiveness of semi-supervised learning by using a limited number of labeled examples (ranging from 250 to 4000) alongside unlabeled data. These experiments showcase how UDA can achieve strong performance on image classification tasks with limited labeled data.

```mermaid
flowchart TD
    subgraph "CIFAR-10 Experiment Flow"
        A["download_cifar10.sh"] --> B["Data Preparation"]
        B --> C["main.py Training"]
        C --> D["Evaluation"]
        
        subgraph "Data Components"
            B --> B1["Labeled Data (250-4000 examples)"]
            B --> B2["Unlabeled Data"]
        end
        
        subgraph "Model Options"
            C --> C1["WideResNet (WRN)"]
            C --> C2["Shake-Shake"]
            C --> C3["PyramidNet"]
        end
    end
```

Sources: [image/scripts/download_cifar10.sh](), [image/main.py](), [image/scripts/run_cifar10_gpu.sh]()

## Data Preparation

The CIFAR-10 dataset needs to be downloaded and preprocessed before training. The repository provides a script to automate this process.

### Dataset Download

The `download_cifar10.sh` script downloads pre-processed CIFAR-10 TFRecord files with various supervised data splits:

```mermaid
flowchart LR
    A["download_cifar10.sh"] --> B["Download TFRecords"]
    B --> C1["Labeled Train Data (250-4000 examples)"]
    B --> C2["Unlabeled Data"]
    B --> C3["Test Data"]
```

To download the dataset:

```
bash scripts/download_cifar10.sh [aug_copy]
```

Where `aug_copy` specifies the number of augmented copies of unsupervised data to use. The script downloads:

1. Labeled training data with different supervised sizes (250, 500, 1000, 2000, 4000)
2. Test data for evaluation
3. Unlabeled data for unsupervised training

The downloaded files follow this pattern:
- Labeled: `train-size_[sup_size].tfrecord.0`
- Test: `test.tfrecord.[0-2]`
- Unlabeled: `unsup-[0-(aug_copy-1)].tfrecord.[0-12]`

Sources: [image/scripts/download_cifar10.sh]()

## Running Experiments

UDA experiments on CIFAR-10 can be run on both GPU and TPU architectures.

### GPU Training

To run CIFAR-10 experiments on a GPU:

```
bash scripts/run_cifar10_gpu.sh
```

This script runs experiments with various supervised data sizes (250, 500, 1000, 2000, 4000) using the following configuration:

```mermaid
flowchart TD
    A["run_cifar10_gpu.sh"] --> B["main.py"]
    B --> C["UDA Training Loop"]
    
    subgraph "Configuration"
        D1["sup_size: 250-4000"]
        D2["unsup_ratio: 7"]
        D3["train_batch_size: 64"]
        D4["uda_confidence_thresh: 0.8"]
        D5["uda_softmax_temp: 0.4"]
    end
    
    C --> E["Evaluation"]
```

Sources: [image/scripts/run_cifar10_gpu.sh]()

### Key Parameters

The experiments use the following important parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `sup_size` | Number of labeled examples to use | 250-4000 |
| `unsup_ratio` | Ratio of unlabeled to labeled batch size | 7 |
| `train_batch_size` | Batch size for labeled data | 64 |
| `uda_confidence_thresh` | Confidence threshold for unlabeled examples | 0.8 |
| `uda_softmax_temp` | Softmax temperature for prediction on unlabeled data | 0.4 |
| `train_steps` | Total number of training steps | 500000 |

Sources: [image/scripts/run_cifar10_gpu.sh](), [image/main.py:68-102]()

## Model Architecture Options

The CIFAR-10 experiments support multiple neural network architectures that can be selected using the `model_name` parameter:

```mermaid
flowchart TD
    A["main.py build_model()"] --> B{model_name}
    B -->|"wrn"| C["build_wrn_model()"]
    B -->|"shake_shake_32/96/112"| D["build_shake_shake_model()"]
    B -->|"pyramid_net"| E["build_shake_drop_model()"]
    
    C --> F["WideResNet (WRN)"]
    D --> G["Shake-Shake Network"]
    E --> H["PyramidNet with ShakeDrop"]
```

The architecture options are:

1. **WideResNet (WRN)**: A wide residual network with configurable width
2. **Shake-Shake**: A regularization method for residual networks with configurable width factors (2, 6, or 7)
3. **PyramidNet**: A pyramid-shaped CNN with ShakeDrop regularization

Model selection and configuration is handled in the `main.py` script.

Sources: [image/main.py:221-258](), [image/main.py:610-626]()

## Training Process

The UDA training process combines supervised and unsupervised losses to leverage both labeled and unlabeled data:

```mermaid
flowchart LR
    A["main.py model_fn()"] --> B["Build Model"]
    B --> C["Forward Pass"]
    
    C --> D1["Labeled Data"]
    C --> D2["Unlabeled Data"]
    
    D1 --> E1["Supervised Loss"]
    D2 --> E2["Consistency Loss"]
    
    E1 --> F["Total Loss"]
    E2 -->|"unsup_coeff"| F
    
    F --> G["Optimizer"]
    G --> H["Model Update"]
```

Key components of the training process:

1. **Supervised Loss**: Standard cross-entropy loss on labeled data
2. **Unsupervised Loss**: Consistency loss between predictions on original and augmented unlabeled data
3. **Training Signal Annealing (TSA)**: Gradually releases the training signal on the labeled examples
4. **Confidence Thresholding**: Applies consistency training only on high-confidence predictions

Sources: [image/main.py:307-387](), [image/main.py:178-190]()

### Data Flow

During training, the data flows through the system as follows:

```mermaid
flowchart TD
    A["Input Data"] --> B["data.get_input_fn()"]
    
    B --> C1["Labeled Batch"]
    B --> C2["Original Unlabeled Batch"]
    B --> C3["Augmented Unlabeled Batch"]
    
    C1 --> D1["Images"]
    C1 --> D2["Labels"]
    C2 --> D3["Original Images"]
    C3 --> D4["Augmented Images"]
    
    D1 --> E["Model"]
    D3 --> E
    D4 --> E
    
    E --> F1["Supervised Logits"]
    E --> F2["Original Unlabeled Logits"]
    E --> F3["Augmented Unlabeled Logits"]
    
    F1 --> G1["Supervised Loss"]
    F2 --> G2["Consistency Loss"]
    F3 --> G2
    
    G1 --> H["Total Loss"]
    G2 --> H
```

Sources: [image/main.py:315-334](), [image/main.py:517-535]()

## Results

The expected accuracy results for CIFAR-10 experiments with different numbers of labeled examples:

| Supervised Size (sup_size) | Test Accuracy (%) |
|---------------------------|-------------------|
| 4000 | 95.68 ± 0.08 |
| 2000 | 95.27 ± 0.14 |
| 1000 | 95.25 ± 0.10 |
| 500 | 95.20 ± 0.09 |
| 250 | 94.57 ± 0.96 |

These results demonstrate that UDA maintains strong performance even when the number of labeled examples is significantly reduced, showing the effectiveness of the semi-supervised approach.

Sources: [image/scripts/run_cifar10_gpu.sh:19-24]()

## Implementation Details

### Unsupervised Loss Calculation

The unsupervised loss in UDA uses KL divergence between predictions on original and augmented versions of unlabeled data:

```mermaid
flowchart LR
    A["Unlabeled Data"] --> B["Original Image"]
    A --> C["Augmented Image"]
    
    B --> D["Original Logits"]
    C --> E["Augmented Logits"]
    
    D --> |"Stop Gradient"| F["KL Divergence"]
    E --> F
    
    subgraph "Confidence Thresholding"
        D --> G["Max Probability"]
        G --> H{"> threshold?"}
        H -->|"Yes"| I["Include in Loss"]
        H -->|"No"| J["Exclude from Loss"]
    end
    
    F --> K["Unsupervised Loss"]
    I --> K
    J --> L["Zero Loss"]
```

The implementation applies the following techniques:
1. **Softmax Temperature**: Controls the sharpness of probability distributions
2. **Confidence Thresholding**: Only applies consistency loss to examples with high prediction confidence
3. **Unsupervised Coefficient**: Controls the weight of the unsupervised loss in the total loss

Sources: [image/main.py:261-267](), [image/main.py:352-385]()

### Training Signal Annealing (TSA)

TSA gradually releases the training signals from labeled data as the model's confidence increases:

```mermaid
flowchart TD
    A["Supervised Logits"] --> B["Compute Probabilities"]
    B --> C["Get Correct Class Probability"]
    
    D["Global Step"] --> E["Calculate TSA Threshold"]
    
    C --> F{"Probability > Threshold?"}
    E --> F
    
    F -->|"Yes"| G["Exclude from Loss (already learned)"]
    F -->|"No"| H["Include in Loss"]
    
    G --> I["Supervised Loss"]
    H --> I
```

TSA schedules:
- Linear: Threshold increases linearly from 1/num_classes to 1
- Exponential: Threshold increases exponentially
- Logarithmic: Threshold increases logarithmically

Sources: [image/main.py:178-190](), [image/main.py:270-289]()

## Evaluation

The evaluation process calculates classification accuracy on the test set:

```mermaid
flowchart LR
    A["Test Data"] --> B["Model"]
    B --> C["Predictions"]
    C --> D["Calculate Accuracy"]
    D --> E["Report Results"]
```

The evaluation results are saved to `results.txt` in the model directory.

Sources: [image/main.py:405-430](), [image/main.py:590-599]()

---

# Page: SVHN Experiments

# SVHN Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [image/main.py](image/main.py)
- [image/scripts/download_svhn.sh](image/scripts/download_svhn.sh)
- [image/scripts/run_svhn_gpu.sh](image/scripts/run_svhn_gpu.sh)

</details>



## Purpose and Scope

This document describes the implementation and execution of Unsupervised Data Augmentation (UDA) experiments on the Street View House Numbers (SVHN) dataset. It covers the data acquisition process, experimental configuration, training methodology, and performance results. For information about CIFAR-10 experiments, see [CIFAR-10 Experiments](#2.1).

## SVHN Dataset Overview

The Street View House Numbers (SVHN) dataset is a real-world image dataset containing digits obtained from house numbers in Google Street View images. The classification task involves identifying the digit (0-9) in the center of each 32×32 color image.

The UDA implementation supports training with various amounts of labeled data (from 250 to 4000 examples) while leveraging a large pool of unlabeled data through consistency training.

Sources: [image/scripts/download_svhn.sh:16-20](), [image/scripts/run_svhn_gpu.sh:17-24]()

## Data Acquisition and Preprocessing

The SVHN dataset is acquired and prepared using the `download_svhn.sh` script, which downloads preprocessed TFRecord files from Google Cloud Storage.

```mermaid
flowchart LR
    A["download_svhn.sh"] --> B["Download labeled data
    (train-size_1000.tfrecord)"]
    A --> C["Download test data
    (test.tfrecord.0-6)"]
    A --> D["Download unlabeled data
    (unsup-N.tfrecord.*)"]
    B --> E["Data Processing Pipeline"]
    C --> E
    D --> E
    E --> F["TFRecord Format Data"]
    F --> G["main.py Training Loop"]
```

The script downloads:
1. A fixed set of 1000 labeled training examples
2. Test set split across 7 TFRecord files
3. Multiple copies of unsupervised data (specified by the `aug_copy` parameter)

The data is stored in TFRecord format, ready to be consumed by the training pipeline in `main.py`.

Sources: [image/scripts/download_svhn.sh:15-39]()

## Experimental Configuration

The SVHN experiments are configured to explore how UDA performs with varying amounts of labeled data. The script `run_svhn_gpu.sh` runs experiments with supervised data sizes ranging from 250 to 4000 examples.

```mermaid
flowchart TD
    subgraph "SVHN Experiment Configuration"
        A["run_svhn_gpu.sh"] --> B["Supervised Sizes:
        250, 500, 1000, 2000, 4000"]
        
        A --> C["Hyperparameters"]
        
        C --> D["unsup_ratio = 7"]
        C --> E["train_batch_size = 64"]
        C --> F["train_steps = 500000"]
        C --> G["uda_confidence_thresh = 0.8"]
        C --> H["uda_softmax_temp = 0.4"]
        
        B --> I["main.py Training Loop"]
        C --> I
        
        I --> J["Model Training & Evaluation"]
    end
```

Key hyperparameters for SVHN experiments:
- Unsupervised ratio: 7 (ratio between unlabeled and labeled batch sizes)
- Training batch size: 64
- Training steps: 500,000
- UDA confidence threshold: 0.8
- UDA softmax temperature: 0.4

Sources: [image/scripts/run_svhn_gpu.sh:26-41]()

## Training Pipeline

The SVHN training pipeline implements UDA's core concept of leveraging unlabeled data through consistency training.

```mermaid
flowchart TD
    subgraph "SVHN UDA Training Pipeline"
        A["Input Function (get_input_fn)"] --> B["Labeled Data"]
        A --> C["Unlabeled Data"]
        
        B --> D["Supervised Loss"]
        
        C --> E["Original Examples"]
        C --> F["RandAugment"]
        F --> G["Augmented Examples"]
        
        E --> H["Original Predictions"]
        G --> I["Augmented Predictions"]
        
        H --> J["Consistency Loss
        (KL Divergence)"]
        I --> J
        
        J --> K["Confidence Thresholding
        (threshold = 0.8)"]
        
        D --> L["Total Loss"]
        K --> |"unsup_coeff"| L
        
        L --> M["Optimizer
        (Momentum with Cosine Decay)"]
        
        M --> N["Model Update"]
    end
```

The training process involves:
1. **Supervised learning** with a small set of labeled examples
2. **Unsupervised learning** using consistency regularization between original unlabeled examples and their augmented versions
3. **Confidence thresholding** to only use high-confidence unlabeled examples (threshold = 0.8)
4. **Temperature scaling** of softmax probabilities (temp = 0.4) to sharpen predictions

The pipeline is implemented in `main.py`, with key components being the model function, loss calculation, and optimization.

Sources: [image/main.py:347-386](), [image/main.py:456-470]()

## Model Architecture

SVHN experiments primarily use the Wide ResNet (WRN) architecture, but also support other models like Shake-Shake and PyramidNet.

```mermaid
flowchart TD
    subgraph "Model Architecture for SVHN"
        A["build_model() Function"] --> B{"model_name Parameter"}
        
        B -->|"wrn"| C["build_wrn_model()
        Wide ResNet"]
        B -->|"shake_shake_*"| D["build_shake_shake_model()
        Shake-Shake Network"]
        B -->|"pyramid_net"| E["build_shake_drop_model()
        PyramidNet with ShakeDrop"]
        
        C --> F["Model Output Logits"]
        D --> F
        E --> F
        
        F --> G["Softmax for Classification"]
    end
```

The Wide ResNet architecture is controlled by the `wrn_size` parameter:
- Default value is 32 for WRN-28-2
- Setting to 160 configures WRN-28-10

The model selection and configuration are handled in the `build_model` function, which sets up the appropriate neural network architecture based on the provided hyperparameters.

Sources: [image/main.py:221-258](), [image/main.py:611-626]()

## Results

The SVHN experiments demonstrate UDA's effectiveness in leveraging unlabeled data to achieve high accuracy with limited labeled examples.

| Supervised Size | Accuracy (%) |
|-----------------|--------------|
| 4000            | 97.72 ± 0.10 |
| 2000            | 97.80 ± 0.06 |
| 1000            | 97.77 ± 0.07 |
| 500             | 97.73 ± 0.09 |
| 250             | 97.28 ± 0.40 |

Notable observations:
1. UDA achieves over 97% accuracy even with only 250 labeled examples
2. Performance is remarkably stable across different supervised sizes from 500 to 4000 examples
3. Variance slightly increases as the number of labeled examples decreases

These results demonstrate UDA's ability to effectively leverage unlabeled data, reducing the need for extensive labeled datasets while maintaining high classification performance.

Sources: [image/scripts/run_svhn_gpu.sh:19-24]()

## Execution

To run SVHN experiments with UDA, follow these steps:

1. Download the preprocessed SVHN dataset:
   ```bash
   bash scripts/download_svhn.sh 1
   ```
   The parameter (1) specifies the number of augmentation copies.

2. Run the experiments on GPU:
   ```bash
   bash scripts/run_svhn_gpu.sh
   ```
   This will automatically run experiments with different supervised sizes (250, 500, 1000, 2000, 4000).

The training progress and results can be monitored in the specified model directory (`ckpt/svhn_gpu_${sup_size}`).

Sources: [image/scripts/download_svhn.sh:1-40](), [image/scripts/run_svhn_gpu.sh:1-42]()

---

# Page: Image Preprocessing

# Image Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [image/preprocess.py](image/preprocess.py)
- [image/scripts/preprocess_with_dev.sh](image/scripts/preprocess_with_dev.sh)

</details>



## Purpose and Scope

This document describes the image preprocessing pipeline used in UDA (Unsupervised Data Augmentation) for preparing both supervised and unsupervised image data for training. The preprocessing pipeline handles dataset acquisition, normalization, splitting, and augmentation for image classification tasks. For information about the specific augmentation techniques applied to images, see [RandAugment for Images](#2.4).

## Preprocessing Pipeline Overview

The image preprocessing system in UDA prepares data for semi-supervised learning by processing both labeled (supervised) and unlabeled (unsupervised) data. The pipeline handles CIFAR-10 and SVHN datasets, converting raw images into normalized, augmented TFRecord files ready for model training.

```mermaid
flowchart TD
    A["Raw Dataset (CIFAR-10/SVHN)"] --> B["download_and_extract()"]
    B --> C["load_dataset()"]
    
    C --> D{"data_type?"}
    
    D -->|"sup"| E["Process Supervised Data"]
    D -->|"unsup"| F["Process Unsupervised Data"]
    
    E --> G["proc_and_dump_sup_data()"]
    G --> H["process_and_save_sup_data()"]
    H --> I["Normalized Images + Labels"]
    I --> J["TFRecord Files (Supervised)"]
    
    F --> K["proc_and_dump_unsup_data()"]
    K --> L["Original Normalized Images"]
    K --> M["RandAugment Augmentation"]
    L --> N["TFRecord Files (Unsupervised)"]
    M --> N
```

Sources: [image/preprocess.py:314-341](). 

## Data Acquisition and Loading

The preprocessing pipeline begins with downloading and extracting the datasets (if they don't already exist locally). The system supports CIFAR-10 and SVHN datasets, which are downloaded from their respective sources.

```mermaid
flowchart LR
    A["download_and_extract()"] --> B{"Dataset exists?"}
    
    B -->|"Yes"| C["Return existing data"]
    B -->|"No"| D["Download dataset"]
    
    D --> E{"task_name?"}
    
    E -->|"cifar10"| F["Download from toronto.edu"]
    E -->|"svhn"| G["Download from stanford.edu"]
    
    F --> H["Extract tar.gz file"]
    G --> I["Load .mat files"]
    
    H --> J["Reshape & transpose images"]
    I --> K["Transpose images & process labels"]
    
    J --> L["Save merged data as .npy files"]
    K --> L
    
    L --> M["load_dataset()"]
```

Sources: [image/preprocess.py:126-185]().

### Implementation Details:

1. The `download_and_extract()` function checks if the preprocessed data already exists.
2. If not, it downloads the dataset from the appropriate source:
   - CIFAR-10: `https://www.cs.toronto.edu/~kriz/cifar-10-python.tar.gz`
   - SVHN: `http://ufldl.stanford.edu/housenumbers/{train/test}_32x32.mat`
3. The data is then extracted and preprocessed:
   - CIFAR-10: Images are reshaped from `[N, 3*32*32]` to `[N, 32, 32, 3]`
   - SVHN: Images are transposed from `[32, 32, 3, N]` to `[N, 32, 32, 3]` and labels are adjusted (10→0)
4. The processed data is saved as NumPy (.npy) files for later use.

## Supervised Data Processing

The supervised data pipeline handles the preparation of labeled data, including normalization and splitting into train, test, and optional development sets.

### Data Normalization

Images undergo normalization in two steps:
1. Division by 255.0 to scale pixel values to [0, 1]
2. Subtraction of the mean and division by the standard deviation

```python
chosen_images = chosen_images / 255.0
mean, std = augmentation_transforms.get_mean_and_std()
chosen_images = (chosen_images - mean) / std
```

Sources: [image/preprocess.py:232-234]().

### Data Splitting

The system supports different strategies for creating train/test splits and optional development sets:

1. **Equal Split**: Distributes data evenly across classes (controlled by `use_equal_split` flag)
2. **AutoAugment Split**: Uses the same data splits as the AutoAugment paper
3. **Development Set**: Optionally creates a development set from the training data

```mermaid
flowchart TD
    A["proc_and_dump_sup_data()"] --> B{"sup_size > 0?"}
    
    B -->|"Yes"| C["get_data_by_size_lim()"]
    B -->|"No"| D["Use all data"]
    
    C --> E{"use_equal_split?"}
    
    E -->|"True"| F["Equal samples per class"]
    E -->|"False"| G["Task-specific split"]
    
    G --> H{"task_name?"}
    
    H -->|"cifar10"| I["Use first N samples"]
    H -->|"svhn"| J["Random shuffle and select"]
    
    F --> K{"dev_size > 0?"}
    I --> K
    J --> K
    D --> K
    
    K -->|"Yes"| L["Split into train and dev"]
    K -->|"No"| M["Use as train only"]
    
    L --> N["Save train TFRecords"]
    L --> O["Save dev TFRecords"]
    M --> P["Save TFRecords"]
```

Sources: [image/preprocess.py:188-269]().

### TFRecord Format for Supervised Data

Supervised data is saved in TFRecord format with the following features:
- `image`: Normalized image data (float)
- `label`: Class label (int64)

The output files follow naming conventions: 
- Train data: `train-size_{size}.tfrecord`
- Full train data: `train-full.tfrecord`
- Dev data: `dev-size_{size}.tfrecord`
- Test data: `test.tfrecord`

Sources: [image/preprocess.py:53-64](), [image/preprocess.py:231-250]().

## Unsupervised Data Processing

The unsupervised data pipeline prepares unlabeled data with augmentations for consistency training.

### Process Flow

1. Images are shuffled randomly to ensure diversity in each batch
2. Original images are normalized (divided by 255.0 and standardized)
3. Random augmentation policies from RandAugment are applied to create augmented versions
4. Both original and augmented images are stored in TFRecord files

```mermaid
flowchart TD
    A["proc_and_dump_unsup_data()"] --> B["Shuffle images"]
    B --> C["Normalize images"]
    
    C --> D["For each image"]
    
    D --> E["Select random augmentation policy"]
    E --> F["Apply policy to create augmented image"]
    F --> G["Apply cutout to augmented image"]
    
    G --> H["Create TFRecord example with original & augmented pair"]
    
    H --> I["Save batch to TFRecord file"]
```

Sources: [image/preprocess.py:272-311]().

### Multiple Augmentation Copies

The system can create multiple TFRecord files with different augmentations of the same original data. This is controlled by the `aug_copy` and `aug_copy_start` parameters, which determine how many copies to create and the starting index for the filenames.

### TFRecord Format for Unsupervised Data

Unsupervised data is saved in TFRecord format with the following features:
- `ori_image`: Original normalized image (float)
- `aug_image`: Augmented version of the image (float)

The output files follow the naming convention: `unsup-{index}.tfrecord`

Sources: [image/preprocess.py:298-311]().

## Command-line Interface

The preprocessing script provides a comprehensive command-line interface for controlling various aspects of data preprocessing.

| Parameter | Type | Description |
|-----------|------|-------------|
| `task_name` | string | Dataset to use (`cifar10` or `svhn`) |
| `data_type` | string | Type of data to process (`sup` or `unsup`) |
| `raw_data_dir` | string | Directory for raw data storage |
| `output_base_dir` | string | Directory for processed data output |
| `use_equal_split` | bool | Whether to use equal data per class |
| `sup_size` | int | Number of supervised samples to use (-1 for all) |
| `dev_size` | int | Number of development samples to create (-1 for none) |
| `aug_copy` | int | Number of augmented copies to create |
| `aug_copy_start` | int | Starting index for augmented copies |

Sources: [image/preprocess.py:345-372]().

## Usage Examples

### Processing Supervised Data with Development Set

The script `preprocess_with_dev.sh` shows how to preprocess CIFAR-10 data with a 250-sample training set and a 50-sample development set:

```bash
python2 preprocess.py \
  --data_type=sup \
  --sup_size=250 \
  --dev_size=50 \
  --task_name=cifar10 \
  --raw_data_dir=data/raw_data/cifar10 \
  --output_base_dir=data/proc_data/cifar10
```

Sources: [image/scripts/preprocess_with_dev.sh:16-26]().

### Processing Unsupervised Data

To process unsupervised data with multiple augmentation copies:

```bash
python2 preprocess.py \
  --data_type=unsup \
  --aug_copy=10 \
  --aug_copy_start=0 \
  --task_name=cifar10 \
  --raw_data_dir=data/raw_data/cifar10 \
  --output_base_dir=data/proc_data/cifar10
```

This creates 10 TFRecord files (unsup-0.tfrecord through unsup-9.tfrecord), each containing different augmentations of the original data.

Sources: [image/preprocess.py:337-341]().

---

# Page: RandAugment for Images

# RandAugment for Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [image/randaugment/__init__.py](image/randaugment/__init__.py)
- [image/randaugment/augmentation_transforms.py](image/randaugment/augmentation_transforms.py)
- [image/randaugment/policies.py](image/randaugment/policies.py)

</details>



## Purpose and Scope

This document describes the RandAugment implementation used for image augmentation in the UDA (Unsupervised Data Augmentation) codebase. RandAugment is a simplified data augmentation strategy that randomly applies image transformations with controlled intensity. This page covers the implementation details, available transformations, policy creation, and how these augmentations are applied to images during the UDA training process. For information about general image preprocessing, see [Image Preprocessing](#2.3).

Sources: [image/randaugment/augmentation_transforms.py:15-18]()

## Overview

RandAugment simplifies the image augmentation process by applying randomly selected transformations from a predefined set, controlled by two parameters: N (number of transformations to apply sequentially) and M (magnitude of the transformations). In this implementation, RandAugment is used to generate diverse augmented views of unlabeled data, which are then used in consistency training.

```mermaid
flowchart TD
    subgraph "RandAugment Pipeline"
        A["Original Image"] --> B["RandAugment Policy Selection"]
        B --> C["Apply Transformation 1"]
        C --> D["Apply Transformation 2"]
        D --> E["Augmented Image"]
    end
    
    subgraph "Control Parameters"
        F["N: Number of transformations"]
        G["M: Magnitude strength (1-10)"]
    end
    
    F --> B
    G --> C
    G --> D
```

Sources: [image/randaugment/policies.py:65-76](), [image/randaugment/augmentation_transforms.py:35-38]()

## Available Transformations

RandAugment in the UDA codebase utilizes a comprehensive set of image transformations. Each transformation has a specific effect on the input image and can be applied with varying magnitudes.

| Category | Transformations | Effect |
|----------|----------------|--------|
| Geometric | FlipLR, FlipUD, Rotate, ShearX, ShearY, TranslateX, TranslateY | Alter the spatial arrangement of pixels |
| Color/Contrast | Color, Contrast, Brightness, Solarize, Equalize, AutoContrast, Invert | Modify color intensity and distribution |
| Detail | Sharpness, Blur, Smooth, Posterize | Alter image details and texture |
| Content | Cutout, CropBilinear | Remove or crop parts of the image |

Sources: [image/randaugment/augmentation_transforms.py:471-492]()

```mermaid
graph TD
    subgraph "RandAugment Transformation Categories"
        A["Image Transformations"]
        A --> B["Geometric"]
        A --> C["Color/Contrast"]
        A --> D["Detail"]
        A --> E["Content"]
        
        B --> B1["flip_lr"]
        B --> B2["flip_ud"]
        B --> B3["rotate"]
        B --> B4["shear_x/y"]
        B --> B5["translate_x/y"]
        
        C --> C1["color"]
        C --> C2["contrast"]
        C --> C3["brightness"]
        C --> C4["solarize"]
        C --> C5["equalize"]
        C --> C6["auto_contrast"]
        
        D --> D1["sharpness"]
        D --> D2["blur"]
        D --> D3["smooth"]
        D --> D4["posterize"]
        
        E --> E1["cutout"]
        E --> E2["crop_bilinear"]
    end
```

Sources: [image/randaugment/augmentation_transforms.py:257-469](), [image/randaugment/policies.py:57-62]()

## Implementation Details

### Transformation Framework

The transformation system is built around the `TransformT` class, which wraps specific transformation functions and applies them with a given probability and magnitude level.

```mermaid
classDiagram
    class TransformT {
        +name: string
        +xform: function
        +pil_transformer(probability, level, img_shape)
    }
    
    class TransformFunction {
        +f: function
        +name: string
        +__call__(pil_img)
    }
    
    TransformT --> TransformFunction: creates
```

Sources: [image/randaugment/augmentation_transforms.py:224-253]()

### Magnitude Control System

All transformations use a standardized system to control their magnitude:

1. `PARAMETER_MAX` defines the maximum level (set to 10)
2. `float_parameter` and `int_parameter` helper functions scale the raw level to appropriate values for each transformation

```mermaid
flowchart LR
    A["Level (1-10)"] --> B["float_parameter() or int_parameter()"]
    B --> C["Transformation-specific magnitude"]
    
    D["PARAMETER_MAX = 10"] --> B
```

Sources: [image/randaugment/augmentation_transforms.py:35-38](), [image/randaugment/augmentation_transforms.py:144-169]()

## Policy Creation and Application

### RandAugment Policy Generation

The RandAugment policy creation process involves:

1. Selecting from a subset of transformations (`get_trans_list`)
2. Creating operations with varying magnitudes (1-9)
3. Generating policies that combine pairs of operations

```mermaid
flowchart TD
    A["get_trans_list()"] --> B["List of 15 transformations"]
    B --> C["Create operations with magnitudes 1-9"]
    C --> D["Generate policies (pairs of operations)"]
    
    subgraph "Policy Format Example"
        E["[('Rotate', 0.5, 3), ('Solarize', 0.5, 7)]"]
    end
    
    D --> E
```

Sources: [image/randaugment/policies.py:57-76]()

### Policy Application Process

The `apply_policy` function is responsible for applying a selected policy to an image:

1. The image is first converted to a PIL image
2. Each transformation in the policy is applied with its specified probability and level
3. The transformed image is converted back to a numpy array

```mermaid
flowchart LR
    A["NumPy Image"] --> B["pil_wrap()"]
    B --> C["PIL Image"]
    C --> D["Apply Transformations"]
    D --> E["Transformed PIL Image"]
    E --> F["pil_unwrap()"]
    F --> G["NumPy Image"]
    
    H["Policy: List of (name, prob, level)"] --> D
```

Sources: [image/randaugment/augmentation_transforms.py:200-221]()

## Integration with UDA

RandAugment serves as a critical component in the UDA training pipeline, providing diverse augmented views of unlabeled data for consistency training:

```mermaid
flowchart TD
    subgraph "UDA Training Loop"
        A["Labeled Data"] --> B["Supervised Loss"]
        
        C["Unlabeled Data"] --> D["Original Examples"]
        C --> E["RandAugment"]
        E --> F["Augmented Examples"]
        
        D --> G["Model Predictions on Original"]
        F --> H["Model Predictions on Augmented"]
        
        G --> I["Consistency Loss"]
        H --> I
        
        B --> J["Total Loss"]
        I --> J
    end
```

Sources: [image/randaugment/augmentation_transforms.py:200-221]()

## Transformation Implementations

Each transformation is implemented as a function that manipulates the PIL image object with a level-dependent magnitude. Here are examples of key transformations:

### Geometric Transformations
- Rotate: Rotates the image by a degree proportional to the level
- ShearX/Y: Applies an affine transformation that shears the image along the horizontal or vertical axis
- TranslateX/Y: Moves the image contents along the X or Y axis

### Color Transformations
- Solarize: Inverts all pixels above a threshold determined by the level
- Color/Contrast/Brightness/Sharpness: Uses PIL's ImageEnhance to modify the corresponding attributes

### Content Transformations
- Cutout: Creates a zero mask with a size determined by the level and applies it to the image

Sources: [image/randaugment/augmentation_transforms.py:284-454]()

## RandAugment vs. AutoAugment

RandAugment was inspired by AutoAugment but offers several advantages:

1. Simplifies the search space with just two parameters (N and M)
2. Eliminates the need for an expensive search process
3. Can be more easily adapted to new datasets

The codebase includes `imagenet_policies()` that returns AutoAugment policies found on ImageNet for reference, but primarily uses RandAugment for UDA.

Sources: [image/randaugment/policies.py:25-54](), [image/randaugment/augmentation_transforms.py:15-18]()

## Technical Considerations

### Dataset-Specific Mean and Standard Deviation

The `pil_wrap` and `pil_unwrap` functions use dataset-specific means and standard deviations to normalize images properly:

```
CIFAR-10: means = [0.49139968, 0.48215841, 0.44653091], stds = [0.24703223, 0.24348513, 0.26158784]
SVHN: means = [0.4376821, 0.4437697, 0.47280442], stds = [0.19803012, 0.20101562, 0.19703614]
```

Sources: [image/randaugment/augmentation_transforms.py:40-49](), [image/randaugment/augmentation_transforms.py:172-197]()

### Image Format Handling

The implementation handles conversion between:
- NumPy arrays (for model input/output)
- PIL Images (for applying transformations)
- RGBA format (for maintaining transparency during transformations)

Sources: [image/randaugment/augmentation_transforms.py:172-197]()

## Summary

RandAugment serves as a critical component in the UDA training pipeline by generating diverse augmented views of unlabeled data. Its simplicity and effectiveness make it well-suited for semi-supervised learning scenarios where data augmentation quality significantly impacts model performance.

---

# Page: Text Classification

# Text Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [text/augmentation/word_level_augment.py](text/augmentation/word_level_augment.py)
- [text/scripts/download.sh](text/scripts/download.sh)

</details>



This page documents the text classification implementation within the UDA (Unsupervised Data Augmentation) codebase. UDA is a semi-supervised learning method that leverages unlabeled data to improve model performance, particularly when only a small amount of labeled data is available.

For image classification implementation details, see [Image Classification](#2).

## System Overview

UDA for text classification uses BERT (Bidirectional Encoder Representations from Transformers) as the base model and implements a consistency training framework that enforces similar predictions between original and augmented versions of the same text samples. The system has demonstrated remarkable results on text classification tasks like IMDB sentiment analysis, achieving 95.8% accuracy with only 20 labeled examples.

```mermaid
flowchart TD
    subgraph "UDA Text Classification System"
        A["Data Acquisition"] --> B["Preprocessing"]
        B --> C["Text Augmentation"]
        C --> D["UDA Training"]
        D --> E["Evaluation"]
        
        C --> C1["Back Translation"]
        C --> C2["Word-level Augmentation"]
        
        D --> D1["Supervised Loss"]
        D --> D2["Unsupervised Loss"]
    end
```

Sources: [README.md:107-141]()

## Data Processing Pipeline

The text classification pipeline begins with downloading necessary datasets and pre-trained models, followed by preprocessing steps to prepare the data for training.

```mermaid
flowchart LR
    subgraph "Text Data Processing"
        A["Download Script
        scripts/download.sh"] --> B["Raw Data & Models"]
        B --> C["Preprocessing
        scripts/prepro.sh"]
        C --> D["Training Data Format"]
        
        B1["IMDB Dataset"] --> B
        B2["Pre-trained BERT"] --> B
        B3["Back-translated Data"] --> B
        
        D --> D1["Labeled Examples"]
        D --> D2["Unlabeled Examples"]
        D --> D3["Augmented Examples"]
    end
```

Sources: [text/scripts/download.sh:1-46](), [README.md:125-140]()

### Data Acquisition

The system uses the `download.sh` script to obtain:

1. Pre-trained BERT models:
   - BERT base (uncased_L-12_H-768_A-12)
   - Fine-tuned BERT large (optional, for state-of-the-art performance)

2. Training data:
   - IMDB sentiment analysis dataset 
   - Pre-generated back-translated versions of the data

Sources: [text/scripts/download.sh:17-45]()

### Preprocessing

After downloading, the preprocessing step:

1. Converts the raw IMDB data to CSV format
2. Tokenizes and formats the text for BERT input
3. Prepares labeled and unlabeled splits

The sequence length (`max_seq_length`) is an important parameter during preprocessing, with longer sequences providing better performance but requiring more memory.

Sources: [README.md:112-123]()

## Text Augmentation Techniques

UDA uses two primary text augmentation methods: back translation and word-level augmentation.

```mermaid
flowchart TD
    subgraph "Text Augmentation Methods"
        A["Original Text"] --> B["Augmentation Selection"]
        B -->|"Back Translation"| C["Back Translation Pipeline"]
        B -->|"Word-level Augmentation"| D["Word Replacement Strategies"]
        
        C --> C1["English → French
        Translation"]
        C1 --> C2["French → English
        Translation"]
        C2 --> C3["Paraphrased Text"]
        
        D --> D1["UnifRep
        Uniform Word Replacement"]
        D --> D2["TfIdfWordRep
        TF-IDF Based Replacement"]
    end
```

Sources: [README.md:163-193](), [text/augmentation/word_level_augment.py:16-248]()

### Back Translation

Back translation generates paraphrased versions of text by translating it to an intermediate language (French) and then back to the original language (English). This creates semantically equivalent but syntactically diverse variations.

Key parameters:
- `sampling_temp`: Controls the diversity vs. quality trade-off (recommended values: 0.6-0.9)
- `replicas`: For parallel processing of large datasets

Back translation is implemented using the Tensor2Tensor library and a pre-trained translation model.

Sources: [README.md:163-198]()

### Word-Level Augmentation

The system implements two word-level augmentation strategies:

1. **Uniform Replacement (UnifRep)**: 
   - Randomly replaces words with uniform probability
   - Implemented in the `UnifRep` class
   - Controlled by `token_prob` parameter (probability of replacing each token)

2. **TF-IDF Based Replacement (TfIdfWordRep)**:
   - Replaces words based on their TF-IDF scores
   - Words with lower TF-IDF scores (less important) are more likely to be replaced
   - Provides more semantically reasonable augmentations

```mermaid
flowchart LR
    subgraph "Word-Level Augmentation Process"
        A["Input Example"] --> B["Augmentation Selection"]
        B -->|"unif-{prob}"| C["UnifRep"]
        B -->|"tf_idf-{prob}"| D["TfIdfWordRep"]
        
        C --> C1["Random Word
        Replacement"]
        D --> D1["Compute TF-IDF
        Scores"]
        D1 --> D2["Replace
        Lower-Importance Words"]
        
        C1 --> E["Augmented Example"]
        D2 --> E
    end
```

Sources: [text/augmentation/word_level_augment.py:16-248]()

## Training Process

The UDA training process combines supervised and unsupervised loss components. The model is trained using both a small amount of labeled data and a large amount of unlabeled data.

```mermaid
flowchart TD
    subgraph "UDA Training Process"
        A["Training Data"] --> B["Split"]
        B --> C["Labeled Data"]
        B --> D["Unlabeled Data"]
        
        C --> E["Supervised Training
        Cross-Entropy Loss"]
        
        D --> F["Original Examples"]
        D --> G["Augmentation"]
        G --> H["Augmented Examples"]
        
        F --> I["Model Predictions
        on Original"]
        H --> J["Model Predictions
        on Augmented"]
        
        I --> K["Consistency Loss
        KL Divergence"]
        J --> K
        
        E --> L["Total Loss"]
        K -->|"unsup_coeff"| L
        
        L --> M["Model Update"]
    end
```

Sources: [README.md:202-219]()

The training process includes:

1. **Supervised Loss**: Standard cross-entropy loss on labeled examples
2. **Unsupervised Loss**: Consistency loss between predictions on original and augmented unlabeled examples
3. **Total Loss**: Weighted combination of supervised and unsupervised losses with `unsup_coeff` parameter

Additional optimization techniques:
- **Confidence-based masking**: Only applies consistency loss to high-confidence predictions (controlled by `uda_confidence_thresh`)
- **Softmax temperature control**: Adjusts sharpness of softmax distribution (controlled by `uda_softmax_temp`)

Sources: [README.md:202-219]()

## Execution Options

The system supports training on both GPU and TPU hardware:

### GPU Training

For GPU training with limited memory (e.g., 11GB):
- Use shorter sequence lengths (e.g., `max_seq_length=128`)
- Use smaller batch sizes (e.g., `train_batch_size=8`)
- Use BERT base model

Command for baseline training:
```
bash scripts/run_base.sh --max_seq_length=${MAX_SEQ_LENGTH}
```

Command for UDA training:
```
bash scripts/run_base_uda.sh --train_batch_size=8 --max_seq_length=${MAX_SEQ_LENGTH}
```

Sources: [README.md:111-142]()

### TPU Training

For state-of-the-art performance using TPU:
- Use longer sequence lengths (e.g., `max_seq_length=512`)
- Use BERT large model fine-tuned on in-domain data
- Utilize higher batch sizes

Command for TPU-based UDA training:
```
bash train_large_ft_uda_tpu.sh
```

Sources: [README.md:144-161]()

## Performance Considerations

Key hyperparameters affecting performance:

1. **Sequence Length**: Longer sequences typically yield better results but require more memory
2. **Unsupervised Loss Weight** (`unsup_coeff`): Recommended value is 1
3. **Learning Rate**: Should be lower than in pure supervised learning
4. **Augmentation Parameters**:
   - For back translation: `sampling_temp` between 0.7-0.9
   - For word-level augmentation: `token_prob` controls replacement frequency
5. **Batch Size**: Larger batch sizes for unsupervised objective often improve performance

Sources: [README.md:202-219]()

## Results

The UDA text classification implementation achieves remarkable results compared to prior methods:

| Model | Number of labeled examples | Error rate |
|------|:------------------------:|:--------:|
| Mixed VAT (Previous SOTA) | 25,000 | 4.32 |
| BERT | 25,000 | 4.51 |
| UDA | **20** | **4.20** |

When using BERT large with TPU training, UDA achieves 95.3% - 95.9% accuracy on IMDB.

Sources: [README.md:9-16](), [README.md:159-161]()

---

# Page: Back Translation

# Back Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [back_translate/run.sh](back_translate/run.sh)
- [back_translate/split_paragraphs.py](back_translate/split_paragraphs.py)

</details>



## Purpose and Scope

This document details the back translation system in the UDA (Unsupervised Data Augmentation) codebase. Back translation is a text augmentation technique that creates diverse paraphrases while preserving the semantic meaning of the original text. In UDA, it serves as the primary method for generating augmented examples of unlabeled text data.

For information about other text augmentation methods, see [Word-Level Augmentation](#3.2). For an overview of the entire text classification pipeline, see [Text Classification](#3).

## System Overview

Back translation augments text data through a two-stage machine translation process: first translating from the source language to a target language, then translating back to the source language. This creates paraphrased versions that retain the original meaning but with different word choices and syntactic structures.

```mermaid
flowchart LR
    A["Original Text (English)"] --> B["Forward Translation"]
    B --> C["Intermediate Text (French)"]
    C --> D["Backward Translation"]
    D --> E["Paraphrased Text (English)"]
```

Sources: [back_translate/run.sh:62-86]()

## Architecture and Pipeline

The back translation system consists of three main components operating in sequence:

```mermaid
flowchart TB
    subgraph "Back Translation Pipeline"
        A["Original Text"] --> B["Paragraph Splitter"]
        B --> C["Forward Translation (EN→FR)"]
        C --> D["Backward Translation (FR→EN)"]
        D --> E["Paragraph Reconstructor"]
        E --> F["Paraphrased Text"]
    end

    subgraph "Key Components"
        G["split_paragraphs.py"] -.-> B
        H["t2t-decoder (Transformer)"] -.-> C
        H -.-> D
        I["sent_to_paragraph.py"] -.-> E
    end

    subgraph "Parameters"
        J["sampling_temp"] -.-> C & D
        K["replicas/worker_id"] -.-> B
    end
```

Sources: [back_translate/run.sh:15-92]()

## Key Components

### 1. Paragraph Splitting

Before translation, the original text is divided into sentences to optimize the translation process, since the translation models are trained on sentence-level data.

```mermaid
flowchart LR
    A["Input File\n(Paragraphs)"] --> B["split_paragraphs.py"]
    B --> C["Doc Length Info\n(JSON)"]
    B --> D["Sentence File\n(One per line)"]
    
    subgraph "Splitting Logic"
        E["NLTK Sentence Tokenizer"] --> F["Length Check"]
        F --> G{"Sentence > 300 chars?"}
        G -- "Yes" --> H["Additional Splitting\nby Punctuation"]
        G -- "No" --> I["Keep as is"]
    end
```

The paragraph splitter:
- Uses NLTK's sentence tokenizer as the primary method
- Implements custom logic to handle long sentences (>300 characters)
- Recursively splits by punctuation when needed (`.`, `;`, `,`, space)
- Records the document structure for later reconstruction

Sources: [back_translate/split_paragraphs.py:15-147]()

### 2. Translation Process

The translation process uses the Tensor2Tensor (T2T) framework with transformer models to perform both forward and backward translations.

```mermaid
flowchart TB
    subgraph "Translation Pipeline"
        A["Sentence File"] --> B["Forward Translation\nt2t-decoder (EN→FR)"]
        B --> C["French Sentences"]
        C --> D["Backward Translation\nt2t-decoder (FR→EN)"]
        D --> E["Paraphrased English\nSentences"]
    end
    
    subgraph "Translation Parameters"
        F["sampling_method=random"] -.-> B & D
        G["sampling_temp=0.8"] -.-> B & D
        H["beam_size=1"] -.-> B & D
    end
    
    subgraph "Model Configuration"
        I["transformer_big"] -.-> B & D
        J["Checkpoint Paths"] -.-> B & D
    end
```

The translation system:
- Uses pre-trained transformer models
- Employs random sampling with temperature control for diversity
- Processes texts in batches for efficiency

Sources: [back_translate/run.sh:62-86]()

### 3. Paragraph Reconstruction

After translation, individual sentences are reassembled into their original paragraph structure.

```mermaid
flowchart LR
    A["Translated Sentences"] --> B["sent_to_paragraph.py"]
    C["Doc Length Info\n(JSON)"] --> B
    B --> D["Reconstructed Paragraphs\n(JSON)"]
```

Sources: [back_translate/run.sh:88-92]()

## Configuration Parameters

The back translation system exposes several key parameters for customization:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `sampling_temp` | 0.8 | Controls diversity of translations. Higher values produce more diverse but potentially less accurate translations. |
| `replicas` | 1 | Number of parallel workers for processing. Input data is divided among workers. |
| `worker_id` | 0 | ID of the current worker (0 to replicas-1). |
| `input_file` | example_file.txt | Path to the file containing paragraphs to translate. |

Sources: [back_translate/run.sh:17-35]()

## Directory Structure

The system creates and uses a specific directory structure for intermediate and output files:

```mermaid
flowchart TD
    A["back_trans_data/"] --> B["doc_len/"]
    A --> C["forward_src/"]
    A --> D["forward_gen/"]
    A --> E["backward_gen/"]
    A --> F["paraphrase/"]
    
    B["doc_len/"] --> B1["doc_len_X_of_Y.json"]
    C["forward_src/"] --> C1["file_X_of_Y.txt"]
    D["forward_gen/"] --> D1["file_X_of_Y.txt"]
    E["backward_gen/"] --> E1["file_X_of_Y.txt"]
    F["paraphrase/"] --> F1["file_X_of_Y.json"]
```

Sources: [back_translate/run.sh:38-51]()

## Execution Process

The back translation pipeline runs in four sequential stages:

1. **Paragraph Splitting**: Convert input paragraphs into sentences
   ```
   python split_paragraphs.py \
     --input_file=${input_file} \
     --output_file=${forward_src_dir}/file_${worker_id}_of_${replicas}.txt \
     --doc_len_file=${doc_len_dir}/doc_len_${worker_id}_of_${replicas}.json \
     --replicas=${replicas} \
     --worker_id=${worker_id}
   ```

2. **Forward Translation** (EN→FR): Translate English sentences to French
   ```
   t2t-decoder \
     --problem=translate_enfr_wmt32k \
     --model=transformer \
     --hparams_set=transformer_big \
     --hparams="sampling_method=random,sampling_temp=${sampling_temp}" \
     ...
   ```

3. **Backward Translation** (FR→EN): Translate French back to English
   ```
   t2t-decoder \
     --problem=translate_enfr_wmt32k_rev \
     --model=transformer \
     --hparams_set=transformer_big \
     --hparams="sampling_method=random,sampling_temp=${sampling_temp}" \
     ...
   ```

4. **Paragraph Reconstruction**: Reassemble sentences into paragraphs
   ```
   python sent_to_paragraph.py \
     --input_file=${backward_gen_dir}/file_${worker_id}_of_${replicas}.txt \
     --doc_len_file=${doc_len_dir}/doc_len_${worker_id}_of_${replicas}.json \
     --output_file=${para_dir}/file_${worker_id}_of_${replicas}.json
   ```

Sources: [back_translate/run.sh:53-92]()

## Integration with UDA

Within the UDA framework, back translation produces augmented versions of unlabeled text data, which are then used to enforce consistency in model predictions through unsupervised consistency training.

```mermaid
flowchart TB
    subgraph "UDA Text Classification"
        A["Text Dataset"] --> B{"Split"}
        B --> C["Labeled Data"]
        B --> D["Unlabeled Data"]
        
        C --> E["Supervised Training"]
        
        D --> F["Original Examples"]
        D --> G["Back Translation"]
        
        G --> H["Augmented Examples"]
        
        F --> I["Model Predictions\n(Original)"]
        H --> J["Model Predictions\n(Augmented)"]
        
        I --> K["Consistency Loss"]
        J --> K
        
        E --> L["Combined Training Objective"]
        K --> L
    end
```

## Parallel Processing

For large datasets, the system supports parallel processing through the `replicas` and `worker_id` parameters:

```mermaid
flowchart TB
    subgraph "Parallel Processing"
        A["Input Data"] --> B{"Split by replicas"}
        B --> C["Worker 0\nChunk"]
        B --> D["Worker 1\nChunk"]
        B --> E["..."]
        B --> F["Worker N-1\nChunk"]
        
        C --> G["Process Chunk 0"]
        D --> H["Process Chunk 1"]
        F --> I["Process Chunk N-1"]
        
        G --> J["Output 0"]
        H --> K["Output 1"]
        I --> L["Output N-1"]
        
        J & K & L --> M["Combine Results"]
    end
```

The data division logic:
- Divides input data into roughly equal chunks
- Handles remainder distribution for even workload
- Each worker processes its assigned chunk independently

Sources: [back_translate/split_paragraphs.py:70-84]()

## Summary

The back translation system in UDA provides an effective method for text augmentation that:
- Preserves semantic meaning while introducing linguistic diversity
- Leverages neural machine translation with transformer models
- Supports parallel processing for handling large datasets
- Integrates seamlessly with the UDA framework for semi-supervised learning

This system serves as the primary text augmentation technique in UDA, enabling improved performance on text classification tasks by leveraging unlabeled data through consistency training.

---

# Page: Word-Level Augmentation

# Word-Level Augmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [text/augmentation/word_level_augment.py](text/augmentation/word_level_augment.py)
- [text/scripts/download.sh](text/scripts/download.sh)

</details>



This page documents the word-level augmentation techniques implemented in the UDA (Unsupervised Data Augmentation) framework for text classification tasks. Word-level augmentation is one of the text augmentation strategies available in UDA, complementing the [Back Translation](#3.1) approach. While back translation generates paraphrased versions of text using machine translation, word-level augmentation operates directly on individual words within the text.

## Overview

Word-level augmentation in UDA creates variations of text input by selectively replacing words with other words from the vocabulary. This approach adds diversity to the training data while preserving the overall meaning and structure of sentences. The UDA implementation offers two distinct word replacement strategies:

1. **Uniform Random Replacement**: Replaces words randomly with a specified probability
2. **TF-IDF Based Replacement**: Uses TF-IDF statistics to intelligently guide the replacement process

```mermaid
flowchart TD
    A["Original Text"] --> B["Word-Level Augmentation"]
    B --> C["Uniformly Random\nReplacement"]
    B --> D["TF-IDF Based\nReplacement"]
    C --> E["Augmented Text"]
    D --> E
    
    subgraph "Parameters"
        F["token_prob: Controls percentage\nof words to replace"]
    end
    
    F --> C
    F --> D
```

Sources: [text/augmentation/word_level_augment.py:232-248]()

## Implementation Architecture

The word-level augmentation system is implemented with an efficient design that optimizes random operations. The implementation follows a class hierarchy with a base class that handles common operations and specialized classes for each replacement strategy.

```mermaid
classDiagram
    class EfficientRandomGen {
        -random_prob_cache
        -random_prob_ptr
        -token_list
        -token_ptr
        +reset_random_prob()
        +get_random_prob()
        +get_random_token()
        +reset_token_list()
    }
    
    class UnifRep {
        -token_prob
        -vocab_size
        -vocab
        +__call__(example)
        +replace_tokens(tokens)
    }
    
    class TfIdfWordRep {
        -token_prob
        -data_stats
        -idf
        -tf_idf
        -normalized_tf_idf
        +get_replace_prob(all_words)
        +__call__(example)
        +replace_tokens(word_list, replace_prob)
    }
    
    EfficientRandomGen <|-- UnifRep
    EfficientRandomGen <|-- TfIdfWordRep
```

Sources: [text/augmentation/word_level_augment.py:42-57](), [text/augmentation/word_level_augment.py:68-107](), [text/augmentation/word_level_augment.py:142-230]()

## Uniform Random Replacement

The `UnifRep` class implements a straightforward word replacement strategy where each word in the input text has a fixed probability (`token_prob`) of being replaced with a randomly selected word from the vocabulary.

### Key Features

- **Controlled Randomness**: The probability of replacement can be adjusted through the `token_prob` parameter
- **Efficient Implementation**: Uses cached random numbers and tokens for improved performance
- **Vocabulary-based**: Replacements are drawn from the provided vocabulary

### Process Flow

```mermaid
flowchart LR
    A["Input Text"] --> B["Tokenize"]
    B --> C["For each token"]
    C --> D{"Random < token_prob?"}
    D -->|"Yes"| E["Replace with\nrandom token"]
    D -->|"No"| F["Keep original token"]
    E --> G["Augmented Text"]
    F --> G
```

Sources: [text/augmentation/word_level_augment.py:68-107]()

### Code Example

The following is the key method for token replacement in the `UnifRep` class:

```
replace_tokens(tokens):
    if len(tokens) >= 3:
        for i in range(len(tokens)):
            if self.get_random_prob() < self.token_prob:
                tokens[i] = self.get_random_token()
    return tokens
```

Sources: [text/augmentation/word_level_augment.py:84-100]()

## TF-IDF Based Replacement

The `TfIdfWordRep` class implements a more sophisticated approach to word replacement by using Term Frequency-Inverse Document Frequency (TF-IDF) statistics to guide the process.

### Key Features

- **Statistical Approach**: Uses TF-IDF scores to determine which words to replace and what to replace them with
- **Targeted Replacements**: More likely to replace common, less informative words (those with lower TF-IDF scores)
- **Meaningful Substitution**: Replacement words are sampled with higher probability for words with higher TF-IDF scores, preferring more informative words

### Process Flow

```mermaid
flowchart TD
    A["Input Text"] --> B["Compute TF-IDF\nscores"]
    B --> C["Calculate replacement\nprobabilities"]
    C --> D["For each token"]
    D --> E{"Random < replacement\nprobability?"}
    E -->|"Yes"| F["Sample replacement\nfrom vocabulary"]
    E -->|"No"| G["Keep original token"]
    F --> H["Augmented Text"]
    G --> H
```

Sources: [text/augmentation/word_level_augment.py:142-230]()

### TF-IDF Computation

Before using TF-IDF based replacement, the system computes document statistics including IDF (Inverse Document Frequency) and TF-IDF scores for each word in the dataset:

1. **IDF Calculation**: Computes how rare or common a word is across all documents
2. **TF-IDF Calculation**: Combines term frequency with IDF to get a score representing the importance of a word

```mermaid
flowchart LR
    A["Dataset Examples"] --> B["Count word\noccurrences"]
    B --> C["Calculate Document\nFrequency (DF)"]
    C --> D["Compute IDF =\nlog(N/DF)"]
    D --> E["Calculate TF-IDF\nscores"]
    E --> F["Return data stats\n(idf, tf_idf)"]
```

Sources: [text/augmentation/word_level_augment.py:109-139]()

### Replacement Probability

The probability of replacing a word is inversely proportional to its TF-IDF score. Words with lower TF-IDF scores (more common words) are more likely to be replaced:

```
get_replace_prob(all_words):
    # Compute current TF-IDF
    cur_tf_idf = defaultdict(int)
    for word in all_words:
        cur_tf_idf[word] += 1. / len(all_words) * self.idf[word]
    
    # Calculate replacement probability
    replace_prob = []
    for word in all_words:
        replace_prob += [cur_tf_idf[word]]
    replace_prob = np.array(replace_prob)
    replace_prob = np.max(replace_prob) - replace_prob
    replace_prob = (replace_prob / replace_prob.sum() * 
                   self.token_prob * len(all_words))
    return replace_prob
```

Sources: [text/augmentation/word_level_augment.py:167-179]()

## Integration with UDA

Word-level augmentation integrates with the UDA framework through the `word_level_augment` function, which serves as the entry point for applying word-level augmentation to a batch of examples.

### Usage

The augmentation technique is specified using a string pattern:
- `unif-X`: Uniform replacement with probability X (e.g., `unif-0.1`)
- `tf_idf-X`: TF-IDF based replacement with probability X (e.g., `tf_idf-0.1`)

```mermaid
flowchart TD
    A["word_level_augment()"] --> B{"aug_ops type?"}
    B -->|"unif-X"| C["Create UnifRep\nwith token_prob=X"]
    B -->|"tf_idf-X"| D["Create TfIdfWordRep\nwith token_prob=X"]
    C --> E["Apply augmentation\nto each example"]
    D --> E
    E --> F["Return augmented\nexamples"]
```

Sources: [text/augmentation/word_level_augment.py:232-248]()

## Data Flow in Context

Within the larger UDA framework, word-level augmentation is one of the text augmentation strategies that can be applied to unlabeled data before being used in consistency training.

```mermaid
flowchart TD
    A["Text Dataset"] --> B["Labeled Data"]
    A --> C["Unlabeled Data"]
    
    C --> D["Original Examples"]
    C --> E["Word-Level Augmentation"]
    
    E -->|"UnifRep"| F["Augmented Examples\n(Uniform Replacement)"]
    E -->|"TfIdfWordRep"| G["Augmented Examples\n(TF-IDF Based)"]
    
    F --> H["Consistency Training"]
    G --> H
    B --> I["Supervised Loss"]
    
    H --> J["Consistency Loss"]
    I --> K["Total Loss"]
    J --> K
```

Sources: [text/augmentation/word_level_augment.py:232-248]()

## Practical Considerations

When applying word-level augmentation in UDA, consider the following:

1. **Token Probability**: The `token_prob` parameter controls the intensity of augmentation. Higher values lead to more replacements but may distort the semantic meaning of the text.

2. **Choice of Method**: 
   - Uniform replacement is simpler but less targeted
   - TF-IDF based replacement is more computationally intensive but tends to preserve semantic meaning better by replacing less informative words

3. **Vocabulary**: The quality of augmentation depends on the vocabulary provided. A richer, domain-specific vocabulary may lead to better augmentations.

4. **Combination with Other Techniques**: Word-level augmentation can be combined with other augmentation methods like back translation for more diverse data augmentation.

## Conclusion

Word-level augmentation provides an effective way to expand the diversity of text data in a controlled manner. By selectively replacing words based on either uniform probability or TF-IDF statistics, it generates variations of text that can help improve model generalization when used within the UDA framework.

For information about other text augmentation techniques used in UDA, see [Back Translation](#3.1).

Sources: [text/augmentation/word_level_augment.py](), [text/scripts/download.sh]()

---

# Page: Model Architectures

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [image/main.py](image/main.py)

</details>



## Purpose and Scope

This document provides an overview of the neural network architectures used in the UDA (Unsupervised Data Augmentation) implementation. It covers the high-level architectural design of the models employed for both image classification tasks (CIFAR-10 and SVHN). For detailed training procedures and loss functions, see [Training Pipeline](#5).

## Architecture Overview

UDA supports multiple model architectures for image classification tasks, allowing researchers to experiment with different network structures while applying the same semi-supervised learning methodology.

```mermaid
flowchart TD
    A["UDA Model Selection"] --> B["build_model() function"]
    B --> C{"model_name parameter"}
    
    C -->|"model_name = wrn"| D["WideResNet (WRN)"]
    C -->|"model_name = shake_shake"| E["Shake-Shake"]
    C -->|"model_name = pyramid_net"| F["PyramidNet with Shake-Drop"]
    
    D --> G["build_wrn_model()"]
    E --> H["build_shake_shake_model()"]
    F --> I["build_shake_drop_model()"]
    
    G --> J["Supervised & Unsupervised\nLoss Calculation"]
    H --> J
    I --> J
```

Sources: [image/main.py:221-258](), [image/main.py:248-256](), [image/main.py:602-628]()

The model architecture selection is handled in the `build_model()` function, which routes to the appropriate model builder based on the `model_name` parameter.

## Implementation Structure

The different model architectures are implemented in separate modules within the codebase:

```mermaid
classDiagram
    class main {
        build_model()
        get_model_fn()
        train()
    }
    
    class wrn {
        build_wrn_model()
        residual_block()
        conv()
    }
    
    class shake_shake {
        build_shake_shake_model()
        shake_shake_block()
        shake_block_forward()
    }
    
    class shake_drop {
        build_shake_drop_model()
        shake_drop_block()
        pyramid_residual_block()
    }
    
    main --> wrn : "imports"
    main --> shake_shake : "imports"
    main --> shake_drop : "imports"
```

Sources: [image/main.py:39-41]()

## Wide ResNet (WRN)

Wide ResNet is a variant of ResNet that reduces the depth but increases the width (number of channels) of the network. In UDA, the WRN architecture is primarily used for the CIFAR-10 and SVHN tasks.

### Architecture Details

The WRN architecture used in UDA has the following characteristics:

| Parameter | Description | Configuration |
|-----------|-------------|---------------|
| Depth | Number of layers in the network | 28 |
| Widen factor | Width multiplier for the channels | 2 (WRN-28-2) or 10 (WRN-28-10) |
| wrn_size | Size parameter in the code | 32 for WRN-28-2, 160 for WRN-28-10 |

Sources: [image/main.py:156-158](), [image/main.py:611-613]()

### WRN Implementation

Wide ResNet is constructed by stacking residual blocks with increasing channel widths and periodic downsampling:

```mermaid
flowchart TD
    A["Input Image"] --> B["Initial Convolution\n3x3, 16 channels"]
    B --> C["Group 1\n16*k channels\n(k=widen factor)"]
    C --> D["Group 2\n32*k channels"]
    D --> E["Group 3\n64*k channels"]
    E --> F["Global Average Pooling"]
    F --> G["Fully Connected Layer"]
    G --> H["Output\n(10 classes)"]
    
    subgraph "Residual Block"
        I["BatchNorm+ReLU+Conv 3x3"] --> J["BatchNorm+ReLU+Conv 3x3"]
        J --> K["+ Identity Shortcut"]
    end
```

Sources: [image/main.py:251-253]()

For more detailed information about the WRN implementation, see [Wide ResNet](#4.1).

## Shake-Shake Architecture

Shake-Shake is a regularization method that improves generalization by creating a stochastic combination of multiple branches in residual networks.

### Architecture Variants

UDA supports three variants of the Shake-Shake architecture with different widening factors:

| Model Name | Widening Factor | Description |
|------------|-----------------|-------------|
| shake_shake_32 | 2 | Standard Shake-Shake network |
| shake_shake_96 | 6 | Wider Shake-Shake network |
| shake_shake_112 | 7 | Widest Shake-Shake network |

Sources: [image/main.py:614-622]()

### Shake-Shake Structure

```mermaid
flowchart TD
    A["Input"] --> B["3x3 Convolution"]
    
    B --> C["Group 1\n(shake_shake_blocks)"]
    C --> D["Group 2\n(shake_shake_blocks)"]
    D --> E["Group 3\n(shake_shake_blocks)"]
    
    E --> F["BatchNorm + ReLU"]
    F --> G["Global Average Pooling"]
    G --> H["Fully Connected"]
    H --> I["Output"]
    
    subgraph "Shake-Shake Block"
        J["Input"] --> K["Branch 1: 3x3 Conv - 3x3 Conv"]
        J --> L["Branch 2: 3x3 Conv - 3x3 Conv"]
        K --> M["Shake-Shake Forward Pass"]
        L --> M
        M --> N["Output"]
    end
```

Sources: [image/main.py:254-256]()

For more detailed information about the Shake-Shake implementation, see [Shake-Drop and Shake-Shake](#4.2).

## PyramidNet with Shake-Drop

PyramidNet is a network architecture that gradually increases the feature map dimension at all units to improve accuracy. In UDA, PyramidNet is implemented with Shake-Drop regularization.

### PyramidNet Structure

```mermaid
flowchart TD
    A["Input Image"] --> B["Initial Convolution"]
    
    B --> C["Group 1\nPyramid Blocks"]
    C --> D["Group 2\nPyramid Blocks"]
    D --> E["Group 3\nPyramid Blocks"]
    
    E --> F["BatchNorm + ReLU"]
    F --> G["Global Average Pooling"]
    G --> H["Fully Connected"]
    H --> I["Output"]
    
    subgraph "Pyramid Block with Shake-Drop"
        J["Input"] --> K["BatchNorm + ReLU + Conv"]
        K --> L["BatchNorm + ReLU + Conv"]
        L --> M["Shake-Drop Operation"]
        J --> M
        M --> N["Output"]
    end
```

Sources: [image/main.py:248-250]()

For more details on Shake-Drop implementation, see [Shake-Drop and Shake-Shake](#4.2).

## Model Configuration in UDA

The model selection and configuration in UDA is centralized in the `main.py` file, where hyperparameters for each model are specified:

```mermaid
flowchart LR
    A["Command Line Arguments"] --> B["main() function"]
    
    B --> C["HParams Object Creation"]
    
    C --> D{"FLAGS.model_name switch"}
    
    D -->|"wrn"| E["Set wrn_size parameter\n(32 or 160)"]
    D -->|"shake_shake_32"| F["Set shake_shake_widen_factor=2"]
    D -->|"shake_shake_96"| G["Set shake_shake_widen_factor=6"]
    D -->|"shake_shake_112"| H["Set shake_shake_widen_factor=7"]
    D -->|"pyramid_net"| I["No additional parameters"]
    
    E --> J["train(hparams)"]
    F --> J
    G --> J
    H --> J
    I --> J
    
    J --> K["get_model_fn(hparams)"]
    K --> L["build_model() function"]
```

Sources: [image/main.py:602-628](), [image/main.py:149-151]()

## Model Architecture Integration with UDA

The model architectures are integrated with the UDA methodology through a common interface in the training pipeline:

| Stage | Description |
|-------|-------------|
| Model Selection | Command-line parameter `--model_name` selects the architecture |
| Model Construction | `build_model()` function creates the appropriate network |
| Feature Extraction | Model processes both labeled and augmented unlabeled images |
| Supervised Loss | Cross-entropy on labeled examples |
| Unsupervised Loss | Consistency between predictions on original and augmented unlabeled examples |
| Training | Combined loss with appropriate weighting trains the model |

Sources: [image/main.py:308-330](), [image/main.py:331-385]()

## Performance Considerations

The choice of model architecture significantly impacts both performance and computational requirements:

| Model | Parameters | Relative Speed | Accuracy (CIFAR-10 with 4000 labeled examples) |
|-------|------------|----------------|------------------------------------------------|
| WRN-28-2 | ~1.5M | Fast | ~94.7% |
| WRN-28-10 | ~36M | Slow | ~95.7% |
| Shake-Shake | Varies by width | Medium | ~96.0% |
| PyramidNet | ~26M | Slowest | ~96.3% |

These values are approximate and will vary based on specific hyperparameters and training conditions.

Sources: [README.md:18-24]()

## Summary

UDA supports multiple model architectures for image classification tasks. The flexibility to choose different architectures allows researchers to balance computational requirements, model capacity, and regularization strength. All supported architectures—Wide ResNet, Shake-Shake, and PyramidNet with Shake-Drop—integrate with the UDA methodology through a common interface, enabling consistent application of semi-supervised learning techniques across different model types.

---

# Page: Wide ResNet

# Wide ResNet

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [image/main.py](image/main.py)
- [image/randaugment/wrn.py](image/randaugment/wrn.py)

</details>



This document details the Wide ResNet (WRN) architecture implementation in the UDA (Unsupervised Data Augmentation) codebase. Wide ResNet is one of the primary model architectures used for image classification tasks within the UDA system. For information about other model architectures used in UDA, see [Model Architectures](#4) and [Shake-Drop and Shake-Shake](#4.2).

## 1. Overview

Wide ResNet is a variant of the ResNet architecture that decreases depth and increases width of residual networks to improve both computational efficiency and performance. The implementation in the UDA codebase follows the architecture described in the paper "Wide Residual Networks" (Zagoruyko & Komodakis, 2016) and is used primarily for CIFAR-10 and SVHN image classification tasks.

Sources: [image/randaugment/wrn.py:1-16]()

## 2. Architecture

The Wide ResNet architecture in UDA is implemented as a 28-layer network (WRN-28) with a configurable widening factor controlled by the `wrn_size` parameter. The standard model consists of:

1. Initial convolution layer
2. Three groups of residual blocks with increasing filter sizes
3. Batch normalization and ReLU activation
4. Global average pooling
5. Fully connected layer for classification

```mermaid
flowchart TD
    subgraph "Wide ResNet Architecture"
        A["Input Images"] --> B["Initial Conv (3×3)"]
        B --> C["Group 1: Residual Blocks\n(filters = wrn_size)"]
        C --> D["Group 2: Residual Blocks\n(filters = wrn_size×2)"]
        D --> E["Group 3: Residual Blocks\n(filters = wrn_size×4)"]
        E --> F["Batch Norm + ReLU"]
        F --> G["Global Average Pooling"]
        G --> H["Fully Connected Layer"]
        H --> I["Logits (num_classes)"]
    end
```

Sources: [image/randaugment/wrn.py:67-121]()

## 3. Residual Block Implementation

Each residual block in the Wide ResNet architecture follows a specific structure that includes a "residual connection" (or skip connection) that allows gradients to flow through the network more effectively during training.

```mermaid
flowchart TD
    subgraph "Residual Block Structure"
        A["Input x"] --> B["Batch Norm"]
        B --> C["ReLU"]
        C --> D["Conv 3×3\n(stride = s)"]
        D --> E["Batch Norm"]
        E --> F["ReLU"]
        F --> G["Conv 3×3\n(stride = 1)"]
        
        A --> |"If stride != 1 or\nfilter sizes don't match"| H["Conv 1×1\n(stride = s)"]
        H --> I["Addition"]
        G --> I
        I --> J["Output"]
    end
```

The residual block implementation has these key characteristics:

- Pre-activation design (batch normalization and ReLU before convolution)
- Two 3×3 convolutional layers with batch normalization and ReLU
- Optional 1×1 convolution on the shortcut path when dimensions change
- Parameter `update_bn` to control whether batch normalization statistics are updated

Sources: [image/randaugment/wrn.py:28-64]()

## 4. Model Construction

The main function `build_wrn_model` constructs the full Wide ResNet model with the following parameters:

| Parameter | Description |
|-----------|-------------|
| `images` | Input tensor of images |
| `num_classes` | Number of output classes for classification |
| `wrn_size` | Controls the width (number of filters) in the network |
| `update_bn` | Boolean to control batch normalization statistics updates |

The implementation creates a WRN-28 model with 4 blocks per residual group:

```mermaid
flowchart TD
    subgraph "WRN-28 Construction"
        A["Input"] --> B["Initial Conv Layer"]
        
        B --> C1["Group 1\nBlock 1 (stride=1)"]
        C1 --> C2["Group 1\nBlock 2"]
        C2 --> C3["Group 1\nBlock 3"]
        C3 --> C4["Group 1\nBlock 4"]
        
        C4 --> D1["Group 2\nBlock 1 (stride=2)"]
        D1 --> D2["Group 2\nBlock 2"]
        D2 --> D3["Group 2\nBlock 3"]
        D3 --> D4["Group 2\nBlock 4"]
        
        D4 --> E1["Group 3\nBlock 1 (stride=2)"]
        E1 --> E2["Group 3\nBlock 2"]
        E2 --> E3["Group 3\nBlock 3"]
        E3 --> E4["Group 3\nBlock 4"]
        
        E4 --> F["Final BN + ReLU"]
        F --> G["Global Avg Pool"]
        G --> H["FC Layer"]
        H --> I["Output Logits"]
    end
```

Key code details:
- Depth = 4 blocks × 3 groups × 2 layers per block + 2 = 28 layers
- Filter progression: [min(kernel_size, 16), kernel_size, kernel_size×2, kernel_size×4]
- Three groups with strides [1, 2, 2] for spatial dimension reduction

Sources: [image/randaugment/wrn.py:67-121]()

## 5. Integration with UDA

Wide ResNet is one of the model architectures available in the UDA framework, which can be selected through the `model_name` flag. The model interfaces with the rest of the UDA system through the `build_model` function in `main.py`.

```mermaid
flowchart LR
    subgraph "UDA Model Selection"
        A["UDA Training Pipeline"] --> B{"model_name selection"}
        B -->|"wrn"| C["build_wrn_model"]
        B -->|"shake_shake_32/96/112"| D["build_shake_shake_model"]
        B -->|"pyramid_net"| E["build_shake_drop_model"]
        
        C --> F["WRN Model"]
        D --> G["Shake-Shake Model"]
        E --> H["Pyramid Net Model"]
        
        F --> I["UDA Training\n(Supervised + Unsupervised Loss)"]
        G --> I
        H --> I
    end
```

The Wide ResNet model in UDA is configured through these parameters:

1. `wrn_size`: Controls the width of the network (default: 32 for WRN-28-2, 160 for WRN-28-10)
2. `num_classes`: Number of output classes (default: 10 for CIFAR-10/SVHN)

Sources: [image/main.py:149-158](), [image/main.py:221-258](), [image/main.py:611-613]()

## 6. Usage in the UDA Framework

To use the Wide ResNet model in UDA training, the following parameters need to be set:

```
--model_name=wrn  # Select Wide ResNet architecture
--wrn_size=32     # For WRN-28-2 (or 160 for WRN-28-10)
--task_name=cifar10  # Dataset selection (cifar10 or svhn)
```

When selected, the model is used in both the supervised path (with labeled data) and the unsupervised path (with augmented unlabeled data) of the UDA training pipeline.

```mermaid
flowchart TD
    subgraph "WRN in UDA Training Pipeline"
        A["Input Data"] --> B["Split Data"]
        B --> C["Labeled Data"]
        B --> D["Unlabeled Data"]
        
        C --> E["WRN Model\n(Shared Weights)"]
        
        D --> F["Original Examples"]
        D --> G["Augmented Examples"]
        
        F --> H["WRN Model\n(Shared Weights)"]
        G --> I["WRN Model\n(Shared Weights)"]
        
        E --> J["Supervised Loss"]
        H --> K["Consistency Loss"]
        I --> K
        
        J --> L["Total Loss"]
        K --> L
        
        L --> M["Model Update"]
    end
```

The Wide ResNet architecture is particularly effective in the UDA framework because:

1. It provides strong representational capacity for image features
2. It's efficient enough to process both labeled and unlabeled data
3. Its batch normalization layers help stabilize training with mixed data sources

Sources: [image/main.py:231-254](), [image/main.py:307-387]()

## 7. Performance Considerations

The Wide ResNet model size and computational requirements are determined by the `wrn_size` parameter:

- `wrn_size=32`: WRN-28-2 (~1.5M parameters)
- `wrn_size=160`: WRN-28-10 (~36M parameters)

The number of parameters scales quadratically with the widening factor, so larger models provide better accuracy but require more computational resources. In the UDA framework, the Wide ResNet model provides a good balance between model capacity and training efficiency.

Sources: [image/randaugment/wrn.py:81-88](), [image/main.py:156-158]()

---

# Page: Shake-Drop and Shake-Shake

# Shake-Drop and Shake-Shake

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [image/main.py](image/main.py)
- [image/randaugment/shake_drop.py](image/randaugment/shake_drop.py)

</details>



## Purpose and Scope

This document provides technical details about the Shake-Drop and Shake-Shake regularization techniques implemented as model architectures in the UDA (Unsupervised Data Augmentation) codebase. These architectures serve as powerful image classification models with built-in regularization mechanisms to improve generalization. This page covers implementation details, architecture specifications, and usage within the UDA framework. For information about the overall model architecture options, see [Model Architectures](#4). For specific details about Wide ResNet implementation, see [Wide ResNet](#4.1).

## Overview

Shake-Drop and Shake-Shake are advanced regularization techniques that enhance deep residual networks by introducing stochasticity during training. Both methods apply random scaling to skip connections but differ in their implementation and underlying network architectures.

```mermaid
flowchart TD
    subgraph "UDA Model Selection"
        A["main.py model_fn"] --> B{model_name}
        B -->|"pyramid_net"| C["build_shake_drop_model()"]
        B -->|"shake_shake_32/96/112"| D["build_shake_shake_model()"]
        B -->|"wrn"| E["build_wrn_model()"]
        
        C --> F["PyramidNet with Shake-Drop"]
        D --> G["ResNet with Shake-Shake"]
        E --> H["Wide ResNet"]
    end
```

Sources: [image/main.py:221-256](), [image/main.py:611-626]()

## Shake-Drop Architecture

### Key Concept

Shake-Drop applies stochastic regularization to a PyramidNet architecture by randomly scaling residual branches during both forward and backward passes. It uses different scaling factors for the forward and backward passes, creating a form of stochastic gradient training that helps prevent overfitting.

```mermaid
flowchart TB
    subgraph "Shake-Drop Bottleneck Architecture"
        input["Input"] --> bn1["BatchNorm + 1x1 Conv + ReLU"]
        bn1 --> conv3["3x3 Conv"]
        conv3 --> bn2["BatchNorm + ReLU"]
        bn2 --> conv1x1["1x1 Conv Expand"]
        conv1x1 --> bn3["BatchNorm"]
        
        bn3 --> scale["Stochastic Scaling<br>(Forward: α, Backward: β)"]
        
        input --> shortcut["Shortcut Connection<br>(Identity or Projection)"]
        
        scale --> add(("+"))
        shortcut --> add
        
        add --> output["Output"]
    end
```

Sources: [image/randaugment/shake_drop.py:53-96]()

### Implementation Details

The Shake-Drop model in UDA is implemented as a PyramidNet with bottleneck blocks. PyramidNet gradually increases the channel dimensions across layers, unlike traditional ResNets which maintain the same dimensions within each stage.

The stochastic regularization is applied through the following process:

1. Each bottleneck layer has a drop probability calculated based on layer depth
2. During training:
   - Sample a binary tensor from a Bernoulli distribution with the calculated probability
   - Sample random scaling factors α and β from specified ranges
   - Apply different scaling factors for forward and backward passes
3. During inference:
   - Use expected values of the stochastic components

```mermaid
flowchart TD
    subgraph "Shake-Drop Build Process"
        start["build_shake_drop_model()"] --> init["Initialize Parameters<br>α=200, depth=272<br>p_l=0.5"]
        init --> conv1["Initial Conv + BatchNorm"]
        
        conv1 --> stage1["Stage 1: n Bottleneck Blocks<br>stride=1"]
        stage1 --> stage2["Stage 2: n Bottleneck Blocks<br>First block stride=2"]
        stage2 --> stage3["Stage 3: n Bottleneck Blocks<br>First block stride=2"]
        
        stage3 --> final["Final BatchNorm + ReLU"]
        final --> pool["Global Average Pooling"]
        pool --> fc["Fully Connected Layer"]
    end
```

Sources: [image/randaugment/shake_drop.py:99-182]()

### Key Parameters

The Shake-Drop implementation uses the following fixed parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| depth | 272 | Total depth of the network |
| alpha | 200 | Controls the widening of channels throughout the network |
| p_l | 0.5 | Base drop probability |
| alpha_shake | [-1, 1] | Range for forward pass scaling factor |
| beta_shake | [0, 1] | Range for backward pass scaling factor |
| start_channel | 16 | Initial number of channels |
| n | 30 | Number of bottleneck blocks per stage ((depth-2)/9) |

Sources: [image/randaugment/shake_drop.py:114-125]()

## Shake-Shake Architecture

### Key Concept

Shake-Shake applies stochastic regularization to a ResNet architecture with dual residual branches. It randomly scales and combines the two branches during training, with different random weights used for forward and backward passes.

```mermaid
flowchart TB
    subgraph "Shake-Shake Basic Architecture"
        input["Input"] --> split[" "]
        
        split --> branch1["Branch 1<br>3x3 Conv + 3x3 Conv"]
        split --> branch2["Branch 2<br>3x3 Conv + 3x3 Conv"]
        split --> shortcut["Shortcut<br>(Identity or Projection)"]
        
        branch1 --> shake["Stochastic Mixing<br>Forward: α*Branch1 + (1-α)*Branch2<br>Backward: β*Branch1 + (1-β)*Branch2"]
        branch2 --> shake
        
        shake --> add(("+"))
        shortcut --> add
        
        add --> output["Output"]
    end
```

Sources: [image/main.py:254-256](), [image/main.py:614-622]()

### Implementation Details

The UDA codebase supports three configurations of Shake-Shake models with different widening factors:

1. shake_shake_32: Widening factor of 2
2. shake_shake_96: Widening factor of 6
3. shake_shake_112: Widening factor of 7

The main difference between these variants is the number of filters in each convolutional layer, which affects model capacity and computational requirements.

Sources: [image/main.py:614-622]()

## Integration with UDA

Both Shake-Drop and Shake-Shake are integrated into the UDA framework as model options for image classification tasks. They can be selected using the `model_name` flag when running experiments.

### Model Selection Process

```mermaid
flowchart LR
    start["main.py"] --> params["Parse Model Parameters"]
    params --> check{Check model_name}
    
    check -->|"wrn"| wrn["hparams.model_name = 'wrn'<br>hparams.wrn_size = FLAGS.wrn_size"]
    check -->|"shake_shake_32"| ss32["hparams.model_name = 'shake_shake'<br>hparams.shake_shake_widen_factor = 2"]
    check -->|"shake_shake_96"| ss96["hparams.model_name = 'shake_shake'<br>hparams.shake_shake_widen_factor = 6"]
    check -->|"shake_shake_112"| ss112["hparams.model_name = 'shake_shake'<br>hparams.shake_shake_widen_factor = 7"]
    check -->|"pyramid_net"| pyramid["hparams.model_name = 'pyramid_net'"]
    
    wrn --> train["train()"]
    ss32 --> train
    ss96 --> train
    ss112 --> train
    pyramid --> train
```

Sources: [image/main.py:611-628]()

### Usage in the Training Pipeline

The `build_model` function in `main.py` handles the model selection and constructs the appropriate architecture:

```mermaid
flowchart TD
    start["build_model()"] --> setup["Setup Batch Norm Parameters"]
    setup --> check{Check model_name}
    
    check -->|"pyramid_net"| pyramid["build_shake_drop_model()"]
    check -->|"shake_shake"| shake["build_shake_shake_model()"]
    check -->|"wrn"| wrn["build_wrn_model()"]
    
    pyramid --> return["Return Logits"]
    shake --> return
    wrn --> return
```

Sources: [image/main.py:221-258]()

## Configuration Parameters

### Command-line Arguments for Model Selection

To use these models in the UDA framework, specify the model using the `model_name` flag:

| Model Name | Description | Command Line Flag |
|------------|-------------|-------------------|
| pyramid_net | PyramidNet with Shake-Drop | `--model_name=pyramid_net` |
| shake_shake_32 | Shake-Shake with widening factor 2 | `--model_name=shake_shake_32` |
| shake_shake_96 | Shake-Shake with widening factor 6 | `--model_name=shake_shake_96` |
| shake_shake_112 | Shake-Shake with widening factor 7 | `--model_name=shake_shake_112` |

Sources: [image/main.py:149-151](), [image/main.py:611-626]()

## Performance Considerations

### When to Use These Models

- **Shake-Drop (PyramidNet)**: Best for tasks requiring high accuracy where computational cost is less of a concern. It has the largest parameter count among the UDA models, which typically results in higher accuracy at the cost of more training time and memory usage.

- **Shake-Shake**: Provides a good balance between regularization and computational efficiency. The different widening factors (32, 96, 112) offer flexibility to match performance requirements:
  - shake_shake_32: Lightest option, suitable for limited compute resources
  - shake_shake_96: Medium capacity, good balance of performance and efficiency
  - shake_shake_112: Highest capacity Shake-Shake variant, closest to Shake-Drop performance

Both architectures are particularly effective in semi-supervised learning settings like UDA, where they help prevent overfitting on the limited labeled data while leveraging the regularization benefits on unlabeled data.

Sources: [image/main.py:149-151](), [image/main.py:611-626]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [image/main.py](image/main.py)
- [image/utils.py](image/utils.py)

</details>



This document provides a comprehensive explanation of the UDA (Unsupervised Data Augmentation) training pipeline, focusing on how the system trains models using both supervised and unsupervised learning components. The training pipeline is the core mechanism that enables UDA to leverage unlabeled data through consistency training to improve model performance.

For information about specific data loading processes, see [Data Loading](#5.1). For details about specific loss functions used in UDA, see [Loss Functions](#5.2).

## Training Pipeline Overview

The UDA training pipeline implements a semi-supervised learning approach that uses both labeled and unlabeled data. The key innovation is the consistency training component that forces the model to produce similar predictions for original and augmented versions of the same unlabeled examples.

```mermaid
flowchart TD
    subgraph "UDA Training Pipeline"
        A["Input Data"] --> B["Data Processing"]
        B --> C["Model_fn"]
        
        C --> D["Supervised Branch"]
        C --> E["Unsupervised Branch"]
        
        D --> F["Cross-Entropy Loss"]
        E --> G["Consistency Loss"]
        
        F --> H["Total Loss"]
        G --> |"unsup_coeff"| H
        
        H --> I["Optimizer"]
        I --> J["Training Op"]
        J --> K["EMA Update"]
        
        L["Training Signal Annealing (TSA)"] --> F
        M["Confidence Thresholding"] --> G
    end
```

Sources: [image/main.py:518-599]()

## Core Components

### Model Function

The model function (`get_model_fn`) is the heart of the training pipeline, defining how the model processes input data, computes losses, and updates parameters during training. It also handles evaluation logic.

```mermaid
flowchart LR
    A["model_fn"] --> B["Features, Labels, Mode, Params"]
    B --> C{"Mode?"}
    
    C -->|"TRAIN"| D["Training Logic"]
    C -->|"EVAL"| E["Evaluation Logic"]
    
    D --> F["build_model()"]
    F --> G["Calculate Losses"]
    G --> H["Apply Optimizer"]
    H --> I["Return TPUEstimatorSpec"]
    
    E --> J["build_model()"]
    J --> K["Calculate Metrics"]
    K --> L["Return TPUEstimatorSpec"]
```

Sources: [image/main.py:307-515]()

### Loss Calculation

UDA's loss function combines supervised and unsupervised components, with several techniques to improve training stability and effectiveness.

```mermaid
flowchart TD
    subgraph "Loss Calculation"
        A["sup_logits"] --> B["Cross-Entropy Loss"]
        C["sup_labels"] --> B
        
        D["ori_logits"] --> E["KL Divergence"]
        F["aug_logits"] --> E
        
        B --> |"TSA Applied"| G["avg_sup_loss"]
        E --> |"Confidence Thresholding"| H["avg_unsup_loss"]
        
        G --> I["total_loss"]
        H --> |"unsup_coeff"| I
        
        I --> |"Weight Decay"| J["Final Loss"]
    end
```

Sources: [image/main.py:334-390]()

## Training Process in Detail

### Supervised Learning Component

The supervised learning component uses labeled data to compute a standard cross-entropy loss, optionally with Training Signal Annealing (TSA) to gradually release the training signals.

```python
# Supervised loss calculation
sup_loss = tf.nn.sparse_softmax_cross_entropy_with_logits(
    labels=sup_labels,
    logits=sup_logits)

# Apply TSA if specified
if FLAGS.tsa:
    sup_loss, avg_sup_loss = anneal_sup_loss(sup_logits, sup_labels, sup_loss,
                                            global_step, metric_dict)
else:
    avg_sup_loss = tf.reduce_mean(sup_loss)
```

Sources: [image/main.py:334-344]()

### Unsupervised Learning Component

The unsupervised learning component computes a consistency loss between predictions on original and augmented versions of unlabeled examples.

```mermaid
flowchart TD
    A["Unlabeled Data"] --> B["Original Examples"]
    A --> C["Augmented Examples"]
    
    B --> D["Compute ori_logits"]
    C --> E["Compute aug_logits"]
    
    D --> F["KL Divergence Loss"]
    E --> F
    
    G["Confidence Threshold"] --> |"Optional"| F
    
    F --> H["avg_unsup_loss"]
```

Sources: [image/main.py:347-386]()

### Training Signal Annealing (TSA)

TSA is a technique to gradually release the training signals on labeled data as the model becomes more confident. This helps prevent the model from overfitting to the limited labeled data.

```python
def get_tsa_threshold(schedule, global_step, num_train_steps, start, end):
  step_ratio = tf.to_float(global_step) / tf.to_float(num_train_steps)
  if schedule == "linear_schedule":
    coeff = step_ratio
  elif schedule == "exp_schedule":
    scale = 5
    # [exp(-5), exp(0)] = [1e-2, 1]
    coeff = tf.exp((step_ratio - 1) * scale)
  elif schedule == "log_schedule":
    scale = 5
    # [1 - exp(0), 1 - exp(-5)] = [0, 0.99]
    coeff = 1 - tf.exp((-step_ratio) * scale)
  return coeff * (end - start) + start
```

Sources: [image/main.py:178-190]()

### Confidence Thresholding

Confidence thresholding filters out uncertain predictions on unlabeled data, focusing the unsupervised loss on high-confidence examples.

```python
if FLAGS.uda_confidence_thresh != -1:
    ori_prob = tf.nn.softmax(ori_logits, axis=-1)
    largest_prob = tf.reduce_max(ori_prob, axis=-1)
    loss_mask = tf.cast(tf.greater(
        largest_prob, FLAGS.uda_confidence_thresh), tf.float32)
    metric_dict["unsup/high_prob_ratio"] = tf.reduce_mean(loss_mask)
    loss_mask = tf.stop_gradient(loss_mask)
    aug_loss = aug_loss * loss_mask
    metric_dict["unsup/high_prob_loss"] = tf.reduce_mean(aug_loss)
```

Sources: [image/main.py:367-375]()

## Optimization Strategy

### Learning Rate Schedule

UDA uses a cosine learning rate schedule with optional warmup steps:

```mermaid
flowchart LR
    A["global_step"] --> B{"Warmup?"}
    
    B -->|"Yes (step < warmup_steps)"| C["Linear Warmup"]
    B -->|"No (step >= warmup_steps)"| D["Cosine Decay"]
    
    C --> E["learning_rate"]
    D --> E
    
    E --> F["MomentumOptimizer"]
```

Sources: [image/main.py:443-460]()

### Exponential Moving Average (EMA)

EMA maintains a moving average of model parameters to improve stability and generalization:

```python
if FLAGS.moving_average_decay > 0.:
    ema = tf.train.ExponentialMovingAverage(
        decay=FLAGS.moving_average_decay)
    ema_vars = utils.get_all_variable()
    
    # In training
    with tf.control_dependencies([train_op]):
        train_op = ema.apply(ema_vars)
    
    # In evaluation
    if FLAGS.moving_average_decay > 0:
        restore_vars_dict = ema.variables_to_restore(ema_vars)
        scaffold_fn = functools.partial(
            _scaffold_fn,
            restore_vars_dict=restore_vars_dict)
```

Sources: [image/main.py:401-412](), [image/main.py:471-473]()

## Model Selection and Configuration

UDA supports multiple model architectures for image classification tasks:

```mermaid
flowchart TD
    A["build_model()"] --> B{"model_name"}
    
    B -->|"wrn"| C["build_wrn_model()"]
    B -->|"pyramid_net"| D["build_shake_drop_model()"]
    B -->|"shake_shake"| E["build_shake_shake_model()"]
    
    C --> F["Return logits"]
    D --> F
    E --> F
```

Sources: [image/main.py:221-257](), [image/main.py:611-626]()

## Execution Flow

The main training loop orchestrates the entire training process:

```mermaid
flowchart TD
    A["main()"] --> B["Initialize hparams"]
    B --> C["train()"]
    
    C --> D["Create input_fn"]
    D --> E["Create model_fn"]
    E --> F["Create TPU estimator"]
    
    F --> G{"dev_size != -1?"}
    
    G -->|"Yes"| H["Alternate Training and Evaluation"]
    G -->|"No"| I{"do_train?"}
    
    I -->|"Yes"| J["estimator.train()"]
    I -->|"No"| K{"do_eval?"}
    
    K -->|"Yes"| L["estimator.evaluate()"]
    K -->|"No"| M["End"]
    
    J --> K
```

Sources: [image/main.py:518-599](), [image/main.py:602-628]()

## Hardware Support

The training pipeline supports both GPU and TPU execution:

| Hardware | Configuration                                      | Implementation Notes                              |
|----------|---------------------------------------------------|--------------------------------------------------|
| GPU      | `use_tpu=False`                                   | Uses `tf.train.LoggingTensorHook` for logging    |
| TPU      | `use_tpu=True`, requires TPU-specific parameters | Uses host_call for logging via Summary API       |

Sources: [image/main.py:44-62](), [image/main.py:486-511](), [image/utils.py:34-72]()

## Key Parameters

The training pipeline can be configured with numerous parameters to control the training process:

| Parameter Category  | Key Parameters                                   | Description                                             |
|---------------------|--------------------------------------------------|--------------------------------------------------------|
| UDA Configuration   | `sup_size`, `unsup_ratio`, `unsup_coeff`, `tsa`  | Controls supervised/unsupervised learning balance       |
| Model Selection     | `model_name`, `wrn_size`                         | Selects model architecture                              |
| Training Process    | `train_batch_size`, `train_steps`, `save_steps`  | Controls training loop execution                        |
| Optimization        | `learning_rate`, `weight_decay_rate`, `warmup_steps` | Controls optimizer behavior                         |
| Hardware            | `use_tpu`, `tpu`, `tpu_zone`, `master`           | Controls hardware execution environment                 |

Sources: [image/main.py:68-103](), [image/main.py:127-145](), [image/main.py:148-158](), [image/main.py:161-169]()

## Summary

The UDA training pipeline implements a semi-supervised learning approach that leverages both labeled and unlabeled data to improve model performance. The key components include:

1. Supervised loss using labeled data (with optional TSA)
2. Unsupervised loss that enforces consistency between predictions on original and augmented examples
3. Learning rate scheduling with warmup and cosine decay
4. Exponential Moving Average (EMA) of model parameters
5. Support for multiple model architectures 
6. Hardware flexibility with GPU/TPU support

These components work together to effectively leverage unlabeled data, making UDA a powerful semi-supervised learning method for image classification tasks.

Sources: [image/main.py:15-16](), [image/main.py:307-515](), [image/main.py:518-599]()

---

# Page: Data Loading

# Data Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [image/data.py](image/data.py)
- [image/main.py](image/main.py)

</details>



## Purpose and Scope

This document describes the data loading mechanism in the UDA (Unsupervised Data Augmentation) system. It covers how datasets are prepared, processed, and fed into training pipelines, with a focus on handling both supervised (labeled) and unsupervised (unlabeled) data. For information about loss functions that operate on the loaded data, see [Loss Functions](#5.2).

## Overview

The UDA data loading pipeline manages the flow of data from disk-based TFRecord files to model training. It supports semi-supervised learning by processing both labeled examples for supervised loss and unlabeled examples for consistency training through augmentation.

```mermaid
flowchart TD
    subgraph "Data Loading Pipeline"
        A["TFRecord Files"] --> B["Data Loading Function"]
        B --> C["Dataset Creation"]
        C --> D["Preprocessing/Augmentation"]
        D --> E["Batch Formation"]
        E --> F["Model Training"]
    end
    
    subgraph "Data Types"
        G["Supervised Data (Labeled)"] --> B
        H["Unsupervised Data (Unlabeled+Augmented)"] --> B
    end
```

Sources: [image/data.py:144-207](), [image/main.py:518-536]()

## Dataset Organization

UDA organizes data in TFRecord format, with separate files for supervised and unsupervised data. The naming convention reflects dataset characteristics, including split type and supervision size.

```mermaid
flowchart LR
    A["Data Directory"] --> B["Supervised Data Files"]
    A --> C["Unsupervised Data Files"]
    
    B --> D["train-full.tfrecord"]
    B --> E["train-size_XXXX.tfrecord"]
    B --> F["test.tfrecord"]
    B --> G["dev-size_XXXX.tfrecord"]
    
    C --> H["unsup-0.tfrecord"]
    C --> I["unsup-1.tfrecord"]
    C --> J["..."]
    
    subgraph "Filename Format Functions"
        K["format_sup_filename()"]
        L["format_unsup_filename()"]
    end
```

Sources: [image/data.py:34-47]()

## Input Function Generation

The core of the data loading system is the `get_input_fn` function, which creates a callable function that TensorFlow can use to build input pipelines. This function handles configuration for both supervised and unsupervised data sources.

### Key Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| data_dir | string | Directory containing TFRecord files |
| split | string | Data split ('train', 'test', or 'dev') |
| task_name | string | Task identifier ('cifar10' or 'svhn') |
| sup_size | int | Number of supervised examples (-1 for all) |
| unsup_ratio | int | Ratio of unsupervised to supervised examples |
| aug_copy | int | Number of augmentation copies |

Sources: [image/data.py:144-147]()

## Dataset Creation Process

The data loading process follows these steps:

1. Format filenames for supervised and unsupervised data
2. Create dataset objects from TFRecord files
3. Apply preprocessing and augmentation
4. Batch data for model consumption
5. Merge supervised and unsupervised datasets if needed

```mermaid
sequenceDiagram
    participant I as "Input Function"
    participant S as "Supervised Dataset"
    participant U as "Unsupervised Dataset"
    participant M as "Merged Dataset"
    participant T as "Training Loop"
    
    I->>S: Create from sup_file_list
    I->>S: Apply augmentation
    I->>S: Batch (per_core_bsz)
    
    alt unsup_ratio > 0
        I->>U: Create from aug_file_list
        I->>U: Apply augmentation
        I->>U: Batch (per_core_bsz * unsup_ratio)
        I->>M: Zip and flatten datasets
        M->>T: Feed batches
    else
        S->>T: Feed batches
    end
```

Sources: [image/data.py:148-205]()

## Record Structure and Parsing

The system defines different record specifications for supervised and unsupervised data:

### Supervised Records
```
{
  "image": FixedLenFeature([32 * 32 * 3], tf.float32),
  "label": FixedLenFeature([1], tf.int64)
}
```

### Unsupervised Records
```
{
  "ori_image": FixedLenFeature([32 * 32 * 3], tf.float32),
  "aug_image": FixedLenFeature([32 * 32 * 3], tf.float32)
}
```

The record parser reshapes image data to 3D tensors (32×32×3) and applies standard augmentations like flipping and cropping.

Sources: [image/data.py:73-86](), [image/data.py:154-157](), [image/data.py:172-175]()

## Augmentation Techniques

UDA uses both standard and specialized augmentation techniques:

1. **Standard augmentations** (applied to supervised data):
   - Random flipping (for CIFAR-10)
   - Random cropping (padding followed by cropping)

2. **UDA-specific augmentations** (applied to unsupervised data):
   - RandAugment for images (handled outside the data loading pipeline)
   - Original and augmented versions of the same examples are paired

```mermaid
flowchart LR
    A["Input Image"] --> B{"Task = CIFAR-10?"}
    B -- Yes --> C["Random Flip"]
    B -- No --> D["Skip Flip"]
    C --> E["Random Crop"]
    D --> E
    E --> F["Augmented Image"]
    
    subgraph "Augmentation Functions"
        G["flip()"]
        H["crop()"]
    end
```

Sources: [image/data.py:67-71](), [image/data.py:121-141]()

## Supervised and Unsupervised Data Flow

The data loading system supports both fully supervised and semi-supervised learning modes by configuring the `unsup_ratio` parameter:

```mermaid
flowchart TD
    A["get_input_fn()"] --> B{"unsup_ratio > 0?"}
    
    B -- No --> C["Supervised-Only Mode"]
    B -- Yes --> D["Semi-Supervised Mode"]
    
    C --> E["Single Supervised Dataset"]
    D --> F["Supervised Dataset"]
    D --> G["Unsupervised Dataset"]
    
    F --> H["Dataset.zip()"]
    G --> H
    
    H --> I["flatten_input()"]
    
    E --> J["Model Training"]
    I --> J
    
    subgraph "Training Batch Keys"
        K["Supervised: image, label"]
        L["Unsupervised: ori_image, aug_image"]
    end
```

Sources: [image/data.py:169-203](), [image/main.py:317-320]()

## Integration with Training Pipeline

The data loading system integrates with the training pipeline in `main.py`. The input function is used to create dataset objects that feed data to the model:

```mermaid
flowchart LR
    subgraph "Data Loading"
        A["get_input_fn()"] --> B["Input Function"]
    end
    
    subgraph "Training Configuration"
        C["task_name (cifar10/svhn)"]
        D["sup_size"]
        E["unsup_ratio"]
        F["aug_copy"]
    end
    
    C --> A
    D --> A
    E --> A
    F --> A
    
    B --> G["TPU Estimator"]
    
    G --> H["Model Training"]
    G --> I["Model Evaluation"]
    
    subgraph "Data Flow in Model"
        J["Supervised Loss"]
        K["Unsupervised Consistency Loss"]
    end
```

Sources: [image/main.py:517-565](), [image/main.py:316-386]()

## Batch Construction

The system builds batches differently for supervised and unsupervised data:

1. **Supervised batches**: Size is determined by `train_batch_size`
2. **Unsupervised batches**: Size is `train_batch_size * unsup_ratio`

Both types of batches are preprocessed, shuffled, and prefetched to optimize training performance.

When both supervised and unsupervised data are used, the following configuration applies:

```
Total batch size = train_batch_size + (train_batch_size * unsup_ratio)
```

Sources: [image/data.py:109-116](), [image/main.py:570-589]()

## Technical Implementation Details

### Dataset Preparation Pipeline

```mermaid
flowchart TB
    A["TFRecord Files"] --> B["tf.data.TFRecordDataset"]
    B --> C["parallel_interleave (4 files)"]
    C --> D{"is_training?"}
    D -- Yes --> E["shuffle(100000)"]
    E --> F["repeat()"]
    D -- No --> G["No shuffle/repeat"]
    F --> H["map(parser, 32 parallel calls)"]
    G --> H
    H --> I["batch(per_core_bsz)"]
    I --> J{"is_training?"}
    J -- Yes --> K["shuffle(512)"]
    K --> L["prefetch(1)"]
    J -- No --> L
```

Sources: [image/data.py:88-117]()

### Data Processing Functions

The data loading pipeline makes extensive use of TensorFlow's dataset API for efficient data processing. Key functions include:

1. `get_dataset`: Creates a dataset from file prefixes with proper preprocessing
2. `parser`: Parses TFRecord examples and reshapes image data
3. `flip` and `crop`: Standard image augmentation techniques
4. `flatten_input`: Combines multiple dataset features into a single dictionary

Sources: [image/data.py:61-142](), [image/data.py:191-197]()

---

# Page: Loss Functions

# Loss Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [image/main.py](image/main.py)

</details>



This page documents the various loss functions implemented in the UDA (Unsupervised Data Augmentation) codebase and how they work together to enable semi-supervised learning. The loss functions form a critical component of the training pipeline, determining how the model learns from both labeled and unlabeled data.

## Overview of Loss Functions in UDA

UDA combines multiple loss functions to effectively utilize both labeled and unlabeled data:

1. **Supervised Loss**: Standard cross-entropy loss applied to labeled examples
2. **Unsupervised Loss**: Consistency loss between predictions on original and augmented unlabeled examples
3. **Training Signal Annealing (TSA)**: Technique to gradually release labeled training signals
4. **Confidence Thresholding**: Masks out low-confidence examples in unsupervised loss
5. **Entropy Minimization**: Optional loss to encourage confident predictions
6. **Weight Decay**: Regularization to prevent overfitting

```mermaid
flowchart TD
    subgraph "UDA Loss Functions"
        A["Input Data"] --> B{"Labeled or\nUnlabeled?"}
        
        B -->|"Labeled"| C["Supervised Path"]
        B -->|"Unlabeled"| D["Unsupervised Path"]
        
        C --> E["Cross-entropy Loss"]
        E --> F["Apply TSA\n(if enabled)"]
        
        D --> G["Original Example\nPredictions"]
        D --> H["Augmented Example\nPredictions"]
        
        G --> I["KL Divergence Loss"]
        H --> I
        
        I --> J["Apply Confidence\nThresholding\n(if enabled)"]
        
        F --> K["Total Loss"]
        J --> K
        
        L["Entropy Minimization\n(if enabled)"] --> K
        
        K --> M["Apply Weight Decay"]
        M --> N["Final Loss"]
    end
```

Sources: [image/main.py:334-390]()

## Supervised Loss

The supervised loss is calculated using the standard cross-entropy loss function for the labeled examples:

```mermaid
flowchart LR
    A["Labeled Examples"] --> B["Model"]
    B --> C["Logits"]
    D["Ground Truth Labels"] --> E["Cross-entropy Loss"]
    C --> E
    E --> F["Supervised Loss"]
```

### Implementation

The supervised loss is implemented using TensorFlow's `sparse_softmax_cross_entropy_with_logits` function:

```
sup_loss = tf.nn.sparse_softmax_cross_entropy_with_logits(
    labels=sup_labels,
    logits=sup_logits)
```

Sources: [image/main.py:334-336]()

### Training Signal Annealing (TSA)

Training Signal Annealing is an optional technique that gradually releases the training signals from labeled data as training progresses. This helps the model focus on difficult examples and prevents it from overfitting to the limited labeled data.

```mermaid
flowchart TD
    A["Supervised Loss"] --> B["Calculate Prediction\nConfidence"]
    B --> C["Compare with\nThreshold"]
    D["TSA Schedule\n(linear/exp/log)"] --> E["Dynamic Threshold"]
    E --> C
    C --> F["Create Loss Mask\n(mask confident examples)"]
    F --> G["Apply Mask to\nSupervised Loss"]
    G --> H["Masked Supervised Loss"]
```

The TSA threshold is calculated using one of three schedules:
- **Linear schedule**: Threshold increases linearly with training steps
- **Exponential schedule**: Threshold increases exponentially
- **Logarithmic schedule**: Threshold increases logarithmically

Sources: [image/main.py:178-190](), [image/main.py:270-290]()

## Unsupervised Loss (Consistency Loss)

The unsupervised loss is the core component of UDA, enforcing consistency between predictions on original unlabeled examples and their augmented versions.

```mermaid
flowchart LR
    A["Unlabeled Examples"] --> B["Original Examples"]
    A --> C["Data Augmentation"]
    C --> D["Augmented Examples"]
    
    B --> E["Model"]
    D --> F["Model (shared weights)"]
    
    E --> G["Original Logits"]
    F --> H["Augmented Logits"]
    
    G --> I["KL Divergence Loss\n(consistency loss)"]
    H --> I
    
    I --> J["Unsupervised Loss"]
```

### Implementation

The consistency loss is implemented using KL divergence between the prediction distributions:

```
aug_loss = _kl_divergence_with_logits(
    p_logits=tf.stop_gradient(ori_logits_tgt),
    q_logits=aug_logits)
```

The `_kl_divergence_with_logits` function calculates the KL divergence between two sets of logits:

```
def _kl_divergence_with_logits(p_logits, q_logits):
  p = tf.nn.softmax(p_logits)
  log_p = tf.nn.log_softmax(p_logits)
  log_q = tf.nn.log_softmax(q_logits)

  kl = tf.reduce_sum(p * (log_p - log_q), -1)
  return kl
```

Note that `tf.stop_gradient` is used to prevent gradients from flowing through the original logits, meaning the model is trained to make the predictions on augmented examples similar to those on original examples, not vice versa.

Sources: [image/main.py:261-267](), [image/main.py:363-365]()

### Confidence Thresholding

Confidence thresholding is an optional technique that masks out examples with low-confidence predictions in the unsupervised loss calculation:

```mermaid
flowchart TD
    A["Original Example\nPredictions"] --> B["Calculate Maximum\nPrediction Probability"]
    B --> C{"Probability >\nThreshold?"}
    C -->|"Yes"| D["Include in Loss"]
    C -->|"No"| E["Exclude from Loss"]
    D --> F["Filtered Unsupervised Loss"]
    E --> F
```

This helps focus the unsupervised training on examples that the model is already fairly confident about, preventing the reinforcement of incorrect predictions.

Sources: [image/main.py:367-375]()

## Entropy Minimization

Entropy minimization is an optional loss component that encourages the model to make more confident predictions on unlabeled data:

```mermaid
flowchart LR
    A["Original Logits"] --> B["Calculate Entropy"]
    B --> C["Entropy Minimization Loss"]
    C --> D["Scaled by ent_min_coeff"]
    D --> E["Added to Total Loss"]
```

Lower entropy corresponds to more concentrated (confident) probability distributions. By minimizing entropy, the model is encouraged to assign higher probabilities to one class rather than being uncertain.

Sources: [image/main.py:298-304](), [image/main.py:377-382]()

## Loss Combination

The final loss combines the supervised loss, unsupervised loss (if enabled), entropy minimization loss (if enabled), and weight decay:

```mermaid
flowchart TD
    A["Supervised Loss"] --> B["Total Loss"]
    
    C["Unsupervised Loss"] --> D["Scaled by unsup_coeff"]
    D --> B
    
    E["Entropy Minimization\nLoss (optional)"] --> F["Scaled by ent_min_coeff"]
    F --> B
    
    B --> G["Apply Weight Decay"]
    G --> H["Final Loss"]
    
    I["global_step"] --> J["Learning Rate Schedule"]
    J --> K["Optimizer"]
    H --> K
```

The relative importance of the unsupervised loss is controlled by the `unsup_coeff` parameter, which is typically set to 1 but can be increased for scenarios with extremely few labeled samples.

Sources: [image/main.py:384-390]()

## Data Flow Through Loss Functions

The following diagram illustrates how data flows through the UDA model and various loss functions during training:

```mermaid
flowchart TD
    subgraph "Data Processing"
        A["Dataset"] --> B["Labeled Data"]
        A --> C["Unlabeled Data"]
        C --> D["Original Examples"]
        C --> E["Augmented Examples"]
    end
    
    subgraph "Model"
        F["Shared Neural Network"] --> G["Forward Pass"]
    end
    
    subgraph "Loss Functions"
        H["Supervised Loss\nget_sup_loss()"] --> I["Apply TSA\nanneal_sup_loss()"]
        J["Unsupervised Loss\n_kl_divergence_with_logits()"] --> K["Apply Confidence Thresholding"]
        L["Entropy Minimization\nget_ent()"]
    end
    
    subgraph "Loss Combination"
        M["Total Loss\ntotal_loss = avg_sup_loss + unsup_coeff * avg_unsup_loss + ent_min_coeff * ent_min_loss"]
        N["Weight Decay\nutils.decay_weights()"]
        O["Optimization\ntf.train.MomentumOptimizer()"]
    end
    
    B --> G
    D --> G
    E --> G
    
    G --> H
    G --> J
    G --> L
    
    I --> M
    K --> M
    L --> M
    M --> N
    N --> O
```

Sources: [image/main.py:344-390](), [image/main.py:457-460]()

## Configuration Parameters

The UDA loss functions can be configured using the following parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `unsup_ratio` | Ratio of unlabeled to labeled batch size | 0 |
| `unsup_coeff` | Coefficient for unsupervised loss | 1 |
| `tsa` | Training Signal Annealing schedule | "" (disabled) |
| `uda_confidence_thresh` | Threshold for confidence filtering | -1 (disabled) |
| `uda_softmax_temp` | Temperature for softmax in KL divergence | -1 (normal softmax) |
| `ent_min_coeff` | Coefficient for entropy minimization | 0 (disabled) |
| `weight_decay_rate` | Rate for weight decay regularization | 5e-4 |

Sources: [image/main.py:68-106](), [image/main.py:161-166]()

## Practical Considerations

When implementing UDA for your own tasks, consider the following:

1. **Balancing supervised and unsupervised losses** - adjust `unsup_coeff` based on the amount of labeled data
2. **Using confidence thresholding** - helps prevent reinforcement of incorrect predictions
3. **Applying TSA** - particularly useful when labeled data is very limited
4. **Adding entropy minimization** - can help improve model confidence, especially for difficult classification tasks

The configuration of these loss functions significantly impacts the performance of UDA and should be tuned based on the specific dataset and task.

Sources: [image/main.py:334-390]()

---

# Page: Execution Guide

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

# Page: GPU Training

# GPU Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [image/scripts/run_cifar10_gpu.sh](image/scripts/run_cifar10_gpu.sh)
- [image/scripts/run_svhn_gpu.sh](image/scripts/run_svhn_gpu.sh)

</details>



## Purpose and Scope

This document provides detailed instructions for running UDA (Unsupervised Data Augmentation) experiments on GPU hardware. It covers configuration parameters, execution commands, and expected performance for image classification tasks. For training on TPU hardware, see [TPU Training](#6.2).

## GPU Training Overview

UDA can be run efficiently on GPU hardware for both CIFAR-10 and SVHN image classification tasks. The codebase includes dedicated scripts that simplify the process of launching experiments with various configurations of supervised data sizes.

```mermaid
flowchart TD
    A["GPU Training Scripts"] --> B["run_cifar10_gpu.sh"]
    A --> C["run_svhn_gpu.sh"]
    
    B --> D["main.py with GPU Config"]
    C --> D
    
    D --> E["Image Classification Pipeline"]
    E --> F["Model Training"]
    E --> G["Evaluation"]
    
    F --> H["Supervised Loss"]
    F --> I["Unsupervised Loss"]
    
    subgraph "Configuration Parameters"
        J["sup_size: amount of labeled data"]
        K["unsup_ratio: ratio of unlabeled to labeled data"]
        L["train_batch_size: batch size for training"]
        M["uda_confidence_thresh: threshold for consistency training"]
        N["uda_softmax_temp: temperature for softmax predictions"]
    end
    
    J --> D
    K --> D
    L --> D
    M --> D
    N --> D
```

Sources: [image/scripts/run_cifar10_gpu.sh:17-42](), [image/scripts/run_svhn_gpu.sh:17-42]()

## Key Configuration Parameters

The following parameters are essential for GPU training in UDA:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `sup_size` | Number of labeled examples to use | 4000, 2000, 1000, 500, 250 |
| `unsup_ratio` | Ratio of unlabeled to labeled data in each batch | 7 |
| `train_batch_size` | Batch size for training | 64 |
| `uda_confidence_thresh` | Confidence threshold for unsupervised examples | 0.8 |
| `uda_softmax_temp` | Temperature parameter for softmax | 0.4 |
| `train_steps` | Total number of training steps | 500000 |

Sources: [image/scripts/run_cifar10_gpu.sh:28-40](), [image/scripts/run_svhn_gpu.sh:28-40]()

## Running CIFAR-10 Experiments on GPU

To run CIFAR-10 experiments on GPU with different amounts of labeled data, use the provided script:

```bash
bash image/scripts/run_cifar10_gpu.sh
```

This executes training for 5 different supervised data sizes (4000, 2000, 1000, 500, 250) sequentially, with the following key settings:
- Unsupervised ratio: 7 (7 unlabeled examples for each labeled example)
- Batch size: 64
- Confidence threshold: 0.8
- Softmax temperature: 0.4
- Training steps: 500,000

The expected accuracy results for CIFAR-10:
- 4000 labeled examples: 95.68% ± 0.08%
- 2000 labeled examples: 95.27% ± 0.14%
- 1000 labeled examples: 95.25% ± 0.10%
- 500 labeled examples: 95.20% ± 0.09%
- 250 labeled examples: 94.57% ± 0.96%

Sources: [image/scripts/run_cifar10_gpu.sh:19-41]()

## Running SVHN Experiments on GPU

To run SVHN (Street View House Numbers) experiments on GPU, use:

```bash
bash image/scripts/run_svhn_gpu.sh
```

Like with CIFAR-10, this executes training for 5 different supervised data sizes with the same hyperparameters. 

The expected accuracy results for SVHN:
- 4000 labeled examples: 97.72% ± 0.10%
- 2000 labeled examples: 97.80% ± 0.06%
- 1000 labeled examples: 97.77% ± 0.07%
- 500 labeled examples: 97.73% ± 0.09%
- 250 labeled examples: 97.28% ± 0.40%

Sources: [image/scripts/run_svhn_gpu.sh:19-41]()

## GPU Training Workflow

The following diagram illustrates the workflow of the GPU training process in UDA:

```mermaid
flowchart LR
    A["GPU Script"] --> B["main.py"]
    
    B --> C["Dataset Loading"]
    C --> |"Labeled Data (sup_size)"| D["Supervised Batch"]
    C --> |"Unlabeled Data (sup_size * unsup_ratio)"| E["Unsupervised Batch"]
    
    D --> F["Supervised Forward Pass"]
    F --> G["Supervised Loss"]
    
    E --> H["Original Examples"]
    E --> I["Augmentation"]
    I --> J["Augmented Examples"]
    
    H --> K["Forward Pass"]
    J --> L["Forward Pass"]
    
    K --> |"Predictions"| M["Consistency Training"]
    L --> |"Predictions"| M
    
    M --> |"Filter by confidence_thresh"| N["Unsupervised Loss"]
    
    G --> O["Total Loss"]
    N --> |"Weighted by unsup_coeff"| O
    
    O --> P["Optimizer Step"]
    P --> Q["Evaluation"]
    
    subgraph "Key Configuration Files"
        R["run_cifar10_gpu.sh / run_svhn_gpu.sh"]
    end
    
    R --> A
```

Sources: [image/scripts/run_cifar10_gpu.sh:28-41](), [image/scripts/run_svhn_gpu.sh:28-41]()

## Directory Structure for GPU Training

```mermaid
flowchart TD
    A["GPU Training"] --> B["Input Data"]
    A --> C["Script Execution"]
    A --> D["Output Models"]
    
    B --> B1["data/proc_data/cifar10"]
    B --> B2["data/proc_data/svhn"]
    
    C --> C1["image/scripts/run_cifar10_gpu.sh"]
    C --> C2["image/scripts/run_svhn_gpu.sh"]
    
    D --> D1["ckpt/cifar10_gpu_<sup_size>"]
    D --> D2["ckpt/svhn_gpu_<sup_size>"]
    
    C1 --> E["main.py"]
    C2 --> E
    
    E --> F["Training Loop"]
    F --> G["Evaluation"]
    
    G --> D1
    G --> D2
```

Sources: [image/scripts/run_cifar10_gpu.sh:36-37](), [image/scripts/run_svhn_gpu.sh:36-37]()

## Custom GPU Training Configuration

To customize the GPU training configuration, you can pass additional arguments to the scripts. For example:

```bash
bash image/scripts/run_cifar10_gpu.sh --model_name="wrn" --train_steps=200000
```

The `$@` parameter at the end of both scripts enables passing additional arguments to the underlying `main.py` script.

Sources: [image/scripts/run_cifar10_gpu.sh:41](), [image/scripts/run_svhn_gpu.sh:41]()

## Performance Considerations

- The scripts are configured to run with a batch size of 64, which should work on most modern GPUs with 8GB+ of memory.
- As the supervised data size decreases, the variance in performance typically increases, as seen in the expected accuracy results.
- UDA maintains impressive accuracy even with very small amounts of labeled data (e.g., 250 examples), demonstrating the effectiveness of the consistency training approach.

Sources: [image/scripts/run_cifar10_gpu.sh:19-24](), [image/scripts/run_svhn_gpu.sh:19-24]()

## Conclusion

The UDA implementation provides a streamlined approach for running GPU-based training on image classification tasks. By executing the provided scripts, you can reproduce the paper results or experiment with different configurations to suit your specific needs. The codebase automatically handles the balance between supervised and unsupervised examples, as well as the consistency training mechanism that is central to the UDA approach.

---

# Page: TPU Training

# TPU Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [back_translate/sent_to_paragraph.py](back_translate/sent_to_paragraph.py)
- [image/main.py](image/main.py)

</details>



This documentation covers setting up and running UDA (Unsupervised Data Augmentation) training on Tensor Processing Units (TPUs). TPUs provide significant performance advantages for training deep learning models at scale. This page focuses specifically on TPU configuration, optimization, and execution within the UDA codebase. For information about running UDA on GPUs, see [GPU Training](#6.1).

## Overview of TPU Support in UDA

UDA provides built-in support for training on Google Cloud TPUs, allowing for significant speedup of model training through hardware acceleration. The codebase includes TPU-specific configuration options, input pipeline optimizations, and distributed training capabilities.

```mermaid
flowchart TD
    subgraph "TPU Training Architecture"
        A["TPU Configuration"] --> B["TPU-Optimized Input Pipeline"]
        B --> C["TPU Model Function"]
        C --> D["TPU Estimator"]
        D --> E["Training Loop"]
        D --> F["Evaluation"]
    end
```

Sources: [image/main.py:44-62](), [image/main.py:562-565]()

## TPU Configuration 

To use TPUs with UDA, several configuration flags need to be set correctly. These flags specify the TPU resources to use and configure the connection to the TPU.

### Required TPU Configuration Flags

| Flag | Description | Default |
|------|-------------|---------|
| `--use_tpu` | Whether to use TPU for training | `False` |
| `--tpu` | Name of the Cloud TPU or URL address | `None` |
| `--master` | The Cloud TPU master address | `None` |
| `--tpu_zone` | GCE zone where the Cloud TPU is located | `None` |
| `--gcp_project` | GCP project name for the Cloud TPU-enabled project | `None` |

```mermaid
flowchart LR
    subgraph "TPU Configuration Flow"
        A["Command Line Arguments"] --> B["TPU Configuration Flags"]
        B --> C["TPU Cluster Resolver"]
        C --> D["TPU Estimator Configuration"]
    end
```

Sources: [image/main.py:44-62]()

## TPU-Optimized Model Function

UDA's model function is designed to work with both TPU and non-TPU environments. When TPUs are enabled, several optimizations are applied:

1. **CrossShardOptimizer**: Wrapper that handles gradient aggregation across multiple TPU cores
2. **Host Call**: Mechanism for logging metrics from TPU to host CPU
3. **TPUEstimatorSpec**: TPU-specific estimator specification

```mermaid
flowchart TD
    subgraph "TPU-Optimized Model Function"
        A["model_fn()"] --> B{"use_tpu?"}
        B -->|"Yes"| C["CrossShardOptimizer"]
        B -->|"No"| D["Standard Optimizer"]
        C --> E["TPUEstimatorSpec with host_call"]
        D --> F["TPUEstimatorSpec with training_hooks"]
    end
```

Sources: [image/main.py:307-515](), [image/main.py:462-463](), [image/main.py:498-511]()

## Input Pipeline for TPUs

When training on TPUs, the input pipeline must be optimized for performance. UDA handles this through proper batch size configuration and data preprocessing.

### Key TPU Input Considerations

1. **Batch Sizing**: Proper batch size configuration is critical for TPU performance
2. **Data Sharding**: Data is automatically sharded across TPU cores
3. **Prefetching**: Input data is prefetched to maintain TPU utilization

```mermaid
flowchart LR
    subgraph "TPU Input Pipeline"
        A["TFRecord Data"] --> B["get_input_fn()"]
        B --> C["Input Pipeline"]
        C --> D["Automatic Sharding"]
        D --> E["Prefetching"] 
        E --> F["TPU Cores"]
    end
```

Sources: [image/main.py:527-560]()

## Training and Evaluation on TPUs

The UDA training process with TPUs follows a standard pattern:

1. Create a TPU-compatible input function
2. Configure the model function for TPU
3. Create a TPUEstimator
4. Run training and evaluation

```mermaid
flowchart TD
    subgraph "TPU Training and Evaluation Flow"
        A["Configuration"] --> B["Create Input Functions"]
        B --> C["Create Model Function"]
        C --> D["Get TPU Estimator"]
        D --> E["Run Training"]
        D --> F["Run Evaluation"]
    end
```

Sources: [image/main.py:518-599]()

### Execution Pattern

UDA provides flexibility in how training is executed. You can either:

1. Train and then evaluate once
2. Train and evaluate periodically

```mermaid
flowchart TD
    subgraph "TPU Execution Patterns"
        A["train()"] --> B{"dev_size != -1?"}
        B -->|"Yes"| C["Periodic Training/Evaluation"]
        B -->|"No"| D["Train Once Then Evaluate"]
        
        C --> E["estimator.train(steps=save_steps)"]
        C --> F["estimator.evaluate()"]
        C --> G["Repeat until train_steps"]
        
        D --> H["estimator.train(max_steps=train_steps)"]
        D --> I["estimator.evaluate()"]
    end
```

Sources: [image/main.py:567-599]()

## TPU-Specific Optimizations

The UDA codebase includes several TPU-specific optimizations:

### 1. Metrics Collection

On TPUs, metrics are collected using the `host_call` mechanism instead of TensorFlow hooks:

```mermaid
flowchart LR
    subgraph "TPU Metrics Collection"
        A["Metrics Dictionary"] -->|"use_tpu=True"| B["host_call Function"]
        A -->|"use_tpu=False"| C["tf.train.LoggingTensorHook"]
        
        B --> D["TensorBoard"]
        C --> E["Console Log"]
    end
```

Sources: [image/main.py:486-511]()

### 2. Model Checkpoint Management

Exponential moving average (EMA) of weights is used for improved model quality:

```mermaid
flowchart TD
    subgraph "EMA for TPU Training"
        A["Train Op"] --> B{"moving_average_decay > 0?"}
        B -->|"Yes"| C["Apply EMA to Variables"]
        B -->|"No"| D["Regular Updates"]
        
        C --> E["Checkpoint Saver"]
    end
```

Sources: [image/main.py:402-413](), [image/main.py:471-473]()

## Running UDA on TPUs

### Example TPU Configuration

To run UDA on an 8-core TPU v2 for CIFAR-10 classification:

```
python main.py \
  --use_tpu=True \
  --tpu=<TPU_NAME> \
  --tpu_zone=<ZONE> \
  --gcp_project=<PROJECT> \
  --model_dir=gs://<BUCKET>/uda_cifar10 \
  --data_dir=gs://<BUCKET>/cifar10 \
  --task_name=cifar10 \
  --train_batch_size=32 \
  --eval_batch_size=8 \
  --unsup_ratio=7 \
  --iterations=1000 \
  --save_steps=10000 \
  --model_name=wrn \
  --wrn_size=160
```

Sources: [image/main.py:602-633]()

### TPU vs. GPU Considerations

When running on TPUs compared to GPUs, consider these adjustments:

| Aspect | GPU | TPU |
|--------|-----|-----|
| Batch Size | Can be smaller | Larger for efficiency (multiples of 8) |
| Learning Rate | May need adjustment | May need to be scaled up |
| Iterations | Flexible | Set to larger values (e.g., 1000) |
| Mixed Precision | Optional | Automatic |
| Logging | Direct via hooks | Via host_call |

Sources: [image/main.py:127-136](), [image/main.py:486-511]()

## Debugging TPU Training

When troubleshooting TPU training issues, focus on:

1. **Input shapes**: Ensure all tensors have static shapes
2. **Batch sizes**: Should be divisible by number of TPU cores
3. **Resource allocation**: Check TPU utilization with monitoring tools
4. **Memory usage**: Monitor for out-of-memory errors

```mermaid
flowchart TD
    subgraph "TPU Debugging Flow"
        A["Error in TPU Training"] --> B{"Error Type?"}
        B --> C["Shape Error"]
        B --> D["Out of Memory"]
        B --> E["Performance Issue"]
        
        C --> F["Check Static Shapes"]
        D --> G["Reduce Batch Size/Model Size"]
        E --> H["Check Input Pipeline"]
    end
```

Sources: [image/main.py:562-599]()

## TPU-Specific Code Structure

The UDA codebase uses a conditional approach to handle both TPU and non-TPU training within the same codebase:

```mermaid
flowchart TD
    subgraph "UDA TPU Code Structure"
        A["main.py"] --> B["TPU Flags"]
        A --> C["model_fn()"]
        C --> D{"use_tpu Flag?"}
        D -->|"True"| E["TPU-Specific Code Path"]
        D -->|"False"| F["GPU/CPU Code Path"]
        A --> G["get_TPU_estimator()"]
        G --> H["train()"]
    end
```

Sources: [image/main.py:462-511](), [image/main.py:565]()

## Related TPU Utilities

The codebase includes several utilities to support TPU training:

1. **get_TPU_estimator()**: Creates a properly configured TPUEstimator
2. **construct_scalar_host_call()**: Sets up metric reporting from TPU
3. **decay_weights()**: Performs weight decay compatible with TPUs

Sources: [image/main.py:504-508](), [image/main.py:565]()

## Conclusion

TPU training in UDA enables significant speedups for training semi-supervised learning models. The codebase has been optimized to handle the specific requirements of TPUs while maintaining compatibility with other hardware. By following the configuration guidelines and understanding the TPU-specific optimizations, you can effectively train UDA models on TPU hardware.

---

# Page: Utilities and Helper Functions

# Utilities and Helper Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [image/randaugment/custom_ops.py](image/randaugment/custom_ops.py)
- [image/utils.py](image/utils.py)

</details>



This document provides a detailed overview of the utility functions and helper methods that support the UDA (Unsupervised Data Augmentation) implementation. These utilities serve as the infrastructure for model training, neural network construction, and data processing across the UDA codebase. For information about the specific model training process, see [Training Pipeline](#5).

## Overview of Utility Modules

The UDA codebase contains utility functions organized into two main categories:

1. Core training utilities (`image/utils.py`)
2. Neural network layer utilities (`image/randaugment/custom_ops.py`)

These utilities abstract common operations to simplify the implementation of UDA's semi-supervised learning approach.

```mermaid
flowchart TD
    subgraph "UDA Utility Functions"
        A["Core Training Utilities"] 
        B["Neural Network Layer Utilities"]
        
        A --> A1["get_TPU_estimator()"] 
        A --> A2["decay_weights()"] 
        A --> A3["construct_scalar_host_call()"] 
        A --> A4["get_all_variable()"]
        
        B --> B1["conv2d()"]
        B --> B2["fc()"]
        B --> B3["batch_norm()"]
        B --> B4["avg_pool()"]
        B --> B5["global_avg_pool()"]
        B --> B6["zero_pad()"]
        B --> B7["stride_arr()"]
    end
```

Sources: [image/utils.py:25-112](), [image/randaugment/custom_ops.py:36-197]()

## Core Training Utilities

The core training utilities in `image/utils.py` provide essential functionality for configuring training environments, regularizing models, and logging metrics.

### TPU Configuration

The `get_TPU_estimator` function creates and configures a TensorFlow TPU estimator for distributed training. This allows UDA to scale efficiently on TPU hardware.

```mermaid
flowchart TD
    subgraph "TPU Training Setup"
        A["get_TPU_estimator()"] --> B["Configure TPU Cluster"]
        A --> C["Set Session Configuration"]
        A --> D["Create RunConfig"]
        A --> E["Initialize TPUEstimator"]
        
        B --> F["TPUClusterResolver"]
        C --> G["ConfigProto"]
        D --> H["RunConfig with TPUConfig"]
        E --> I["TPUEstimator with model_fn"]
    end
```

Sources: [image/utils.py:34-72]()

### Weight Decay Regularization

The `decay_weights` function applies L2 regularization to model parameters to prevent overfitting.

Sources: [image/utils.py:25-31]()

### Metric Logging

The `construct_scalar_host_call` function sets up TensorFlow summary operations for logging metrics during training, enabling visualization in TensorBoard.

Sources: [image/utils.py:75-101]()

### Variable Collection

The `get_all_variable` function collects all trainable variables and batch normalization statistics, which is useful for operations like checkpoint management.

Sources: [image/utils.py:104-112]()

## Neural Network Layer Utilities

The UDA codebase contains a set of neural network layer utilities in `image/randaugment/custom_ops.py` that provide building blocks for constructing model architectures.

### Layer Construction Utilities

```mermaid
flowchart TD
    subgraph "Neural Network Construction"
        A["Model Architecture"] --> B["Feature Extraction"]
        A --> C["Pooling"]
        A --> D["Classification"]
        A --> E["Normalization"]
        
        B --> B1["conv2d()"]
        C --> C1["avg_pool()"]
        C --> C2["global_avg_pool()"]
        D --> D1["fc()"]
        E --> E1["batch_norm()"]
        
        B1 --> F["WRN/ShakeShake/PyramidNet\nConvolutional Blocks"]
        C1 --> G["Feature Downsampling"]
        C2 --> H["Final Feature Pooling"]
        D1 --> I["Classification Layer"]
        E1 --> J["Training Stability"]
    end
```

Sources: [image/randaugment/custom_ops.py:47-197]()

### Convolution Layers

The `conv2d` function implements a 2D convolution layer with appropriate weight initialization. This is used extensively in the model architectures supported by UDA.

Sources: [image/randaugment/custom_ops.py:100-140]()

### Pooling Layers

UDA provides two pooling functions:
- `global_avg_pool`: Performs global average pooling on a 4D tensor
- `avg_pool`: A wrapper around TensorFlow's average pooling operation

Sources: [image/randaugment/custom_ops.py:47-59](), [image/randaugment/custom_ops.py:186-197]()

### Fully Connected Layers

The `fc` function implements a fully connected (dense) layer with weight and bias initialization, used primarily in the classification heads of UDA models.

Sources: [image/randaugment/custom_ops.py:143-183]()

### Normalization and Support Functions

Additional utility functions include:
- `batch_norm`: A wrapper for batch normalization
- `stride_arr`: Creates stride arrays for convolution/pooling operations
- `zero_pad`: Pads tensors with zeros to adjust filter dimensions

Sources: [image/randaugment/custom_ops.py:70-93](), [image/randaugment/custom_ops.py:96-97](), [image/randaugment/custom_ops.py:62-67]()

## Integration with the UDA System

The utility functions form the foundation of the UDA implementation, supporting both the image and text classification pipelines.

```mermaid
flowchart LR
    subgraph "UDA System Integration"
        A["UDA Training Pipeline"] --> B["Model Construction"]
        A --> C["Training Configuration"]
        A --> D["Model Optimization"]
        A --> E["Metric Reporting"]
        
        B --> B1["custom_ops.py Layer Functions"]
        C --> C1["get_TPU_estimator()"]
        D --> D1["decay_weights()"]
        E --> E1["construct_scalar_host_call()"]
        
        B1 --> F["WRN/ShakeShake/\nPyramidNet Models"]
        C1 --> G["TPU/GPU Training"]
        D1 --> H["Regularized Loss"]
        E1 --> I["TensorBoard Metrics"]
    end
```

Sources: [image/utils.py:25-112](), [image/randaugment/custom_ops.py:36-197]()

## Usage in Image Classification Pipeline

In the image classification pipeline, these utilities are used in the following ways:

1. `get_TPU_estimator` configures the training infrastructure for CIFAR-10 and SVHN experiments
2. `decay_weights` applies regularization to the model parameters
3. Layer utilities from `custom_ops.py` construct the WideResNet, Shake-Shake, and PyramidNet architectures
4. `construct_scalar_host_call` tracks metrics like accuracy and loss during training

### Example Data Flow

The following table demonstrates how these utilities are involved in the training pipeline:

| Stage | Utility Functions Used | Purpose |
|-------|------------------------|---------|
| Model Initialization | `conv2d`, `fc`, `batch_norm`, etc. | Construct the neural network architecture |
| Training Setup | `get_TPU_estimator` | Configure training environment |
| Forward Pass | Neural network layers | Generate predictions |
| Loss Calculation | `decay_weights` | Apply regularization to the loss |
| Metric Logging | `construct_scalar_host_call` | Track and visualize training progress |
| Checkpoint Management | `get_all_variable` | Save and restore model parameters |

## Best Practices for Using Utilities

When working with the UDA codebase, consider these best practices for utilizing the helper functions:

1. Use `get_TPU_estimator` to abstract away the complexity of TPU configuration
2. Apply `decay_weights` consistently to prevent overfitting
3. Leverage the layer utilities in `custom_ops.py` rather than implementing custom versions
4. Use `construct_scalar_host_call` to monitor key metrics during training

## Summary

The utility functions in the UDA codebase provide essential infrastructure for implementing semi-supervised learning with unsupervised data augmentation. These utilities abstract common operations, enabling a clean implementation of the core UDA methodology across different datasets and model architectures.