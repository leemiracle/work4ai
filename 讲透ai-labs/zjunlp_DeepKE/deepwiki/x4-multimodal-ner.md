<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/DeepKE · extra page Multimodal NER · fetched 2026-11-19 -->

# Multimodal NER

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/ner/multimodal/README.md](example/ner/multimodal/README.md)
- [example/ner/multimodal/README_CN.md](example/ner/multimodal/README_CN.md)
- [example/ner/multimodal/conf/config.yaml](example/ner/multimodal/conf/config.yaml)
- [example/ner/multimodal/conf/hydra/output/custom.yaml](example/ner/multimodal/conf/hydra/output/custom.yaml)
- [example/ner/multimodal/conf/predict.yaml](example/ner/multimodal/conf/predict.yaml)
- [example/ner/multimodal/conf/train.yaml](example/ner/multimodal/conf/train.yaml)
- [example/ner/multimodal/mner_model.png](example/ner/multimodal/mner_model.png)
- [example/ner/multimodal/predict.py](example/ner/multimodal/predict.py)
- [example/ner/multimodal/run.py](example/ner/multimodal/run.py)
- [example/re/multimodal/README.md](example/re/multimodal/README.md)
- [example/re/multimodal/README_CN.md](example/re/multimodal/README_CN.md)
- [example/re/multimodal/mre_model.png](example/re/multimodal/mre_model.png)
- [src/deepke/name_entity_re/multimodal/modules/dataset.py](src/deepke/name_entity_re/multimodal/modules/dataset.py)
- [src/deepke/name_entity_re/multimodal/modules/train.py](src/deepke/name_entity_re/multimodal/modules/train.py)

</details>



This document describes DeepKE's Multimodal Named Entity Recognition (NER) module, which integrates both textual and visual information to identify and classify named entities. This module is part of the broader NER capabilities in DeepKE. For standard text-only NER, see [Standard NER](#5.1.1); for few-shot learning approaches to NER, see [Few-Shot NER](#5.1.2).

## 1. Overview

Multimodal NER extends traditional text-based NER by incorporating visual information from images associated with text, improving entity recognition accuracy by leveraging visual context. This approach is particularly effective for social media content where text and images often complement each other.

DeepKE implements this capability using the IFAformer model, which combines text encoding via BERT with image encoding via Vision Transformer (ViT) using an implicit feature alignment mechanism rather than explicit cross-modal alignment structures.

```mermaid
graph TD
    subgraph "Multimodal NER Overview"
        Text["Text Input"] --> Processor["MMPNERProcessor"]
        Images["Image Input"] --> Processor
        
        Processor --> Dataset["MMPNERDataset"]
        Dataset --> Model["IFANERCRFModel"]
        
        Model --> Results["NER Results<br>(B-PER, I-PER, B-LOC, etc.)"]
    end
```

Sources: [example/ner/multimodal/README.md:1-171](). [example/ner/multimodal/run.py:1-107]()

## 2. System Architecture

DeepKE's Multimodal NER system follows a pipeline architecture that processes text and images through several stages:

```mermaid
graph TD
    subgraph "Input Data"
        Text["Text Input<br>(ConLL format)"]
        MainImg["Original Images"]
        AuxImg["Auxiliary Images<br>(Visual Grounding)"]
        RCNNImg["RCNN-Detected Objects"]
    end

    subgraph "Data Processing"
        MMPNERProc["MMPNERProcessor"]
        BERTTok["BERT Tokenizer"]
        CLIPProc["CLIP Processor"]
        AuxProc["Auxiliary Processor"]
        RCNNProc["RCNN Processor"]
    end

    subgraph "Dataset Management"
        MMPNERData["MMPNERDataset"]
        DataLoader["DataLoader"]
    end

    subgraph "Model Components"
        IFAModel["IFANERCRFModel"]
        TextEnc["Text Encoder<br>(BERT)"]
        VisEnc["Vision Encoder<br>(ViT)"]
        IFA["Implicit Feature Alignment"]
        CRF["Conditional Random Field"]
    end

    subgraph "Training & Inference"
        Trainer["Trainer"]
        Metrics["Evaluation<br>(Precision, Recall, F1)"]
    end

    Text --> MMPNERProc
    MainImg --> MMPNERProc
    AuxImg --> MMPNERProc
    RCNNImg --> MMPNERProc
    
    MMPNERProc --> MMPNERData
    BERTTok --> MMPNERProc
    CLIPProc --> MMPNERProc
    AuxProc --> MMPNERProc
    RCNNProc --> MMPNERProc
    
    MMPNERData --> DataLoader
    DataLoader --> Trainer
    
    Trainer --> IFAModel
    
    IFAModel --> TextEnc
    IFAModel --> VisEnc
    TextEnc --> IFA
    VisEnc --> IFA
    IFA --> CRF
    
    Trainer --> Metrics
```

Sources: [example/ner/multimodal/run.py:1-107](), [src/deepke/name_entity_re/multimodal/modules/dataset.py:1-151]()

