<!-- source: DeepWiki mcp.deepwiki.com · repo eric-mitchell/serac · page 1 Overview · fetched 2026-11-28 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level overview of the SERAC (Semi-Parametric Editing with a Retrieval-Augmented Counterfactual Model) repository, a research framework for evaluating and implementing model editing techniques. SERAC enables researchers to modify the behavior of large language models on specific inputs without retraining the entire model, using various algorithmic approaches including the novel SERAC method and several baseline techniques.

The framework supports comparative evaluation across multiple model editing algorithms, datasets, and model architectures. For detailed information about specific algorithms, see [Model Editing Algorithms](#4). For guidance on running experiments, see [Running Experiments](#6.3).

## System Architecture

The SERAC framework follows a modular, configuration-driven architecture that separates algorithmic implementations, model configurations, and experimental settings.

### High-Level System Components

```mermaid
graph TB
    subgraph "Entry Point"
        RunModule["run.py module"]
        HydraConfig["Hydra Configuration System"]
    end
    
    subgraph "Algorithm Layer" 
        EditableModel["EditableModel base class"]
        REPAlg["REP (SERAC)"]
        GTNAlg["GTN (MEND)"] 
        ENNAlg["ENN"]
        FTAlg["FT (Fine-tuning)"]
        LUAlg["LU (Lookup Cache)"]
    end
    
    subgraph "Model Management"
        ModelLoader["get_model() function"]
        BertModel["BertClassifier"] 
        T5Model["T5 models"]
        BlenderModel["BlenderBot models"]
    end
    
    subgraph "Data Processing"
        NQDataset["NQDataset"]
        SentDataset["SentimentDataset"] 
        ZSREDataset["Seq2SeqAugmentedKILT"]
        VitCDataset["VitC"]
    end
    
    subgraph "Configuration Files"
        AlgConfigs["alg/*.yaml files"]
        ModelConfigs["model/*.yaml files"] 
        ExpConfigs["experiment/*.yaml files"]
    end
    
    RunModule --> HydraConfig
    HydraConfig --> AlgConfigs
    HydraConfig --> ModelConfigs
    HydraConfig --> ExpConfigs
    
    AlgConfigs --> EditableModel
    EditableModel --> REPAlg
    EditableModel --> GTNAlg
    EditableModel --> ENNAlg
    EditableModel --> FTAlg
    EditableModel --> LUAlg
    
    ModelConfigs --> ModelLoader
    ModelLoader --> BertModel
    ModelLoader --> T5Model
    ModelLoader --> BlenderModel
    
    ExpConfigs --> NQDataset
    ExpConfigs --> SentDataset
    ExpConfigs --> ZSREDataset
    ExpConfigs --> VitCDataset
```

**Sources:** [README.md:28-42](), [run.py]() (inferred from command structure), configuration files in `alg/`, `model/`, and `experiment/` directories

### Algorithm Implementation Architecture  

```mermaid
graph TB
    subgraph "EditableModel Interface"
        BaseClass["EditableModel"]
        EditMethod["edit(batch) method"]
        GenerateMethod["generate(...) method"]
    end
    
    subgraph "SERAC Implementation"
        REPClass["REP class"]
        ClassifierModel["classifier model"] 
        ReplacementModel["replacement model"]
        Cache["edit_cache storage"]
    end
    
    subgraph "Baseline Implementations"
        GTNClass["GTN class"]
        ENNClass["ENN class"] 
        FTClass["FT class"]
        LUClass["LU class"]
        GradientHooks["gradient hooks"]
        HigherLib["higher library"]
    end
    
    subgraph "Supporting Infrastructure"
        LossFunctions["loss functions"]
        MetricFunctions["metric functions"]
        NeuralNets["neural network modules"]
        BatchSampler["EditBatchSampler"]
    end
    
    BaseClass --> EditMethod
    BaseClass --> GenerateMethod
    
    BaseClass <|-- REPClass
    BaseClass <|-- GTNClass
    BaseClass <|-- ENNClass
    BaseClass <|-- FTClass
    BaseClass <|-- LUClass
    
    REPClass --> ClassifierModel
    REPClass --> ReplacementModel
    REPClass --> Cache
    
    GTNClass --> GradientHooks
    ENNClass --> HigherLib
    
    REPClass --> LossFunctions
    GTNClass --> MetricFunctions
    ENNClass --> NeuralNets
    FTClass --> BatchSampler
```

**Sources:** [editable_model.py]() (base class), [rep.py]() (SERAC), [gtn.py]() (GTN), [enn.py]() (ENN), [ft.py]() (FT), [lu.py]() (LU)

## Core Model Editing Algorithms

The framework implements five distinct model editing approaches, each with different trade-offs between edit quality, computational efficiency, and locality preservation:

| Algorithm | Code Class | Description | Key Features |
|-----------|------------|-------------|--------------|
| **SERAC (REP)** | `REP` | Semi-parametric approach with retrieval-augmented counterfactual model | Classifier-based relevance detection, replacement model, cached edits |
| **GTN (MEND)** | `GTN` | Gradient Transform Networks | Transforms gradients using captured activations |
| **ENN** | `ENN` | Editable Neural Networks | Meta-learning with inner-loop optimization |
| **Fine-tuning** | `FT` | Direct parameter updates | Low-rank approximations, locality preservation |
| **Lookup Cache** | `LU` | Cache-based baseline | Direct output modification, no training required |

**Sources:** [README.md:32-37](), algorithm implementation files in respective directories

## Data Processing Pipeline

The framework supports three primary experimental domains, each with specialized dataset classes:

```mermaid
graph LR
    subgraph "Question Answering"
        ZSREExp["zsre experiment"]
        ZSREData["Seq2SeqAugmentedKILT"]
        T5Large["t5large model"]
    end
    
    subgraph "Fact Checking" 
        FNLIExp["fnli experiment"]
        VitCData["VitC dataset"]
        BertBase["bert-base model"]
    end
    
    subgraph "Sentiment Editing"
        SentExp["sent experiment"] 
        SentData["SentimentDataset"]
        BlenderSmall["blender-small model"]
    end
    
    subgraph "Batch Generation"
        EditInner["edit_inner batches"]
        EditOuter["edit_outer batches"] 
        LocBatches["loc batches"]
        BatchSampler["EditBatchSampler"]
    end
    
    ZSREExp --> ZSREData
    ZSREData --> T5Large
    
    FNLIExp --> VitCData  
    VitCData --> BertBase
    
    SentExp --> SentData
    SentData --> BlenderSmall
    
    ZSREData --> BatchSampler
    VitCData --> BatchSampler
    SentData --> BatchSampler
    
    BatchSampler --> EditInner
    BatchSampler --> EditOuter
    BatchSampler --> LocBatches
```

**Sources:** [README.md:39-42](), dataset classes in data processing modules

## Configuration and Execution

The framework uses Hydra for configuration management, enabling flexible experiment composition through YAML configuration files. The main entry point accepts three key parameters:

- **Algorithm** (`+alg=`): Specifies which editing algorithm to use (`rep`, `gtn`, `enn`, `ft`, `lu`)  
- **Experiment** (`+experiment=`): Defines the task and dataset (`zsre`, `fnli`, `sent`)
- **Model** (`+model=`): Sets the base model architecture (`t5large`, `bert-base`, `blender-small`)

**Execution Pattern:**
```bash
python -m run +alg=rep +experiment=zsre +model=t5large
```

**Sources:** [README.md:28-30](), [README.md:32-42]()

## Framework Capabilities

SERAC provides researchers with:

1. **Comparative Algorithm Evaluation**: Standardized interface for comparing different model editing approaches
2. **Multi-Domain Support**: Evaluation across question answering, fact-checking, and sentiment modification tasks  
3. **Flexible Model Integration**: Support for transformer architectures including T5, BERT, and BlenderBot
4. **Comprehensive Metrics**: Built-in evaluation of edit success, locality preservation, and fluency retention
5. **Reproducible Experiments**: Configuration-driven setup with documented hyperparameters

The framework is designed for research use and implements the methodology described in the ICML 2022 paper "Memory-Based Model Editing at Scale".

**Sources:** [README.md:1-5](), [README.md:44-53](), system architecture as inferred from codebase structure

---

