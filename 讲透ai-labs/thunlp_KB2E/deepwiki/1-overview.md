<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/KB2E · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [data.zip](data.zip)

</details>



## Purpose and Scope

This document provides an overview of the KB2E (Knowledge Base to Embeddings) repository, a research codebase for knowledge graph embedding models. KB2E implements several embedding algorithms including `TransE`, `TransH`, `TransR`, `CTransR`, and path-enhanced variants under the `PTransE` family. The repository focuses on translational embedding approaches that represent entities and relations as vectors in continuous spaces.

For detailed documentation of specific embedding models, see [Knowledge Graph Embedding Models](#2). For information about path-enhanced models and relation aggregation, see [Path-Enhanced Models (PTransE)](#3). For migration guidance to actively maintained alternatives, see [Migration Guide](#6).

## Repository Status

**⚠️ DEPRECATED:** This repository is no longer maintained. Users are strongly recommended to migrate to the actively maintained [OpenKE package](https://github.com/thunlp/OpenKE) which provides updated implementations and continued support.

Sources: [README.md:11]()

## THU-OpenSK Ecosystem Context

KB2E operates as part of the broader THU-OpenSK research ecosystem, which encompasses multiple related projects for knowledge processing and network analysis.

### Ecosystem Architecture

```mermaid
graph TB
    subgraph "THU-OpenSK_Ecosystem" [THU-OpenSK Ecosystem]
        OpenNE["OpenNE<br/>Network Embedding"]
        
        subgraph "OpenKE_Suite" [OpenKE Suite]
            KB2E["KB2E<br/>(This Repository)"]
            TensorFlow_Transx["TensorFlow-Transx"]
            Fast_TransX["Fast-TransX"]
        end
        
        subgraph "OpenNRE_Suite" [OpenNRE Suite]  
            OpenNRE["OpenNRE<br/>Neural Relation Extraction"]
            JointNRE["JointNRE"]
        end
    end
    
    NewOpenKE["New OpenKE Package<br/>github.com/thunlp/OpenKE<br/>(Recommended)"]
    
    KB2E -.->|"Migration Path"| NewOpenKE
    TensorFlow_Transx -.->|"Migration Path"| NewOpenKE
    Fast_TransX -.->|"Migration Path"| NewOpenKE
```

Sources: [README.md:1-11]()

## Core System Architecture

The KB2E repository implements a modular architecture where each embedding model has dedicated training and testing components, supported by shared data processing utilities.

### Implementation Structure

```mermaid
graph TD
    subgraph "Data_Layer" [Data Processing Layer]
        entity2id["entity2id.txt"]
        relation2id["relation2id.txt"] 
        train_data["train.txt"]
        test_data["test.txt / valid.txt"]
        PCRA_py["PCRA.py<br/>Path Processing"]
    end
    
    subgraph "Model_Implementations" [Model Implementations]
        Train_TransE["Train_TransE.cpp"]
        Train_TransH["Train_TransH.cpp"]
        Train_TransR["Train_TransR.cpp"]
        Train_CTransR["Train_CTransR.cpp"]
        Train_TransE_path["Train_TransE_path.cpp"]
    end
    
    subgraph "Evaluation_Layer" [Evaluation Layer]
        Test_TransE["Test_TransE.cpp"]
        Test_TransH["Test_TransH.cpp"] 
        Test_TransR["Test_TransR.cpp"]
        Test_CTransR["Test_CTransR.cpp"]
        Test_TransE_path["Test_TransE_path.cpp"]
    end
    
    subgraph "Build_System" [Build System]
        makefiles["makefile<br/>(Multiple Directories)"]
    end
    
    subgraph "Output_Artifacts" [Model Outputs]
        entity2vec["entity2vec.*"]
        relation2vec["relation2vec.*"]
        projection_matrices["A.* / W.*<br/>Projection Matrices"]
    end
    
    entity2id --> Train_TransE
    entity2id --> Train_TransH
    entity2id --> Train_TransR
    entity2id --> Train_CTransR
    entity2id --> Train_TransE_path
    
    relation2id --> Train_TransE
    relation2id --> Train_TransH
    relation2id --> Train_TransR
    relation2id --> Train_CTransR
    relation2id --> Train_TransE_path
    
    train_data --> Train_TransE
    train_data --> Train_TransH
    train_data --> Train_TransR
    train_data --> Train_CTransR
    train_data --> Train_TransE_path
    
    PCRA_py --> Train_TransE_path
    
    Train_TransE --> entity2vec
    Train_TransH --> entity2vec
    Train_TransR --> entity2vec
    Train_CTransR --> entity2vec
    Train_TransE_path --> entity2vec
    
    Train_TransH --> projection_matrices
    Train_TransR --> projection_matrices
    Train_CTransR --> projection_matrices
    Train_TransE_path --> projection_matrices
    
    entity2vec --> Test_TransE
    entity2vec --> Test_TransH
    entity2vec --> Test_TransR
    entity2vec --> Test_CTransR
    entity2vec --> Test_TransE_path
    
    projection_matrices --> Test_TransH
    projection_matrices --> Test_TransR
    projection_matrices --> Test_CTransR
    projection_matrices --> Test_TransE_path
    
    makefiles --> Train_TransE
    makefiles --> Train_TransH
    makefiles --> Train_TransR
    makefiles --> Train_CTransR
    makefiles --> Train_TransE_path
```

Sources: Based on repository structure analysis and common patterns across model directories

## Core Components Overview

### Embedding Models

| Model | Implementation | Key Innovation | Training Binary | Testing Binary |
|-------|---------------|----------------|-----------------|----------------|
| TransE | Basic translation model | `h + r ≈ t` relationship | `Train_TransE.cpp` | `Test_TransE.cpp` |
| TransH | Hyperplane projection | Relation-specific hyperplanes | `Train_TransH.cpp` | `Test_TransH.cpp` |
| TransR | Entity-relation projection | Separate entity/relation spaces | `Train_TransR.cpp` | `Test_TransR.cpp` |
| CTransR | Clustered TransR | Relation clustering | `Train_CTransR.cpp` | `Test_CTransR.cpp` |
| PTransE | Path-enhanced TransE | Relational path integration | `Train_TransE_path.cpp` | `Test_TransE_path.cpp` |

### Supporting Systems

- **`PCRA.py`**: Path-Relation Confidence Aggregation for PTransE variants
- **`cluster/generate.cpp`**: Similarity calculation for CTransR clustering
- **Build System**: Makefile-based compilation across multiple directories
- **Data Processing**: Entity and relation mapping utilities

For detailed information about individual models, see [Knowledge Graph Embedding Models](#2). For path processing specifics, see [Path Processing Pipeline](#3.1).

## Migration Considerations

Users of this repository should migrate to the new OpenKE package which provides:
- Active maintenance and updates
- Improved performance implementations
- Extended model coverage
- Better documentation and examples

For specific migration guidance and mapping between KB2E components and OpenKE equivalents, see [Migration Guide](#6).

Sources: [README.md:11](), [LICENSE:1-22]()

---

