<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/KB2E · page 2 Knowledge Graph Embedding Models · fetched 2026-11-19 -->

# Knowledge Graph Embedding Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TransE/Test_TransE.cpp](TransE/Test_TransE.cpp)
- [TransR/Train_TransR.cpp](TransR/Train_TransR.cpp)
- [data.zip](data.zip)

</details>



## Purpose and Scope

This document covers the core knowledge graph embedding models implemented in the KB2E repository. These models learn low-dimensional vector representations of entities and relations in knowledge graphs to enable link prediction and knowledge completion tasks. The repository implements five key embedding approaches: TransE, TransH, TransR, CTransR, and PTransE, along with their training and evaluation pipelines.

For information about the path processing components and PTransE variants, see [Path-Enhanced Models (PTransE)](#3). For build system details, see [Build System and Compilation](#4). For migration information, see [Migration Guide](#6).

## Model Architecture Overview

The embedding models in this repository follow a translation-based approach where relationships are modeled as translations in vector space. Each model extends the basic TransE framework with increasingly sophisticated projection mechanisms.

### Translation-Based Embedding Framework

```mermaid
graph TD
    subgraph "Knowledge Graph Input"
        A[("Entities (e.g., 'Barack_Obama')")] 
        B[("Relations (e.g., 'president_of')")]
        C[("Triples (h, r, t)")]
    end
    
    subgraph "Embedding Space"
        D["entity_vec[i]"]
        E["relation_vec[j]"] 
        F["Projection Matrices A[r]"]
    end
    
    subgraph "Scoring Functions"
        G["TransE: ||h + r - t||"]
        H["TransH: ||h⊥ + r - t⊥||"]
        I["TransR: ||h_r + r - t_r||"]
    end
    
    A --> D
    B --> E
    B --> F
    C --> G
    C --> H
    C --> I
    
    D --> G
    E --> G
    D --> H
    E --> H
    F --> H
    D --> I
    E --> I
    F --> I
```

Sources: [TransE/Test_TransE.cpp:70-108](), [TransR/Train_TransR.cpp:74-136]()

## Core Model Evolution

The models represent an evolutionary progression, with each addressing limitations of its predecessor through increasingly sophisticated projection mechanisms.

### Model Progression Architecture

```mermaid
graph LR
    subgraph "TransE_Components"
        A["Train_TransE.cpp"]
        B["Test_TransE.cpp"]
        C["entity2vec.unif"]
        D["relation2vec.unif"]
    end
    
    subgraph "TransH_Components"  
        E["Train_TransH.cpp"]
        F["Test_TransH.cpp"]
        G["A.bern (hyperplanes)"]
    end
    
    subgraph "TransR_Components"
        H["Train_TransR.cpp"] 
        I["Test_TransR.cpp"]
        J["A.bern (projection matrices)"]
    end
    
    subgraph "CTransR_Components"
        K["Train_CTransR.cpp"]
        L["Test_CTransR.cpp"] 
        M["cluster/generate.cpp"]
    end
    
    A --> E
    C --> E
    D --> E
    E --> H
    G --> H
    H --> K
    J --> K
    M --> K
    
    B --> F
    F --> I  
    I --> L
```

Sources: [TransE/Test_TransE.cpp:1-339](), [TransR/Train_TransR.cpp:1-451]()

### Scoring Function Implementations

Each model implements a specific scoring mechanism in its `calc_sum` function:

| Model | Core Equation | Implementation Location |
|-------|---------------|-------------------------|
| TransE | `||h + r - t||` | [TransE/Test_TransE.cpp:98-108]() |
| TransH | `||h⊥ + r - t⊥||` | Similar pattern with hyperplane projection |
| TransR | `||Mr*h + r - Mr*t||` | [TransR/Train_TransR.cpp:272-294]() |
| CTransR | Clustered TransR | Uses relation clusters |
| PTransE | Path-enhanced TransE | Incorporates relational paths |

## Training Pipeline Architecture

The training system uses a unified pipeline across all models with negative sampling and margin-based ranking loss.

### Training Data Flow

```mermaid
graph TD
    subgraph "Data_Loading"
        A["entity2id.txt"]
        B["relation2id.txt"] 
        C["train.txt"]
        D["valid.txt"]
    end
    
    subgraph "Training_Classes"
        E["Train.run()"]
        F["Train.bfgs()"]
        G["Train.train_kb()"]
        H["Train.gradient()"]
    end
    
    subgraph "Negative_Sampling"
        I["rand_max()"]
        J["Bernoulli sampling"]
        K["ok[pair] filtering"]
    end
    
    subgraph "Output_Files"
        L["entity2vec.{version}"]
        M["relation2vec.{version}"]
        N["A.{version}"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    E --> F
    F --> G
    G --> H
    
    I --> J
    J --> K
    K --> G
    
    H --> L
    H --> M
    H --> N
```

Sources: [TransR/Train_TransR.cpp:85-136](), [TransR/Train_TransR.cpp:193-270]()

### Training Algorithm Components

The training process follows these key steps implemented in the `Train` class:

1. **Initialization**: Load pre-trained TransE embeddings for entity and relation vectors [TransR/Train_TransR.cpp:119-134]()
2. **Negative Sampling**: Generate corrupted triples using Bernoulli sampling [TransR/Train_TransR.cpp:212-228]()
3. **Loss Calculation**: Compute margin-based ranking loss [TransR/Train_TransR.cpp:325-334]()
4. **Gradient Updates**: Apply BFGS optimization with constraint enforcement [TransR/Train_TransR.cpp:295-324]()
5. **Normalization**: Enforce entity and relation vector constraints [TransR/Train_TransR.cpp:146-184]()

## Evaluation System

The evaluation pipeline provides comprehensive metrics for link prediction tasks using ranking-based evaluation.

### Evaluation Metrics Implementation  

```mermaid
graph TD
    subgraph "Test_Data_Loading"
        A["Test.run()"]
        B["entity2vec.{version}"]
        C["relation2vec.{version}"]
        D["A.{version}"]
    end
    
    subgraph "Ranking_Process"
        E["calc_sum() scoring"]
        F["Entity replacement"]
        G["Sort by scores"]
        H["Find target rank"]
    end
    
    subgraph "Filtering_Process"
        I["ok[pair] lookup"]
        J["Remove known triples"]
        K["Filtered ranking"]
    end
    
    subgraph "Metrics_Output"
        L["Mean Rank (Raw)"]
        M["Mean Rank (Filtered)"]
        N["Hits@10 (Raw)"]
        O["Hits@10 (Filtered)"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    E --> F
    F --> G
    G --> H
    
    I --> J
    J --> K
    K --> H
    
    H --> L
    H --> M
    H --> N
    H --> O
```

Sources: [TransE/Test_TransE.cpp:109-221]()

The evaluation system implements two evaluation modes:
- **Head Prediction**: Replace head entity and rank correct one [TransE/Test_TransE.cpp:151-183]()
- **Tail Prediction**: Replace tail entity and rank correct one [TransE/Test_TransE.cpp:185-217]()

Both modes support filtered evaluation that removes known true triples from the candidate set to avoid penalizing correct predictions.

## File Structure and Data Dependencies

The models share a common file structure pattern with specific naming conventions for different training methods.

### Model File Organization

| Component | File Pattern | Purpose |
|-----------|--------------|---------|
| Training | `Train_{Model}.cpp` | Model-specific training implementation |
| Testing | `Test_{Model}.cpp` | Model-specific evaluation implementation |
| Entity Embeddings | `entity2vec.{version}` | Learned entity vector representations |
| Relation Embeddings | `relation2vec.{version}` | Learned relation vector representations |
| Projections | `A.{version}` | Model-specific projection matrices |

Version suffixes indicate training method:
- `.unif`: Uniform negative sampling
- `.bern`: Bernoulli negative sampling

Sources: [TransE/Test_TransE.cpp:111-112](), [TransR/Train_TransR.cpp:242-268]()

The data flow follows a consistent pattern where each model can initialize from TransE embeddings and outputs embeddings compatible with the evaluation framework. The projection matrices (`A.*` files) are model-specific and encode the learned transformation parameters for relation-specific projections.

---

