<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenKE · page 2 Data System · fetched 2026-11-19 -->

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

