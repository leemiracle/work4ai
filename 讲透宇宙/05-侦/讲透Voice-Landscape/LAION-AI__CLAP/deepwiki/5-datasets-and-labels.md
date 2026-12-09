<!-- source: DeepWiki mcp.deepwiki.com · repo LAION-AI/CLAP · page 5 Datasets and Labels · fetched 2026-12-09 -->

# Datasets and Labels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [class_labels/ESC50_class_labels_indices.json](class_labels/ESC50_class_labels_indices.json)
- [class_labels/FSD50k_class_labels_indices.json](class_labels/FSD50k_class_labels_indices.json)
- [class_labels/UrbanSound8K_class_labels_indices.json](class_labels/UrbanSound8K_class_labels_indices.json)
- [class_labels/VGGSound_class_labels_indices.json](class_labels/VGGSound_class_labels_indices.json)
- [class_labels/audioset_class_labels_indices.json](class_labels/audioset_class_labels_indices.json)
- [class_labels/audioset_fsd50k_class_labels_indices.json](class_labels/audioset_fsd50k_class_labels_indices.json)

</details>



This document provides an overview of the audio datasets supported by the CLAP system and their corresponding class label mappings. It covers how datasets are utilized within the system and how labels are structured for different audio classification tasks. For detailed information about specific audio datasets, see [Audio Datasets](#5.1). For in-depth coverage of how class labels are mapped across datasets, see [Label Mappings](#5.2).

## Overview of Datasets and Labels in CLAP

The CLAP (Contrastive Language-Audio Pretraining) system relies on labeled audio datasets for both training and evaluation purposes. These datasets provide the foundation for learning joint representations of audio and text through contrastive learning.

```mermaid
graph TD
    subgraph "Dataset Utilization"
        DS["Datasets"] --> TR["Training"]
        DS --> EV["Evaluation"]
        LM["Label Mappings"] --> ZS["Zero-shot Classification"]
        LM --> LP["Linear Probe Evaluation"]
        LM --> TR
    end
```

Sources: `class_labels/FSD50k_class_labels_indices.json`, `class_labels/ESC50_class_labels_indices.json`, `class_labels/UrbanSound8K_class_labels_indices.json`

## Supported Datasets

CLAP supports several widely used audio datasets, each with its own characteristics and focus areas:

| Dataset | Description | Classes | Format | Primary Use |
|---------|-------------|---------|--------|------------|
| AudioSet | Google's large-scale audio event dataset | 527 | Multi-label | Training & Evaluation |
| FSD50K | Freesound Dataset with ~50K audio clips | 200 | Multi-label | Training & Evaluation |
| ESC-50 | Environmental Sound Classification dataset | 50 | Single-label | Evaluation |
| UrbanSound8K | Urban sound classification dataset | 10 | Single-label | Evaluation |
| VGGSound | Large-scale audio-visual dataset | 309 | Single-label | Training & Evaluation |

Sources: `class_labels/audioset_class_labels_indices.json`, `class_labels/FSD50k_class_labels_indices.json`, `class_labels/ESC50_class_labels_indices.json`, `class_labels/UrbanSound8K_class_labels_indices.json`, `class_labels/VGGSound_class_labels_indices.json`

## Label Mapping System

Each dataset has a standardized JSON mapping file that associates class names with numerical indices. These mappings enable consistent reference to sound categories across different components of the system.

```mermaid
graph TD
    subgraph "Label Mapping System"
        JF["JSON Label Files"] --> CLS["Class Label System"]
        
        JF --> AS["audioset_class_labels_indices.json"]
        JF --> FSD["FSD50k_class_labels_indices.json"]
        JF --> ESC["ESC50_class_labels_indices.json"]
        JF --> URB["UrbanSound8K_class_labels_indices.json"]
        JF --> VGG["VGGSound_class_labels_indices.json"]
        
        CLS --> ZSC["get_classname_for_zeroshot"]
        CLS --> LBL["get_label_mapping"]
        
        ZSC --> EVL["eval_zeroshot_classification"]
        LBL --> LPR["eval_linear_probe"]
    end
```

Sources: `class_labels/audioset_class_labels_indices.json`, `class_labels/FSD50k_class_labels_indices.json`, `class_labels/ESC50_class_labels_indices.json`, `class_labels/UrbanSound8K_class_labels_indices.json`, `class_labels/VGGSound_class_labels_indices.json`

## Label Structure Examples

Each dataset's label mapping follows a consistent JSON structure that maps class names to numerical indices. Here are examples from different datasets:

### ESC-50 (Environmental Sound Classification)
```
{
  "dog": 0,
  "rooster": 1,
  "pig": 2,
  ...
  "hand_saw": 49
}
```

### UrbanSound8K
```
{
  "air conditioner": 0,
  "car horn": 1,
  "children playing": 2,
  ...
  "street music": 9
}
```

Sources: `class_labels/ESC50_class_labels_indices.json`, `class_labels/UrbanSound8K_class_labels_indices.json`

## Dataset Flow in the CLAP System

The following diagram illustrates how datasets and their labels are processed and utilized within the CLAP system:

```mermaid
graph TD
    subgraph "Dataset Processing Pipeline"
        DN["Dataset Names"] --> TP["get_tar_path_from_dataset_name"]
        TP --> WD["WebDataset Loading"]
        
        JM["JSON Label Mappings"] --> TXT["Text Processing"]
        JM --> ZSE["Zero-shot Evaluation"]
        
        WD --> AP["Audio Processing"]
        WD --> TXT
        
        AP --> FT["Feature Extraction"]
        TXT --> TK["Tokenization"]
        
        FT --> CL["CLAP Model"]
        TK --> CL
        
        CL --> EV["Evaluation System"]
        
        EV --> RT["eval_retrieval_main"]
        EV --> ZSE
        EV --> LP["eval_linear_probe"]
    end
```

Sources: `class_labels/FSD50k_class_labels_indices.json`, `class_labels/audioset_class_labels_indices.json`

## Zero-shot Classification with Labels

In zero-shot classification, the system uses the class names from label mappings to generate text embeddings that are compared with audio embeddings to predict the class without having seen examples during training.

```mermaid
graph LR
    subgraph "Zero-shot Classification Flow"
        LF["Label JSON Files"] --> CM["Class Names"]
        AU["Audio Input"] --> AE["Audio Encoder"]
        CM --> TE["Text Encoder"]
        
        AE --> EMB["Audio Embedding"]
        TE --> TMB["Text Embeddings for Classes"]
        
        EMB --> SIM["Similarity Calculation"]
        TMB --> SIM
        
        SIM --> PRD["Class Prediction"]
    end
```

Sources: `class_labels/audioset_fsd50k_class_labels_indices.json`, `class_labels/ESC50_class_labels_indices.json`

## Label Statistics

A comparison of the number of classes in each supported dataset:

| Dataset | Number of Classes | Class Example |
|---------|-------------------|---------------|
| AudioSet | 527 | "Speech", "Music", "Vehicle" |
| AudioSet + FSD50K | 535 | Additional classes like "Human voice", "Respiratory sounds" |
| FSD50K | 200 | "Whispering", "Gunshot", "Wind chime" |
| ESC-50 | 50 | "dog", "rain", "helicopter" |
| UrbanSound8K | 10 | "air conditioner", "car horn", "siren" |
| VGGSound | 309 | "people crowd", "playing mandolin", "airplane flyby" |

Sources: `class_labels/audioset_class_labels_indices.json`, `class_labels/audioset_fsd50k_class_labels_indices.json`, `class_labels/FSD50k_class_labels_indices.json`, `class_labels/ESC50_class_labels_indices.json`, `class_labels/UrbanSound8K_class_labels_indices.json`, `class_labels/VGGSound_class_labels_indices.json`

## Hierarchical Categories in AudioSet

AudioSet has a hierarchical ontology of sound events. For example:

- Animal
  - Domestic animals, pets
    - Dog
      - Bark
      - Yip
      - Howl
    - Cat
      - Purr
      - Meow

The label mappings preserve these relationships through their naming conventions, allowing the system to potentially leverage this hierarchical structure.

Sources: `class_labels/audioset_class_labels_indices.json`

## Dataset Integration with CLAP Training

During training, the CLAP system uses these datasets and their label mappings to create audio-text pairs for contrastive learning. The text descriptions are derived from the class names in the label mappings.

```mermaid
graph TD
    subgraph "Training Data Integration"
        DS["Dataset Selection"] --> LD["Data Loading"]
        LM["Label Mappings"] --> TX["Text Generation"]
        LD --> AP["Audio Processing"]
        TX --> TP["Text Processing"]
        
        AP --> BTH["Batch Creation"]
        TP --> BTH
        
        BTH --> CL["train_one_epoch"]
        CL --> CLM["CLAP Model"]
        CL --> LSF["Contrastive Loss"]
    end
```

Sources: `class_labels/FSD50k_class_labels_indices.json`, `class_labels/audioset_class_labels_indices.json`

This overview provides the foundation for understanding how datasets and labels function within the CLAP system. Detailed information about specific datasets and label mapping techniques can be found in the corresponding sub-pages.

---

