<!-- source: DeepWiki mcp.deepwiki.com · repo unitaryai/detoxify · page 3 Getting Started · fetched 2026-11-28 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples.png](examples.png)
- [pyproject.toml](pyproject.toml)

</details>



This document provides a practical introduction to using Detoxify for toxicity classification. It covers the essential steps to install, configure, and begin using the library for detecting toxic content in text. This page focuses on the high-level workflow and core concepts, with detailed implementation guidance available in the specialized subpages.

For installation procedures and dependency management, see [Installation and Setup](#3.1). For comprehensive code examples and usage patterns, see [Basic Usage Examples](#3.2). For detailed information about model characteristics and selection criteria, see [Available Models](#3.3).

## Quick Start Overview

Detoxify provides a streamlined path from installation to production use through three primary access methods. The following diagram illustrates the typical user journey and the corresponding code entities involved:

**User Journey: From Installation to Prediction**

```mermaid
graph TD
    Install["pip install detoxify"] --> ImportChoice{"Choose Access Method"}
    
    ImportChoice -->|"Python Import"| PyImport["from detoxify import Detoxify"]
    ImportChoice -->|"PyTorch Hub"| HubLoad["torch.hub.load('unitaryai/detoxify', model_name)"]
    ImportChoice -->|"Command Line"| CLI["python run_prediction.py"]
    
    PyImport --> CreateModel["model = Detoxify('original')"]
    HubLoad --> HubModel["model = loaded_model"]
    CLI --> CLIArgs["--input text --model_name original"]
    
    CreateModel --> Predict["results = model.predict(text)"]
    HubModel --> Predict
    CLIArgs --> CLIPrediction["Command line output"]
    
    Predict --> Results["Dictionary with toxicity scores"]
    CLIPrediction --> Results
    
    style Install fill:#f9f9f9
    style Results fill:#f9f9f9
```

Sources: [README.md:82-109](), [README.md:199-217](), [README.md:229-245]()

## Access Methods and Code Entities

Detoxify supports three distinct access patterns, each mapping to specific code implementations. The system architecture ensures all methods converge on the same core prediction engine:

**Access Methods to Core Components**

```mermaid
graph TD
    subgraph "User Interfaces"
        PythonAPI["Python API Import"]
        TorchHub["torch.hub.load()"]
        CommandLine["run_prediction.py"]
    end
    
    subgraph "Core Implementation"
        DetoxifyClass["detoxify.Detoxify class"]
        HubPy["hubconf.py functions"]
        RunPredScript["run_prediction.py script"]
    end
    
    subgraph "Model Loading System"
        ModelLoader["Model loading logic"]
        Checkpoints["Pre-trained checkpoints"]
        DeviceManagement["Device placement (CPU/GPU)"]
    end
    
    subgraph "Prediction Engine"
        PredictMethod["Detoxify.predict() method"]
        TokenizerLogic["Text tokenization"]
        ModelInference["Forward pass inference"]
        ResultFormatting["Score dictionary output"]
    end
    
    PythonAPI --> DetoxifyClass
    TorchHub --> HubPy
    CommandLine --> RunPredScript
    
    DetoxifyClass --> ModelLoader
    HubPy --> ModelLoader
    RunPredScript --> DetoxifyClass
    
    ModelLoader --> Checkpoints
    ModelLoader --> DeviceManagement
    
    DetoxifyClass --> PredictMethod
    PredictMethod --> TokenizerLogic
    PredictMethod --> ModelInference
    PredictMethod --> ResultFormatting
    
    style DetoxifyClass fill:#f9f9f9
    style PredictMethod fill:#f9f9f9
```

Sources: [README.md:88-108](), [README.md:201-225]()

## Model Variants and Naming Convention

The library provides five pre-trained models, each accessible through consistent naming conventions across all access methods. The following table maps user-facing model names to their underlying implementations:

| Model Name | Transformer Base | Training Dataset | PyTorch Hub Name | Use Case |
|------------|------------------|------------------|------------------|----------|
| `'original'` | `bert-base-uncased` | Toxic Comment Classification | `'toxic_bert'` | General toxicity detection |
| `'unbiased'` | `roberta-base` | Unintended Bias Challenge | `'unbiased_toxic_roberta'` | Bias-aware classification |
| `'multilingual'` | `xlm-roberta-base` | Multilingual Challenge | `'multilingual_toxic_xlm_r'` | Multi-language support |
| `'original-small'` | `albert-base-v2` | Toxic Comment (lightweight) | Not available | Resource-constrained environments |
| `'unbiased-small'` | `albert-base-v2` | Unintended Bias (lightweight) | Not available | Lightweight bias-aware |

**Model Selection Workflow**

```mermaid
graph TD
    StartSelection["Select Detoxify Model"]
    
    StartSelection --> LanguageCheck{"Multi-language text?"}
    LanguageCheck -->|"Yes"| MultiModel["model = Detoxify('multilingual')"]
    LanguageCheck -->|"No"| BiasCheck{"Bias mitigation important?"}
    
    BiasCheck -->|"Yes"| ResourceCheck1{"Resource constraints?"}
    BiasCheck -->|"No"| ResourceCheck2{"Resource constraints?"}
    
    ResourceCheck1 -->|"Yes"| UnbiasedSmall["model = Detoxify('unbiased-small')"]
    ResourceCheck1 -->|"No"| UnbiasedFull["model = Detoxify('unbiased')"]
    
    ResourceCheck2 -->|"Yes"| OriginalSmall["model = Detoxify('original-small')"]
    ResourceCheck2 -->|"No"| OriginalFull["model = Detoxify('original')"]
    
    MultiModel --> PredictCall["results = model.predict(text)"]
    UnbiasedSmall --> PredictCall
    UnbiasedFull --> PredictCall
    OriginalSmall --> PredictCall
    OriginalFull --> PredictCall
    
    style StartSelection fill:#f9f9f9
    style PredictCall fill:#f9f9f9
```

Sources: [README.md:191-197](), [README.md:46-49](), [pyproject.toml:14-19]()

## Core Workflow Implementation

The prediction workflow follows a consistent pattern regardless of the access method chosen. Understanding this flow helps in troubleshooting and optimization:

**Internal Prediction Pipeline**

```mermaid
graph TD
    UserInput["User provides text input"]
    ModelInit["Detoxify model initialization"]
    
    UserInput --> InputValidation["Input validation and preprocessing"]
    ModelInit --> ModelLoading["Load pre-trained weights"]
    ModelLoading --> DeviceSetup["Configure device (CPU/CUDA)"]
    
    InputValidation --> Tokenization["Tokenize input text"]
    DeviceSetup --> ReadyForInference["Model ready for inference"]
    
    Tokenization --> BatchPreparation["Prepare input batch"]
    ReadyForInference --> ForwardPass["Model forward pass"]
    BatchPreparation --> ForwardPass
    
    ForwardPass --> Logits["Raw model logits"]
    Logits --> Sigmoid["Apply sigmoid activation"]
    Sigmoid --> ScoreDict["Format as score dictionary"]
    
    ScoreDict --> Output["Return prediction results"]
    
    style UserInput fill:#f9f9f9
    style Output fill:#f9f9f9
```

Sources: [README.md:88-108]()

## Installation Requirements and Dependencies

Detoxify has a minimal dependency footprint designed for easy integration into existing projects. The core dependencies support both inference and optional training capabilities:

**Core Dependencies:**
- `torch >=2`: PyTorch framework for model inference
- `transformers >= 3`: Hugging Face transformers for model architecture  
- `sentencepiece >= 0.1.94`: Text tokenization support

**Development Dependencies (optional):**
- `pytorch-lightning>2`: Training infrastructure
- `datasets >= 1.0.2`: Dataset handling for training
- `pandas >= 1.1.2`: Data manipulation utilities
- `scikit-learn >= 0.23.2`: Evaluation metrics

The library supports Python versions 3.9 through 3.12, ensuring compatibility with modern Python environments while maintaining stability.

Sources: [pyproject.toml:14-38]()

## Next Steps

To begin using Detoxify effectively:

1. **Installation**: Follow the detailed setup instructions in [Installation and Setup](#3.1)
2. **Basic Usage**: Explore practical examples and common patterns in [Basic Usage Examples](#3.2)  
3. **Model Selection**: Review model characteristics and performance metrics in [Available Models](#3.3)

For advanced use cases such as training custom models, see [Training System](#4). For command-line usage and automation, see [Command Line Interface](#5).

---

