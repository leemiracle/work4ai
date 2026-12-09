<!-- source: DeepWiki mcp.deepwiki.com · repo ddlBoJack/emotion2vec · page 3 Downstream Tasks · fetched 2026-12-09 -->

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