### 2.1 Key Components

1. **MMPNERProcessor**: Handles the preprocessing of multimodal data, including text tokenization and image processing.
   
2. **MMPNERDataset**: Manages the dataset of text and associated images, creating batches for model training and inference.

3. **IFANERCRFModel**: The neural network model that combines text and image features for entity recognition, including:
   - Text Encoder (BERT)
   - Vision Encoder (ViT)
   - Implicit Feature Alignment (IFA)
   - Conditional Random Field (CRF) layer for sequence labeling

4. **Trainer**: Orchestrates model training, evaluation, and prediction processes.

Sources: [example/ner/multimodal/run.py:90-101](), [src/deepke/name_entity_re/multimodal/modules/dataset.py:11-54](), [src/deepke/name_entity_re/multimodal/modules/dataset.py:57-151]()

## 3. Data Processing

The Multimodal NER system processes two primary types of data:

### 3.1 Text Data

- Uses ConLL format for text data (each token on a separate line with its label)
- Processes tokens through BERT tokenizer
- Maps entity labels to the BIO tagging scheme (B-PER, I-PER, B-LOC, I-LOC, etc.)
- LABEL_LIST includes entities such as PER (person), ORG (organization), LOC (location), and MISC (miscellaneous)

### 3.2 Image Data

The system utilizes three types of visual data:

1. **Original Images**: Complete images associated with texts
2. **Visual Grounding Objects**: Objects detected through visual grounding techniques
3. **RCNN-Detected Objects**: Objects detected using Faster R-CNN

```mermaid
graph TD
    subgraph "Image Processing Pipeline"
        OrigImg["Original Images"] --> CLIPProc["CLIP Processor<br>(Main Image)"]
        OrigImg --> VG["Visual Grounding<br>Detection"]
        OrigImg --> RCNN["RCNN<br>Detection"]
        
        VG --> AuxImages["Auxiliary Images"]
        RCNN --> RCNNImages["RCNN Object Images"]
        
        AuxImages --> AuxProc["Auxiliary Processor<br>(aux_size=128)"]
        RCNNImages --> RCNNProc["RCNN Processor<br>(rcnn_size=64)"]
        
        CLIPProc --> ImageFeatures["Main Image Features"]
        AuxProc --> AuxFeatures["Auxiliary Object Features"]
        RCNNProc --> RCNNFeatures["RCNN Object Features"]
        
        ImageFeatures --> ViT["Vision Transformer"]
        AuxFeatures --> ViT
        RCNNFeatures --> ViT
    end
```

Sources: [src/deepke/name_entity_re/multimodal/modules/dataset.py:57-151](), [example/ner/multimodal/run.py:23-56]()

## 4. The IFAformer Model

