<!-- source: DeepWiki mcp.deepwiki.com · repo snap-stanford/ogb · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ogb/utils/url.py](ogb/utils/url.py)
- [ogb/version.py](ogb/version.py)
- [setup.py](setup.py)

</details>



This page provides an introduction to the Open Graph Benchmark (OGB), explaining its purpose, main components, and overall architecture. OGB is a collection of benchmark datasets, data loaders, and evaluators for graph machine learning tasks.

## What is OGB?

The Open Graph Benchmark (OGB) is a comprehensive toolkit designed to standardize benchmarking in graph machine learning research. It provides consistent datasets, evaluation metrics, and baseline implementations across various graph learning tasks.

```mermaid
graph TD
    subgraph "Open Graph Benchmark"
        A["Datasets"] --> |"Standardized splits"| B["Evaluators"]
        C["Example Models"] --> |"Use"| A
        C --> |"Measured by"| B
        A --> |"Downloaded & processed by"| D["Utilities"]
    end
```

Sources: [README.md:10-30](). [setup.py:20-24]().

Key features of OGB include:

- **Standardized datasets** with consistent splits for fair model comparison
- **Easy-to-use data loaders** compatible with popular graph ML frameworks
- **Automatic dataset downloading and preprocessing**
- **Unified evaluation protocol** with task-specific metrics
- **Baseline implementations** for common graph learning tasks

## Core Components

OGB is organized into four main components:

```mermaid
classDiagram
    class OGB {
        dataset_system
        evaluation_system
        example_models
        utilities
    }
    
    class DatasetSystem {
        LinkPropPredDataset
        GraphPropPredDataset
        NodePropPredDataset
    }
    
    class EvaluationSystem {
        Evaluator
        task_specific_metrics()
    }
    
    class ExampleModels {
        link_models
        graph_models
        node_models
    }
    
    class Utilities {
        url_functions
        data_processing
    }
    
    OGB --> DatasetSystem
    OGB --> EvaluationSystem
    OGB --> ExampleModels
    OGB --> Utilities
```

Sources: [README.md:10-30]().

