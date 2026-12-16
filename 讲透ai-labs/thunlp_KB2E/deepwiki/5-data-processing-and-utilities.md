<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/KB2E · page 5 Data Processing and Utilities · fetched 2026-11-19 -->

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

