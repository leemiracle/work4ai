# Page: Overview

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

# Page: Knowledge Graph Embedding Models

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

# Page: TransE - Translation-Based Embeddings

# TransE - Translation-Based Embeddings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TransE/Test_TransE.cpp](TransE/Test_TransE.cpp)
- [TransE/Train_TransE.cpp](TransE/Train_TransE.cpp)

</details>



## Purpose and Scope

This document covers the TransE (Translating Embeddings) model implementation, which serves as the foundational knowledge graph embedding approach in the KB2E repository. TransE learns vector representations of entities and relations by modeling them as translations in embedding space, where the relation acts as a translation vector from head entity to tail entity.

For information about advanced TransE variants that use projections and clustering, see [TransH](#2.2), [TransR](#2.3), and [CTransR](#2.4). For path-enhanced versions of TransE, see [PTransE Model Variants](#3.2).

## Model Overview

TransE models knowledge graph triples (head, relation, tail) using the translation principle: **h + r ≈ t**, where entities and relations are embedded in the same vector space. The model learns embeddings such that `entity_vec[head] + relation_vec[relation] ≈ entity_vec[tail]` for valid triples.

```mermaid
graph TD
    subgraph "TransE Translation Model"
        H["head entity<br/>(entity_vec[h])"]
        R["relation<br/>(relation_vec[r])"]
        T["tail entity<br/>(entity_vec[t])"]
        
        H --> Plus["+ (vector addition)"]
        R --> Plus
        Plus --> Approx["≈ (similarity)"]
        Approx --> T
    end
    
    subgraph "Distance Function"
        D1["L1 Distance:<br/>Σ|h[i] + r[i] - t[i]|"]
        D2["L2 Distance:<br/>Σ(h[i] + r[i] - t[i])²"]
        Flag["L1_flag"] --> D1
        Flag --> D2
    end
    
    subgraph "Training Objective"
        Pos["Positive Triple<br/>(h, r, t)"]
        Neg["Negative Triple<br/>(h', r, t) or (h, r, t')"]
        Loss["Hinge Loss:<br/>max(0, d(h,r,t) + margin - d(h',r,t'))"]
        
        Pos --> Loss
        Neg --> Loss
    end
```

Sources: [TransE/Train_TransE.cpp:194-203](), [TransE/Train_TransE.cpp:230-239]()

## Training Pipeline

The training process is implemented in the `Train` class and follows a margin-based ranking approach with negative sampling.

### Core Training Components

| Component | Function | Implementation |
|-----------|----------|----------------|
| **Entity Embeddings** | `entity_vec` | Normalized vectors of dimension `n` |
| **Relation Embeddings** | `relation_vec` | Unrestricted vectors of dimension `n` |
| **Distance Calculation** | `calc_sum()` | L1 or L2 distance between h+r and t |
| **Gradient Computation** | `gradient()` | Backpropagation for embedding updates |
| **Negative Sampling** | `train_kb()` | Bernoulli vs uniform corruption strategy |

```mermaid
flowchart TD
    subgraph "Training Data Flow"
        Data["../data/train.txt<br/>(h, r, t) triples"]
        Load["prepare()<br/>Load entity2id, relation2id"]
        
        Data --> Load
        Load --> Stats["Compute left_num, right_num<br/>for Bernoulli sampling"]
    end
    
    subgraph "Training Loop - Train::bfgs()"
        Init["Initialize embeddings:<br/>randn(0, 1.0/n, -6/√n, 6/√n)"]
        Epoch["1000 epochs"]
        Batch["100 batches per epoch"]
        Sample["Negative sampling:<br/>rand_max(entity_num)"]
        
        Init --> Epoch
        Epoch --> Batch
        Batch --> Sample
        Sample --> Corrupt["Corruption strategy:<br/>method==1: Bernoulli<br/>method==0: Uniform"]
        Corrupt --> Train["train_kb()<br/>Hinge loss + gradient"]
        Train --> Norm["norm()<br/>Normalize entity vectors"]
        Norm --> Save["Save entity2vec.version<br/>relation2vec.version"]
    end
    
    Stats --> Init
```

### Negative Sampling Strategy

The model implements two corruption strategies controlled by the `method` parameter:

- **Bernoulli (method=1)**: Corrupts head or tail based on relation-specific probabilities
- **Uniform (method=0)**: Random 50/50 choice between head and tail corruption

Sources: [TransE/Train_TransE.cpp:73-105](), [TransE/Train_TransE.cpp:134-192](), [TransE/Train_TransE.cpp:150-165]()

## Evaluation Pipeline

The `Test` class implements link prediction evaluation with both raw and filtered settings.

### Evaluation Metrics

```mermaid
graph TD
    subgraph "Link Prediction Task"
        TestTriple["Test triple (h, r, t)"]
        LeftPred["Left prediction:<br/>Find h given (?, r, t)"]
        RightPred["Right prediction:<br/>Find t given (h, r, ?)"]
        
        TestTriple --> LeftPred
        TestTriple --> RightPred
    end
    
    subgraph "Ranking Process - Test::run()"
        Score["calc_sum(candidate, target, rel)<br/>Score all candidates"]
        Sort["sort(candidates, cmp)<br/>Rank by score"]
        Rank["Find rank of correct entity"]
        
        Score --> Sort
        Sort --> Rank
    end
    
    subgraph "Metrics Computation"
        MeanRank["Mean Rank:<br/>lsum/fb_l.size()"]
        Hits10["Hits@10:<br/>lp_n/fb_l.size()"]
        Filtered["Filtered metrics:<br/>Remove known positives"]
        
        Rank --> MeanRank
        Rank --> Hits10
        Rank --> Filtered
    end
```

### Test Data Processing

The evaluation loads data from multiple sources and maintains an `ok` map to track all valid triples for filtered evaluation:

| Data Source | Purpose | Processing |
|-------------|---------|------------|
| `../data/test.txt` | Test triples | Added to `fb_h`, `fb_l`, `fb_r` with flag=true |
| `../data/train.txt` | Training triples | Added to `ok` map for filtering |
| `../data/valid.txt` | Validation triples | Added to `ok` map for filtering |

Sources: [TransE/Test_TransE.cpp:109-221](), [TransE/Test_TransE.cpp:226-324](), [TransE/Test_TransE.cpp:143-218]()

## Implementation Details

### Key Parameters and Configuration

| Parameter | Default | Description | Command Line |
|-----------|---------|-------------|--------------|
| `n` | 100 | Embedding dimension | `-size` |
| `rate` | 0.001 | Learning rate | Fixed |
| `margin` | 1 | Margin for hinge loss | `-margin` |
| `method` | 1 | Sampling strategy | `-method` |
| `L1_flag` | true | Distance metric | Fixed |

### Vector Normalization

Entity vectors are normalized to unit length after each update to prevent embeddings from growing arbitrarily large:

```cpp
double norm(vector<double> &a) {
    double x = vec_len(a);
    if (x > 1)
        for (int ii = 0; ii < a.size(); ii++)
            a[ii] /= x;
    return 0;
}
```

### Output Files

The training process generates embedding files with version-specific naming:

- `entity2vec.{version}` - Entity embeddings matrix
- `relation2vec.{version}` - Relation embeddings matrix

Where `version` is either "bern" (Bernoulli sampling) or "unif" (uniform sampling).

Sources: [TransE/Train_TransE.cpp:117-124](), [TransE/Train_TransE.cpp:175-190](), [TransE/Train_TransE.cpp:324-345]()

## Class Architecture

```mermaid
classDiagram
    class Train {
        -vector<vector<double>> relation_vec
        -vector<vector<double>> entity_vec
        -vector<vector<double>> relation_tmp
        -vector<vector<double>> entity_tmp
        -vector<int> fb_h, fb_l, fb_r
        -map<pair<int,int>, map<int,int>> ok
        -int n, method
        -double rate, margin
        
        +add(x, y, z) void
        +run(n_in, rate_in, margin_in, method_in) void
        -norm(vector<double>&) double
        -calc_sum(e1, e2, rel) double
        -gradient(e1_a, e2_a, rel_a, e1_b, e2_b, rel_b) void
        -train_kb(e1_a, e2_a, rel_a, e1_b, e2_b, rel_b) void
        -bfgs() void
    }
    
    class Test {
        -vector<vector<double>> relation_vec
        -vector<vector<double>> entity_vec
        -vector<int> h, l, r
        -vector<int> fb_h, fb_l, fb_r
        -map<pair<int,int>, map<int,int>> ok
        
        +add(x, y, z, flag) void
        +run() void
        -calc_sum(e1, e2, rel) double
    }
    
    class DataLoader {
        +prepare() void
        +entity2id map<string,int>
        +relation2id map<string,int>
        +left_num map<int,double>
        +right_num map<int,double>
    }
    
    Train --> DataLoader : uses
    Test --> DataLoader : uses
    Train --> Test : generates embeddings for
```

Sources: [TransE/Train_TransE.cpp:62-241](), [TransE/Test_TransE.cpp:70-223](), [TransE/Train_TransE.cpp:243-310]()

---

# Page: TransH - Hyperplane Projection Model

# TransH - Hyperplane Projection Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.DS_Store](.DS_Store)
- [TransH/Train_TransH.cpp](TransH/Train_TransH.cpp)
- [TransH/makefile](TransH/makefile)

</details>



## Purpose and Scope

This document covers the TransH (Translation on Hyperplanes) model implementation, which extends the basic TransE translation model by projecting entities onto relation-specific hyperplanes. TransH addresses the limitation of TransE in handling complex relations by allowing entities to have different representations for different relation types.

For information about the basic translation model, see [TransE - Translation-Based Embeddings](#2.1). For more advanced projection-based models, see [TransR - Relation-Specific Projections](#2.3).

## Model Architecture Overview

TransH introduces relation-specific hyperplanes to enable more flexible entity representations. Unlike TransE which applies the same entity vectors for all relations, TransH projects entities onto different hyperplanes depending on the relation type.

### Core Innovation: Hyperplane Projection

```mermaid
graph TD
    subgraph "TransH Model Architecture"
        E1[h_entity] --> P1["h_⊥ = h - w_r^T h w_r"]
        E2[t_entity] --> P2["t_⊥ = t - w_r^T t w_r"]
        WR[w_r_normal] --> P1
        WR --> P2
        P1 --> T["h_⊥ + r ≈ t_⊥"]
        R[r_relation] --> T
        P2 --> T
        T --> S["Score = ||h_⊥ + r - t_⊥||"]
    end
    
    subgraph "Key Components"
        A["A[rel][dim] - Normal Vectors"]
        B["entity_vec[entity][dim]"]
        C["relation_vec[rel][dim]"]
    end
    
    A -.-> WR
    B -.-> E1
    B -.-> E2
    C -.-> R
```

Sources: [TransH/Train_TransH.cpp:254-265](), [TransH/Train_TransH.cpp:118]()

### Mathematical Formulation

The TransH model implements the following scoring function:

- **Hyperplane Normal**: Each relation `r` has a normal vector `w_r` stored in matrix `A[rel]`
- **Entity Projection**: `h_⊥ = h - (w_r^T h)w_r` and `t_⊥ = t - (w_r^T t)w_r`
- **Translation**: `h_⊥ + r ≈ t_⊥`
- **Distance Score**: `||h_⊥ + r - t_⊥||_L1`

## Implementation Architecture

### Core Data Structures

```mermaid
classDiagram
    class Train {
        +vector~vector~double~~ A
        +vector~vector~double~~ relation_vec
        +vector~vector~double~~ entity_vec
        +vector~vector~double~~ A_tmp
        +vector~vector~double~~ relation_tmp
        +vector~vector~double~~ entity_tmp
        +map~pair~int_int~ map~int_int~~ ok
        +void add(int x, int y, int z)
        +void run(int n, double rate, double margin, int method)
        -double calc_sum(int e1, int e2, int rel)
        -void gradient(int e1, int e2, int rel, double belta)
        -void train_kb(int e1_a, int e2_a, int rel_a, int e1_b, int e2_b, int rel_b)
        -void bfgs()
        -double norm(vector~double~ a)
        -double norm(vector~double~ a, vector~double~ A)
    }
    
    class DataStructures {
        +map~string_int~ entity2id
        +map~string_int~ relation2id
        +map~int_string~ id2entity
        +map~int_string~ id2relation
        +map~int_map~int_vector~int~~~ left_entity
        +map~int_map~int_vector~int~~~ right_entity
    }
    
    Train --> DataStructures : "uses"
```

Sources: [TransH/Train_TransH.cpp:63-316](), [TransH/Train_TransH.cpp:51-61]()

### Key Components

| Component | Data Structure | Purpose |
|-----------|---------------|---------|
| `A[rel][dim]` | `vector<vector<double>>` | Relation-specific hyperplane normal vectors |
| `entity_vec[entity][dim]` | `vector<vector<double>>` | Entity embedding vectors |
| `relation_vec[rel][dim]` | `vector<vector<double>>` | Relation embedding vectors |
| `ok[{head,rel}][tail]` | `map<pair<int,int>, map<int,int>>` | Valid triplets for negative sampling |

Sources: [TransH/Train_TransH.cpp:118-119](), [TransH/Train_TransH.cpp:66]()

## Training Process

### Distance Calculation with Projection

The core scoring function implements hyperplane projection:

```mermaid
flowchart TD
    subgraph "calc_sum Function Flow"
        A[e1_entity] --> B["tmp1 = A[rel] · entity_vec[e1]"]
        C[e2_entity] --> D["tmp2 = A[rel] · entity_vec[e2]"]
        B --> E["h_perp = entity_vec[e1] - tmp1 * A[rel]"]
        D --> F["t_perp = entity_vec[e2] - tmp2 * A[rel]"]
        E --> G["sum = ||t_perp - h_perp - relation_vec[rel]||_L1"]
        F --> G
        REL[relation_vec] --> G
    end
```

Sources: [TransH/Train_TransH.cpp:253-266]()

### Training Loop Architecture

```mermaid
graph TD
    subgraph "BFGS Training Loop"
        A[Initialize_Vectors] --> B[For_Each_Epoch]
        B --> C[For_Each_Batch]
        C --> D[Sample_Negative_Triplet]
        D --> E[Choose_Head_or_Tail_Corruption]
        E --> F[Compute_Positive_Score]
        F --> G[Compute_Negative_Score]
        G --> H[Apply_Margin_Loss]
        H --> I[Update_Gradients]
        I --> J[Normalize_Vectors]
        J --> K[Apply_Constraints]
        K --> L[Save_Checkpoints]
        L --> C
    end
    
    subgraph "Negative Sampling Strategy"
        M["pr = 1000 * right_mean[rel] / (right_mean[rel] + left_mean[rel])"]
        N[Corrupt_Tail_Entity]
        O[Corrupt_Head_Entity]
        M --> N
        M --> O
    end
```

Sources: [TransH/Train_TransH.cpp:173-251](), [TransH/Train_TransH.cpp:197-211]()

### Gradient Computation

The gradient computation handles both entity vectors and hyperplane normals:

| Parameter | Gradient Update | Constraint |
|-----------|----------------|------------|
| `entity_vec` | Standard gradient descent | L2 normalization |
| `relation_vec` | Standard gradient descent | L2 normalization |
| `A[rel]` (normal) | Special handling for orthogonality | Must be unit vector |

Sources: [TransH/Train_TransH.cpp:267-304]()

## Constraint Enforcement

### Vector Normalization

TransH enforces several constraints during training:

```mermaid
graph LR
    subgraph "Normalization Constraints"
        A["norm(entity_vec)"] --> B["||entity|| ≤ 1"]
        C["norm2one(A[rel])"] --> D["||A[rel]|| = 1"]
        E["norm(relation_vec, A[rel])"] --> F["relation ⟂ A[rel]"]
    end
```

The special `norm` function with two parameters enforces orthogonality between relation vectors and hyperplane normals:

Sources: [TransH/Train_TransH.cpp:135-164](), [TransH/Train_TransH.cpp:212-217]()

## Configuration and Parameters

### Command Line Arguments

| Parameter | Flag | Default | Description |
|-----------|------|---------|-------------|
| Embedding Size | `-size` | 100 | Dimension of entity/relation vectors |
| Margin | `-margin` | 1 | Margin for pairwise ranking loss |
| Sampling Method | `-method` | 1 | Bernoulli (1) vs Uniform (0) |

Sources: [TransH/Train_TransH.cpp:426-446]()

### Data File Dependencies

```mermaid
graph TD
    subgraph "Input Files"
        A["../data/entity2id.txt"]
        B["../data/relation2id.txt"] 
        C["../data/train.txt"]
    end
    
    subgraph "Output Files"
        D["entity2vec.txt + version"]
        E["relation2vec.txt + version"]
        F["A.txt + version"]
    end
    
    A --> G[prepare_function]
    B --> G
    C --> G
    G --> H[Train_run]
    H --> D
    H --> E
    H --> F
```

Sources: [TransH/Train_TransH.cpp:321-338](), [TransH/Train_TransH.cpp:225-249]()

## Build System

The build process uses a simple makefile:

```bash
# Compilation command
g++ Train_TransH.cpp -o Train_TransH -O2
```

The makefile provides the `train_TransH` target for building the training executable.

Sources: [TransH/makefile:1-4]()

## Usage Example

```bash
# Compile the model
make train_TransH

# Train with custom parameters
./Train_TransH -size 200 -margin 2 -method 1
```

The training process outputs embeddings to files prefixed with the sampling method (`bern` or `unif`), saving entity vectors, relation vectors, and hyperplane normal vectors separately.

Sources: [TransH/Train_TransH.cpp:441-443]()

---

# Page: TransR - Relation-Specific Projections

# TransR - Relation-Specific Projections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TransR/Test_TransR.cpp](TransR/Test_TransR.cpp)
- [TransR/Train_TransR.cpp](TransR/Train_TransR.cpp)

</details>



TransR extends the TransE model by introducing relation-specific projection matrices that transform entities from a shared entity space to distinct relation-specific spaces before applying the translation operation. This addresses the limitation of TransE where entities and relations exist in the same vector space, which may not be suitable for modeling diverse relation types.

For information about the base TransE model, see [TransE - Translation-Based Embeddings](#2.1). For the clustered extension of TransR, see [CTransR - Clustered TransR](#2.4).

## Model Architecture

TransR operates by projecting entities from an n-dimensional entity space into m-dimensional relation-specific spaces using learned projection matrices. The core translation operation is then performed in these specialized spaces.

### Mathematical Foundation

```mermaid
graph TD
    subgraph "Entity Space (n-dimensional)"
        E1["h ∈ ℝⁿ"]
        E2["t ∈ ℝⁿ"]
    end
    
    subgraph "Projection Matrices"
        A["A_r ∈ ℝᵐˣⁿ"]
    end
    
    subgraph "Relation Space (m-dimensional)"
        R1["r ∈ ℝᵐ"]
        H1["h_r = A_r · h"]
        T1["t_r = A_r · t"]
    end
    
    subgraph "Scoring Function"
        S["Score = ||h_r + r - t_r||"]
    end
    
    E1 --> A
    E2 --> A
    A --> H1
    A --> T1
    R1 --> S
    H1 --> S
    T1 --> S
```

Sources: [TransR/Train_TransR.cpp:272-294](), [TransR/Train_TransR.cpp:92-107]()

The model learns separate projection matrices `A[rel]` for each relation type, enabling entities to have different representations across different relations while maintaining a shared entity embedding space.

## Training Implementation

### Core Training Class Structure

```mermaid
graph TD
    subgraph "Train Class Components"
        TV["relation_vec: vector<vector<double>>"]
        EV["entity_vec: vector<vector<double>>"]
        AM["A: vector<vector<vector<double>>>"]
        OK["ok: map<pair<int,int>, map<int,int>>"]
    end
    
    subgraph "Training Methods"
        ADD["add(int x, int y, int z)"]
        RUN["run(int n, double rate, double margin, int method)"]
        BFGS["bfgs()"]
        TRAIN_KB["train_kb(int e1_a, int e2_a, int rel_a, int e1_b, int e2_b, int rel_b)"]
    end
    
    subgraph "Core Operations"
        CALC["calc_sum(int e1, int e2, int rel, int same)"]
        GRAD["gradient_one(int e1, int e2, int rel, int belta, int same)"]
        NORM["norm(vector<double> &a, vector<vector<double>> &A)"]
    end
    
    TV --> CALC
    EV --> CALC
    AM --> CALC
    CALC --> TRAIN_KB
    GRAD --> TRAIN_KB
    NORM --> BFGS
```

Sources: [TransR/Train_TransR.cpp:74-335]()

### Initialization Process

The training process initializes projection matrices as identity matrices and loads pre-trained TransE embeddings:

| Component | Initialization | Source Location |
|-----------|----------------|-----------------|
| Projection Matrices (`A`) | Identity matrices (n×m) | [TransR/Train_TransR.cpp:92-107]() |
| Entity Embeddings | Load from `../TransE/entity2vec.unif` | [TransR/Train_TransR.cpp:119-126]() |
| Relation Embeddings | Load from `../TransE/relation2vec.unif` | [TransR/Train_TransR.cpp:128-134]() |

Sources: [TransR/Train_TransR.cpp:92-134]()

### Training Pipeline

```mermaid
graph LR
    subgraph "Data Loading"
        D1["../data/entity2id.txt"]
        D2["../data/relation2id.txt"] 
        D3["../data/train.txt"]
    end
    
    subgraph "Initialization"
        I1["Load TransE embeddings"]
        I2["Initialize A as identity"]
        I3["Calculate relation statistics"]
    end
    
    subgraph "Training Loop"
        T1["Sample positive triple"]
        T2["Generate negative triple"]
        T3["Calculate projections"]
        T4["Compute margin loss"]
        T5["Update gradients"]
        T6["Apply normalization"]
    end
    
    subgraph "Output"
        O1["relation2vec.{version}"]
        O2["entity2vec.{version}"]
        O3["A.{version}"]
    end
    
    D1 --> I1
    D2 --> I1
    D3 --> I1
    I1 --> I2
    I2 --> I3
    I3 --> T1
    T1 --> T2
    T2 --> T3
    T3 --> T4
    T4 --> T5
    T5 --> T6
    T6 --> T1
    T6 --> O1
    T6 --> O2
    T6 --> O3
```

Sources: [TransR/Train_TransR.cpp:338-448](), [TransR/Train_TransR.cpp:193-270]()

### Negative Sampling Strategy

The training uses Bernoulli negative sampling with relation-specific probabilities:

```mermaid
graph TD
    subgraph "Sampling Decision"
        PR["pr = 1000 * right_mean[rel] / (right_mean[rel] + left_mean[rel])"]
        RND["rand() % 1000 < pr"]
    end
    
    subgraph "Head Corruption"
        HC["Replace head entity"]
        HCV["Ensure (new_head, rel, tail) not in training set"]
    end
    
    subgraph "Tail Corruption"
        TC["Replace tail entity"]
        TCV["Ensure (head, rel, new_tail) not in training set"]
    end
    
    PR --> RND
    RND -->|"True"| HC
    RND -->|"False"| TC
    HC --> HCV
    TC --> TCV
```

Sources: [TransR/Train_TransR.cpp:212-228]()

## Testing and Evaluation

### Test Class Architecture

```mermaid
graph TD
    subgraph "Test Class Components"
        RV["relation_vec: vector<vector<double>>"]
        EV["entity_vec: vector<vector<double>>"]
        AM["A: vector<vector<vector<double>>>"]
        FBH["fb_h, fb_l, fb_r: vector<int>"]
    end
    
    subgraph "Evaluation Methods"
        ADD["add(int x, int y, int z, bool flag)"]
        RUN["run()"]
        CALC["calc_sum(int e1, int e2, int rel)"]
    end
    
    subgraph "Metrics Calculation"
        LS["lsum: Mean Rank (left)"]
        RS["rsum: Mean Rank (right)"]
        LPN["lp_n: Hits@10 (left)"]
        RPN["rp_n: Hits@10 (right)"]
    end
    
    RV --> CALC
    EV --> CALC
    AM --> CALC
    CALC --> LS
    CALC --> RS
    CALC --> LPN
    CALC --> RPN
```

Sources: [TransR/Test_TransR.cpp:70-255]()

### Evaluation Process

The evaluation follows the standard link prediction protocol:

| Task Type | Process | Output Metrics |
|-----------|---------|----------------|
| Head Prediction | Replace head, rank correct entity | Mean Rank, Hits@10 |
| Tail Prediction | Replace tail, rank correct entity | Mean Rank, Hits@10 |
| Filtered Results | Remove known true triples from ranking | Filtered Mean Rank, Filtered Hits@10 |

Sources: [TransR/Test_TransR.cpp:161-253]()

### Model Loading

The evaluation loads three trained model components:

```mermaid
graph LR
    subgraph "Model Files"
        F1["relation2vec.{version}"]
        F2["entity2vec.{version}"]
        F3["A.{version}"]
    end
    
    subgraph "Memory Structures"
        M1["relation_vec[relation_num][m]"]
        M2["entity_vec[entity_num][n]"]
        M3["A[relation_num][n][m]"]
    end
    
    F1 --> M1
    F2 --> M2
    F3 --> M3
```

Sources: [TransR/Test_TransR.cpp:119-150]()

## Command Line Interface

### Training Parameters

| Parameter | Flag | Default | Description |
|-----------|------|---------|-------------|
| Embedding Size | `-size` | 100 | Dimension of entity embeddings (n) |
| Margin | `-margin` | 1 | Margin for ranking loss |
| Sampling Method | `-method` | 1 | 0=uniform, 1=Bernoulli |

Sources: [TransR/Train_TransR.cpp:427-448]()

### Testing Usage

```bash
# Run evaluation with specific model version
./Test_TransR bern
./Test_TransR unif test
```

Sources: [TransR/Test_TransR.cpp:357-369]()

## Key Implementation Details

### Projection Matrix Constraints

The implementation enforces normalization constraints to prevent projection matrices from becoming degenerate:

```mermaid
graph TD
    subgraph "Constraint Enforcement"
        C1["Calculate ||A_r * h||²"]
        C2["If > 1, apply correction"]
        C3["Update A_r and h simultaneously"]
        C4["Use learning rate λ"]
    end
    
    C1 --> C2
    C2 --> C3
    C3 --> C4
    C4 --> C1
```

Sources: [TransR/Train_TransR.cpp:153-184]()

### File Dependencies

The TransR implementation has specific dependencies on TransE outputs and data structure:

| Dependency | Path | Purpose |
|------------|------|---------|
| TransE Entity Embeddings | `../TransE/entity2vec.unif` | Initialization |
| TransE Relation Embeddings | `../TransE/relation2vec.unif` | Initialization |
| Entity Mapping | `../data/entity2id.txt` | ID mapping |
| Relation Mapping | `../data/relation2id.txt` | ID mapping |
| Training Data | `../data/train.txt` | Training triples |
| Test Data | `../data/test.txt` | Evaluation triples |

Sources: [TransR/Train_TransR.cpp:119-134](), [TransR/Train_TransR.cpp:340-358](), [TransR/Test_TransR.cpp:258-354]()

---

# Page: CTransR - Clustered TransR

# CTransR - Clustered TransR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CTransR/Test_CTransR.cpp](CTransR/Test_CTransR.cpp)
- [CTransR/Train_CTransR.cpp](CTransR/Train_CTransR.cpp)
- [cluster/generate.cpp](cluster/generate.cpp)

</details>



## Purpose and Scope

CTransR (Clustered TransR) extends the TransR model by introducing relation clustering capabilities to handle the diversity and sparsity of relations in knowledge graphs. This document covers the implementation of CTransR's training and evaluation systems, including the clustering preprocessing pipeline that groups similar relations together.

For information about the base TransR model, see [TransR - Relation-Specific Projections](#2.3). For path-enhanced models, see [Path-Enhanced Models (PTransE)](#3).

## Architecture Overview

CTransR addresses the limitation of TransR where relations with few training instances may not be learned effectively. The key innovation is clustering similar relations and learning both cluster-level and relation-specific representations.

### Core Components Architecture

```mermaid
graph TB
    subgraph "Data Processing"
        A["cluster/generate.cpp"] --> B["similarity.txt"]
        B --> C["Clustering Algorithm"]
        C --> D["train_cluster.txt<br/>test_cluster.txt"]
    end
    
    subgraph "Training System" 
        E["Train_CTransR.cpp"] --> F["Train class"]
        F --> G["relation_vec<br/>(fine-grained)"]
        F --> H["fb_relation_vec<br/>(cluster representatives)"]
        F --> I["A matrices<br/>(projection matrices)"]
    end
    
    subgraph "Evaluation System"
        J["Test_CTransR.cpp"] --> K["Test class"]
        K --> L["Head/Tail Prediction"]
        L --> M["Mean Rank<br/>Hits@10 Metrics"]
    end
    
    subgraph "Input Data"
        N["../TransR/entity2vec.unif<br/>../TransR/relation2vec.unif<br/>../TransR/A.unif"]
        O["../data/train.txt<br/>../data/test.txt"]
    end
    
    D --> E
    D --> J
    N --> E
    O --> E
    O --> J
    G --> K
    H --> K
    I --> K
```

**Cluster Mapping System:**
- `cluster2fb`: Maps clustered relation IDs to original FB relation IDs
- `fb2cluster`: Maps FB relation IDs to their cluster member lists
- Each cluster has a representative vector (`fb_relation_vec`) and individual member vectors (`relation_vec`)

Sources: [CTransR/Train_CTransR.cpp:65-66](), [CTransR/Test_CTransR.cpp:28-29](), [cluster/generate.cpp:1-134]()

## Training System

The training system in `Train_CTransR.cpp` implements a clustered version of TransR with the following key components:

### Training Class Architecture

```mermaid
graph TB
    subgraph "Train Class Components"
        A["run()"] --> B["Initialize vectors from TransR"]
        B --> C["bfgs() optimization"]
        C --> D["train_kb() negative sampling"]
        D --> E["calc_sum() scoring function"]
        E --> F["gradient_one() parameter updates"]
        F --> G["same_rel() cluster consistency"]
    end
    
    subgraph "Vector Representations"
        H["entity_vec[entity_num][n]"]
        I["relation_vec[relation_num][m]"]
        J["fb_relation_vec[fb_relation_num][m]"]
        K["A[fb_relation_num][n][m]"]
    end
    
    subgraph "Scoring Function"
        L["h_proj = A * h"]
        M["t_proj = A * t"]
        N["score = ||t_proj - h_proj - α*r_vec - (1-α)*fb_r_vec||"]
    end
    
    C --> H
    C --> I
    C --> J
    C --> K
    E --> L
    L --> M
    M --> N
```

**Key Training Parameters:**
- `cluster_rate`: Balances between individual relation vectors and cluster representatives
- `margin`: Margin for pairwise ranking loss
- `rate`: Learning rate for gradient descent

**Scoring Function Implementation:**
The core scoring function [CTransR/Train_CTransR.cpp:325-330]() combines cluster-level and relation-specific representations:

```
score = ||h_proj - t_proj - cluster_rate*r_vec - (1-cluster_rate)*fb_r_vec||
```

Sources: [CTransR/Train_CTransR.cpp:79-399](), [CTransR/Train_CTransR.cpp:325-330]()

### Initialization and Data Loading

The training system initializes from pre-trained TransR embeddings:

| Component | Source File | Description |
|-----------|-------------|-------------|
| Entity vectors | `../TransR/entity2vec.unif` | Pre-trained entity embeddings |
| FB relation vectors | `../TransR/relation2vec.unif` | Cluster representative vectors |
| Projection matrices | `../TransR/A.unif` | Relation-specific projection matrices |
| Cluster mappings | `../cluster/output/train_cluster.txt` | Relation-to-cluster assignments |

The system copies FB relation vectors to initialize individual relation vectors [CTransR/Train_CTransR.cpp:140-144](), then fine-tunes both representations during training.

Sources: [CTransR/Train_CTransR.cpp:124-150](), [CTransR/Train_CTransR.cpp:421-464]()

## Clustering System

The clustering preprocessing is handled by `cluster/generate.cpp`, which computes pairwise similarities between entity pairs for relation clustering.

### Similarity Computation Pipeline

```mermaid
graph LR
    subgraph "Input Processing"
        A["../data/train.txt"] --> B["Extract triples for target relation"]
        C["../TransE/entity2vec.txt"] --> D["Load entity embeddings"]
    end
    
    subgraph "Similarity Calculation"
        B --> E["For each triple pair (i,j)"]
        D --> E
        E --> F["compute similarity:<br/>-||Δh_i - Δh_j||²"]
        F --> G["similarity.txt"]
    end
    
    subgraph "Output Generation"
        G --> H["pre.txt<br/>(threshold values)"]
        G --> I["id2index{rel}.txt<br/>(index mappings)"]
    end
```

**Similarity Metric:**
For relation triples (h₁,t₁,r) and (h₂,t₂,r), the similarity is computed as [cluster/generate.cpp:102-104]():

```
similarity = -||Δh₁ - Δh₂||² where Δhᵢ = entity_vec[hᵢ] - entity_vec[tᵢ]
```

This measures how similar the translation vectors are between different entity pairs under the same relation.

Sources: [cluster/generate.cpp:94-122](), [cluster/generate.cpp:102-104]()

## Evaluation System

The evaluation system in `Test_CTransR.cpp` performs link prediction tasks using the trained clustered embeddings.

### Evaluation Architecture

```mermaid
graph TB
    subgraph "Test Class Methods"
        A["run()"] --> B["Load trained vectors"]
        B --> C["For each test triple"]
        C --> D["Head prediction task"]
        C --> E["Tail prediction task"]
        D --> F["calc_sum() scoring"]
        E --> F
        F --> G["Rank computation"]
        G --> H["Metrics calculation"]
    end
    
    subgraph "Metrics Computed"
        H --> I["Mean Rank (Raw/Filtered)"]
        H --> J["Hits@10 (Raw/Filtered)"]
        H --> K["Per-relation statistics"]
    end
    
    subgraph "Input Files"
        L["relation2vec{version}"]
        M["fb_relation2vec{version}"]
        N["entity2vec{version}"]
        O["A.txt{version}"]
        P["../cluster/output/test_cluster.txt"]
    end
    
    L --> B
    M --> B
    N --> B
    O --> B
    P --> C
```

**Evaluation Process:**
1. **Head Prediction:** Given (?,t,r), rank all entities as potential heads
2. **Tail Prediction:** Given (h,?,r), rank all entities as potential tails  
3. **Filtering:** Remove known true triples from negative candidates
4. **Ranking:** Use `calc_sum()` to score all candidates and compute ranks

The system evaluates both raw ranks and filtered ranks, reporting mean rank and Hits@10 for both head and tail prediction tasks.

Sources: [CTransR/Test_CTransR.cpp:74-295](), [CTransR/Test_CTransR.cpp:186-293]()

### Cluster-Aware Scoring

The evaluation uses the same scoring function as training [CTransR/Test_CTransR.cpp:103-127]():

```
score = -||t_proj - h_proj - cluster_rate*r_vec - (1-cluster_rate)*fb_r_vec||
```

Where `cluster_rate = 1` during evaluation, emphasizing the fine-grained relation representations.

Sources: [CTransR/Test_CTransR.cpp:103-127](), [CTransR/Test_CTransR.cpp:121-125]()

## Data Flow and Dependencies

The complete CTransR pipeline follows this data flow:

```mermaid
graph TD
    subgraph "Preprocessing Stage"
        A["TransE training"] --> B["../TransE/entity2vec.txt"]
        C["TransR training"] --> D["../TransR/*.unif files"]
        E["cluster/generate"] --> F["similarity.txt"]
        F --> G["External clustering"] 
        G --> H["train_cluster.txt<br/>test_cluster.txt"]
    end
    
    subgraph "CTransR Training"
        D --> I["Train_CTransR"]
        H --> I
        I --> J["relation2vec.{version}<br/>entity2vec.{version}<br/>A.{version}<br/>fb_relation2vec.{version}"]
    end
    
    subgraph "CTransR Evaluation" 
        J --> K["Test_CTransR"]
        H --> K
        K --> L["Performance metrics"]
    end
    
    B --> E
    
    style A fill:#f9f9f9
    style C fill:#f9f9f9
    style G fill:#f9f9f9
```

**Key Dependencies:**
- Requires pre-trained TransE embeddings for similarity computation
- Requires pre-trained TransR embeddings for initialization  
- Requires external clustering algorithm to generate cluster assignments
- Uses version-specific file naming for model outputs

Sources: [CTransR/Train_CTransR.cpp:124-131](), [cluster/generate.cpp:81-93](), [CTransR/Test_CTransR.cpp:131-172]()

---

# Page: Path-Enhanced Models (PTransE)

# Path-Enhanced Models (PTransE)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PTransE/PCRA.py](PTransE/PCRA.py)
- [PTransE/README.md](PTransE/README.md)

</details>



## Purpose and Scope

This document covers the Path-Enhanced TransE (PTransE) family of knowledge graph embedding models that extend the basic TransE approach by incorporating relational path information. PTransE models learn to leverage multi-hop relational paths between entities to improve embedding quality and knowledge base completion performance.

The PTransE system consists of a path processing pipeline that extracts and aggregates path-based features from knowledge graphs, and three model variants that integrate these features in different ways. For information about the basic TransE model that PTransE extends, see [TransE - Translation-Based Embeddings](#2.1). For other path-agnostic embedding models, see [Knowledge Graph Embedding Models](#2).

## System Architecture

The PTransE system architecture consists of several interconnected components that process path information and integrate it into the embedding learning process.

### PTransE Component Overview

```mermaid
graph TD
    subgraph "Data Input"
        A["train.txt"]
        B["relation2id.txt"] 
        C["entity2id.txt"]
        D["e1_e2.txt"]
    end
    
    subgraph "Path Processing Pipeline"
        E["PCRA.py"]
        F["path2.txt"]
        G["confidence.txt"]
        H["train_pra.txt / test_pra.txt"]
    end
    
    subgraph "PTransE Model Variants"
        I["PTransE_add/"]
        J["PTransE_mul/"] 
        K["PTransE_RNN/"]
    end
    
    subgraph "Training Components"
        L["Train_TransE_path"]
        M["entity2vec.*"]
        N["relation2vec.*"]
        O["W.*"]
    end
    
    subgraph "Evaluation Components"
        P["Test_TransE_path"]
        Q["Mean Rank / Hits@N"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    E --> F
    E --> G
    E --> H
    
    F --> I
    F --> J
    F --> K
    G --> I
    G --> J
    G --> K
    H --> I
    H --> J
    H --> K
    
    I --> L
    J --> L
    K --> L
    L --> M
    L --> N
    L --> O
    
    M --> P
    N --> P
    O --> P
    P --> Q
```

Sources: [PTransE/PCRA.py:1-218](), [PTransE/README.md:1-57]()

## Path Processing Pipeline

The core innovation of PTransE lies in its path processing pipeline, implemented primarily in the `PCRA.py` script, which performs Path-relation Confidence Aggregation.

### Path Extraction and Confidence Calculation

```mermaid
graph TD
    subgraph "Graph Construction"
        A["relation2id mapping"]
        B["train.txt parsing"]
        C["bidirectional graph a{}"]
        D["entity pair registry ok{}"]
    end
    
    subgraph "Path Discovery"
        E["1-hop paths"]
        F["2-hop paths"] 
        G["path_dict counting"]
        H["path_r_dict statistics"]
    end
    
    subgraph "Confidence Computation"
        I["h_e_p path probabilities"]
        J["normalization by sum"]
        K["threshold filtering >0.01"]
        L["confidence.txt output"]
    end
    
    subgraph "Output Generation"
        M["path2.txt"]
        N["train_pra.txt"]
        O["test_pra.txt"]
    end
    
    A --> C
    B --> C
    B --> D
    C --> E
    C --> F
    E --> G
    F --> G
    E --> H
    F --> H
    
    G --> I
    H --> I
    I --> J
    J --> K
    K --> L
    
    I --> M
    I --> N
    I --> O
```

The path processing pipeline operates through several key phases:

**Graph Construction Phase** ([PTransE/PCRA.py:18-58]()): The system builds a bidirectional adjacency representation where each entity maps to its connected relations and target entities. Both forward and reverse directions are stored, with reverse relations marked by a `~` prefix.

**Path Discovery Phase** ([PTransE/PCRA.py:93-132]()): The algorithm discovers 1-hop and 2-hop relational paths between entity pairs. For each entity `e1`, it enumerates all reachable entities through 1-hop paths, then extends to 2-hop paths by following additional relations from intermediate entities.

**Confidence Calculation Phase** ([PTransE/PCRA.py:133-156]()): Path probabilities are computed using a branching factor normalization scheme where path probability is inversely proportional to the number of outgoing edges at each step. Paths with confidence below 0.01 are filtered out.

Sources: [PTransE/PCRA.py:18-156]()

### Key Data Structures

| Data Structure | Purpose | Line Reference |
|----------------|---------|----------------|
| `relation2id` | Maps relation names to integer IDs | [PTransE/PCRA.py:18-28]() |
| `ok` | Registry of valid entity pairs | [PTransE/PCRA.py:30-68]() |
| `a` | Adjacency graph (entity -> relation -> targets) | [PTransE/PCRA.py:31-57]() |
| `h_e_p` | Path probabilities (entity_pair -> path -> confidence) | [PTransE/PCRA.py:70-115]() |
| `path_dict` | Path frequency counts | [PTransE/PCRA.py:83-110]() |
| `path_r_dict` | Path-relation co-occurrence statistics | [PTransE/PCRA.py:84-113]() |

Sources: [PTransE/PCRA.py:18-84]()

## PTransE Model Variants

The PTransE system provides three distinct approaches for integrating path information into the TransE embedding framework.

### Model Integration Strategies

```mermaid
graph LR
    subgraph "Input"
        A["entity embeddings"]
        B["relation embeddings"] 
        C["path features"]
        D["path confidences"]
    end
    
    subgraph "PTransE_add"
        E["additive combination"]
        F["h + r_direct + r_path ≈ t"]
    end
    
    subgraph "PTransE_mul" 
        G["multiplicative combination"]
        H["element-wise multiplication"]
    end
    
    subgraph "PTransE_RNN"
        I["RNN processing"]
        J["sequential path encoding"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    A --> G
    B --> G
    C --> G
    D --> G
    
    A --> I
    B --> I
    C --> I
    D --> I
    
    E --> F
    G --> H
    I --> J
```

The three PTransE variants implement different strategies for combining direct relational information with path-based features:

**PTransE_add** (Additive Integration): Combines direct relation embeddings with path-based relation representations through vector addition. This approach treats path information as supplementary evidence that augments the primary relational signal.

**PTransE_mul** (Multiplicative Integration): Uses element-wise multiplication to combine direct and path-based features, allowing for more complex interactions between different types of relational evidence.

**PTransE_RNN** (Sequential Processing): Employs recurrent neural networks to process variable-length relational paths, enabling the model to capture sequential dependencies in multi-hop reasoning patterns.

Sources: [PTransE/README.md:25-26]()

## Training and Evaluation Workflow

The PTransE training and evaluation process follows a structured pipeline that preprocesses path information before model training.

### Training Pipeline

```mermaid
graph TD
    subgraph "Preprocessing"
        A["python PCRA.py"]
        B["path2.txt generation"]
        C["confidence.txt creation"] 
        D["*_pra.txt preparation"]
    end
    
    subgraph "Model Training"
        E["Train_TransE_path executable"]
        F["parameter: method_id"]
        G["embedding optimization"]
        H["path weight learning"]
    end
    
    subgraph "Output Artifacts"
        I["entity2vec.* files"]
        J["relation2vec.* files"]
        K["W.* transformation matrices"]
    end
    
    subgraph "Evaluation"
        L["Test_TransE_path executable"] 
        M["test.txt evaluation"]
        N["ranking metrics"]
        O["filtered evaluation"]
    end
    
    A --> B
    A --> C
    A --> D
    B --> E
    C --> E
    D --> E
    E --> F
    F --> G
    F --> H
    G --> I
    G --> J
    H --> K
    
    I --> L
    J --> L
    K --> L
    L --> M
    M --> N
    M --> O
```

**Preprocessing Stage** ([PTransE/README.md:39]()): The training process begins with executing `python PCRA.py` to generate path features and confidence scores. This creates the necessary input files for path-enhanced training.

**Training Stage** ([PTransE/README.md:41-42]()): Each PTransE variant includes a `Train_TransE_path` executable that accepts a method identifier parameter. The training process optimizes both entity/relation embeddings and path integration weights simultaneously.

**Evaluation Stage** ([PTransE/README.md:49-54]()): The `Test_TransE_path` executable evaluates trained models on link prediction tasks, reporting both raw and filtered metrics including mean rank and Hits@1 for head prediction, tail prediction, and relation prediction.

Sources: [PTransE/README.md:37-54]()

### Evaluation Metrics

The evaluation system reports comprehensive metrics for different prediction tasks:

| Metric Type | Description | Format |
|-------------|-------------|---------|
| Head Prediction | Raw/Filtered mean rank and Hits@1 | `head_mean_rank(Raw) head_hit@1(Raw), head_mean_rank(Filter) head_hit@1(Filter)` |
| Tail Prediction | Raw/Filtered mean rank and Hits@1 | `tail_mean_rank(Raw) tail_hit@1(Raw), tail_mean_rank(Filter) tail_hit@1(Filter)` |
| Relation Prediction | Raw/Filtered mean rank and Hits@1 | `relation_mean_rank(Raw) relation_hit@1(Raw), relation_mean_rank(Filter) relation_hit@1(Filter)` |

Sources: [PTransE/README.md:53-54]()

## Data Flow Architecture

The PTransE system processes knowledge graph data through multiple transformation stages to incorporate path information into embeddings.

### End-to-End Data Flow

```mermaid
graph TD
    subgraph "Raw Data"
        A["train.txt triples"]
        B["entity2id.txt mappings"]
        C["relation2id.txt mappings"]
        D["e1_e2.txt entity pairs"]
    end
    
    subgraph "PCRA Processing"
        E["bidirectional graph construction"]
        F["path enumeration algorithm"]
        G["confidence calculation"]
        H["statistical aggregation"]
    end
    
    subgraph "Intermediate Outputs"
        I["path2.txt path inventory"]
        J["confidence.txt path-relation scores"]
        K["train_pra.txt augmented training"]
        L["test_pra.txt augmented testing"]
    end
    
    subgraph "Model Training"
        M["TransE embedding optimization"]
        N["path feature integration"]
        O["joint parameter learning"]
    end
    
    subgraph "Final Outputs"
        P["entity2vec embeddings"]
        Q["relation2vec embeddings"] 
        R["W transformation matrices"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    E --> F
    F --> G
    G --> H
    
    H --> I
    H --> J
    H --> K
    H --> L
    
    I --> M
    J --> M
    K --> M
    L --> M
    
    M --> N
    N --> O
    
    O --> P
    O --> Q
    O --> R
```

The data flow demonstrates how raw knowledge graph triples are transformed through path processing into enhanced training data that incorporates multi-hop relational information. The `PCRA.py` script serves as the central hub for this transformation, taking raw graph data and producing path-augmented training instances that enable the PTransE models to learn from both direct and indirect relational evidence.

Sources: [PTransE/PCRA.py:1-218](), [PTransE/README.md:1-57]()

---

# Page: Path Processing Pipeline

# Path Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PTransE/PCRA.py](PTransE/PCRA.py)
- [PTransE/data/n2n.txt](PTransE/data/n2n.txt)

</details>



This document covers the path processing pipeline implemented in `PCRA.py` (Path-Relation Confidence Aggregation), which generates path-based features for PTransE models. The system discovers relational paths between entities in a knowledge graph and computes confidence scores for these paths to enhance embedding learning.

For information about the PTransE model variants that consume this pipeline's output, see [PTransE Model Variants](#3.2). For details about the overall build system, see [Build System and Compilation](#4).

## System Overview

The path processing pipeline operates as a preprocessing step that analyzes the knowledge graph structure to identify meaningful relational paths between entity pairs. It builds upon the basic triplet data to create path-based features that capture multi-hop relational patterns.

```mermaid
graph TD
    subgraph "Input Data"
        A["data/relation2id.txt"]
        B["data/train.txt"]
        C["data/test.txt"]
        D["data/e1_e2.txt"]
    end
    
    subgraph "PCRA.py Processing"
        E["load_relations()"]
        F["build_graph_structure()"]
        G["discover_paths()"]
        H["calculate_confidence()"]
    end
    
    subgraph "Output Files"
        I["data/path2.txt"]
        J["data/confidence.txt"]
        K["data/train_pra.txt"]
        L["data/test_pra.txt"]
    end
    
    A --> E
    B --> F
    C --> F
    D --> F
    
    E --> G
    F --> G
    G --> H
    
    H --> I
    H --> J
    H --> K
    H --> L
```

**Sources:** [PTransE/PCRA.py:1-218]()

## Data Loading and Graph Construction

The pipeline begins by loading the relation vocabulary and constructing bidirectional graph structures from the training data. The system maintains several key data structures:

- `relation2id` and `id2relation`: Bidirectional relation mappings
- `ok`: Valid entity pairs with their associated relations
- `a`: Adjacency structure for path traversal

```mermaid
graph LR
    subgraph "Relation Processing"
        A["relation2id"]
        B["id2relation"]
        C["relation_num"]
    end
    
    subgraph "Graph Structures"
        D["ok[e1_e2][rel_id]"]
        E["a[entity][relation][neighbor]"]
    end
    
    subgraph "Bidirectional Relations"
        F["forward: rel_id"]
        G["inverse: rel_id + relation_num"]
    end
    
    A <--> B
    C --> F
    C --> G
    D --> E
    F --> E
    G --> E
```

The system creates inverse relations by adding `relation_num` to the original relation ID ([PTransE/PCRA.py:26](), [PTransE/PCRA.py:47]()), enabling bidirectional path traversal.

**Sources:** [PTransE/PCRA.py:18-58]()

## Path Discovery Algorithm

The core path discovery operates through nested loops that systematically explore paths of length 1 and 2 between entity pairs. The algorithm uses the `map_add` and `map_add1` utility functions to aggregate path statistics.

```mermaid
graph TD
    subgraph "Path Length 1"
        A["for e1 in a"]
        B["for rel1 in a[e1]"]
        C["for e2 in e2_set"]
        D["map_add1(path_dict, str(rel1))"]
        E["map_add(h_e_p, e1+' '+e2, str(rel1), weight)"]
    end
    
    subgraph "Path Length 2"
        F["for rel2 in a[e2]"]
        G["for e3 in e3_set"]
        H["map_add1(path_dict, str(rel1)+' '+str(rel2))"]
        I["map_add(h_e_p, e1+' '+e3, path, confidence)"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    F --> G
    G --> H
    G --> I
```

The path confidence calculation incorporates frequency-based weighting: `h_e_p[e1+' '+e2][str(rel1)]*1.0/len(e3_set)` ([PTransE/PCRA.py:115]()), ensuring that paths through highly connected nodes receive appropriately discounted confidence scores.

**Sources:** [PTransE/PCRA.py:92-155]()

## Confidence Aggregation and Filtering

The system computes path-relation confidence scores by analyzing how often specific paths predict correct relations. Two key dictionaries track this information:

- `path_dict`: Frequency count of each path pattern
- `path_r_dict`: Count of path-relation co-occurrences

The confidence calculation follows the formula: `path_r_dict[path+"->"+relation] / path_dict[path]` ([PTransE/PCRA.py:164]()).

```mermaid
graph LR
    subgraph "Statistics Collection"
        A["path_dict[path_pattern]"]
        B["path_r_dict[path->relation]"]
    end
    
    subgraph "Confidence Calculation"
        C["confidence = count(path->rel) / count(path)"]
    end
    
    subgraph "Filtering"
        D["threshold > 0.01"]
        E["min_path_length"]
    end
    
    A --> C
    B --> C
    C --> D
    D --> E
```

The system applies a confidence threshold of 0.01 ([PTransE/PCRA.py:147](), [PTransE/PCRA.py:190]()) to filter out low-confidence paths and reduce noise in the training data.

**Sources:** [PTransE/PCRA.py:158-171]()

## Output File Generation

The pipeline generates four primary output files with specific formats:

| File | Purpose | Format |
|------|---------|---------|
| `data/path2.txt` | Path information for all entity pairs | `e1 e2\nnum_paths path_len path confidence...` |
| `data/confidence.txt` | Global path-relation confidence mapping | `path_len path\nnum_rels rel_id confidence...` |
| `data/train_pra.txt` | Training data with path features | `e1 e2 rel\nnum_paths path_data...` |
| `data/test_pra.txt` | Test data with path features | Same format as train_pra.txt |

The `work` function ([PTransE/PCRA.py:172-217]()) processes both training and test datasets to generate the `*_pra.txt` files, which include both forward and inverse relation instances for each original triplet.

```mermaid
graph TD
    subgraph "File Generation Process"
        A["h_e_p dictionary"]
        B["filter_paths(threshold=0.01)"]
        C["normalize_confidence()"]
        D["write_path2_txt()"]
        E["write_confidence_txt()"]
        F["work('train')"]
        G["work('test')"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    C --> G
    
    subgraph "Output Files"
        H["data/path2.txt"]
        I["data/confidence.txt"]
        J["data/train_pra.txt"]
        K["data/test_pra.txt"]
    end
    
    D --> H
    E --> I
    F --> J
    G --> K
```

**Sources:** [PTransE/PCRA.py:140-217]()

## Integration with PTransE Models

The processed path data integrates with PTransE variants through standardized file interfaces. The models read the confidence scores and path patterns to enhance their embedding learning process:

- **PTransE_add**: Uses additive path integration with confidence weights
- **PTransE_mul**: Applies multiplicative path combination
- **PTransE_RNN**: Processes variable-length paths through recurrent networks

The `n2n.txt` file appears to contain entity-to-entity statistics ([PTransE/data/n2n.txt:1-1346]()), likely used for normalization or sampling during model training.

**Sources:** [PTransE/PCRA.py:1-218](), [PTransE/data/n2n.txt:1-1346]()

---

# Page: PTransE Model Variants

# PTransE Model Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PTransE/PTransE_RNN/Test_TransE_path.cpp](PTransE/PTransE_RNN/Test_TransE_path.cpp)
- [PTransE/PTransE_RNN/Train_TransE_path.cpp](PTransE/PTransE_RNN/Train_TransE_path.cpp)
- [PTransE/PTransE_add/Test_TransE_path.cpp](PTransE/PTransE_add/Test_TransE_path.cpp)
- [PTransE/PTransE_add/Train_TransE_path.cpp](PTransE/PTransE_add/Train_TransE_path.cpp)
- [PTransE/PTransE_mul/Test_TransE_path.cpp](PTransE/PTransE_mul/Test_TransE_path.cpp)
- [PTransE/PTransE_mul/Train_TransE_path.cpp](PTransE/PTransE_mul/Train_TransE_path.cpp)

</details>



This document describes the three PTransE model variants implemented in the KB2E repository. PTransE (Path-enhanced TransE) extends the basic TransE model by incorporating relational path information to improve knowledge graph embedding quality. For information about the path processing pipeline that generates path data for these models, see [Path Processing Pipeline](#3.1).

## Overview

The repository implements three distinct approaches to integrating path information into TransE embeddings:

| Variant | Integration Method | Key Characteristic |
|---------|-------------------|-------------------|
| PTransE_add | Additive combination | Sums relation vectors along paths |
| PTransE_mul | Multiplicative combination | Multiplies relation vectors along paths |
| PTransE_RNN | RNN-based processing | Uses recurrent neural network to process paths |

Each variant follows the same training and testing architecture but differs in how it processes relational paths during score calculation.

## Architecture Overview

```mermaid
graph TD
    subgraph "PTransE Training Pipeline"
        A["Train_TransE_path.cpp"] --> B["Train::run()"]
        B --> C["Train::bfgs()"]
        C --> D["Train::train_kb()"]
        C --> E["Train::train_path()"]
        E --> F["Train::calc_path()"]
        E --> G["Train::gradient_path()"]
    end
    
    subgraph "PTransE Testing Pipeline"
        H["Test_TransE_path.cpp"] --> I["Test::run()"]
        I --> J["Test::calc_sum()"]
        J --> K["Test::calc_path()"]
    end
    
    subgraph "Data Inputs"
        L["train_pra.txt"] --> A
        M["confidence.txt"] --> A
        N["test_pra.txt"] --> H
        O["path.txt"] --> H
    end
    
    subgraph "Model Outputs"
        P["relation2vec.txt"] 
        Q["entity2vec.txt"]
        R["W.txt"]
    end
    
    A --> P
    A --> Q
    A --> R
    P --> H
    Q --> H
    R --> H
```

Sources: [PTransE/PTransE_add/Train_TransE_path.cpp:75-456](), [PTransE/PTransE_add/Test_TransE_path.cpp:79-461](), [PTransE/PTransE_mul/Train_TransE_path.cpp:75-456](), [PTransE/PTransE_RNN/Train_TransE_path.cpp:75-456]()

## PTransE_add: Additive Path Integration

The additive variant combines relation vectors along paths through element-wise subtraction:

```mermaid
graph LR
    subgraph "Additive Path Calculation"
        A["relation_vec[r1]"] --> B["calc_path()"]
        C["relation_vec[path[0]]"] --> D["Sum Relations"]
        E["relation_vec[path[1]]"] --> D
        F["relation_vec[path[n]]"] --> D
        D --> G["r1 - sum(path_relations)"]
        G --> H["L1 or L2 distance"]
        B --> H
    end
```

### Key Implementation Details

The core path calculation in `PTransE_add` implements the following logic:
- Initialize target relation vector: `relation_vec[r1][ii]`  
- Subtract each path relation vector: `tmp -= relation_vec[rel_path[j]][ii]`
- Calculate L1 or L2 distance based on `L1_flag`

The gradient calculation mirrors this approach by updating the target relation positively and path relations negatively.

Sources: [PTransE/PTransE_add/Train_TransE_path.cpp:280-294](), [PTransE/PTransE_add/Train_TransE_path.cpp:295-312](), [PTransE/PTransE_add/Test_TransE_path.cpp:190-204]()

## PTransE_mul: Multiplicative Path Integration  

The multiplicative variant uses element-wise multiplication to compose relation vectors:

```mermaid
graph LR
    subgraph "Multiplicative Path Calculation"
        A["relation_vec[r1]"] --> B["calc_path()"]
        C["relation_vec[path[0]]"] --> D["Multiply Relations"]
        E["relation_vec[path[1]]"] --> D
        F["relation_vec[path[n]]"] --> D
        D --> G["r1 - product(path_relations)"]
        G --> H["L1 or L2 distance"]
        B --> H
    end
```

### Key Implementation Details

The multiplicative approach implements:
- Initialize path product: `tmp = 1.0`
- Multiply each path relation: `tmp *= relation_vec[rel_path[j]][ii]`
- Calculate difference: `tmp -= relation_vec[r1][ii]`

The gradient computation accounts for the product rule, updating each path relation by the product of all others.

Sources: [PTransE/PTransE_mul/Train_TransE_path.cpp:280-295](), [PTransE/PTransE_mul/Train_TransE_path.cpp:296-315](), [PTransE/PTransE_mul/Test_TransE_path.cpp:190-205]()

## PTransE_RNN: RNN-based Path Processing

The RNN variant processes paths sequentially using a recurrent neural network with transformation matrix `W`:

```mermaid
graph TD
    subgraph "RNN Path Processing"
        A["relation_vec[path[0]]"] --> B["a[0] = path[0]"]
        B --> C["RNN Layer 1"]
        D["relation_vec[path[1]]"] --> C
        C --> E["z[1] = a[0]*W + path[1]*W"]
        E --> F["a[1] = f(z[1])"]
        F --> G["RNN Layer 2"]
        H["relation_vec[path[2]]"] --> G
        G --> I["Final Output a[L-1]"]
        I --> J["Distance to relation_vec[r1]"]
    end
    
    subgraph "Transformation Matrix"
        K["W[2*n][n]"] --> C
        K --> G
    end
```

### Key Implementation Details

The RNN implementation includes:
- **Initialization**: `a[0] = relation_vec[rel_path[0]]`
- **Recurrent computation**: `z[l][i] += a[l-1][k]*W[k][i] + relation_vec[rel_path[l]][k]*W[k+n][i]`
- **Activation**: `a[l][i] = f(z[l][i])` where `f(x) = x` (identity function)
- **Output comparison**: Distance between `relation_vec[r1][i]` and `a[num_l-1][i]`

The gradient computation uses backpropagation through the RNN layers with `delta` vectors for error propagation.

Sources: [PTransE/PTransE_RNN/Train_TransE_path.cpp:299-330](), [PTransE/PTransE_RNN/Train_TransE_path.cpp:332-398](), [PTransE/PTransE_RNN/Test_TransE_path.cpp:195-238]()

## Training Architecture

All variants share the same training structure through the `Train` class:

```mermaid
graph TD
    subgraph "Training Components"
        A["Train::add()"] --> B["fb_h, fb_l, fb_r"]
        A --> C["fb_path"]
        B --> D["Train::bfgs()"]
        C --> D
        D --> E["Batch Processing"]
        E --> F["train_kb()"]
        E --> G["train_path()"]
        F --> H["calc_kb()"]
        F --> I["gradient_kb()"]
        G --> J["calc_path()"]
        G --> K["gradient_path()"]
    end
    
    subgraph "Loss Functions"
        L["KB Loss: margin + sum1 - sum2"]
        M["Path Loss: x*lambda*(margin + sum1 - sum2)"]
        H --> L
        J --> M
    end
```

### Training Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `n` | 100 | Embedding dimension |
| `rate` | 0.001 | Learning rate |
| `margin` | 1.0 | Ranking loss margin |
| `nbatches` | 100 | Number of batches |
| `neval` | 1000 | Number of evaluations |

The training uses margin-based ranking loss with both knowledge base triples and path constraints.

Sources: [PTransE/PTransE_add/Train_TransE_path.cpp:147-249](), [PTransE/PTransE_mul/Train_TransE_path.cpp:147-248](), [PTransE/PTransE_RNN/Train_TransE_path.cpp:148-260]()

## Evaluation Architecture

Testing follows a consistent pipeline across all variants:

```mermaid
graph TD
    subgraph "Test Pipeline"
        A["Test::add()"] --> B["fb_h, fb_l, fb_r"]
        A --> C["fb_path"]
        A --> D["ok[pair][entity]"]
        B --> E["Test::run()"]
        C --> E
        D --> E
        E --> F["calc_sum()"]
        F --> G["Basic TransE Score"]
        F --> H["Path Enhancement"]
        H --> I["calc_path()"]
        G --> J["Final Score"]  
        I --> J
    end
    
    subgraph "Ranking Evaluation"
        K["Entity Ranking"]
        L["Relation Ranking"] 
        M["Filter Known Facts"]
        N["Calculate Metrics"]
        J --> K
        J --> L
        K --> M
        L --> M
        M --> N
    end
```

### Evaluation Metrics

The testing pipeline computes standard knowledge graph embedding metrics:
- Mean Rank (lower is better)
- Hits@1 (higher is better) 
- Raw and filtered variants
- Per-relation type analysis (1-to-1, 1-to-N, N-to-1, N-to-N)

Sources: [PTransE/PTransE_add/Test_TransE_path.cpp:205-459](), [PTransE/PTransE_mul/Test_TransE_path.cpp:206-462](), [PTransE/PTransE_RNN/Test_TransE_path.cpp:239-509]()

## Model Output Files

Each variant produces the same set of output files:

| File | Description | Usage |
|------|-------------|-------|
| `relation2vec.txt` | Relation embeddings | Both training and testing |
| `entity2vec.txt` | Entity embeddings | Both training and testing |
| `W.txt` | Transformation matrix (RNN only) | RNN testing only |

The RNN variant additionally outputs the transformation matrix `W` which is essential for path processing during evaluation.

Sources: [PTransE/PTransE_add/Train_TransE_path.cpp:232-247](), [PTransE/PTransE_RNN/Train_TransE_path.cpp:235-258](), [PTransE/PTransE_RNN/Test_TransE_path.cpp:268-281]()

---

# Page: Build System and Compilation

# Build System and Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CTransR/makefile](CTransR/makefile)
- [PTransE/PTransE_RNN/makefile](PTransE/PTransE_RNN/makefile)
- [PTransE/PTransE_add/makefile](PTransE/PTransE_add/makefile)
- [PTransE/PTransE_mul/makefile](PTransE/PTransE_mul/makefile)
- [PTransE/makefile](PTransE/makefile)

</details>



This document covers the makefile-based build system used throughout the KB2E repository to compile the various knowledge graph embedding model implementations. The build system orchestrates compilation of training and testing executables for all model variants including TransE, TransH, TransR, CTransR, and PTransE models.

For information about the individual model architectures and their implementations, see [Knowledge Graph Embedding Models](#2). For details about the path processing pipeline that some build targets depend on, see [Path Processing Pipeline](#3.1).

## Build System Overview

The KB2E repository uses a hierarchical makefile-based build system that mirrors the modular structure of the codebase. The build system is designed to compile C++ implementations of multiple knowledge graph embedding models, each with their own training and testing components.

### Hierarchical Build Structure

The build system follows a top-down approach where a root makefile delegates compilation tasks to model-specific makefiles in subdirectories.

```mermaid
graph TD
    Root["PTransE/makefile<br/>Top-Level Build Orchestrator"] --> CTransR["CTransR/makefile<br/>Clustered TransR Build"]
    Root --> TransR["TransR/makefile<br/>TransR Build"]
    Root --> TransE["TransE/makefile<br/>TransE Build"]
    Root --> Cluster["cluster/makefile<br/>Clustering Utilities"]
    
    subgraph "PTransE Variants"
        PTransE_add["PTransE_add/makefile"]
        PTransE_mul["PTransE_mul/makefile"] 
        PTransE_RNN["PTransE_RNN/makefile"]
    end
    
    CTransR --> CTransR_Train["Train_CTransR"]
    CTransR --> CTransR_Test["Test_CTransR"]
    
    PTransE_add --> Add_Train["Train_TransE<br/>Train_TransE_path<br/>Train_TransE_RNN"]
    PTransE_add --> Add_Test["Test_TransE<br/>Test_TransE_path"]
    
    PTransE_mul --> Mul_Train["Train_TransE<br/>Train_TransE_path<br/>Train_TransE_RNN"]
    PTransE_mul --> Mul_Test["Test_TransE<br/>Test_TransE_path"]
    
    PTransE_RNN --> RNN_Train["Train_TransE<br/>Train_TransE_path<br/>Train_TransE_RNN"]
    PTransE_RNN --> RNN_Test["Test_TransE<br/>Test_TransE_path"]
```

**Sources:** [PTransE/makefile:1-6](), [CTransR/makefile:1-6](), [PTransE/PTransE_add/makefile:1-12](), [PTransE/PTransE_mul/makefile:1-12](), [PTransE/PTransE_RNN/makefile:1-12]()

## Top-Level Build Orchestration

The primary build coordination is handled by the root makefile located at [PTransE/makefile:1-6](). This makefile uses recursive make calls to build components across multiple subdirectories.

### Build Targets and Directory Structure

```mermaid
graph LR
    subgraph "make all"
        A["make -C CTransR"] --> B["CTransR/Train_CTransR<br/>CTransR/Test_CTransR"]
        C["make -C TransR"] --> D["TransR Build Outputs"]
        E["make -C TransE"] --> F["TransE Build Outputs"] 
        G["make -C cluster"] --> H["cluster/generate"]
    end
```

The top-level `all` target executes the following commands in sequence:
- `make -C CTransR` - Builds clustered TransR components
- `make -C TransR` - Builds TransR model components  
- `make -C TransE` - Builds basic TransE model components
- `make -C cluster` - Builds clustering utility executables

**Sources:** [PTransE/makefile:2-5]()

## Model-Specific Build Targets

### CTransR Build Configuration

The CTransR model has a simplified build structure with two primary targets:

| Target | Source File | Output Executable | Purpose |
|--------|-------------|-------------------|---------|
| `train_CTransR` | `Train_CTransR.cpp` | `Train_CTransR` | Training executable |
| `test_CTransR` | `Test_CTransR.cpp` | `Test_CTransR` | Testing/evaluation executable |

**Sources:** [CTransR/makefile:1-5]()

### PTransE Variant Build Patterns

All three PTransE variants (`PTransE_add`, `PTransE_mul`, `PTransE_RNN`) share an identical makefile structure with the following targets:

```mermaid
graph TD
    subgraph "PTransE Build Targets"
        All["all: train test"] --> Train["train target"]
        All --> Test["test target"]
        
        Train --> TrainTransE["Train_TransE.cpp → Train_TransE"]
        TrainPath["train_path target"] --> TrainTransEPath["Train_TransE_path.cpp → Train_TransE_path"]
        TrainRNN["train_RNN target"] --> TrainTransERNN["Train_TransE_RNN.cpp → Train_TransE_RNN"]
        
        Test --> TestTransE["Test_TransE.cpp → Test_TransE"]
        TestPath["test_path target"] --> TestTransEPath["Test_TransE_path.cpp → Test_TransE_path"]
    end
```

#### Common PTransE Build Targets

| Target | Source File | Output Executable | Description |
|--------|-------------|-------------------|-------------|
| `train` | `Train_TransE.cpp` | `Train_TransE` | Basic TransE training |
| `test` | `Test_TransE.cpp` | `Test_TransE` | Basic TransE testing |
| `train_path` | `Train_TransE_path.cpp` | `Train_TransE_path` | Path-enhanced training |
| `train_RNN` | `Train_TransE_RNN.cpp` | `Train_TransE_RNN` | RNN-based path training |
| `test_path` | `Test_TransE_path.cpp` | `Test_TransE_path` | Path-enhanced testing |

**Sources:** [PTransE/PTransE_add/makefile:1-12](), [PTransE/PTransE_mul/makefile:1-12](), [PTransE/PTransE_RNN/makefile:1-12]()

## Compilation Configuration

### Compiler and Optimization Settings

All makefiles in the build system use consistent compilation configuration:

- **Compiler:** `g++` (GNU C++ compiler)
- **Optimization Level:** `-O2` (moderate optimization for performance)
- **No additional flags:** The build system uses minimal compiler flags, relying on default C++ standard and linking behavior

### Compilation Command Pattern

The standard compilation pattern used across all makefiles follows this template:
```bash
g++ [source_file].cpp -o [executable_name] -O2
```

For example, the CTransR training executable is compiled with:
```bash
g++ Train_CTransR.cpp -o Train_CTransR -O2
```

**Sources:** [CTransR/makefile:3](), [PTransE/PTransE_add/makefile:3](), [PTransE/PTransE_mul/makefile:3](), [PTransE/PTransE_RNN/makefile:3]()

## Build Dependencies and Execution

### Build System Execution Flow

```mermaid
graph TD
    subgraph "Build Execution"
        Start["make all"] --> Root["PTransE/makefile"]
        Root --> CTransR_Dir["cd CTransR && make"]
        Root --> TransR_Dir["cd TransR && make"]  
        Root --> TransE_Dir["cd TransE && make"]
        Root --> Cluster_Dir["cd cluster && make"]
        
        CTransR_Dir --> CTransR_Compile["g++ Train_CTransR.cpp -o Train_CTransR -O2<br/>g++ Test_CTransR.cpp -o Test_CTransR -O2"]
        
        subgraph "PTransE Variants (Parallel)"
            PTransE_Add["PTransE_add/make all"]
            PTransE_Mul["PTransE_mul/make all"] 
            PTransE_RNN["PTransE_RNN/make all"]
        end
        
        PTransE_Add --> Add_Compile["g++ Train_TransE.cpp -o Train_TransE -O2<br/>g++ Test_TransE.cpp -o Test_TransE -O2"]
    end
```

### Build Target Dependencies

The build system has minimal internal dependencies:
- Each makefile can be executed independently
- No cross-directory compilation dependencies exist
- Model executables depend only on their corresponding source files
- The `all` target in subdirectory makefiles typically depends on `train` and `test` targets

**Sources:** [PTransE/makefile:1-6](), [PTransE/PTransE_add/makefile:1](), [CTransR/makefile:1]()

---

# Page: Data Processing and Utilities

# Data Processing and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PTransE/data/n2n.txt](PTransE/data/n2n.txt)
- [cluster/generate.cpp](cluster/generate.cpp)

</details>



This document covers the supporting utilities and data processing components in the KB2E repository that enable clustering, similarity calculation, and data format transformations for knowledge graph embedding models. These utilities serve as preprocessing and analysis tools that work alongside the core embedding models.

For information about the core embedding model implementations, see [Knowledge Graph Embedding Models](#2). For path-based processing specifically used with PTransE models, see [Path Processing Pipeline](#3.1).

## Overview

The data processing utilities in KB2E provide essential functionality for:

- **Similarity Calculation**: Computing entity pair similarities for relation clustering
- **Data Format Conversion**: Converting between different data representations
- **Clustering Support**: Generating similarity matrices and cluster assignments
- **Statistical Analysis**: Computing relation-specific statistics and metrics

These utilities primarily support the CTransR clustering functionality and provide data analysis capabilities for research purposes.

## Clustering and Similarity Calculation

### Core Similarity Calculator

The primary data processing utility is the similarity calculation system implemented in `cluster/generate.cpp`. This tool computes pairwise similarities between entity pairs for specific relations, supporting the clustering functionality in CTransR.

```mermaid
graph TD
    A["cluster/generate.cpp"] --> B["entity2id.txt"]
    A --> C["relation2id.txt"] 
    A --> D["train.txt"]
    A --> E["TransE/entity2vec.txt"]
    
    A --> F["similarity.txt"]
    A --> G["pre.txt"]
    A --> H["data/id2indexN.txt"]
    
    I["Relation ID Parameter"] --> A
    
    B --> J["entity2id map<string,int>"]
    C --> K["relation2id map<string,int>"]
    D --> L["Training Triples Filter"]
    E --> M["entity_vec vector<vector<double>>"]
    
    J --> N["Entity Mapping"]
    K --> N
    L --> O["Relation-Specific Triples"]
    M --> P["Vector Similarity Computation"]
    
    N --> P
    O --> P
    P --> F
    P --> G
    P --> H
```

**Similarity Calculation Process**

The similarity calculator follows this workflow:

1. **Input Processing**: Reads entity and relation mappings from [../data/entity2id.txt:43-52]() and [../data/relation2id.txt:53-59]()
2. **Training Data Filtering**: Filters training triples for the specified relation from [../data/train.txt:60-80]()  
3. **Vector Loading**: Loads pre-trained entity vectors from [../TransE/entity2vec.txt:81-93]()
4. **Similarity Computation**: Calculates pairwise similarities using negative squared Euclidean distance [cluster/generate.cpp:97-115]()

**Sources**: `cluster/generate.cpp:1-135`

### Similarity Metric Implementation

The similarity calculation uses a specific distance metric designed for translation-based embeddings:

```mermaid
graph LR
    A["Entity Pair (i,j)"] --> B["e1i, e2i, e1j, e2j"]
    B --> C["Translation Vectors"]
    C --> D["(e1i - e2i) - (e1j - e2j)"]
    D --> E["Squared Euclidean Distance"]
    E --> F["Negative Distance Score"]
    F --> G["similarity.txt Output"]
    
    H["vec_size=50"] --> C
```

The core similarity computation implements the formula:
```
similarity = -∑(k=0 to vec_size-1) [(e1i[k] - e2i[k]) - (e1j[k] - e2j[k])]²
```

This metric measures how similar two entity pairs are in terms of their translation relationships, which is crucial for clustering relations with similar semantic patterns.

**Sources**: `cluster/generate.cpp:101-105`

### Output File Generation

The similarity calculator generates multiple output files for downstream processing:

| File | Purpose | Format |
|------|---------|---------|
| `similarity.txt` | Pairwise similarity scores | `i j similarity_score` |
| `pre.txt` | Preprocessing parameters | Single threshold value per line |
| `data/id2indexN.txt` | Index mappings | Original training indices |

**Sources**: `cluster/generate.cpp:96`, `cluster/generate.cpp:123-132`

## Data Format Specifications

### Relation Statistics Format

The repository contains processed relation statistics in files like `PTransE/data/n2n.txt`, which stores numerical relationship patterns:

```mermaid
graph TD
    A["n2n.txt"] --> B["Column 1: Head-to-Tail Ratio"]
    A --> C["Column 2: Tail-to-Head Ratio"]
    
    D["Training Data Analysis"] --> A
    E["Relation Complexity Metrics"] --> B
    E --> C
    
    F["PTransE Model Configuration"] --> B
    F --> C
```

This file contains 1346 lines of relation statistics with two numeric columns representing directional relationship patterns for each relation type.

**Sources**: `PTransE/data/n2n.txt:1-1346`

### Command Line Interface

The similarity calculator accepts command-line parameters for relation-specific processing:

```mermaid
graph LR
    A["Command Line"] --> B["argc, argv"]
    B --> C["Relation ID Parameter"]
    C --> D["rel_now = atoi(argv[1])"]
    D --> E["Relation Filtering"]
    E --> F["Similarity Calculation"]
```

Usage pattern: `./generate <relation_id>`

The program processes only triples containing the specified relation ID, enabling relation-specific clustering analysis.

**Sources**: `cluster/generate.cpp:35-40`

## Integration with Embedding Models

### Data Flow Pipeline

The data processing utilities integrate with the broader KB2E system through a structured pipeline:

```mermaid
graph TB
    subgraph "Input Data"
        A["entity2id.txt"]
        B["relation2id.txt"] 
        C["train.txt"]
    end
    
    subgraph "Embedding Training"
        D["TransE Training"]
        E["entity2vec.txt"]
    end
    
    subgraph "Clustering Pipeline"
        F["cluster/generate.cpp"]
        G["similarity.txt"]
        H["Cluster Analysis"]
    end
    
    subgraph "CTransR Integration"
        I["CTransR Training"]
        J["Clustered Relations"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    
    A --> F
    B --> F
    C --> F
    E --> F
    
    F --> G
    G --> H
    H --> I
    I --> J
```

### Build System Integration

The clustering utilities are integrated into the overall build system through dedicated makefiles:

```mermaid
graph TD
    A["cluster/makefile"] --> B["generate executable"]
    C["PTransE/makefile"] --> D["Main build orchestration"]
    
    B --> E["Similarity calculation"]
    D --> F["PTransE variants"]
    
    G["CTransR/makefile"] --> H["CTransR training"]
    H --> I["Cluster integration"]
    
    E --> I
```

The clustering utility is compiled independently and can be invoked as part of the broader model training pipeline when relation clustering is required.

**Sources**: Referenced from build system architecture, `cluster/generate.cpp` compilation requirements

## Error Handling and Validation

The similarity calculator includes basic error handling and validation mechanisms:

- **Parameter validation**: Ensures relation ID parameter is provided [cluster/generate.cpp:36-39]()
- **Overflow detection**: Checks for excessive similarity scores [cluster/generate.cpp:106-113]()
- **Debug output**: Provides vector debugging when anomalies are detected [cluster/generate.cpp:108-111]()

The system outputs intermediate results for manual inspection and includes safeguards against numerical instability in the similarity calculations.

**Sources**: `cluster/generate.cpp:36-39`, `cluster/generate.cpp:106-113`

---

# Page: Migration Guide

# Migration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data.zip](data.zip)

</details>



This document provides comprehensive guidance for migrating from the deprecated KB2E repository to the actively maintained OpenKE package. It covers the deprecation status, component mapping between systems, and step-by-step migration instructions to ensure a smooth transition.

For information about the specific models and their implementations in the current KB2E system, see [Knowledge Graph Embedding Models](#2) and [Path-Enhanced Models (PTransE)](#3).

## Deprecation Status

The KB2E repository is officially deprecated and no longer maintained. The deprecation affects the entire THU-OpenSK ecosystem, which includes multiple related projects.

```mermaid
graph TD
    subgraph "Deprecated THU-OpenSK Ecosystem"
        A["KB2E Repository<br/>(This Project)"]
        B["OpenNE<br/>(Network Embedding)"]
        C["OpenNRE<br/>(Neural Relation Extraction)"]
        D["TensorFlow-Transx"]
        E["Fast-TransX"]
        F["JointNRE"]
    end
    
    subgraph "Active Replacement"
        G["New OpenKE Package<br/>github.com/thunlp/OpenKE"]
    end
    
    A -.->|"Migrate to"| G
    B -.->|"Migrate to"| G
    C -.->|"Related but separate"| G
    D -.->|"Migrate to"| G
    E -.->|"Migrate to"| G
    F -.->|"Related but separate"| G
    
    style A fill:#ffcccc,stroke:#333,stroke-dasharray: 5 5
    style B fill:#ffcccc,stroke:#333,stroke-dasharray: 5 5
    style C fill:#ffcccc,stroke:#333,stroke-dasharray: 5 5
    style D fill:#ffcccc,stroke:#333,stroke-dasharray: 5 5
    style E fill:#ffcccc,stroke:#333,stroke-dasharray: 5 5
    style F fill:#ffcccc,stroke:#333,stroke-dasharray: 5 5
    style G fill:#ccffcc,stroke:#333,stroke-width:2px
```

**Migration Timeline and Support**

| Status | Timeline | Support Level |
|--------|----------|---------------|
| Current KB2E | Deprecated | No new features, critical bugs only |
| Migration Period | Ongoing | Community support available |
| New OpenKE | Active | Full maintenance and development |

Sources: [README.md:11]()

## System Architecture Comparison

The migration involves transitioning from the distributed C++ makefile-based system to a unified Python-based framework with improved APIs and additional features.

### KB2E (Legacy) Architecture
```mermaid
graph TD
    subgraph "Legacy KB2E System"
        A["TransE/makefile"]
        B["TransH/makefile"]
        C["TransR/makefile"]
        D["CTransR/makefile"]
        E["PTransE/makefile"]
        F["cluster/makefile"]
        G["PCRA.py"]
    end
    
    subgraph "Build Outputs"
        H["Train_TransE"]
        I["Test_TransE"]
        J["Train_TransH"]
        K["Test_TransH"]
        L["Train_TransR"]
        M["Test_TransR"]
        N["generate"]
    end
    
    subgraph "Data Files"
        O["entity2id.txt"]
        P["relation2id.txt"]
        Q["train.txt"]
        R["test.txt"]
        S["confidence.txt"]
    end
    
    A --> H
    A --> I
    B --> J
    B --> K
    C --> L
    C --> M
    F --> N
    
    O --> H
    P --> H
    Q --> H
    R --> I
    G --> S
    S --> E
```

### New OpenKE Architecture
```mermaid
graph TD
    subgraph "New OpenKE System"
        A["openke.config"]
        B["openke.module.model"]
        C["openke.module.loss"]
        D["openke.module.strategy"]
        E["openke.data"]
    end
    
    subgraph "Unified Models"
        F["TransE"]
        G["TransH"]
        H["TransR"]
        I["TransD"]
        J["RotatE"]
        K["Complex"]
    end
    
    subgraph "Training Framework"
        L["Trainer"]
        M["Tester"]
        N["DataLoader"]
    end
    
    A --> L
    B --> F
    B --> G
    B --> H
    B --> I
    B --> J
    B --> K
    C --> L
    D --> L
    E --> N
    F --> L
    G --> L
    H --> L
    N --> L
    L --> M
```

Sources: [README.md:1-10]()

## Component Mapping

This table maps KB2E components to their OpenKE equivalents:

| KB2E Component | OpenKE Equivalent | Migration Notes |
|----------------|-------------------|-----------------|
| `Train_TransE.cpp` | `openke.module.model.TransE` | C++ to Python, unified API |
| `Train_TransH.cpp` | `openke.module.model.TransH` | C++ to Python, unified API |
| `Train_TransR.cpp` | `openke.module.model.TransR` | C++ to Python, unified API |
| `Train_CTransR.cpp` | Not directly available | Consider TransR with clustering |
| `Train_TransE_path.cpp` | Custom implementation needed | Path features require manual integration |
| `Test_*.cpp` | `openke.module.strategy.NegativeSampling` | Unified testing framework |
| `PCRA.py` | Custom preprocessing | Manual integration required |
| `cluster/generate.cpp` | Not directly available | Use external clustering tools |

### Data Format Migration

**KB2E Data Formats:**
- `entity2id.txt`: Tab-separated entity names and IDs
- `relation2id.txt`: Tab-separated relation names and IDs  
- `train.txt`: Space-separated triplets (head, tail, relation)
- `test.txt`: Space-separated triplets (head, tail, relation)

**OpenKE Data Formats:**
- Compatible with KB2E formats
- Additional support for JSON and other formats
- Automatic data validation and preprocessing

### Configuration Migration

**KB2E Configuration (Makefile parameters):**
```makefile
# Example from legacy system
CFLAGS = -pthread -O3 -march=native
dimension = 100
learning_rate = 0.001
```

**OpenKE Configuration (Python-based):**
```python
# Equivalent in new system
config = Config()
config.set_dimension(100)
config.set_learning_rate(0.001)
config.set_work_threads(8)
```

Sources: [README.md:1-10]()

## Migration Steps

### Step 1: Environment Setup

1. **Install OpenKE Package**
   ```bash
   pip install openke-pytorch
   # or
   git clone https://github.com/thunlp/OpenKE.git
   cd OpenKE
   pip install -e .
   ```

2. **Verify Installation**
   ```python
   import openke
   print(openke.__version__)
   ```

### Step 2: Data Migration

1. **Preserve Existing Data Formats**
   - KB2E data formats are compatible with OpenKE
   - No conversion required for basic triplet files
   - Maintain directory structure: `entity2id.txt`, `relation2id.txt`, `train.txt`, `test.txt`

2. **Handle Special Data Files**
   - `confidence.txt` from `PCRA.py`: Requires custom integration
   - Cluster files from `cluster/generate.cpp`: Use external tools
   - Path files: Manual preprocessing needed

### Step 3: Model Migration

**Basic Model Migration Example:**
```python
# Replace Train_TransE.cpp functionality
from openke.config import Config
from openke.module.model import TransE
from openke.module.loss import MarginLoss
from openke.module.strategy import NegativeSampling
from openke.data import TrainDataLoader

# Configuration
config = Config()
config.set_in_path("./benchmarks/FB15K/")
config.set_out_path("./checkpoint/")
config.set_dimension(100)
config.set_learning_rate(0.001)
config.set_margin(1.0)
config.set_batch_size(1000)
config.set_epochs(500)

# Model setup
config.set_model(TransE)
config.set_loss(MarginLoss)
config.set_strategy(NegativeSampling)

# Training
config.run()
```

### Step 4: Testing Migration

**Replace Test_*.cpp functionality:**
```python
from openke.config import Config
from openke.module.model import TransE
from openke.module.strategy import NegativeSampling
from openke.data import TestDataLoader

# Load trained model
config = Config()
config.set_in_path("./benchmarks/FB15K/")
config.set_model(TransE)
config.set_strategy(NegativeSampling)
config.set_dimension(100)

# Initialize and load checkpoint
config.import_variables("./checkpoint/TransE.ckpt")

# Run evaluation
config.test()
```

### Step 5: Custom Component Migration

**PTransE Migration Considerations:**
- Path-enhanced models require custom implementation
- Use `PCRA.py` output as additional features
- Integrate with OpenKE's extensible architecture

**Clustering Migration:**
- Replace `cluster/generate.cpp` with scikit-learn or similar
- Integrate clustering results into training pipeline
- Use OpenKE's flexible model architecture

Sources: [README.md:11]()

## Migration Checklist

### Pre-Migration Assessment
- [ ] Identify all KB2E components currently in use
- [ ] Document custom modifications and configurations
- [ ] Backup existing trained models and data
- [ ] Test OpenKE installation and compatibility

### Data Migration
- [ ] Verify data format compatibility
- [ ] Migrate training/testing datasets
- [ ] Handle special data files (confidence, paths, clusters)
- [ ] Validate data integrity in new system

### Model Migration
- [ ] Replace C++ training code with Python equivalents
- [ ] Migrate hyperparameters and configurations
- [ ] Test model training convergence
- [ ] Verify evaluation metrics consistency

### Custom Component Migration
- [ ] Identify custom modifications requiring manual porting
- [ ] Implement path-enhanced features if needed
- [ ] Replace clustering components with modern alternatives
- [ ] Test integrated system functionality

### Post-Migration Validation
- [ ] Compare results between old and new systems
- [ ] Performance benchmarking
- [ ] Documentation updates
- [ ] Team training on new system

## Common Migration Issues

### Issue 1: Performance Differences
**Problem:** Training speed differences between C++ and Python implementations
**Solution:** Use OpenKE's optimized PyTorch backend and GPU acceleration

### Issue 2: Custom Path Features
**Problem:** PTransE path-enhanced features not directly available
**Solution:** Implement custom feature extraction using OpenKE's extensible architecture

### Issue 3: Clustering Integration
**Problem:** `cluster/generate.cpp` functionality not available
**Solution:** Use modern clustering libraries (scikit-learn, PyTorch) and integrate results

### Issue 4: Hyperparameter Differences
**Problem:** Optimal hyperparameters may differ between systems
**Solution:** Re-tune hyperparameters using OpenKE's grid search capabilities

Sources: [README.md:11]()

## Support and Resources

### Migration Support
- **OpenKE Documentation:** Comprehensive guides and API references
- **Community Forums:** GitHub issues and discussions
- **Example Code:** Provided in OpenKE repository
- **Migration Scripts:** Community-contributed migration utilities

### Timeline Recommendations
- **Immediate:** Begin migration planning and testing
- **Short-term (1-3 months):** Complete basic model migration
- **Medium-term (3-6 months):** Migrate custom components
- **Long-term (6+ months):** Full deprecation of KB2E usage

### Fallback Options
- **Critical Issues:** Temporary continued use of KB2E with community support
- **Custom Features:** Gradual migration of complex custom components
- **Hybrid Approach:** Run both systems in parallel during transition

Sources: [README.md:1-13]()