1. **Dataset System**: Standardized datasets for different graph machine learning tasks, with consistent data formats, loading mechanisms, and splitting protocols. For more details, see [Dataset System](#3).

2. **Evaluation System**: Provides consistent evaluation metrics tailored to specific graph tasks, ensuring fair comparison between different methods. For more information, see [Evaluation System](#4).

3. **Example Models**: Implementation of baseline models for benchmarking, providing starting points for researchers. For details, see [Example Models & Baselines](#5).

4. **Utilities**: Support functions for dataset downloading, processing, and other common operations. For more information, see [Utilities](#6).

## Graph Machine Learning Tasks

OGB supports three fundamental graph machine learning tasks:

```mermaid
flowchart TD
    subgraph "Graph ML Tasks in OGB"
        A["Graph Machine Learning Tasks"]
        B["Node Property Prediction"]
        C["Link Property Prediction"]
        D["Graph Property Prediction"]
        E["Large Scale Challenge"]
        
        A --> B
        A --> C
        A --> D
        A --> E
        
        B --> B1["NodePropPredDataset class"]
        C --> C1["LinkPropPredDataset class"]
        D --> D1["GraphPropPredDataset class"]
        E --> E1["LSC-specific datasets\n(MAG240M, PCQM4M, WikiKG90M)"]
    end
```

Sources: [README.md:19-25](), [setup.py:18]().

1. **Node Property Prediction**: Predicting properties of nodes in a graph (e.g., protein functions in a protein-protein interaction network).

2. **Link Property Prediction**: Predicting properties of links/edges in a graph (e.g., relationships between entities in a knowledge graph).

3. **Graph Property Prediction**: Predicting properties of entire graphs (e.g., molecular properties for drug discovery).

4. **Large Scale Challenge (LSC)**: Special datasets designed to push the boundaries of graph machine learning with extremely large graphs.

## Dataset Diversity

OGB datasets are designed to cover diverse application scenarios:

```mermaid
graph TD
    subgraph "Dataset Diversity in OGB"
        A["OGB Datasets"]
        B["Scale Diversity"]
        C["Domain Diversity"]
        
        A --> B
        A --> C
        
        B --> B1["Small (single GPU)"]
        B --> B2["Medium (multi-GPU)"]
        B --> B3["Large (specialized techniques)"]
        
        C --> C1["Scientific (chemistry, biology)"]
        C --> C2["Social/Information Networks"]
        C --> C3["Knowledge Graphs"]
    end
```

Sources: [README.md:19-29]().

1. **Scale Diversity**: 
   - Small-scale graphs that can be processed on a single GPU
   - Medium-scale graphs requiring multiple GPUs
   - Large-scale graphs requiring specialized techniques (sampling, partitioning)

2. **Domain Diversity**:
   - Scientific domains (chemistry, biology)
   - Social and information networks
   - Knowledge graphs
   - And more

## System Architecture

The following diagram illustrates the high-level architecture of OGB:

```mermaid
flowchart TD
    subgraph "OGB System Architecture"
        A["User Code"] --> B["Dataset Classes"]
        B --> C["Dataset Loading"]
        C --> D["Data Processing"]
        A --> E["Evaluator"]
        
        B --> |"LinkPropPredDataset"| F["Link Prediction Tasks"]
        B --> |"GraphPropPredDataset"| G["Graph Property Tasks"]
        B --> |"NodePropPredDataset"| H["Node Property Tasks"]
        
        C --> I["Remote Dataset Download\n(url.py functions)"]
        C --> J["Local Dataset Cache"]
        
        D --> K["PyG Conversion"]
        D --> L["DGL Conversion"]
        
        E --> |"task-specific metrics"| M["Evaluation Results"]
    end
```

Sources: [README.md:70-99](), [ogb/utils/url.py:11-89]().

The system follows this general workflow:

1. Users interact with dataset classes (`LinkPropPredDataset`, `GraphPropPredDataset`, `NodePropPredDataset`)
2. Datasets are automatically downloaded if not available locally, using utilities from `url.py`
3. Data is processed into standardized formats and split into train/validation/test sets
4. Users can convert the data to popular formats (PyG, DGL) for model development
5. After model training, predictions are evaluated using standardized evaluators

## Framework Integration

OGB integrates seamlessly with popular graph deep learning frameworks:

```mermaid
graph TD
    subgraph "Framework Integration"
        A["OGB Datasets"]
        B["PyTorch Geometric (PyG)"]
        C["Deep Graph Library (DGL)"]
        
        A --> |"PygDataset classes"| B
        A --> |"DglDataset classes"| C
        
        B --> D["PyG Data Objects"]
        C --> E["DGL Graph Objects"]
        
        D --> F["PyG-Based Models"]
        E --> G["DGL-Based Models"]
        
        F --> H["OGB Evaluators"]
        G --> H
    end
```

Sources: [README.md:12-13](), [README.md:72-85]().

This integration allows researchers to:
- Use their preferred graph learning framework
- Benefit from standardized benchmarking
- Easily compare methods implemented in different frameworks

## Basic Usage

OGB provides simple interfaces for dataset loading and evaluation:

**1. Loading Datasets**

```python
from ogb.graphproppred import PygGraphPropPredDataset
from torch_geometric.loader import DataLoader

# Download and process data
dataset = PygGraphPropPredDataset(name = 'ogbg-molhiv')

# Get standardized splits
split_idx = dataset.get_idx_split() 
train_loader = DataLoader(dataset[split_idx['train']], batch_size=32, shuffle=True)
valid_loader = DataLoader(dataset[split_idx['valid']], batch_size=32, shuffle=False)
test_loader = DataLoader(dataset[split_idx['test']], batch_size=32, shuffle=False)
```

**2. Evaluating Models**

```python
from ogb.graphproppred import Evaluator

evaluator = Evaluator(name = 'ogbg-molhiv')
input_dict = {'y_true': y_true, 'y_pred': y_pred}
result_dict = evaluator.eval(input_dict) # E.g., {'rocauc': 0.7321}
```

Sources: [README.md:70-99]().

## Installation

OGB requires Python 3.6+ and PyTorch 1.6+, along with several other dependencies. For full installation instructions, see [Installation & Setup](#2).

Current version: `1.3.6`

Sources: [ogb/version.py:5](), [README.md:33-58]().

## Next Steps

- Learn how to install and set up OGB: [Installation & Setup](#2)
- Explore the dataset system: [Dataset System](#3)
- Understand the evaluation metrics: [Evaluation System](#4)
- See example models and baselines: [Example Models & Baselines](#5)
- Browse utility functions: [Utilities](#6)

---

