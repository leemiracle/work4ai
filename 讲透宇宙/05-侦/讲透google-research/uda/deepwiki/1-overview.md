<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/uda · page 1 Overview · fetched 2026-11-24 -->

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

