<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/perch · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [chirp/train_tests/frontend_test.py](chirp/train_tests/frontend_test.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

Perch is a comprehensive bioacoustics research framework designed for analyzing, classifying, and understanding animal vocalizations, with a primary focus on bird species identification. This system provides end-to-end capabilities for processing raw audio data, training machine learning models, generating embeddings, and performing inference tasks across diverse bioacoustic applications.

This document provides a high-level overview of the Perch system architecture, core capabilities, and main components. For detailed installation and setup instructions, see [Getting Started](#2). For information about specific model architectures, see [Model Architectures](#9). For interactive workflow details, see [Interactive Workflows](#7).

## Core Capabilities

Perch offers four primary capabilities that work together to enable comprehensive bioacoustics research:

| Capability | Description | Key Components |
|------------|-------------|----------------|
| **Model Training** | Train classifiers on 10k+ bird species using taxonomic and soundscape data | `chirp.train.classifier`, `chirp.models.taxonomy_model` |
| **Agile Modeling** | Combine search and active learning to rapidly develop classifiers for novel concepts | `chirp.inference.classify`, Jupyter notebooks |
| **Embedding Generation** | Process large-scale audio datasets to generate searchable embeddings | `chirp.inference.embed_lib`, Apache Beam pipelines |
| **Call Density Estimation** | Statistically estimate the proportion of audio containing target species | `chirp.inference.call_density` |

**System Architecture Overview**

```mermaid
graph TB
    subgraph "Data Processing Layer"
        A[Raw Audio Files]
        B[pipeline.py<br/>Data Pipelines]
        C[audio_utils.py<br/>Audio Processing]
        D[frontend.py<br/>Signal Processing]
        A --> B
        A --> C
        C --> D
    end
    
    subgraph "Model Training Layer"
        E[classifier.py<br/>Training Loops]
        F[configs/<br/>Model Configurations]
        G[models/<br/>Neural Architectures]
        B --> E
        F --> E
        E --> G
    end
    
    subgraph "Inference Layer"
        H[embed_lib.py<br/>Embedding Generation]
        I[classify/<br/>Classification Systems]
        J[zoo/<br/>Pre-trained Models]
        G --> H
        H --> I
        J --> H
    end
    
    subgraph "Evaluation Layer"
        K[eval/<br/>Benchmarking]
        L[metrics.py<br/>Performance Analysis]
        I --> K
        G --> K
        K --> L
    end
    
    subgraph "User Interfaces"
        M[Jupyter Notebooks<br/>Interactive Analysis]
        N[main.py<br/>Command Line Tools]
        O[Dockerfiles<br/>Container Deployment]
    end
    
    H --> M
    I --> M
    E --> N
    K --> N
    N --> O
    M --> O
```

Sources: [README.md:1-136](), [pyproject.toml:1-52](), [chirp/train_tests/frontend_test.py:1-264]()

## Core Data Flow Architecture

The system processes audio through a standardized pipeline from diverse input sources to various inference applications:

**Data Processing Pipeline**

```mermaid
graph LR
    subgraph "Input Sources"
        A1[bird_taxonomy/<br/>Xeno-Canto Audio]
        A2[soundscapes/<br/>Environmental Audio]
        A3[Custom Audio Files]
    end
    
    subgraph "Processing Pipeline"
        B1[librosa_input<br/>Audio Loading]
        B2[frontend.py<br/>Feature Extraction]
        B3[pipeline.py<br/>Data Augmentation]
        B4[tf.train.Example<br/>TFRecord Generation]
    end
    
    subgraph "Model Training"
        C1[TaxonomyModel<br/>Classification]
        C2[HuBERTModel<br/>Self-Supervised]
        C3[SeparationModel<br/>Source Separation]
        C4[export_utils.py<br/>Model Export]
    end
    
    subgraph "Inference Applications"
        D1[embed_lib.EmbedFn<br/>Embedding Generation]
        D2[classify.search<br/>Similarity Search]
        D3[classify.inference<br/>Classification]
        D4[call_density.py<br/>Statistical Analysis]
    end
    
    A1 --> B1
    A2 --> B1
    A3 --> B1
    B1 --> B2
    B2 --> B3
    B3 --> B4
    B4 --> C1
    B4 --> C2
    B4 --> C3
    C1 --> C4
    C2 --> C4
    C3 --> C4
    C4 --> D1
    D1 --> D2
    D1 --> D3
    D1 --> D4
```

Sources: [README.md:19-26](), [pyproject.toml:8-31]()

## Model Architecture Ecosystem

Perch supports multiple model architectures with modular frontend processing and flexible output configurations:

**Frontend and Model Architecture Integration**

```mermaid
graph TD
    subgraph "Frontend Processing"
        F1[Raw Audio Input]
        F2[frontend.STFT<br/>Spectral Analysis]
        F3[frontend.MelSpectrogram<br/>Mel-scale Features]
        F4[frontend.LearnedFrontend<br/>Trainable Features]
        F5[frontend.PCEN<br/>Normalization]
        F1 --> F2
        F1 --> F3
        F1 --> F4
        F3 --> F5
    end
    
    subgraph "Core Models"
        M1[TaxonomyModel<br/>Multi-label Classification]
        M2[HuBERTModel<br/>Self-supervised Learning]
        M3[SeparationModel<br/>Source Separation]
        M4[EfficientNet<br/>Feature Extraction]
        M5[Conformer<br/>Attention + Convolution]
    end
    
    subgraph "Output Heads"
        O1[Species Classification<br/>10k+ bird species]
        O2[Taxonomic Hierarchy<br/>Genus/Family/Order]
        O3[Background Labels<br/>Non-bird sounds]
        O4[Embeddings<br/>Vector representations]
        O5[Separated Audio<br/>Source isolation]
    end
    
    F2 --> M1
    F3 --> M1
    F4 --> M3
    F5 --> M1
    
    M1 --> M4
    M1 --> M5
    M2 --> M5
    M3 --> M4
    
    M1 --> O1
    M1 --> O2
    M1 --> O3
    M1 --> O4
    M3 --> O5
```

Sources: [chirp/train_tests/frontend_test.py:46-78](), [README.md:21-22]()

## User Interfaces and Deployment

Perch provides multiple interfaces to accommodate different user needs and deployment scenarios:

| Interface Type | Primary Use Case | Key Components |
|----------------|------------------|----------------|
| **Jupyter Notebooks** | Interactive analysis and agile modeling | `embed_audio.ipynb`, `agile_modeling.ipynb`, `analysis.ipynb` |
| **Command Line Tools** | Batch processing and training | `chirp.main.py`, `chirp.projects.main` |
| **Docker Containers** | Reproducible deployment | `Dockerfile`, containerized environments |
| **Apache Beam** | Large-scale distributed processing | `embed_lib.py` beam pipelines |

**Deployment Architecture**

```mermaid
graph TB
    subgraph "Interactive Development"
        N1[embed_audio.ipynb<br/>Mass Audio Embedding]
        N2[agile_modeling.ipynb<br/>Search & Active Learning]
        N3[analysis.ipynb<br/>Call Density Analysis]
        N4[colab_utils.py<br/>Google Colab Integration]
    end
    
    subgraph "Production Deployment"
        P1[main.py<br/>CLI Interface]
        P2[Apache Beam<br/>Distributed Processing]
        P3[Docker Container<br/>Reproducible Environment]
        P4[TFLite Export<br/>Mobile/Edge Deployment]
    end
    
    subgraph "Model Serving"
        S1[Kaggle Models<br/>Pre-trained Weights]
        S2[TensorFlow SavedModel<br/>Inference Serving]
        S3[JAX Checkpoints<br/>Research Flexibility]
    end
    
    N1 --> P2
    N2 --> P1
    N3 --> P1
    P1 --> P3
    P2 --> P3
    P3 --> S2
    S3 --> S2
    S1 --> S2
    S2 --> P4
```

Sources: [README.md:33-40](), [README.md:119-136](), [Dockerfile:1-20]()

## Key System Components

The following core modules form the foundation of the Perch system:

- **Data Processing**: `chirp.data.pipeline` handles audio preprocessing and augmentation
- **Model Training**: `chirp.train.classifier` provides training loops for various architectures
- **Inference**: `chirp.inference.embed_lib` generates embeddings at scale using Apache Beam
- **Evaluation**: `chirp.eval` implements benchmarking protocols including the BIRB benchmark
- **Configuration**: `chirp.configs` manages experiment parameters and model presets
- **Export**: `chirp.export_utils` converts models between JAX, TensorFlow, and TFLite formats

For detailed coverage of data processing workflows, see [Data Processing and Datasets](#4). For model training procedures, see [Model Training](#5). For inference and embedding generation, see [Inference and Embeddings](#6).

Sources: [README.md:1-136](), [pyproject.toml:1-52]()

---

