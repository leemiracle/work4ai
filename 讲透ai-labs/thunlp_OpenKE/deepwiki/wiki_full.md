# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



OpenKE is an open-source Knowledge Embedding toolkit designed for knowledge representation learning (KRL). It provides an efficient implementation framework for embedding knowledge graphs into continuous vector spaces, enabling various downstream applications such as question answering, information retrieval, and knowledge completion.

This page introduces the OpenKE toolkit, its purpose, architecture, and the fundamental concepts of knowledge graph embedding. For installation instructions, see [Installation and Setup](#1.2).

## Purpose and Scope

OpenKE aims to:

1. Provide an efficient and flexible framework for knowledge graph embedding
2. Support multiple state-of-the-art embedding models
3. Offer both PyTorch and C++ implementations for different performance needs
4. Enable researchers and developers to easily train, evaluate, and use knowledge graph embeddings

As a sub-project of OpenSKL, OpenKE focuses specifically on representing structured knowledge in large-scale knowledge graphs as embeddings, with TransR and PTransE as key features to handle complex relations and relational paths.

Sources: [README.md:3-4](). [README.md:7-8](), [README.md:139-141]()

## What are Knowledge Graphs and Embeddings?

### Knowledge Graphs

Knowledge graphs represent information as a network of entities (nodes) and relationships (edges). These structured representations contain facts in the form of triples:

```
(head entity, relation, tail entity)
```

For example: (Barack Obama, wasBornIn, Hawaii)

### Knowledge Graph Embeddings

Knowledge graph embedding refers to the process of projecting entities and relations from a knowledge graph into continuous vector spaces while preserving the structural information of the graph. These vector representations (embeddings) capture semantic meanings and relationships between entities, allowing machines to understand and reason with knowledge.

The primary goal of knowledge graph embedding is to enable computational operations on knowledge, facilitating tasks such as:

- Link prediction (predicting missing relationships)
- Entity classification
- Knowledge graph completion
- Integration with natural language processing systems

**Knowledge Graph Embedding Process**

```mermaid
flowchart LR
    subgraph "Knowledge Graph" 
        KG["(head, relation, tail) triples"]
    end
    
    subgraph "Embedding Models"
        EM1["TransE/TransR/RotatE/etc."]
    end
    
    subgraph "Vector Space"
        VS["Entity and Relation Vectors"]
    end
    
    KG --> EM1
    EM1 --> VS
```

Sources: [README.md:3-4](), [README.md:21-30]()

## OpenKE Architecture

OpenKE implements an efficient framework for knowledge embedding with dual implementations - one based on PyTorch and another using C++ for performance-critical operations.

```mermaid
graph TD
    subgraph "OpenKE Framework"
        Models["Model Implementations"]
        DataLoader["Data Loading System"]
        Training["Training System"]
        Evaluation["Evaluation System"]
    end
    
    subgraph "Backends"
        PyTorch["PyTorch Backend"]
        CPP["C++ Backend"]
    end
    
    subgraph "Knowledge Graph Data"
        EntityData["entity2id.txt"]
        RelationData["relation2id.txt"]
        TrainData["train2id.txt"]
        TestData["test2id.txt"]
        ValidData["valid2id.txt"]
        TypeConstraint["type_constrain.txt"]
    end
    
    Knowledge["Knowledge Graph"] --> KnowledgeTriples["Triples (head, relation, tail)"]
    KnowledgeTriples --> Knowledge["Knowledge Graph"]
    
    Knowledge --> Knowledge["Knowledge Graph"]
    
    Knowledge --> Knowledge["Knowledge Graph"]
    
    KnowledgeTriples --> Knowledge["Knowledge Graph"]
    
    KnowledgeTriples --> Knowledge["Knowledge Graph"]
    
    Knowledge --> KnowledgeTriples["Triples (head, relation, tail)"]
    
    KnowledgeTriples --> EntityData
    KnowledgeTriples --> RelationData
    KnowledgeTriples --> TrainData
    KnowledgeTriples --> TestData
    KnowledgeTriples --> ValidData
    
    EntityData --> DataLoader
    RelationData --> DataLoader
    TrainData --> DataLoader
    TestData --> DataLoader
    ValidData --> DataLoader
    TypeConstraint --> DataLoader
    
    DataLoader --> Training
    DataLoader --> Evaluation
    
    Models --> Training
    Training --> Models
    
    Models --> Evaluation
    
    PyTorch --- Models
    PyTorch --- Training
    PyTorch --- Evaluation
    
    CPP --- DataLoader
```

Sources: [README.md:7-8](), [README.md:100-117]()

## Supported Models

OpenKE implements a wide range of knowledge graph embedding models categorized into different families:

```mermaid
graph TD
    subgraph "OpenKE Models"
        subgraph "Translation-based Models"
            TransE["TransE"]
            TransH["TransH"]
            TransR["TransR"]
            TransD["TransD"]
            TranSparse["TranSparse"]
            PTransE["PTransE"]
        end
        
        subgraph "Bilinear Models"
            RESCAL["RESCAL"]
            DistMult["DistMult"]
            SimplE["SimplE"]
            Analogy["Analogy"]
        end
        
        subgraph "Complex Space Models"
            ComplEx["ComplEx"]
            RotatE["RotatE"]
            HolE["HolE"]
        end
    end
```

Sources: [README.md:21-43]()

## Evaluation Capabilities

OpenKE provides comprehensive evaluation for knowledge graph embedding models through link prediction tasks:

- **Metrics**: Hits@10, Hits@3, Hits@1, Mean Rank (MR), Mean Reciprocal Rank (MRR)
- **Settings**: Raw and Filtered evaluations
- **Type Constraint**: Efficient evaluation by limiting corruption to entities with compatible types

```mermaid
flowchart TD
    subgraph "Evaluation Process"
        Input["Test Triple (h, r, t)"]
        CorruptHead["Replace head with all entities"]
        CorruptTail["Replace tail with all entities"]
        RankHead["Rank all corrupted head triples"]
        RankTail["Rank all corrupted tail triples"]
        Filter["Remove existing triples (filtered setting)"]
        Metrics["Calculate metrics: Hits@1/3/10, MR, MRR"]
    end
    
    Input --> CorruptHead
    Input --> CorruptTail
    CorruptHead --> RankHead
    CorruptTail --> RankTail
    RankHead --> Filter
    RankTail --> Filter
    Filter --> Metrics
```

Sources: [README.md:48-58]()

## Implementations and Variants

OpenKE contains multiple implementations:

1. **OpenKE-PyTorch**: Primary implementation based on PyTorch
2. **OpenKE-Tensorflow1.0**: Implementation using TensorFlow
3. **TensorFlow-TransX**: Lightweight implementation including TransE, TransH, TransR, and TransD
4. **Fast-TransX**: Efficient C++ implementation for TransE and extended models

```mermaid
graph LR
    subgraph "OpenKE Ecosystem"
        PyTorch["OpenKE-PyTorch<br>Main implementation"]
        TF["OpenKE-Tensorflow1.0<br>TensorFlow implementation"]
        TF_TransX["TensorFlow-TransX<br>Lightweight version"]
        Fast_TransX["Fast-TransX<br>C++ implementation"]
    end
    
    OpenKE["OpenKE Project"] --- PyTorch
    OpenKE --- TF
    OpenKE --- TF_TransX
    OpenKE --- Fast_TransX
```

Sources: [README.md:7-15]()

## Integration with OpenSKL

OpenKE is part of the larger OpenSKL ecosystem, which aims to harness the power of both structured knowledge and natural languages via representation learning:

```mermaid
graph TD
    subgraph "OpenSKL Ecosystem"
        subgraph "Algorithm"
            OpenKE["OpenKE<br>Knowledge Graph Embeddings"]
            ERNIE["ERNIE<br>Knowledge-enhanced PLMs"]
            OpenNE["OpenNE<br>Network Embeddings"]
            OpenNRE["OpenNRE<br>Neural Relation Extraction"]
        end
        
        subgraph "Resources"
            Wikidata["Wikidata Embeddings"]
            Freebase["Freebase Embeddings"]
            XLORE["XLORE Embeddings"]
        end
        
        subgraph "Applications"
            KnowledgePlugin["Knowledge-Plugin"]
            QA["Question Answering"]
            IE["Information Extraction"]
        end
    end
    
    OpenKE --> Wikidata
    OpenKE --> Freebase
    OpenKE --> XLORE
    
    Wikidata --> KnowledgePlugin
    OpenKE --> KnowledgePlugin
    ERNIE --> QA
    OpenNRE --> IE
    
    KnowledgePlugin --> QA
```

Sources: [README.md:136-168]()

## Next Steps

For more detailed information about specific aspects of OpenKE, please refer to:

- [Architecture](#1.1) - Detailed explanation of OpenKE's architecture and component interactions
- [Installation and Setup](#1.2) - Instructions for installing and setting up OpenKE
- [Data System](#2) - Information about data loading and processing
- [Knowledge Graph Embedding Models](#3) - Detailed descriptions of the implemented models
- [Training and Evaluation](#4) - Guide to training and evaluating models
- [Benchmark Datasets](#5) - Information about the datasets used for benchmarking

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



## Purpose and Scope

This document explains the high-level architecture of OpenKE, an open-source knowledge embedding toolkit for knowledge representation learning. It details the main components of the system, how they interact, and the dual backend implementation that allows for both flexibility and performance. For information about installing and setting up OpenKE, see [Installation and Setup](#1.2).

## High-Level Architecture Overview

OpenKE is designed with a modular architecture that separates concerns between data handling, model implementation, training, and evaluation. The system is implemented with a dual backend approach: Python/PyTorch for flexibility and ease of development, and C++ for performance-critical operations.

```mermaid
graph TD
    subgraph "OpenKE Architecture"
        ModelSystem["Model Implementation System"]
        DataSystem["Data Loading System"]
        ConfigSystem["Configuration System"]
        TrainingSystem["Training System"]
        EvalSystem["Evaluation System"]
    end
    
    subgraph "Backend Systems"
        PyTorch["PyTorch Backend"]
        CPP["C++ Backend"]
    end
    
    DataSystem --> ModelSystem
    ConfigSystem --> ModelSystem
    ConfigSystem --> TrainingSystem
    ModelSystem --> TrainingSystem
    TrainingSystem --> EvalSystem
    
    DataSystem --- PyTorch
    DataSystem --- CPP
    ModelSystem --- PyTorch
    TrainingSystem --- PyTorch
    EvalSystem --- PyTorch
```

Sources: README.md

## Core Components

### Model Implementation System

The Model Implementation System is the central component of OpenKE, providing implementations for various knowledge graph embedding models. These models are categorized into three main types:

```mermaid
graph TD
    subgraph "ModelSystem"["Model Implementation System"]
        subgraph "TranslationBased"["Translation-based Models"]
            TransE["TransE"]
            TransH["TransH"]
            TransR["TransR"]
            TransD["TransD"]
            TranSparse["TranSparse"]
            PTransE["PTransE"]
        end
        
        subgraph "BilinearModels"["Bilinear Models"]
            RESCAL["RESCAL"]
            DistMult["DistMult"]
            SimplE["SimplE"]
            Analogy["Analogy"]
        end
        
        subgraph "ComplexModels"["Complex Space Models"]
            ComplEx["ComplEx"]
            RotatE["RotatE"]
            HolE["HolE"]
        end
    end
    
    ModelBase["Model Base Class"] --> TranslationBased
    ModelBase --> BilinearModels
    ModelBase --> ComplexModels
```

Sources: README.md:20-43

Each model type has its own mathematical foundation and strengths:

| Model Type | Key Characteristics | Example Models |
|------------|---------------------|----------------|
| Translation-based | Models relations as translations from head to tail entities | TransE, TransH, TransR, TransD |
| Bilinear | Models relations as bilinear operations in vector space | RESCAL, DistMult, SimplE, Analogy |
| Complex Space | Models knowledge in complex vector space | ComplEx, RotatE, HolE |

Sources: README.md:20-43

### Data Loading System

OpenKE implements a dual data loading system to handle benchmark datasets and prepare them for training and evaluation:

```mermaid
graph TD
    subgraph "DataSystem"["Data Loading System"]
        subgraph "PyTorchDataLoaders"["PyTorch Data Loaders"]
            PyTorchTrainDataLoader["PyTorchTrainDataLoader"]
            PyTorchTestDataLoader["PyTorchTestDataLoader"]
        end
        
        subgraph "CPPDataLoaders"["C++ Data Loaders"]
            TrainDataLoader["TrainDataLoader"]
            BaseCpp["Base.cpp"]
            ReaderH["Reader.h"]
        end
    end
    
    DataFiles["Knowledge Graph Data Files"] --> PyTorchDataLoaders
    DataFiles --> CPPDataLoaders
    
    PyTorchDataLoaders --> Models["KG Embedding Models"]
    CPPDataLoaders --> Models
```

Sources: README.md:7, README.md:100-117

The data loading system processes the following file formats:

- **train2id.txt**: Contains training triples in (head, tail, relation) format
- **entity2id.txt**: Maps entities to their IDs
- **relation2id.txt**: Maps relations to their IDs
- **valid2id.txt**: Contains validation triples
- **test2id.txt**: Contains test triples
- **type_constrain.txt**: Contains type constraints for negative sampling

Sources: README.md:100-117

### Configuration System

The Configuration System allows users to set up model parameters, choose optimizers, and configure training processes:

```mermaid
graph TD
    subgraph "ConfigSystem"["Configuration System"]
        ModelConfig["Model Configuration"]
        TrainingConfig["Training Configuration"]
        EvalConfig["Evaluation Configuration"]
    end
    
    ModelConfig --> ModelParams["Model Parameters\n(embedding dims, margins, etc.)"]
    TrainingConfig --> OptParams["Optimization Parameters\n(learning rate, batch size, etc.)"]
    TrainingConfig --> NegSamplingParams["Negative Sampling Parameters"]
    EvalConfig --> EvalMetrics["Evaluation Metrics\n(Hits@10, MR, MRR, etc.)"]
```

Sources: README.md:48-58

### Training System

The Training System handles the process of training knowledge graph embedding models using the configured parameters:

```mermaid
graph TD
    subgraph "TrainingSystem"["Training System"]
        DataBatching["Data Batching"]
        NegativeSampling["Negative Sampling"]
        ModelForward["Model Forward Pass"]
        LossCalc["Loss Calculation"]
        Optimization["Optimization"]
    end
    
    DataBatching --> NegativeSampling
    NegativeSampling --> ModelForward
    ModelForward --> LossCalc
    LossCalc --> Optimization
    Optimization --> |next epoch| DataBatching
```

Sources: README.md:48-53

### Evaluation System

The Evaluation System assesses model performance using established metrics:

```mermaid
graph TD
    subgraph "EvalSystem"["Evaluation System"]
        LinkPrediction["Link Prediction Task"]
        RankCalculation["Rank Calculation"]
        MetricsComputation["Metrics Computation"]
    end
    
    LinkPrediction --> RankCalculation
    RankCalculation --> MetricsComputation
    
    MetricsComputation --> Hits10["Hits@10"]
    MetricsComputation --> Hits3["Hits@3"]
    MetricsComputation --> Hits1["Hits@1"]
    MetricsComputation --> MR["Mean Rank (MR)"]
    MetricsComputation --> MRR["Mean Reciprocal Rank (MRR)"]
```

Sources: README.md:48-58

## Backend Systems

OpenKE employs a dual backend approach to balance flexibility and performance:

### PyTorch Backend

The PyTorch backend provides a flexible, GPU-accelerated framework for model implementation and is used primarily for:
- Model definition and implementation
- Training loop management
- Gradient-based optimization
- Evaluation procedures

```mermaid
graph TD
    subgraph "PyTorchBackend"["PyTorch Backend"]
        Models["Model Classes"]
        Optimizer["Optimizer"]
        Loss["Loss Functions"]
        GPU["GPU Acceleration"]
    end
    
    Models --> ModelForward["Model Forward Pass"]
    ModelForward --> Loss
    Loss --> Optimizer
    Optimizer --> Models
    GPU --> ModelForward
```

Sources: README.md:7-10

### C++ Backend

The C++ backend handles performance-critical operations, particularly in data processing and negative sampling:

```mermaid
graph TD
    subgraph "CPPBackend"["C++ Backend"]
        DataPreprocessing["Data Preprocessing"]
        NegativeSampling["Negative Sampling"]
        EfficientComputation["Efficient Computation"]
    end
    
    KGData["Knowledge Graph Data"] --> DataPreprocessing
    DataPreprocessing --> ProcessedData["Processed Data"]
    ProcessedData --> NegativeSampling
    NegativeSampling --> TrainingSamples["Training Samples"]
    EfficientComputation --> NegativeSampling
```

Sources: README.md:7, README.md:89-93

## Data Flow and Pipeline

The complete data flow in OpenKE follows a pipeline from data loading through model training to evaluation:

```mermaid
flowchart LR
    subgraph "Data Preparation"
        LoadData["Load Dataset"]
        ProcessData["Process Data"]
    end
    
    subgraph "Model Setup"
        CreateModel["Create Model"]
        ConfigureParams["Configure Parameters"]
    end
    
    subgraph "Training Loop"
        BatchSampling["Batch Sampling"]
        NegSampling["Negative Sampling"]
        ForwardPass["Forward Pass"]
        LossComputation["Loss Computation"]
        Backpropagation["Backpropagation"]
        ParameterUpdate["Parameter Update"]
    end
    
    subgraph "Evaluation"
        LinkPrediction["Link Prediction"]
        ComputeMetrics["Compute Metrics"]
        ReportResults["Report Results"]
    end
    
    LoadData --> ProcessData
    ProcessData --> CreateModel
    ProcessData --> ConfigureParams
    CreateModel --> BatchSampling
    ConfigureParams --> BatchSampling
    
    BatchSampling --> NegSampling
    NegSampling --> ForwardPass
    ForwardPass --> LossComputation
    LossComputation --> Backpropagation
    Backpropagation --> ParameterUpdate
    ParameterUpdate --> |next batch| BatchSampling
    
    ParameterUpdate --> |after training| LinkPrediction
    LinkPrediction --> ComputeMetrics
    ComputeMetrics --> ReportResults
```

Sources: README.md:7-18, README.md:48-58

## Integration with OpenSKL Ecosystem

OpenKE is a key component of the larger OpenSKL ecosystem, which aims to harness the power of both structured knowledge and natural language through representation learning:

```mermaid
graph TD
    subgraph "OpenSKL Ecosystem"
        OpenKE["OpenKE\n(Knowledge Graph Embeddings)"]
        ERNIE["ERNIE\n(Knowledge-Enhanced Language Models)"]
        OpenNE["OpenNE\n(Network Embeddings)"]
        OpenNRE["OpenNRE\n(Relation Extraction)"]
    end
    
    subgraph "Pre-trained Resources"
        WikidataEmb["Wikidata Embeddings"]
        FreebaseEmb["Freebase Embeddings"]
        XLOREEmb["XLORE Embeddings"]
    end
    
    subgraph "Applications"
        KnowledgePlugin["Knowledge-Plugin"]
        QA["Question Answering"]
        RE["Relation Extraction"]
        NLPTasks["Other NLP Tasks"]
    end
    
    OpenKE --> WikidataEmb
    OpenKE --> FreebaseEmb
    OpenKE --> XLOREEmb
    
    WikidataEmb --> KnowledgePlugin
    FreebaseEmb --> KnowledgePlugin
    XLOREEmb --> KnowledgePlugin
    
    KnowledgePlugin --> ERNIE
    ERNIE --> QA
    ERNIE --> RE
    OpenNRE --> RE
    OpenNE --> NLPTasks
```

Sources: README.md:134-168

## Summary

OpenKE provides a modular, extensible framework for knowledge graph embedding with a focus on both flexibility and performance. The architecture leverages a dual backend approach, with PyTorch handling model implementation and training, and C++ handling performance-critical operations. The system supports a wide range of knowledge graph embedding models, organized into translation-based, bilinear, and complex space categories, and provides comprehensive data loading, training, and evaluation functionalities.

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This document provides comprehensive instructions for installing and configuring OpenKE, an efficient implementation for knowledge graph embedding based on PyTorch with C++ backends. It covers the necessary steps from prerequisites to verifying your installation.

For information about the overall architecture of OpenKE, see [Architecture](#1.1).

## Prerequisites

Before installing OpenKE, ensure you have the following requirements:

| Requirement | Version | Notes |
|-------------|---------|-------|
| Python | 3.x | Tested primarily with Python 3.6+ |
| PyTorch | Latest | Compatible with PyTorch 1.0+ |
| C++ Compiler | GCC/MSVC | For compiling backend components |
| Git | Any recent | For repository cloning |

Sources: [README.md:80-82]()

## Installation Process

The installation of OpenKE follows a four-step process, as illustrated below:

```mermaid
flowchart TD
    A["Install PyTorch"] --> B["Clone OpenKE Repository"]
    B --> C["Compile C++ Components"]
    C --> D["Run Example Script"]
    
    subgraph "Prerequisites"
        E["Python 3.x"]
        F["Git"]
        G["C++ Compiler"]
    end
    
    E -.-> A
    F -.-> B
    G -.-> C
```

**Diagram: OpenKE Installation Workflow**

Sources: [README.md:80-99]()

### Step 1: Install PyTorch

First, install PyTorch according to your system configuration:

```bash
# Visit PyTorch website and follow instructions for your system
# https://pytorch.org/get-started/locally/
```

PyTorch is the deep learning framework that OpenKE uses for implementing knowledge graph embedding models.

Sources: [README.md:81]()

### Step 2: Clone the Repository

Clone the PyTorch branch of OpenKE from GitHub:

```bash
git clone -b OpenKE-PyTorch https://github.com/thunlp/OpenKE --depth 1
cd OpenKE
cd openke
```

The `--depth 1` option creates a shallow clone with only the latest commit to save bandwidth and disk space.

Sources: [README.md:84-89]()

### Step 3: Compile C++ Components

OpenKE uses C++ for performance-critical operations like data preprocessing and negative sampling. Compile these components:

```bash
bash make.sh
```

This script compiles the C++ source files and generates shared libraries (`.so` files on Linux/Mac or `.dll` files on Windows) that will be dynamically loaded by the Python interface.

Sources: [README.md:90-93]()

### Step 4: Verify Installation

Run a simple example to verify that your installation works correctly:

```bash
cd ../
cp examples/train_transe_FB15K237.py ./
python train_transe_FB15K237.py
```

This trains a TransE model on the FB15K237 dataset, which serves as a basic test of the installation.

Sources: [README.md:94-99]()

## System Components and Architecture

The following diagram illustrates how the installed components of OpenKE relate to each other:

```mermaid
graph TD
    subgraph "PyTorchInterface" ["Python/PyTorch Interface"]
        Config["Config Class"]
        Model["Model Classes"]
        Trainer["Training Module"]
        Tester["Testing Module"]
    end
    
    subgraph "CPPBackend" ["C++ Backend"]
        DataReader["DataReader"]
        Sampler["Negative Sampler"]
        Base["Base.cpp"]
    end
    
    subgraph "ModelImplementations" ["KGE Models"]
        TransE["TransE"]
        TransR["TransR"]
        RotatE["RotatE"]
        Other["Other Models..."]
    end
    
    Config --> DataReader
    Config --> Model
    Model --> ModelImplementations
    Trainer --> Sampler
    Trainer --> Model
    Tester --> Model
    DataReader --> Base
    Sampler --> Base
```

**Diagram: OpenKE Component Architecture**

Sources: [README.md:7-9]()

## Potential Installation Issues

### Common Problems and Solutions

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| C++ compilation fails | Missing compiler or dependencies | Install GCC/G++ (Linux), XCode tools (Mac), or Visual C++ (Windows) |
| Import errors in Python | Path issues | Ensure you're in the correct directory when running Python scripts |
| Shared library not found | Compilation failed | Check for error messages during compilation step |
| CUDA errors | PyTorch CUDA mismatch | Reinstall PyTorch with correct CUDA version |

### Verifying Successful Installation

After installation, you should see:

1. Compiled shared libraries in the `openke` directory
2. No error messages when running the example script
3. Training metrics being displayed when the example is run

Sources: [.gitignore:102-134]()

## Repository Structure

Understanding the repository structure helps with troubleshooting and using OpenKE effectively:

```mermaid
graph TD
    Root["OpenKE Repository Root"]
    OpenKE["openke/ - Core Library"]
    Benchmarks["benchmarks/ - Datasets"]
    Examples["examples/ - Example Scripts"]
    
    Root --> OpenKE
    Root --> Benchmarks
    Root --> Examples
    
    subgraph "openke Directory"
        Module["__init__.py - Package Definition"]
        Config["config/ - Configuration System"]
        Module["module/ - Model Implementations"]
        Data["data/ - Data Handling"]
        Base["base/ - C++ Components"]
    end
    
    OpenKE --> Module
    OpenKE --> Config
    OpenKE --> Module
    OpenKE --> Data
    OpenKE --> Base
```

**Diagram: OpenKE Repository Structure**

Sources: [README.md:84-88]()

## Next Steps

After successfully installing OpenKE, you can:

1. Learn about the data format required by OpenKE in the [Data System](#2) page
2. Explore various knowledge graph embedding models in [Knowledge Graph Embedding Models](#3)
3. Train and evaluate models as explained in [Training and Evaluation](#4)
4. Try the benchmark datasets described in [Benchmark Datasets](#5)

Sources: [README.md:100-117]()

---

# Page: Data System

# Data System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/FB15K/type_constrain.txt](benchmarks/FB15K/type_constrain.txt)
- [openke/base/Base.cpp](openke/base/Base.cpp)
- [openke/base/Reader.h](openke/base/Reader.h)
- [openke/base/Setting.h](openke/base/Setting.h)
- [openke/data/PyTorchTrainDataLoader.py](openke/data/PyTorchTrainDataLoader.py)
- [openke/data/TrainDataLoader.py](openke/data/TrainDataLoader.py)

</details>



The OpenKE Data System is responsible for loading, processing, and preparing knowledge graph data for training knowledge graph embedding models. It handles the transformation of raw knowledge graph data into batches suitable for model training, along with implementing various negative sampling strategies necessary for contrastive learning approaches. This page provides an overview of the data loading components, data formats, and sampling methodologies employed in OpenKE.

For information about specific knowledge graph embedding models, see [Knowledge Graph Embedding Models](#3). For details on how to train and evaluate these models, see [Training and Evaluation](#4).

## Data System Architecture

```mermaid
flowchart TD
    subgraph "Data Files" ["Knowledge Graph Data Files"]
        train["train2id.txt"]
        valid["valid2id.txt"]
        test["test2id.txt"]
        entity["entity2id.txt"]
        relation["relation2id.txt"]
        typeConstrain["type_constrain.txt"]
    end

    subgraph "Data Loading System"
        subgraph "PyTorch Implementation"
            PyTL["PyTorchTrainDataLoader"]
            PyTD["PyTorchTrainDataset"]
        end
        
        subgraph "C++ Implementation"
            TDL["TrainDataLoader"]
            RC["Reader.h/Base.cpp"]
        end
    end
    
    subgraph "Sampling Strategies"
        NS["Negative Sampling"]
        BS["Bernoulli Sampling"]
        FS["Filtered Sampling"]
    end
    
    train --> PyTL
    train --> TDL
    entity --> PyTL
    entity --> TDL
    relation --> PyTL
    relation --> TDL
    
    PyTL --> PyTD
    TDL --> RC
    
    PyTD --> NS
    RC --> NS
    
    NS --> BS
    NS --> FS
    
    PyTD --> ModelTraining["Model Training"]
    TDL --> ModelTraining
```

Sources: [openke/data/PyTorchTrainDataLoader.py](), [openke/data/TrainDataLoader.py](), [openke/base/Reader.h](), [openke/base/Base.cpp]()

## Data File Format

OpenKE expects knowledge graph data in a specific format. The system uses the following primary files:

| File | Description |
|------|-------------|
| entity2id.txt | Maps entities to their numerical IDs |
| relation2id.txt | Maps relations to their numerical IDs |
| train2id.txt | Training triples in ID format |
| valid2id.txt | Validation triples in ID format |
| test2id.txt | Test triples in ID format |
| type_constrain.txt | Type constraints for filtering |

Each file follows a specific format:

- **entity2id.txt/relation2id.txt**: First line contains the total number of entities/relations, followed by lines with name and ID pairs.
- **train2id.txt/valid2id.txt/test2id.txt**: First line contains the total number of triples, followed by lines with head entity ID, tail entity ID, and relation ID triples.
- **type_constrain.txt**: Contains constraints on which entity types can be heads or tails for specific relations.

Sources: [openke/base/Reader.h:52-318](), [openke/data/PyTorchTrainDataLoader.py:247-313]()

## Data Loading Components

OpenKE provides two implementations of data loading systems, which serve different purposes and performance requirements:

### PyTorch Data Loading System

```mermaid
classDiagram
    class PyTorchTrainDataLoader {
        -batch_size
        -nbatches
        -sampling_mode
        -neg_ent
        -neg_rel
        -bern_flag
        -filter_flag
        +__init__()
        +__construct_dataset()
        +set_sampling_mode()
        +set_ent_neg_rate()
        +set_rel_neg_rate()
        +set_bern_flag()
        +set_filter_flag()
        +get_ent_tot()
        +get_rel_tot()
        +get_triple_tot()
    }
    
    class PyTorchTrainDataset {
        -head[]
        -tail[]
        -rel[]
        -ent_total
        -rel_total
        -tri_total
        -sampling_mode
        -neg_ent
        -neg_rel
        -bern_flag
        -filter_flag
        +__init__()
        +__getitem__()
        +collate_fn()
        +__count_htr()
        +__corrupt_head()
        +__corrupt_tail()
        +__corrupt_rel()
        +__normal_batch()
        +__head_batch()
        +__tail_batch()
        +__rel_batch()
    }
    
    PyTorchTrainDataLoader --> PyTorchTrainDataset : creates
```

The PyTorch data loading system leverages PyTorch's `Dataset` and `DataLoader` classes to provide a scalable and flexible data loading solution. It's implemented in pure Python, making it easy to extend and integrate with PyTorch models.

Key components:
- **PyTorchTrainDataLoader**: Main class that reads data files and constructs dataset
- **PyTorchTrainDataset**: Stores triples and implements sampling methods

The PyTorch implementation provides batch generation with various configurations for negative sampling and maintains mappings between entities and relations for efficient lookup during training.

Sources: [openke/data/PyTorchTrainDataLoader.py:12-245](), [openke/data/PyTorchTrainDataLoader.py:247-357]()

### C++ Backend Data Loading System

```mermaid
classDiagram
    class TrainDataLoader {
        -in_path
        -batch_size
        -nbatches
        -negative_ent
        -negative_rel
        -bern
        -filter
        -sampling_mode
        +__init__()
        +read()
        +sampling()
        +sampling_head()
        +sampling_tail()
        +cross_sampling()
        +set_work_threads()
        +set_nbatches()
        +set_batch_size()
        +set_ent_neg_rate()
        +set_rel_neg_rate()
        +set_bern_flag()
        +set_filter_flag()
    }
    
    class Reader {
        +importTrainFiles()
        +importTestFiles()
        +importTypeFiles()
    }
    
    class Base {
        +sampling()
        +getBatch()
        +setInPath()
        +setBern()
        +setWorkThreads()
    }
    
    TrainDataLoader --> Base : uses
    Base --> Reader : calls
```

The C++ backend provides high-performance data loading and negative sampling, optimized for speed and memory efficiency. It uses shared libraries to interface with Python.

Key components:
- **TrainDataLoader (Python)**: Interface to the C++ backend
- **Base.cpp**: Implements sampling mechanisms
- **Reader.h**: Handles file reading and data preprocessing
- **Setting.h**: Manages global configuration settings

The C++ implementation is particularly useful for training large knowledge graphs where performance is critical.

Sources: [openke/data/TrainDataLoader.py:25-229](), [openke/base/Base.cpp:1-197](), [openke/base/Reader.h:1-321](), [openke/base/Setting.h:1-147]()

## Negative Sampling Strategies

```mermaid
flowchart TD
    subgraph "Triple Selection"
        TS["Select Triple (h,r,t)"]
    end
    
    subgraph "Sampling Mode"
        NM["Normal Mode"]
        HB["Head Batch Mode"]
        TB["Tail Batch Mode"]
        CS["Cross Sampling"]
    end
    
    subgraph "Corruption Strategies"
        CH["Corrupt Head"]
        CT["Corrupt Tail"]
        CR["Corrupt Relation"]
        BS["Bernoulli Sampling"]
    end
    
    subgraph "Filtering"
        FF["Filter Flag"]
        TC["Type Constraint"]
    end
    
    TS --> NM
    TS --> HB
    TS --> TB
    HB --> CH
    TB --> CT
    NM --> BS
    
    BS --> CH
    BS --> CT
    
    CH --> FF
    CT --> FF
    CR --> FF
    
    FF --> TC
```

Negative sampling is critical for training knowledge graph embedding models. OpenKE implements several sampling strategies:

### Sampling Modes

- **Normal Sampling**: Corrupts either the head or tail entity based on probabilities
- **Head Batch Sampling**: Focuses on corrupting head entities
- **Tail Batch Sampling**: Focuses on corrupting tail entities
- **Cross Sampling**: Alternates between head and tail batch sampling

### Bernoulli Sampling

Bernoulli sampling adjusts the probability of corrupting the head or tail based on the relation properties. For 1-to-many relations, it's more likely to corrupt the head, while for many-to-1 relations, it's more likely to corrupt the tail.

The implementation computes relation-specific probabilities by calculating the average number of heads per tail and tails per head for each relation:

```
prob = right_mean[r] / (right_mean[r] + left_mean[r])
```

### Filtered Sampling

Filtered sampling ensures that negative examples are truly negative by excluding known positive triples from being sampled as negatives. This filtering mechanism improves training by preventing the model from being penalized for predicting "false negatives" that are actually valid triples.

Sources: [openke/data/PyTorchTrainDataLoader.py:140-163](), [openke/data/PyTorchTrainDataLoader.py:164-192](), [openke/data/TrainDataLoader.py:108-179](), [openke/base/Base.cpp:78-158]()

## Data Processing Pipeline

```mermaid
sequenceDiagram
    participant DF as "Data Files"
    participant DL as "DataLoader"
    participant DS as "Dataset/Sampling"
    participant TR as "Training"
    
    DF->>DL: Load entity and relation mappings
    DF->>DL: Load training triples
    DL->>DS: Initialize dataset with triples
    DS->>DS: Compute statistics (h_of_r, t_of_r)
    DS->>DS: Calculate Bernoulli probabilities
    
    loop For each batch
        TR->>DL: Request batch
        DL->>DS: Generate batch
        DS->>DS: Sample positive triples
        DS->>DS: Generate negative examples
        alt Normal mode
            DS->>DS: Apply Bernoulli sampling
            DS->>DS: Corrupt heads and tails
        else Head batch mode
            DS->>DS: Corrupt only heads
        else Tail batch mode
            DS->>DS: Corrupt only tails
        end
        DS->>DL: Return batch data
        DL->>TR: Return formatted batch
    end
```

The data processing pipeline in OpenKE follows these steps:

1. **Data Loading**: Read entity and relation mappings and triples from files
2. **Preprocessing**: 
   - Build indexes for efficient lookup
   - Calculate statistics for Bernoulli sampling
   - Setup mappings between entities and relations
3. **Batch Generation**:
   - Sample positive triples
   - Generate negative examples through corruption
   - Apply filtering if enabled
   - Format data for model consumption
4. **Delivery to Model**:
   - Provide batches through standard iteration interfaces
   - Include metadata about batch configuration

This pipeline supports both training and evaluation phases, with different configurations for each purpose.

Sources: [openke/data/PyTorchTrainDataLoader.py:247-295](), [openke/data/TrainDataLoader.py:77-106](), [openke/base/Reader.h:52-159]()

## Usage Example

To use the Data System in OpenKE, you would typically:

1. Initialize a DataLoader with the appropriate configuration
2. Iterate through batches for training

The PyTorch data loader is typically used as follows:

```python
# Initialize data loader
dataloader = PyTorchTrainDataLoader(
    in_path="./data/FB15K/",    # Path to data files
    batch_size=128,             # Batch size
    neg_ent=10,                 # Number of negative entities per positive
    neg_rel=0,                  # Number of negative relations per positive
    sampling_mode="normal",     # Sampling strategy
    bern_flag=True,             # Use Bernoulli sampling
    filter_flag=True            # Filter known positives from negatives
)

# Iterate through batches
for batch_data in dataloader:
    # batch_data contains:
    # - batch_h: head entities
    # - batch_t: tail entities
    # - batch_r: relations
    # - batch_y: labels (1 for positive, -1 for negative)
    # - mode: batch mode (normal, head_batch, tail_batch)
    
    # Use batch_data for model training
    ...
```

Similar usage patterns apply to the C++ backend data loader, with slightly different interfaces.

Sources: [openke/data/PyTorchTrainDataLoader.py:247-357](), [openke/data/TrainDataLoader.py:25-229]()

## Summary

The Data System in OpenKE provides a comprehensive framework for loading and processing knowledge graph data for embedding models. It offers:

1. **Dual implementation** (PyTorch and C++) for flexibility and performance
2. **Various sampling strategies** to generate effective negative examples
3. **Efficient data processing** for handling large-scale knowledge graphs
4. **Configurable parameters** to tune the training process

The system is designed to work seamlessly with the various knowledge graph embedding models implemented in OpenKE, providing the necessary data transformations and sampling methods required for effective training.

For more details on specific negative sampling strategies, see [Negative Sampling Strategies](#2.3). For implementation details of data loaders, see [PyTorch Data Loaders](#2.1) and [C++ Backend](#2.2).

---

# Page: PyTorch Data Loaders

# PyTorch Data Loaders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openke/base/Base.cpp](openke/base/Base.cpp)
- [openke/base/Reader.h](openke/base/Reader.h)
- [openke/base/Setting.h](openke/base/Setting.h)
- [openke/data/PyTorchTrainDataLoader.py](openke/data/PyTorchTrainDataLoader.py)
- [openke/data/TrainDataLoader.py](openke/data/TrainDataLoader.py)

</details>



This page documents the PyTorch-based data loading system in OpenKE. It covers how knowledge graph data is loaded, processed, and batched for training knowledge graph embedding models using PyTorch. For information about the C++ data loading backend, see [C++ Backend](#2.2).

## Overview

The PyTorch data loading system provides efficient access to knowledge graph triples and implements negative sampling strategies required for training knowledge graph embedding models. This system leverages PyTorch's native `Dataset` and `DataLoader` classes to enable seamless integration with PyTorch models.

```mermaid
graph TD
    subgraph "PyTorch Data Loading System"
        PyTorchTrainDataLoader["PyTorchTrainDataLoader class"]
        PyTorchTrainDataset["PyTorchTrainDataset class"]
        TorchDataLoader["torch.utils.data.DataLoader"]
        TorchDataset["torch.utils.data.Dataset"]
    end
    
    subgraph "Input Data Files"
        Entity["entity2id.txt"]
        Relation["relation2id.txt"]
        Train["train2id.txt"]
    end
    
    subgraph "Training Process"
        BatchData["Batch Data"]
        NegSampling["Negative Sampling"]
        Models["KGE Models"]
    end
    
    PyTorchTrainDataset ---|"extends"| TorchDataset
    PyTorchTrainDataLoader ---|"extends"| TorchDataLoader
    PyTorchTrainDataLoader ---|"creates"| PyTorchTrainDataset
    Entity -->|"loads"| PyTorchTrainDataLoader
    Relation -->|"loads"| PyTorchTrainDataLoader
    Train -->|"loads"| PyTorchTrainDataLoader
    PyTorchTrainDataLoader -->|"generates"| BatchData
    PyTorchTrainDataset ---|"implements"| NegSampling
    BatchData -->|"feeds"| Models
```

Sources: [openke/data/PyTorchTrainDataLoader.py:12-246]()

## Key Components

### PyTorchTrainDataset

The `PyTorchTrainDataset` class extends PyTorch's `Dataset` class and provides functionality for accessing knowledge graph triples and generating negative samples.

```mermaid
classDiagram
    class PyTorchTrainDataset {
        +head: array
        +tail: array
        +rel: array
        +ent_total: int
        +rel_total: int
        +tri_total: int
        +sampling_mode: str
        +neg_ent: int
        +neg_rel: int
        +bern_flag: bool
        +filter_flag: bool
        +__len__()
        +__getitem__(idx)
        +collate_fn(data)
        +__count_htr()
        +__corrupt_head(t, r, num_max)
        +__corrupt_tail(h, r, num_max)
        +__corrupt_rel(h, t, num_max)
        +set_sampling_mode(sampling_mode)
    }
```

Sources: [openke/data/PyTorchTrainDataLoader.py:12-246]()

Key features:
- Stores head, tail, and relation arrays for knowledge graph triples
- Maintains dictionaries for efficient negative sampling
- Implements various corruption strategies for negative sampling
- Provides batch collation functionality
- Supports different sampling modes (normal, head_batch, tail_batch)

### PyTorchTrainDataLoader

The `PyTorchTrainDataLoader` class extends PyTorch's `DataLoader` class and handles loading knowledge graph data from files and configuring the dataset.

```mermaid
classDiagram
    class PyTorchTrainDataLoader {
        +in_path: str
        +tri_file: str
        +ent_file: str
        +rel_file: str
        +batch_size: int
        +nbatches: int
        +work_threads: int
        +sampling_mode: str
        +bern_flag: bool
        +filter_flag: bool
        +negative_ent: int
        +negative_rel: int
        +__construct_dataset()
        +set_sampling_mode()
        +set_work_threads()
        +set_nbatches()
        +set_batch_size()
        +set_ent_neg_rate()
        +set_rel_neg_rate()
        +set_bern_flag()
        +set_filter_flag()
        +get_batch_size()
        +get_ent_tot()
        +get_rel_tot()
        +get_triple_tot()
    }
```

Sources: [openke/data/PyTorchTrainDataLoader.py:247-357]()

Key features:
- Reads entity, relation, and triple files
- Creates a PyTorchTrainDataset with the loaded data
- Sets up batch processing parameters
- Provides interfaces to configure dataset parameters
- Returns batches of positive and negative triples for training

## Data Loading Process

### File Format

OpenKE expects knowledge graph data in the following format:

| File | Description | Format |
|------|-------------|--------|
| entity2id.txt | Entity to ID mapping | First line: total number of entities<br>Following lines: entity_name entity_id |
| relation2id.txt | Relation to ID mapping | First line: total number of relations<br>Following lines: relation_name relation_id |
| train2id.txt | Training triples | First line: total number of triples<br>Following lines: head_id tail_id relation_id |

### Initialization Process

When a `PyTorchTrainDataLoader` is created:

1. The loader reads entity and relation totals from files
2. Triples are loaded from the training file
3. A `PyTorchTrainDataset` is constructed with the loaded data
4. The batch size and number of batches are calculated

```python
# Example: Creating a PyTorchTrainDataLoader
dataloader = PyTorchTrainDataLoader(
    in_path = "./data/FB15K/",
    batch_size = 100,
    threads = 8,
    sampling_mode = "normal",
    bern_flag = True,
    filter_flag = True,
    neg_ent = 10,
    neg_rel = 0
)
```

Sources: [openke/data/PyTorchTrainDataLoader.py:249-291]()

## Negative Sampling Strategies

The core of knowledge graph embedding training is negative sampling - creating corrupted triples that serve as negative examples. The `PyTorchTrainDataset` implements several strategies:

### Bernoulli Sampling

When `bern_flag` is enabled, the dataset uses a Bernoulli distribution to decide whether to corrupt the head or tail entity, based on the mapping properties of the relation:

```mermaid
flowchart LR
    subgraph "Bernoulli Sampling"
        Start["(h,r,t) Triple"] --> ProbCalc["Calculate probability:\nprob = right_mean[r] / (right_mean[r] + left_mean[r])"]
        ProbCalc --> Decision{"random < prob?"}
        Decision -->|"Yes"| CorruptHead["Corrupt head:\n(h',r,t)"]
        Decision -->|"No"| CorruptTail["Corrupt tail:\n(h,r,t')"]
    end
```

Sources: [openke/data/PyTorchTrainDataLoader.py:164-192]()

### Sampling Modes

The `PyTorchTrainDataLoader` supports three sampling modes:

1. **Normal mode**: Corrupts head or tail entities based on Bernoulli sampling
2. **Head batch mode**: Only corrupts head entities
3. **Tail batch mode**: Only corrupts tail entities
4. **Cross sampling**: Alternates between head and tail batch sampling

```mermaid
flowchart TD
    subgraph "Sampling Modes"
        Triple["(h,r,t) Triple"]
        Triple --> NormalMode["Normal Mode"]
        Triple --> HeadMode["Head Batch Mode"]
        Triple --> TailMode["Tail Batch Mode"]
        Triple --> CrossMode["Cross Sampling Mode"]
        
        NormalMode --> BernoulliSampling["Bernoulli sampling\nfor head/tail corruption"]
        HeadMode --> HeadCorruption["(h',r,t)\nwhere h' ≠ h"]
        TailMode --> TailCorruption["(h,r,t')\nwhere t' ≠ t"]
        CrossMode --> Alternate["Alternate between\nhead and tail batch"]
        Alternate --> HeadCorruption
        Alternate --> TailCorruption
    end
```

Sources: [openke/data/PyTorchTrainDataLoader.py:42-96](), [openke/data/PyTorchTrainDataLoader.py:164-212]()

### Filtering Strategy

When `filter_flag` is enabled, the dataset ensures that corrupted triples don't already exist in the dataset:

```python
# Corrupting head entities with filtering
def __corrupt_head(self, t, r, num_max = 1):
    tmp = torch.randint(low = 0, high = self.ent_total, size = (num_max, )).numpy()
    if not self.filter_flag:
        return tmp
    mask = np.in1d(tmp, self.h_of_tr[(t, r)], assume_unique=True, invert=True)
    neg = tmp[mask]
    return neg
```

Sources: [openke/data/PyTorchTrainDataLoader.py:140-146]()

## Batch Generation

### Batch Structure

Each batch generated by the PyTorch data loader contains:

| Key | Type | Description |
|-----|------|-------------|
| batch_h | Tensor | Head entity IDs |
| batch_t | Tensor | Tail entity IDs |
| batch_r | Tensor | Relation IDs |
| batch_y | Tensor | Labels (1 for positive, -1 for negative samples) |
| mode | String | Sampling mode ("normal", "head_batch", or "tail_batch") |

### Collation Function

The `collate_fn` method in `PyTorchTrainDataset` transforms individual triples into batches with positive and negative samples:

```mermaid
flowchart TD
    subgraph "Batch Collation Process"
        Triples["Batch of Triples\n(h,r,t)"] --> CheckMode{"Check sampling mode"}
        
        CheckMode -->|"normal"| NormalBatch["Generate normal batch\nwith corrupted heads/tails"]
        CheckMode -->|"head_batch"| HeadBatch["Generate batch with\ncorrupted heads"]
        CheckMode -->|"tail_batch"| TailBatch["Generate batch with\ncorrupted tails"]
        
        NormalBatch --> CreateLabels["Create labels:\n1 for positive\n0 for negative"]
        HeadBatch --> CreateLabels
        TailBatch --> CreateLabels
        
        CreateLabels --> Return["Return batch dictionary"]
    end
```

Sources: [openke/data/PyTorchTrainDataLoader.py:42-96]()

## Usage in Training Pipeline

The PyTorch data loader is designed to be used directly in the training loop of knowledge graph embedding models:

```python
# Example usage in training loop
for epoch in range(epochs):
    for batch in dataloader:
        # Get batch data
        batch_h = batch['batch_h']
        batch_t = batch['batch_t']
        batch_r = batch['batch_r']
        batch_y = batch['batch_y']
        
        # Forward pass
        scores = model(batch_h, batch_r, batch_t, batch['mode'])
        
        # Calculate loss and update model
        loss = loss_func(scores, batch_y)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
```

## Configuration Options

The `PyTorchTrainDataLoader` provides several configuration options:

| Parameter | Description | Default |
|-----------|-------------|---------|
| in_path | Path to the dataset directory | None |
| tri_file | Path to the triples file | None |
| ent_file | Path to the entities file | None |
| rel_file | Path to the relations file | None |
| batch_size | Size of each batch | None |
| nbatches | Number of batches | None |
| threads | Number of worker threads | 8 |
| sampling_mode | Sampling strategy ("normal" or "cross") | "normal" |
| bern_flag | Whether to use Bernoulli sampling | False |
| filter_flag | Whether to filter existing triples | True |
| neg_ent | Number of negative entity samples | 1 |
| neg_rel | Number of negative relation samples | 0 |

Sources: [openke/data/PyTorchTrainDataLoader.py:249-282]()

## Relationship with C++ Backend

While the PyTorch data loader is implemented entirely in Python, OpenKE also provides a C++ backend for data loading through the `TrainDataLoader` class. The PyTorch implementation offers better integration with PyTorch's ecosystem while maintaining similar functionality.

```mermaid
graph TD
    subgraph "Data Loading Systems"
        PyTorch["PyTorch-based System\nPyTorchTrainDataLoader"]
        CPP["C++-based System\nTrainDataLoader"]
    end
    
    subgraph "Common Features"
        FileReading["File Reading"]
        NegSampling["Negative Sampling"]
        Batching["Batch Generation"]
        FiltStrategy["Filtering Strategy"]
        BernStrat["Bernoulli Strategy"]
    end
    
    PyTorch --> FileReading
    CPP --> FileReading
    PyTorch --> NegSampling
    CPP --> NegSampling
    PyTorch --> Batching
    CPP --> Batching
    PyTorch --> FiltStrategy
    CPP --> FiltStrategy
    PyTorch --> BernStrat
    CPP --> BernStrat
    
    PyTorch -->|"Uses"| TorchInt["PyTorch Integration"]
    CPP -->|"Uses"| CppInt["C++ Performance"]
```

Sources: [openke/data/PyTorchTrainDataLoader.py:1-357](), [openke/data/TrainDataLoader.py:1-229](), [openke/base/Base.cpp:1-202]()

---

# Page: C++ Backend

# C++ Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [benchmarks/FB15K/type_constrain.txt](benchmarks/FB15K/type_constrain.txt)

</details>



## Purpose and Overview

The C++ Backend in OpenKE provides a high-performance implementation for data loading, processing, and negative sampling operations in knowledge graph embedding tasks. It serves as an alternative to the PyTorch data loading system, offering improved computational efficiency for large-scale knowledge graphs.

For information about the PyTorch-based data loading system, see [PyTorch Data Loaders](#2.1). For details about negative sampling strategies implemented in both backends, see [Negative Sampling Strategies](#2.3).

## Architecture

The C++ Backend consists of several key components that work together to efficiently process knowledge graph data:

```mermaid
graph TD
    subgraph "C++ Backend"
        TDL["TrainDataLoader"] --> RD["Reading System"]
        TDL --> SC["Settings Configuration"]
        TDL --> NS["Negative Sampling"]
        
        RD --> RH["Reader.h"]
        SC --> SH["Setting.h"]
        NS --> CH["Corrupt.h"]
        
        BC["Base.cpp"] --- RH
        BC --- SH
        BC --- CH
    end
    
    subgraph "Python Interface"
        PI["Python Wrapper"]
    end
    
    subgraph "Knowledge Graph Data"
        KGD["KG Data Files"]
    end
    
    KGD --> RD
    TDL <--> PI
```

Sources: This diagram is based on the high-level architecture diagrams provided.

## Key Components

### TrainDataLoader

The `TrainDataLoader` serves as the main entry point for the C++ Backend, responsible for:
- Loading knowledge graph triples from data files
- Managing entity and relation mappings
- Generating training batches with negative samples
- Providing an interface between C++ implementation and Python code

### Data Reading (Reader.h)

The `Reader.h` component defines interfaces for reading and processing knowledge graph data:
- Parsing entity and relation mapping files
- Reading training triples
- Building in-memory representations of knowledge graph data
- Preprocessing and validating input data

### Settings Configuration (Setting.h)

The `Setting.h` component maintains configuration parameters for the backend:
- Batch size settings
- Negative sampling parameters
- Threading configuration
- Memory allocation settings

### Negative Sampling (Corrupt.h)

The `Corrupt.h` component implements efficient negative sampling strategies:
- Generation of corrupted triples by replacing heads or tails
- Implementation of various corruption strategies (uniform, Bernoulli)
- Filtering mechanisms to avoid false negatives
- Efficient random sampling algorithms

### Base Implementation (Base.cpp)

The `Base.cpp` provides core utilities and implementation details:
- Data structures for representing triples
- Memory management for efficient data handling
- Interface functions for Python integration
- Common operations used across the backend

Sources: Component descriptions based on the architectural diagrams and conventional design patterns in KG embedding systems.

## Data Flow

The following diagram illustrates how data flows through the C++ Backend:

```mermaid
flowchart TD
    subgraph "Input Data Files"
        train["train2id.txt"]
        entity["entity2id.txt"]
        relation["relation2id.txt"]
        tc["type_constrain.txt"]
    end
    
    subgraph "C++ Processing Pipeline"
        read["ReadData()"]
        map["MapEntitiesRelations()"]
        batch["GenerateBatches()"]
        sample["SampleNegatives()"]
    end
    
    subgraph "Output"
        batches["Training Batches"]
    end
    
    train --> read
    entity --> read
    relation --> read
    tc --> read
    
    read --> map
    map --> batch
    batch --> sample
    sample --> batches
```

Sources: Data flow diagram based on the OpenKE architecture.

## Python Integration

The C++ Backend integrates with the Python layer of OpenKE through a wrapper interface:

```mermaid
graph TD
    subgraph "Python Layer"
        config["TrainDataLoader Class"]
        models["KGE Models"]
    end
    
    subgraph "C++ Backend"
        train["TrainDataLoader"]
        sampling["Negative Sampling"]
        process["Data Processing"]
    end
    
    config <-->|"Calls via extension module"| train
    train --> sampling
    train --> process
    train --"Provides batches"--> models
```

Sources: Integration diagram based on OpenKE architecture.

## Performance Advantages

The C++ Backend offers several performance advantages over the PyTorch implementation:

| Feature | C++ Backend | PyTorch Backend |
|---------|-------------|----------------|
| Memory Efficiency | Higher (native memory management) | Lower (Python overhead) |
| Processing Speed | Faster for large datasets | Slower for large datasets |
| Negative Sampling | Highly optimized | Standard implementation |
| Threading | Native multi-threading | Limited by Python GIL |
| Customizability | Less flexible | More flexible |
| Integration | Requires extension module | Native Python integration |

## Usage Example

To use the C++ Backend for training knowledge graph embedding models, you would typically configure a `TrainDataLoader` in your Python code:

```python
# Import the OpenKE library
from openke.config import Trainer
from openke.module.model import TransE
from openke.data import TrainDataLoader

# Configure the C++ based TrainDataLoader
train_dataloader = TrainDataLoader(
    in_path = "./benchmarks/FB15K/", 
    nbatches = 100,
    threads = 8,
    sampling_mode = "normal",
    bern_flag = 1,
    filter_flag = 1,
    neg_ent = 25,
    neg_rel = 0
)

# Create and train a model using the C++ backend
transe = TransE(
    ent_tot = train_dataloader.get_ent_tot(),
    rel_tot = train_dataloader.get_rel_tot(),
    dim = 200, 
    p_norm = 1, 
    norm_flag = True
)

# Initialize trainer with the data loader
trainer = Trainer(model = transe, data_loader = train_dataloader, train_times = 1000, alpha = 0.5, use_gpu = True)
trainer.run()
```

## When to Use the C++ Backend

The C++ Backend is most beneficial in these scenarios:

- **Large Knowledge Graphs**: When working with graphs containing millions of entities and relations
- **Performance-Critical Applications**: When training speed is a priority
- **Memory-Constrained Environments**: When efficient memory usage is important
- **Production Deployments**: When consistent, optimized performance is required

For experimentation, rapid prototyping, or cases where customization is more important than performance, the PyTorch Backend may be more appropriate.

Sources: Usage guidelines based on common performance considerations in knowledge graph embedding systems.

---

# Page: Negative Sampling Strategies

# Negative Sampling Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/FB15K/type_constrain.txt](benchmarks/FB15K/type_constrain.txt)
- [openke/base/Base.cpp](openke/base/Base.cpp)
- [openke/base/Reader.h](openke/base/Reader.h)
- [openke/base/Setting.h](openke/base/Setting.h)
- [openke/data/PyTorchTrainDataLoader.py](openke/data/PyTorchTrainDataLoader.py)
- [openke/data/TrainDataLoader.py](openke/data/TrainDataLoader.py)

</details>



## Purpose and Scope

This document details the negative sampling strategies implemented in OpenKE for training knowledge graph embedding models. Negative sampling is a crucial technique that generates corrupted triples (negative examples) during the training process to help models distinguish between valid and invalid relationships in a knowledge graph. For information about the general data loading system, see [Data System](#2) and for training procedures, see [Training Pipeline](#4.1).

## Overview of Negative Sampling

Negative sampling in knowledge graph embeddings involves generating invalid triples by corrupting either the head entity, tail entity, or relation of a valid triple. These negative examples are critical for training discriminative models using contrastive learning approaches.

```mermaid
graph TD
    subgraph "Knowledge Graph Triple"
        validTriple["Valid Triple (h,r,t)"]
    end
    
    subgraph "Negative Sampling"
        corruptHead["Corrupt Head (h',r,t)"]
        corruptTail["Corrupt Tail (h,r,t')"]
        corruptRel["Corrupt Relation (h,r',t)"]
    end
    
    validTriple --> corruptHead
    validTriple --> corruptTail
    validTriple --> corruptRel
    
    subgraph "Training Batch"
        posSample["Positive Sample (y=1)"]
        negSample["Negative Samples (y=-1)"]
    end
    
    validTriple --> posSample
    corruptHead --> negSample
    corruptTail --> negSample
    corruptRel --> negSample
```

Sources: [openke/data/PyTorchTrainDataLoader.py:140-162](), [openke/base/Base.cpp:78-159]()

## Sampling Modes

OpenKE implements several sampling modes to generate negative examples, each with different strategies for corrupting triples.

### Normal Sampling

In normal sampling mode, both head and tail entities can be corrupted in the same batch. The decision of whether to corrupt the head or tail is based on either a fixed probability (0.5) or a probability calculated using Bernoulli sampling (see below).

```mermaid
flowchart TD
    subgraph "NormalSampling"
        start["Start with (h,r,t)"]
        bernCheck{"Use Bernoulli?"}
        calcProb["Calculate prob based on\nrelation statistics"]
        fixedProb["Use fixed prob (0.5)"]
        randomChoice{"Random < prob?"}
        corruptHead["Corrupt Head: (h',r,t)"]
        corruptTail["Corrupt Tail: (h,r,t')"]
    end
    
    start --> bernCheck
    bernCheck -- "Yes" --> calcProb
    bernCheck -- "No" --> fixedProb
    calcProb --> randomChoice
    fixedProb --> randomChoice
    randomChoice -- "Yes" --> corruptHead
    randomChoice -- "No" --> corruptTail
```

Sources: [openke/data/PyTorchTrainDataLoader.py:164-192](), [openke/base/Base.cpp:101-125]()

### Cross Sampling

In cross sampling mode, the system alternates between corrupting only heads in one batch and only tails in the next batch. This approach can be useful for training certain models and provides a different balance of negative examples.

```mermaid
flowchart TD
    subgraph "CrossSampling"
        checkFlag{"Cross Sampling Flag"}
        headBatch["Head Batch: corrupt only heads\n(h',r,t)"]
        tailBatch["Tail Batch: corrupt only tails\n(h,r,t')"]
        toggleFlag["Toggle flag for next batch"]
    end
    
    checkFlag -- "0" --> headBatch
    checkFlag -- "1" --> tailBatch
    headBatch --> toggleFlag
    tailBatch --> toggleFlag
    toggleFlag --> checkFlag
```

Sources: [openke/data/PyTorchTrainDataLoader.py:68-90](), [openke/data/TrainDataLoader.py:174-179]()

## Bernoulli Sampling Flag

The Bernoulli sampling flag affects the probability of corrupting the head versus the tail entity for a given relation. When enabled, it uses statistics from the knowledge graph to determine this probability, rather than using a fixed 50/50 probability.

For each relation, it calculates:
- Left mean: average number of head entities per tail for this relation
- Right mean: average number of tail entities per head for this relation

The probability of corrupting the tail entity is then calculated as:
```
prob = right_mean / (right_mean + left_mean)
```

This approach improves training by accounting for the structural properties of each relation. For example, for 1-to-many relations, it's more likely to corrupt the head, while for many-to-1 relations, it's more likely to corrupt the tail.

```mermaid
flowchart TD
    subgraph "BernoulliSampling"
        relation["Relation r"]
        leftMean["left_mean[r]: avg heads per tail"]
        rightMean["right_mean[r]: avg tails per head"]
        calcProb["prob = rightMean[r] / (rightMean[r] + leftMean[r])"]
        decideCorruption{"Random < prob?"}
        corruptHead["Corrupt Head"]
        corruptTail["Corrupt Tail"]
    end
    
    relation --> leftMean
    relation --> rightMean
    leftMean --> calcProb
    rightMean --> calcProb
    calcProb --> decideCorruption
    decideCorruption -- "Yes" --> corruptHead
    decideCorruption -- "No" --> corruptTail
```

Sources: [openke/base/Reader.h:142-159](), [openke/data/PyTorchTrainDataLoader.py:167](), [openke/base/Base.cpp:112-113]()

## Filtering in Negative Sampling

OpenKE implements filtering to ensure that generated negative examples are truly invalid. This means that when corrupting a triple, the system avoids generating entities that would create a valid triple that exists in the knowledge graph.

For example, when corrupting the head of a triple (h,r,t), the system ensures that the randomly selected entity h' does not form a valid triple (h',r,t) that exists in the training data.

```mermaid
flowchart TD
    subgraph "FilteredSampling"
        generateRandom["Generate random entity e"]
        checkFilter{"Filter enabled?"}
        validityCheck{"e forms valid triple?"}
        accept["Accept e as negative sample"]
        reject["Reject e and try again"]
    end
    
    generateRandom --> checkFilter
    checkFilter -- "No" --> accept
    checkFilter -- "Yes" --> validityCheck
    validityCheck -- "No" --> accept
    validityCheck -- "Yes" --> reject
    reject --> generateRandom
```

Sources: [openke/data/PyTorchTrainDataLoader.py:140-162](), [openke/base/Base.cpp:78-159]()

## Implementation Details

OpenKE provides both PyTorch and C++ implementations for negative sampling, offering flexibility and performance optimization.

### PyTorch Implementation

The PyTorch implementation is located in `PyTorchTrainDataLoader.py` and includes:
- A dataset class that handles batch creation with negative samples
- Support for both normal and cross sampling modes
- Methods to corrupt head entities, tail entities, and relations
- Implementation of the Bernoulli sampling technique

Key components include:
- `PyTorchTrainDataset.__corrupt_head()`: Generates corrupted head entities
- `PyTorchTrainDataset.__corrupt_tail()`: Generates corrupted tail entities
- `PyTorchTrainDataset.__corrupt_rel()`: Generates corrupted relations
- `PyTorchTrainDataset.__normal_batch()`: Creates batches with mixed head/tail corruption
- `PyTorchTrainDataset.__head_batch()`: Creates batches with only head corruption
- `PyTorchTrainDataset.__tail_batch()`: Creates batches with only tail corruption

Sources: [openke/data/PyTorchTrainDataLoader.py:12-246]()

### C++ Implementation

The C++ implementation is primarily located in `Base.cpp` and `Reader.h`, providing a high-performance backend for negative sampling:
- Multithreaded sampling for improved performance
- Calculation of relation statistics for Bernoulli sampling
- Support for different sampling modes and filtering

Key components include:
- `sampling()`: Main function that generates batches with negative samples
- `getBatch()`: Worker function for generating batches in parallel
- Statistics calculation in `importTrainFiles()` that computes the probabilities for Bernoulli sampling

The C++ implementation is particularly useful for large-scale knowledge graphs where sampling performance is critical.

```mermaid
graph TD
    subgraph "NegativeSamplingSystem"
        subgraph "PyTorchImplementation"
            pyDataset["PyTorchTrainDataset"]
            pyCorruptHead["__corrupt_head()"]
            pyCorruptTail["__corrupt_tail()"]
            pyCorruptRel["__corrupt_rel()"]
            pyNormalBatch["__normal_batch()"]
            pyHeadBatch["__head_batch()"]
            pyTailBatch["__tail_batch()"]
        end
        
        subgraph "CPPImplementation"
            cppSampling["sampling()"]
            cppGetBatch["getBatch()"]
            cppImportTrain["importTrainFiles()"]
            cppBernProb["left_mean/right_mean"]
        end
        
        pyDataset --> pyCorruptHead
        pyDataset --> pyCorruptTail
        pyDataset --> pyCorruptRel
        pyCorruptHead --> pyNormalBatch
        pyCorruptTail --> pyNormalBatch
        pyCorruptHead --> pyHeadBatch
        pyCorruptTail --> pyTailBatch
        
        cppImportTrain --> cppBernProb
        cppBernProb --> cppGetBatch
        cppGetBatch --> cppSampling
    end
```

Sources: [openke/base/Base.cpp:78-197](), [openke/base/Reader.h:142-159](), [openke/data/TrainDataLoader.py:107-121]()

## Configuration Parameters

The negative sampling process can be configured with several parameters:

| Parameter | Description | Default | Implementation |
|-----------|-------------|---------|---------------|
| `sampling_mode` | Mode of sampling: "normal" or cross sampling | "normal" | Both PyTorch and C++ |
| `bern_flag` | Whether to use Bernoulli sampling | `False` | Both PyTorch and C++ |
| `filter_flag` | Whether to filter out valid triples from negative samples | `True` | Both PyTorch and C++ |
| `neg_ent` | Number of entity negative samples per positive triple | 1 | Both PyTorch and C++ |
| `neg_rel` | Number of relation negative samples per positive triple | 0 | Both PyTorch and C++ |

These parameters can be set when initializing the data loader or through setter methods:

```python
# Example configuration
data_loader = PyTorchTrainDataLoader(
    in_path='./data/FB15K/',
    batch_size=2048,
    sampling_mode="normal", 
    bern_flag=True,
    filter_flag=True,
    neg_ent=10,
    neg_rel=0
)

# Or set parameters after initialization
data_loader.set_bern_flag(True)
data_loader.set_ent_neg_rate(10)
```

Sources: [openke/data/PyTorchTrainDataLoader.py:14-236](), [openke/data/TrainDataLoader.py:27-206]()

## Usage in the Training Pipeline

The negative sampling strategies are integrated into the training pipeline, where they generate batches of positive and negative examples for each training iteration. The models then use these examples to calculate loss and update their parameters.

```mermaid
flowchart TD
    subgraph "TrainingPipeline"
        loadData["Load Training Data"]
        createModel["Create KG Embedding Model"]
        configSampling["Configure Negative Sampling Strategy"]
        
        subgraph "TrainingLoop"
            getBatch["Get Batch with Positive\nand Negative Samples"]
            forwardPass["Model Forward Pass"]
            calculateLoss["Calculate Loss"]
            updateParams["Update Parameters"]
        end
    end
    
    loadData --> createModel
    createModel --> configSampling
    configSampling --> TrainingLoop
    getBatch --> forwardPass
    forwardPass --> calculateLoss
    calculateLoss --> updateParams
    updateParams --> getBatch
```

Sources: [openke/data/PyTorchTrainDataLoader.py:247-356](), [openke/data/TrainDataLoader.py:222-229]()

## Summary

Negative sampling is a critical component of training knowledge graph embedding models. OpenKE provides a flexible and efficient implementation with various strategies:

1. Sampling modes (normal and cross sampling)
2. Bernoulli sampling for relation-specific head/tail corruption probabilities
3. Filtering to ensure generated negatives are truly invalid
4. Both PyTorch and C++ implementations for flexibility and performance

These strategies can be configured to optimize the training process for different knowledge graph structures and model architectures.

---

# Page: Knowledge Graph Embedding Models

# Knowledge Graph Embedding Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/train_analogy_WN18RR.py](examples/train_analogy_WN18RR.py)
- [examples/train_complex_WN18RR.py](examples/train_complex_WN18RR.py)
- [examples/train_distmult_WN18RR.py](examples/train_distmult_WN18RR.py)
- [examples/train_distmult_WN18RR_adv.py](examples/train_distmult_WN18RR_adv.py)
- [examples/train_rotate_WN18RR_adv.py](examples/train_rotate_WN18RR_adv.py)
- [examples/train_simple_WN18RR.py](examples/train_simple_WN18RR.py)
- [openke/module/model/HolE.py](openke/module/model/HolE.py)

</details>



This page provides a comprehensive overview of the knowledge graph embedding (KGE) models implemented in OpenKE. KGE models represent entities and relations in a knowledge graph as continuous vectors in low-dimensional space, enabling various tasks such as link prediction, entity classification, and knowledge graph completion. For information about training these models, see [Training and Evaluation](#4), and for details about the data loading system, see [Data System](#2).

## Introduction to Knowledge Graph Embedding

Knowledge graphs (KGs) store factual information as triplets in the form of (head entity, relation, tail entity), often denoted as (h, r, t). For example, (Barack Obama, presidentOf, United States) would be a triplet in a knowledge graph. Knowledge graph embedding projects these symbolic entities and relations into continuous vector spaces while preserving the structural information of the knowledge graph.

```mermaid
graph LR
    subgraph "Knowledge Graph"
        E1["Entity1"]
        E2["Entity2"]
        E3["Entity3"]
        E4["Entity4"]
        E1 -- "Relation1" --> E2
        E2 -- "Relation2" --> E3
        E1 -- "Relation3" --> E4
    end
    
    subgraph "Embedding Space"
        V1["Vector1"]
        V2["Vector2"]
        V3["Vector3"]
        V4["Vector4"]
        R1["Relation_Vector1"]
        R2["Relation_Vector2"]
        R3["Relation_Vector3"]
    end
    
    E1 -.-> V1
    E2 -.-> V2
    E3 -.-> V3
    E4 -.-> V4
```

Sources: [README.md:19-29]()

## Model Categories in OpenKE

OpenKE implements three main categories of knowledge graph embedding models:

```mermaid
graph TD
    subgraph "OpenKE Models"
        KGEModels["Knowledge Graph Embedding Models"]
        
        TransBased["Translation-based Models"]
        Bilinear["Bilinear Models"]
        ComplexSpace["Complex Space Models"]
        
        KGEModels --> TransBased
        KGEModels --> Bilinear
        KGEModels --> ComplexSpace
        
        TransBased --> TransE["TransE"]
        TransBased --> TransH["TransH"]
        TransBased --> TransR["TransR"]
        TransBased --> TransD["TransD"]
        
        Bilinear --> RESCAL["RESCAL"]
        Bilinear --> DistMult["DistMult"]
        Bilinear --> SimplE["SimplE"]
        Bilinear --> Analogy["Analogy"]
        
        ComplexSpace --> ComplEx["ComplEx"]
        ComplexSpace --> RotatE["RotatE"]
        ComplexSpace --> HolE["HolE"]
    end
```

Sources: [README.md:20-45]()

### 1. Translation-based Models

Translation-based models interpret relations as translations in the embedding space. For a valid triplet (h, r, t), these models try to ensure that h + r ≈ t.

#### TransE

TransE is the simplest translation model that embeds entities and relations in the same vector space. The scoring function is:

`f_r(h, t) = -||h + r - t||`

where h, r, and t are the embedding vectors for the head entity, relation, and tail entity respectively.

#### TransH

TransH projects entities onto relation-specific hyperplanes to better model complex relations (many-to-many, one-to-many, many-to-one). The scoring function is:

`f_r(h, t) = -||(h - w_r^T h w_r) + r - (t - w_r^T t w_r)||`

where w_r is the normal vector of the hyperplane.

#### TransR

TransR introduces separate spaces for entities and relations, with relation-specific projection matrices. The scoring function is:

`f_r(h, t) = -||M_r h + r - M_r t||`

where M_r is the projection matrix for relation r.

#### TransD

TransD simplifies TransR by using vectors instead of matrices for projection. The scoring function is:

`f_r(h, t) = -||(I + r_p h_p^T)h + r - (I + r_p t_p^T)t||`

where h_p, r_p, and t_p are projection vectors.

Sources: [README.md:20-29](), [README.md:32-35](), [README.md:39](), [README.md:43]()

### 2. Bilinear Models

Bilinear models use bilinear operations to model the interaction between entities through relations.

#### RESCAL

RESCAL uses a bilinear product between entity vectors with a relation-specific matrix. The scoring function is:

`f_r(h, t) = h^T M_r t`

where M_r is a matrix specific to relation r.

#### DistMult

DistMult is a simplified version of RESCAL where relation matrices are diagonal. The scoring function is:

`f_r(h, t) = h^T diag(r) t`

This simplification reduces the number of parameters but can only model symmetric relations.

```mermaid
graph LR
    subgraph "DistMult"
        H["Head Vector"]
        R["Relation Vector"]
        T["Tail Vector"]
        
        H --> ER["Element-wise Multiplication"]
        R --> ER
        T --> ER
        
        ER --> S["Sum"]
        S --> Score["Score"]
    end
```

Sources: [README.md:26](), [examples/train_distmult_WN18RR.py:24-28]()

#### SimplE

SimplE uses two embeddings for each entity and relation, considering both forward (h, r, t) and inverse (t, r^-1, h) relations. The scoring function is:

`f_r(h, t) = 0.5 * (h_1^T diag(r_1) t_2 + t_1^T diag(r_2) h_2)`

where h_1, h_2 are the two embeddings for head entity and t_1, t_2 are for tail entity.

Sources: [README.md:28](), [examples/train_simple_WN18RR.py:24-28]()

#### Analogy

Analogy combines the ideas of DistMult and ComplEx to handle analogical reasoning. It imposes constraints on the embedding matrices to model linear analogical relationships.

Sources: [README.md:26](), [examples/train_analogy_WN18RR.py:24-28]()

### 3. Complex Space Models

Complex space models use complex number embeddings to handle asymmetry in relations effectively.

#### ComplEx

ComplEx extends DistMult to the complex domain to handle asymmetrical relations. The scoring function is:

`f_r(h, t) = Re(h^T diag(r) t̄)`

where t̄ is the complex conjugate of t, and Re is the real part of a complex number.

```mermaid
graph TD
    subgraph "ComplEx"
        H["Head Vector (Complex)"]
        R["Relation Vector (Complex)"]
        T["Tail Vector (Complex)"]
        
        T --> Conj["Complex Conjugate"]
        
        H --> Mult["Complex Multiplication"]
        R --> Mult
        Conj --> Mult
        
        Mult --> Real["Real Part"]
        Real --> Score["Score"]
    end
```

Sources: [README.md:26](), [examples/train_complex_WN18RR.py:24-28]()

#### RotatE

RotatE defines relations as rotations in the complex plane, with entities as points in the complex space. The scoring function is:

`f_r(h, t) = -||h ○ r - t||`

where ○ represents Hadamard (element-wise) product in the complex space, effectively rotating h by r.

Sources: [README.md:29](), [examples/train_rotate_WN18RR_adv.py:24-30]()

#### HolE

HolE (Holographic Embeddings) uses circular correlation to model interactions between entities. The scoring function is:

`f_r(h, t) = r^T (h ⋆ t)`

where ⋆ represents circular correlation.

```mermaid
graph LR
    subgraph "HolE Model"
        H["Head Vector"]
        T["Tail Vector"]
        R["Relation Vector"]
        
        H --> FFT["Fast Fourier Transform"]
        T --> FFT2["Fast Fourier Transform"]
        
        FFT --> Conj["Complex Conjugate"]
        
        Conj --> Mult["Element-wise Multiplication"]
        FFT2 --> Mult
        
        Mult --> IFFT["Inverse FFT"]
        
        IFFT --> Dot["Dot Product"]
        R --> Dot
        
        Dot --> Score["Score"]
    end
```

Sources: [openke/module/model/HolE.py:7-102]()

## Model Implementation in OpenKE

All knowledge graph embedding models in OpenKE extend the base `Model` class and implement common methods:

```mermaid
classDiagram
    class Model {
        +__init__(ent_tot, rel_tot)
        +forward(data)
        +predict(data)
        +regularization(data)
    }
    
    class TransE {
        +__init__(ent_tot, rel_tot, dim, margin, epsilon)
        +_calc(h, t, r, mode)
        +forward(data)
        +regularization(data)
        +predict(data)
    }
    
    class DistMult {
        +__init__(ent_tot, rel_tot, dim)
        +_calc(h, t, r, mode)
        +forward(data)
        +regularization(data)
        +predict(data)
    }
    
    class ComplEx {
        +__init__(ent_tot, rel_tot, dim)
        +_calc(h, t, r, mode)
        +forward(data)
        +regularization(data)
        +predict(data)
    }
    
    class RotatE {
        +__init__(ent_tot, rel_tot, dim, margin, epsilon)
        +_calc(h, t, r, mode)
        +forward(data)
        +regularization(data)
        +predict(data)
    }
    
    Model <|-- TransE
    Model <|-- DistMult
    Model <|-- ComplEx
    Model <|-- RotatE
```

The key components of a model implementation include:

1. **Initialization**: Setting up entity and relation embeddings, often with dimension parameters
2. **Scoring Function**: Implemented in the `_calc` method, calculates how likely a triplet is to be true
3. **Forward Pass**: The `forward` method calls `_calc` with the appropriate inputs
4. **Regularization**: The `regularization` method implements regularization to prevent overfitting
5. **Prediction**: The `predict` method returns scores for evaluation

Sources: [openke/module/model/HolE.py:7-102]()

## Common Usage Pattern

All models follow a similar usage pattern in OpenKE:

```python
# 1. Initialize the model
model = ModelClass(
    ent_tot=train_dataloader.get_ent_tot(),
    rel_tot=train_dataloader.get_rel_tot(),
    dim=embedding_dimension,
    # other model-specific parameters
)

# 2. Define loss function and negative sampling
model = NegativeSampling(
    model=model, 
    loss=LossFunction(),
    batch_size=batch_size,
    regul_rate=regularization_rate
)

# 3. Train the model
trainer = Trainer(
    model=model, 
    data_loader=train_dataloader, 
    train_times=epochs, 
    alpha=learning_rate, 
    use_gpu=True
)
trainer.run()

# 4. Save model checkpoint
model.save_checkpoint('./checkpoint/model.ckpt')

# 5. Evaluate the model
tester = Tester(model=model, data_loader=test_dataloader, use_gpu=True)
tester.run_link_prediction(type_constrain=False)
```

Sources: [examples/train_complex_WN18RR.py:1-46](), [examples/train_distmult_WN18RR.py:1-47](), [examples/train_simple_WN18RR.py:1-47](), [examples/train_analogy_WN18RR.py:1-46](), [examples/train_rotate_WN18RR_adv.py:1-48](), [examples/train_distmult_WN18RR_adv.py:1-49]()

## Performance Comparison

OpenKE provides benchmark results for various models on standard datasets. Below is a comparison of model performance on WN18RR and FB15K237 datasets (Hits@10 metric):

| Model | WN18RR | FB15K237 |
|:-----:|:------:|:--------:|
| TransE | 0.512 | 0.476 |
| TransH | 0.507 | 0.490 |
| TransR | 0.519 | 0.511 |
| TransD | 0.508 | 0.487 |
| DistMult | 0.479 | 0.419 |
| ComplEx | 0.485 | 0.426 |
| RotatE | 0.549 | 0.479 |
| RotatE+adv | 0.565 | 0.522 |

RotatE with adversarial training achieves the best performance overall, while TransR shows strong performance with real-valued representations that can be more easily integrated with other neural network models.

Sources: [README.md:62-76]()

## Model Selection Guidelines

- **Translation-based models** (TransE, TransH, TransR, TransD): Good general-purpose models, with TransR particularly effective for complex relations.
- **Bilinear models** (DistMult, SimplE, Analogy): Computationally efficient, with DistMult being the simplest but limited to symmetric relations.
- **Complex space models** (ComplEx, RotatE, HolE): Most effective for asymmetric relations, with RotatE+adv achieving state-of-the-art performance.

For integration with other neural models (e.g., language models), TransR is recommended due to its real-valued representations and strong performance.

Sources: [README.md:76]()

---

# Page: Translation-based Models

# Translation-based Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/train_analogy_WN18RR.py](examples/train_analogy_WN18RR.py)
- [examples/train_complex_WN18RR.py](examples/train_complex_WN18RR.py)
- [examples/train_distmult_WN18RR.py](examples/train_distmult_WN18RR.py)
- [examples/train_distmult_WN18RR_adv.py](examples/train_distmult_WN18RR_adv.py)
- [examples/train_rotate_WN18RR_adv.py](examples/train_rotate_WN18RR_adv.py)
- [examples/train_simple_WN18RR.py](examples/train_simple_WN18RR.py)
- [openke/module/model/HolE.py](openke/module/model/HolE.py)

</details>



## Purpose and Scope

This document provides a detailed explanation of translation-based knowledge graph embedding models implemented in OpenKE. Translation-based models represent the pioneering family of knowledge graph embedding techniques that model relationships as translations in a vector space. This page covers TransE, TransH, TransR, and TransD, which are foundational models in the OpenKE toolkit. For information about other model families, see [Bilinear Models](#3.2) and [Complex Space Models](#3.3).

## Overview

Translation-based models operate on a simple yet powerful intuition: relationships in knowledge graphs can be modeled as translations (vector additions) in a continuous vector space. Given a knowledge graph triple (h, r, t), where h is the head entity, r is the relation, and t is the tail entity, translation-based models embed these elements so that:

h + r ≈ t

Where h, r, and t are vector representations.

## Core Concept of Translation-based Models

```mermaid
graph LR
    subgraph "Knowledge Graph Triple"
        h["Head Entity (h)"] --> add["+"]
        r["Relation Vector (r)"] --> add
        add --> approx["≈"]
        approx --> t["Tail Entity (t)"]
    end
```

Sources: README.md

## Model Family

### TransE

TransE is the original translation-based model that embeds entities and relations in the same semantic space. For a triple (h, r, t), TransE enforces that h + r ≈ t. 

The score function is defined as:
```
fr(h, t) = -||h + r - t||1/2
```

Where ||·||1/2 indicates L1 or L2 norm.

**Key characteristics:**
- Simple and computationally efficient
- All entities and relations share the same embedding space
- Struggles with one-to-many, many-to-one, and many-to-many relations

### TransH

TransH projects entity embeddings onto a relation-specific hyperplane before performing translation. This allows entities to have different representations depending on the relation.

The score function is:
```
fr(h, t) = -||(h - w_r^T h w_r) + d_r - (t - w_r^T t w_r)||2^2
```

Where w_r is the normal vector of the hyperplane and d_r is the translation vector on the hyperplane.

**Key characteristics:**
- Better handling of complex relations
- Relation-specific hyperplanes allow different entity representations
- More parameters than TransE

### TransR

TransR takes relation specificity further by projecting entities into completely different relation-specific spaces using a matrix transformation.

The score function is:
```
fr(h, t) = -||M_r h + r - M_r t||2^2
```

Where M_r is a projection matrix that transforms entity embeddings from entity space to relation space.

**Key characteristics:**
- Separate entity space and relation spaces
- Stronger expressive power for complex relations
- Higher computational complexity

### TransD

TransD simplifies TransR by using more dynamic, efficient projections based on both entity and relation vectors, reducing the number of parameters.

The score function is:
```
fr(h, t) = -||M_rh h + r - M_rt t||2^2
```

Where M_rh and M_rt are dynamically constructed projection matrices based on entity and relation projection vectors.

**Key characteristics:**
- More efficient than TransR
- Dynamic projection matrices
- Fewer parameters than TransR

Sources: README.md

## Comparison of Translation-based Models

```mermaid
graph TD
    subgraph "TransE"
        TE_h["Head Entity Vector"] --> TE_add["+"]
        TE_r["Relation Vector"] --> TE_add
        TE_add --> TE_approx["≈"]
        TE_approx --> TE_t["Tail Entity Vector"]
    end
    
    subgraph "TransH"
        TH_h["Head Entity Vector"] --> TH_proj_h["Project onto Relation Hyperplane"]
        TH_proj_h --> TH_add["+"]
        TH_r["Relation Vector"] --> TH_add
        TH_add --> TH_approx["≈"]
        TH_approx --> TH_proj_t["Projected Tail Vector"]
        TH_t["Tail Entity Vector"] --> TH_proj_t
    end
    
    subgraph "TransR"
        TR_h["Head Entity Vector"] --> TR_proj_h["Project with Matrix M_r"]
        TR_proj_h --> TR_add["+"]
        TR_r["Relation Vector"] --> TR_add
        TR_add --> TR_approx["≈"]
        TR_approx --> TR_proj_t["Projected Tail Vector"]
        TR_t["Tail Entity Vector"] --> TR_proj_t
    end
    
    subgraph "TransD"
        TD_h["Head Entity Vector"] --> TD_proj_h["Dynamic Projection Matrix"]
        TD_proj_h --> TD_add["+"]
        TD_r["Relation Vector"] --> TD_add
        TD_add --> TD_approx["≈"]
        TD_approx --> TD_proj_t["Projected Tail Vector"]
        TD_t["Tail Entity Vector"] --> TD_proj_t
    end
```

Sources: README.md

## Implementation in OpenKE

Translation-based models in OpenKE follow a common architecture:

```mermaid
graph TD
    subgraph "Model Base Class"
        base["Model\n(Base Class)"]
        init["__init__(ent_tot, rel_tot)\nInitialize model"]
        forward["forward(data)\nCompute score"]
        predict["predict(data)\nMake predictions"]
        regularization["regularization(data)\nRegularize embeddings"]
    end
    
    subgraph "Translation Models"
        transe["TransE"]
        transh["TransH"]
        transr["TransR"]
        transd["TransD"]
    end
    
    base --> transe & transh & transr & transd
    
    subgraph "Implementation Structure"
        ent_embed["Entity Embeddings\n(nn.Embedding)"]
        rel_embed["Relation Embeddings\n(nn.Embedding)"]
        calc["_calc(h, t, r, mode)\nScore calculation"]
        loss_func["Loss Function\n(MarginLoss/SoftplusLoss)"]
    end
    
    transe --> ent_embed & rel_embed & calc
    calc --> loss_func
```

Sources: README.md

Each model implements:
- Entity and relation embeddings as `nn.Embedding` layers
- A scoring function that computes the distance between translated head and tail entities
- Regularization methods to prevent overfitting
- Prediction functions for evaluation

## Usage in OpenKE

The following diagram illustrates how to use translation-based models in OpenKE:

```mermaid
flowchart TD
    subgraph "Data Loading"
        data_load["TrainDataLoader\nLoad training data"]
        test_load["TestDataLoader\nLoad test data"]
    end
    
    subgraph "Model Configuration"
        model_create["Initialize Model\n(e.g., TransE, TransR)"]
        model_params["Configure model parameters\n(dim, margin, etc.)"]
    end
    
    subgraph "Training Strategy"
        neg_sample["NegativeSampling\nGenerate negative samples"]
        loss_def["Define Loss Function\n(MarginLoss, SoftplusLoss)"]
    end
    
    subgraph "Training and Evaluation"
        trainer["Trainer\nOptimize model parameters"]
        save["save_checkpoint()\nSave trained model"]
        tester["Tester\nEvaluate model performance"]
        metrics["Link prediction metrics\n(Hits@N, MR, MRR)"]
    end
    
    data_load --> model_create
    model_create --> model_params
    model_params --> neg_sample
    neg_sample --> loss_def
    loss_def --> trainer
    trainer --> save
    save --> tester
    test_load --> tester
    tester --> metrics
```

Sources: examples/train_distmult_WN18RR.py, examples/train_complex_WN18RR.py, README.md

## Example: Training TransE Model

Below is a simplified example of how to train a TransE model in OpenKE:

```python
# 1. Load training data
train_dataloader = TrainDataLoader(
    in_path = "./benchmarks/FB15K237/", 
    batch_size = 1000,
    threads = 8,
    sampling_mode = "normal", 
    bern_flag = 1, 
    filter_flag = 1, 
    neg_ent = 25,
    neg_rel = 0
)

# 2. Define the TransE model
transe = TransE(
    ent_tot = train_dataloader.get_ent_tot(),
    rel_tot = train_dataloader.get_rel_tot(),
    dim = 200, 
    p_norm = 1, 
    norm_flag = True
)

# 3. Define the training strategy
model = NegativeSampling(
    model = transe, 
    loss = MarginLoss(margin = 5.0),
    batch_size = train_dataloader.get_batch_size()
)

# 4. Train the model
trainer = Trainer(
    model = model,
    data_loader = train_dataloader,
    train_times = 1000,
    alpha = 1.0,
    use_gpu = True
)
trainer.run()
```

Sources: README.md

## Performance Comparison

The performance of translation-based models on benchmark datasets as reported in the OpenKE README:

| Model  | WN18RR (Hits@10) | FB15K237 (Hits@10) |
|--------|------------------|-------------------|
| TransE | 0.512            | 0.476             |
| TransH | 0.507            | 0.490             |
| TransR | 0.519            | 0.511             |
| TransD | 0.508            | 0.487             |

TransR achieves the best performance among the translation-based models on both benchmarks. According to the README, while newer models like RotatE may perform better on some benchmarks, translation-based models like TransR produce real-valued representations that can be more easily integrated with other neural network models.

Sources: README.md:62-75

## Key Advantages and Limitations

### Advantages
- Intuitive geometric interpretation
- Efficient training and inference
- Effective for many types of knowledge graphs
- Real-valued embeddings that integrate well with other neural models

### Limitations
- Basic TransE struggles with complex relation patterns
- More advanced models (TransR, TransD) have higher computational complexity
- May not capture all semantic nuances of relations

## Conclusion

Translation-based models form the foundation of knowledge graph embedding techniques in OpenKE. From the simple but effective TransE to more sophisticated variants like TransR, these models provide powerful tools for representing knowledge graph information in continuous vector spaces. The OpenKE implementation makes these models readily accessible for various knowledge graph applications.

For more complex relation modeling, consider exploring other model families like [Bilinear Models](#3.2) or [Complex Space Models](#3.3), or investigate the integration capabilities described in [Knowledge-Plugin](https://github.com/THUNLP/Knowledge-Plugin).

Sources: README.md

---

# Page: Bilinear Models

# Bilinear Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/train_analogy_WN18RR.py](examples/train_analogy_WN18RR.py)
- [examples/train_complex_WN18RR.py](examples/train_complex_WN18RR.py)
- [examples/train_distmult_WN18RR.py](examples/train_distmult_WN18RR.py)
- [examples/train_distmult_WN18RR_adv.py](examples/train_distmult_WN18RR_adv.py)
- [examples/train_rotate_WN18RR_adv.py](examples/train_rotate_WN18RR_adv.py)
- [examples/train_simple_WN18RR.py](examples/train_simple_WN18RR.py)
- [openke/module/model/HolE.py](openke/module/model/HolE.py)

</details>



## Purpose and Scope

This page documents the bilinear knowledge graph embedding models implemented in OpenKE. Bilinear models represent entities and relations as vectors and use bilinear operations to score the plausibility of triples. In contrast to translation-based models (see [Translation-based Models](#3.1)), which model relations as translations from head to tail entities, bilinear models use multiplicative interactions between entity and relation embeddings.

## Overview of Bilinear Models

Bilinear models in OpenKE score knowledge graph triples (h,r,t) using some form of bilinear product between the head entity embedding (h), relation embedding (r), and tail entity embedding (t). The general form is:

```
score(h,r,t) = h^T × M_r × t
```

Where M_r is a relation-specific matrix or tensor, which may be simplified in different ways depending on the specific model.

```mermaid
graph TD
    subgraph "Bilinear Models in OpenKE"
        RESCAL["RESCAL"]
        DistMult["DistMult"]
        SimplE["SimplE"]
        Analogy["Analogy"]
    end
    
    KG["Knowledge Graph Triple (h,r,t)"] --> |"Input to"| BilinearScoring["Bilinear Scoring Function"]
    BilinearScoring --> |"Outputs"| Score["Triple Plausibility Score"]
    
    RESCAL --> |"Uses full matrix"| BilinearScoring
    DistMult --> |"Uses diagonal matrix"| BilinearScoring
    SimplE --> |"Uses two embeddings per entity"| BilinearScoring
    Analogy --> |"Uses block diagonal matrix"| BilinearScoring
```

Sources: README.md:25-29, examples/train_distmult_WN18RR.py, examples/train_simple_WN18RR.py, examples/train_analogy_WN18RR.py

## Model Architecture

The following diagram illustrates how bilinear models are structured in OpenKE's architecture:

```mermaid
classDiagram
    class Model {
        <<abstract>>
        +__init__(ent_tot, rel_tot)
        +forward(data)
        +predict(data)
        +regularization(data)
    }
    
    class BilinearModel {
        <<abstract>>
        +ent_embeddings: Embedding
        +rel_embeddings: Embedding
        +dim: int
        +_calc(h, t, r, mode)
        +forward(data)
        +regularization(data)
        +predict(data)
    }
    
    class RESCAL {
        +__init__(ent_tot, rel_tot, dim)
        +_calc(h, t, r, mode)
    }
    
    class DistMult {
        +__init__(ent_tot, rel_tot, dim)
        +_calc(h, t, r, mode)
    }
    
    class SimplE {
        +__init__(ent_tot, rel_tot, dim)
        +_calc(h, t, r, mode)
    }
    
    class Analogy {
        +__init__(ent_tot, rel_tot, dim)
        +_calc(h, t, r, mode)
    }
    
    Model <|-- BilinearModel
    BilinearModel <|-- RESCAL
    BilinearModel <|-- DistMult
    BilinearModel <|-- SimplE
    BilinearModel <|-- Analogy
```

Sources: openke/module/model/HolE.py:7-102, examples/train_distmult_WN18RR.py:23-28, examples/train_simple_WN18RR.py:23-28, examples/train_analogy_WN18RR.py:23-28

## Implemented Bilinear Models

### RESCAL

RESCAL is a tensor factorization approach that models each relation as a full matrix. It has the following scoring function:

```
score(h,r,t) = h^T × W_r × t
```

Where W_r is a full d×d matrix for each relation r, h and t are d-dimensional entity vectors.

RESCAL has high expressiveness but also has a high complexity of O(d²) per relation, which can lead to overfitting.

### DistMult

DistMult simplifies RESCAL by restricting the relation matrices to be diagonal:

```
score(h,r,t) = h^T diag(r) t = ∑_i h_i × r_i × t_i
```

Where r is the diagonal of the relation matrix. This reduces the parameter complexity to O(d) per relation.

```mermaid
graph LR
    subgraph "DistMult Triple Scoring"
        H["Head Vector (h)"] 
        R["Relation Vector (r)"]
        T["Tail Vector (t)"]
        
        H --- |"element-wise multiply"| R
        R --- |"element-wise multiply"| T
        
        H --> |"input to calculation"| Score["∑(h_i × r_i × t_i)"]
        R --> |"input to calculation"| Score
        T --> |"input to calculation"| Score
    end
```

Sources: examples/train_distmult_WN18RR.py:23-28, examples/train_distmult_WN18RR_adv.py:23-30

Implementation in OpenKE:

The DistMult model is typically initialized with parameters:
- `ent_tot`: Total number of entities in the knowledge graph
- `rel_tot`: Total number of relations in the knowledge graph
- `dim`: Dimension of the entity and relation embeddings

Example initialization:
```python
distmult = DistMult(
    ent_tot = train_dataloader.get_ent_tot(),
    rel_tot = train_dataloader.get_rel_tot(),
    dim = 200
)
```

DistMult is often trained with SoftplusLoss in standard settings or SigmoidLoss in adversarial settings.

### SimplE

SimplE extends DistMult by using two embeddings for each entity and relation:

```
score(h,r,t) = 1/2(h^T diag(r) t + t^T diag(r⁻¹) h)
```

Where r⁻¹ is the inverse of relation r.

```mermaid
graph TD
    subgraph "SimplE Model Structure"
        H["Head Embedding"] 
        T["Tail Embedding"]
        
        R["Relation Embedding"]
        R_inv["Inverse Relation Embedding"]
        
        H_prime["Head Embedding (2nd view)"]
        T_prime["Tail Embedding (2nd view)"]
        
        H --- |"interacts with"| R
        R --- |"interacts with"| T
        
        T_prime --- |"interacts with"| R_inv
        R_inv --- |"interacts with"| H_prime
        
        Average["Average of both directions"]
        
        H --> |"contributes to"| Forward["Forward Score"]
        R --> |"contributes to"| Forward
        T --> |"contributes to"| Forward
        
        T_prime --> |"contributes to"| Inverse["Inverse Score"]
        R_inv --> |"contributes to"| Inverse
        H_prime --> |"contributes to"| Inverse
        
        Forward --> Average
        Inverse --> Average
        
        Average --> |"final score"| Score["Triple Score"]
    end
```

Sources: examples/train_simple_WN18RR.py:23-28

Implementation in OpenKE:

The SimplE model is typically initialized with parameters similar to DistMult:
- `ent_tot`: Total number of entities
- `rel_tot`: Total number of relations
- `dim`: Dimension of embeddings

Example initialization:
```python
simple = SimplE(
    ent_tot = train_dataloader.get_ent_tot(),
    rel_tot = train_dataloader.get_rel_tot(),
    dim = 200
)
```

### Analogy

Analogy unifies several bilinear models by using a block diagonal structure for relation matrices with 2×2 blocks:

```
score(h,r,t) = h^T × W_r × t
```

Where W_r has a special block diagonal structure. This model can be seen as a combination of DistMult and ComplEx.

Sources: examples/train_analogy_WN18RR.py:23-28

Implementation in OpenKE:

The Analogy model is typically initialized with:
- `ent_tot`: Total number of entities
- `rel_tot`: Total number of relations
- `dim`: Dimension of embeddings

Example initialization:
```python
analogy = Analogy(
    ent_tot = train_dataloader.get_ent_tot(),
    rel_tot = train_dataloader.get_rel_tot(),
    dim = 200
)
```

## Training and Evaluation

Bilinear models in OpenKE are typically trained using the NegativeSampling strategy with either SoftplusLoss (standard) or SigmoidLoss (adversarial) as loss functions.

```mermaid
flowchart TD
    subgraph "Training Pipeline for Bilinear Models"
        DataLoader["TrainDataLoader"]
        ModelInit["Initialize Bilinear Model<br>(RESCAL, DistMult, SimplE, Analogy)"]
        LossFunc["Choose Loss Function<br>(SoftplusLoss or SigmoidLoss)"]
        NegSampling["NegativeSampling Strategy"]
        Trainer["Trainer Configuration"]
        
        DataLoader --> |"provides data"| NegSampling
        ModelInit --> |"model parameter"| NegSampling
        LossFunc --> |"loss parameter"| NegSampling
        NegSampling --> |"model parameter"| Trainer
        DataLoader --> |"data_loader parameter"| Trainer
        
        Trainer --> |"runs training"| TrainProcess["Training Process"]
        TrainProcess --> |"produces"| TrainedModel["Trained Model"]
        TrainedModel --> |"evaluated by"| Tester["Tester"]
        Tester --> |"produces"| Metrics["Evaluation Metrics<br>(Hits@10, MRR, etc.)"]
    end
```

Sources: examples/train_distmult_WN18RR.py:31-47, examples/train_simple_WN18RR.py:31-47, examples/train_analogy_WN18RR.py:31-46, examples/train_distmult_WN18RR_adv.py:33-48

A typical training setup for a bilinear model looks like:

```python
# Define the model
model = NegativeSampling(
    model = bilinear_model, 
    loss = SoftplusLoss(),
    batch_size = train_dataloader.get_batch_size(), 
    regul_rate = 1.0
)

# Train the model
trainer = Trainer(
    model = model, 
    data_loader = train_dataloader, 
    train_times = 2000, 
    alpha = 0.5, 
    use_gpu = True, 
    opt_method = "adagrad"
)
trainer.run()
```

For adversarial training:

```python
# Define the model with adversarial loss
model = NegativeSampling(
    model = bilinear_model, 
    loss = SigmoidLoss(adv_temperature = 0.5),
    batch_size = train_dataloader.get_batch_size(), 
    l3_regul_rate = 0.000005
)
```

## Comparison of Bilinear Models

| Model | Relation Representation | Complexity | Symmetry Handling | Key Features |
|-------|-------------------------|------------|-------------------|--------------|
| RESCAL | Full matrix | O(d²) | Can model any relation | High expressiveness but prone to overfitting |
| DistMult | Diagonal matrix | O(d) | Only symmetric relations | Efficient but limited expressiveness |
| SimplE | Two embeddings | O(d) | Both symmetric and asymmetric | Good balance of expressiveness and efficiency |
| Analogy | Block diagonal matrix | O(d) | Both symmetric and asymmetric | Unifies several bilinear approaches |

Sources: README.md:25-29, examples/train_distmult_WN18RR.py, examples/train_simple_WN18RR.py, examples/train_analogy_WN18RR.py

## Usage Examples

Here's a basic example of using the DistMult model in OpenKE:

```python
import openke
from openke.config import Trainer, Tester
from openke.module.model import DistMult
from openke.module.loss import SoftplusLoss
from openke.module.strategy import NegativeSampling
from openke.data import TrainDataLoader, TestDataLoader

# Load training data
train_dataloader = TrainDataLoader(
    in_path = "./benchmarks/WN18RR/", 
    nbatches = 100,
    threads = 8, 
    sampling_mode = "normal", 
    bern_flag = 1, 
    filter_flag = 1, 
    neg_ent = 25,
    neg_rel = 0
)

# Initialize DistMult model
distmult = DistMult(
    ent_tot = train_dataloader.get_ent_tot(),
    rel_tot = train_dataloader.get_rel_tot(),
    dim = 200
)

# Configure training with negative sampling
model = NegativeSampling(
    model = distmult, 
    loss = SoftplusLoss(),
    batch_size = train_dataloader.get_batch_size(), 
    regul_rate = 1.0
)

# Train the model
trainer = Trainer(
    model = model, 
    data_loader = train_dataloader, 
    train_times = 2000, 
    alpha = 0.5, 
    use_gpu = True, 
    opt_method = "adagrad"
)
trainer.run()
```

Sources: examples/train_distmult_WN18RR.py:1-47

## Mathematical Formulations

### DistMult
```
score(h,r,t) = <h, r, t> = ∑_i h_i × r_i × t_i
```

### RESCAL
```
score(h,r,t) = h^T × M_r × t
```
Where M_r is a d×d matrix for each relation r.

### SimplE
```
score(h,r,t) = 1/2(<h, r, t> + <t, r^(-1), h>)
```
Where r^(-1) is the inverse relation embedding.

### Analogy
```
score(h,r,t) = h^T × M_r × t
```
Where M_r has a block diagonal structure with 2×2 blocks.

## Comparison with Other Model Types

Bilinear models differ from translation-based models (see [Translation-based Models](#3.1)) and complex space models (see [Complex Space Models](#3.3)) in how they model relation-entity interactions:

```mermaid
graph TD
    subgraph "Knowledge Graph Embedding Models"
        subgraph "Translation-based Models"
            TransE["TransE: h + r ≈ t"]
            TransH["TransH: Projects entities onto relation-specific hyperplanes"]
            TransR["TransR: Maps entities to relation-specific spaces"]
        end
        
        subgraph "Bilinear Models"
            DistMult["DistMult: score(h,r,t) = Σ h_i × r_i × t_i"]
            RESCAL["RESCAL: score(h,r,t) = h^T × M_r × t"]
            SimplE["SimplE: Uses head/tail specific embeddings"]
            Analogy["Analogy: Block diagonal relation matrices"]
        end
        
        subgraph "Complex Space Models"
            ComplEx["ComplEx: Complex-valued embeddings"]
            RotatE["RotatE: Rotation in complex space"]
        end
    end
```

Sources: README.md:20-30

## Performance Considerations

From the README benchmark results, bilinear models show competitive performance on standard datasets. DistMult achieves a Hits@10 of 0.479 on WN18RR and 0.419 on FB15K237, while more complex models like RotatE generally perform better.

When choosing a bilinear model, consider:
1. **Dataset size**: For larger datasets, simpler models like DistMult may be preferred for efficiency
2. **Relation properties**: If your knowledge graph has many asymmetric relations, SimplE or Analogy may be better than DistMult
3. **Computational resources**: RESCAL is more computationally intensive than other bilinear models

Sources: README.md:64-74

---

# Page: Complex Space Models

# Complex Space Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/train_analogy_WN18RR.py](examples/train_analogy_WN18RR.py)
- [examples/train_complex_WN18RR.py](examples/train_complex_WN18RR.py)
- [examples/train_distmult_WN18RR.py](examples/train_distmult_WN18RR.py)
- [examples/train_distmult_WN18RR_adv.py](examples/train_distmult_WN18RR_adv.py)
- [examples/train_rotate_WN18RR_adv.py](examples/train_rotate_WN18RR_adv.py)
- [examples/train_simple_WN18RR.py](examples/train_simple_WN18RR.py)
- [openke/module/model/HolE.py](openke/module/model/HolE.py)

</details>



## Purpose and Scope

This document provides a technical overview of Complex Space Models implemented in OpenKE. Complex Space Models represent knowledge graph embeddings using complex-valued vectors, allowing them to capture asymmetric relations more effectively than many real-valued models. This document covers ComplEx, RotatE, and HolE models, their mathematical foundations, implementation details, and usage within OpenKE. For information about other model types, see [Translation-based Models](#3.1) and [Bilinear Models](#3.2).

## Introduction to Complex Space Models

Complex Space Models use complex-valued embeddings (with real and imaginary parts) to represent entities and relations in knowledge graphs. By leveraging complex vector spaces, these models can more naturally represent asymmetric relations while maintaining computational efficiency.

```mermaid
graph LR
    subgraph "Complex Space Models in OpenKE"
        ComplEx["ComplEx Model"]
        RotatE["RotatE Model"]
        HolE["HolE Model"]
    end
    
    subgraph "Mathematical Operations"
        ComplexMult["Complex Multiplication"]
        Rotation["Complex Rotation"]
        CCorrOp["Circular Correlation"]
    end
    
    ComplEx --- ComplexMult
    RotatE --- Rotation
    HolE --- CCorrOp
```

Sources: [openke/module/model/HolE.py:1-103](), [README.md:1-169]()

## Mathematical Foundations

Complex Space Models employ specific mathematical operations in complex vector spaces to model relationships between entities:

| Model | Mathematical Foundation | Key Operation |
|-------|--------------------------|---------------|
| ComplEx | Complex-valued embeddings with Hermitian dot product | Complex multiplication |
| RotatE | Rotation in complex vector space | Element-wise complex rotation |
| HolE | Circular correlation of real embeddings | Fast Fourier transforms |

### Mathematical Representation

When representing a knowledge graph triple (h, r, t) where h is the head entity, r is the relation, and t is the tail entity:

```mermaid
graph LR
    subgraph "Complex Space Representation"
        h["h ∈ ℂᵈ"]
        r["r ∈ ℂᵈ"]
        t["t ∈ ℂᵈ"]
        h --> r --> t
    end
```

Where ℂᵈ represents a d-dimensional complex space. Each model uses different scoring functions to measure the plausibility of triples.

Sources: [openke/module/model/HolE.py:1-103]()

## Models Implemented in OpenKE

### ComplEx Model

ComplEx (Complex Embeddings) represents entities and relations as vectors in complex space. The scoring function is based on the Hermitian dot product between complex vectors:

```mermaid
graph TD
    subgraph "ComplEx Model"
        h["Head Entity\nh ∈ ℂᵈ"]
        r["Relation\nr ∈ ℂᵈ"]
        t["Tail Entity\nt ∈ ℂᵈ"]
        score["Score = Re(⟨h,r,t̄⟩)"]
    end
    
    h --> score
    r --> score
    t --> score
```

Where t̄ is the complex conjugate of t, and Re(x) extracts the real part of x.

Sources: [examples/train_complex_WN18RR.py:1-46]()

### RotatE Model

RotatE represents relations as rotations in complex vector space, modeling relational patterns such as symmetry, inversion, and composition:

```mermaid
graph TD
    subgraph "RotatE Model"
        h["Head Entity\nh ∈ ℂᵈ"]
        r["Relation (rotation)\nr ∈ ℂᵈ, |rᵢ|=1"]
        t["Tail Entity\nt ∈ ℂᵈ"]
        op["h ○ r = t"]
        dist["Distance = ||h ○ r - t||"]
    end
    
    h --> op
    r --> op
    op --> dist
    t --> dist
```

Where ○ represents element-wise complex multiplication, which performs rotation in the complex plane.

Sources: [examples/train_rotate_WN18RR_adv.py:1-48]()

### HolE Model

HolE (Holographic Embeddings) uses circular correlation to model interactions between entities:

```mermaid
graph TD
    subgraph "HolE Model"
        h["Head Entity\nh ∈ ℝᵈ"]
        t["Tail Entity\nt ∈ ℝᵈ"]
        r["Relation\nr ∈ ℝᵈ"]
        ccorr["Circular Correlation\nh ⋆ t"]
        score["Score = rᵀ(h ⋆ t)"]
    end
    
    h --> ccorr
    t --> ccorr
    ccorr --> score
    r --> score
```

Where ⋆ represents the circular correlation operation implemented using Fast Fourier Transforms.

Sources: [openke/module/model/HolE.py:1-103]()

## Implementation Details

### HolE Implementation

The HolE model is implemented with circular correlation using Fast Fourier Transforms. Key components include:

1. **Circular Correlation**: Implemented via FFT for efficiency
2. **Complex Operations**: 
   - `_conj`: Computes complex conjugate
   - `_real`/`_imag`: Extract real and imaginary parts
   - `_mul`: Complex multiplication
   - `_ccorr`: Circular correlation via FFT

The core calculation for scoring a triple (h, r, t) is implemented as:

```
score = (circular_correlation(h, t) * r).sum()
```

Sources: [openke/module/model/HolE.py:36-74]()

### ComplEx Implementation

ComplEx uses complex-valued entity and relation embeddings, with a scoring function that computes the real part of a complex trilinear product.

Sources: [examples/train_complex_WN18RR.py:1-46]()

### RotatE Implementation

RotatE represents each relation as a rotation in complex space. The model uses adversarial training for better performance as shown in the example script.

Sources: [examples/train_rotate_WN18RR_adv.py:1-48]()

## Usage Examples

### Training ComplEx Model

```python
# Define the model
complEx = ComplEx(
    ent_tot = train_dataloader.get_ent_tot(),
    rel_tot = train_dataloader.get_rel_tot(),
    dim = 200
)

# Define the loss function
model = NegativeSampling(
    model = complEx, 
    loss = SoftplusLoss(),
    batch_size = train_dataloader.get_batch_size(), 
    regul_rate = 1.0
)

# Train the model
trainer = Trainer(model = model, 
                  data_loader = train_dataloader, 
                  train_times = 2000, 
                  alpha = 0.5, 
                  use_gpu = True, 
                  opt_method = "adagrad")
```

Sources: [examples/train_complex_WN18RR.py:23-40]()

### Training RotatE with Adversarial Learning

```python
# Define the model
rotate = RotatE(
    ent_tot = train_dataloader.get_ent_tot(),
    rel_tot = train_dataloader.get_rel_tot(),
    dim = 1024,
    margin = 6.0,
    epsilon = 2.0,
)

# Define the loss function with adversarial temperature
model = NegativeSampling(
    model = rotate, 
    loss = SigmoidLoss(adv_temperature = 2),
    batch_size = train_dataloader.get_batch_size(), 
    regul_rate = 0.0
)
```

Sources: [examples/train_rotate_WN18RR_adv.py:23-38]()

## Integration with OpenKE Architecture

Complex Space Models are integrated into the OpenKE architecture like other model types:

```mermaid
graph TD
    subgraph "OpenKE Framework"
        Models["Knowledge Graph Embedding Models"]
        DataLoader["Data Loading System"]
        Training["Training System"]
    end
    
    subgraph "Complex Space Models"
        ComplEx["ComplEx"]
        RotatE["RotatE"]
        HolE["HolE"]
    end
    
    subgraph "Training Components"
        NegSampling["Negative Sampling"]
        Loss["Loss Functions"]
        Evaluation["Evaluation Metrics"]
    end
    
    Models --> ComplEx
    Models --> RotatE
    Models --> HolE
    
    ComplEx --> NegSampling
    RotatE --> NegSampling
    HolE --> NegSampling
    
    NegSampling --> Loss
    Loss --> Training
    Training --> Evaluation
    
    DataLoader -.-> Training
```

Sources: [README.md:20-29](), [examples/train_complex_WN18RR.py:1-46](), [examples/train_rotate_WN18RR_adv.py:1-48]()

## Performance Comparison

According to the README, RotatE with adversarial training achieves the best performance among all models on link prediction tasks for WN18RR and FB15K237 datasets:

| Model | WN18RR (Hits@10) | FB15K237 (Hits@10) |
|-------|------------------|-------------------|
| ComplEx | 0.485 | 0.426 |
| RotatE | 0.549 | 0.479 |
| RotatE + adv | 0.565 | 0.522 |

Complex Space Models, particularly RotatE with adversarial learning, demonstrate superior performance for knowledge graph embedding tasks compared to many real-valued models.

Sources: [README.md:60-76]()

---

# Page: Training and Evaluation

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/train_analogy_WN18RR.py](examples/train_analogy_WN18RR.py)
- [examples/train_complex_WN18RR.py](examples/train_complex_WN18RR.py)
- [examples/train_distmult_WN18RR.py](examples/train_distmult_WN18RR.py)
- [examples/train_distmult_WN18RR_adv.py](examples/train_distmult_WN18RR_adv.py)
- [examples/train_rotate_WN18RR_adv.py](examples/train_rotate_WN18RR_adv.py)
- [examples/train_simple_WN18RR.py](examples/train_simple_WN18RR.py)
- [openke/module/model/HolE.py](openke/module/model/HolE.py)

</details>



This document explains how to train knowledge graph embedding models and evaluate their performance using OpenKE. This page covers the training pipeline, evaluation methodology, and performance metrics used for knowledge graph embedding tasks. For information about specific models, see [Knowledge Graph Embedding Models](#3).

## Overview of Training and Evaluation Process

OpenKE provides a complete framework for training and evaluating knowledge graph embedding models. The process follows these main steps:

1. Data loading for training and testing
2. Model definition and initialization
3. Loss function and optimization strategy configuration
4. Model training
5. Model evaluation using link prediction

```mermaid
flowchart LR
    DataLoad["Data Loading"] --> ModelInit["Model Initialization"]
    ModelInit --> LossConfig["Loss Configuration"]
    LossConfig --> Training["Training Process"]
    Training --> Checkpoint["Save Checkpoint"]
    Checkpoint --> LoadModel["Load Model"]
    LoadModel --> Evaluation["Evaluation"]
    Evaluation --> Metrics["Performance Metrics"]
```

Sources: [examples/train_rotate_WN18RR_adv.py](), [examples/train_simple_WN18RR.py](), [examples/train_distmult_WN18RR.py]()

## Training Pipeline

The training pipeline in OpenKE provides a standardized approach to train various knowledge graph embedding models with different loss functions and optimization strategies.

```mermaid
flowchart TD
    subgraph DataLoading ["Data Loading"]
        TrainDataLoader["TrainDataLoader"]
        train_data["train2id.txt"]
        entity_data["entity2id.txt"]
        relation_data["relation2id.txt"]
        
        train_data --> TrainDataLoader
        entity_data --> TrainDataLoader
        relation_data --> TrainDataLoader
    end
    
    subgraph ModelDefinition ["Model Definition"]
        ModelClass["Model (TransE, RotatE, etc.)"]
        ent_tot["Entity Count"]
        rel_tot["Relation Count"]
        dim["Embedding Dimension"]
        other_params["Other Model Params"]
        
        ent_tot --> ModelClass
        rel_tot --> ModelClass
        dim --> ModelClass
        other_params --> ModelClass
    end
    
    subgraph LossStrategy ["Loss & Strategy"]
        Loss["Loss Function"]
        Strategy["NegativeSampling Strategy"]
        
        ModelClass --> Strategy
        Loss --> Strategy
    end
    
    subgraph Training ["Training Configuration"]
        Trainer["Trainer Class"]
        train_times["Training Epochs"]
        alpha["Learning Rate"]
        optimizer["Optimizer (adam, adagrad)"]
        
        Strategy --> Trainer
        TrainDataLoader --> Trainer
        train_times --> Trainer
        alpha --> Trainer
        optimizer --> Trainer
    end
    
    Training --> SaveModel["Save Model Checkpoint"]
```

Sources: [examples/train_rotate_WN18RR_adv.py:8-43](), [examples/train_simple_WN18RR.py:8-42](), [examples/train_complex_WN18RR.py:8-41]()

### Data Loading

The training process begins with loading the knowledge graph dataset using the `TrainDataLoader` class. This class processes the dataset files and prepares the data for training.

```python
train_dataloader = TrainDataLoader(
    in_path = "./benchmarks/WN18RR/", 
    batch_size = 2000,
    threads = 8,
    sampling_mode = "cross", 
    bern_flag = 0, 
    filter_flag = 1, 
    neg_ent = 64,
    neg_rel = 0
)
```

Key parameters of `TrainDataLoader`:
- `in_path`: Path to the dataset directory
- `batch_size`: Number of triples in each batch
- `threads`: Number of threads for data loading
- `sampling_mode`: Method for sampling ("normal" or "cross")
- `bern_flag`: Whether to use Bernoulli sampling
- `filter_flag`: Whether to filter known valid triples during negative sampling
- `neg_ent`: Number of negative entity samples per positive triple
- `neg_rel`: Number of negative relation samples per positive triple

Sources: [examples/train_rotate_WN18RR_adv.py:8-18](), [examples/train_simple_WN18RR.py:8-18]()

### Model Initialization

After loading the data, the next step is to initialize the knowledge graph embedding model. OpenKE supports various models including TransE, TransR, DistMult, ComplEx, RotatE, etc.

Example of initializing a RotatE model:

```python
rotate = RotatE(
    ent_tot = train_dataloader.get_ent_tot(),
    rel_tot = train_dataloader.get_rel_tot(),
    dim = 1024,
    margin = 6.0,
    epsilon = 2.0,
)
```

Common parameters for model initialization:
- `ent_tot`: Total number of entities
- `rel_tot`: Total number of relations
- `dim`: Dimension of embeddings
- `margin`: Margin value for some loss functions
- `epsilon`: Epsilon parameter for some loss functions

Sources: [examples/train_rotate_WN18RR_adv.py:23-30](), [examples/train_simple_WN18RR.py:23-28](), [examples/train_distmult_WN18RR.py:23-28]()

### Loss Functions and Optimization Strategies

OpenKE provides several loss functions and optimization strategies to train knowledge graph embedding models effectively.

Common loss functions:
- `SigmoidLoss`: Sigmoid-based loss function, supports adversarial negative sampling
- `SoftplusLoss`: Softplus-based loss function
- `MarginLoss`: Margin-based ranking loss function

The `NegativeSampling` strategy wraps the model and loss function together:

```python
model = NegativeSampling(
    model = rotate, 
    loss = SigmoidLoss(adv_temperature = 2),
    batch_size = train_dataloader.get_batch_size(), 
    regul_rate = 0.0
)
```

Key parameters:
- `model`: The knowledge graph embedding model
- `loss`: The loss function
- `batch_size`: Batch size for training
- `regul_rate`: Regularization rate for L2 regularization
- `l3_regul_rate`: Regularization rate for L3 regularization (used in some models)

Sources: [examples/train_rotate_WN18RR_adv.py:32-38](), [examples/train_distmult_WN18RR_adv.py:32-38](), [examples/train_simple_WN18RR.py:31-36]()

### Training Process

The training process is managed by the `Trainer` class, which handles the optimization and training loop:

```python
trainer = Trainer(
    model = model, 
    data_loader = train_dataloader, 
    train_times = 6000, 
    alpha = 2e-5, 
    use_gpu = True, 
    opt_method = "adam"
)
trainer.run()
model.save_checkpoint('./checkpoint/model.ckpt')
```

Key parameters:
- `model`: The wrapped model with negative sampling strategy
- `data_loader`: The training data loader
- `train_times`: Number of training epochs
- `alpha`: Learning rate
- `use_gpu`: Whether to use GPU for training
- `opt_method`: Optimization method ("adam", "adagrad", "sgd", etc.)

Sources: [examples/train_rotate_WN18RR_adv.py:41-43](), [examples/train_complex_WN18RR.py:39-41](), [examples/train_distmult_WN18RR_adv.py:41-43]()

## Evaluation Methodology

OpenKE evaluates knowledge graph embedding models using the link prediction task. This section explains the evaluation process and metrics used.

```mermaid
flowchart TD
    subgraph DataLoading ["Test Data Loading"]
        TestDataLoader["TestDataLoader"]
        test_data["test2id.txt"]
        entity_data["entity2id.txt"]
        relation_data["relation2id.txt"]
        
        test_data --> TestDataLoader
        entity_data --> TestDataLoader
        relation_data --> TestDataLoader
    end
    
    subgraph ModelLoading ["Model Loading"]
        LoadModel["Load Model Checkpoint"]
        ModelClass["Model (TransE, RotatE, etc.)"]
        
        LoadModel --> ModelClass
    end
    
    subgraph Evaluation ["Evaluation Configuration"]
        Tester["Tester Class"]
        type_constrain["Type Constraint Option"]
        
        ModelClass --> Tester
        TestDataLoader --> Tester
        type_constrain --> Tester
    end
    
    subgraph Metrics ["Evaluation Metrics"]
        link_prediction["run_link_prediction()"]
        hits10["Hits@10"]
        hits3["Hits@3"]
        hits1["Hits@1"]
        mr["Mean Rank (MR)"]
        mrr["Mean Reciprocal Rank (MRR)"]
        
        Tester --> link_prediction
        link_prediction --> hits10
        link_prediction --> hits3
        link_prediction --> hits1
        link_prediction --> mr
        link_prediction --> mrr
    end
```

Sources: [examples/train_rotate_WN18RR_adv.py:45-48](), [examples/train_simple_WN18RR.py:44-47](), [README.md:47-58]()

### Link Prediction Task

The link prediction task evaluates a model's ability to predict missing entities in a triple. For each test triple (h, r, t), the evaluation procedure:

1. Replaces the head entity h with every entity in the knowledge graph
2. Computes scores for all corrupted triples (h', r, t)
3. Ranks the entities based on the scores
4. Gets the rank of the correct entity h
5. Repeats the procedure for the tail entity t

```mermaid
flowchart TD
    original_triplet["Original Triplet (h,r,t)"]
    
    subgraph HeadPrediction ["Head Prediction"]
        corrupt_head["Replace Head with All Entities"]
        score_head["Score All Corrupted Triples"]
        rank_head["Rank Scores"]
        get_position_head["Get Position of Original Triple"]
    end
    
    subgraph TailPrediction ["Tail Prediction"]
        corrupt_tail["Replace Tail with All Entities"]
        score_tail["Score All Corrupted Triples"]
        rank_tail["Rank Scores"]
        get_position_tail["Get Position of Original Triple"]
    end
    
    subgraph FilteredSetting ["Filtered Setting"]
        remove_known["Remove Known Triples from Ranking"]
    end
    
    subgraph TypeConstraint ["Type Constraint"]
        use_limited_entities["Use Limited Entity Set Based on Relation"]
    end
    
    subgraph Metrics ["Calculate Metrics"]
        hits10["Hits@10"]
        hits3["Hits@3"]
        hits1["Hits@1"]
        mr["Mean Rank (MR)"]
        mrr["Mean Reciprocal Rank (MRR)"]
    end
    
    original_triplet --> HeadPrediction
    original_triplet --> TailPrediction
    corrupt_head --> score_head
    score_head --> rank_head
    rank_head --> get_position_head
    corrupt_tail --> score_tail
    score_tail --> rank_tail
    rank_tail --> get_position_tail
    FilteredSetting --> rank_head
    FilteredSetting --> rank_tail
    TypeConstraint --> corrupt_head
    TypeConstraint --> corrupt_tail
    get_position_head --> Metrics
    get_position_tail --> Metrics
```

Sources: [README.md:51-53]()

### Evaluation in OpenKE

Evaluation in OpenKE is performed using the `TestDataLoader` and `Tester` classes:

```python
test_dataloader = TestDataLoader("./benchmarks/WN18RR/", "link")
model.load_checkpoint('./checkpoint/model.ckpt')
tester = Tester(model = model, data_loader = test_dataloader, use_gpu = True)
tester.run_link_prediction(type_constrain = False)
```

Key parameters:
- `model`: The knowledge graph embedding model
- `data_loader`: The test data loader
- `use_gpu`: Whether to use GPU for evaluation
- `type_constrain`: Whether to use type constraints during evaluation

Sources: [examples/train_rotate_WN18RR_adv.py:45-48](), [examples/train_distmult_WN18RR.py:44-47]()

### Evaluation Metrics

OpenKE reports the following evaluation metrics for link prediction:

| Metric | Description |
|--------|-------------|
| Hits@10 | Proportion of correct entities ranked in the top 10 |
| Hits@3 | Proportion of correct entities ranked in the top 3 |
| Hits@1 | Proportion of correct entities ranked in the top 1 (equivalent to accuracy) |
| MR | Mean Rank - average rank of correct entities |
| MRR | Mean Reciprocal Rank - average of reciprocal ranks (1/rank) of correct entities |

All metrics are reported under two settings:
- **Raw**: All corrupted triples are considered in ranking
- **Filter**: Corrupted triples that appear in training, validation, or test sets are removed from ranking

Sources: [README.md:52-54]()

### Type Constraint

For large knowledge graphs with many entities, evaluating all possible entity replacements can be computationally expensive. OpenKE supports "type constraint" setting, which limits the entities used for corruption based on their relation types.

The type constraints are specified in the `type_constrain.txt` file, which defines valid head and tail entity types for each relation. This approach significantly reduces the computational cost while maintaining the evaluation quality.

To use type constraints during evaluation:

```python
tester.run_link_prediction(type_constrain = True)
```

Sources: [README.md:58-59]()

## Performance Benchmarks

OpenKE has been used to implement and evaluate many knowledge graph embedding models on standard datasets. The table below shows the performance (Hits@10 filtered) of different models on WN18RR and FB15K237 datasets:

| Model | WN18RR | FB15K237 |
|-------|--------|----------|
| TransE | 0.512 | 0.476 |
| TransH | 0.507 | 0.490 |
| TransR | 0.519 | 0.511 |
| TransD | 0.508 | 0.487 |
| DistMult | 0.479 | 0.419 |
| ComplEx | 0.485 | 0.426 |
| RotatE | 0.549 | 0.479 |
| RotatE+adv | 0.565 | 0.522 |

The results show that RotatE with adversarial negative sampling achieves the best performance, followed by TransR.

Sources: [README.md:60-76]()

## Example Usage

Below is a complete example of training and evaluating the RotatE model with adversarial negative sampling on the WN18RR dataset:

```python
# Import necessary modules
import openke
from openke.config import Trainer, Tester
from openke.module.model import RotatE
from openke.module.loss import SigmoidLoss
from openke.module.strategy import NegativeSampling
from openke.data import TrainDataLoader, TestDataLoader

# Load training data
train_dataloader = TrainDataLoader(
    in_path = "./benchmarks/WN18RR/", 
    batch_size = 2000,
    threads = 8,
    sampling_mode = "cross", 
    bern_flag = 0, 
    filter_flag = 1, 
    neg_ent = 64,
    neg_rel = 0
)

# Load test data
test_dataloader = TestDataLoader("./benchmarks/WN18RR/", "link")

# Define the RotatE model
rotate = RotatE(
    ent_tot = train_dataloader.get_ent_tot(),
    rel_tot = train_dataloader.get_rel_tot(),
    dim = 1024,
    margin = 6.0,
    epsilon = 2.0,
)

# Define the loss function with adversarial negative sampling
model = NegativeSampling(
    model = rotate, 
    loss = SigmoidLoss(adv_temperature = 2),
    batch_size = train_dataloader.get_batch_size(), 
    regul_rate = 0.0
)

# Train the model
trainer = Trainer(
    model = model, 
    data_loader = train_dataloader, 
    train_times = 6000, 
    alpha = 2e-5, 
    use_gpu = True, 
    opt_method = "adam"
)
trainer.run()
rotate.save_checkpoint('./checkpoint/rotate.ckpt')

# Evaluate the model
rotate.load_checkpoint('./checkpoint/rotate.ckpt')
tester = Tester(model = rotate, data_loader = test_dataloader, use_gpu = True)
tester.run_link_prediction(type_constrain = False)
```

Sources: [examples/train_rotate_WN18RR_adv.py]()

## Best Practices

Here are some best practices for training and evaluating knowledge graph embedding models using OpenKE:

1. **Model Selection**: Choose the appropriate model based on your knowledge graph characteristics. For example:
   - TransE/TransH work well for simple relations
   - TransR/TransD work better for complex relations
   - RotatE performs well on datasets with various relation patterns

2. **Hyperparameter Tuning**:
   - Embedding dimension: Higher dimensions often yield better performance but require more resources
   - Learning rate: Typically in the range of 0.001 to 0.00001
   - Batch size: Larger batch sizes make training more stable but require more memory
   - Training epochs: Depends on the dataset size and model complexity

3. **Negative Sampling**:
   - Adversarial negative sampling often improves performance for complex models
   - The number of negative samples (neg_ent) significantly affects model performance
   - Filter_flag=1 is recommended to filter known valid triples during negative sampling

4. **Regularization**:
   - L2 regularization (regul_rate) helps prevent overfitting
   - L3 regularization (l3_regul_rate) is useful for some models like ComplEx

5. **Evaluation**:
   - Always use the filtered setting for reporting final results
   - Consider using type constraint for large knowledge graphs
   - Compare multiple metrics (Hits@1, Hits@10, MRR) for a comprehensive evaluation

Sources: [examples/train_distmult_WN18RR_adv.py](), [examples/train_complex_WN18RR.py](), [examples/train_distmult_WN18RR.py](), [examples/train_rotate_WN18RR_adv.py]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/train_analogy_WN18RR.py](examples/train_analogy_WN18RR.py)
- [examples/train_complex_WN18RR.py](examples/train_complex_WN18RR.py)
- [examples/train_distmult_WN18RR.py](examples/train_distmult_WN18RR.py)
- [examples/train_distmult_WN18RR_adv.py](examples/train_distmult_WN18RR_adv.py)
- [examples/train_rotate_WN18RR_adv.py](examples/train_rotate_WN18RR_adv.py)
- [examples/train_simple_WN18RR.py](examples/train_simple_WN18RR.py)
- [openke/base/Base.cpp](openke/base/Base.cpp)
- [openke/base/Reader.h](openke/base/Reader.h)
- [openke/base/Setting.h](openke/base/Setting.h)
- [openke/data/PyTorchTrainDataLoader.py](openke/data/PyTorchTrainDataLoader.py)
- [openke/data/TrainDataLoader.py](openke/data/TrainDataLoader.py)
- [openke/module/model/HolE.py](openke/module/model/HolE.py)

</details>



## Purpose and Scope

This document explains the training pipeline in OpenKE, from data loading through model initialization to optimization and evaluation. It covers how to configure, train, and monitor knowledge graph embedding models. For information about specific models and their implementations, see [Knowledge Graph Embedding Models](#3). For details about data loading systems, see [Data System](#2).

## Overview of the Training Pipeline

The OpenKE training pipeline follows a modular design that allows for flexible configuration of different components. The pipeline integrates data loading, model definition, loss function selection, optimization strategy, and training loop execution.

```mermaid
flowchart TD
    subgraph DataLoading ["1. Data Loading"]
        TrainDataLoader["TrainDataLoader/PyTorchTrainDataLoader"]
        NegativeSampling["Negative Sampling"]
    end
    
    subgraph ModelDefinition ["2. Model Definition"]
        ModelClass["Model Class (TransE, RotatE, etc.)"]
        ModelParams["Model Parameters"]
    end
    
    subgraph LossFunction ["3. Loss Function"]
        LossClass["Loss Class (SigmoidLoss, SoftplusLoss, etc.)"]
        RegularizationTerm["Regularization Term"]
    end
    
    subgraph Training ["4. Training Loop"]
        Optimizer["Optimizer (SGD, Adam, Adagrad)"]
        TrainingLoop["Training Loop"]
        ModelUpdate["Model Update"]
        Checkpointing["Model Checkpointing"]
    end
    
    subgraph Evaluation ["5. Evaluation"]
        LinkPrediction["Link Prediction"]
        MetricsCalculation["Metrics Calculation"]
    end
    
    DataLoading --> ModelDefinition
    ModelDefinition --> LossFunction
    LossFunction --> Training
    Training --> Evaluation
```

Sources: [examples/train_rotate_WN18RR_adv.py](), [examples/train_distmult_WN18RR.py](), [examples/train_complex_WN18RR.py]()

## Data Loading Configuration

The first step in the training pipeline is configuring the data loader to read and process knowledge graph triples.

### Data Loader Selection

OpenKE provides two data loader implementations:

1. **C++ Backend Loader (`TrainDataLoader`)**: Optimized for performance using C++ for data loading and sampling
2. **PyTorch Loader (`PyTorchTrainDataLoader`)**: Pure Python implementation using PyTorch's data loading utilities

```mermaid
flowchart LR
    subgraph DataLoaders ["Data Loaders"]
        direction TB
        CppLoader["TrainDataLoader (C++)"]
        PyTorchLoader["PyTorchTrainDataLoader (PyTorch)"]
    end
    
    subgraph DataFiles ["Data Files"]
        direction TB
        Train["train2id.txt"]
        Entity["entity2id.txt"] 
        Relation["relation2id.txt"]
    end
    
    subgraph Sampling ["Sampling Methods"]
        direction TB
        Normal["Normal Sampling"]
        Cross["Cross Sampling"]
        Bern["Bernoulli Sampling"]
    end
    
    DataFiles --> DataLoaders
    DataLoaders --> Sampling
```

Sources: [openke/data/TrainDataLoader.py:25-49](), [openke/data/PyTorchTrainDataLoader.py:247-290]()

### Data Loader Configuration Parameters

Both data loaders share similar configuration parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `in_path` | Path to directory containing dataset files | Required |
| `batch_size` | Number of triples per batch | Required (or specify `nbatches`) |
| `nbatches` | Number of batches per epoch | Required (or specify `batch_size`) |
| `threads` | Number of worker threads for data loading | 8 |
| `sampling_mode` | Sampling strategy ("normal" or "cross") | "normal" |
| `bern_flag` | Whether to use Bernoulli sampling | False |
| `filter_flag` | Whether to filter existing triples during negative sampling | True |
| `neg_ent` | Number of negative entity samples per positive triple | 1 |
| `neg_rel` | Number of negative relation samples per positive triple | 0 |

Example configuration:

```python
train_dataloader = TrainDataLoader(
    in_path = "./benchmarks/WN18RR/", 
    batch_size = 2000,
    threads = 8,
    sampling_mode = "cross", 
    bern_flag = 0, 
    filter_flag = 1, 
    neg_ent = 64,
    neg_rel = 0
)
```

Sources: [openke/data/TrainDataLoader.py:27-74](), [openke/data/PyTorchTrainDataLoader.py:249-290](), [examples/train_rotate_WN18RR_adv.py:9-18]()

## Negative Sampling

Negative sampling is a critical component of the training pipeline. It generates corrupted triples (negative examples) for contrastive learning.

### Sampling Modes

OpenKE supports two main sampling modes:

1. **Normal Sampling**: Randomly corrupts either the head or tail entity based on the Bernoulli distribution
2. **Cross Sampling**: Alternates between corrupting all heads and all tails across batches

For both C++ and PyTorch backends, the sampling process involves:
1. Starting with positive triples (h,r,t)
2. Creating negative triples by replacing either h or t with random entities
3. Optionally filtering out existing triples from the negative samples

```mermaid
flowchart TD
    subgraph NormalSampling ["Normal Sampling"]
        direction LR
        Triple["(h,r,t)"] --> BernoulliChoice["Bernoulli Choice"]
        BernoulliChoice -->|"p = right_mean/(right_mean+left_mean)"| HeadCorruption["Corrupt Head: (h',r,t)"]
        BernoulliChoice -->|"1-p"| TailCorruption["Corrupt Tail: (h,r,t')"]
    end
    
    subgraph CrossSampling ["Cross Sampling"]
        direction TB
        Batch1["Batch 1"] --> HeadBatch["Head Batch: (h',r,t)"]
        Batch2["Batch 2"] --> TailBatch["Tail Batch: (h,r,t')"]
    end
```

Sources: [openke/base/Base.cpp:78-197](), [openke/data/PyTorchTrainDataLoader.py:42-96]()

## Model Initialization

The next step in the pipeline is initializing the knowledge graph embedding model.

### Model Parameters

Each model has specific parameters that control its behavior. Common parameters include:

| Parameter | Description |
|-----------|-------------|
| `ent_tot` | Total number of entities |
| `rel_tot` | Total number of relations |
| `dim` | Embedding dimension |
| `margin` | Margin for ranking loss |
| `epsilon` | Parameter for embedding initialization |

Example model initialization:

```python
rotate = RotatE(
    ent_tot = train_dataloader.get_ent_tot(),
    rel_tot = train_dataloader.get_rel_tot(),
    dim = 1024,
    margin = 6.0,
    epsilon = 2.0,
)
```

Sources: [examples/train_rotate_WN18RR_adv.py:24-30](), [openke/module/model/HolE.py:9-34]()

## Loss Function and Training Strategy

After initializing the model, the next step is to define the loss function and training strategy.

### Loss Functions

OpenKE provides several loss functions for training knowledge graph embedding models:

1. **SoftplusLoss**: log(1 + exp(-y*f(h,r,t)))
2. **SigmoidLoss**: log(sigmoid(y*f(h,r,t)))
3. **Adversarial Loss**: Uses softmax to weight negative samples

### Training Strategies

The primary training strategy in OpenKE is negative sampling:

```python
model = NegativeSampling(
    model = rotate, 
    loss = SigmoidLoss(adv_temperature = 2),
    batch_size = train_dataloader.get_batch_size(), 
    regul_rate = 0.0
)
```

The `NegativeSampling` strategy:
1. Takes positive and negative triples from the data loader
2. Passes them through the model to get scores
3. Computes the loss using the specified loss function
4. Adds regularization terms if specified

Sources: [examples/train_rotate_WN18RR_adv.py:33-38](), [examples/train_complex_WN18RR.py:31-36]()

## Training Loop

The training loop is managed by the `Trainer` class, which handles the optimization process.

### Trainer Configuration

The `Trainer` class takes the following parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `model` | The model wrapped with a loss function | Required |
| `data_loader` | The data loader for training data | Required |
| `train_times` | Number of epochs to train | Required |
| `alpha` | Learning rate | Required |
| `use_gpu` | Whether to use GPU acceleration | False |
| `opt_method` | Optimization method ("sgd", "adagrad", "adam") | "sgd" |

Example configuration:

```python
trainer = Trainer(
    model = model, 
    data_loader = train_dataloader, 
    train_times = 6000, 
    alpha = 2e-5, 
    use_gpu = True, 
    opt_method = "adam"
)
```

### Training Process

The training process consists of:

```mermaid
flowchart TD
    subgraph TrainingLoop ["Training Loop"]
        direction TB
        InitOptimizer["Initialize Optimizer"] --> ForEpoch["For Each Epoch"]
        ForEpoch --> LoadBatch["Load Batch of Data"]
        LoadBatch --> Forward["Forward Pass"]
        Forward --> ComputeLoss["Compute Loss"]
        ComputeLoss --> ComputeGrad["Compute Gradients"]
        ComputeGrad --> UpdateModel["Update Model Parameters"]
        UpdateModel --> NextBatch["Next Batch"]
        NextBatch -->|"If more batches"| LoadBatch
        NextBatch -->|"If epoch complete"| LogProgress["Log Progress"]
        LogProgress --> NextEpoch["Next Epoch"]
        NextEpoch -->|"If more epochs"| ForEpoch
        NextEpoch -->|"If training complete"| SaveModel["Save Model"]
    end
```

During each epoch, the trainer:
1. Iterates through batches from the data loader
2. Performs forward pass through the model
3. Computes loss (including regularization)
4. Updates model parameters using the optimizer
5. Optionally logs training progress

Sources: [examples/train_rotate_WN18RR_adv.py:41-42](), [examples/train_complex_WN18RR.py:39-41]()

## Model Checkpointing

After training, the model is saved to a checkpoint file:

```python
rotate.save_checkpoint('./checkpoint/rotate.ckpt')
```

The checkpoint contains model parameters that can be loaded later for evaluation or further training.

Sources: [examples/train_rotate_WN18RR_adv.py:43](), [examples/train_complex_WN18RR.py:41]()

## Evaluation

The final step in the training pipeline is evaluating the model performance.

### Evaluation Process

```mermaid
flowchart TD
    subgraph EvaluationProcess ["Evaluation Process"]
        direction TB
        LoadModel["Load Model"] --> InitTester["Initialize Tester"]
        InitTester --> LinkPrediction["Run Link Prediction"]
        LinkPrediction --> Results["Compute Metrics"]
        
        subgraph Metrics ["Evaluation Metrics"]
            direction TB
            MR["Mean Rank"]
            MRR["Mean Reciprocal Rank"]
            Hits1["Hits@1"]
            Hits3["Hits@3"]
            Hits10["Hits@10"]
        end
        
        Results --> Metrics
    end
```

The evaluation process involves:
1. Loading the trained model from a checkpoint
2. Initializing a `Tester` with the model and test data loader
3. Running link prediction with or without type constraints
4. Computing and reporting evaluation metrics

Example evaluation code:

```python
rotate.load_checkpoint('./checkpoint/rotate.ckpt')
tester = Tester(model = rotate, data_loader = test_dataloader, use_gpu = True)
tester.run_link_prediction(type_constrain = False)
```

Sources: [examples/train_rotate_WN18RR_adv.py:46-48](), [examples/train_complex_WN18RR.py:44-46]()

## Complete Pipeline Example

To tie everything together, here's the complete training pipeline as seen in the example scripts:

```mermaid
flowchart TD
    subgraph CompletePipeline ["Complete Training Pipeline"]
        direction TB
        DataLoad["Load Training Data"]
        TestLoad["Load Test Data"]
        ModelInit["Initialize Model"]
        StrategyInit["Define Training Strategy"]
        TrainerInit["Configure Trainer"]
        RunTraining["Run Training Loop"]
        SaveModel["Save Model Checkpoint"]
        LoadModel["Load Model Checkpoint"]
        TestModel["Test Model Performance"]
        
        DataLoad --> ModelInit
        TestLoad --> TestModel
        ModelInit --> StrategyInit
        StrategyInit --> TrainerInit
        TrainerInit --> RunTraining
        RunTraining --> SaveModel
        SaveModel --> LoadModel
        LoadModel --> TestModel
    end
```

This pipeline is flexible and can be adapted to different knowledge graph embedding models, datasets, and training configurations.

Sources: [examples/train_rotate_WN18RR_adv.py](), [examples/train_distmult_WN18RR.py](), [examples/train_complex_WN18RR.py]()

---

# Page: Evaluation Methods

# Evaluation Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/train_analogy_WN18RR.py](examples/train_analogy_WN18RR.py)
- [examples/train_complex_WN18RR.py](examples/train_complex_WN18RR.py)
- [examples/train_distmult_WN18RR.py](examples/train_distmult_WN18RR.py)
- [examples/train_distmult_WN18RR_adv.py](examples/train_distmult_WN18RR_adv.py)
- [examples/train_rotate_WN18RR_adv.py](examples/train_rotate_WN18RR_adv.py)
- [examples/train_simple_WN18RR.py](examples/train_simple_WN18RR.py)
- [openke/module/model/HolE.py](openke/module/model/HolE.py)

</details>



## Purpose and Scope

This document describes the evaluation methods used in OpenKE for assessing the quality of knowledge graph embedding models. The primary focus is on link prediction, the standard task for evaluating knowledge embedding models. This page covers the evaluation process, metrics, settings, and implementation details within the OpenKE framework. For information about the training pipeline, see [Training Pipeline](#4.1).

## Link Prediction Task

Link prediction is the primary task for evaluating knowledge graph embedding models in OpenKE. The core idea is to assess how well models can predict missing links (triplets) in a knowledge graph.

```mermaid
flowchart TB
    subgraph "Link Prediction Task"
        direction LR
        A["Original Triplet (h,r,t)"] --> B["Head Prediction (?h,r,t)"]
        A --> C["Tail Prediction (h,r,?t)"]
        B --> D["Rank entities by score"]
        C --> D
        D --> E["Calculate metrics"]
    end
```

Sources: [README.md:47-58]()

### Evaluation Procedure

For each test triplet (h, r, t):

1. **Head prediction**: Replace the head entity h with each entity e in the knowledge graph, creating corrupted triplets (e, r, t)
2. **Tail prediction**: Replace the tail entity t with each entity e in the knowledge graph, creating corrupted triplets (h, r, e)
3. For each set of corrupted triplets, compute scores using the trained model
4. Rank all entities based on these scores
5. Find the rank of the correct entity in this ordered list
6. Calculate evaluation metrics based on these ranks

```mermaid
flowchart TB
    subgraph "Detailed Evaluation Procedure"
        A["Test Triplet (h,r,t)"] --> B["Head Prediction Mode"]
        A --> C["Tail Prediction Mode"]
        
        B --> D["Generate (e,r,t) for all entities e"]
        C --> E["Generate (h,r,e) for all entities e"]
        
        D --> F["Score all triplets"]
        E --> F
        
        F --> G["Sort entities by score"]
        G --> H["Find rank of correct entity"]
        H --> I["Calculate metrics"]
    end
```

Sources: [README.md:47-53]()

## Evaluation Settings

OpenKE implements different evaluation settings to provide comprehensive assessment of model performance.

### Raw vs. Filtered Setting

```mermaid
flowchart LR
    subgraph "Evaluation Settings"
        A["Test Triplet"] --> B["Raw Setting"]
        A --> C["Filtered Setting"]
        
        B --> D["Include all corrupted triplets"]
        C --> E["Remove existing triplets from ranking"]
        
        E --> F["Filter triplets from training set"]
        E --> G["Filter triplets from validation set"]
        E --> H["Filter triplets from test set"]
    end
```

- **Raw Setting**: All corrupted triplets are used for ranking, even if they exist in the training, validation, or test set
- **Filtered Setting**: Corrupted triplets that appear in the training, validation, or test set are removed from the ranking, ensuring that correct triplets aren't counted as errors

Sources: [README.md:53-56]()

### Type Constraint

For large-scale entity sets, it's computationally expensive to corrupt with all possible entities. The type constraint setting limits the corruption to entities that are valid for a particular relation.

```mermaid
flowchart LR
    subgraph "Type Constraint"
        A["Relation r"] --> B["Head entity types"]
        A --> C["Tail entity types"]
        
        B --> D["Limited set of entities for head corruption"]
        C --> E["Limited set of entities for tail corruption"]
    end
```

Type constraints are specified in the `type_constrain.txt` file, which lists valid head and tail entity types for each relation.

Sources: [README.md:58-59]()

## Evaluation Metrics

OpenKE uses standard metrics for knowledge graph completion tasks:

### Ranking-based Metrics

```mermaid
flowchart LR
    subgraph "Evaluation Metrics"
        A["Entity Ranks"] --> B["Hits@N"]
        A --> C["Mean Rank (MR)"]
        A --> D["Mean Reciprocal Rank (MRR)"]
        
        B --> B1["Hits@10"]
        B --> B2["Hits@3"]
        B --> B3["Hits@1"]
    end
```

1. **Hits@N**: The proportion of test cases where the correct entity appears in the top N positions of the ranked list
   - Commonly used values: Hits@10, Hits@3, Hits@1
   - Higher values indicate better performance

2. **Mean Rank (MR)**: The average rank of the correct entities
   - Lower values indicate better performance

3. **Mean Reciprocal Rank (MRR)**: The average of the reciprocal ranks of the correct entities
   - MRR = (1/|Test|) * Σ(1/rank_i)
   - Higher values indicate better performance
   - Ranges from 0 to 1

All metrics are reported for both raw and filtered settings, with filtered metrics generally considered more informative.

Sources: [README.md:52-56]()

## Implementation in OpenKE

OpenKE provides a well-structured implementation for model evaluation through its `Tester` class and supporting components.

```mermaid
flowchart TB
    subgraph "Evaluation Implementation"
        A["TestDataLoader"] --> B["Tester"]
        C["Trained Model"] --> B
        
        B --> D["run_link_prediction()"]
        D --> E["type_constrain parameter"]
        
        D --> F["Calculate Metrics"]
        F --> G["Hits@10/3/1"]
        F --> H["MR"]
        F --> I["MRR"]
    end
```

### Key Components

1. **TestDataLoader**: Loads test data for evaluation
   - Created with the dataset path and "link" mode for link prediction

2. **Tester**: Manages the evaluation process
   - Takes a trained model and test data loader
   - Provides methods for running link prediction evaluations

3. **run_link_prediction()**: Main method for link prediction evaluation
   - Optional `type_constrain` parameter to enable type constraints

### Code Example

The following pattern appears consistently across example files for evaluation:

```python
# Load a trained model
model.load_checkpoint('./checkpoint/model.ckpt')

# Create a tester instance
tester = Tester(model = model, data_loader = test_dataloader, use_gpu = True)

# Run link prediction evaluation
tester.run_link_prediction(type_constrain = False)
```

Sources: [examples/train_rotate_WN18RR_adv.py:45-48](), [examples/train_distmult_WN18RR.py:44-47](), [examples/train_complex_WN18RR.py:43-46]()

## Benchmark Results

OpenKE provides benchmark results for various models on standard datasets. Below is a comparison of model performance on WN18RR and FB15K237 datasets:

| Model | WN18RR (Hits@10) | FB15K237 (Hits@10) | WN18RR (Paper*) | FB15K237 (Paper*) |
|:-----:|:----------------:|:------------------:|:---------------:|:-----------------:|
| TransE (2013) | 0.512 | 0.476 | 0.501 | 0.486 |
| TransH (2014) | 0.507 | 0.490 | - | - |
| TransR (2015) | 0.519 | 0.511 | - | - |
| TransD (2015) | 0.508 | 0.487 | - | - |
| DistMult (2014) | 0.479 | 0.419 | 0.49 | 0.419 |
| ComplEx (2016) | 0.485 | 0.426 | 0.51 | 0.428 |
| ConvE (2017) | 0.506 | 0.485 | 0.52 | 0.501 |
| RotatE (2019) | 0.549 | 0.479 | - | 0.480 |
| RotatE+adv (2019) | 0.565 | 0.522 | 0.571 | 0.533 |

Sources: [README.md:62-75]()

The results show that:
- RotatE with adversarial sampling achieves the best performance on both datasets
- TransR performs well with real-valued representations
- Performance metrics achieved by OpenKE closely match those reported in original papers

## Running Evaluations

To evaluate a model, you typically follow these steps:

1. Load the test data using `TestDataLoader`
2. Load a trained model checkpoint
3. Create a `Tester` instance with the model and test data loader
4. Run link prediction with optional type constraints

Example workflow:

```mermaid
flowchart LR
    A["Load test data"] --> B["Load trained model"]
    B --> C["Create Tester"]
    C --> D["Run link prediction"]
    D --> E["View results"]
```

Sources: [examples/train_rotate_WN18RR_adv.py:20-48](), [examples/train_distmult_WN18RR.py:20-47]()

## Practical Considerations

- **GPU Acceleration**: Set `use_gpu = True` in the `Tester` constructor to accelerate evaluation
- **Type Constraints**: Enable for large-scale knowledge graphs to reduce computation time
- **Multiple Metrics**: Consider all metrics (Hits@N, MR, MRR) for comprehensive evaluation
- **Filtered Metrics**: Pay more attention to filtered metrics as they provide a more realistic assessment

Sources: [examples/train_complex_WN18RR.py:45](), [examples/train_distmult_WN18RR_adv.py:47-48]()

---

# Page: Benchmark Datasets

# Benchmark Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [benchmarks/FB15K/n-n.py](benchmarks/FB15K/n-n.py)
- [benchmarks/WN18/n-n.py](benchmarks/WN18/n-n.py)
- [benchmarks/WN18/type_constrain.txt](benchmarks/WN18/type_constrain.txt)

</details>



## Purpose and Overview

This document provides detailed information about the benchmark datasets used in OpenKE for evaluating knowledge graph embedding models. OpenKE supports several standard knowledge graph datasets that are widely used in the research community to evaluate the performance of different embedding approaches. For information about model implementations, see [Knowledge Graph Embedding Models](#3), and for training and evaluation procedures, see [Training and Evaluation](#4).

Knowledge graph benchmark datasets consist of a collection of triples in the form (head entity, relation, tail entity), which represent factual knowledge. These datasets are typically split into training, validation, and test sets to facilitate the training and evaluation of knowledge graph embedding models.

Sources: [README.md:49-59]()

## Dataset Format

All benchmark datasets in OpenKE follow a standardized format consisting of the following files:

### Required Files

#### For Training
- **train2id.txt**: Contains training triples; the first line indicates the number of triples, followed by lines in the format `e1 e2 rel` representing head entity, tail entity, and relation IDs.
- **entity2id.txt**: Maps entity names to IDs; the first line shows the number of entities.
- **relation2id.txt**: Maps relation names to IDs; the first line shows the number of relations.

#### Additional Files for Testing
- **test2id.txt**: Contains test triples in the same format as train2id.txt.
- **valid2id.txt**: Contains validation triples in the same format as train2id.txt.
- **type_constrain.txt**: Contains type constraints for each relation, used for "type constrained" evaluation. This file lists possible head and tail entity types for each relation.

Sources: [README.md:100-117]()

## Data Structure Diagram

```mermaid
graph TD
    subgraph "Benchmark Dataset"
        train["train2id.txt<br>(Training Triples)"]
        valid["valid2id.txt<br>(Validation Triples)"]
        test["test2id.txt<br>(Test Triples)"]
        entity["entity2id.txt<br>(Entity Mapping)"]
        relation["relation2id.txt<br>(Relation Mapping)"]
        typeConstraint["type_constrain.txt<br>(Type Constraints)"]
    end

    subgraph "OpenKE Framework"
        DataLoader["DataLoader Classes"]
    end

    train --> DataLoader
    valid --> DataLoader
    test --> DataLoader
    entity --> DataLoader
    relation --> DataLoader
    typeConstraint --> DataLoader

    subgraph "Triple Format"
        triple["(head_id, tail_id, relation_id)"]
    end

    train -.- triple
    valid -.- triple
    test -.- triple
```

Sources: [README.md:100-117]()

## Main Benchmark Datasets

OpenKE supports several widely used benchmark datasets for knowledge graph embedding tasks. Each dataset has specific characteristics and is used for different evaluation purposes.

### FB15K and FB15K237

#### FB15K
- **Source**: Subset of Freebase, a large collaborative knowledge base
- **Content**: Contains general knowledge facts
- **Scale**: 14,951 entities, 1,345 relations, and 592,213 triples
- **Limitation**: Contains many inverse relation pairs, which can lead to information leakage in the test set

#### FB15K237
- **Source**: Derived from FB15K by removing inverse relations
- **Content**: More challenging version of FB15K
- **Scale**: 14,541 entities, 237 relations, and 310,116 triples
- **Usage**: More commonly used in recent literature due to its more realistic evaluation scenario

Sources: [README.md:62-74]()

### WN18 and WN18RR

#### WN18
- **Source**: Subset of WordNet, a lexical database of English
- **Content**: Focuses on lexical relations between words
- **Scale**: 40,943 entities, 18 relations, and 151,442 triples
- **Limitation**: Contains many symmetric relations, which can lead to information leakage in the test set

#### WN18RR
- **Source**: Derived from WN18 by removing inverse relations
- **Content**: More challenging version of WN18
- **Scale**: 40,943 entities, 11 relations, and 93,003 triples
- **Usage**: More commonly used in recent literature for more realistic evaluation

Sources: [README.md:62-74]()

### YAGO3-10

- **Source**: Subset of YAGO, a knowledge base derived from Wikipedia, WordNet, and GeoNames
- **Content**: Contains factual information with a focus on individuals, organizations, and geography
- **Scale**: 123,182 entities, 37 relations, and 1,089,040 triples
- **Characteristic**: Higher entity-to-relation ratio compared to other datasets

### NELL-995

- **Source**: Subset of the Never-Ending Language Learning (NELL) project
- **Content**: Automatically extracted knowledge from web pages
- **Scale**: 75,492 entities, 200 relations, and 154,213 triples
- **Characteristic**: Contains more noisy triples due to the automatic extraction process

## Relation Types and Dataset Characteristics

Knowledge graph relations can be categorized based on their cardinality patterns:

```mermaid
graph LR
    subgraph "Relation Types"
        oneToOne["1-1 Relations<br>(One-to-One)"]
        oneToMany["1-N Relations<br>(One-to-Many)"]
        manyToOne["N-1 Relations<br>(Many-to-One)"]
        manyToMany["N-N Relations<br>(Many-to-Many)"]
    end

    subgraph "Examples"
        e1["'capital_of'<br>(Country→City)"] -.- oneToOne
        e2["'has_part'<br>(Car→Components)"] -.- oneToMany
        e3["'born_in'<br>(People→Country)"] -.- manyToOne
        e4["'works_with'<br>(People→People)"] -.- manyToMany
    end
```

The n-n.py scripts in the benchmarks directory analyze the distribution of relation types in the datasets and generate the type_constrain.txt file that can be used for type-constrained evaluation.

Sources: [benchmarks/FB15K/n-n.py:1-154](), [benchmarks/WN18/n-n.py:1-154]()

## Size Comparison

The following table compares the size of each benchmark dataset:

| Dataset    | Entities  | Relations | Training Triples | Validation Triples | Test Triples |
|------------|-----------|-----------|------------------|-------------------|--------------|
| FB15K      | 14,951    | 1,345     | 483,142          | 50,000            | 59,071       |
| FB15K237   | 14,541    | 237       | 272,115          | 17,535            | 20,466       |
| WN18       | 40,943    | 18        | 141,442          | 5,000             | 5,000        |
| WN18RR     | 40,943    | 11        | 86,835           | 3,034             | 3,134        |
| YAGO3-10   | 123,182   | 37        | 1,079,040        | 5,000             | 5,000        |
| NELL-995   | 75,492    | 200       | 149,678          | 543               | 3,992        |

## Type Constraints

The OpenKE framework supports type-constrained evaluation, which restricts the corrupted entities during link prediction to only those that have been observed with a specific relation. This makes the evaluation more realistic and computationally efficient.

The type constraints are derived from the training, validation, and test sets by analyzing which entities appear as heads or tails for each relation. This information is stored in the type_constrain.txt file.

The script to generate this file is provided in the benchmarks directory for each dataset (e.g., [benchmarks/FB15K/n-n.py]() and [benchmarks/WN18/n-n.py]()).

### Type Constraint Generation

The n-n.py script performs the following steps:
1. Collects all head-relation and relation-tail pairs from training, validation, and test sets
2. For each relation, creates lists of possible head entities and tail entities
3. Writes this information to type_constrain.txt
4. Categorizes test triples based on relation cardinality (1-1, 1-n, n-1, n-n)

Sources: [benchmarks/FB15K/n-n.py:65-76](), [benchmarks/WN18/n-n.py:65-76]()

## Dataset Usage with OpenKE

```mermaid
flowchart TD
    subgraph "Data Loading"
        loadData["Load Dataset Files"]
        createLoaders["Create Train/Test DataLoaders"]
    end

    subgraph "Model Training"
        configureModel["Configure KGE Model"]
        train["Train Model"]
    end

    subgraph "Evaluation"
        linkPrediction["Link Prediction"]
        metrics["Calculate Metrics<br>Hits@10/3/1, MR, MRR"]
    end

    loadData --> createLoaders
    createLoaders --> configureModel
    configureModel --> train
    train --> linkPrediction
    linkPrediction --> metrics
```

### Evaluation Protocol in OpenKE

For each test triplet (h, r, t), OpenKE performs two types of evaluations:

1. **Head Prediction**: Replace h with each entity e in the entity set and compute the score of (e, r, t)
2. **Tail Prediction**: Replace t with each entity e in the entity set and compute the score of (h, r, e)

The scores are sorted to get the rank of the correct entity. Two evaluation settings are used:

- **Raw**: Simple ranking without filtering
- **Filtered**: Removes other true triplets (from train/valid/test sets) from the ranking

The metrics reported include Hits@10/3/1 (proportion of correct entities in top 10/3/1), Mean Rank (MR), and Mean Reciprocal Rank (MRR).

Sources: [README.md:51-58]()

## Performance Comparison

The OpenKE toolkit has been used to evaluate various knowledge graph embedding models on these benchmark datasets. According to the results reported in the README, models such as TransE, TransR, and RotatE achieve competitive performance on FB15K237 and WN18RR datasets.

The performance of different models varies across datasets, suggesting that no single model is universally best for all types of knowledge graphs. For instance, RotatE shows strong performance on WN18RR, while TransR performs well on FB15K237.

Sources: [README.md:62-76]()

---

# Page: FB15K and FB15K237

# FB15K and FB15K237

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/FB15K/train2id.txt](benchmarks/FB15K/train2id.txt)
- [benchmarks/FB15K237/n-1.txt](benchmarks/FB15K237/n-1.txt)
- [benchmarks/FB15K237/n-n.py](benchmarks/FB15K237/n-n.py)
- [benchmarks/FB15K237/n-n.txt](benchmarks/FB15K237/n-n.txt)
- [benchmarks/FB15K237/test2id_all.txt](benchmarks/FB15K237/test2id_all.txt)
- [benchmarks/WN18/train2id.txt](benchmarks/WN18/train2id.txt)

</details>



This document provides detailed information about the FB15K and FB15K237 benchmark datasets used in OpenKE for evaluating knowledge graph embedding models. For information about other benchmark datasets like WN18/WN18RR, see [WN18 and WN18RR](#5.2).

## 1. Overview

FB15K and FB15K237 are widely used benchmark datasets for knowledge graph completion tasks. Both are derived from Freebase, a large-scale knowledge base of general facts. FB15K237 is a subset of FB15K created to address certain shortcomings in the original dataset.

### Dataset Origins and Relationship

```mermaid
graph TD
    Freebase["Freebase Knowledge Base"] --> FB15K["FB15K Dataset<br>(14,951 entities, 1,345 relations)"]
    FB15K --> FB15K237["FB15K237 Dataset<br>(14,541 entities, 237 relations)"]
    
    subgraph "FB15K Characteristics"
        FB15K_Train["Train: 483,142 triples"]
        FB15K_Valid["Valid: 50,000 triples"]
        FB15K_Test["Test: 59,071 triples"]
        FB15K_Issue["Issue: Contains inverse relation pairs<br>that create test leakage"]
    end
    
    subgraph "FB15K237 Characteristics"
        FB237_Train["Train: 272,115 triples"]
        FB237_Valid["Valid: 17,535 triples"]
        FB237_Test["Test: 20,466 triples"]
        FB237_Fix["Improvement: Removed inverse relations<br>to provide more realistic evaluation"]
    end
    
    FB15K --- FB15K_Characteristics
    FB15K237 --- FB15K237_Characteristics
```

Sources: [benchmarks/FB15K/train2id.txt](), [benchmarks/FB15K237/test2id_all.txt]()

## 2. Dataset Characteristics

### 2.1. FB15K

FB15K contains:
- 14,951 entities
- 1,345 relations
- 483,142 training triples
- 50,000 validation triples
- 59,071 test triples

### 2.2. FB15K237

FB15K237 is a subset of FB15K where inverse relations have been removed to prevent test leakage. It contains:
- 14,541 entities
- 237 relations
- 272,115 training triples
- 17,535 validation triples
- 20,466 test triples

### 2.3. Relation Cardinality in FB15K237

One of the distinctive features of FB15K237 is its categorization of relations based on cardinality types:

```mermaid
graph TD
    subgraph "Relation Cardinality Types"
        OneOne["1-1 (One-to-One)"]
        OneN["1-n (One-to-Many)"]
        NOne["n-1 (Many-to-One)"]
        NN["n-n (Many-to-Many)"]
    end
    
    subgraph "Visual Representation"
        subgraph "1-1 Relations"
            H1["Head1"] --> |"relation"| T1["Tail1"]
            H2["Head2"] --> |"relation"| T2["Tail2"]
        end
        
        subgraph "1-n Relations"
            H3["Head3"] --> |"relation"| T3["Tail3"]
            H3 --> |"relation"| T4["Tail4"]
            H3 --> |"relation"| T5["Tail5"]
        end
        
        subgraph "n-1 Relations"
            H4["Head4"] --> |"relation"| T6["Tail6"]
            H5["Head5"] --> |"relation"| T6
            H6["Head6"] --> |"relation"| T6
        end
        
        subgraph "n-n Relations"
            H7["Head7"] --> |"relation"| T7["Tail7"]
            H7 --> |"relation"| T8["Tail8"]
            H8["Head8"] --> |"relation"| T7
            H8 --> |"relation"| T8
        end
    end
    
    OneOne --- "1-1 Relations"
    OneN --- "1-n Relations"
    NOne --- "n-1 Relations"
    NN --- "n-n Relations"
```

The categorization is computed using the average number of tail entities per head entity and the average number of head entities per tail entity for each relation:

```
1-1: Both averages < 1.5
1-n: Average tails per head ≥ 1.5, average heads per tail < 1.5
n-1: Average tails per head < 1.5, average heads per tail ≥ 1.5
n-n: Both averages ≥ 1.5
```

This categorization helps evaluate how well models handle different relation types.

Sources: [benchmarks/FB15K237/n-n.py:97-116](), [benchmarks/FB15K237/n-1.txt]()

## 3. File Format and Structure

Both datasets follow a standardized format in OpenKE:

### 3.1. Basic Files

| File | Description |
|------|-------------|
| `train2id.txt` | Training triples (head, tail, relation) |
| `valid2id.txt` | Validation triples |
| `test2id.txt` | Test triples |
| `entity2id.txt` | Mapping between entity names and IDs |
| `relation2id.txt` | Mapping between relation names and IDs |

### 3.2. File Format Example

The first line in data files indicates the total number of triples, followed by one triple per line:

```
483142
0 1 0
2 3 1
4 5 2
...
```

Each triple consists of three integers: head entity ID, tail entity ID, and relation ID.

### 3.3. FB15K237 Specific Files

FB15K237 includes additional files that categorize test triples by relation cardinality:

| File | Description |
|------|-------------|
| `1-1.txt` | Triples with one-to-one relations |
| `1-n.txt` | Triples with one-to-many relations |
| `n-1.txt` | Triples with many-to-one relations |
| `n-n.txt` | Triples with many-to-many relations |
| `test2id_all.txt` | All test triples with cardinality type annotations |

Sources: [benchmarks/FB15K/train2id.txt:1-50](), [benchmarks/FB15K237/n-n.py:119-154]()

## 4. Cardinality Computation Process

FB15K237 uses a Python script to compute relation cardinalities:

```mermaid
graph TD
    subgraph "Input Data"
        Train["train2id.txt"]
        Valid["valid2id.txt"]
        Test["test2id.txt"]
    end
    
    subgraph "Data Processing"
        LoadTriples["Load all triples"]
        BuildMappings["Build (h,r)->t and (r,t)->h mappings"]
        CalcRatio["Calculate average cardinality ratios for each relation"]
        Categorize["Categorize relations based on thresholds"]
    end
    
    subgraph "Output Files"
        TC["type_constrain.txt"]
        F11["1-1.txt"]
        F1n["1-n.txt"]
        Fn1["n-1.txt"]
        Fnn["n-n.txt"]
        Fall["test2id_all.txt"]
    end
    
    Train --> LoadTriples
    Valid --> LoadTriples
    Test --> LoadTriples
    
    LoadTriples --> BuildMappings
    BuildMappings --> CalcRatio
    CalcRatio --> Categorize
    
    Categorize --> TC
    Categorize --> F11
    Categorize --> F1n
    Categorize --> Fn1
    Categorize --> Fnn
    Categorize --> Fall
```

The script:
1. Builds mappings for each relation 
2. Calculates the average number of tail entities per head and head entities per tail
3. Classifies each relation into one of the four categories
4. Generates separate files for each category

Sources: [benchmarks/FB15K237/n-n.py:78-96](), [benchmarks/FB15K237/n-n.py:97-116]()

## 5. Usage in OpenKE

### 5.1. Integration with OpenKE Architecture

```mermaid
graph TD
    subgraph "FB15K/FB15K237 Dataset Files"
        DataFiles["train2id.txt, valid2id.txt, test2id.txt<br>entity2id.txt, relation2id.txt"]
    end
    
    subgraph "OpenKE Data System"
        DataLoader["DataLoader"]
        TriplesFactory["KGEDataLoader"]
        NegativeSampling["NegativeSampling"]
    end
    
    subgraph "Model Training"
        KGEModels["Knowledge Graph Embedding Models<br>(TransE, RotatE, DistMult, etc.)"]
        Optimizer["Optimizer"]
        Loss["Loss Function"]
    end
    
    subgraph "Evaluation"
        LinkPrediction["Link Prediction"]
        Metrics["MR, MRR, Hits@k"]
        RelationAnalysis["Performance by Relation Type<br>(1-1, 1-n, n-1, n-n)"]
    end
    
    DataFiles --> DataLoader
    DataLoader --> TriplesFactory
    TriplesFactory --> NegativeSampling
    NegativeSampling --> KGEModels
    KGEModels --> Optimizer
    Optimizer --> Loss
    Loss --> LinkPrediction
    LinkPrediction --> Metrics
    LinkPrediction --> RelationAnalysis
```

### 5.2. Configuration Example

To use FB15K or FB15K237 in OpenKE:

```python
# Import necessary modules
from openke.config import Trainer, Tester
from openke.module.model import TransE
from openke.module.loss import MarginLoss
from openke.module.strategy import NegativeSampling
from openke.data import TrainDataLoader, TestDataLoader

# Configure data paths
train_dataloader = TrainDataLoader(
    in_path = "./benchmarks/FB15K237/", 
    batch_size = 1024,
    threads = 8,
    sampling_mode = "normal", 
    bern_flag = 1, 
    filter_flag = 1, 
    neg_ent = 25, 
    neg_rel = 0
)

# Configure test data loader
test_dataloader = TestDataLoader("./benchmarks/FB15K237/", "link")

# Define the model
transe = TransE(
    ent_tot = train_dataloader.get_ent_tot(),
    rel_tot = train_dataloader.get_rel_tot(),
    dim = 200, 
    p_norm = 1, 
    norm_flag = True
)

# Define the loss function and negative sampling strategy
model = NegativeSampling(
    model = transe, 
    loss = MarginLoss(margin = 5.0),
    batch_size = train_dataloader.get_batch_size()
)

# Train the model
trainer = Trainer(model = model, data_loader = train_dataloader, train_times = 1000, alpha = 1.0, use_gpu = True)
trainer.run()
transe.save_checkpoint('./checkpoint/transe.ckpt')

# Test the model
transe.load_checkpoint('./checkpoint/transe.ckpt')
tester = Tester(model = transe, data_loader = test_dataloader, use_gpu = True)
tester.run_link_prediction()
```

## 6. Benchmarking and Evaluation

### 6.1. Evaluation Protocol

In knowledge graph completion tasks, the standard evaluation protocol involves:

1. For each test triple (h, r, t), create corrupted triples by replacing either h or t
2. Rank the correct triple against all corrupted triples
3. Calculate metrics based on this ranking

### 6.2. Common Metrics

| Metric | Description |
|--------|-------------|
| Mean Rank (MR) | Average rank of correct triples |
| Mean Reciprocal Rank (MRR) | Average of 1/rank |
| Hits@k | Percentage of test triples ranked in top k |

### 6.3. Filtering

Two evaluation settings are commonly used:
- **Raw**: Include all corrupted triples in the ranking
- **Filtered**: Remove corrupted triples that exist in the training, validation, or test sets

Filtered setting provides a more accurate performance measure.

### 6.4. Performance by Relation Type

One of the key advantages of FB15K237 is the ability to analyze model performance across different relation types:

| Relation Type | Description | Typical Challenge |
|---------------|-------------|-------------------|
| 1-1 | One-to-one | Generally easier for most models |
| 1-n | One-to-many | Models must handle multiple valid tails |
| n-1 | Many-to-one | Models must handle multiple valid heads |
| n-n | Many-to-many | Most challenging relation type |

Different models often exhibit varying performance across these relation types, providing insight into their strengths and weaknesses.

## 7. Conclusion

FB15K and FB15K237 are essential benchmark datasets in knowledge graph embedding research. While FB15K was one of the first widely-used benchmarks, FB15K237 addresses some of its limitations by removing inverse relations and providing a more challenging and realistic evaluation setting.

The relation cardinality categorization in FB15K237 offers additional insights into model performance across different relation types, making it particularly valuable for a comprehensive evaluation of knowledge graph embedding models.

Sources: [benchmarks/FB15K237/test2id_all.txt](), [benchmarks/FB15K237/n-1.txt](), [benchmarks/FB15K237/n-n.py]()

---

# Page: WN18 and WN18RR

# WN18 and WN18RR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/FB15K/n-n.py](benchmarks/FB15K/n-n.py)
- [benchmarks/FB15K/train2id.txt](benchmarks/FB15K/train2id.txt)
- [benchmarks/WN18/n-n.py](benchmarks/WN18/n-n.py)
- [benchmarks/WN18/train2id.txt](benchmarks/WN18/train2id.txt)
- [benchmarks/WN18/type_constrain.txt](benchmarks/WN18/type_constrain.txt)

</details>



This document describes the WN18 and WN18RR datasets used within the OpenKE framework. These are standard benchmark datasets for evaluating knowledge graph embedding models. For information about other benchmark datasets, see [FB15K and FB15K237](#5.1), [YAGO3-10](#5.3), and [NELL-995](#5.4).

## Dataset Overview

WN18 and WN18RR are benchmark datasets derived from WordNet, a lexical database of English words grouped into cognitive synonyms (synsets). WN18 was one of the earliest benchmark datasets for knowledge graph embedding, while WN18RR is a more challenging version created to address shortcomings in WN18.

### Dataset Purpose and Characteristics

WN18 contains 18 relation types representing semantic relationships between WordNet synsets. However, it has a significant shortcoming: many test triples can be predicted by simply inverting a relation seen in the training set (known as test leakage). 

WN18RR (WN18 Reduced Redundancy) was created to address this issue by removing inverse relations, providing a more challenging and realistic benchmark for knowledge graph embedding models.

## Data Structure and Organization

### File Organization

Both datasets consist of the following files:

| Filename | Description |
|----------|-------------|
| `entity2id.txt` | Maps WordNet synset names to unique numerical IDs |
| `relation2id.txt` | Maps relation types to unique numerical IDs |
| `train2id.txt` | Training triples in format: `head_id tail_id relation_id` |
| `valid2id.txt` | Validation triples in the same format |
| `test2id.txt` | Test triples in the same format |
| `type_constrain.txt` | Generated constraints listing valid head/tail entities for each relation |

#### Dataset Structure Diagram

```mermaid
graph TD
    subgraph "WN18/WN18RR Dataset Files"
        entity["\"entity2id.txt<br>(Entity to ID mapping)\""]
        relation["\"relation2id.txt<br>(Relation to ID mapping)\""]
        train["\"train2id.txt<br>(Training triples)\""]
        valid["\"valid2id.txt<br>(Validation triples)\""]
        test["\"test2id.txt<br>(Test triples)\""]
        type["\"type_constrain.txt<br>(Type constraints)\""]
    end
    
    subgraph "Cardinality-based Test Splits"
        test11["\"1-1.txt<br>(One-to-one relations)\""]
        test1n["\"1-n.txt<br>(One-to-many relations)\""]
        testn1["\"n-1.txt<br>(Many-to-one relations)\""]
        testnn["\"n-n.txt<br>(Many-to-many relations)\""]
    end
    
    test --> test11
    test --> test1n
    test --> testn1
    test --> testnn
    
    nn["\"n-n.py\""] --> type
    nn --> test11
    nn --> test1n
    nn --> testn1
    nn --> testnn
    
    testAll["\"test2id_all.txt<br>(All tests with cardinality labels)\""]
    test --> testAll
```

Sources: [benchmarks/WN18/n-n.py]()

### Dataset Statistics

| Dataset | Entities | Relations | Training Triples | Validation Triples | Test Triples |
|---------|----------|-----------|------------------|-------------------|-------------|
| WN18    | 40,943   | 18        | 141,442          | 5,000             | 5,000       |
| WN18RR  | 40,943   | 11        | 86,835           | 3,034             | 3,134       |

### Format Example

Here is an example of the data format for `train2id.txt`:

```
483142  // Total number of triples
0 1 0   // head_entity_id tail_entity_id relation_id
2 3 1
4 5 2
...
```

Sources: [benchmarks/FB15K/train2id.txt:1-50]()

## Relation Types and Differences

### WN18 vs WN18RR Relations

WN18 contains 18 relation types derived from WordNet's semantic relations, including pairs of inverse relations:

- Hypernymy (is-a) and its inverse Hyponymy
- Meronymy (part-of) and its inverse Holonymy
- Instance hypernymy and its inverse Instance hyponymy
- Other WordNet relations like Entailment, Derivationally related form, etc.

WN18RR removes the inverse relations, reducing the relation count to 11, which makes it harder for models to exploit symmetry patterns in the data.

```mermaid
graph TD
    subgraph "WordNet Semantic Space"
        WN["\"WordNet Lexical Database\""]
    end
    
    subgraph "OpenKE Benchmark Datasets"
        WN18["\"WN18 Dataset<br>18 relations, includes inverse pairs\""]
        WN18RR["\"WN18RR Dataset<br>11 relations, no inverse pairs\""]
    end
    
    WN --> WN18
    WN --> WN18RR
    
    subgraph "Relation Examples"
        hyper["\"_hypernym<br>(cat IS-A animal)\""]
        hypo["\"_hyponym<br>(animal HAS-INSTANCE cat)\""]
        mero["\"_member_meronym<br>(fleet CONTAINS ship)\""]
        derive["\"_derivationally_related\""]
    end
    
    WN18 --> hyper
    WN18 --> hypo
    WN18 --> mero
    WN18 --> derive
    
    WN18RR --> hyper
    WN18RR --> mero
    WN18RR --> derive
    
    subgraph "OpenKE Implementation"
        data["\"PyTorchTrainDataset<br>TrainDataLoader\""]
        models["\"TransE, TransH, DistMult, etc.\""]
    end
    
    WN18 --> data
    WN18RR --> data
    data --> models
```

Sources: [benchmarks/WN18/n-n.py]()

## Relation Cardinality Analysis

OpenKE provides preprocessing through the `n-n.py` script that analyzes the cardinality of relations in the datasets. This analysis helps evaluate model performance on different types of relations.

### Cardinality Types

The script categorizes test triples into four types based on statistical analysis:

```
rign = rellef[r] / totlef[r]  # Average number of tails per head
lefn = relrig[r] / totrig[r]  # Average heads per tail
```

- **1-1 relations**: Both `rign < 1.5` and `lefn < 1.5` (one-to-one mappings)
- **1-n relations**: `rign >= 1.5` and `lefn < 1.5` (one-to-many mappings)
- **n-1 relations**: `rign < 1.5` and `lefn >= 1.5` (many-to-one mappings)
- **n-n relations**: Both `rign >= 1.5` and `lefn >= 1.5` (many-to-many mappings)

```mermaid
graph TD
    subgraph "n-n.py Relation Cardinality Analyzer"
        subgraph "DataStructures"
            lef["\"lef dictionary<br>(h,r) → [t]\""]
            rig["\"rig dictionary<br>(r,t) → [h]\""]
            rellef["\"rellef dictionary<br>r → {h}\""]
            relrig["\"relrig dictionary<br>r → {t}\""]
        end
        
        subgraph "CardinalityMetrics"
            m1["\"rign calculation<br>rellef[r] / totlef[r]\""]
            m2["\"lefn calculation<br>relrig[r] / totrig[r]\""]
        end
        
        subgraph "CardinalityTypes"
            c11["\"1-1 Relations<br>rign < 1.5 && lefn < 1.5\""]
            c1n["\"1-n Relations<br>rign >= 1.5 && lefn < 1.5\""]
            cn1["\"n-1 Relations<br>rign < 1.5 && lefn >= 1.5\""]
            cnn["\"n-n Relations<br>rign >= 1.5 && lefn >= 1.5\""]
        end
    end
    
    lef --> rellef
    rig --> relrig
    
    rellef --> m1
    relrig --> m2
    
    m1 --> c11
    m2 --> c11
    m1 --> c1n
    m2 --> c1n
    m1 --> cn1
    m2 --> cn1
    m1 --> cnn
    m2 --> cnn
    
    c11 --> f11["\"1-1.txt\""]
    c1n --> f1n["\"1-n.txt\""]
    cn1 --> fn1["\"n-1.txt\""]
    cnn --> fnn["\"n-n.txt\""]
```

Sources: [benchmarks/WN18/n-n.py:78-154]()

## Type Constraints Generation

The `n-n.py` script also generates a `type_constrain.txt` file that serves two critical functions:

1. It enables constrained negative sampling during training (generating plausible negative examples)
2. It supports filtered evaluation metrics (avoiding scoring known true triples as false)

### Process and Implementation

The script reads all triples from training, validation, and test sets to build comprehensive mappings:

```mermaid
graph TD
    subgraph "Input Files"
        train["\"train2id.txt\""]
        valid["\"valid2id.txt\""]
        test["\"test2id.txt\""]
    end
    
    subgraph "Data Processing in n-n.py"
        readTriples["\"Read all triples\""]
        buildMaps["\"Build mapping dictionaries\""]
        extractTypes["\"Extract valid entity types per relation\""]
        writeConstraints["\"Write type_constrain.txt\""]
    end
    
    subgraph "Output"
        typec["\"type_constrain.txt\""]
    end
    
    train --> readTriples
    valid --> readTriples
    test --> readTriples
    
    readTriples --> buildMaps
    buildMaps --> extractTypes
    extractTypes --> writeConstraints
    
    writeConstraints --> typec
    
    typec --> uses["\"Used for:<br>1. Constrained negative sampling<br>2. Filtered evaluation\""]
```

The `type_constrain.txt` file format contains (for each relation):
- The relation ID and count of valid head entities
- List of valid head entities
- The relation ID and count of valid tail entities
- List of valid tail entities

Sources: [benchmarks/WN18/n-n.py:1-76](), [benchmarks/WN18/type_constrain.txt]()

## Integration with OpenKE

The WN18 and WN18RR datasets are fully integrated into the OpenKE framework's data loading, training, and evaluation pipeline.

### Data Pipeline

```mermaid
graph TD
    subgraph "Dataset Preparation"
        dataset["\"WN18/WN18RR Raw Files\""]
        preprocess["\"n-n.py Preprocessing\""]
        processed["\"Processed Dataset Files\""]
    end
    
    subgraph "OpenKE Data Loading System"
        pytorch["\"PyTorchTrainDataLoader\""]
        cpp["\"C++ TrainDataLoader\""]
    end
    
    subgraph "Model Training System"
        models["\"KGE Models (TransE, RotatE, etc.)\""]
        loss["\"Loss Functions\""]
        sampling["\"NegativeSampling Strategies\""]
    end
    
    subgraph "Evaluation System"
        metrics["\"Metrics: MR, MRR, Hits@k\""]
        analysis["\"Cardinality-specific Analysis\""]
    end
    
    dataset --> preprocess
    preprocess --> processed
    processed --> pytorch
    processed --> cpp
    
    pytorch --> models
    cpp --> models
    
    models --> loss
    sampling --> loss
    
    loss --> metrics
    metrics --> analysis
```

The workflow when using these datasets includes:

1. **Dataset Setup**: Place dataset files in the `benchmarks/WN18/` or `benchmarks/WN18RR/` directory
2. **Preprocessing**: Run `n-n.py` to generate type constraints and cardinality-based test splits
3. **Data Loading**: Use either PyTorch-based or C++-based data loaders depending on performance needs
4. **Model Training**: Configure a knowledge graph embedding model with appropriate parameters
5. **Evaluation**: Use standard metrics (MR, MRR, Hits@k) for performance measurement

When evaluating models, OpenKE can compute metrics both in raw form (considering all entities) and filtered form (excluding other true triples). Performance can also be analyzed separately on the different relation cardinality types, providing more detailed insights into model strengths and weaknesses.

Sources: [benchmarks/WN18/n-n.py]()

---

# Page: YAGO3-10

# YAGO3-10

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [benchmarks/YAGO3-10/1-1.txt](benchmarks/YAGO3-10/1-1.txt)
- [benchmarks/YAGO3-10/1-n.txt](benchmarks/YAGO3-10/1-n.txt)

</details>



YAGO3-10 is a benchmark dataset used for evaluating knowledge graph embedding models in OpenKE. This document provides technical details about the dataset's structure, its usage in the OpenKE framework, and how it fits into the knowledge graph evaluation process. For information about other benchmark datasets, see [FB15K and FB15K237](#5.1) or [WN18 and WN18RR](#5.2).

## Dataset Overview

YAGO (Yet Another Great Ontology) is a large knowledge base derived from Wikipedia, WordNet, and GeoNames. YAGO3-10 is a specific subset of the YAGO3 knowledge base that includes entities with at least 10 relations, creating a dense knowledge graph suitable for comprehensive model evaluation.

### YAGO3-10 Dataset Structure

```mermaid
graph TD
    YAGO3["YAGO3-10 Dataset"]
    Train["train2id.txt: (h_id, t_id, r_id) triplets"]
    Valid["valid2id.txt: (h_id, t_id, r_id) triplets"]
    Test["test2id.txt: (h_id, t_id, r_id) triplets"]
    Entity["entity2id.txt: entity_name entity_id mappings"]
    Relation["relation2id.txt: relation_name relation_id mappings"]
    TypeCon["type_constrain.txt: relation type constraints"]
    
    YAGO3 --> Train
    YAGO3 --> Valid
    YAGO3 --> Test
    YAGO3 --> Entity
    YAGO3 --> Relation
    YAGO3 --> TypeCon
    
    TypeCon --> OneN["1-n.txt: 89 one-to-many relations"]
    TypeCon --> OneOne["1-1.txt: 30 one-to-one relations"]
```

Sources: [README.md:100-117](), [benchmarks/YAGO3-10/1-n.txt:1-90](), [benchmarks/YAGO3-10/1-1.txt:1-31]()

## File Format Specifications

YAGO3-10 follows the standard OpenKE dataset format with the following files:

| File Name | Description |
|-----------|-------------|
| `train2id.txt` | Training triplets in (head_entity_id, tail_entity_id, relation_id) format |
| `valid2id.txt` | Validation triplets for model tuning |
| `test2id.txt` | Test triplets for final evaluation |
| `entity2id.txt` | Maps entity names to their numeric IDs |
| `relation2id.txt` | Maps relation names to their numeric IDs |
| `type_constrain.txt` | Defines type constraints for evaluation |

In the benchmarks directory, YAGO3-10 includes specialized constraint files:
- `1-n.txt`: Contains 89 one-to-many relation constraints
- `1-1.txt`: Contains 30 one-to-one relation constraints

Sources: [README.md:100-117](), [benchmarks/YAGO3-10/1-n.txt:1](), [benchmarks/YAGO3-10/1-1.txt:1]()

## Knowledge Graph Representation

The YAGO3-10 dataset represents knowledge as triplets that are converted to numeric IDs for processing within OpenKE.

### Knowledge Graph Triplet Representation

```mermaid
graph LR
    NL["Natural Language Statement: 
        'Barack Obama was born in Hawaii'"]
    KG["Knowledge Graph Triplet: 
        (Barack_Obama, wasBornIn, Hawaii)"]
    ID["ID Conversion via entity2id.txt & relation2id.txt"]
    Code["OpenKE Internal Representation: 
          (entity_id_1, relation_id_3, entity_id_42)"]
    
    NL --> KG
    KG --> ID
    ID --> Code
```

Sources: [README.md:104-107]()

## Type Constraints

Type constraints are crucial for efficient and realistic evaluation of knowledge graph embedding models. As stated in the OpenKE documentation:

> For those large-scale entity sets, to corrupt all entities with the whole entity set is time-costing. Hence, we also provide the experimental setting named "type constraint" to corrupt entities with some limited entity sets determining by their relations.

The format of these constraint files is:
- First line: Number of relations of this type (89 for 1-n.txt, 30 for 1-1.txt)
- Subsequent lines: Each line contains three integers representing (head_entity_id, tail_entity_id, relation_id)

These constraints ensure that during negative sampling, entities are only replaced with entities of compatible types, making the evaluation both faster and more meaningful.

Sources: [README.md:58-59](), [benchmarks/YAGO3-10/1-n.txt:1-90](), [benchmarks/YAGO3-10/1-1.txt:1-31]()

## Integration with OpenKE

### Data Loading and Model Training

The following diagram illustrates how YAGO3-10 is integrated into the OpenKE training and evaluation pipeline:

```mermaid
graph TD
    YAGO3["YAGO3-10 Dataset Files"]
    PyTorch["PyTorchTrainDataLoader"]
    Models["KGE Models (TransE, TransR, RotatE, etc.)"]
    Evaluation["Evaluation Functions"]
    Results["Performance Metrics"]
    
    YAGO3 --> PyTorch
    PyTorch --> Models
    Models --> Evaluation
    Evaluation --> Results
    
    TypeConst["Type Constraints (1-1.txt, 1-n.txt)"] --> Evaluation
```

Sources: [README.md:47-54](), [README.md:79-99]()

## Usage in Evaluation

YAGO3-10 serves as a standard benchmark for evaluating and comparing different knowledge graph embedding models. Performance is measured using the following metrics:

| Metric | Description |
|--------|-------------|
| Hits@10 | Percentage of test cases where correct entity is ranked in top 10 |
| Hits@3 | Percentage of test cases where correct entity is ranked in top 3 |
| Hits@1 | Percentage of test cases where correct entity is ranked first |
| MR | Mean Rank of correct entities |
| MRR | Mean Reciprocal Rank of correct entities |

OpenKE implements two evaluation settings:
1. **Raw setting**: All corrupted triplets are considered
2. **Filtered setting**: Corrupted triplets that exist in the training, validation, or test sets are removed

The filtered setting ensures that models aren't penalized for ranking existing true triplets higher than the test triplet.

Sources: [README.md:47-54]()

## Dataset Statistics

YAGO3-10 has the following characteristics:
- Contains entities that have at least 10 relations
- Includes 30 one-to-one relations (as defined in 1-1.txt)
- Includes 89 one-to-many relations (as defined in 1-n.txt)

The specific statistics regarding total entities, relations, and triplets in each split (train/valid/test) are defined in their respective data files.

Sources: [benchmarks/YAGO3-10/1-n.txt:1](), [benchmarks/YAGO3-10/1-1.txt:1]()

## Implementation Considerations

When using YAGO3-10 for model evaluation, consider:

1. The dataset size and computational requirements
2. The need for type constraints to make evaluation feasible
3. Appropriate evaluation metrics based on your specific use case
4. The balance between one-to-one and one-to-many relations in your analysis

For details on training specific models on YAGO3-10, refer to the example scripts provided in the OpenKE repository.

Sources: [README.md:79-99](), [README.md:58-59]()

---

# Page: NELL-995

# NELL-995

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [benchmarks/NELL-995/1-1.txt](benchmarks/NELL-995/1-1.txt)
- [benchmarks/NELL-995/1-n.txt](benchmarks/NELL-995/1-n.txt)

</details>



## Purpose and Scope

This document provides a detailed overview of the NELL-995 dataset used as a benchmark in OpenKE. It covers the dataset's structure, format, characteristics, and its usage within the knowledge graph embedding framework. NELL-995 is one of the standard benchmark datasets supported by OpenKE alongside others such as FB15K/FB15K237 (see [FB15K and FB15K237](#5.1)), WN18/WN18RR (see [WN18 and WN18RR](#5.2)), and YAGO3-10 (see [YAGO3-10](#5.3)).

Sources: [README.md:1-169]()

## What is NELL-995

NELL-995 is a knowledge graph dataset derived from the Never-Ending Language Learning (NELL) project. NELL is a computer system developed at Carnegie Mellon University that continuously learns to read the web, extracting structured knowledge in the form of beliefs with associated confidence scores.

The NELL-995 dataset represents a refined subset of these extracted beliefs, organized as a collection of entity-relation-entity triples suitable for knowledge graph embedding tasks. This dataset is particularly valuable for evaluating knowledge graph completion methods due to its diverse relation types and real-world knowledge representation.

```mermaid
graph TD
    subgraph "NELL Knowledge Base"
        NELL["NELL System (Never-Ending Language Learning)"]
        KnowledgeExtraction["Knowledge Extraction from Text"]
        BeliefSystem["Belief System with Confidence Scores"]
    end
    
    subgraph "NELL-995 Dataset"
        Triples["Entity-Relation-Entity Triples"]
        Entities["Entity Set"]
        Relations["Relation Set"]
        RelationTypes["Relation Type Classifications"]
    end
    
    NELL --> KnowledgeExtraction
    KnowledgeExtraction --> BeliefSystem
    BeliefSystem --> Triples
    Triples --> Entities
    Triples --> Relations
    Relations --> RelationTypes
```

Sources: [README.md:53-59](), [benchmarks/NELL-995/1-1.txt:1-234]()

## Dataset Structure and Format

NELL-995 follows the standard data format used in OpenKE, organized into multiple files that define entities, relations, and their interconnections:

### Core Files

- **train2id.txt**: Contains training triples in the format (head_entity_id, tail_entity_id, relation_id)
- **valid2id.txt**: Contains validation triples in the same format
- **test2id.txt**: Contains test triples in the same format
- **entity2id.txt**: Maps entity names to their corresponding IDs
- **relation2id.txt**: Maps relation names to their corresponding IDs

### Relation Type Files

NELL-995 includes specialized files that describe the cardinality of relations:

- **1-1.txt**: Lists relation instances with one-to-one mapping (232 triples in NELL-995)
- **1-n.txt**: Lists relation instances with one-to-many mapping (empty in NELL-995)
- **n-1.txt**: Lists relation instances with many-to-one mapping
- **n-n.txt**: Lists relation instances with many-to-many mapping

```mermaid
flowchart TD
    subgraph "NELL-995 Data Structure"
        EntityMap["entity2id.txt\nEntity to ID Mapping"]
        RelationMap["relation2id.txt\nRelation to ID Mapping"]
        
        subgraph "Triples"
            Train["train2id.txt\nTraining Data"]
            Valid["valid2id.txt\nValidation Data"]
            Test["test2id.txt\nTest Data"]
        end
        
        subgraph "Relation Type Constraints"
            OneToOne["1-1.txt\nOne-to-One Relations"]
            OneToMany["1-n.txt\nOne-to-Many Relations"]
            ManyToOne["n-1.txt\nMany-to-One Relations"]
            ManyToMany["n-n.txt\nMany-to-Many Relations"]
        end
    end
    
    EntityMap --> Train
    RelationMap --> Train
    EntityMap --> Valid
    RelationMap --> Valid
    EntityMap --> Test
    RelationMap --> Test
    
    RelationMap --> OneToOne
    RelationMap --> OneToMany
    RelationMap --> ManyToOne
    RelationMap --> ManyToMany
```

Sources: [README.md:100-118](), [benchmarks/NELL-995/1-1.txt:1-234](), [benchmarks/NELL-995/1-n.txt:1-2]()

## Relation Cardinality Information

The NELL-995 dataset includes a comprehensive categorization of relation types based on their cardinality. This information is critical for knowledge graph embedding models since different relation types may require different modeling approaches.

### One-to-One Relations

The NELL-995 dataset contains 232 one-to-one relation instances, as specified in the `1-1.txt` file. Each line follows the format `head_entity_id tail_entity_id relation_id`. For example:

```
13933 13932 27
10977 10975 27
11620 74536 27
```

In this dataset, the relation ID 27 appears to be a common one-to-one relation type that connects various entity pairs.

### Other Cardinality Types

While the `1-n.txt` file indicates zero one-to-many relations specifically categorized as such, the dataset likely contains other relation types (many-to-one and many-to-many) defined in their respective files. This relation type information helps in configuring appropriate training strategies for different relation patterns.

| Relation Type | Count in NELL-995 | Example File |
|---------------|-------------------|--------------|
| One-to-One    | 232               | 1-1.txt      |
| One-to-Many   | 0                 | 1-n.txt      |
| Many-to-One   | Not specified     | n-1.txt      |
| Many-to-Many  | Not specified     | n-n.txt      |

Sources: [benchmarks/NELL-995/1-1.txt:1-234](), [benchmarks/NELL-995/1-n.txt:1-2]()

## Usage in OpenKE

NELL-995 can be used like other benchmark datasets in OpenKE, following the standard data loading and model training procedures.

### Loading the Dataset

When using NELL-995 in OpenKE, the dataset can be loaded using the data loader classes provided in the framework. This typically involves configuring a data loader to read the appropriate files from the NELL-995 directory:

```python
# Example of loading NELL-995 dataset in OpenKE
from openke.config import Trainer, Tester
from openke.module.model import TransE
from openke.data import TrainDataLoader, TestDataLoader

# Configure the data loader for training
train_dataloader = TrainDataLoader(
    in_path = "./benchmarks/NELL-995/", 
    nbatches = 100,
    threads = 8, 
    sampling_mode = "normal", 
    bern_flag = 1, 
    filter_flag = 1, 
    neg_ent = 25, 
    neg_rel = 0
)

# Configure the data loader for testing
test_dataloader = TestDataLoader("./benchmarks/NELL-995/", "link")
```

### Type Constraint Evaluation

NELL-995 can be used with the "type constraint" evaluation setting mentioned in the OpenKE README. This setting restricts the corruption of entities during evaluation to those that are compatible with the relation's type constraints, which is particularly useful for large-scale knowledge graphs like NELL-995.

```mermaid
flowchart LR
    subgraph "NELL-995 Usage Pipeline"
        Data["NELL-995 Dataset"]
        Loading["DataLoader Configuration"]
        Model["Model Selection & Configuration"]
        Training["Training Process"]
        Evaluation["Evaluation with Type Constraints"]
        Results["Performance Metrics\nHits@10, MRR, etc."]
    end
    
    Data --> Loading
    Loading --> Model
    Model --> Training
    Training --> Evaluation
    Evaluation --> Results
```

Sources: [README.md:46-59]()

## Characteristics and Statistics

NELL-995 has several notable characteristics that make it a valuable benchmark dataset for knowledge graph embedding research:

1. **Real-world knowledge**: Derived from web text, it contains real-world facts rather than artificially constructed knowledge.

2. **Confidence scores**: The original NELL system associates confidence scores with extracted beliefs, though these may not be directly represented in the OpenKE version of the dataset.

3. **Diverse relation types**: Contains relations with varying cardinality, as evidenced by the relation type constraint files.

4. **Challenging for completion tasks**: The dataset presents challenges for knowledge graph completion due to its sparse nature and the presence of complex relation patterns.

## Comparison with Other Benchmark Datasets

While NELL-995 shares the same file format as other OpenKE benchmark datasets, it has distinct characteristics compared to FB15K237, WN18RR, and YAGO3-10:

| Dataset   | Source                         | Key Characteristics                                      |
|-----------|--------------------------------|----------------------------------------------------------|
| NELL-995  | Never-Ending Language Learning | Web-extracted knowledge, confidence-based assertions     |
| FB15K237  | Freebase                       | High-quality curated facts, diverse domains              |
| WN18RR    | WordNet                        | Lexical knowledge, hierarchical relation structure       |
| YAGO3-10  | YAGO                           | Integration of Wikipedia and WordNet, multilingual      |

## Conclusion

NELL-995 represents an important benchmark dataset in the OpenKE framework, offering researchers a real-world knowledge graph extracted from web text. Its diverse relation types and challenging structure make it valuable for evaluating the performance of knowledge graph embedding models, particularly for tasks like link prediction and entity classification.

The dataset follows the standard OpenKE format, making it straightforward to use with the various embedding models implemented in the framework, from translation-based approaches like TransE to more complex models like RotatE.

Sources: [README.md:19-75]()

---

# Page: Examples and Use Cases

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/train_analogy_WN18RR.py](examples/train_analogy_WN18RR.py)
- [examples/train_complex_WN18RR.py](examples/train_complex_WN18RR.py)
- [examples/train_distmult_WN18RR.py](examples/train_distmult_WN18RR.py)
- [examples/train_distmult_WN18RR_adv.py](examples/train_distmult_WN18RR_adv.py)
- [examples/train_rotate_WN18RR_adv.py](examples/train_rotate_WN18RR_adv.py)
- [examples/train_simple_WN18RR.py](examples/train_simple_WN18RR.py)
- [openke/module/model/HolE.py](openke/module/model/HolE.py)

</details>



This page provides practical demonstrations and usage patterns for OpenKE, a knowledge graph embedding toolkit. It covers how to use OpenKE to train and evaluate different knowledge embedding models, and shows integration examples with the broader OpenSKL ecosystem. For detailed information about specific models, refer to [Knowledge Graph Embedding Models](#3), and for training methodologies, see [Training and Evaluation](#4).

## Basic Usage Pattern

OpenKE follows a consistent workflow pattern for training and evaluating knowledge graph embedding models. This pattern is demonstrated in the example scripts provided in the repository.

```mermaid
flowchart LR
    subgraph "Typical OpenKE Workflow"
        A["DataLoader Setup"] --> B["Model Initialization"]
        B --> C["Loss Function Definition"]
        C --> D["Training Configuration"]
        D --> E["Model Training"]
        E --> F["Checkpoint Saving"]
        F --> G["Model Evaluation"]
    end
```

Sources: [examples/train_distmult_WN18RR.py](), [examples/train_complex_WN18RR.py](), [examples/train_rotate_WN18RR_adv.py]()

The following diagram shows how the key components from the example scripts map to actual code entities:

```mermaid
classDiagram
    class TrainDataLoader{
        in_path
        batch_size/nbatches
        threads
        sampling_mode
        bern_flag
        filter_flag
        neg_ent
        neg_rel
        get_ent_tot()
        get_rel_tot()
        get_batch_size()
    }
    
    class TestDataLoader{
        data_path
        test_type
    }
    
    class ModelClass{
        ent_tot
        rel_tot
        dim
        margin
        epsilon
        save_checkpoint()
        load_checkpoint()
    }
    
    class NegativeSampling{
        model
        loss
        batch_size
        regul_rate
    }
    
    class Trainer{
        model
        data_loader
        train_times
        alpha
        use_gpu
        opt_method
        run()
    }
    
    class Tester{
        model
        data_loader
        use_gpu
        run_link_prediction()
    }
    
    TrainDataLoader --> ModelClass : provides entity/relation counts
    ModelClass --> NegativeSampling : model input
    NegativeSampling --> Trainer : model input
    TrainDataLoader --> Trainer : data_loader input
    TestDataLoader --> Tester : data_loader input
    ModelClass --> Tester : model input
```

Sources: [examples/train_distmult_WN18RR.py](), [examples/train_complex_WN18RR.py]()

## Example Scripts

OpenKE provides several example scripts that demonstrate how to train and evaluate different knowledge graph embedding models. These scripts follow the workflow pattern described above and can be used as templates for your own experiments.

### Common Structure of Example Scripts

All example scripts in OpenKE follow a similar structure:

1. Import required modules and components
2. Set up data loaders for training and testing
3. Define the model with appropriate parameters
4. Configure the loss function and training strategy
5. Train the model and save a checkpoint
6. Evaluate the model on test data

### Translation-based Models Example

The following example demonstrates how to train and evaluate a TransE model on the FB15K237 dataset:

```mermaid
sequenceDiagram
    participant User
    participant DataLoader as "TrainDataLoader/TestDataLoader"
    participant Model as "TransE Model"
    participant Strategy as "NegativeSampling"
    participant Trainer as "Trainer"
    participant Tester as "Tester"
    
    User->>DataLoader: Initialize with FB15K237 path
    User->>Model: Create TransE model
    User->>Strategy: Configure NegativeSampling with model
    User->>Trainer: Setup trainer with model & dataloader
    User->>Trainer: Start training (trainer.run())
    Trainer->>Model: Train model
    User->>Model: Save checkpoint
    User->>Model: Load checkpoint for testing
    User->>Tester: Initialize tester with model & test_dataloader
    User->>Tester: Evaluate with run_link_prediction()
    Tester->>User: Return evaluation metrics
```

Sources: [README.md:94-99]()

### Complex Space Models Example

Here's an example of training the RotatE model with adversarial negative sampling on the WN18RR dataset:

```python
# Key components from examples/train_rotate_WN18RR_adv.py

# 1. Data loading
train_dataloader = TrainDataLoader(
    in_path = "./benchmarks/WN18RR/", 
    batch_size = 2000,
    sampling_mode = "cross", 
    neg_ent = 64
)
test_dataloader = TestDataLoader("./benchmarks/WN18RR/", "link")

# 2. Model definition
rotate = RotatE(
    ent_tot = train_dataloader.get_ent_tot(),
    rel_tot = train_dataloader.get_rel_tot(),
    dim = 1024,
    margin = 6.0
)

# 3. Loss function with adversarial learning
model = NegativeSampling(
    model = rotate, 
    loss = SigmoidLoss(adv_temperature = 2)
)

# 4. Training
trainer = Trainer(model=model, data_loader=train_dataloader, 
                  train_times=6000, alpha=2e-5, use_gpu=True)
trainer.run()

# 5. Evaluation
tester = Tester(model=rotate, data_loader=test_dataloader, use_gpu=True)
tester.run_link_prediction(type_constrain=False)
```

Sources: [examples/train_rotate_WN18RR_adv.py]()

### Bilinear Models Example

Here's how to train and evaluate the DistMult model:

```python
# Key components from examples/train_distmult_WN18RR.py

# Model definition
distmult = DistMult(
    ent_tot = train_dataloader.get_ent_tot(),
    rel_tot = train_dataloader.get_rel_tot(),
    dim = 200
)

# Loss function
model = NegativeSampling(
    model = distmult, 
    loss = SoftplusLoss(),
    batch_size = train_dataloader.get_batch_size(), 
    regul_rate = 1.0
)

# Training
trainer = Trainer(model=model, data_loader=train_dataloader, 
                  train_times=2000, alpha=0.5, use_gpu=True, 
                  opt_method="adagrad")
```

Sources: [examples/train_distmult_WN18RR.py]()

## Advanced Usage Patterns

### Adversarial Training

OpenKE supports adversarial negative sampling for training models, which has been shown to improve performance on knowledge graph completion tasks. The following diagram illustrates how adversarial training is implemented:

```mermaid
flowchart TD
    subgraph "Adversarial Training Process"
        A["Initialize model"] --> B["Set up negative sampling"]
        B --> C["Configure SigmoidLoss with adv_temperature"]
        C --> D["Train model with adversarial learning"]
        D --> E["Evaluate model performance"]
    end
    
    subgraph "Code Components"
        F["RotatE or DistMult"] --> G["NegativeSampling"]
        G --> H["SigmoidLoss(adv_temperature=X)"]
        H --> I["Trainer(...)"]
    end
```

Sources: [examples/train_rotate_WN18RR_adv.py](), [examples/train_distmult_WN18RR_adv.py]()

Examples using adversarial training:

1. RotatE with adversarial learning:
   ```python
   # From examples/train_rotate_WN18RR_adv.py
   model = NegativeSampling(
       model = rotate, 
       loss = SigmoidLoss(adv_temperature = 2),
       batch_size = train_dataloader.get_batch_size()
   )
   ```

2. DistMult with adversarial learning:
   ```python
   # From examples/train_distmult_WN18RR_adv.py
   model = NegativeSampling(
       model = distmult, 
       loss = SigmoidLoss(adv_temperature = 0.5),
       batch_size = train_dataloader.get_batch_size(), 
       l3_regul_rate = 0.000005
   )
   ```

Sources: [examples/train_rotate_WN18RR_adv.py](), [examples/train_distmult_WN18RR_adv.py]()

### Different Loss Functions

OpenKE supports different loss functions for training knowledge graph embedding models. The most commonly used ones are:

| Loss Function | Description | Typically Used With |
|---------------|-------------|---------------------|
| `SoftplusLoss` | Standard softplus loss function | DistMult, ComplEx, SimplE, Analogy |
| `SigmoidLoss` | Sigmoid loss with optional adversarial training | TransE, RotatE, and models with adversarial training |

Sources: [examples/train_distmult_WN18RR.py](), [examples/train_complex_WN18RR.py](), [examples/train_rotate_WN18RR_adv.py]()

### Parameter Tuning

Different models and datasets require different hyperparameters for optimal performance. Here's a comparison of typical parameters used in example scripts:

| Model | Dataset | Dimension | Learning Rate (alpha) | Training Epochs | Optimizer | Regularization |
|-------|---------|-----------|----------------------|-----------------|-----------|----------------|
| DistMult | WN18RR | 200 | 0.5 | 2000 | adagrad | 1.0 |
| ComplEx | WN18RR | 200 | 0.5 | 2000 | adagrad | 1.0 |
| SimplE | WN18RR | 200 | 0.5 | 2000 | adagrad | 1.0 |
| Analogy | WN18RR | 200 | 0.5 | 2000 | adagrad | 1.0 |
| RotatE+adv | WN18RR | 1024 | 2e-5 | 6000 | adam | 0.0 |
| DistMult+adv | WN18RR | 1024 | 0.002 | 400 | adam | l3_regul_rate=0.000005 |

Sources: [examples/train_distmult_WN18RR.py](), [examples/train_complex_WN18RR.py](), [examples/train_simple_WN18RR.py](), [examples/train_analogy_WN18RR.py](), [examples/train_rotate_WN18RR_adv.py](), [examples/train_distmult_WN18RR_adv.py]()

## Integration with OpenSKL

OpenKE serves as a core component in the OpenSKL ecosystem, providing knowledge embeddings that can be used in various downstream applications.

```mermaid
flowchart TD
    subgraph "OpenKE Integration"
        A["OpenKE"] --> B["Pre-trained Embeddings"]
        B --> C["Knowledge-Plugin"]
        
        D["ERNIE"] --> E["Question Answering"]
        D["ERNIE"] --> F["Relation Extraction"]
        
        C --> G["NLP Applications"]
        C --> E
        C --> F
    end
    
    subgraph "Pre-trained Resources"
        B --- B1["Wikidata Embeddings"]
        B --- B2["Freebase Embeddings"]
        B --- B3["XLORE Embeddings"]
    end
```

Sources: [README.md:134-168]()

### Using Pre-trained Embeddings

OpenKE provides pre-trained embeddings for several large-scale knowledge graphs:

1. **Wikidata**: Contains 20,982,733 entities, 594 relations and 68,904,773 triplets
   - TransE version available
   - TransR version available for Wikidata-5M (5,040,986 entities)

2. **Freebase**: Contains 86,054,151 entities, 14,824 relations and 338,586,276 triplets
   - TransE version available

3. **XLORE**: Contains 10,572,209 entities, 138,581 relations and 35,954,249 triplets
   - TransE version available

These pre-trained embeddings can be downloaded from the OpenKE website and used directly in downstream applications.

Sources: [README.md:154-165]()

### Knowledge-Plugin Integration

The pre-trained knowledge embeddings from OpenKE can be used with Knowledge-Plugin to enhance pre-trained language models:

```mermaid
sequenceDiagram
    participant OpenKE
    participant ResourceDB as "Pre-trained Embeddings"
    participant KPlugin as "Knowledge-Plugin"
    participant BERT as "Pre-trained Language Model"
    participant Application as "NLP Application"
    
    OpenKE->>ResourceDB: Generate knowledge embeddings
    ResourceDB->>KPlugin: Load embeddings
    KPlugin->>BERT: Inject knowledge
    BERT->>Application: Enhanced model performance
    Note over Application: Up to 8% improvement on question answering
```

Sources: [README.md:166-168]()

## Best Practices

Based on the examples provided in the OpenKE repository, here are some best practices for using OpenKE:

1. **Model Selection**: Choose the appropriate model based on your knowledge graph structure and task requirements.
   - Translation-based models (TransE, TransH, TransR) are suitable for hierarchical and compositional relations
   - Complex space models (RotatE, ComplEx, HolE) often achieve better performance on standard benchmarks
   - Bilinear models (DistMult, SimplE, Analogy) are more computationally efficient

2. **Hyperparameter Selection**:
   - Use larger embedding dimensions (e.g., 1024) for complex datasets
   - Apply adversarial training for improved performance
   - Adjust regularization rate based on model complexity and dataset size

3. **Evaluation Strategy**:
   - Use link prediction with filtering to get accurate performance metrics
   - Consider type constraints for large-scale knowledge graphs
   - Compare multiple metrics (Hits@10, Hits@3, Hits@1, MRR) for comprehensive evaluation

Sources: [README.md:47-76](), [examples/train_rotate_WN18RR_adv.py](), [examples/train_distmult_WN18RR.py]()

---

# Page: Example Scripts

# Example Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/train_analogy_WN18RR.py](examples/train_analogy_WN18RR.py)
- [examples/train_complex_WN18RR.py](examples/train_complex_WN18RR.py)
- [examples/train_distmult_WN18RR.py](examples/train_distmult_WN18RR.py)
- [examples/train_distmult_WN18RR_adv.py](examples/train_distmult_WN18RR_adv.py)
- [examples/train_rotate_WN18RR_adv.py](examples/train_rotate_WN18RR_adv.py)
- [examples/train_simple_WN18RR.py](examples/train_simple_WN18RR.py)
- [openke/module/model/HolE.py](openke/module/model/HolE.py)

</details>



This page provides detailed documentation for the example scripts included in the OpenKE repository. These scripts demonstrate how to use the OpenKE framework to train and evaluate different knowledge graph embedding models on benchmark datasets. For information about the models themselves, see [Knowledge Graph Embedding Models](#3).

## Purpose and Organization

The example scripts serve as practical demonstrations of how to use OpenKE's components to:

1. Load knowledge graph data
2. Configure embedding models
3. Set up training parameters
4. Train models on benchmark datasets
5. Evaluate model performance using link prediction

These scripts are located in the `examples/` directory of the repository and follow a consistent naming convention: `train_[model]_[dataset].py` where `[model]` is the knowledge graph embedding model being used (e.g., `transe`, `rotate`, `distmult`) and `[dataset]` is the benchmark dataset (e.g., `FB15K237`, `WN18RR`).

Sources: [README.md:94-99]()

## Common Structure of Example Scripts

All example scripts follow a similar structure that demonstrates the standard workflow for training and evaluating knowledge graph embedding models using OpenKE.

```mermaid
flowchart TD
    subgraph "Example Script Structure"
        A["Import OpenKE Components"] --> B["Initialize Data Loaders"]
        B --> C["Define Model"]
        C --> D["Configure Loss Function & Strategy"]
        D --> E["Train Model"]
        E --> F["Save Checkpoint"]
        F --> G["Load Checkpoint"]
        G --> H["Evaluate Model"]
    end
```

Sources: [examples/train_rotate_WN18RR_adv.py:1-48](), [examples/train_simple_WN18RR.py:1-48](), [examples/train_complex_WN18RR.py:1-46]()

### 1. Importing Required Components

Each example script begins by importing the necessary OpenKE components:

```mermaid
flowchart LR
    subgraph "OpenKE Imports"
        A["openke"] --> B["config\n(Trainer, Tester)"]
        A --> C["module.model\n(TransE, RotatE, etc.)"]
        A --> D["module.loss\n(SoftplusLoss, SigmoidLoss)"]
        A --> E["module.strategy\n(NegativeSampling)"]
        A --> F["data\n(TrainDataLoader, TestDataLoader)"]
    end
```

Sources: [examples/train_distmult_WN18RR.py:1-6](), [examples/train_rotate_WN18RR_adv.py:1-6]()

### 2. Data Loading Configuration

All scripts set up data loaders for both training and testing:

```mermaid
flowchart TD
    subgraph "Data Loading System"
        A["TrainDataLoader"] --> |"Parameters"| B["in_path\n(dataset directory)"]
        A --> |"Parameters"| C["batch_size/nbatches\n(training batch configuration)"]
        A --> |"Parameters"| D["sampling_mode\n(normal/cross)"]
        A --> |"Parameters"| E["filter_flag\n(filter existing triples)"]
        A --> |"Parameters"| F["neg_ent\n(negative entity samples)"]
        
        G["TestDataLoader"] --> |"Parameters"| H["dataset_path"]
        G --> |"Parameters"| I["task_type\n(link prediction)"]
    end
```

Sources: [examples/train_rotate_WN18RR_adv.py:8-21](), [examples/train_simple_WN18RR.py:8-21]()

### 3. Model Definition

Each script defines a specific knowledge graph embedding model:

```mermaid
flowchart LR
    subgraph "Model Definition"
        A["Model Constructor\n(TransE, RotatE, etc.)"] --> B["ent_tot\n(entity count)"]
        A --> C["rel_tot\n(relation count)"]
        A --> D["dim\n(embedding dimension)"]
        A --> E["Other Model-Specific\nParameters"]
    end
```

Sources: [examples/train_rotate_WN18RR_adv.py:23-30](), [examples/train_complex_WN18RR.py:23-28]()

### 4. Loss Function and Training Strategy

All scripts define a loss function and training strategy:

```mermaid
flowchart TD
    subgraph "Training Configuration"
        A["NegativeSampling"] --> B["model\n(the embedding model)"]
        A --> C["loss\n(SoftplusLoss/SigmoidLoss)"]
        A --> D["batch_size"]
        A --> E["regul_rate\n(regularization)"]
        
        F["Trainer"] --> G["model\n(the negative sampling model)"]
        F --> H["data_loader"]
        F --> I["train_times\n(iterations)"]
        F --> J["alpha\n(learning rate)"]
        F --> K["use_gpu\n(GPU acceleration)"]
        F --> L["opt_method\n(optimizer)"]
    end
```

Sources: [examples/train_distmult_WN18RR.py:31-40](), [examples/train_rotate_WN18RR_adv.py:33-41]()

### 5. Model Training and Evaluation

Finally, all scripts train the model, save the checkpoint, load it, and run the evaluation:

```mermaid
flowchart TD
    subgraph "Training and Evaluation Process"
        A["trainer.run()"] --> B["model.save_checkpoint()"]
        B --> C["model.load_checkpoint()"]
        C --> D["tester = Tester()"]
        D --> E["tester.run_link_prediction()"]
    end
```

Sources: [examples/train_distmult_WN18RR.py:41-47](), [examples/train_complex_WN18RR.py:39-46]()

## Example Scripts by Model Type

The example scripts are organized by model type. Each script demonstrates how to train and evaluate a specific knowledge graph embedding model.

### Translation-based Models

These scripts demonstrate the use of translation-based models:

| Script Filename | Model | Dataset | Features |
|-----------------|-------|---------|----------|
| train_transe_FB15K237.py | TransE | FB15K237 | Basic translation model |
| train_transh_FB15K237.py | TransH | FB15K237 | Translation on hyperplanes |
| train_transr_FB15K237.py | TransR | FB15K237 | Translation with relation-specific spaces |
| train_transd_FB15K237.py | TransD | FB15K237 | Dynamic mapping matrices |

Sources: [README.md:25-29]()

### Bilinear Models

These scripts demonstrate the use of bilinear models:

| Script Filename | Model | Dataset | Features |
|-----------------|-------|---------|----------|
| train_distmult_WN18RR.py | DistMult | WN18RR | Bilinear diagonal model |
| train_simple_WN18RR.py | SimplE | WN18RR | Interpretable bilinear model |
| train_analogy_WN18RR.py | Analogy | WN18RR | Analogy-based bilinear model |

Sources: [examples/train_distmult_WN18RR.py](), [examples/train_simple_WN18RR.py](), [examples/train_analogy_WN18RR.py]()

### Complex Space Models

These scripts demonstrate the use of complex space models:

| Script Filename | Model | Dataset | Features |
|-----------------|-------|---------|----------|
| train_complex_WN18RR.py | ComplEx | WN18RR | Complex-valued embeddings |
| train_rotate_WN18RR_adv.py | RotatE | WN18RR | Rotation in complex space |

Sources: [examples/train_complex_WN18RR.py](), [examples/train_rotate_WN18RR_adv.py]()

## Training Strategies

The example scripts demonstrate two main training strategies:

### Standard Training

Standard training uses basic negative sampling and optimization:

```mermaid
flowchart TD
    subgraph "Standard Training"
        A["NegativeSampling"] --> B["SoftplusLoss"]
        A --> C["Regularization"]
        A --> D["Optimization"]
        D --> E["adagrad optimizer"]
        D --> F["fixed learning rate"]
    end
```

Sources: [examples/train_distmult_WN18RR.py:31-40](), [examples/train_simple_WN18RR.py:31-40]()

### Adversarial Training

Adversarial training uses self-adversarial negative sampling for improved performance:

```mermaid
flowchart TD
    subgraph "Adversarial Training"
        A["NegativeSampling"] --> B["SigmoidLoss with\nadv_temperature"]
        A --> C["L3 Regularization"]
        A --> D["Optimization"]
        D --> E["adam optimizer"]
        D --> F["learning rate decay"]
    end
```

Sources: [examples/train_rotate_WN18RR_adv.py:33-41](), [examples/train_distmult_WN18RR_adv.py:33-41]()

## Customizing Example Scripts

Users can customize the example scripts by:

1. Changing the dataset path to use different knowledge graphs
2. Adjusting hyperparameters such as embedding dimensions, learning rates, and regularization rates
3. Switching between different models or loss functions
4. Modifying the training strategy and negative sampling parameters

The following table shows key parameters that can be adjusted:

| Component | Parameter | Description | Typical Values |
|-----------|-----------|-------------|----------------|
| TrainDataLoader | in_path | Dataset directory | "./benchmarks/WN18RR/" |
| TrainDataLoader | batch_size/nbatches | Training batch configuration | 100-2000 |
| TrainDataLoader | sampling_mode | Negative sampling method | "normal"/"cross" |
| TrainDataLoader | neg_ent | Number of negative entity samples | 25-64 |
| Model | dim | Embedding dimension | 200-1024 |
| Model | margin | Margin for loss function | 1.0-6.0 |
| NegativeSampling | regul_rate | Regularization rate | 0.0-1.0 |
| Trainer | train_times | Number of training epochs | 400-6000 |
| Trainer | alpha | Learning rate | 0.002-0.5 |
| Trainer | opt_method | Optimization method | "adagrad"/"adam" |

Sources: [examples/train_rotate_WN18RR_adv.py:9-41](), [examples/train_distmult_WN18RR.py:9-40]()

## Running Example Scripts

Example scripts can be run directly from the command line:

```
python examples/train_transe_FB15K237.py
```

The script will:
1. Load the specified dataset
2. Initialize and train the model
3. Save the model checkpoint to the specified location
4. Load the checkpoint and run evaluation
5. Output evaluation metrics including Hits@10, Hits@3, Hits@1, MR, and MRR

Sources: [README.md:94-99]()

## Relationship to OpenKE Framework

Example scripts integrate with the broader OpenKE framework as shown below:

```mermaid
flowchart TD
    subgraph "OpenKE Framework Integration"
        subgraph "Example Scripts"
            A["Model Training Scripts"]
            B["Evaluation Scripts"]
        end
        
        subgraph "OpenKE Core Components"
            C["Data System"]
            D["Models"]
            E["Training System"]
            F["Evaluation System"]
        end
        
        A --> C
        A --> D
        A --> E
        B --> D
        B --> F
        
        C --> G["Benchmark Datasets"]
        D --> H["Knowledge Graph\nEmbedding Models"]
        E --> I["Optimization\nStrategies"]
        F --> J["Evaluation\nMetrics"]
    end
```

Sources: [README.md:5-19]()

The example scripts serve as practical demonstrations of how the different components of OpenKE work together to train and evaluate knowledge graph embedding models.

---

# Page: Integration with OpenSKL

# Integration with OpenSKL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document describes how OpenKE integrates with the broader OpenSKL ecosystem, detailing the relationships between OpenKE and other components, the flow of data, and how OpenKE's knowledge embeddings enable various downstream applications. For information about using OpenKE itself, see [Example Scripts](#6.1).

## What is OpenSKL?

OpenSKL (Open Structured Knowledge and Language) is a project that aims to harness the power of both structured knowledge and natural languages through representation learning. OpenKE serves as a foundational component in this ecosystem, providing the knowledge embedding capabilities that other tools can build upon.

```mermaid
graph TD
    subgraph "OpenSKL Project Categories"
        Algorithm["Algorithm Projects"]
        Resource["Knowledge Resources"]
        Application["Applications"]
    end
    
    subgraph "Algorithm Components"
        OpenKE["OpenKE: Knowledge Graph Embedding"]
        ERNIE["ERNIE: Enhanced Language Models"]
        OpenNE["OpenNE: Network Embedding"]
        OpenNRE["OpenNRE: Relation Extraction"]
    end
    
    Algorithm --> OpenKE
    Algorithm --> ERNIE
    Algorithm --> OpenNE
    Algorithm --> OpenNRE
    
    OpenKE --> Resource
    Resource --> Application
```

Sources: [README.md:135-168]()

## OpenKE's Position in the OpenSKL Ecosystem

OpenKE serves as a foundational algorithmic component in the OpenSKL ecosystem, focusing specifically on knowledge graph embedding. It provides the structured knowledge representations that other components can leverage for various NLP tasks.

```mermaid
flowchart TD
    subgraph "OpenSKL Ecosystem"
        subgraph "Algorithm Layer"
            OpenKE["OpenKE
            Knowledge Graph Embedding"]
            ERNIE["ERNIE
            Knowledge-Enhanced PLM"]
            OpenNE["OpenNE
            Network Embedding"]
            OpenNRE["OpenNRE
            Neural Relation Extraction"]
        end
        
        subgraph "Resource Layer"
            Wikidata["Wikidata Embeddings"]
            Freebase["Freebase Embeddings"]
            XLORE["XLORE Embeddings"]
        end
        
        subgraph "Application Layer"
            KnowledgePlugin["Knowledge-Plugin"]
            QA["Question Answering"]
            RE["Relation Extraction"]
            NLPTasks["Other NLP Tasks"]
        end
    end
    
    OpenKE --> Wikidata
    OpenKE --> Freebase
    OpenKE --> XLORE
    
    Wikidata --> KnowledgePlugin
    Freebase --> KnowledgePlugin
    XLORE --> KnowledgePlugin
    
    KnowledgePlugin --> QA
    KnowledgePlugin --> RE
    KnowledgePlugin --> NLPTasks
    
    ERNIE --> QA
    ERNIE --> RE
    
    OpenNRE --> RE
    OpenNE --> NLPTasks
```

Sources: [README.md:135-168]()

## Key Components and Their Relationships

The OpenSKL ecosystem consists of algorithmic components that relate to each other in specific ways:

| Component | Description | Relation to OpenKE |
|-----------|-------------|-------------------|
| **OpenKE** | Toolkit for knowledge graph embedding | Core component that provides knowledge representations |
| **ERNIE** | Toolkit for augmenting pre-trained language models with KG representations | Uses OpenKE's knowledge embeddings to enhance language models |
| **OpenNE** | Toolkit for network embedding | Complements OpenKE by handling general graph structures |
| **OpenNRE** | Toolkit for neural relation extraction | Can use knowledge from OpenKE to improve relation extraction |
| **Knowledge-Plugin** | Toolkit for injecting knowledge into pre-trained language models | Directly uses OpenKE's embeddings to enhance language models |

Sources: [README.md:138-154]()

## Knowledge Resources Generated by OpenKE

OpenKE provides pre-trained embeddings for several large-scale knowledge graphs, which are then used by other components in the OpenSKL ecosystem:

```mermaid
graph TD
    subgraph "OpenKE Knowledge Resources"
        subgraph "Wikidata Resources"
            Wikidata["Wikidata
            20.9M entities, 594 relations
            68.9M triplets"]
            Wikidata5M["Wikidata-5M
            5M entities, 927 relations
            24.3M triplets"]
        end
        
        subgraph "Freebase Resources"
            Freebase["Freebase
            86M entities, 14.8K relations
            338.6M triplets"]
        end
        
        subgraph "XLORE Resources"
            XLORE["XLORE (Chinese KG)
            10.6M entities, 138.6K relations
            36M triplets"]
        end
    end
    
    subgraph "Embedding Techniques"
        TransE["TransE Embeddings"]
        TransR["TransR Embeddings"]
    end
    
    Wikidata --> TransE
    Wikidata5M --> TransR
    Freebase --> TransE
    XLORE --> TransE
```

Sources: [README.md:155-165]()

## Technical Integration Flow

This diagram illustrates the specific technical integration flow from OpenKE-generated embeddings to applications through Knowledge-Plugin:

```mermaid
flowchart TD
    subgraph "OpenKE"
        TrainSystem["train_model() Method"]
        EvalSystem["test_model() Method"]
        Models["KGE Models (TransE, TransR, etc.)"]
    end
    
    subgraph "Embedding Resources"
        WikidataEmb["Wikidata Embeddings"]
        FreebaseEmb["Freebase Embeddings"]
        XLOREEmb["XLORE Embeddings"]
    end
    
    subgraph "Knowledge-Plugin"
        KnowledgeInjector["Knowledge Injector"]
        EntityLinker["Entity Linker"]
        AttentionEnhancer["Attention Enhancement"]
    end
    
    subgraph "Applications"
        BERT["BERT Model"]
        QA["Question Answering System"]
        RE["Relation Extraction System"]
    end
    
    TrainSystem --> Models
    Models --> WikidataEmb
    Models --> FreebaseEmb
    Models --> XLOREEmb
    
    WikidataEmb --> KnowledgeInjector
    EntityLinker --> KnowledgeInjector
    
    KnowledgeInjector --> BERT
    BERT --> QA
    BERT --> RE
```

Sources: [README.md:166-168]()

## Example Application: Enhancing BERT with TransR Embeddings

The README specifically mentions using TransR embeddings of Wikidata-5M with BERT through the Knowledge-Plugin as an example of OpenKE's application within the OpenSKL ecosystem. This integration reportedly provides up to 8% improvement on question answering tasks without fine-tuning the original model.

The integration process works as follows:

1. OpenKE is used to generate TransR embeddings for Wikidata-5M
2. These embeddings are structured and optimized for knowledge representation
3. Knowledge-Plugin connects these embeddings to BERT's architecture
4. The enhanced BERT model benefits from structured knowledge without requiring retraining

This demonstrates how OpenKE's knowledge representations can complement language models by providing structured knowledge that pure text-based models might not capture effectively.

Sources: [README.md:167-168]()

## Benefits of Integration

The integration of OpenKE with the broader OpenSKL ecosystem provides several advantages:

1. **Complementary Capabilities**: OpenKE's knowledge graph embeddings complement the language understanding of models like BERT
2. **Improved Performance**: Applications show measurable improvements in knowledge-intensive tasks
3. **Modular Design**: Components can be used independently or together as needed
4. **Resource Sharing**: Pre-trained embeddings can be reused across multiple applications
5. **Flexible Implementation**: Different embedding techniques (TransE, TransR) can be selected based on specific requirements

Sources: [README.md:135-168]()

---

# Page: Advanced Usage Patterns

# Advanced Usage Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [examples/train_analogy_WN18RR.py](examples/train_analogy_WN18RR.py)
- [examples/train_complex_WN18RR.py](examples/train_complex_WN18RR.py)
- [examples/train_distmult_WN18RR.py](examples/train_distmult_WN18RR.py)
- [examples/train_distmult_WN18RR_adv.py](examples/train_distmult_WN18RR_adv.py)
- [examples/train_rotate_WN18RR_adv.py](examples/train_rotate_WN18RR_adv.py)
- [examples/train_simple_WN18RR.py](examples/train_simple_WN18RR.py)
- [openke/module/model/HolE.py](openke/module/model/HolE.py)

</details>



## Purpose and Scope

This document outlines advanced usage patterns for OpenKE (Open Knowledge Embedding toolkit) that go beyond basic training and evaluation workflows. It focuses on customization techniques, optimization strategies, and integration methods to help you effectively leverage OpenKE for sophisticated knowledge graph embedding tasks. For basic usage information, see [Installation and Setup](#1.2) and [Example Scripts](#6.1).

## Customizing Training Configurations

### Advanced Negative Sampling

OpenKE provides multiple negative sampling strategies that can significantly impact model performance:

```mermaid
flowchart TD
    subgraph "Negative Sampling Strategies"
        normal["Normal Sampling"]
        cross["Cross Sampling"]
        bernoulli["Bernoulli Sampling"]
    end
    
    normal --> ns1["sampling_mode='normal'"]
    cross --> ns2["sampling_mode='cross'"]
    bernoulli --> ns3["bern_flag=1"]
    
    subgraph "Customization Parameters"
        ns1 --> dll["TrainDataLoader"]
        ns2 --> dll
        ns3 --> dll
        neg_ent["neg_ent: # negative entities"]
        neg_rel["neg_rel: # negative relations"]
        neg_ent --> dll
        neg_rel --> dll
    end
```

The sampling strategy can be configured in `TrainDataLoader`:

| Strategy | Description | When to Use |
|----------|-------------|-------------|
| Normal | Randomly replaces head or tail entities | General purpose |
| Cross | Corrupts both head and tail entities | Complex relation patterns |
| Bernoulli | Uses entity frequency to decide corruption | When relation directionality matters |

Sources: [examples/train_rotate_WN18RR_adv.py](), [examples/train_distmult_WN18RR.py]()

### Regularization Techniques

OpenKE supports multiple regularization techniques to prevent overfitting:

```mermaid
flowchart TD
    subgraph "Regularization Approaches"
        l2["L2 Regularization"]
        l3["L3 Regularization"]
    end
    
    l2 --> reg1["regul_rate parameter"]
    l3 --> reg2["l3_regul_rate parameter"]
    
    reg1 --> ns["NegativeSampling"]
    reg2 --> ns
```

Different regularization techniques work better with specific models:

| Regularization | Parameter | Recommended Models |
|----------------|-----------|-------------------|
| L2 | `regul_rate` | TransE, TransR, RESCAL |
| L3 | `l3_regul_rate` | ComplEx, DistMult |

Example of L3 regularization for Complex Space models:

```python
model = NegativeSampling(
    model = distmult, 
    loss = SigmoidLoss(adv_temperature = 0.5),
    batch_size = train_dataloader.get_batch_size(), 
    l3_regul_rate = 0.000005
)
```

Sources: [examples/train_distmult_WN18RR_adv.py](), [examples/train_complex_WN18RR.py](), [openke/module/model/HolE.py:97-98]()

### Adversarial Training

For state-of-the-art performance, adversarial training can be implemented using the `SigmoidLoss` with an adversarial temperature parameter:

```mermaid
flowchart TD
    subgraph "Adversarial Training Configuration"
        adv["SigmoidLoss with adv_temperature"]
        ns["NegativeSampling"]
        trainer["Trainer"]
    end
    
    adv --> ns
    ns --> trainer
```

Example configuration:

```python
model = NegativeSampling(
    model = rotate, 
    loss = SigmoidLoss(adv_temperature = 2),
    batch_size = train_dataloader.get_batch_size(), 
    regul_rate = 0.0
)
```

The adversarial temperature controls the focus on difficult negative samples. Higher values emphasize difficult samples more strongly.

Sources: [examples/train_rotate_WN18RR_adv.py](), [examples/train_distmult_WN18RR_adv.py]()

## Model Customization and Extension

### Creating Custom Knowledge Graph Embedding Models

OpenKE allows you to create custom models by extending the base `Model` class:

```mermaid
classDiagram
    class Model {
        +__init__(ent_tot, rel_tot)
        +forward(data)
        +predict(data)
        +regularization(data)
    }
    
    class CustomModel {
        +__init__(ent_tot, rel_tot, dim, ...)
        +_calc(h, t, r, mode)
        +forward(data)
        +regularization(data)
        +predict(data)
    }
    
    Model <|-- CustomModel
```

A custom model must implement the following methods:

1. `__init__()`: Initialize model parameters
2. `_calc()`: Core scoring function for triplets
3. `forward()`: Process batch data and calculate scores
4. `regularization()`: Calculate regularization term
5. `predict()`: Generate predictions for evaluation

The HolE model is a good example of a custom model implementation that extends the base Model class, as seen in [openke/module/model/HolE.py]().

Sources: [openke/module/model/HolE.py]()

### Combining Multiple Models

You can create ensemble models by combining multiple base models:

```mermaid
flowchart TD
    subgraph "Model Ensemble Architecture"
        model1["Base Model 1"]
        model2["Base Model 2"]
        ensemble["Ensemble Model"]
    end
    
    model1 --> ensemble
    model2 --> ensemble
    ensemble --> prediction["Final Prediction"]
```

Implementation approach:
1. Train multiple models separately
2. Load their checkpoints
3. Create a custom model that combines their predictions

## Performance Optimization

### GPU Acceleration

To maximize GPU utilization and training speed:

```mermaid
flowchart TD
    subgraph "GPU Optimization Parameters"
        gpu["use_gpu=True"]
        batch["batch_size"]
        threads["threads"]
        opt["opt_method"]
    end
    
    gpu --> trainer["Trainer"]
    batch --> dataloader["TrainDataLoader"]
    threads --> dataloader
    opt --> trainer
```

Recommended settings for different GPU configurations:

| GPU Memory | Batch Size | Dimension | Models |
|------------|------------|-----------|--------|
| 8GB | 1000-2000 | 100-200 | All models |
| 12GB+ | 2000-5000 | 200-1024 | All models |
| 24GB+ | 5000-10000 | 1024+ | ComplEx, RotatE |

For memory-intensive models like RotatE, you may need to reduce batch size or dimension:

```python
# Memory-efficient configuration for large models
rotate = RotatE(
    ent_tot = train_dataloader.get_ent_tot(),
    rel_tot = train_dataloader.get_rel_tot(),
    dim = 512,  # Reduced from 1024
    margin = 6.0,
    epsilon = 2.0,
)
```

Sources: [examples/train_rotate_WN18RR_adv.py](), [examples/train_complex_WN18RR.py]()

### C++ Backend Optimization

OpenKE utilizes a C++ backend for data processing and negative sampling to improve performance:

```mermaid
flowchart TD
    subgraph "C++ Backend Utilization"
        compile["Compile C++ Backend"]
        threads["Set Thread Count"]
        dataload["Optimize Data Loading"]
    end
    
    compile --> make["bash make.sh"]
    threads --> dll["threads parameter in TrainDataLoader"]
    dataload --> batch["batch_size parameter"]
```

For optimal performance:
1. Ensure C++ backend is properly compiled using [make.sh]()
2. Adjust thread count based on available CPU cores
3. Optimize batch size based on memory and processing capabilities

Sources: [README.md:91-93]()

## Working with Large-scale Knowledge Graphs

### Memory-efficient Training Strategies

When working with very large knowledge graphs (e.g., Wikidata, Freebase):

```mermaid
flowchart TD
    subgraph "Large-scale KG Training Strategies"
        dim["Reduce Embedding Dimension"]
        batch["Decrease Batch Size"]
        neg["Limit Negative Samples"]
        subset["Train on Core Subgraph"]
    end
    
    dim --> model["Model Configuration"]
    batch --> dll["TrainDataLoader Configuration"]
    neg --> dll
    subset --> data["Data Preparation"]
```

Memory optimization techniques:
1. Reduce embedding dimension (e.g., 50-100 instead of 200-1024)
2. Use smaller batch sizes
3. Limit number of negative samples
4. Consider training initially on a core subgraph (like Wikidata-5M)

Sources: [README.md:157-158]()

### Incremental Training

For extremely large knowledge graphs, incremental training helps manage memory constraints:

1. Train first on a core subset of the knowledge graph
2. Save checkpoint
3. Continue training with additional data or fine-tune on specific relations

```python
# Initial training on core subset
trainer.run()
model.save_checkpoint('./checkpoint/model_initial.ckpt')

# Continue training with additional data
model.load_checkpoint('./checkpoint/model_initial.ckpt')
# Configure new data loader with additional data
# Continue training with reduced learning rate
```

## Integration with Other Systems

### Using Pre-trained Embeddings

OpenKE pre-trained embeddings can be extracted and used in downstream applications:

```mermaid
flowchart TD
    subgraph "Pre-trained Embedding Utilization"
        load["Load Checkpoint"]
        extract["Extract Embeddings"]
        use["Use in Applications"]
    end
    
    load --> model["model.load_checkpoint()"]
    extract --> emb["model.ent_embeddings.weight.data"]
    model --> emb
    emb --> use
```

Example code to extract and use embeddings:

```python
# Load pre-trained model
model.load_checkpoint('./checkpoint/transe.ckpt')

# Extract embeddings
ent_embeddings = model.ent_embeddings.weight.data.cpu().numpy()
rel_embeddings = model.rel_embeddings.weight.data.cpu().numpy()

# Use in downstream applications
```

Sources: [README.md:155-165]()

### Knowledge-Plugin Integration

OpenKE embeddings can be integrated with pre-trained language models through the Knowledge-Plugin system:

```mermaid
flowchart TD
    subgraph "Knowledge-Plugin Integration"
        openke["OpenKE"]
        embeddings["TransR/TransE Embeddings"]
        plugin["Knowledge-Plugin"]
        plm["Pre-trained Language Models"]
    end
    
    openke --> embeddings
    embeddings --> plugin
    plugin --> plm
```

This integration allows language models to leverage structured knowledge from knowledge graphs, improving performance on knowledge-intensive tasks like question answering.

Sources: [README.md:76-77](), [README.md:166-168]()

## Advanced Evaluation Methods

### Type Constrained Evaluation

For more efficient and realistic evaluation, especially with large entity sets:

```mermaid
flowchart TD
    subgraph "Type Constrained Evaluation"
        tc["Type Constraint File"]
        tester["Tester"]
        metrics["Link Prediction Metrics"]
    end
    
    tc --> constrain["type_constrain.txt"]
    constrain --> tester
    tester --> run["run_link_prediction(type_constrain=True)"]
    run --> metrics
```

Type constraints limit candidate entities during evaluation to those that are valid for a given relation:

```python
# Evaluation with type constraints
tester = Tester(model = model, data_loader = test_dataloader, use_gpu = True)
tester.run_link_prediction(type_constrain = True)
```

Sources: [README.md:58-59]()

### Custom Evaluation Metrics

Beyond standard metrics (Hits@k, MR, MRR), you can implement custom evaluation protocols:

1. Extract entity and relation embeddings
2. Implement custom scoring functions
3. Calculate specialized metrics relevant to your application

## Conclusion

These advanced usage patterns enable more sophisticated and effective knowledge graph embedding with OpenKE. By leveraging these techniques, you can optimize model training, improve embedding quality, and integrate knowledge embeddings into downstream applications.

Sources: [README.md](), [examples/train_rotate_WN18RR_adv.py](), [examples/train_complex_WN18RR.py](), [examples/train_distmult_WN18RR_adv.py](), [openke/module/model/HolE.py]()