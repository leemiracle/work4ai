# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/UMAP.png](src/UMAP.png)
- [src/Wechat.jpg](src/Wechat.jpg)

</details>



This page provides a comprehensive introduction to the emotion2vec repository, which offers advanced tools for speech emotion recognition and representation through self-supervised pre-training techniques.

## Purpose and Components

The emotion2vec repository consists of two primary systems:

1. **emotion2vec**: A universal speech emotion representation model that extracts emotion embeddings across different tasks, languages, and scenarios.
2. **emotion2vec+**: A series of speech emotion recognition foundation models (seed, base, large) that provide direct emotion classification capabilities.

For detailed information about the model architecture, see [Model Architecture](#1.1).

```mermaid
graph TD
    subgraph "Core Models"
        E2V["emotion2vec
        (Universal Representation)"]
        E2VP["emotion2vec+
        (SER Foundation Models)"]
        E2VS["emotion2vec+ seed
        (201h training data)"]
        E2VB["emotion2vec+ base
        (4788h training data)"]
        E2VL["emotion2vec+ large
        (42526h training data)"]
        
        E2V --> E2VP
        E2VP --> E2VS
        E2VP --> E2VB
        E2VP --> E2VL
    end
    
    subgraph "Usage Methods"
        SC["Source Code
        (extract_features.sh)"]
        FA["FunASR API
        (AutoModel)"]
        
        SC --- E2V
        FA --- E2V
        FA --- E2VP
    end
    
    subgraph "Outputs"
        FR["Feature Extraction
        (768d embeddings)"]
        EC["Emotion Classification
        (9 emotion classes)"]
        
        E2V --> FR
        E2VP --> EC
    end
```

Sources: [README.md:29-36](), [README.md:38-60](), [README.md:62-76]()

## System Architecture

The emotion2vec codebase is organized into several key components that work together to provide speech emotion recognition and representation capabilities:

```mermaid
flowchart TD
    subgraph "Core Implementation"
        UM["upstream/models/"]
        E2V["emotion2vec.py
        (main model definition)"]
        AP["audio.py
        (audio processing)"]
        BP["base.py
        (base classes)"]
        MP["modules.py
        (network modules)"]
        CP["config.py
        (configuration)"]
    end
    
    subgraph "Feature Extraction"
        SC["scripts/"]
        EF["extract_features.py
        (feature extraction)"]
        EFS["extract_features.sh
        (extraction script)"]
    end
    
    subgraph "Downstream Evaluation"
        ID["iemocap_downstream/"]
        MP2["main.py
        (evaluation entry)"]
        DP["data.py
        (data loading)"]
        MP3["model.py
        (classifier model)"]
        UP["utils.py
        (utilities)"]
        TS["train.sh
        (training script)"]
    end
    
    UM --> E2V & AP & BP & MP & CP
    SC --> EF & EFS
    ID --> MP2 & DP & MP3 & UP & TS
    
    E2V --> EF
    EF --> MP2
```

Sources: [README.md:28-38]()

## Processing Flow and Usage

The emotion2vec system offers two primary usage paths: through direct source code usage or via the FunASR API integration:

```mermaid
flowchart LR
    subgraph "Inputs"
        A["Audio Files (.wav)"]
        S["File Lists (wav.scp)"]
    end
    
    subgraph "Processing Methods"
        SC["Source Code Path
        extract_features.sh"]
        FA["FunASR API Path
        AutoModel"]
    end
    
    subgraph "Models"
        E2V["emotion2vec
        (representation model)"]
        E2VP["emotion2vec+
        (classification models)"]
    end
    
    subgraph "Outputs"
        UF["Utterance Features
        [1×768]"]
        FF["Frame Features
        [T×768]"]
        EC["Emotion Classes
        (9 classes with scores)"]
    end
    
    A --> SC & FA
    S --> SC & FA
    
    SC --> E2V
    FA --> E2V & E2VP
    
    E2V --> UF & FF
    E2VP --> EC
    
    UF & FF --> DS["Downstream Tasks"]
```

Sources: [README.md:173-224]()

### Source Code Usage

Users can extract features directly using the provided scripts:

1. Clone the repository
2. Download the emotion2vec checkpoint
3. Run the extraction script:
   ```bash
   bash scripts/extract_features.sh
   ```

### FunASR Integration

For easier usage, the emotion2vec models are integrated with FunASR:

```python
from funasr import AutoModel

# For emotion2vec (feature extraction)
model = AutoModel(
    model="iic/emotion2vec_base",
    hub="ms",  # "ms" or "modelscope" for China mainland users
              # "hf" or "huggingface" for other overseas users
)

# Extract utterance-level features
rec_result = model.generate(
    wav_file, 
    output_dir="./outputs", 
    granularity="utterance"
)
# rec_result contains 'feats' with 768-dimensional embeddings

# For emotion2vec+ (emotion classification)
model = AutoModel(
    model="iic/emotion2vec_plus_large",
    hub="ms",
)

# Get emotion classification results
rec_result = model.generate(
    wav_file, 
    output_dir="./outputs", 
    granularity="utterance", 
    extract_embedding=False
)
# rec_result contains 'labels' and 'scores' for 9 emotion classes
```

Sources: [README.md:192-224]()

## Model Capabilities

The emotion2vec models support different capabilities:

1. **emotion2vec**:
   - Extracts 768-dimensional emotion embeddings
   - Supports both frame-level (50Hz) and utterance-level features
   - Provides universal emotion representations across languages and tasks

2. **emotion2vec+** (seed, base, large):
   - Provides direct emotion classification into 9 classes:
     - 0: angry
     - 1: disgusted
     - 2: fearful
     - 3: happy
     - 4: neutral
     - 5: other
     - 6: sad
     - 7: surprised
     - 8: unknown

   - Progressively improved performance with larger models
   - Robust across different recording environments and languages

Sources: [README.md:95-112](), [README.md:145-162]()

## Performance

The emotion2vec models have demonstrated state-of-the-art performance across multiple benchmarks:

1. **emotion2vec**:
   - SOTA performance on IEMOCAP using only linear classification layers
   - Effective across multiple languages (Mandarin, French, German, Italian)
   - Versatile for various speech emotion tasks

2. **emotion2vec+**:
   - Progressive performance improvements from seed to large models
   - High accuracy for 4-class primary emotions classification
   - Robust across different datasets and recording conditions

For detailed performance metrics, see [Performance and Capabilities](#1.2).

Sources: [README.md:149-159](), [README.md:78-82]()

## Downstream Applications

The emotion2vec repository includes a framework for downstream task evaluation, particularly on the IEMOCAP dataset:

```mermaid
flowchart TD
    subgraph "Data Preparation"
        ID["IEMOCAP Dataset"]
        MP["Manifest Preparation
        (iemocap_manifest_and_labels.sh)"]
        ML["Manifests & Labels"]
    end
    
    subgraph "Feature Extraction"
        EF["Extract Features
        (emotion2vec_extract_features.sh)"]
        FE["Feature Files (.npy)"]
    end
    
    subgraph "Model Training"
        DL["DataLoader (data.py)"]
        LM["Linear Model (model.py)"]
        TR["Training (train.sh)"]
        CV["5-fold Cross-validation"]
    end
    
    subgraph "Evaluation"
        WA["Weighted Accuracy"]
        UA["Unweighted Accuracy"]
        F1["F1 Score"]
    end
    
    ID --> MP
    MP --> ML
    ML --> EF
    EF --> FE
    FE --> DL
    DL --> TR
    TR --> LM
    LM --> CV
    CV --> WA & UA & F1
```

Sources: [README.md:226-227](), [README.md:149-152]()

For more detailed information about downstream tasks and how to use emotion2vec with them, see [Downstream Tasks](#3).

## Summary

The emotion2vec repository provides a comprehensive solution for speech emotion recognition and representation through:

1. The **emotion2vec** model for universal speech emotion representations
2. The **emotion2vec+** series for direct emotion classification
3. Multiple interfaces for easy integration (source code and FunASR API)
4. Support for both feature extraction and direct emotion classification
5. State-of-the-art performance across various languages and tasks

These tools enable researchers and developers to incorporate advanced speech emotion capabilities into their applications with flexible usage options.

Sources: [README.md:38-60]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [upstream/models/audio.py](upstream/models/audio.py)
- [upstream/models/base.py](upstream/models/base.py)
- [upstream/models/emotion2vec.py](upstream/models/emotion2vec.py)

</details>



This document details the architecture of the emotion2vec and emotion2vec+ models, focusing on the internal structure, components, and data flow. For information about model performance and capabilities, see [Performance and Capabilities](#1.2).

## Overview

emotion2vec is a universal speech emotion representation model designed to extract emotion-related features from speech signals through self-supervised learning. The architecture is derived from the data2vec framework, adapted specifically for emotion recognition tasks. The model processes audio input through a feature extraction stage followed by a transformer-based encoder to produce emotion representations.

```mermaid
graph TD
    subgraph "emotion2vec Model Architecture"
        Input["Audio Input"]
        FE["Feature Extraction Layer"]
        PE["Positional Encoding"]
        TB["Transformer Blocks"]
        OR["Output Representation [768-dimensional]"]
        
        Input --> FE
        FE --> PE
        PE --> TB
        TB --> OR
        
        class Input input
        class OR output
    end
```

Sources: [upstream/models/emotion2vec.py](), [README.md:143-164]()

## Model Components

### Feature Extraction

The emotion2vec model begins with a convolutional feature extraction module that processes raw audio waveforms into a sequence of feature vectors. This component is implemented using the `ConvFeatureExtractionModel` from the fairseq library.

```mermaid
graph LR
    subgraph "Feature Extraction"
        Input["Raw Audio Waveform"]
        Conv1["ConvLayer 1
        (512, 10, 5)"]
        Conv2["ConvLayer 2-5
        (512, 3, 2) x4"]
        Conv3["ConvLayer 6-7
        (512, 2, 2) x2"]
        Project["Projection Layer
        LayerNorm + Linear"]
        Output["Feature Vectors"]
        
        Input --> Conv1 --> Conv2 --> Conv3 --> Project --> Output
    end
```

The convolutional layers follow the pattern defined in `feature_encoder_spec` with parameters:
- `[(512, 10, 5)]`: First layer with 512 filters, kernel size 10, stride 5
- `[(512, 3, 2)] * 4`: Four layers with 512 filters, kernel size 3, stride 2
- `[(512, 2, 2)] * 2`: Two layers with 512 filters, kernel size 2, stride 2

After the convolutional layers, a projection layer consisting of a layer normalization and linear layer transforms the features to the model's embedding dimension (768).

Sources: [upstream/models/audio.py:66-77]()

### Audio Encoder

The `AudioEncoder` class handles the processing of audio data. It includes:
- Local feature extraction via convolutional layers
- Feature projection to the embedding dimension
- Positional encoding
- Context encoding through transformer blocks

```mermaid
flowchart TD
    subgraph "AudioEncoder"
        FE["local_encoder:
        ConvFeatureExtractionModel"]
        PF["project_features:
        TransposeLast + LayerNorm + Linear"]
        PE["relative_positional_encoder:
        Conv1d Layers + GELU"]
        CE["context_encoder:
        BlockEncoder"]
        
        FE --> |"features"| PF
        PF --> |"x"| PE
        PE --> |"x + pos"| CE
        CE --> |"contextualized features"| Output
    end
```

The positional encoding uses a series of 1D convolutional layers with layer normalization and GELU activation to encode relative positions. This helps the model understand temporal relationships in the audio sequence.

Sources: [upstream/models/audio.py:48-105](), [upstream/models/base.py:74-184]()

### Transformer Block Structure

The main processing backbone of emotion2vec consists of a stack of transformer blocks implemented as `AltBlock`. Each block contains:
- Self-attention mechanism
- MLP layers
- Layer normalization
- Residual connections

```mermaid
graph TD
    subgraph "AltBlock Structure"
        Input["Input Features"]
        LN1["Layer Norm"]
        Attn["Self-Attention
        num_heads=12"]
        Res1["Residual Connection"]
        LN2["Layer Norm"]
        MLP["MLP
        mlp_ratio=4"]
        Res2["Residual Connection"]
        Output["Output Features"]
        
        Input --> LN1 --> Attn --> Res1
        Input --> |"Skip"| Res1
        Res1 --> LN2 --> MLP --> Res2
        Res1 --> |"Skip"| Res2
        Res2 --> Output
    end
```

The transformer blocks implement a standard transformer architecture with self-attention mechanisms that allow the model to focus on relevant parts of the input sequence. The architecture follows a layer-norm-first approach where normalization is applied before the attention and MLP layers.

Sources: [upstream/models/emotion2vec.py:75-76]()

## Masking Mechanism for Self-Supervised Learning

emotion2vec employs a masking strategy for self-supervised learning. During training, parts of the input features are masked, and the model is trained to predict these masked regions.

```mermaid
flowchart TD
    subgraph "Masking Mechanism"
        Input["Input Features"]
        Mask["Compute Mask
        mask_prob = 0.7
        mask_length = 5"]
        MaskApply["Apply Mask
        Zero or Noise"]
        Encoder["Encoder Processing"]
        Target["Target: Original Features"]
        Loss["Reconstruction Loss"]
        
        Input --> Mask
        Input --> |"Original"| Target
        Mask --> MaskApply
        Input --> MaskApply
        MaskApply --> Encoder
        Encoder --> Loss
        Target --> Loss
    end
```

The masking mechanism:
1. Computes a mask based on configuration parameters (mask probability, length)
2. Applies the mask to the input features by either zeroing them out or replacing with noise
3. Processes the masked input through the encoder
4. Computes a loss by comparing the encoder's output with the original unmasked features

This approach enables the model to learn meaningful representations without explicit emotion labels.

Sources: [upstream/models/base.py:355-470]()

## Model Variants and Dimensions

emotion2vec offers several model variants with different parameter sizes:

| Model | Parameter Count | Embedding Dimension | Number of Layers | Fine-tuning Data |
|-------|----------------|---------------------|------------------|------------------|
| emotion2vec base | ~100M | 768 | 12 | - |
| emotion2vec+ seed | ~100M | 768 | 12 | 201 hours |
| emotion2vec+ base | ~100M | 768 | 12 | 4,788 hours |
| emotion2vec+ large | ~300M | 768 | 24 | 42,526 hours |

The base emotion2vec model provides universal speech emotion representations. The emotion2vec+ models are fine-tuned for specific emotion recognition tasks, with the larger models trained on more data for better performance.

Sources: [README.md:30-36](), [README.md:62-76]()

## Processing Flow

The following diagram illustrates the complete processing flow of an audio input through the emotion2vec model:

```mermaid
sequenceDiagram
    participant Audio as "Audio Input"
    participant FeatExt as "Feature Extraction"
    participant Proj as "Projection Layer"
    participant Pos as "Positional Encoding"
    participant Mask as "Masking (Training Only)"
    participant Trans as "Transformer Blocks"
    participant Out as "Output [768-dim]"
    
    Audio->>FeatExt: Raw waveform
    FeatExt->>Proj: Convolutional features
    Proj->>Pos: Embedded features
    Pos->>Mask: Positional features
    Note over Mask: During training, portions of features are masked
    Mask->>Trans: Masked features
    Trans->>Out: Process through transformer layers
    Note over Out: Frame-level: [T×768] <br> Utterance-level: [1×768]
```

During inference, the model generates emotion representations at either:
- Frame-level: Time-dependent features with shape [T×768]
- Utterance-level: Aggregated features with shape [1×768]

These representations can be used directly for downstream tasks or further processed by linear layers for specific emotion classification.

Sources: [README.md:166-224](), [upstream/models/emotion2vec.py:97-188]()

## emotion2vec vs. emotion2vec+

The primary difference between emotion2vec and emotion2vec+ models:

1. **emotion2vec**:
   - Universal speech emotion representation model
   - Extracts emotion features for use in downstream tasks
   - Returns feature vectors without explicit emotion labels

2. **emotion2vec+**:
   - Fine-tuned for direct speech emotion recognition
   - Processes audio into 9-class emotion classifications
   - Returns both emotion labels and confidence scores
   - Available in multiple sizes (seed, base, large) with increasing amounts of training data

The emotion2vec+ models build upon the foundation of emotion2vec through iterative fine-tuning with increasingly large datasets, culminating in the large model trained on over 40,000 hours of speech emotion data.

Sources: [README.md:38-76](), [README.md:143-164]()

## Code Implementation

The core implementation of the emotion2vec architecture is distributed across several files:

1. **emotion2vec.py**: Contains the main model class (`Data2VecMultiModel`) that orchestrates the entire architecture
2. **audio.py**: Implements the `AudioEncoder` class for processing audio inputs
3. **base.py**: Provides base classes and utility functions for masking and attention mechanisms

The model is registered with fairseq as "data2vec_multi" but functions as emotion2vec for speech emotion recognition tasks.

Sources: [upstream/models/emotion2vec.py:23-24](), [upstream/models/audio.py:48](), [upstream/models/base.py:74]()

---

# Page: Performance and Capabilities

# Performance and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/Languages.png](src/Languages.png)
- [src/emotion2vec+performance.png](src/emotion2vec+performance.png)
- [src/emotion2vec+radar.png](src/emotion2vec+radar.png)

</details>



This page documents the performance and capabilities of the emotion2vec and emotion2vec+ models across different tasks, languages, and datasets. For information about the model architecture, see [Model Architecture](#1.1).

## Performance of emotion2vec

The emotion2vec model serves as a universal speech emotion representation model, capable of extracting emotion representation across different tasks, languages, and scenarios.

### Performance on IEMOCAP

The emotion2vec model achieves state-of-the-art performance on the IEMOCAP dataset using only linear layers for classification, demonstrating its effectiveness as a feature extractor for speech emotion recognition tasks.

```mermaid
graph LR
    subgraph "IEMOCAP Performance Metrics"
        A["Weighted Accuracy (WA)"] --> B["67.5%"]
        C["Unweighted Accuracy (UA)"] --> D["68.3%"]
    end
    
    subgraph "Comparison with Other Models"
        E["SUPERB"] --> F["64.4% WA / 65.1% UA"]
        G["wav2vec2"] --> H["65.3% WA / 66.1% UA"]
        I["HuBERT"] --> J["65.7% WA / 66.4% UA"]
    end
```

Sources: README.md:148-153

### Performance on Other Languages

emotion2vec demonstrates strong cross-lingual capabilities, achieving state-of-the-art results compared to other self-supervised learning models on multiple languages including Mandarin, French, German, and Italian.

```mermaid
graph TD
    subgraph "Cross-lingual Performance"
        A["emotion2vec"] --> B["Mandarin"]
        A --> C["French"]
        A --> D["German"] 
        A --> E["Italian"]
        
        B --> B1["Outperforms SOTA"]
        C --> C1["Outperforms SOTA"]
        D --> D1["Outperforms SOTA"]
        E --> E1["Outperforms SOTA"]
    end
```

Sources: README.md:154-157

### Feature Visualization

The following diagram illustrates the UMAP visualizations of learned features on the IEMOCAP dataset, showing how emotion2vec effectively separates different emotional classes in the embedding space:

```mermaid
flowchart LR
    subgraph "UMAP Feature Visualization"
        A["High Arousal Emotions"] --- B["Angry/Happy"]
        C["Low Arousal Emotions"] --- D["Sad/Neutral"]
        
        E["emotion2vec Features"] --> F["Clear Separation Between\nEmotional Classes"]
    end
```

Sources: README.md:160-164

## Performance of emotion2vec+

emotion2vec+ is a series of speech emotion recognition foundation models, designed to provide robust emotion recognition capabilities across different languages and recording environments.

### Model Variants

emotion2vec+ is available in three variants, each trained on progressively larger datasets:

```mermaid
flowchart TB
    A["emotion2vec+ seed"] --> B["emotion2vec+ base"] --> C["emotion2vec+ large"]
    
    A --> A1["201 hours\nof fine-tuning data"]
    B --> B1["4,788 hours\nof fine-tuning data"]
    C --> C1["42,526 hours\nof fine-tuning data"]
    
    D["Pre-training"] --> A
```

Sources: README.md:33-36, README.md:70-74

### Performance Metrics

emotion2vec+ demonstrates exceptional performance on the EmoBox dataset for 4-class primary emotions without fine-tuning:

| Model | Performance Characteristics |
|-------|----------------------------|
| emotion2vec+ seed | Initial model trained on academic speech emotion data from EmoBox |
| emotion2vec+ base | Intermediate model (~90M parameters) with improved accuracy |
| emotion2vec+ large | Largest model (~300M parameters) with best overall performance |

The performance of emotion2vec+ models significantly exceeds other open-source models available on platforms like Hugging Face, particularly in accuracy and robustness across different emotional classes.

```mermaid
flowchart LR
    A["Evaluation on EmoBox\n(4-class primary emotions)"] --> B["Without fine-tuning"]
    
    subgraph "Performance Metrics"
        C["emotion2vec+ seed"] --> CS["Base Performance"]
        D["emotion2vec+ base"] --> DS["Improved Performance"]
        E["emotion2vec+ large"] --> ES["Highest Performance"]
    end
```

Sources: README.md:78-82, src/emotion2vec+performance.png

## Capabilities

### Emotion Recognition Capabilities

The emotion2vec+ models are capable of recognizing 9 distinct emotion classes:

| Class Index | Emotion |
|-------------|---------|
| 0 | Angry |
| 1 | Disgusted |
| 2 | Fearful |
| 3 | Happy |
| 4 | Neutral |
| 5 | Other |
| 6 | Sad |
| 7 | Surprised |
| 8 | Unknown |

```mermaid
graph TD
    subgraph "emotion2vec+ Capabilities"
        A["9-class Emotion Recognition"] --> B["Angry/Disgusted/Fearful"]
        A --> C["Happy/Neutral/Other"]
        A --> D["Sad/Surprised/Unknown"]
    end
    
    subgraph "Feature Extraction"
        E["Utterance-level Features"] --> F["1x768 dimensions"]
        G["Frame-level Features"] --> H["Tx768 dimensions"]
    end
```

Sources: README.md:98-113

### Feature Extraction Capabilities

Both emotion2vec and emotion2vec+ models provide flexible feature extraction options:

1. **Utterance-level features**: Fixed-size representations (1×768 dimensions) for entire utterances, computed by averaging frame-level features.

2. **Frame-level features**: Variable-length representations (T×768 dimensions, where T is the number of frames) that capture temporal dynamics of emotions in speech.

```mermaid
flowchart TD
    subgraph "Feature Extraction Process"
        A["Audio Input"] --> B["Feature Extraction"]
        B --> C["Frame-level Features\n[Tx768]"]
        C --> D["Utterance-level Features\n[1x768]"]
        
        E["extract_features.py"] --- B
        F["emotion2vec Model"] --- B
    end
    
    subgraph "Applications"
        D --> G["Emotion Classification"]
        D --> H["Downstream Tasks"]
        C --> I["Temporal Emotion Analysis"]
    end
```

Sources: README.md:165-172, README.md:196-224

### Cross-lingual Capabilities

A key strength of both emotion2vec and emotion2vec+ is their cross-lingual capability:

```mermaid
graph TD
    subgraph "Cross-lingual Emotion Recognition"
        A["Universal Speech\nEmotion Representation"] --> B["Language-Independent\nFeatures"]
        
        B --> C["English"]
        B --> D["Mandarin"]
        B --> E["French"]
        B --> F["German"]
        B --> G["Italian"]
        B --> H["Other Languages"]
    end
```

Sources: README.md:154-157

### Data Engineering

The emotion2vec+ models were trained through an iterative data engineering process:

```mermaid
flowchart LR
    A["emotion2vec"] --> B["emotion2vec+ seed\n(201 hours - EmoBox data)"]
    B --> C["emotion2vec+ base\n(4,788 hours - filtered pseudo-labeled data)"]
    C --> D["emotion2vec+ large\n(42,526 hours - filtered large-scale data)"]
```

The iterative process resulted in the training of the emotion2vec+ large model with 40k out of 160k hours of speech emotion data.

Sources: README.md:70-76

## Usage Methods and Interfaces

The emotion2vec and emotion2vec+ models can be used via two main interfaces:

```mermaid
flowchart TB
    subgraph "Usage Interfaces"
        A["FunASR Interface"] --> B["Simple API"]
        C["Source Code"] --> D["More Control"]
        
        B --> E["emotion2vec\n(Feature Extraction)"]
        B --> F["emotion2vec+\n(Emotion Recognition)"]
        
        D --> G["scripts/extract_features.sh"]
        D --> H["scripts/extract_features.py"]
    end
```

The FunASR interface provides an easy way to access the models, while using the source code directly offers more control over the extraction process.

Sources: README.md:86-140, README.md:173-224

## Summary

The emotion2vec and emotion2vec+ models demonstrate state-of-the-art performance across a wide range of speech emotion recognition tasks:

1. emotion2vec serves as a universal speech emotion representation model, providing high-quality features for downstream tasks.

2. emotion2vec+ builds upon emotion2vec to create end-to-end speech emotion recognition models with varying capacities.

3. Both models excel in cross-lingual settings, maintaining robust performance across different languages and recording environments.

4. The models support both frame-level and utterance-level feature extraction, enabling various application scenarios.

5. Performance metrics across IEMOCAP and other datasets demonstrate significant improvements over previous state-of-the-art approaches.

Sources: README.md:38-61, README.md:65-84, README.md:143-164

---

# Page: Installation and Usage

# Installation and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This document provides comprehensive instructions for installing and using the emotion2vec system. It covers both main components: emotion2vec (a universal speech emotion representation model) and emotion2vec+ (a series of speech emotion recognition foundation models).

For information about model architecture and capabilities, see [Model Architecture](#1.1). For performance details across different datasets and languages, see [Performance and Capabilities](#1.2).

## System Architecture Overview

The following diagram illustrates how the installation and usage components fit within the broader emotion2vec system:

```mermaid
flowchart TD
    subgraph "Installation Methods"
        FI["FunASR Installation"]
        SI["Source Code Installation"]
    end
    
    subgraph "Usage Modes"
        UE["emotion2vec Usage
        (Feature Extraction)"]
        UEP["emotion2vec+ Usage
        (Emotion Recognition)"]
    end
    
    subgraph "Output Types"
        OF["Feature Outputs
        (Frame/Utterance)"]
        OE["Emotion Classification
        (9 Classes)"]
    end
    
    FI --> UE & UEP
    SI --> UE
    UE --> OF
    UEP --> OE & OF
    OF --> DT["Downstream Tasks"]
    OE --> AP["Applications"]
```

Sources: [README.md:38-60]()

## Installation Methods

There are two primary methods to install and use emotion2vec:

1. Using the FunASR toolkit (recommended for ease of use)
2. Installing from source code (recommended for customization)

### Installation via FunASR

FunASR provides a simple interface to use emotion2vec and emotion2vec+ models. This is the recommended approach for most users as mentioned in the repository's news section.

**Prerequisites:**
- Python 3.8+
- PyTorch 1.13+

**Installation steps:**

1. Install FunASR package:
```bash
pip install -U funasr
```

2. The models will be automatically downloaded when first used.

Sources: [README.md:87-92](), [README.md:189-193]()

### Installation from Source Code

**Prerequisites:**
- Python 3.8+
- PyTorch 1.13+ (tested with 2.01)
- fairseq

**Installation steps:**

1. Install fairseq and clone the repository:
```bash
pip install fairseq
git clone https://github.com/ddlBoJack/emotion2vec.git
```

2. Download the emotion2vec checkpoint from one of the following sources:
   - Google Drive
   - Baidu Netdisk (password: b9fq)
   - modelscope: `git clone https://www.modelscope.cn/damo/emotion2vec_base.git`

3. Modify and run the `scripts/extract_features.sh` script

Sources: [README.md:175-187]()

## Usage Patterns

The following diagram shows the typical usage patterns for both emotion2vec and emotion2vec+:

```mermaid
flowchart LR
    subgraph "Input Data"
        A["Audio Files (.wav)"]
        W["WAV Lists (wav.scp)"]
    end
    
    subgraph "Processing Components"
        AM["AutoModel
        (funasr.AutoModel)"]
        GM["model.generate()
        Method"]
        EF["extract_features.py
        Script"]
    end
    
    subgraph "Model Selection"
        EM["emotion2vec
        (iic/emotion2vec_base)"]
        EPS["emotion2vec+ seed
        (iic/emotion2vec_plus_seed)"]
        EPB["emotion2vec+ base
        (iic/emotion2vec_plus_base)"]
        EPL["emotion2vec+ large
        (iic/emotion2vec_plus_large)"]
    end
    
    A --> AM
    W --> AM
    AM --> GM
    
    GM --> EM & EPS & EPB & EPL
    
    EM --> FO["Feature Output
        {feats: [dim×768]}"]
    EPS & EPB & EPL --> EO["Emotion Output
        {labels, scores, [feats]}"]
    
    A & W --> EF
    EF --> NPY["Feature Files (.npy)"]
```

Sources: [README.md:93-139](), [README.md:194-224]()

### Using emotion2vec

The emotion2vec model extracts emotion-related features from speech audio that can be used in downstream tasks.

#### Using FunASR

```python
from funasr import AutoModel

model_id = "iic/emotion2vec_base"
model = AutoModel(
    model=model_id,
    hub="ms",  # "ms" or "modelscope" for China mainland users
                # "hf" or "huggingface" for other overseas users
)

wav_file = f"{model.model_path}/example/test.wav"
# For utterance-level features
rec_result = model.generate(wav_file, output_dir="./outputs", granularity="utterance")
# For frame-level features
# rec_result = model.generate(wav_file, output_dir="./outputs", granularity="frame")
print(rec_result)
```

The output `rec_result` will contain:
- For utterance-level: `{'feats': [1×768]}`
- For frame-level: `{'feats': [T×768]}` where T is the number of frames

FunASR also supports file list input in wav.scp (Kaldi style):
```
wav_name1 wav_path1.wav
wav_name2 wav_path2.wav
...
```

Sources: [README.md:194-224]()

#### Using Source Code

1. Modify and run the `scripts/extract_features.sh` script:
   - Update the paths for your audio files
   - Specify output location
   - Choose between utterance-level or frame-level features

Sources: [README.md:175-187]()

### Using emotion2vec+

emotion2vec+ models perform direct speech emotion recognition into 9 emotion classes.

#### Available emotion2vec+ models:

| Model | Fine-tuning Data (Hours) | Description |
|:-----:|:-----------------------:|:------------|
| emotion2vec+ seed | 201 | Fine-tuned with academic speech emotion data from EmoBox |
| emotion2vec+ base | 4788 | Fine-tuned with filtered large-scale pseudo-labeled data (~90M) |
| emotion2vec+ large | 42526 | Fine-tuned with filtered large-scale pseudo-labeled data (~300M) |

Sources: [README.md:33-36](), [README.md:72-74]()

#### Using FunASR

```python
from funasr import AutoModel

# Choose one of the following models
# model_id = "iic/emotion2vec_plus_seed"
# model_id = "iic/emotion2vec_plus_base"
model_id = "iic/emotion2vec_plus_large"

model = AutoModel(
    model=model_id,
    hub="ms",  # "ms" or "modelscope" for China mainland users
                # "hf" or "huggingface" for other overseas users
)

wav_file = f"{model.model_path}/example/test.wav"
rec_result = model.generate(wav_file, output_dir="./outputs", granularity="utterance", extract_embedding=False)
print(rec_result)
```

The output `rec_result` will contain:
- `labels`: The predicted emotion class
- `scores`: The confidence scores for each class
- `feats`: (If extract_embedding=True) The extracted features

The 9 emotion classes are:

| Index | Emotion |
|:-----:|:-------:|
| 0 | angry |
| 1 | disgusted |
| 2 | fearful |
| 3 | happy |
| 4 | neutral |
| 5 | other |
| 6 | sad |
| 7 | surprised |
| 8 | unknown |

Sources: [README.md:94-139]()

## Feature Extraction Process

The following sequence diagram illustrates the feature extraction process when using either method:

```mermaid
sequenceDiagram
    participant User
    participant FunASR as "FunASR Interface"
    participant SourceCode as "Source Code Scripts"
    participant Model as "emotion2vec Model"
    participant Files as "Output Files"
    
    alt Using FunASR
        User->>FunASR: Initialize AutoModel with "iic/emotion2vec_base"
        FunASR->>Model: Load model
        User->>FunASR: model.generate(wav_file, granularity="utterance"/"frame")
        FunASR->>Model: Process audio
        Model->>FunASR: Return features
        FunASR->>User: Return features as dictionary
    else Using Source Code
        User->>SourceCode: Run scripts/extract_features.sh
        SourceCode->>Model: Load checkpoint
        Model->>SourceCode: Process audio via extract_features.py
        SourceCode->>Files: Save .npy files
        Files->>User: Features ready for downstream tasks
    end
```

Sources: [README.md:165-224]()

## Downloading Pre-extracted Features

For convenience, pre-extracted features for the IEMOCAP dataset are available:

- Frame-level features: Available on Google Drive and Baidu Netdisk (password: zb3p)
- Utterance-level features: Available on Google Drive and Baidu Netdisk (password: qu3u)

These features are extracted from the last layer of emotion2vec. The features are stored in `.npy` format with a sample rate of 50Hz. Utterance-level features are computed by averaging the frame-level features.

Sources: [README.md:166-171]()

## Common Downstream Usage

Once you have extracted features, you can use them for downstream tasks. The repository provides an example framework for the IEMOCAP dataset in the `iemocap_downstream` folder.

A typical downstream workflow involves:

```mermaid
flowchart TD
    subgraph "Feature Preparation"
        FE["Feature Extraction
        extract_features.sh/py"]
        NPY["Feature Files (.npy)"]
    end
    
    subgraph "Model Training"
        DL["DataLoader
        iemocap_downstream/data.py"]
        ML["Model Definition
        iemocap_downstream/model.py"]
        TR["Training Script
        iemocap_downstream/train.sh"]
    end
    
    subgraph "Evaluation"
        CV["Cross-validation"]
        MT["Metrics: WA, UA, F1"]
    end
    
    FE --> NPY
    NPY --> DL
    DL --> TR
    ML --> TR
    TR --> CV
    CV --> MT
```

Sources: [README.md:227-228]()

## Troubleshooting

### Common Issues

1. **Model download failures**:
   - Try changing the `hub` parameter between "ms" and "hf"
   - For China mainland users, use "ms" or "modelscope"
   - For overseas users, use "hf" or "huggingface"
   - Download the checkpoint manually and use the source code approach

2. **Audio format issues**:
   - emotion2vec works best with .wav files
   - Ensure they are properly formatted audio files

3. **Memory issues**:
   - Process files in smaller batches
   - Use frame-level processing and then aggregate if needed

For more detailed information, refer to the FunASR documentation and examples.

Sources: [README.md:20-25](), [README.md:124-126](), [README.md:207-209]()

---

# Page: Feature Extraction

# Feature Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/extract_features.sh](scripts/extract_features.sh)

</details>



## Purpose and Overview

This page documents how to extract speech emotion representations from audio files using the emotion2vec model. Feature extraction is a crucial process that transforms raw audio files into fixed-dimensional vector representations that capture emotional characteristics of speech.

For information about using the extracted features in downstream tasks, see [Training Your Downstream Model](#3) and [IEMOCAP Evaluation](#3.1).

Sources: [README.md:165-224]()

## Feature Types

The emotion2vec system provides two types of features extraction:

1. **Utterance-level features**: Fixed-dimensional vectors (768-dimensional) representing the emotion characteristics of an entire audio file. These are computed by averaging the frame-level features across the time dimension.

2. **Frame-level features**: Time-series of 768-dimensional vectors representing emotion characteristics at a frame level, with a sample rate of 50Hz (one feature vector every 20ms).

```mermaid
graph TD
    subgraph "Feature Types"
        A[Audio File]
        F["Frame-level Features
        [T×768 dimensions]
        50Hz sampling rate"]
        U["Utterance-level Features
        [1×768 dimensions]
        (averaged across frames)"]
        
        A --> F
        F -- "Average across time" --> U
    end
```

Sources: [README.md:167-169]()

## Feature Extraction Methods

There are three main approaches to obtain emotion2vec features:

1. Using pre-extracted features (for IEMOCAP dataset)
2. Extracting features using the source code
3. Extracting features using FunASR integration

```mermaid
flowchart LR
    subgraph "Feature Extraction Methods"
        A[Audio Input]
        
        subgraph "Pre-extracted Features"
            P1["Download IEMOCAP
            frame-level features"]
            P2["Download IEMOCAP
            utterance-level features"]
        end
        
        subgraph "Source Code"
            S1["extract_features.sh script"]
            S2["extract_features.py"]
        end
        
        subgraph "FunASR API"
            F1["AutoModel
            (emotion2vec_base)"]
            F2["model.generate()
            granularity parameter"]
        end
        
        A --> S1
        S1 --> S2
        S2 --> O[".npy Feature Files"]
        
        A --> F1
        F1 --> F2
        F2 --> O
    end
```

Sources: [README.md:166-224](), [scripts/extract_features.sh:1-10]()

### Using Pre-extracted Features

For the IEMOCAP dataset, pre-extracted features are available for download:

| Feature Type | Format | Dimension | Download Links |
|--------------|--------|-----------|----------------|
| Frame-level | `.npy` | T×768 | Google Drive / Baidu Netdisk |
| Utterance-level | `.npy` | 1×768 | Google Drive / Baidu Netdisk |

Where T is the number of frames in the audio file (at 50Hz sampling rate).

Sources: [README.md:166-172]()

### Extracting Features Using Source Code

To extract features from your custom datasets using the source code:

1. **Installation Requirements**:
   - Python ≥ 3.8
   - PyTorch ≥ 1.13 (tested with PyTorch 2.01)
   - fairseq library

2. **Setup Process**:
   - Clone the emotion2vec repository
   - Download the emotion2vec checkpoint
   - Configure and run the extraction script

3. **Configuration Parameters**:
   - `--source_file`: Path to input audio file or wav.scp list
   - `--target_file`: Path for output feature file (.npy)
   - `--model_dir`: Directory containing the model implementation
   - `--checkpoint_dir`: Path to the emotion2vec model checkpoint
   - `--granularity`: 'utterance' or 'frame' for the desired feature type

```mermaid
sequenceDiagram
    participant User as "User"
    participant Script as "extract_features.sh"
    participant Extractor as "extract_features.py"
    participant Model as "emotion2vec_base.pt"
    participant Output as ".npy Feature File"
    
    User->>Script: Run with parameters
    Script->>Extractor: Call with arguments
    Extractor->>Model: Load checkpoint
    Extractor->>Extractor: Process audio
    Note over Extractor: Apply appropriate<br/>granularity (frame/utterance)
    Extractor->>Output: Save extracted features
    Output->>User: Return features for downstream use
```

Sources: [README.md:173-187](), [scripts/extract_features.sh:1-10]()

### Extracting Features Using FunASR

For a more streamlined approach, emotion2vec features can be extracted using the FunASR integration:

1. **Installation**:
   ```bash
   pip install -U funasr
   ```

2. **Usage**:
   - Create an `AutoModel` instance with `model="iic/emotion2vec_base"`
   - Use the `generate()` method with appropriate parameters
   - The model will be downloaded automatically on first use

3. **Parameters**:
   - `wav_file`: Path to input audio file or wav.scp list
   - `output_dir`: Directory for output files (optional)
   - `granularity`: "utterance" or "frame" for the desired feature type
   - `hub`: "ms"/"modelscope" (China) or "hf"/"huggingface" (international)

4. **Return Value**:
   - For utterance-level: `{'feats': [1×768]}`
   - For frame-level: `{'feats': [T×768]}`

```mermaid
sequenceDiagram
    participant User as "User"
    participant FunASR as "FunASR.AutoModel"
    participant Model as "emotion2vec_base"
    participant Audio as "Audio Processing"
    
    User->>FunASR: AutoModel(model="iic/emotion2vec_base", hub="ms")
    FunASR->>Model: Download/load model
    Note over FunASR,Model: First-time use triggers download
    User->>FunASR: generate(wav_file, granularity="utterance")
    FunASR->>Model: Process with model
    Model->>Audio: Process audio
    Audio->>FunASR: Return processed features
    FunASR->>User: Return {'feats': [...]} dictionary
```

Sources: [README.md:189-224]()

## Batch Processing

Both extraction methods support batch processing using a wav.scp file (Kaldi-style format):

```
wav_name1 wav_path1.wav
wav_name2 wav_path2.wav
...
```

This allows efficient processing of multiple audio files in a single operation.

Sources: [README.md:218-223]()

## Technical Details

### Feature Specifications

| Property | Value |
|----------|-------|
| Feature dimension | 768 |
| Sampling rate | 50Hz (frame-level) |
| File format | NumPy (.npy) |
| Model checkpoint size | ~300MB |

### Internal Architecture

The feature extraction process uses the emotion2vec model, which is pretrained using self-supervised learning techniques to extract universal speech emotion representations. The model can generalize across different languages, datasets, and tasks.

```mermaid
graph TD
    subgraph "emotion2vec Feature Extraction System"
        A["Audio Input (.wav)"]
        P["Preprocessing"]
        E["emotion2vec Model"]
        F["Feature Output (.npy)"]
        
        A --> P
        P --> E
        E --> F
        
        subgraph "Processing Options"
            U["Utterance-level
            (Average across time)"]
            FR["Frame-level
            (50Hz time series)"]
        end
        
        E --> U
        E --> FR
        U --> F
        FR --> F
    end
```

Sources: [README.md:143-155]()

## Usage Examples

### Example 1: Using Source Code

```bash
# Extract utterance-level features
./scripts/extract_features.sh
```

Configuration in extract_features.sh:
```bash
python extract_features.py  \
--source_file='path/to/audio.wav' \
--target_file='path/to/output.npy' \
--model_dir='path/to/upstream' \
--checkpoint_dir='path/to/emotion2vec_base.pt' \
--granularity='utterance'
```

Sources: [scripts/extract_features.sh:1-10]()

### Example 2: Using FunASR

```python
from funasr import AutoModel

model = AutoModel(
    model="iic/emotion2vec_base",
    hub="ms",  # Use "hf" for international users
)

wav_file = "path/to/audio.wav"
rec_result = model.generate(wav_file, granularity="utterance")
print(rec_result)  # {'feats': [768-dim array]}

# For frame-level features:
frame_result = model.generate(wav_file, granularity="frame")
print(frame_result)  # {'feats': [T×768 array]}
```

Sources: [README.md:196-214]()

## Integration with Downstream Tasks

The extracted features can be directly used for downstream speech emotion recognition tasks. Common applications include:

1. Emotion classification
2. Emotion intensity prediction 
3. Cross-lingual emotion recognition
4. Multi-modal emotion analysis

For details on training downstream models with the extracted features, refer to [Downstream Tasks](#3).

Sources: [README.md:226-227]()

---

# Page: FunASR Integration

# FunASR Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/UMAP.png](src/UMAP.png)
- [src/Wechat.jpg](src/Wechat.jpg)

</details>



This page documents how to integrate and use the emotion2vec and emotion2vec+ models through FunASR, which provides a simple, high-level API for speech emotion representation and recognition. For details about the core emotion2vec model architecture, see [Model Architecture](#1.1). For information about extracting features directly using the source code, see [Feature Extraction](#2.1).

## Overview of FunASR Integration

FunASR (FUNdamental Automatic Speech Recognition) is an open-source toolkit that provides easy access to various speech processing models. The emotion2vec and emotion2vec+ models have been integrated into FunASR, allowing users to easily extract emotion features or perform emotion recognition without dealing with the underlying implementation details.

```mermaid
flowchart TD
    subgraph "FunASR Integration"
        direction TB
        AM["AutoModel API"] --> LOADER["Model Loader"]
        LOADER --> GEN["generate() Method"]
    end
    
    subgraph "emotion2vec Models"
        direction TB
        E2V["emotion2vec_base
        (Representation Model)"]
        E2VF["emotion2vec_base_finetuned
        (9-class Recognition)"]
        E2VS["emotion2vec_plus_seed
        (201 Hours Fine-tuned)"]
        E2VB["emotion2vec_plus_base
        (4788 Hours Fine-tuned)"]
        E2VL["emotion2vec_plus_large
        (42526 Hours Fine-tuned)"]
    end
    
    LOADER --> E2V & E2VF & E2VS & E2VB & E2VL
    
    subgraph "Model Sources"
        MS["ModelScope (ms)"]
        HF["HuggingFace (hf)"]
    end
    
    MS --> LOADER
    HF --> LOADER
    
    subgraph "Outputs"
        FEAT["Feature Vectors
        [utterance/frame × 768]"]
        EMO["Emotion Classification
        (9 classes with scores)"]
    end
    
    E2V --> FEAT
    E2VF & E2VS & E2VB & E2VL --> EMO
    E2VF & E2VS & E2VB & E2VL --> FEAT
```

Sources: [README.md:86-141](), [README.md:189-224]()

## Installation

Installing FunASR is straightforward and can be done using pip:

```bash
pip install -U funasr
```

FunASR requires Python 3.8+ and PyTorch 1.13+. Once installed, you can immediately start using the emotion2vec models, as the required model files will be automatically downloaded from either ModelScope or HuggingFace the first time you use them.

Sources: [README.md:87-89](), [README.md:190-192]()

## Available Models

The following models are available through FunASR:

| Model ID | Type | Description |
|----------|------|-------------|
| `iic/emotion2vec_base` | Feature extraction | Universal speech emotion representation model |
| `iic/emotion2vec_base_finetuned` | Recognition | 9-class emotion recognition (January 2024 release) |
| `iic/emotion2vec_plus_seed` | Recognition | 9-class emotion recognition with 201 hours of fine-tuning |
| `iic/emotion2vec_plus_base` | Recognition | 9-class emotion recognition with 4788 hours of fine-tuning |
| `iic/emotion2vec_plus_large` | Recognition | 9-class emotion recognition with 42526 hours of fine-tuning |

When working with these models, you can choose the source from which to download them:
- `ms` or `modelscope`: For users in mainland China (faster downloads)
- `hf` or `huggingface`: For users outside mainland China

Sources: [README.md:33-36](), [README.md:94-112]()

## Using emotion2vec for Feature Extraction

The original `emotion2vec_base` model is designed for extracting emotion representation features, which can then be used for various downstream tasks. These features capture emotional characteristics in a 768-dimensional embedding space.

```mermaid
sequenceDiagram
    participant User
    participant FunASR as "FunASR (AutoModel)"
    participant E2V as "emotion2vec_base"
    participant Files as "File System"
    
    User->>FunASR: AutoModel(model="iic/emotion2vec_base", hub="ms/hf")
    FunASR->>FunASR: Download model if not cached
    User->>FunASR: generate(wav_file, granularity="utterance/frame")
    FunASR->>E2V: Process audio
    E2V->>FunASR: Return features [768] or [T×768]
    FunASR->>User: Return dict with 'feats' key
    User->>Files: Optional: save to output_dir
```

### Example Code for Feature Extraction

```python
from funasr import AutoModel

# Load the emotion2vec base model
model = AutoModel(
    model="iic/emotion2vec_base",
    hub="ms",  # "ms" or "modelscope" for China mainland users
                # "hf" or "huggingface" for other overseas users
)

# Path to your audio file
wav_file = "path/to/your/audio.wav"

# Extract utterance-level features (a single 768-dimensional vector)
utterance_result = model.generate(
    wav_file, 
    output_dir="./outputs", 
    granularity="utterance"
)
# Output: {'feats': [768-dimensional vector]}

# Extract frame-level features (T x 768 matrix, where T depends on audio duration)
frame_result = model.generate(
    wav_file, 
    output_dir="./outputs", 
    granularity="frame"
)
# Output: {'feats': [T×768 matrix]}
```

Sources: [README.md:196-214]()

## Using emotion2vec+ for Emotion Recognition

The emotion2vec+ models (and the finetuned emotion2vec_base model) can directly perform 9-class emotion recognition, providing both emotion labels and confidence scores.

```mermaid
flowchart LR
    Audio["Audio Input"] --> FunASR

    subgraph "FunASR Processing"
        FunASR["AutoModel with
        emotion2vec+"] --> Process["Audio Processing
        & Feature Extraction"]
        Process --> Classify["9-class Emotion
        Classification"]
    end

    Classify --> Output["Output Dict:
    {'labels', 'scores'}"]

    subgraph "9-class Emotions"
        direction TB
        E0["0: angry"]
        E1["1: disgusted"]
        E2["2: fearful"]
        E3["3: happy"]
        E4["4: neutral"]
        E5["5: other"]
        E6["6: sad"]
        E7["7: surprised"]
        E8["8: unknown"]
    end
    
    Classify --> E0 & E1 & E2 & E3 & E4 & E5 & E6 & E7 & E8
```

### Example Code for Emotion Recognition

```python
from funasr import AutoModel

# Model options:
# "iic/emotion2vec_base_finetuned" (Jan 2024 release)
# "iic/emotion2vec_plus_seed" (smaller model)
# "iic/emotion2vec_plus_base" (medium model)
# "iic/emotion2vec_plus_large" (larger model, best performance)
model_id = "iic/emotion2vec_plus_large"

# Load the emotion2vec+ model
model = AutoModel(
    model=model_id,
    hub="ms",  # or "hf" for HuggingFace
)

# Path to your audio file
wav_file = "path/to/your/audio.wav"

# Perform emotion recognition
rec_result = model.generate(
    wav_file, 
    output_dir="./outputs", 
    granularity="utterance", 
    extract_embedding=False
)

# Output: {'labels': [predicted emotion class], 'scores': [confidence scores for each class]}
print(rec_result)
```

Sources: [README.md:94-130]()

## Advanced Usage

### Extracting Both Features and Emotion Predictions

When using emotion2vec+ models, you can get both the emotion classification results and the underlying feature representation by setting `extract_embedding=True`:

```python
# Get both emotion predictions and feature embeddings
rec_result = model.generate(
    wav_file, 
    output_dir="./outputs", 
    granularity="utterance", 
    extract_embedding=True
)

# Output: {'labels': [...], 'scores': [...], 'feats': [...]}
```

Sources: [README.md:97-99]()

### Processing Multiple Files Using wav.scp

FunASR supports processing multiple audio files by providing a file list in Kaldi-style wav.scp format:

```
wav_name1 /path/to/wav_file1.wav
wav_name2 /path/to/wav_file2.wav
...
```

You can pass this file path to the `generate()` method instead of a single wav file:

```python
# Process multiple files
rec_result = model.generate(
    "path/to/wav.scp", 
    output_dir="./outputs", 
    granularity="utterance"
)
```

Sources: [README.md:134-139](), [README.md:218-223]()

## Comparison with Direct Source Code Usage

```mermaid
flowchart TB
    subgraph "FunASR Integration"
        direction TB
        F1["Simple API"]
        F2["Automatic Model Download"]
        F3["Handles Preprocessing"]
        F4["Multiple File Processing"]
    end
    
    subgraph "Source Code Usage"
        direction TB
        S1["More Flexibility"]
        S2["Manual Checkpoint Download"]
        S3["Custom Preprocessing"]
        S4["Script-based Extraction"]
    end
    
    U["User"] --- F1 & F2 & F3 & F4
    U --- S1 & S2 & S3 & S4
```

FunASR provides a simpler interface compared to using the source code directly. The main advantages include:
- One-line model loading with automatic downloading of model weights
- Simple API for both feature extraction and emotion recognition
- Built-in support for processing multiple files
- No need to manually manage dependencies or run shell scripts

For users who need more flexibility or want to integrate emotion2vec into custom pipelines, using the source code directly may be preferred. See [Feature Extraction](#2.1) for details on using the source code approach.

Sources: [README.md:175-187](), [README.md:189-224]()

---

# Page: Downstream Tasks

# Downstream Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [iemocap_downstream/README.md](iemocap_downstream/README.md)
- [scripts/extract_features.py](scripts/extract_features.py)

</details>



## Purpose and Scope

This document explains how to utilize emotion2vec models for speech emotion recognition (SER) downstream tasks. It covers the evaluation pipeline, feature extraction process, and implementing your own SER applications using emotion2vec representations. For feature extraction details, see [Feature Extraction](#2.1). For model architecture information, see [Model Architecture](#1.1).

## Overview of Downstream Applications

emotion2vec is designed to extract universal speech emotion representations that can be used across multiple downstream tasks with minimal additional training. These representations capture emotion-related information from speech signals and can be used for various applications.

```mermaid
flowchart TD
    subgraph "emotion2vec Feature Space"
        E2V["emotion2vec Embeddings"]
        E2VP["emotion2vec+ Models"]
    end
    
    subgraph "Downstream Applications"
        SER["Speech Emotion Recognition"]
        CL["Cross-lingual Emotion Recognition"]
        PARA["Paralinguistic Analysis"]
        MULTI["Multimodal Emotion Recognition"]
    end
    
    E2V --> SER & CL & PARA & MULTI
    E2VP --> SER & CL
```

Sources: [README.md:152-159]()

## Evaluation Pipeline

The general pipeline for downstream evaluation involves extracting emotion2vec features and then using these features to train a simple classifier, typically consisting of only linear layers. This approach demonstrates the effectiveness of the emotion2vec representations.

```mermaid
flowchart LR
    subgraph "Input"
        A["Audio Files"]
        W["wav.scp Lists"]
    end
    
    subgraph "Feature Extraction"
        FE["extract_features.py/sh"]
        E2V["emotion2vec Model"]
    end
    
    subgraph "Feature Types"
        UL["Utterance-level Features
        [1×768] dimensions"]
        FL["Frame-level Features
        [T×768] dimensions"]
    end
    
    subgraph "Model Training"
        CLS["Classifier (Linear Layers)"]
        CV["Cross-validation"]
    end
    
    subgraph "Evaluation"
        WA["Weighted Accuracy"]
        UA["Unweighted Accuracy"]
        F1["F1 Score"]
    end
    
    A --> FE
    W --> FE
    E2V --> FE
    
    FE --> UL
    FE --> FL
    
    UL --> CLS
    FL --> CLS
    
    CLS --> CV
    CV --> WA & UA & F1
```

Sources: [README.md:147-151](), [iemocap_downstream/README.md:38-44]()

## IEMOCAP Evaluation

The Interactive Emotional Dyadic Motion Capture (IEMOCAP) dataset is the primary benchmark used to evaluate emotion2vec performance. This standardized evaluation uses 5531 utterances across 4 emotion categories (happy, sad, angry, neutral).

### Data Preparation and Feature Extraction

The IEMOCAP evaluation requires several preprocessing steps before model training can begin.

```mermaid
flowchart TD
    subgraph "Data Preparation"
        IEMOCAP["IEMOCAP_full_release Dataset"]
        MFST["iemocap_manifest_and_labels.sh"]
        MANIFEST["train.manifest"]
        LABELS["train.emo (Labels)"]
    end
    
    subgraph "Feature Extraction"
        EXTRACT["emotion2vec_extract_features.sh"]
        E2V["emotion2vec Model"]
        CKPT["Checkpoint"]
        NPY["train.npy (Features)"]
        LEN["train.lengths"]
    end
    
    IEMOCAP --> MFST
    MFST --> MANIFEST
    MFST --> LABELS
    
    MANIFEST --> EXTRACT
    E2V --> EXTRACT
    CKPT --> EXTRACT
    
    EXTRACT --> NPY
    EXTRACT --> LEN
```

Sources: [iemocap_downstream/README.md:4-31]()

### Model Training and Evaluation

The downstream model for IEMOCAP uses a leave-one-session-out 5-fold cross-validation approach, where each session is used as a test set in turn.

```mermaid
flowchart LR
    subgraph "Data"
        NPY["train.npy (Features)"]
        LABELS["train.emo (Labels)"]
        LEN["train.lengths"]
    end
    
    subgraph "Cross-validation"
        S1["Session 1 as Test"]
        S2["Session 2 as Test"]
        S3["Session 3 as Test"]
        S4["Session 4 as Test"]
        S5["Session 5 as Test"]
    end
    
    subgraph "Model"
        LINEAR["Linear Layers Classifier"]
    end
    
    subgraph "Metrics"
        WA["Weighted Accuracy"]
        UA["Unweighted Accuracy"]
        F1["F1 Score"]
    end
    
    NPY & LABELS & LEN --> S1 & S2 & S3 & S4 & S5
    S1 & S2 & S3 & S4 & S5 --> LINEAR
    LINEAR --> WA & UA & F1
```

Sources: [iemocap_downstream/README.md:38-44]()

### Performance on IEMOCAP

emotion2vec achieves state-of-the-art performance on the IEMOCAP dataset when compared to other SSL models, using only linear layers as the downstream classifier.

| Model | WA (%) | UA (%) |
|-------|--------|--------|
| HuBERT Base | 67.62 | 67.20 |
| wav2vec 2.0 Base | 68.13 | 67.84 |
| wav2vec 2.0 Large | 68.04 | 67.69 |
| Data2vec | 68.67 | 68.57 |
| **emotion2vec** | **70.28** | **70.09** |

Sources: [README.md:149-152]()

## Cross-lingual Emotion Recognition

One of the key advantages of emotion2vec is its ability to generate effective representations across multiple languages. The model has been evaluated on various language datasets and demonstrates strong cross-lingual capabilities.

```mermaid
flowchart TD
    subgraph "emotion2vec Model"
        E2V["Universal Speech Emotion Representation"]
    end
    
    subgraph "Languages"
        EN["English (IEMOCAP)"]
        ZH["Mandarin Chinese"]
        FR["French (FEEL)"]
        DE["German (EmoDB)"]
        IT["Italian (EMOVO)"]
    end
    
    E2V --> EN
    E2V --> ZH
    E2V --> FR
    E2V --> DE
    E2V --> IT
    
    subgraph "Evaluation on Each Language"
        EVAL["Linear Classifier
        Without Fine-tuning"]
    end
    
    EN & ZH & FR & DE & IT --> EVAL
```

Sources: [README.md:154-156]()

## Implementing Your Own Downstream Task

### Feature Extraction Process

To implement your own downstream task using emotion2vec, the first step is to extract features from your audio data. This can be done using either the source code or FunASR integration.

```mermaid
sequenceDiagram
    participant User
    participant Scripts as extract_features.sh/py
    participant E2V as emotion2vec Model
    participant Output as Feature Files
    
    Note over User,Output: Source Code Method
    User->>Scripts: Run with parameters:<br>--source_file (wav)<br>--target_file (npy)<br>--model_dir<br>--checkpoint_dir<br>--granularity (frame/utterance)
    Scripts->>E2V: Load model
    Scripts->>E2V: Process audio
    E2V->>Scripts: Return features
    Scripts->>Output: Save as .npy file
    
    Note over User,Output: FunASR Method
    User->>E2V: AutoModel(model="iic/emotion2vec_base")
    User->>E2V: generate(wav_file, granularity="utterance/frame")
    E2V->>User: Return features
```

Sources: [README.md:166-224](), [scripts/extract_features.py:1-70]()

### Building a Classifier

After extracting features, you can build a classifier for your specific downstream task. The example below shows the code structure and relationship between key components.

```mermaid
classDiagram
    class DataLoader {
        +load_features(npy_file)
        +load_labels(label_file)
        +create_batches()
    }
    
    class BaseModel {
        +linear_layers
        +forward()
        +predict()
    }
    
    class Trainer {
        +train(model, data_loader)
        +evaluate(model, data_loader)
        +cross_validate()
    }
    
    DataLoader --> BaseModel: provides data to
    BaseModel --> Trainer: trains
    Trainer --> Metrics: calculates
    
    class Metrics {
        +weighted_accuracy()
        +unweighted_accuracy()
        +f1_score()
    }
```

Sources: [iemocap_downstream/README.md:38-46]()

## Available Feature Types

emotion2vec can extract two types of features for downstream tasks:

1. **Frame-level features**: Temporal features with shape [T×768], where T is the number of frames in the audio (at 50Hz sample rate)
2. **Utterance-level features**: Global features with shape [1×768], computed by averaging frame-level features

| Feature Type | Shape | Typical Use Case | Extraction Command Parameter |
|--------------|-------|------------------|------------------------------|
| Frame-level | [T×768] | Sequence modeling, temporal emotion analysis | `--granularity frame` |
| Utterance-level | [1×768] | Classification, clustering, visualization | `--granularity utterance` |

Sources: [scripts/extract_features.py:56-63](), [README.md:167-169]()

## Pre-extracted Features

For convenience, pre-extracted features for the IEMOCAP dataset are available for download:

- Frame-level: Available via Google Drive or Baidu Netdisk [README.md:168]()
- Utterance-level: Available via Google Drive or Baidu Netdisk [README.md:169]()

These features can be used directly for downstream tasks without running the extraction process.

Sources: [README.md:166-171](), [iemocap_downstream/README.md:32-36]()

---

# Page: IEMOCAP Evaluation

# IEMOCAP Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iemocap_downstream/README.md](iemocap_downstream/README.md)
- [scripts/extract_features.py](scripts/extract_features.py)
- [src/IEMOCAP.png](src/IEMOCAP.png)

</details>



This page documents the IEMOCAP evaluation process used to benchmark the emotion2vec model's performance on speech emotion recognition tasks. This evaluation serves as a key validation method for the emotion representations learned by emotion2vec. For information about feature extraction in general, see [Feature Extraction](#2.1).

## Overview of IEMOCAP Dataset

The Interactive Emotional Dyadic Motion Capture (IEMOCAP) database is a standard benchmark dataset for speech emotion recognition. For the emotion2vec evaluation, a standard subset of 5,531 utterances labeled with 4 emotions (happy, sad, angry, neutral) is used. The dataset is divided into 5 sessions, with each session containing conversations between different pairs of actors.

Sources: [iemocap_downstream/README.md:1-2]()

## Evaluation Pipeline

The IEMOCAP evaluation process follows a structured pipeline from data preparation to final evaluation. This pipeline demonstrates how emotion2vec features can be effectively used for downstream emotion recognition tasks.

### Pipeline Diagram

```mermaid
flowchart TD
    subgraph "1_DataPreparation"
        IEMO["IEMOCAP_full_release Dataset"] --> SCRIPT["iemocap_manifest_and_labels.sh"]
        SCRIPT --> MANIFEST["train.tsv (Manifest)"]
        SCRIPT --> LABELS["train.emo (Labels)"]
    end
    
    subgraph "2_FeatureExtraction"
        MANIFEST --> EXTRACT["emotion2vec_extract_features.sh"]
        E2V_MODEL["emotion2vec Model"] --> EXTRACT
        CKPT["Checkpoint"] --> EXTRACT
        EXTRACT --> FEATURES["train.npy (Features)"]
        EXTRACT --> LENGTHS["train.lengths"]
    end
    
    subgraph "3_ModelTraining"
        FEATURES --> TRAIN["train.sh"]
        LENGTHS --> TRAIN
        LABELS --> TRAIN
        TRAIN --> MODEL["Linear Classification Model"]
        MODEL --> CV["5-fold Cross-validation"]
    end
    
    subgraph "4_Evaluation"
        CV --> WA["Weighted Accuracy"]
        CV --> UA["Unweighted Accuracy"]
        CV --> F1["F1 Score"]
    end

    1_DataPreparation --> 2_FeatureExtraction
    2_FeatureExtraction --> 3_ModelTraining
    3_ModelTraining --> 4_Evaluation
```

Sources: [iemocap_downstream/README.md:4-44]()

## Data Preparation Process

The data preparation process involves:

1. Obtaining the IEMOCAP dataset from its [official website](https://sail.usc.edu/iemocap/)
2. Processing the dataset to create manifest files and extract emotion labels

### Data Preparation Steps

```mermaid
flowchart LR
    subgraph "DataPreparation"
        DATA["IEMOCAP_full_release/"] --> SCRIPT["scripts/iemocap_manifest_and_labels.sh"]
        SCRIPT --> MANIFEST["manifest_path/train.tsv"]
        SCRIPT --> LABELS["manifest_path/train.emo"]
    end
```

To prepare the data, run:

```bash
# set your own path here
IEMOCAP_ROOT=/path/to/IEMOCAP_full_release
manifest_path=/path/to/manifest

# generate manifest and labels from raw dataset
bash scripts/iemocap_manifest_and_labels.sh $IEMOCAP_ROOT $manifest_path
```

Sources: [iemocap_downstream/README.md:6-20]()

## Feature Extraction with emotion2vec

After preparing the dataset, the next step is to extract emotion2vec features from the audio files.

### Feature Extraction Process

```mermaid
flowchart LR
    subgraph "FeatureExtractionProcess"
        MANIFEST["Manifest (.tsv)"] --> SCRIPT["emotion2vec_extract_features.sh"]
        MODEL["model_path/upstream"] --> SCRIPT
        CKPT["checkpoint_path"] --> SCRIPT
        
        SCRIPT --> EXTRACT["extract_features.py"]
        
        EXTRACT --> FEATURES["train.npy"]
        EXTRACT --> LENGTHS["train.lengths"]
    end
```

To extract features, use:

```bash
# set your own path here
manifest_path=/path/to/manifest
checkpoint_path=/path/to/emotion2vec_ckpt
feat_path=/path/to/feats
fairseq_root=/path/to/fairseq_root
model_path=../upstream # path to emotion2vec/upstream

# generate features with emotion2vec
bash scripts/emotion2vec_extract_features.sh $fairseq_root $manifest_path $model_path $checkpoint_path $feat_path

cp $manifest_path/train.emo $feat_path
```

This process generates three key files:
- `train.npy`: Features extracted from audio files
- `train.lengths`: Length information for each feature
- `train.emo`: Emotion labels (copied from manifest directory)

The `extract_features.py` script supports two granularity options:
- `frame`: Frame-level features [T×768] (T = number of frames)
- `utterance`: Utterance-level features [1×768]

For IEMOCAP evaluation, frame-level features are used by default as they contain more detailed temporal information.

Sources: [scripts/extract_features.py:10-66](), [iemocap_downstream/README.md:22-30]()

## Model Training and Evaluation

Once features are extracted, a simple downstream model is trained to classify emotions.

### Training and Evaluation Pipeline

```mermaid
flowchart TB
    subgraph "ModelTrainingAndEvaluation"
        FEAT["train.npy"] --> TRAIN["train.sh"]
        LEN["train.lengths"] --> TRAIN
        EMO["train.emo"] --> TRAIN
        
        TRAIN --> MODEL["BaseModel (Linear Layers)"]
        MODEL --> CV["5-fold Cross-validation"]
        
        CV --> METRICS["Evaluation Metrics"]
        METRICS --> WA["Weighted Accuracy"]
        METRICS --> UA["Unweighted Accuracy"]
        METRICS --> F1["F1 Score"]
    end
```

The training process uses leave-one-session-out 5-fold cross-validation:
1. In each fold, one session is used for testing and the remaining four for training
2. The process is repeated five times, with each session serving as the test set once
3. The final performance is the average across all five folds

To train the model:

```bash
feat_path=/path/to/feats
bash train.sh ${feat_path}/train
```

The model is a simple linear classifier that takes emotion2vec features as input and outputs probabilities for the four emotion classes (happy, sad, angry, neutral).

Sources: [iemocap_downstream/README.md:38-44]()

## Code Components

The following table shows the key components involved in the IEMOCAP evaluation:

| Component | File | Description |
|-----------|------|-------------|
| Data Preparation | `scripts/iemocap_manifest_and_labels.sh` | Generates manifest files and emotion labels from raw IEMOCAP dataset |
| Feature Extraction | `scripts/emotion2vec_extract_features.sh` | Wrapper script for feature extraction |
| Feature Extraction | `scripts/extract_features.py` | Core feature extraction code that uses the emotion2vec model |
| Model Training | `iemocap_downstream/train.sh` | Wrapper script for model training |
| Model Architecture | `iemocap_downstream/model.py` | Defines the downstream model architecture |
| Data Processing | `iemocap_downstream/data.py` | Handles data loading and preprocessing |
| Training Loop | `iemocap_downstream/main.py` | Implements the training and evaluation loops |
| Inference | `iemocap_downstream/inference.ipynb` | Example notebook for inference with trained models |

Sources: [iemocap_downstream/README.md:1-47]()

## Using Pre-extracted Features

For convenience, pre-extracted features are available for download:

- `train.npy`: Features extracted with emotion2vec
- `train.lengths`: Length information for each feature
- `train.emo`: Emotion labels

These files can be downloaded from Google Drive or Baidu Netdisk links provided in the repository README.

Sources: [iemocap_downstream/README.md:32-36]()

## Further Customization

The IEMOCAP evaluation provides a standard benchmark, but the framework allows for further customization:

1. More complex downstream models can be implemented to improve performance
2. Different feature granularities (frame-level vs. utterance-level) can be explored
3. Different emotions or combinations of emotions can be evaluated

For inference on new data, an example Jupyter notebook `inference.ipynb` is provided in the repository.

Sources: [iemocap_downstream/README.md:44-47]()

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iemocap_downstream/README.md](iemocap_downstream/README.md)
- [iemocap_downstream/data.py](iemocap_downstream/data.py)
- [iemocap_downstream/scripts/emotion2vec_speech_features.py](iemocap_downstream/scripts/emotion2vec_speech_features.py)
- [iemocap_downstream/scripts/iemocap_manifest.py](iemocap_downstream/scripts/iemocap_manifest.py)
- [scripts/extract_features.py](scripts/extract_features.py)

</details>



## Purpose and Scope

This document details the process of preparing the IEMOCAP (Interactive Emotional Dyadic Motion Capture) dataset for use with emotion2vec models. The preparation process involves downloading the dataset, generating manifests and labels, and extracting features using the emotion2vec model. This is a prerequisite step before training downstream speech emotion recognition models.

For information about extracting features from prepared data, see [Feature Extraction for IEMOCAP](#3.1.2).

## IEMOCAP Dataset Overview

The IEMOCAP dataset is a standard benchmark for evaluating speech emotion recognition systems. It contains approximately 12 hours of audiovisual data from 10 actors in dyadic sessions. For the emotion2vec downstream evaluation, we use the standard subset of 5,531 utterances labeled with 4 emotions: happy, sad, angry, and neutral.

Sources: [iemocap_downstream/README.md:1-2]()

## Data Preparation Workflow

The overall workflow for preparing IEMOCAP data involves three main steps:

```mermaid
flowchart TD
    A["Download IEMOCAP Dataset"] --> B["Generate Manifests and Labels"]
    B --> C["Extract Features using emotion2vec"]
    C --> D["Prepare for Model Training"]
    
    subgraph "Scripts Used"
        E["iemocap_manifest_and_labels.sh"]
        F["emotion2vec_extract_features.sh"]
    end
    
    B -.-> E
    C -.-> F
```

Sources: [iemocap_downstream/README.md:6-26]()

## Detailed Preparation Steps

### 1. Downloading the IEMOCAP Dataset

The IEMOCAP dataset requires official access permissions and must be downloaded from the USC website.

1. Request access to the IEMOCAP dataset through the [official form](https://docs.google.com/forms/d/e/1FAIpQLScBecgI2K5bFTrXi_-05IYSSwOcqL5mX7dh57xcJV1m_NoznA/viewform?usp=sf_link)
2. Download the complete `IEMOCAP_full_release` package
3. Extract the dataset to a designated directory

Sources: [iemocap_downstream/README.md:7]()

### 2. Generating Manifests and Labels

The manifest generation process creates necessary index files that map audio data to their labels.

```mermaid
graph TD
    subgraph "Manifest Generation Process"
        A["IEMOCAP Raw Data"] -->|"iemocap_manifest.py"| B["Generate train.tsv"]
        A -->|"Parse emotion labels"| C["Generate train.emo"]
        B --> D["Manifest File: train.tsv"]
        C --> E["Label File: train.emo"]
    end
    
    subgraph "File Formats"
        D1["train.tsv format:
        path_to_audio\tframes"]
        E1["train.emo format:
        file_id\temotion_label"]
    end
    
    D --> D1
    E --> E1
```

The manifest generation is handled by the `iemocap_manifest_and_labels.sh` script which:

1. Parses the IEMOCAP directory structure
2. Identifies audio files and their corresponding emotion labels
3. Creates a TSV file that maps file paths to frame lengths
4. Creates an emotion label file (.emo) containing utterance IDs and emotion labels

Sources: [iemocap_downstream/scripts/iemocap_manifest.py:10-52]()

### 3. Feature Extraction

Once the manifests and labels are generated, features are extracted using the emotion2vec model.

```mermaid
flowchart LR
    A["Audio Files
    (.wav)"] --> B["emotion2vec_extract_features.sh"]
    
    subgraph "Feature Extraction Process"
        B --> C["Audio Processing"]
        C --> D["emotion2vec Model"]
        D --> E["Frame & Utterance Features"]
    end
    
    E --> F["Feature Files (.npy)"]
    E --> G["Length Files (.lengths)"]
    
    H["Labels (.emo)"] --> I["Prepared Dataset"]
    F --> I
    G --> I
```

The feature extraction is performed using `emotion2vec_extract_features.sh`, which:

1. Takes audio files from the manifest
2. Processes each file through the emotion2vec model
3. Extracts frame-level features (tensors of shape [T×768], where T is the number of frames)
4. Optionally computes utterance-level features (by averaging frame features, shape [1×768])
5. Stores features in .npy files and frame lengths in .lengths files

Sources: [scripts/extract_features.py:10-70](), [iemocap_downstream/scripts/emotion2vec_speech_features.py:22-123]()

### 4. Directory Structure and Output Files

After the preparation process, you should have the following files in your feature path directory:

| File | Description | Format |
|------|-------------|--------|
| `train.npy` | Extracted features from emotion2vec | NumPy array of float32 values, shape [N×768] where N is total frames |
| `train.lengths` | Number of frames per utterance | Text file with one integer per line |
| `train.emo` | Emotion labels for each utterance | Text file with format `utterance_id\temotion_label` |

Sources: [iemocap_downstream/README.md:27-31]()

## Complete Command Sequence

Here is the complete sequence of commands to prepare IEMOCAP data for use with emotion2vec:

```bash
# Set paths (replace with your actual paths)
IEMOCAP_ROOT=/path/to/IEMOCAP_full_release
manifest_path=/path/to/manifest
checkpoint_path=/path/to/emotion2vec_ckpt
feat_path=/path/to/feats
fairseq_root=/path/to/fairseq_root
model_path=../upstream

# Generate manifest and labels from raw dataset
bash scripts/iemocap_manifest_and_labels.sh $IEMOCAP_ROOT $manifest_path

# Generate features with emotion2vec
bash scripts/emotion2vec_extract_features.sh $fairseq_root $manifest_path $model_path $checkpoint_path $feat_path

# Copy emotion labels to feature path
cp $manifest_path/train.emo $feat_path
```

Sources: [iemocap_downstream/README.md:10-26]()

## Alternative: Using Pre-processed Data

If you don't want to process the data from scratch, pre-processed IEMOCAP features are available for download:

| File | Download Links |
|------|---------------|
| `train.npy` | [Google Drive](https://drive.google.com/file/d/1WI9rM9v-WIBKhzDRHWwkgvJNHY1ZkEhd/view?usp=sharing) / [Baidu Netdisk](https://pan.baidu.com/s/1kWpT2X5gVc6pYULN0WdSdg?pwd=hsjt) |
| `train.lengths` | [Google Drive](https://drive.google.com/file/d/1wnPBKwxz19ucirrdjlvZdhqvjb3efaj2/view?usp=sharing) / [Baidu Netdisk](https://pan.baidu.com/s/1pa7GHnGyTZw_fi-U1y4YgA?pwd=a99c) |
| `train.emo` | [Google Drive](https://drive.google.com/file/d/1UQZwfGXqCh58XJaaOJsEvJH1cKNXAy-3/view?usp=sharing) / [Baidu Netdisk](https://pan.baidu.com/s/1A_DTIoC7VbTxly5HzUZfpw?pwd=j9xv) |

Sources: [iemocap_downstream/README.md:32-36]()

## Data Loading Architecture

The prepared data is loaded during training using the `SpeechDataset` class in `data.py`:

```mermaid
classDiagram
    class load_dataset {
        +npy_data
        +sizes
        +offsets
        +emo_labels
    }
    
    class SpeechDataset {
        +feats
        +sizes
        +offsets
        +labels
        +shuffle
        +sort_by_length
        +__getitem__()
        +__len__()
        +collator()
    }
    
    class load_ssl_features {
        +feature_path
        +label_dict
        +max_speech_seq_len
    }
    
    class train_valid_test_iemocap_dataloader {
        +train_loader
        +val_loader
        +test_loader
    }
    
    load_dataset --> SpeechDataset: provides data
    load_ssl_features --> load_dataset: calls
    SpeechDataset --> train_valid_test_iemocap_dataloader: creates loaders
```

The data loading architecture implements:

1. `load_dataset()`: Loads features, sizes, offsets, and labels from prepared files
2. `SpeechDataset`: Custom dataset class to handle emotion2vec features and labels
3. `load_ssl_features()`: Helper function to prepare the dataset for training
4. `train_valid_test_iemocap_dataloader()`: Creates data loaders for training, validation, and testing with session-based splits

Sources: [iemocap_downstream/data.py:11-199]()

## Next Steps

After completing the data preparation steps outlined in this document, you can proceed to:

1. Extract features using emotion2vec (if not done already) - see [Feature Extraction for IEMOCAP](#3.1.2)
2. Train downstream models using the prepared features - see [Model Training](#3.1.3)
3. Evaluate the performance of your trained models - see [Evaluation and Results](#3.1.4)

---

# Page: Feature Extraction for IEMOCAP

# Feature Extraction for IEMOCAP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iemocap_downstream/README.md](iemocap_downstream/README.md)
- [iemocap_downstream/scripts/emotion2vec_extract_features.sh](iemocap_downstream/scripts/emotion2vec_extract_features.sh)
- [scripts/extract_features.py](scripts/extract_features.py)

</details>



## Purpose and Scope

This page documents the process of extracting emotion2vec features from the Interactive Emotional Dyadic Motion Capture (IEMOCAP) dataset for downstream speech emotion recognition tasks. It covers the extraction workflow, available methods, and technical details of how features are generated and stored. For information about preparing the IEMOCAP dataset, see [Data Preparation](#3.1.1), and for downstream model training using these features, see [Model Training](#3.1.3).

## Feature Extraction Workflow

The feature extraction process transforms raw audio files from the IEMOCAP dataset into numerical representations (features) using the emotion2vec model. These features can then be used to train downstream classifiers for emotion recognition.

```mermaid
flowchart LR
    subgraph "Input"
        WAV["IEMOCAP .wav files"]
        MAN["Manifest files (.scp)"]
    end

    subgraph "Processing"
        E2V["emotion2vec model"]
        EXT["Feature Extractor"]
    end

    subgraph "Output"
        NPY["train.npy
        (Feature matrices)"]
        LEN["train.lengths
        (Sequence lengths)"]
        EMO["train.emo
        (Emotion labels)"]
    end

    WAV --> MAN
    MAN --> EXT
    E2V --> EXT
    EXT --> NPY
    EXT --> LEN
    EMO --> EMO
```

Sources: [iemocap_downstream/README.md:4-30](), [iemocap_downstream/scripts/emotion2vec_extract_features.sh:1-25]()

## Feature Extraction Methods

There are two ways to obtain emotion2vec features for the IEMOCAP dataset:

### Method 1: Extract Features from Scratch

This method involves processing the raw IEMOCAP audio files through the emotion2vec model to generate features.

```mermaid
sequenceDiagram
    participant User
    participant Scripts as "Shell Scripts"
    participant Model as "emotion2vec Model"
    participant Files as "File System"
    
    User->>Scripts: Run "iemocap_manifest_and_labels.sh"
    Scripts->>Files: Generate manifests & labels
    Note over Files: manifest_path/train.scp
    Note over Files: manifest_path/train.emo
    
    User->>Scripts: Run "emotion2vec_extract_features.sh"
    Scripts->>Model: Load checkpoint
    Scripts->>Files: Read manifest files
    Scripts->>Model: Extract features (layer 12)
    Model->>Files: Save features
    Note over Files: feat_path/train.npy
    Note over Files: feat_path/train.lengths
    
    User->>Scripts: Copy emotion labels
    Scripts->>Files: Copy train.emo to feat_path
```

Steps to extract features from scratch:

1. Generate manifest and emotion labels from the raw IEMOCAP dataset:
   ```bash
   bash scripts/iemocap_manifest_and_labels.sh $IEMOCAP_ROOT $manifest_path
   ```

2. Extract features using emotion2vec:
   ```bash
   bash scripts/emotion2vec_extract_features.sh $fairseq_root $manifest_path $model_path $checkpoint_path $feat_path
   ```

3. Copy the emotion labels to the feature directory:
   ```bash
   cp $manifest_path/train.emo $feat_path
   ```

Sources: [iemocap_downstream/README.md:6-26](), [iemocap_downstream/scripts/emotion2vec_extract_features.sh:1-25]()

### Method 2: Download Pre-extracted Features

To save time and computational resources, pre-extracted features can be downloaded directly:

| File | Purpose | Download Links |
|------|---------|---------------|
| `train.npy` | Feature matrices | [Google Drive](https://drive.google.com/file/d/1WI9rM9v-WIBKhzDRHWwkgvJNHY1ZkEhd/view?usp=sharing) \| [Baidu Netdisk](https://pan.baidu.com/s/1kWpT2X5gVc6pYULN0WdSdg?pwd=hsjt) |
| `train.lengths` | Sequence lengths | [Google Drive](https://drive.google.com/file/d/1wnPBKwxz19ucirrdjlvZdhqvjb3efaj2/view?usp=sharing) \| [Baidu Netdisk](https://pan.baidu.com/s/1pa7GHnGyTZw_fi-U1y4YgA?pwd=a99c) |
| `train.emo` | Emotion labels | [Google Drive](https://drive.google.com/file/d/1UQZwfGXqCh58XJaaOJsEvJH1cKNXAy-3/view?usp=sharing) \| [Baidu Netdisk](https://pan.baidu.com/s/1A_DTIoC7VbTxly5HzUZfpw?pwd=j9xv) |

Sources: [iemocap_downstream/README.md:32-36]()

## Feature Extraction Technical Details

### Feature Extraction Architecture

The feature extraction process leverages a pretrained emotion2vec model to transform audio signals into high-dimensional embeddings.

```mermaid
flowchart TD
    subgraph "Feature Extraction Process"
        direction TB
        
        WAV["Audio Input (.wav)"] --> NORM["Audio Normalization"]
        NORM --> E2V["emotion2vec Model"]
        E2V --> FEAT["Feature Extraction"]
        FEAT --> GRAN["Granularity Selection"]
        
        GRAN --> FR["Frame-level Features
        [T×768 dimensions]"]
        GRAN --> UT["Utterance-level Features
        [1×768 dimensions]"]
    end
    
    subgraph "Implementation Components"
        direction TB
        
        SHELL["emotion2vec_extract_features.sh"] --> SCRIPT["emotion2vec_speech_features.py"]
        SCRIPT --> CKPT["Pretrained Checkpoint"]
        SCRIPT --> LAYER["Layer Selection (12th layer)"]
    end
    
    WAV --> SHELL
    CKPT --> E2V
    LAYER --> FEAT
```

Sources: [scripts/extract_features.py:1-70](), [iemocap_downstream/scripts/emotion2vec_extract_features.sh:1-25]()

### Feature Granularity Options

The emotion2vec feature extractor supports two types of feature granularity:

1. **Frame-level features**:
   - Dimension: [T×768] where T is the number of frames
   - Provides temporal resolution for each audio segment
   - Useful for sequence modeling approaches

2. **Utterance-level features**:
   - Dimension: [1×768]
   - Computed by averaging frame-level features across time
   - Provides a single vector representation for each utterance
   - Useful for simple classification models

The feature extraction script for IEMOCAP extracts features from layer 12 (the final layer) of the emotion2vec model by default.

Sources: [scripts/extract_features.py:57-63]()

## Output Files Description

The feature extraction process generates three key files:

1. **`train.npy`**
   - Contains the extracted feature matrices
   - For frame-level extraction: shape is [N, T, 768] where N is the number of utterances and T varies by utterance length
   - For utterance-level extraction: shape is [N, 768]

2. **`train.lengths`**
   - Contains the length (number of frames) for each utterance
   - Used to properly handle variable-length sequences during model training

3. **`train.emo`**
   - Contains emotion labels for each utterance
   - Used as ground truth for training emotion recognition models
   - Standard IEMOCAP labels: happy, sad, angry, neutral

Sources: [iemocap_downstream/README.md:27-30]()

## Implementation Details

### Feature Extraction Script

The core feature extraction functionality is implemented in `extract_features.py`, which:

1. Loads a pretrained emotion2vec model
2. Reads audio files (WAV format)
3. Applies layer normalization if configured
4. Runs the audio through the model to extract features
5. Processes features according to the specified granularity (frame or utterance)
6. Saves the resulting features to a numpy (.npy) file

The script accepts parameters for:
- Source file (WAV file)
- Target file (NPY output)
- Model directory
- Checkpoint directory
- Granularity (frame or utterance)

Sources: [scripts/extract_features.py:10-21](), [scripts/extract_features.py:42-66]()

### IEMOCAP-Specific Extraction

For the IEMOCAP dataset, the `emotion2vec_extract_features.sh` script:

1. Sets up the environment and CUDA settings
2. Takes manifest path, model path, checkpoint path, and save directory as inputs
3. Extracts features specifically from layer 12 of the emotion2vec model
4. Processes all utterances listed in the manifest file
5. Saves the resulting features in the specified save directory

Sources: [iemocap_downstream/scripts/emotion2vec_extract_features.sh:1-25]()

## Using Extracted Features

After extracting the features, they can be used to train a downstream emotion recognition model:

```bash
feat_path=/path/to/feats
bash train.sh ${feat_path}/train
```

The standard evaluation approach uses a leave-one-session-out 5-fold cross-validation, where each fold uses one session from IEMOCAP as the test set and the remaining sessions for training.

Since frame-level features are provided, you can implement various downstream models:
- Simple linear layers for utterance-level classification
- Recurrent networks (LSTM/GRU) for sequence modeling
- Transformer-based models for contextual emotion recognition

For more information on model training and evaluation, see [Model Training](#3.1.3) and [Evaluation and Results](#3.1.4).

Sources: [iemocap_downstream/README.md:38-44]()

---

# Page: Model Training

# Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iemocap_downstream/README.md](iemocap_downstream/README.md)
- [iemocap_downstream/main.py](iemocap_downstream/main.py)
- [iemocap_downstream/model.py](iemocap_downstream/model.py)
- [iemocap_downstream/train.sh](iemocap_downstream/train.sh)
- [scripts/extract_features.py](scripts/extract_features.py)

</details>



This page documents the process of training a downstream model using emotion2vec features for speech emotion recognition tasks. It focuses specifically on the IEMOCAP downstream task, which uses a simple linear model trained on top of the pre-extracted emotion2vec features. For information about preparing the IEMOCAP dataset, see [Data Preparation](#3.1.1), and for feature extraction, see [Feature Extraction for IEMOCAP](#3.1.2).

## Model Architecture

The downstream model for IEMOCAP emotion recognition is a simple feed-forward neural network with linear layers, defined in the `BaseModel` class. This lightweight architecture leverages the powerful representations learned by emotion2vec, requiring minimal additional parameters to achieve strong performance.

```mermaid
flowchart LR
    subgraph "BaseModel Architecture"
        I["Input Features
        (768 dimensions)"] --> L1["Pre-Net
        Linear(768→256)"]
        L1 --> ACT["ReLU
        Activation"]
        ACT --> POOL["Mean Pooling
        Over Time"]
        POOL --> L2["Post-Net
        Linear(256→4)"]
        L2 --> O["Output
        (4 emotions)"]
    end
```

Sources: [iemocap_downstream/model.py:1-22]()

The model architecture consists of:
1. **Pre-Net**: A linear layer that reduces the 768-dimensional emotion2vec features to 256 dimensions
2. **Activation**: A ReLU activation function
3. **Pooling**: Mean pooling across the time dimension to handle variable-length inputs
4. **Post-Net**: A linear layer that projects the 256-dimensional features to the number of emotion classes (4 for IEMOCAP)

The model is designed to work with frame-level features from emotion2vec, pooling them to create utterance-level predictions.

## Training Process

The training process employs a leave-one-session-out 5-fold cross-validation approach, which is standard for IEMOCAP evaluation. Each fold uses one of the five IEMOCAP sessions as the test set and the remaining four sessions for training and validation.

```mermaid
flowchart TD
    subgraph "5-Fold Cross-Validation Process"
        LOAD["load_ssl_features()
        Load emotion2vec features"] --> SPLIT["Split Data
        (Leave-one-session-out)"]
        
        SPLIT --> |"Fold 1"| F1["Train: Sessions 2,3,4,5
        Test: Session 1"]
        SPLIT --> |"Fold 2"| F2["Train: Sessions 1,3,4,5
        Test: Session 2"]
        SPLIT --> |"Fold 3"| F3["Train: Sessions 1,2,4,5
        Test: Session 3"]
        SPLIT --> |"Fold 4"| F4["Train: Sessions 1,2,3,5
        Test: Session 4"]
        SPLIT --> |"Fold 5"| F5["Train: Sessions 1,2,3,4
        Test: Session 5"]
        
        F1 & F2 & F3 & F4 & F5 --> TRAIN["train_one_epoch()
        Train model"]
        
        TRAIN --> VAL["validate_and_test()
        Validate model"]
        
        VAL --> |"Best model"| SAVE["Save model
        (Based on validation WA)"]
        
        SAVE --> TEST["validate_and_test()
        Test on held-out session"]
        
        TEST --> AVG["Calculate average
        across all folds"]
    end
```

Sources: [iemocap_downstream/main.py:27-92]()

### Training Loop

For each fold, the training process follows these steps:

1. **Load features**: Load pre-extracted emotion2vec features
2. **Split data**: Determine which session will be used for testing
3. **Initialize model**: Create a new BaseModel instance
4. **Training loop**:
   - Train for a set number of epochs (default: 100)
   - For each epoch:
     - Train the model on the training set
     - Validate on the validation set
     - If validation weighted accuracy (WA) improves, save the model
5. **Evaluation**: Load the best model and evaluate on the test set
6. **Aggregation**: Calculate average performance across all folds

Sources: [iemocap_downstream/main.py:67-92]()

### Optimization Strategy

The training uses the following optimization configuration:

- **Optimizer**: RMSprop with momentum 0.9
- **Learning Rate Scheduler**: CyclicLR that cycles between base_lr and max_lr
- **Loss Function**: Cross-Entropy Loss

```mermaid
flowchart LR
    subgraph "Optimization Strategy"
        OPT["RMSprop Optimizer
        lr=5e-4, momentum=0.9"] --> SCH["CyclicLR Scheduler
        base_lr=5e-4, max_lr=1e-3"]
        
        SCH --> LOSS["CrossEntropyLoss
        For 4-class classification"]
    end
```

Sources: [iemocap_downstream/main.py:60-62](), [iemocap_downstream/train.sh:8-15]()

## Running the Training

The training process is executed using a simple bash script that configures the necessary parameters and calls the main Python script.

### Basic Usage

To train the model, run:

```bash
bash train.sh /path/to/features/train
```

Where `/path/to/features/train` is the path to the directory containing the extracted features (`train.npy`), lengths file (`train.lengths`), and emotion labels (`train.emo`).

Sources: [iemocap_downstream/README.md:38-43](), [iemocap_downstream/train.sh:1-15]()

### Configuration Parameters

The training script accepts the following parameters:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| dataset._name | IEMOCAP | Dataset name |
| dataset.feat_path | (Required) | Path to feature files |
| model._name | BaseModel | Model architecture to use |
| dataset.batch_size | 128 | Batch size for training |
| optimization.epoch | 100 | Number of training epochs |
| optimization.lr | 5e-4 | Base learning rate |
| dataset.eval_is_test | false | Whether to use test set for validation |

Sources: [iemocap_downstream/train.sh:8-15]()

## Model Training Implementation Details

The training process is implemented in `main.py`, which handles the entire pipeline from data loading to evaluation. The key components are:

1. **Data Loading**: Uses the `load_ssl_features` function to load emotion2vec features and labels
2. **Dataloader Creation**: Splits data into train, validation, and test sets using the `train_valid_test_iemocap_dataloader` function
3. **Model Training**: Uses the `train_one_epoch` function to train the model for each epoch
4. **Model Validation**: Uses the `validate_and_test` function to validate and test the model
5. **Model Saving**: Saves the model with the best validation weighted accuracy

```mermaid
sequenceDiagram
    participant Script as "train.sh"
    participant Main as "main.py"
    participant Data as "data.py functions"
    participant Model as "BaseModel"
    participant Utils as "utils.py functions"
    
    Script->>Main: Run with config parameters
    
    Main->>Data: load_ssl_features()
    Data-->>Main: Return dataset
    
    Main->>Data: train_valid_test_iemocap_dataloader()
    Data-->>Main: Return train/val/test loaders
    
    Main->>Model: Initialize BaseModel(input_dim=768, output_dim=4)
    
    loop For each epoch
        Main->>Utils: train_one_epoch()
        Utils->>Model: Forward pass and optimization
        Utils-->>Main: Return training loss
        
        Main->>Utils: validate_and_test()
        Utils->>Model: Forward pass on validation set
        Utils-->>Main: Return validation metrics
        
        alt Best validation WA
            Main->>Model: Save model state_dict()
        end
    end
    
    Main->>Model: Load best model
    Main->>Utils: validate_and_test() on test set
    Utils-->>Main: Return test metrics
    
    Main->>Main: Calculate average across all folds
```

Sources: [iemocap_downstream/main.py:1-96]()

## Evaluation Metrics

The model is evaluated using three standard metrics for emotion recognition:

1. **Weighted Accuracy (WA)**: Accuracy weighted by class distribution (equivalent to standard accuracy)
2. **Unweighted Accuracy (UA)**: Average of per-class accuracies (accounts for class imbalance)
3. **F1 Score**: Harmonic mean of precision and recall

The performance of the model is reported as the average of these metrics across all five folds. The implementation prioritizes weighted accuracy (WA) for model selection during training.

Sources: [iemocap_downstream/main.py:85-92]()

## Summary

The model training process for emotion2vec on IEMOCAP leverages a simple architecture to demonstrate the effectiveness of the extracted features. The process follows a standardized evaluation protocol with 5-fold cross-validation and provides a strong baseline for speech emotion recognition. The simplicity of the model (just two linear layers) highlights the quality of the emotion2vec representations, as they contain sufficient information for emotion classification with minimal additional processing.

---

# Page: Evaluation and Results

# Evaluation and Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iemocap_downstream/README.md](iemocap_downstream/README.md)
- [iemocap_downstream/inference.ipynb](iemocap_downstream/inference.ipynb)
- [iemocap_downstream/utils.py](iemocap_downstream/utils.py)
- [scripts/extract_features.py](scripts/extract_features.py)

</details>



This document explains the evaluation methodology and result interpretation for the emotion2vec model on downstream speech emotion recognition (SER) tasks, with a specific focus on the IEMOCAP dataset. For information about data preparation and feature extraction, see [Data Preparation](#3.1.1) and [Feature Extraction for IEMOCAP](#3.1.2). For details on model training, see [Model Training](#3.1.3).

## Evaluation Methodology

The emotion2vec model is evaluated using a leave-one-session-out 5-fold cross-validation approach on the IEMOCAP dataset. This rigorous methodology ensures that the model's performance is evaluated across different speakers and recording conditions.

```mermaid
flowchart LR
    subgraph "5-Fold Cross-Validation"
        direction TB
        F1["Fold 1
        Train: Sessions 2-5
        Test: Session 1"]
        F2["Fold 2
        Train: Sessions 1,3-5
        Test: Session 2"]
        F3["Fold 3
        Train: Sessions 1-2,4-5
        Test: Session 3"]
        F4["Fold 4
        Train: Sessions 1-3,5
        Test: Session 4"]
        F5["Fold 5
        Train: Sessions 1-4
        Test: Session 5"]
    end
    
    D["IEMOCAP Dataset
    5531 utterances
    4 emotions"] --> F1 & F2 & F3 & F4 & F5
    
    F1 & F2 & F3 & F4 & F5 --> R["Aggregated Results
    - Weighted Accuracy
    - Unweighted Accuracy
    - Weighted F1 Score"]
```

Sources: [iemocap_downstream/README.md:38-43]()

### Evaluation Metrics

Three key metrics are used to evaluate the performance of the model:

1. **Weighted Accuracy (WA)**: The ratio of correctly predicted samples to the total number of samples, multiplied by 100.
   ```
   WA = (Number of correct predictions / Total number of samples) × 100
   ```

2. **Unweighted Accuracy (UA)**: The average of per-class accuracies, multiplied by 100. This metric gives equal importance to each emotion class regardless of its frequency in the dataset.
   ```
   UA = (Sum of per-class accuracies / Number of classes) × 100
   ```

3. **Weighted F1 Score (WF1)**: A weighted average of F1 scores for each class, calculated as:
   ```
   WF1 = (Sum of (F1 score for class i × Number of samples in class i)) / Total number of samples × 100
   ```

Sources: [iemocap_downstream/utils.py:28-72](), [iemocap_downstream/utils.py:77-102]()

## Evaluation Process

The evaluation process follows a systematic flow from model inference to metric computation:

```mermaid
flowchart TD
    subgraph "Model Inference"
        MI["BaseModel Forward Pass"] --> PD["Predictions"]
    end
    
    subgraph "Metric Calculation"
        PD --> WA["Weighted Accuracy"]
        PD --> UA["Unweighted Accuracy"]
        PD --> TP["True Positives"] & FP["False Positives"] & FN["False Negatives"]
        TP & FP & FN --> PR["Precision & Recall"]
        PR --> F1["F1 Scores"]
        F1 --> WF1["Weighted F1"]
    end
    
    MI --> GT["Ground Truth Labels"]
    GT --> WA & UA
    GT --> TP & FN
```

Sources: [iemocap_downstream/utils.py:28-72]()

### Implementation Details

The validation and testing process is implemented in the `validate_and_test` function, which:

1. Sets the model to evaluation mode
2. Processes each batch from the data loader
3. Computes model predictions
4. Accumulates statistics for true positives, false positives, and false negatives
5. Calculates weighted accuracy, unweighted accuracy, and weighted F1 score

The implementation carefully handles edge cases such as divisions by zero when calculating precision, recall, and F1 scores.

Sources: [iemocap_downstream/utils.py:28-72](), [iemocap_downstream/utils.py:77-102]()

## Interpreting Results

The results from the evaluation metrics provide different insights into the model's performance:

| Metric | What It Tells You | When It's Important |
|--------|-------------------|---------------------|
| Weighted Accuracy | Overall performance across all samples | When class distribution is balanced |
| Unweighted Accuracy | Performance across all emotion classes, regardless of frequency | When some emotion classes are underrepresented |
| Weighted F1 Score | Balance between precision and recall, weighted by class frequency | When false positives and false negatives have different impacts |

### Result Analysis Process

```mermaid
flowchart LR
    subgraph "Evaluation Cycle"
        direction TB
        TR["Train Model"] --> EV["Evaluate Performance"]
        EV --> AN["Analyze Results"]
        AN --> AD["Adjust Model/Parameters"]
        AD --> TR
    end
    
    subgraph "Analysis Tools"
        CM["Confusion Matrix"]
        PC["Per-Class Metrics"]
        CV["Cross-Validation Stability"]
    end
    
    AN --> CM & PC & CV
```

Sources: [iemocap_downstream/utils.py:28-72]()

## Making Inferences

After training and evaluation, the model can be used for inference on new audio samples. The basic inference process consists of:

1. Loading the trained model from a checkpoint
2. Extracting emotion2vec features from the audio
3. Passing the features through the model
4. Interpreting the output as one of the four emotion categories (angry, happy, neutral, sad)

```mermaid
flowchart LR
    subgraph "Inference Pipeline"
        LP["Load Pretrained Model"] --> EF["Extract emotion2vec Features"]
        EF --> PM["Pass Through Model"]
        PM --> PR["Get Predictions"]
        PR --> MP["Map to Emotion Labels"]
    end
    
    CP["Checkpoint (.pth)"] --> LP
    AF["Audio File"] --> EF
    
    subgraph "Label Mapping"
        LM["0: 'ang' (angry)
        1: 'hap' (happy)
        2: 'neu' (neutral)
        3: 'sad' (sad)"]
    end
    
    MP --> LM
```

Sources: [iemocap_downstream/inference.ipynb:16-32]()

## Expected Performance

When using emotion2vec features with a simple linear classifier on the IEMOCAP dataset, users can typically expect:

- **Weighted Accuracy**: Competitive performance compared to state-of-the-art models
- **Unweighted Accuracy**: Good balance across different emotion classes
- **Cross-validation Stability**: Consistent performance across different sessions/folds

The README suggests that using more complex downstream models with the provided frame-level features may lead to further performance improvements.

Sources: [iemocap_downstream/README.md:43-44]()

## Troubleshooting Evaluation

If evaluation results are unexpected, consider the following:

1. **Check Data Balance**: Imbalanced emotion classes can significantly affect metrics
2. **Verify Feature Extraction**: Ensure features were correctly extracted at the appropriate granularity
3. **Examine Fold Performance**: Large variations across folds may indicate issues with the model's generalization
4. **Inspect Confusion Matrix**: Identify which emotions are most frequently confused

## Next Steps

After evaluating the model's performance, potential next steps include:

1. **Feature Analysis**: Analyzing which emotion2vec features contribute most to classification
2. **Model Complexity**: Implementing more sophisticated downstream models as suggested in the documentation
3. **Hyperparameter Tuning**: Further optimizing model parameters based on evaluation results
4. **Cross-Dataset Validation**: Testing the model's performance on other SER datasets

For users who want to implement more complex models for better performance, the frame-level features (`train.npy`) provide a richer representation than the utterance-level features.

Sources: [iemocap_downstream/README.md:43-44]()

---

# Page: Technical Details

# Technical Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [upstream/models/emotion2vec.py](upstream/models/emotion2vec.py)

</details>



This document provides in-depth technical information about the implementation of emotion2vec and emotion2vec+ models. It covers the internal architecture, core components, code structure, and processing pipelines. For installation and usage information, see [Installation and Usage](#2), and for performance metrics, see [Performance and Capabilities](#1.2).

## Architecture Design

The emotion2vec system is based on a self-supervised learning framework that extracts universal speech emotion representations. The architecture builds upon the Data2Vec model architecture but is specialized for emotion representation.

```mermaid
graph TD
    subgraph "emotion2vec Model Architecture"
        Input["Audio Input"] --> FE["Audio Encoder"]
        FE --> DP["Dropout Input"]
        DP --> B["Transformer Blocks"]
        B --> Norm["Layer Normalization"]
        Norm --> Output["Output Features [768-dim]"]
        
        subgraph "Transformer Block Details"
            TB["Transformer Block"] --> LN1["Layer Norm"]
            LN1 --> Attn["Self-Attention"]
            Attn --> DP1["DropPath"]
            DP1 --> Add1["+ Residual"]
            Add1 --> LN2["Layer Norm"]
            LN2 --> MLP["MLP"]
            MLP --> DP2["DropPath"]
            DP2 --> Add2["+ Residual"]
        end
    end
```

Sources: [upstream/models/emotion2vec.py:13-188](), [README.md:143-145]()

## Core Components

### Data2VecMultiModel

The core model class for emotion2vec is `Data2VecMultiModel`, which extends the `BaseFairseqModel` class from fairseq. This model handles the overall architecture, including the initialization of the transformer blocks, audio encoder, and layer normalization.

```mermaid
classDiagram
    class BaseFairseqModel {
        +forward()
        +extract_features()
    }
    class Data2VecMultiModel {
        -cfg: Data2VecMultiConfig
        -task
        -modality_encoders: ModuleDict
        -alibi_biases: Dict
        -blocks: ModuleList
        -norm: LayerNorm
        +forward()
        +extract_features()
    }
    class AudioEncoder {
        -cfg: D2vAudioConfig
        -conv_encoder: ConvEncoder
        +forward()
    }
    class AltBlock {
        -attn: Attention
        -mlp: Mlp
        -norm1: LayerNorm
        -norm2: LayerNorm
        +forward()
    }
    
    BaseFairseqModel <|-- Data2VecMultiModel
    Data2VecMultiModel *-- AudioEncoder : contains
    Data2VecMultiModel *-- AltBlock : contains multiple
```

Sources: [upstream/models/emotion2vec.py:23-96]()

### Audio Encoder

The `AudioEncoder` component handles the processing of audio inputs, extracting initial features using convolutional layers before passing them to the transformer blocks. It's initialized with a configuration that determines parameters like:

- Feature dimension
- Layer normalization settings
- Dropout rates
- Convolution parameters

Sources: [upstream/models/emotion2vec.py:52-63](), [upstream/models/audio.py]()

### Transformer Blocks

The transformer blocks are the core processing units of the emotion2vec model. Each block consists of:

1. Self-attention mechanism with optional attention dropout
2. Feed-forward network (MLP) with configurable ratio
3. Dropout paths for regularization
4. Residual connections
5. Layer normalization layers

The model uses a series of these blocks (configurable via the `depth` parameter) to process the features.

Sources: [upstream/models/emotion2vec.py:75-75](), [upstream/models/modules.py]()

## Processing Pipeline

The following diagram illustrates the complete processing pipeline from audio input to emotion features or classification:

```mermaid
flowchart LR
    subgraph "Audio Processing Pipeline"
        A["Raw Audio"] --> B["AudioEncoder"]
        B --> C["Feature Extraction"]
        C --> D["Transformer Blocks"]
        D --> E["Layer Normalization"]
        E --> F["Feature Output"]
        
        F --> G1["Frame-level Features
        [T×768] dimensions"]
        F --> G2["Utterance-level Features
        [1×768] dimensions"]
        
        subgraph "emotion2vec+ Only"
            G1 & G2 --> H["Emotion Classification"]
            H --> I["9-class Emotion Labels"]
        end
        
        G1 & G2 --> J["Downstream Tasks"]
    end
```

The processing flow in the code is handled by two main methods:

1. `forward()`: The main method that processes inputs through the entire network
2. `extract_features()`: A simplified method focused on feature extraction only

Sources: [upstream/models/emotion2vec.py:97-188](), [README.md:85-101]()

## Implementation Details

### Code Structure

The emotion2vec codebase is organized as follows:

| Directory/File | Purpose |
|----------------|---------|
| `upstream/models/` | Core model implementation files |
| `upstream/models/emotion2vec.py` | Main model implementation |
| `upstream/models/audio.py` | Audio processing components |
| `upstream/models/modules.py` | Implementation of transformer blocks and other modules |
| `upstream/models/config.py` | Configuration classes and defaults |
| `upstream/tasks/` | Task definitions for training and inference |
| `scripts/` | Utility scripts for feature extraction |
| `iemocap_downstream/` | Implementation for IEMOCAP downstream evaluation |

Sources: [README.md:60-60]()

### Feature Extraction Process

Feature extraction is a key functionality of emotion2vec. The system can extract two types of features:

1. **Frame-level features**: Time-dependent features with dimensions [T×768], where T is the number of frames
2. **Utterance-level features**: A single feature vector representing the entire utterance with dimensions [1×768]

The extraction process involves:
1. Converting audio to features via the AudioEncoder
2. Processing these features through transformer blocks
3. Applying normalization
4. Optionally averaging frames for utterance-level representation

Sources: [README.md:165-169](), [upstream/models/emotion2vec.py:177-188]()

## Model Configurations

emotion2vec models are configured using a set of parameters defined in the `Data2VecMultiConfig` class. Key configuration parameters include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `embed_dim` | Dimension of the embedding vectors | 768 |
| `num_heads` | Number of attention heads | 12 |
| `depth` | Number of transformer blocks | 12 |
| `mlp_ratio` | Ratio for MLP hidden dimension | 4.0 |
| `dropout_input` | Dropout rate for input features | 0.1 |
| `encoder_dropout` | General dropout rate for encoders | 0.0 |
| `attention_dropout` | Dropout rate for attention | 0.0 |
| `activation_dropout` | Dropout rate for activation functions | 0.0 |
| `layer_norm_first` | Whether to apply layer norm before attention | True |
| `start_drop_path_rate` | Initial drop path rate | 0.0 |
| `end_drop_path_rate` | Final drop path rate | 0.0 |
| `norm_eps` | Epsilon for layer normalization | 1e-5 |

These parameters can significantly affect model performance and should be tuned based on the specific use case.

Sources: [upstream/models/config.py](), [upstream/models/emotion2vec.py:26-34]()

## Audio Processing

The emotion2vec system processes audio through several stages:

```mermaid
flowchart LR
    subgraph "Audio Processing Details"
        A["Raw Audio"] --> B["Feature Extraction
        (STFT, Mel-filterbank)"]
        B --> C["Convolutional Encoder
        (Temporal Context)"]
        C --> D["Position Embeddings"]
        D --> E["Transformer Processing"]
        E --> F["Feature Output"]
    end
```

The audio processing is handled primarily by the `AudioEncoder` class, which:

1. Converts raw waveforms into spectral features
2. Applies a convolutional encoder to extract local patterns
3. Adds positional information
4. Handles masking for self-supervised learning

The system supports various audio sampling rates and feature extraction parameters, which can be configured based on the specific application requirements.

Sources: [upstream/models/audio.py](), [README.md:146-147]()

## System Integration

emotion2vec can be integrated into applications in two main ways:

1. **Direct usage via source code**: Provides maximum flexibility but requires more implementation effort
2. **FunASR API integration**: Offers a simpler interface with less flexibility

The FunASR integration allows for easy usage with just a few lines of code:

```python
from funasr import AutoModel

model = AutoModel(
    model="iic/emotion2vec_base",
    hub="ms",  # or "hf" for Hugging Face
)

rec_result = model.generate(
    wav_file, 
    granularity="utterance"  # or "frame"
)
```

This approach automatically handles the model loading, audio processing, and feature extraction.

Sources: [README.md:189-224]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iemocap_downstream/config/default.yaml](iemocap_downstream/config/default.yaml)
- [upstream/models/config.py](upstream/models/config.py)

</details>



This page documents the configuration options available in the emotion2vec system, covering both core model configuration and downstream task configurations. Understanding these options is essential for effectively utilizing the emotion2vec and emotion2vec+ models for speech emotion recognition tasks.

For information about audio processing configuration specifically, see [Audio Processing](#4.2).

## 1. Configuration System Overview

The emotion2vec system uses a hierarchical configuration approach based on Python dataclasses for core models and YAML files for downstream tasks.

### Configuration Class Hierarchy

```mermaid
classDiagram
    class FairseqDataclass
    class D2vModalitiesConfig {
        +D2vAudioConfig audio
    }
    class Data2VecMultiConfig {
        +int depth
        +int num_heads
        +int embed_dim
        +float mlp_ratio
        +float encoder_dropout
        +float ema_decay
        +float loss_beta
        +bool adversarial_training
        +many_other_parameters...
    }
    
    FairseqDataclass <|-- D2vModalitiesConfig
    FairseqDataclass <|-- Data2VecMultiConfig
    Data2VecMultiConfig o-- D2vModalitiesConfig
```

Sources: [upstream/models/config.py:1-113]()

The emotion2vec configuration system is built on FairseqDataclass and consists of two main configuration classes:

1. **D2vModalitiesConfig**: Manages configurations for different modalities (currently focusing on audio)
2. **Data2VecMultiConfig**: The primary configuration class containing parameters for model architecture, training behavior, and optimization

## 2. Core Model Configuration

The main configuration options for the emotion2vec model are defined in the `Data2VecMultiConfig` class.

### 2.1. Model Architecture Parameters

The following parameters control the core model architecture:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `depth` | 8 | Number of transformer layers in the encoder |
| `num_heads` | 12 | Number of attention heads in each transformer layer |
| `embed_dim` | 768 | Dimension of embeddings and transformer layers |
| `mlp_ratio` | 4 | Ratio for determining MLP hidden dimension |
| `layer_norm_first` | False | Whether to apply layer normalization before attention/MLP |
| `average_top_k_layers` | 8 | Number of top layers to average for target generation |
| `norm_eps` | 1e-6 | Epsilon value for normalization layers |
| `norm_affine` | True | Whether to use affine parameters in normalization |

Sources: [upstream/models/config.py:26-40]()

### 2.2. Regularization Parameters

These parameters control techniques used to prevent overfitting:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `start_drop_path_rate` | 0 | Initial drop path rate at beginning of training |
| `end_drop_path_rate` | 0 | Final drop path rate at end of training |
| `encoder_dropout` | 0.1 | Dropout rate in the encoder |
| `post_mlp_drop` | 0.1 | Dropout rate after MLP layers |
| `attention_dropout` | 0.1 | Dropout rate in attention layers |
| `activation_dropout` | 0.0 | Dropout rate after activation functions |
| `dropout_input` | 0.0 | Dropout rate on input features |
| `layerdrop` | 0.0 | Probability of dropping entire layers during training |

Sources: [upstream/models/config.py:27-37]()

### 2.3. EMA (Exponential Moving Average) Parameters

EMA parameters control the teacher model's update behavior:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `ema_decay` | 0.999 | Initial EMA decay rate |
| `ema_end_decay` | 0.9999 | Final EMA decay rate after annealing |
| `ema_anneal_end_step` | max_update | When to finish annealing the EMA decay rate |
| `ema_same_dtype` | True | Whether to use same data type for EMA parameters |
| `ema_encoder_only` | True | Whether to apply EMA only to the encoder |
| `skip_ema` | True | Whether to skip EMA updates entirely |

Sources: [upstream/models/config.py:56-71]()

### 2.4. Loss Function Parameters

These parameters control how the model is trained:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `loss_beta` | 0 | Beta parameter for smooth L1 loss (0 means use L2 loss) |
| `loss_scale` | None | Scale factor for reconstruction loss |
| `cls_loss` | 0 | Weight for classification loss |
| `recon_loss` | 0 | Weight for reconstruction loss |
| `d2v_loss` | 0 | Weight for Data2Vec loss |
| `cls_type` | "single" | Type of utterance-level loss to use |
| `min_target_var` | 0.1 | Minimum target variance threshold |
| `min_pred_var` | 0.01 | Minimum prediction variance threshold |

Sources: [upstream/models/config.py:16-24](), [upstream/models/config.py:77-113]()

### 2.5. Adversarial Training Parameters

Adversarial training parameters for domain adaptation:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `adversarial_training` | False | Whether to use adversarial training between different corpora |
| `adversarial_hidden_dim` | 128 | Hidden dimension for adversarial training |
| `adversarial_weight` | 0.1 | Weight for the adversarial loss component |

Sources: [upstream/models/config.py:98-109]()

## 3. Configuration Flow in emotion2vec

### Configuration Parameter Flow

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        D2V["Data2VecMultiConfig
        Core model parameters"]
        YAML["YAML Files
        Downstream task parameters"]
    end
    
    subgraph "System Components"
        MODEL["emotion2vec Model
        Encoder with parameters:
        - depth
        - num_heads 
        - embed_dim"]
        
        FEATURE["Feature Extraction
        Controls:
        - EMA parameters
        - Loss parameters"]
        
        DOWNSTREAM["Downstream Tasks
        Controls:
        - Dataset parameters
        - Optimization
        - Learning rate"]
    end
    
    D2V --> MODEL
    D2V --> FEATURE
    YAML --> DOWNSTREAM
    
    MODEL --> FEATURE
    FEATURE --> DOWNSTREAM
```

Sources: [upstream/models/config.py:1-113](), [iemocap_downstream/config/default.yaml:1-23]()

## 4. Downstream Task Configuration

Downstream tasks like IEMOCAP use YAML configuration files for customization.

### 4.1. IEMOCAP Configuration Structure

```mermaid
graph TD
    subgraph "IEMOCAP Configuration"
        COMMON["common
        General settings"]
        DATASET["dataset
        Dataset settings"]
        OPTIM["optimization
        Training parameters"]
        LR["lr_scheduler
        Learning rate scheduling"]
        MDL["model
        Model architecture"]
    end
    
    COMMON --> SEED["seed: 42"]
    
    DATASET --> NAME["_name: IEMOCAP"]
    DATASET --> PATH["feat_path: /path/to/feat_path"]
    DATASET --> RATIO["test_ratio: 0.2"]
    DATASET --> BATCH["batch_size: 128"]
    DATASET --> FOLD["fold: 5"]
    DATASET --> EVAL["eval_is_test: False"]
    
    OPTIM --> EPOCH["epoch: 100"]
    OPTIM --> LR_VAL["lr: 5e-4"]
    OPTIM --> WD["weight_decay: 1e-5"]
    OPTIM --> LS["label_smooth: 0.0"]
    
    LR --> LR_NAME["_name: ??"]
    LR --> WARMUP["warmup_updates: ??"]
    
    MDL --> MDL_NAME["_name: BaseModel"]
```

Sources: [iemocap_downstream/config/default.yaml:1-23]()

### 4.2. IEMOCAP Configuration Parameters

#### Common Settings

| Parameter | Default | Description |
|-----------|---------|-------------|
| `seed` | 42 | Random seed for reproducibility |

#### Dataset Settings

| Parameter | Default | Description |
|-----------|---------|-------------|
| `_name` | IEMOCAP | Name of the dataset |
| `feat_path` | /path/to/feat_path | Path to the extracted features |
| `test_ratio` | 0.2 | Ratio of data to use for testing |
| `batch_size` | 128 | Batch size for training and evaluation |
| `fold` | 5 | Number of folds for cross-validation |
| `eval_is_test` | False | Whether to use evaluation set as test set |

#### Optimization Settings

| Parameter | Default | Description |
|-----------|---------|-------------|
| `epoch` | 100 | Number of training epochs |
| `lr` | 5e-4 | Learning rate |
| `weight_decay` | 1e-5 | Weight decay for regularization |
| `label_smooth` | 0.0 | Label smoothing factor |

#### Learning Rate Scheduler

| Parameter | Default | Description |
|-----------|---------|-------------|
| `_name` | (placeholder) | Name of the learning rate scheduler |
| `warmup_updates` | (placeholder) | Number of warmup steps |

#### Model Settings

| Parameter | Default | Description |
|-----------|---------|-------------|
| `_name` | BaseModel | Name of the model architecture |

Sources: [iemocap_downstream/config/default.yaml:1-23]()

## 5. Best Practices for Configuration

### Core Model Configuration

- The default `embed_dim` (768), `depth` (8), and `num_heads` (12) parameters define the standard emotion2vec model size
- Adjust regularization parameters (`encoder_dropout`, `attention_dropout`) based on available training data
- For feature extraction, the EMA parameters are particularly important as they control the teacher-student learning dynamic

### Downstream Task Configuration

- Always set the correct `feat_path` to point to your extracted emotion2vec features 
- Adjust `batch_size` based on available GPU memory
- Use the `seed` parameter to ensure reproducible results across runs
- Consider adjusting `lr` and `weight_decay` when fine-tuning for specific downstream tasks

Sources: [upstream/models/config.py:1-113](), [iemocap_downstream/config/default.yaml:1-23]()

---

# Page: Audio Processing

# Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upstream/models/modules.py](upstream/models/modules.py)
- [upstream/tasks/audio_pretraining.py](upstream/tasks/audio_pretraining.py)

</details>



## Purpose and Scope

This document describes how audio data is processed in the emotion2vec system, covering the data loading, preprocessing, feature extraction, and masking strategies employed. This focuses specifically on how raw audio data is handled before and during model training or inference.

For information about model architecture, see [Model Architecture](#1.1).
For information about feature extraction as an end-user feature, see [Feature Extraction](#2.1).

## Overview of Audio Processing Pipeline

The emotion2vec system employs a multi-stage audio processing pipeline to transform raw audio inputs into features that can be effectively utilized by the neural network models.

```mermaid
flowchart LR
    subgraph "Audio Processing Pipeline"
        direction LR
        A["Raw Audio Files"] --> B["Data Loading"]
        B --> C["Preprocessing"]
        C --> D["Feature Extraction"]
        D --> E["Masking (Training)"]
        E --> F["Model Processing"]
    end
```

Sources: [upstream/tasks/audio_pretraining.py:111-241]()

## Audio Data Loading

The system supports two primary methods for loading audio data:

1. **File-based loading**: Using `FileAudioDataset` for standard audio manifest files
2. **Binarized loading**: Using `BinarizedAudioDataset` for large-scale datasets

The data loading process is managed by the `Emotion2vecPretrainingTask` class, which configures and initializes the appropriate dataset class based on the task configuration.

```mermaid
classDiagram
    class Emotion2vecPretrainingTask {
        +load_dataset(split, task_cfg)
    }
    
    class FileAudioDataset {
        +manifest_path
        +sample_rate
        +normalize
        +pad
        +max_sample_size
        +min_sample_size
    }
    
    class BinarizedAudioDataset {
        +data_path
        +split
        +sample_rate
        +normalize
        +pad
        +max_sample_size
        +min_sample_size
    }
    
    class MultiCorpusDataset {
        +dataset_map
        +distribution
        +seed
        +sort_indices
    }
    
    Emotion2vecPretrainingTask --> FileAudioDataset: creates
    Emotion2vecPretrainingTask --> BinarizedAudioDataset: creates
    Emotion2vecPretrainingTask --> MultiCorpusDataset: creates for multiple corpora
```

### Multi-Corpus Support

For training on multiple datasets simultaneously, the system uses `MultiCorpusDataset`, which manages a collection of audio datasets with specified sampling weights:

1. Datasets are specified with corpus keys in the configuration
2. Each corpus can have a different sampling weight
3. Datasets can be combined for both training and evaluation

Sources: [upstream/tasks/audio_pretraining.py:159-211]()

## Audio Preprocessing

Before being passed to the model, audio data undergoes several preprocessing steps:

| Preprocessing Step | Configuration Parameter | Default | Description |
|--------------------|-------------------------|---------|-------------|
| Sample Rate Conversion | `sample_rate` | 16,000 Hz | Resamples audio to target frequency |
| Normalization | `normalize` | False | Normalizes to 0 mean, unit variance |
| Size Control | `max_sample_size` `min_sample_size` | None | Crops or filters samples based on length |
| Padding | `enable_padding` | False | Pads shorter samples to consistent length |
| Subsampling | `subsample` | 1 | Optionally subsamples the dataset |

These preprocessing steps ensure that the audio inputs are standardized for model training and inference, addressing common challenges like variable-length inputs and different recording conditions.

```mermaid
flowchart TD
    A["Raw Audio"] --> B["Resample to 16kHz"]
    B --> C{"Normalize?"}
    C -->|"Yes"| D["Mean=0, Variance=1"]
    C -->|"No"| E["Keep Original Scale"]
    D & E --> F{"Too Short?"}
    F -->|"Yes"| G{"enable_padding?"}
    G -->|"Yes"| H["Pad to min_sample_size"]
    G -->|"No"| I["Skip Sample"]
    F -->|"No"| J{"Too Long?"}
    J -->|"Yes"| K["Crop to max_sample_size"]
    J -->|"No"| L["Keep Original Length"]
    H & I & K & L --> M["Preprocessed Audio"]
```

Sources: [upstream/tasks/audio_pretraining.py:127-174]()

## Masking Strategy

For model pretraining, emotion2vec employs an audio masking strategy defined through the `AudioMaskingConfig` class. This approach is critical for self-supervised learning, as it creates the pretext task of predicting masked portions of the input.

### Key Masking Parameters

| Parameter | Description |
|-----------|-------------|
| `mask_prob` | Base probability of masking each frame |
| `mask_prob_adjust` | Adjustment factor for mask probability |
| `mask_length` | Length of each mask span in frames |
| `inverse_mask` | If true, inverts the mask (mask becomes input) |
| `mask_dropout` | Probability of dropping out mask spans |
| `expand_adjacent` | Whether to expand masks to adjacent frames |
| `non_overlapping` | Ensures mask spans don't overlap |

The masking configuration is controlled by model parameters and can be tuned for different pretraining scenarios.

```mermaid
flowchart LR
    A["Audio Features"] --> B["Apply mask_prob"]
    B --> C["Generate Mask Spans of mask_length"]
    C --> D{"inverse_mask?"}
    D -->|"Yes"| E["Invert Mask"]
    D -->|"No"| F["Keep Original Mask"]
    E & F --> G["Apply mask_dropout"]
    G --> H["Masked Features"]
```

Sources: [upstream/tasks/audio_pretraining.py:28-38]()

## Audio Processing in Model Architecture

After preprocessing and optional masking, the audio data is processed through various neural network components. The core audio processing modules include:

### Decoder Architecture

The `Decoder1d` class processes audio features through a series of 1D convolutional blocks and projection layers:

```mermaid
classDiagram
    class DecoderBase {
        +decoder_cfg
        +reset_parameters()
        +add_residual()
    }
    
    class Decoder1d {
        +blocks: nn.Sequential
        +proj: nn.Sequential or nn.Linear
        +forward(x, mask_info)
    }
    
    class D2vDecoderConfig {
        +decoder_dim: int
        +decoder_groups: int
        +decoder_kernel: int
        +decoder_layers: int
        +input_dropout: float
        +decoder_residual: bool
        +projection_layers: int
        +projection_ratio: float
    }
    
    DecoderBase <|-- Decoder1d
    Decoder1d --> D2vDecoderConfig: uses
```

The decoder processes audio features through the following steps:
1. Transpose the input features
2. Process through a series of convolutional blocks
   - Each block includes: Conv1d, SamePad, LayerNorm, and GELU activation
3. Add residual connections (if configured)
4. Project through linear layers
5. Return the processed features

Sources: [upstream/models/modules.py:100-181]()

### Attention Mechanisms

The `AltAttention` class implements the attention mechanism used for audio processing:

```mermaid
classDiagram
    class AltBlock {
        +norm1: LayerNorm
        +attn: AltAttention
        +norm2: LayerNorm
        +mlp: Mlp
        +forward(x, padding_mask, alibi_bias)
    }
    
    class AltAttention {
        +num_heads: int
        +scale: float
        +qkv: Linear
        +proj: Linear
        +cosine_attention: bool
        +forward(x, padding_mask, alibi_bias)
    }
    
    AltBlock --> AltAttention: contains
```

The attention mechanism supports both standard dot-product attention and cosine attention:
- Standard attention uses the scaled dot product of queries and keys
- Cosine attention uses normalized vectors with a learnable temperature parameter
- Both can incorporate alibi bias for improved attention across varying sequence lengths

The attention module produces contextualized representations of the audio features, capturing dependencies across time.

Sources: [upstream/models/modules.py:252-322]()

## Integration with Model Training

The audio processing components integrate with the overall emotion2vec training process through the `Emotion2vecPretrainingTask` class. This task manages:

1. Loading and preprocessing audio data
2. Configuring the masking strategy
3. Building and initializing the model
4. Managing the training process, including checkpointing

For large datasets, the task supports additional optimizations like binarized datasets and TPU-specific configurations.

Sources: [upstream/tasks/audio_pretraining.py:111-263]()

## Conclusion

The audio processing pipeline in emotion2vec provides a comprehensive framework for handling audio inputs for speech emotion recognition. From data loading to feature extraction and neural network processing, the system incorporates best practices for audio representation learning.

This pipeline is fundamental to the success of emotion2vec, as it transforms raw audio signals into rich representations that capture emotional content while being robust to variations in recording conditions, languages, and speaker characteristics.