IFAformer (AAAI SA'23) is a dual Multimodal Transformer model with implicit feature alignment that leverages both text and image data for NER tasks.

### 4.1 Architecture

The model architecture has several key components:

```mermaid
graph TB
    subgraph "IFAformer Architecture"
        Input["Input (Text + Images)"]
        
        subgraph "Text Branch"
            BERT["BERT Encoder"]
            TextEmb["Text Embeddings"]
        end
        
        subgraph "Vision Branch"
            ViT["Vision Transformer"]
            ImgEmb["Image Embeddings"]
            AuxEmb["Auxiliary Object Embeddings"]
            RCNNEmb["RCNN Object Embeddings"]
        end
        
        subgraph "Fusion & Classification"
            IFA["Implicit Feature Alignment"]
            FC["Fully Connected Layer"]
            CRF["Conditional Random Field"]
        end
        
        Input --> BERT
        Input --> ViT
        
        BERT --> TextEmb
        ViT --> ImgEmb
        ViT --> AuxEmb
        ViT --> RCNNEmb
        
        TextEmb --> IFA
        ImgEmb --> IFA
        AuxEmb --> IFA
        RCNNEmb --> IFA
        
        IFA --> FC
        FC --> CRF
        CRF --> Output["NER Tags"]
    end
```

Sources: [example/ner/multimodal/README.md:9-13](), [example/ner/multimodal/run.py:99]()

### 4.2 Key Features

1. **Implicit Feature Alignment**: Unlike other multimodal models that use explicit alignment structures, IFAformer aligns textual and visual features implicitly through the Transformer architecture.

2. **Visual Processing**:
   - Main image is processed through CLIP's Vision Transformer
   - Auxiliary objects from visual grounding enhance local visual information
   - RCNN-detected objects provide additional object-level features

3. **CRF Layer**: Used for sequence labeling, improving entity boundary detection by modeling label dependencies.

Sources: [example/ner/multimodal/README.md:9-76]()

## 5. Training and Evaluation

### 5.1 Training Process

The training process is orchestrated by the `Trainer` class, which:

1. Loads and processes the training data
2. Initializes the IFAformer model
3. Trains the model with different learning rates for text encoder, vision encoder, and CRF layers
4. Evaluates model performance on the development set
5. Saves the best model based on F1 score

```mermaid
sequenceDiagram
    participant User
    participant Runner as run.py
    participant Processor as MMPNERProcessor
    participant Dataset as MMPNERDataset
    participant Model as IFANERCRFModel
    participant Trainer
    
    User->>Runner: Execute training
    Runner->>Processor: Initialize with config
    Runner->>Dataset: Create train/dev/test datasets
    Runner->>Model: Initialize model
    Runner->>Trainer: Initialize with data & model
    
    Trainer->>Trainer: Set learning rates<br>(Text: lr, Vision: 3e-5, CRF: 5e-2)
    Trainer->>Model: Train for num_epochs
    loop Each epoch
        Model-->>Trainer: Forward pass & loss
        Trainer->>Model: Backward pass & optimization
        Trainer->>Trainer: Evaluate on dev set
        Trainer->>Trainer: Save if best F1 score
    end
    Trainer-->>User: Report final metrics
```

Sources: [example/ner/multimodal/run.py:68-106](), [src/deepke/name_entity_re/multimodal/modules/train.py:8-334]()

### 5.2 Evaluation Metrics

The model performance is measured using standard NER evaluation metrics:

- **Precision**: Accuracy of identified entities
- **Recall**: Coverage of actual entities
- **F1 Score**: Harmonic mean of precision and recall

The system uses the `classification_report` from the `seqeval` library to calculate these metrics.

Sources: [src/deepke/name_entity_re/multimodal/modules/train.py:113-179](), [example/ner/multimodal/README.md:16-77]()

### 5.3 Performance

IFAformer demonstrates significant improvements over text-only and other multimodal approaches:

| Approach | Model | Precision | Recall | F1 |
|----------|-------|-----------|--------|-------|
| Text only | CNN-BiLSTM-CRF | 80.00 | 78.76 | 79.37 |
| Text only | BERT-CRF | 83.32 | 83.57 | 83.44 |
| Text only | MTB | 83.88 | 83.22 | 83.55 |
| Text+Image | AdapCoAtt-BERT-CRF | 85.13 | 83.20 | 84.10 |
| Text+Image | VisualBERT_base | 84.06 | 85.39 | 84.72 |
| Text+Image | ViLBERT_base | 84.62 | 85.47 | 85.04 |
| Text+Image | UMT | 85.28 | 85.34 | 85.31 |
| Text+Image | **IFAformer** | **86.88** | **87.91** | **87.39** |

Sources: [example/ner/multimodal/README.md:16-77]()

## 6. Usage Guide

### 6.1 Installation and Setup

```
git clone https://github.com/zjunlp/DeepKE.git
cd DeepKE/example/ner/multimodal
pip install -r requirements.txt
```

Note: While the general DeepKE requires `transformers==3.4.0`, the multimodal NER component requires `transformers==4.11.3` or higher to load the CLIP model.

Sources: [example/ner/multimodal/README.md:93-102]()

### 6.2 Dataset Preparation

DeepKE's Multimodal NER uses the Twitter2015 and Twitter2017 datasets, which can be downloaded with:

```
wget 120.27.214.45/Data/ner/multimodal/data.tar.gz
tar -xzvf data.tar.gz
```

The dataset structure includes:
- `twitter15_detect`: RCNN-detected objects
- `twitter2015_aux_images`: Visual grounding objects
- `twitter2015_images`: Original images
- `train.txt`, `valid.txt`, `test.txt`: Text data in ConLL format

Sources: [example/ner/multimodal/README.md:105-118]()

### 6.3 Training

Training can be started with:

```
python run.py
```

The configuration is controlled by YAML files in the `conf` directory, including:
- `config.yaml`: Main configuration
- `train.yaml`: Training-specific parameters
- `predict.yaml`: Prediction parameters

Key configuration parameters include:
- `bert_name`: BERT model name
- `vit_name`: Vision Transformer model path
- `num_epochs`: Number of training epochs
- `batch_size`: Batch size
- `lr`: Learning rate
- `save_path`: Path to save the trained model

Sources: [example/ner/multimodal/README.md:125-139](), [example/ner/multimodal/conf/config.yaml:1-14](), [example/ner/multimodal/conf/train.yaml:1-22]()

### 6.4 Prediction

To make predictions with a trained model:

```
python predict.py
```

DeepKE also provides pre-trained models on Twitter2017 for direct use.

Sources: [example/ner/multimodal/README.md:140-145]()

## 7. Summary

The Multimodal NER module in DeepKE leverages the IFAformer architecture to integrate text and image information for enhanced named entity recognition. By using implicit feature alignment between BERT-based text encoding and ViT-based image encoding, it achieves state-of-the-art performance on benchmark datasets. The system's comprehensive approach to visual information processing—handling both original images and detected objects—makes it particularly effective for social media content analysis.

Sources: [example/ner/multimodal/README.md:9-13](), [example/ner/multimodal/README.md:16-77]()

---

