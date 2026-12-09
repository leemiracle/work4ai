<!-- source: DeepWiki mcp.deepwiki.com · repo ddlBoJack/emotion2vec · page 1 Overview · fetched 2026-12-09 -->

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

