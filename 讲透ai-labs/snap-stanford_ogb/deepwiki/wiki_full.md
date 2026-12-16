# Page: Overview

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

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ogb/utils/url.py](ogb/utils/url.py)
- [ogb/version.py](ogb/version.py)
- [setup.py](setup.py)

</details>



This document provides comprehensive instructions for installing the Open Graph Benchmark (OGB) library and setting up your environment to work with graph machine learning tasks. OGB is a collection of benchmark datasets, data loaders, and evaluators that facilitate research and development in graph machine learning. For an overview of OGB and its components, see [Overview](#1).

## System Requirements

Before installing OGB, ensure your system meets the following requirements:

| Requirement | Minimum Version |
|-------------|-----------------|
| Python      | 3.6 or higher   |
| PyTorch     | 1.6 or higher   |
| Graph Library | DGL ≥ 0.5.0 OR PyTorch Geometric ≥ 2.0.2 |

OGB also depends on the following Python packages, which will be automatically installed during the installation process:

```
numpy >= 1.16.0
pandas >= 0.24.0
scikit-learn >= 0.20.0
tqdm >= 4.29.0
six >= 1.12.0
urllib3 >= 1.24.0
outdated >= 0.2.0
joblib >= 1.3.2
```

Sources: [README.md:38-47](), [setup.py:29-39]()

## Installation Methods

OGB provides two installation methods: using pip (recommended) or installing from source.

```mermaid
flowchart TD
    A["Choose Installation Method"]
    A --> B["pip install (Recommended)"]
    A --> C["Install from Source"]
    
    B --> D["pip install ogb"]
    C --> E["git clone https://github.com/snap-stanford/ogb"]
    E --> F["cd ogb"]
    F --> G["pip install -e ."]
    
    D --> H["Verify Installation"]
    G --> H
    
    H --> I["python -c 'import ogb; print(ogb.__version__)'"]
    
    I --> J["Version Check"]
    J --> K["Up to date"]
    J --> L["Outdated - Update with pip install -U ogb"]
```

### Pip Installation (Recommended)

The simplest way to install OGB is through pip:

```bash
pip install ogb
```

To update an existing installation to the latest version:

```bash
pip install -U ogb
```

Sources: [README.md:49-58]()

### Installation from Source

Installing from source is recommended if you want to contribute to OGB or need the latest development version:

```bash
git clone https://github.com/snap-stanford/ogb
cd ogb
pip install -e .
```

The `-e` flag installs the package in "editable" mode, allowing you to modify the source code and have the changes take effect immediately.

Sources: [README.md:61-67]()

## Verification

After installation, you can verify that OGB is installed correctly and check its version with:

```bash
python -c "import ogb; print(ogb.__version__)"
```

The output should display the current version (1.3.6 as of the latest release). If you see an older version, consider updating with `pip install -U ogb`.

Sources: [README.md:54-58](), [ogb/version.py:5]()

## OGB Architecture and Dependencies

Understanding OGB's architecture and dependencies can help you troubleshoot installation issues and optimize your workflow.

```mermaid
graph TD
    subgraph "OGB Package"
        A["ogb"] --> B["graphproppred"]
        A --> C["nodeproppred"]
        A --> D["linkproppred"]
        A --> E["utils"]
        A --> F["version"]
    end
    
    subgraph "Framework Dependencies"
        G["PyTorch ≥ 1.6.0"] --> A
        H["DGL ≥ 0.5.0 OR\nPyTorch Geometric ≥ 2.0.2"] --> A
    end
    
    subgraph "Python Dependencies"
        I["numpy ≥ 1.16.0"] --> A
        J["pandas ≥ 0.24.0"] --> A
        K["scikit-learn ≥ 0.20.0"] --> A
        L["urllib3 ≥ 1.24.0"] --> A
        M["outdated ≥ 0.2.0"] --> F
        N["tqdm ≥ 4.29.0"] --> E
        O["six ≥ 1.12.0"] --> E
        P["joblib ≥ 1.3.2"] --> A
    end
```

The diagram above shows OGB's main components and their dependencies. OGB requires either DGL or PyTorch Geometric as the underlying graph neural network framework.

Sources: [setup.py:29-39](), [README.md:38-47](), [ogb/version.py:1-27]()

## Dataset Management After Installation

Once OGB is installed, it provides utilities for downloading and managing datasets. The following diagram illustrates the dataset workflow:

```mermaid
flowchart TD
    A["Initialize Dataset Object"] --> B{"Dataset exists locally?"}
    B -->|"No"| C["Download Dataset"]
    B -->|"Yes"| D["Load Dataset"]
    
    C --> E["Extract Dataset"]
    E --> F["Process Dataset"]
    F --> D
    
    D --> G["Train/Val/Test Splits"]
    
    subgraph "Download Process"
        C -->|"URL Request"| H["Check Size"]
        H -->|"Size > 1GB"| I["User Confirmation"]
        H -->|"Size < 1GB OR confirmed"| J["Download with Progress Bar"]
        I -->|"Yes"| J
        I -->|"No"| K["Abort"]
    end
```

The OGB data loaders automatically:
1. Check if a dataset exists locally
2. Download it if necessary (with progress indication)
3. Extract and process the dataset
4. Provide the dataset with standardized train/validation/test splits

Sources: [ogb/utils/url.py:11-89](), [README.md:71-85]()

## First Steps After Installation

After installing OGB, you can start using it to load datasets and evaluate models. Here's a minimal example using PyTorch Geometric:

```python
from ogb.graphproppred import PygGraphPropPredDataset, Evaluator
from torch_geometric.loader import DataLoader

# Download and process data at './dataset/ogbg_molhiv/'
dataset = PygGraphPropPredDataset(name='ogbg-molhiv')

split_idx = dataset.get_idx_split() 
train_loader = DataLoader(dataset[split_idx['train']], batch_size=32, shuffle=True)
valid_loader = DataLoader(dataset[split_idx['valid']], batch_size=32, shuffle=False)
test_loader = DataLoader(dataset[split_idx['test']], batch_size=32, shuffle=False)

# Example evaluation
evaluator = Evaluator(name='ogbg-molhiv')
# input_dict = {'y_true': y_true, 'y_pred': y_pred}  # Replace with your model's predictions
# result_dict = evaluator.eval(input_dict)  # Returns metrics like 'rocauc'
```

Sources: [README.md:70-99]()

## Troubleshooting Common Issues

### Version Compatibility
OGB includes an automatic version checker that alerts you if your installation is outdated. This check runs in a separate thread when you import OGB.

```mermaid
flowchart TD
    A["Import ogb module"] --> B["Start version check thread"]
    B --> C{"Is OGB outdated?"}
    C -->|"Yes"| D["Log warning with current and latest version"]
    C -->|"No"| E["No action needed"]
    C -->|"Error in check"| F["Silent exception handling"]
```

If you see a warning about an outdated version, update OGB with `pip install -U ogb`.

Sources: [ogb/version.py:7-27]()

### Large Dataset Downloads
For datasets larger than 1GB, OGB will prompt for confirmation before downloading. You can monitor the download progress with the built-in progress bar.

### Missing Dependencies
If you encounter import errors, ensure all required dependencies are installed. You can install all dependencies manually with:

```bash
pip install torch>=1.6.0 numpy>=1.16.0 pandas>=0.24.0 scikit-learn>=0.20.0 urllib3>=1.24.0 tqdm>=4.29.0 six>=1.12.0 outdated>=0.2.0 joblib>=1.3.2
```

Additionally, install either PyTorch Geometric or DGL:

```bash
# For PyTorch Geometric
pip install torch-geometric>=2.0.2

# For DGL
pip install dgl>=0.5.0
```

Sources: [setup.py:29-39](), [README.md:38-47]()

## Next Steps

After successfully installing OGB, you can:

1. Explore available datasets in the [Dataset System](#3)
2. Learn about evaluation metrics in the [Evaluation System](#4)
3. Study example models in [Example Models & Baselines](#5)

The OGB documentation and examples provide comprehensive resources for using the library effectively for graph machine learning tasks.

---

# Page: Dataset System

# Dataset System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ogb/graphproppred/make_master_file.py](ogb/graphproppred/make_master_file.py)
- [ogb/graphproppred/master.csv](ogb/graphproppred/master.csv)
- [ogb/linkproppred/make_master_file.py](ogb/linkproppred/make_master_file.py)
- [ogb/linkproppred/master.csv](ogb/linkproppred/master.csv)
- [ogb/nodeproppred/make_master_file.py](ogb/nodeproppred/make_master_file.py)
- [ogb/nodeproppred/master.csv](ogb/nodeproppred/master.csv)
- [ogb/utils/url.py](ogb/utils/url.py)
- [ogb/version.py](ogb/version.py)
- [setup.py](setup.py)

</details>



The Dataset System in the Open Graph Benchmark (OGB) provides standardized access to graph datasets for machine learning research. This document explains the architecture and implementation of this system, covering how datasets are defined, loaded, processed, and accessed.

For information about specific dataset types, see:
- [Link Property Prediction Datasets](#3.1)
- [Graph Property Prediction Datasets](#3.2)
- [Node Property Prediction Datasets](#3.3)
- [Large Scale Challenge Datasets](#3.4)

## Dataset System Architecture

The OGB Dataset System follows a metadata-driven design where dataset properties are defined in master CSV files, and dataset classes use this metadata to handle loading, processing, and data access.

```mermaid
graph TD
    subgraph "Dataset Definition"
        NodeMaster["nodeproppred/master.csv"]
        LinkMaster["linkproppred/master.csv"]
        GraphMaster["graphproppred/master.csv"]
    end
    
    subgraph "Dataset Classes"
        NodeClass["NodePropPredDataset"]
        LinkClass["LinkPropPredDataset"]
        GraphClass["GraphPropPredDataset"]
    end
    
    NodeMaster --> NodeClass
    LinkMaster --> LinkClass
    GraphMaster --> GraphClass
    
    subgraph "Loading Process"
        NodeClass --> Check["Check Local Cache"]
        LinkClass --> Check
        GraphClass --> Check
        
        Check -->|"Not Found"| Download["Download Dataset"]
        Check -->|"Found"| Load["Load Processed Data"]
        Download --> Extract["Extract Archive"]
        Extract --> Process["Process Raw Data"]
        Process --> Save["Save Processed Data"]
        Save --> Load
    end
    
    subgraph "Dataset API"
        Load --> GetSplits["get_idx_split()"]
        Load --> GetGraph["Access Graph Structure"]
        Load --> GetFeatures["Access Node/Edge Features"]
        Load --> Convert["Format Conversion"]
    end
```

Sources: [setup.py:18-18](), [ogb/nodeproppred/make_master_file.py](), [ogb/linkproppred/make_master_file.py](), [ogb/graphproppred/make_master_file.py]()

## Dataset Metadata System

Each dataset type (node, link, graph) has its own metadata file (`master.csv`) that defines properties for all datasets of that type. These metadata files are generated by corresponding `make_master_file.py` scripts.

```mermaid
flowchart LR
    subgraph "NodePropertyPrediction"
        NodeMake["make_master_file.py"] --> NodeMaster["master.csv"]
        NodeMaster -->|"Read"| NodeClass["NodePropPredDataset"]
    end
    
    subgraph "LinkPropertyPrediction"
        LinkMake["make_master_file.py"] --> LinkMaster["master.csv"]
        LinkMaster -->|"Read"| LinkClass["LinkPropPredDataset"]
    end
    
    subgraph "GraphPropertyPrediction"
        GraphMake["make_master_file.py"] --> GraphMaster["master.csv"]
        GraphMaster -->|"Read"| GraphClass["GraphPropPredDataset"]
    end
    
    NodeClass -->|"Initialize"| DatasetObj["Dataset Object"]
    LinkClass -->|"Initialize"| DatasetObj
    GraphClass -->|"Initialize"| DatasetObj
```

Sources: [ogb/nodeproppred/master.csv](), [ogb/linkproppred/master.csv](), [ogb/graphproppred/master.csv](), [ogb/nodeproppred/make_master_file.py](), [ogb/linkproppred/make_master_file.py](), [ogb/graphproppred/make_master_file.py]()

### Metadata Properties

Key metadata properties common across dataset types:

| Property | Description | Example |
|----------|-------------|---------|
| download_name | Name used for download file | "proteins" |
| version | Dataset version | 1 |
| url | Download URL | "http://snap.stanford.edu/ogb/data/nodeproppred/proteins.zip" |
| add_inverse_edge | Whether to add inverse edges | True/False |
| has_node_attr | Whether nodes have attributes | True/False |
| has_edge_attr | Whether edges have attributes | True/False |
| split | Split strategy | "time", "scaffold", "random" |
| additional node files | Extra node data files | "node_year" |
| additional edge files | Extra edge data files | "edge_reltype" |
| is hetero | Whether graph is heterogeneous | True/False |
| binary | Whether data is stored in binary format | True/False |

Sources: [ogb/nodeproppred/master.csv:1-17](), [ogb/linkproppred/master.csv:1-15](), [ogb/graphproppred/master.csv:1-17]()

## Dataset Loading Process

The dataset loading process follows a standardized workflow across all dataset types:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Dataset as "Dataset Class"
    participant Master as "Master CSV"
    participant Util as "URL Utilities"
    participant FS as "File System"
    
    User->>Dataset: Initialize(name)
    Dataset->>Master: Read metadata for name
    Dataset->>FS: Check if processed data exists
    
    alt Data not found locally
        Dataset->>Util: download_url(url, folder)
        Util->>FS: Save downloaded file
        Dataset->>Util: extract_zip(path, folder)
        Util->>FS: Extract to folder
        Dataset->>Dataset: process_raw_data()
        Dataset->>FS: Save processed data
    end
    
    Dataset->>FS: Load processed data
    Dataset->>User: Return dataset object
```

The URL utilities handle downloading with progress bars and error handling:
- `download_url`: Downloads a file from a URL with progress tracking
- `extract_zip`: Extracts a zip archive to a specified folder

Sources: [ogb/utils/url.py:28-72](), [ogb/utils/url.py:78-88]()

## Dataset Types Overview

OGB includes three main types of datasets, each with specific classes and metadata:

### Node Property Prediction Datasets

Node-level prediction tasks on graphs, where the goal is to predict properties of nodes.

Key datasets:
- ogbn-proteins: Protein-protein association network (112 tasks)
- ogbn-products: Amazon product co-purchasing network (1 task, 47 classes)
- ogbn-arxiv: Citation network of arXiv papers (1 task, 40 classes)
- ogbn-mag: Heterogeneous academic graph (1 task, 349 classes)
- ogbn-papers100M: Large-scale paper citation network (1 task, 172 classes)

Sources: [ogb/nodeproppred/master.csv:1-17](), [ogb/nodeproppred/make_master_file.py:9-83]()

### Link Property Prediction Datasets

Edge-level prediction tasks on graphs, where the goal is to predict the existence or properties of edges.

Key datasets:
- ogbl-ppa: Protein-protein association prediction
- ogbl-collab: Author collaboration prediction
- ogbl-citation2: Paper citation prediction
- ogbl-biokg: Biomedical knowledge graph completion

Sources: [ogb/linkproppred/master.csv:1-15](), [ogb/linkproppred/make_master_file.py:9-120]()

### Graph Property Prediction Datasets

Graph-level prediction tasks, where the goal is to predict properties of entire graphs.

Key datasets:
- ogbg-molhiv: Molecular property prediction (HIV activity)
- ogbg-molpcba: Molecular property prediction (multiple targets)
- ogbg-ppa: Protein-protein association graph classification
- ogbg-code2: Code snippet classification

Sources: [ogb/graphproppred/master.csv:1-17](), [ogb/graphproppred/make_master_file.py:9-86]()

## Dataset Classes and API

Dataset classes provide a consistent API for accessing graph data:

```mermaid
classDiagram
    class BaseDataset {
        +name: string
        +meta_dict: dict
        +dir_name: string
        +__getitem__(idx)
        +__len__()
        +get_idx_split()
        +download()
        +process()
    }
    
    class NodePropPredDataset {
        +graphs: list
        +labels: array
    }
    
    class LinkPropPredDataset {
        +graph: dict
        +edge_index: array
        +edge_features: array
    }
    
    class GraphPropPredDataset {
        +graphs: list
        +labels: array
    }
    
    BaseDataset <|-- NodePropPredDataset
    BaseDataset <|-- LinkPropPredDataset
    BaseDataset <|-- GraphPropPredDataset
```

Key methods common to all dataset classes:
- `__getitem__(idx)`: Get a specific graph or subgraph by index
- `__len__()`: Get the number of graphs in the dataset
- `get_idx_split()`: Get standardized train/validation/test splits
- `download()`: Download the dataset if not found locally
- `process()`: Process the raw dataset into a usable format

Sources: [README.md:71-85]()

## Integration with Graph Libraries

The OGB dataset system integrates with popular graph deep learning libraries:

```mermaid
graph TD
    OGBDataset["OGB Dataset Classes"] --> PyGDataset["PygNodePropPredDataset
PygLinkPropPredDataset
PygGraphPropPredDataset"]
    OGBDataset --> DGLDataset["DglNodePropPredDataset
DglLinkPropPredDataset
DglGraphPropPredDataset"]
    
    PyGDataset --> PyGModel["PyTorch Geometric Models"]
    DGLDataset --> DGLModel["DGL Models"]
```

Example usage (PyTorch Geometric):
```python
from ogb.graphproppred import PygGraphPropPredDataset
from torch_geometric.loader import DataLoader

dataset = PygGraphPropPredDataset(name='ogbg-molhiv')
split_idx = dataset.get_idx_split() 
train_loader = DataLoader(dataset[split_idx['train']], batch_size=32, shuffle=True)
```

Sources: [README.md:72-85]()

## Standardized Dataset Split Mechanism

OGB ensures reproducible research by providing standardized dataset splits:

| Split Type | Description | Used By |
|------------|-------------|---------|
| scaffold | Molecular scaffold-based split | Most molecular datasets |
| time | Time-based split | Citation networks, collaboration networks |
| species | Species-based split | Protein networks |
| sales_ranking | Sales-based split | Product networks |
| random | Random split | Some KG datasets |
| throughput | Throughput-based split | PPA dataset |
| target | Target-based split | DDI dataset |
| spatial | Spatial-based split | Vessel dataset |
| project | Project-based split | Code dataset |

To access splits:

```python
dataset = NodePropPredDataset(name='ogbn-arxiv')
split_idx = dataset.get_idx_split()
train_idx, valid_idx, test_idx = split_idx["train"], split_idx["valid"], split_idx["test"]
```

Sources: [ogb/nodeproppred/master.csv:12-12](), [ogb/linkproppred/master.csv:10-10](), [ogb/graphproppred/master.csv:13-13]()

## Dataset Versioning and Reproducibility

OGB maintains versioning for both the package and individual datasets:

- Package version is defined in `version.py` (current: 1.3.6)
- Dataset versions are tracked in metadata to ensure reproducibility
- When datasets are updated, version numbers increase

The versioning system ensures that researchers can reproduce previous results and track changes in datasets over time.

Sources: [ogb/version.py:5-5](), [ogb/nodeproppred/master.csv:7-7](), [ogb/linkproppred/master.csv:5-5](), [ogb/graphproppred/master.csv:5-5]()

## Summary

The OGB Dataset System provides a standardized, efficient way to access graph datasets for machine learning research. Key features include:

1. Metadata-driven design with master CSV files
2. Consistent loading process with automatic downloading and caching
3. Standardized splits for reproducible evaluation
4. Integration with popular graph libraries (PyG, DGL)
5. Support for node, link, and graph property prediction tasks
6. Version tracking for reproducibility

This system enables researchers to focus on model development rather than data handling logistics, facilitating fair comparisons between different graph learning methods.

Sources: [README.md:10-31]()

---

# Page: Link Property Prediction Datasets

# Link Property Prediction Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ogb/graphproppred/dataset.py](ogb/graphproppred/dataset.py)
- [ogb/linkproppred/dataset.py](ogb/linkproppred/dataset.py)
- [ogb/linkproppred/dataset_dgl.py](ogb/linkproppred/dataset_dgl.py)
- [ogb/linkproppred/dataset_pyg.py](ogb/linkproppred/dataset_pyg.py)
- [ogb/linkproppred/make_master_file.py](ogb/linkproppred/make_master_file.py)
- [ogb/linkproppred/master.csv](ogb/linkproppred/master.csv)
- [ogb/nodeproppred/dataset.py](ogb/nodeproppred/dataset.py)

</details>



This page documents the link property prediction datasets in the Open Graph Benchmark (OGB), which are designed for developing and benchmarking machine learning models for predicting links or edges in graphs. For information about other dataset types like node property prediction or graph property prediction, see [Node Property Prediction Datasets](#3.3) and [Graph Property Prediction Datasets](#3.2) respectively.

## 1. Overview of Link Property Prediction

Link property prediction is a fundamental task in graph machine learning that involves predicting the existence or properties of edges between nodes. The OGB link property prediction datasets provide standardized benchmarks for two main task types:

1. **Link Prediction**: Predicting whether an edge exists between two nodes
2. **Knowledge Graph (KG) Completion**: Predicting missing relations between entities in a knowledge graph

```mermaid
flowchart LR
    subgraph "Link Property Prediction Tasks"
        A["Link Prediction"] --> B["Binary Classification
        (Will an edge exist?)"]
        A --> C["Edge Property Prediction
        (What is the weight/property of an edge?)"]
        D["Knowledge Graph Completion"] --> E["Triple Prediction
        (head, relation, tail)"]
    end
```

Sources: [ogb/linkproppred/make_master_file.py:9-120]()

## 2. Available Datasets

OGB provides several diverse link property prediction datasets across domains like biology, chemistry, citation networks, and knowledge graphs. Each dataset has its own characteristics, evaluation metrics, and task types.

| Dataset | Description | Task Type | Eval Metric | Split Type | Has Node Attr | Has Edge Attr | Hetero |
|---------|-------------|-----------|-------------|------------|---------------|---------------|--------|
| ogbl-ppa | Protein-protein association network | Link prediction | Hits@100 | Throughput | Yes | No | No |
| ogbl-collab | Author collaboration network | Link prediction | Hits@50 | Time | Yes | No | No |
| ogbl-citation2 | Paper citation network | Link prediction | MRR | Time | Yes | No | No |
| ogbl-wikikg2 | Wikidata knowledge graph | KG completion | MRR | Time | No | No | No |
| ogbl-ddi | Drug-drug interaction network | Link prediction | Hits@20 | Target | No | No | No |
| ogbl-biokg | Biological knowledge graph | KG completion | MRR | Random | No | No | Yes |
| ogbl-vessel | Vessel (blood vessel) graph | Link prediction | ROC-AUC | Spatial | Yes | Yes | No |

Sources: [ogb/linkproppred/master.csv:1-14](), [ogb/linkproppred/make_master_file.py:9-120]()

## 3. Dataset Structure and Format

Link property prediction datasets in OGB follow a standardized structure for consistency across different tasks and domains.

```mermaid
flowchart TD
    subgraph "Dataset Directory Structure"
        A["dataset/ogbl_dataset_name/"] --> B["raw/"]
        A --> C["processed/"]
        A --> D["split/"]
        
        B --> B1["edge.csv.gz
        (or data.npz for binary)"]
        B --> B2["node-feat.csv.gz
        (if available)"]
        B --> B3["edge-feat.csv.gz
        (if available)"]
        B --> B4["Additional files
        (e.g., edge_reltype)"]
        
        C --> C1["data_processed
        (or geometric_data_processed.pt)"]
        
        D --> D1["split_type/"]
        D1 --> D11["train.pt"]
        D1 --> D12["valid.pt"]
        D1 --> D13["test.pt"]
        D1 --> D14["split_dict.pt"]
    end
```

Sources: [ogb/linkproppred/dataset.py:62-139](), [ogb/linkproppred/dataset_pyg.py:83-139]()

### 3.1 Raw Data Format

OGB link property prediction datasets are stored in one of two formats:

1. **CSV Format**: Data stored in compressed CSV files (`.csv.gz`)
   - `edge.csv.gz`: Edge list with source and target nodes
   - `node-feat.csv.gz`: Node features (if available)
   - `edge-feat.csv.gz`: Edge features (if available)
   - Additional files like `edge_reltype.csv.gz` for relation types in knowledge graphs

2. **Binary Format**: Data stored in NumPy compressed format (`.npz`)
   - `data.npz`: Contains graph structure and features for homogeneous graphs
   - `edge_index_dict.npz`: Contains edge indices for heterogeneous graphs

Sources: [ogb/linkproppred/dataset.py:71-77](), [ogb/linkproppred/dataset_pyg.py:85-99]()

## 4. Dataset Loading and Usage

OGB provides three ways to load link property prediction datasets:

1. Raw data format: `LinkPropPredDataset`
2. PyTorch Geometric format: `PygLinkPropPredDataset`
3. Deep Graph Library format: `DglLinkPropPredDataset`

```mermaid
flowchart TD
    subgraph "Dataset Loading Workflow"
        A["Dataset Name
        (e.g., 'ogbl-ppa')"] --> B["Dataset Class
        (LinkPropPredDataset,
        PygLinkPropPredDataset, or
        DglLinkPropPredDataset)"]
        
        B --> C{"Already
        Downloaded?"}
        C -->|"No"| D["Download from URL"]
        C -->|"Yes"| E["Load Dataset"]
        
        D --> F["Extract and Process"]
        F --> E
        
        E --> G["Return Dataset Object"]
        
        G --> H["Access Graph Structure"]
        G --> I["Access Node/Edge Features"]
        G --> J["Get Train/Valid/Test Splits"]
    end
```

Sources: [ogb/linkproppred/dataset.py:9-152](), [ogb/linkproppred/dataset_pyg.py:11-142](), [ogb/linkproppred/dataset_dgl.py:12-155]()

### 4.1 Basic Usage Examples

**Using the base dataset class:**
```python
from ogb.linkproppred import LinkPropPredDataset

# Load the dataset
dataset = LinkPropPredDataset(name='ogbl-ppa')

# Get the graph
graph = dataset[0]  # Only one graph per dataset

# Get the train/valid/test edge splits
split_edge = dataset.get_edge_split()
train_edge = split_edge['train']
valid_edge = split_edge['valid']
test_edge = split_edge['test']
```

**Using PyTorch Geometric:**
```python
from ogb.linkproppred import PygLinkPropPredDataset

# Load the dataset
dataset = PygLinkPropPredDataset(name='ogbl-ppa')

# Get the graph in PyG format
data = dataset[0]

# Get the train/valid/test edge splits
split_edge = dataset.get_edge_split()
```

**Using DGL:**
```python
from ogb.linkproppred import DglLinkPropPredDataset

# Load the dataset
dataset = DglLinkPropPredDataset(name='ogbl-ppa')

# Get the graph in DGL format
graph = dataset[0]

# Get the train/valid/test edge splits
split_edge = dataset.get_edge_split()
```

Sources: [ogb/linkproppred/dataset.py:144-152](), [ogb/linkproppred/dataset_pyg.py:67-81](), [ogb/linkproppred/dataset_dgl.py:131-145]()

## 5. Edge Splits for Train/Valid/Test

OGB datasets come with predefined train/valid/test splits to ensure fair comparison between different methods. These splits are accessed using the `get_edge_split()` method.

```mermaid
flowchart TD
    subgraph "Edge Split Types"
        A["Split Types"] --> B["Throughput Split
        (ogbl-ppa)"]
        A --> C["Time Split
        (ogbl-collab, ogbl-citation2, ogbl-wikikg2)"]
        A --> D["Target Split
        (ogbl-ddi)"]
        A --> E["Random Split
        (ogbl-biokg)"]
        A --> F["Spatial Split
        (ogbl-vessel)"]
    end
    
    subgraph "Edge Split Format"
        G["split_edge"] --> H["train"]
        G --> I["valid"]
        G --> J["test"]
        
        H --> H1["edge - Positive training edges"]
        H --> H2["edge_neg - Negative training edges (if provided)"]
        
        I --> I1["edge - Positive validation edges"]
        I --> I2["edge_neg - Negative validation edges"]
        
        J --> J1["edge - Positive test edges"]
        J --> J2["edge_neg - Negative test edges"]
    end
```

Sources: [ogb/linkproppred/dataset.py:128-142](), [ogb/linkproppred/dataset_pyg.py:67-81](), [ogb/linkproppred/dataset_dgl.py:131-145]()

### 5.1 Split Types

OGB uses various splitting strategies for different datasets:

1. **Throughput Split**: Randomly splitting the edges (used in ogbl-ppa)
2. **Time Split**: Splitting edges based on time information, using earlier edges for training and later edges for validation/testing (used in ogbl-collab, ogbl-citation2, ogbl-wikikg2)
3. **Target Split**: Splitting edges to ensure that certain types of edges appear only in test set (used in ogbl-ddi)
4. **Random Split**: Random edge splitting (used in ogbl-biokg)
5. **Spatial Split**: Splitting edges based on spatial information (used in ogbl-vessel)

Sources: [ogb/linkproppred/master.csv:10](), [ogb/linkproppred/make_master_file.py:18-120]()

## 6. Dataset-Specific Details

Each link property prediction dataset has unique characteristics and properties.

### 6.1 ogbl-ppa

**Protein-protein association prediction** task. The goal is to predict whether proteins interact with each other.
- **Nodes**: Proteins
- **Edges**: Associations between proteins
- **Features**: Node features representing protein characteristics
- **Evaluation Metric**: Hits@100
- **Add Inverse Edge**: True (undirected graph)

### 6.2 ogbl-collab

**Author collaboration prediction** task. The goal is to predict future collaborations between authors.
- **Nodes**: Authors
- **Edges**: Collaborations between authors
- **Features**: Node features representing author characteristics
- **Additional Edge Info**: Edge weight, publication year
- **Evaluation Metric**: Hits@50
- **Split**: Time-based
- **Add Inverse Edge**: True (undirected graph)

### 6.3 ogbl-citation2

**Paper citation recommendation** task. The goal is to predict citations between papers.
- **Nodes**: Papers
- **Edges**: Citations from one paper to another
- **Features**: Node features representing paper content
- **Additional Node Info**: Publication year
- **Evaluation Metric**: Mean Reciprocal Rank (MRR)
- **Split**: Time-based
- **Add Inverse Edge**: False (directed graph)

### 6.4 ogbl-wikikg2

**Wikidata knowledge graph completion** task. The goal is to predict missing relations in the knowledge graph.
- **Nodes**: Entities in Wikidata
- **Edges**: Relations between entities
- **Additional Edge Info**: Relation type
- **Evaluation Metric**: Mean Reciprocal Rank (MRR)
- **Split**: Time-based
- **Add Inverse Edge**: False

### 6.5 ogbl-ddi

**Drug-drug interaction prediction** task. The goal is to predict interactions between drugs.
- **Nodes**: Drugs
- **Edges**: Interactions between drugs
- **Evaluation Metric**: Hits@20
- **Split**: Target-based
- **Add Inverse Edge**: True (undirected graph)

### 6.6 ogbl-biokg

**Biological knowledge graph completion** task. The goal is to predict missing relations in a biological knowledge graph.
- **Nodes**: Biological entities (proteins, diseases, drugs, etc.)
- **Edges**: Relations between biological entities
- **Additional Edge Info**: Relation type
- **Evaluation Metric**: Mean Reciprocal Rank (MRR)
- **Split**: Random
- **Add Inverse Edge**: False
- **Heterogeneous**: True (multiple node and edge types)

### 6.7 ogbl-vessel

**Vessel graph completion** task. The goal is to predict connections in blood vessel networks.
- **Nodes**: Points in blood vessels
- **Edges**: Connections between points
- **Features**: Node and edge features
- **Evaluation Metric**: ROC-AUC
- **Split**: Spatial
- **Add Inverse Edge**: False
- **Binary**: True (binary classification)

Sources: [ogb/linkproppred/make_master_file.py:9-120](), [ogb/linkproppred/master.csv:1-14]()

## 7. Implementation Details

### 7.1 Dataset Loading Pipeline

The dataset loading pipeline in OGB follows these steps:

1. Check if the dataset exists locally in the processed format
2. If not, check if raw data files exist
3. If raw data files don't exist, download them
4. Process the raw data (add inverse edges if needed, etc.)
5. Save the processed data for future use

```mermaid
sequenceDiagram
    participant User
    participant DatasetClass as "Dataset Class"
    participant Local as "Local Storage"
    participant OGB as "OGB Server"
    
    User->>DatasetClass: "Initialize with dataset name"
    DatasetClass->>Local: "Check for processed data"
    
    alt Processed data exists
        Local->>DatasetClass: "Return processed data"
    else No processed data
        DatasetClass->>Local: "Check for raw data"
        
        alt Raw data exists
            Local->>DatasetClass: "Return raw data"
        else No raw data
            DatasetClass->>OGB: "Request dataset download"
            OGB->>Local: "Download dataset"
            Local->>DatasetClass: "Return raw data"
        end
        
        DatasetClass->>DatasetClass: "Process raw data"
        DatasetClass->>Local: "Save processed data"
    end
    
    DatasetClass->>User: "Return dataset object"
```

Sources: [ogb/linkproppred/dataset.py:62-139](), [ogb/linkproppred/dataset_pyg.py:105-139](), [ogb/linkproppred/dataset_dgl.py:70-130]()

### 7.2 Processing Logic

The dataset processing involves several steps:

1. Reading the raw graph data (from CSV or binary format)
2. Adding inverse edges for undirected graphs (if specified)
3. Loading node and edge features (if available)
4. Loading additional files (e.g., relation types for knowledge graphs)
5. Converting to the appropriate format (raw, PyG, or DGL)

Key parameters that affect processing:

- `add_inverse_edge`: Whether to add reverse edges for undirected graphs
- `additional_node_files`: Additional node attributes to load
- `additional_edge_files`: Additional edge attributes to load
- `is_hetero`: Whether the graph is heterogeneous
- `binary`: Whether the raw data is in binary format

Sources: [ogb/linkproppred/dataset.py:100-126](), [ogb/linkproppred/dataset_pyg.py:119-134](), [ogb/linkproppred/dataset_dgl.py:107-124]()

## 8. Conclusion

The OGB Link Property Prediction datasets provide standardized benchmarks for link prediction and knowledge graph completion tasks. They cover various domains and come with predefined train/valid/test splits, enabling fair comparison between different methods. The dataset loading and processing logic is designed to be seamless, supporting both PyTorch Geometric and DGL graph deep learning frameworks.

For evaluation metrics specific to link property prediction tasks, see [Link Property Prediction Evaluation](#4.1).

Sources: [ogb/linkproppred/dataset.py:1-185](), [ogb/linkproppred/dataset_pyg.py:1-176](), [ogb/linkproppred/dataset_dgl.py:1-163](), [ogb/linkproppred/make_master_file.py:1-126](), [ogb/linkproppred/master.csv:1-14]()

---

# Page: Graph Property Prediction Datasets

# Graph Property Prediction Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ogb/graphproppred/dataset_dgl.py](ogb/graphproppred/dataset_dgl.py)
- [ogb/graphproppred/dataset_pyg.py](ogb/graphproppred/dataset_pyg.py)
- [ogb/graphproppred/make_master_file.py](ogb/graphproppred/make_master_file.py)
- [ogb/graphproppred/master.csv](ogb/graphproppred/master.csv)
- [ogb/nodeproppred/make_master_file.py](ogb/nodeproppred/make_master_file.py)
- [ogb/nodeproppred/master.csv](ogb/nodeproppred/master.csv)

</details>



## Purpose and Scope

This document provides detailed information about graph property prediction datasets in the Open Graph Benchmark (OGB). Graph property prediction involves predicting characteristics or attributes associated with entire graphs, which is distinct from node property prediction ([Node Property Prediction Datasets](#3.3)) or link property prediction ([Link Property Prediction Datasets](#3.1)). Graph property prediction tasks are common in molecular applications, where each molecule is represented as a graph and the goal is to predict its properties (e.g., toxicity, solubility).

## Dataset Overview

The OGB graph property prediction datasets primarily consist of molecular graph datasets, a protein-protein interaction network dataset, and a code dataset. These datasets are designed to benchmark graph neural networks on graph-level property prediction tasks.

```mermaid
flowchart TD
    subgraph "GraphPropPredDataset System"
        GPD["GraphPropPredDataset"]
        PyG["PygGraphPropPredDataset"]
        DGL["DglGraphPropPredDataset"]
        
        GPD --- PyG
        GPD --- DGL
    end
    
    subgraph "Dataset Categories"
        MOL["Molecular Datasets"]
        PPI["Protein-Protein Interaction"]
        CODE["Code Dataset"]
    end
    
    PyG --> MOL
    PyG --> PPI
    PyG --> CODE
    
    DGL --> MOL
    DGL --> PPI
    DGL --> CODE
    
    MOL --> MOL1["ogbg-molhiv\nHIV activity"]
    MOL --> MOL2["ogbg-molpcba\n128 binary tasks"]
    MOL --> MOL3["ogbg-molesol\nWater solubility"]
    MOL --> MOL4["10+ other mol datasets"]
    
    PPI --> PPI1["ogbg-ppa\n37-class classification"]
    
    CODE --> CODE1["ogbg-code2\nSubtoken prediction"]
```

Sources: [ogb/graphproppred/master.csv:1-17](), [ogb/graphproppred/make_master_file.py:1-90]()

## Available Datasets and Properties

The table below lists all available graph property prediction datasets in OGB along with their key properties:

| Dataset | Task Type | #Tasks | Evaluation Metric | #Classes | Node Attributes | Edge Attributes | Split Type |
|---------|-----------|--------|------------------|----------|----------------|----------------|------------|
| ogbg-molbace | Binary classification | 1 | ROC-AUC | 2 | Yes | Yes | scaffold |
| ogbg-molbbbp | Binary classification | 1 | ROC-AUC | 2 | Yes | Yes | scaffold |
| ogbg-molclintox | Binary classification | 2 | ROC-AUC | 2 | Yes | Yes | scaffold |
| ogbg-molmuv | Binary classification | 17 | AP | 2 | Yes | Yes | scaffold |
| ogbg-molpcba | Binary classification | 128 | AP | 2 | Yes | Yes | scaffold |
| ogbg-molsider | Binary classification | 27 | ROC-AUC | 2 | Yes | Yes | scaffold |
| ogbg-moltox21 | Binary classification | 12 | ROC-AUC | 2 | Yes | Yes | scaffold |
| ogbg-moltoxcast | Binary classification | 617 | ROC-AUC | 2 | Yes | Yes | scaffold |
| ogbg-molhiv | Binary classification | 1 | ROC-AUC | 2 | Yes | Yes | scaffold |
| ogbg-molesol | Regression | 1 | RMSE | - | Yes | Yes | scaffold |
| ogbg-molfreesolv | Regression | 1 | RMSE | - | Yes | Yes | scaffold |
| ogbg-mollipo | Regression | 1 | RMSE | - | Yes | Yes | scaffold |
| ogbg-molchembl | Binary classification | 1310 | ROC-AUC | 2 | Yes | Yes | scaffold |
| ogbg-ppa | Multiclass classification | 1 | Accuracy | 37 | No | Yes | species |
| ogbg-code2 | Subtoken prediction | 1 | F1 Score | - | Yes | No | project |

Sources: [ogb/graphproppred/master.csv:1-17](), [ogb/graphproppred/make_master_file.py:8-85]()

## Dataset Implementation

OGB provides implementations for both PyTorch Geometric (PyG) and Deep Graph Library (DGL) frameworks:

```mermaid
classDiagram
    class PygGraphPropPredDataset {
        +name: str
        +root: str
        +meta_info: dict
        +num_tasks: int
        +eval_metric: str
        +task_type: str
        +__init__(name, root, transform, pre_transform, meta_dict)
        +get_idx_split(split_type)
        +download()
        +process()
    }
    
    class DglGraphPropPredDataset {
        +name: str
        +root: str
        +meta_info: dict
        +num_tasks: int
        +eval_metric: str
        +task_type: str
        +__init__(name, root, meta_dict)
        +get_idx_split(split_type)
        +pre_process()
    }
    
    class InMemoryDataset {
        +transform
        +pre_transform
        +collate()
    }
    
    InMemoryDataset <|-- PygGraphPropPredDataset
```

Sources: [ogb/graphproppred/dataset_pyg.py:11-166](), [ogb/graphproppred/dataset_dgl.py:11-209]()

## Dataset Loading and Processing Flow

The following diagram illustrates the process of loading and preparing a graph property prediction dataset:

```mermaid
flowchart TD
    A["Dataset Name Input\n(e.g., 'ogbg-molhiv')"] --> B["PygGraphPropPredDataset or\nDglGraphPropPredDataset"]
    B --> C{"Does local\ndataset exist?"}
    C -->|"No"| D["Download dataset\nfrom URL"]
    C -->|"Yes"| E["Load processed\ndataset"]
    D --> F["Extract zip file"]
    F --> G["Process raw data"]
    G --> H["Parse graph structures"]
    H --> I["Extract labels"]
    I --> J["Create dataset\nobjects"]
    J --> E
    E --> K["Return dataset\nand splits"]
    
    K --> K1["Train split"]
    K --> K2["Validation split"]
    K --> K3["Test split"]
```

Sources: [ogb/graphproppred/dataset_pyg.py:66-166](), [ogb/graphproppred/dataset_dgl.py:66-166]()

## Dataset Structure

Each dataset contains the following components:

```mermaid
flowchart LR
    A["GraphPropPredDataset"] --> B["Graphs"]
    A --> C["Labels"]
    A --> D["Split Indices"]
    
    B --> B1["Node Features\n(if available)"]
    B --> B2["Edge Features\n(if available)"]
    B --> B3["Graph Structure\n(edge connectivity)"]
    
    C --> C1["Binary Labels\n(classification)"]
    C --> C2["Float Labels\n(regression)"]
    C --> C3["Token Sequences\n(subtoken prediction)"]
    
    D --> D1["Train Indices"]
    D --> D2["Validation Indices"]
    D --> D3["Test Indices"]
```

Sources: [ogb/graphproppred/dataset_pyg.py:120-166](), [ogb/graphproppred/dataset_dgl.py:128-166]()

## Using Graph Property Prediction Datasets

### With PyTorch Geometric

```python
from ogb.graphproppred import PygGraphPropPredDataset
from torch_geometric.loader import DataLoader

# Load a dataset
dataset = PygGraphPropPredDataset(name='ogbg-molhiv')

# Get dataset splits
split_idx = dataset.get_idx_split()
train_loader = DataLoader(dataset[split_idx['train']], batch_size=32, shuffle=True)
valid_loader = DataLoader(dataset[split_idx['valid']], batch_size=32, shuffle=False)
test_loader = DataLoader(dataset[split_idx['test']], batch_size=32, shuffle=False)

# Access dataset properties
print(f"Number of tasks: {dataset.num_tasks}")
print(f"Evaluation metric: {dataset.eval_metric}")
print(f"Task type: {dataset.task_type}")
```

Sources: [ogb/graphproppred/dataset_pyg.py:11-66]()

### With Deep Graph Library

```python
from ogb.graphproppred import DglGraphPropPredDataset
from ogb.graphproppred.dataset_dgl import collate_dgl
import dgl.dataloading as dgl_loader

# Load a dataset
dataset = DglGraphPropPredDataset(name='ogbg-molhiv')

# Get dataset splits
split_idx = dataset.get_idx_split()
train_loader = dgl_loader.GraphDataLoader(
    dataset[split_idx['train']], batch_size=32, shuffle=True, collate_fn=collate_dgl
)
valid_loader = dgl_loader.GraphDataLoader(
    dataset[split_idx['valid']], batch_size=32, shuffle=False, collate_fn=collate_dgl
)
test_loader = dgl_loader.GraphDataLoader(
    dataset[split_idx['test']], batch_size=32, shuffle=False, collate_fn=collate_dgl
)

# Access dataset properties
print(f"Number of tasks: {dataset.num_tasks}")
print(f"Evaluation metric: {dataset.eval_metric}")
print(f"Task type: {dataset.task_type}")
```

Sources: [ogb/graphproppred/dataset_dgl.py:11-66](), [ogb/graphproppred/dataset_dgl.py:212-220]()

## Dataset Splitting Strategies

OGB graph property prediction datasets use the following splitting strategies:

1. **Scaffold splitting** (for molecular datasets): Molecules are split based on their molecular scaffolds, ensuring that molecules with similar scaffolds are in the same split.

2. **Species splitting** (for PPI dataset): Protein-protein interactions are split based on the species from which they originate.

3. **Project splitting** (for Code dataset): Code snippets are split based on the software projects they come from.

These splitting strategies ensure realistic evaluation scenarios where test data differs structurally from training data.

Sources: [ogb/graphproppred/master.csv:13](), [ogb/graphproppred/make_master_file.py:41-85]()

## Evaluation Metrics

Different datasets use different evaluation metrics depending on the task:

- **ROC-AUC**: Area under the Receiver Operating Characteristic curve, used for binary classification tasks (e.g., `ogbg-molhiv`).

- **AP**: Average Precision, used for binary classification tasks with highly imbalanced data (e.g., `ogbg-molpcba`).

- **RMSE**: Root Mean Squared Error, used for regression tasks (e.g., `ogbg-molesol`).

- **Accuracy**: Used for multiclass classification tasks (e.g., `ogbg-ppa`).

- **F1 Score**: Used for subtoken prediction tasks (e.g., `ogbg-code2`).

The evaluation metric for each dataset is specified in the dataset metadata and can be accessed via the `eval_metric` attribute.

Sources: [ogb/graphproppred/master.csv:3](), [ogb/graphproppred/make_master_file.py:8-85]()

## Metadata Management

The metadata for all graph property prediction datasets is stored in a CSV file and managed through a Python script:

```mermaid
flowchart TD
    A["make_master_file.py"] -->|"generates"| B["master.csv"]
    B -->|"read by"| C["PygGraphPropPredDataset"]
    B -->|"read by"| D["DglGraphPropPredDataset"]
    
    C -->|"loads metadata for"| E["Dataset Name\n(e.g., 'ogbg-molhiv')"]
    D -->|"loads metadata for"| E
    
    E --> F["Version"]
    E --> G["URL"]
    E --> H["Evaluation Metric"]
    E --> I["Task Type"]
    E --> J["Number of Tasks"]
    E --> K["Data Structure Info"]
```

Sources: [ogb/graphproppred/make_master_file.py:1-90](), [ogb/graphproppred/master.csv:1-17](), [ogb/graphproppred/dataset_pyg.py:35-41](), [ogb/graphproppred/dataset_dgl.py:35-41]()

---

# Page: Node Property Prediction Datasets

# Node Property Prediction Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ogb/graphproppred/make_master_file.py](ogb/graphproppred/make_master_file.py)
- [ogb/graphproppred/master.csv](ogb/graphproppred/master.csv)
- [ogb/nodeproppred/dataset_dgl.py](ogb/nodeproppred/dataset_dgl.py)
- [ogb/nodeproppred/dataset_pyg.py](ogb/nodeproppred/dataset_pyg.py)
- [ogb/nodeproppred/make_master_file.py](ogb/nodeproppred/make_master_file.py)
- [ogb/nodeproppred/master.csv](ogb/nodeproppred/master.csv)

</details>



## Purpose and Scope

This document provides detailed information about the node property prediction datasets in the Open Graph Benchmark (OGB). Node property prediction is the task of predicting properties of nodes in a graph, which is a fundamental task in graph machine learning. For information about other dataset types like link prediction or graph prediction, see [Link Property Prediction Datasets](#3.1) and [Graph Property Prediction Datasets](#3.2).

## Overview

Node property prediction datasets in OGB are designed for benchmarking machine learning models on node classification tasks. These datasets include real-world graphs from various domains such as biology, social networks, citation networks, and e-commerce.

```mermaid
flowchart TD
    subgraph "Node Property Prediction"
        NodeDataset["PygNodePropPredDataset/DglNodePropPredDataset"]
        DatasetMetadata["Dataset Metadata (master.csv)"]
        NodeDataset --> |reads metadata from| DatasetMetadata
        
        subgraph "Dataset Loading Flow"
            load["__init__()"] --> check{Dataset exists\nlocally?}
            check -->|No| download[Download dataset]
            download --> process[Process dataset]
            check -->|Yes| load_processed[Load processed data]
            process --> load_processed
        end
        
        subgraph "Access Methods"
            data["self.data / self.graph"] 
            labels["self.labels / data.y"]
            splits["get_idx_split()"]
        end
        
        NodeDataset --> load
        load_processed --> data
        load_processed --> labels
        NodeDataset --> splits
    end
```

Sources: [ogb/nodeproppred/dataset_pyg.py:11-198](), [ogb/nodeproppred/dataset_dgl.py:12-218]()

## Available Datasets

OGB provides five node property prediction datasets, each with different characteristics and applications. The table below summarizes these datasets:

| Dataset | Description | #Nodes | #Edges | #Features | #Classes | Task Type | Metric | Split |
|---------|-------------|--------|--------|-----------|----------|-----------|--------|-------|
| ogbn-proteins | Protein-protein interaction network | 132,534 | 39,561,252 | - | 2 | Binary classification | ROC-AUC | Species |
| ogbn-products | Amazon product co-purchasing network | 2,449,029 | 61,859,140 | 100 | 47 | Multiclass classification | Accuracy | Sales ranking |
| ogbn-arxiv | arXiv paper citation network | 169,343 | 1,166,243 | 128 | 40 | Multiclass classification | Accuracy | Time |
| ogbn-mag | Heterogeneous academic graph | 1,939,743 | 21,111,007 | Varies | 349 | Multiclass classification | Accuracy | Time |
| ogbn-papers100M | Large-scale citation network | 111M | 1.6B | 128 | 172 | Multiclass classification | Accuracy | Time |

Sources: [ogb/nodeproppred/master.csv:1-16](), [ogb/nodeproppred/make_master_file.py:1-87]()

### Dataset Details

Below is a more detailed description of each dataset:

#### ogbn-proteins

A protein-protein association network where nodes represent proteins and edges indicate different types of associations between proteins. The task is to predict the presence of protein functions (binary classification for 112 tasks).

- **Split strategy**: Split by species, to test model generalization to unseen species
- **Features**: No node features, but 8-dimensional edge features representing different association types
- **Additional files**: Node species information

#### ogbn-products

An Amazon product co-purchasing network where nodes represent products and edges indicate that two products are frequently bought together. The task is to predict the product category (multiclass classification with 47 categories).

- **Split strategy**: Split by sales ranking, to test model generalization to less popular products
- **Features**: 100-dimensional node features extracted from product descriptions
- **Additional files**: None

#### ogbn-arxiv

A citation network of arXiv papers, where nodes are papers and directed edges represent citations. The task is to predict the subject area of each paper (multiclass classification with 40 categories).

- **Split strategy**: Split by publication time, to test model generalization to future papers
- **Features**: 128-dimensional node features from title and abstract embeddings
- **Additional files**: Node year information (publication year)

#### ogbn-mag

A heterogeneous academic graph with four types of nodes (papers, authors, institutions, and fields of study) and four types of edges between them. The task is to predict the venue (conference or journal) of each paper (multiclass classification with 349 categories).

- **Split strategy**: Split by publication time
- **Features**: Node features for each node type
- **Additional files**: Node year information, edge relation types
- **Note**: This is a heterogeneous graph dataset

#### ogbn-papers100M

A massive paper citation network with 111 million nodes and 1.6 billion edges. The task is to predict the subject areas of papers (multiclass classification with 172 categories).

- **Split strategy**: Split by publication time
- **Features**: 128-dimensional node features from paper embeddings
- **Additional files**: Node year information
- **Note**: This dataset is stored in binary format due to its large size

Sources: [ogb/nodeproppred/master.csv:1-16](), [ogb/nodeproppred/make_master_file.py:8-83]()

## Dataset Architecture

OGB provides node property prediction datasets in two formats, compatible with two popular graph learning libraries: PyTorch Geometric (PyG) and Deep Graph Library (DGL).

```mermaid
classDiagram
    class PygNodePropPredDataset {
        +name: str
        +root: str
        +data: Data
        +slices: dict
        +meta_info: dict
        +__init__(name, root, transform, pre_transform, meta_dict)
        +get_idx_split(split_type): dict
        +num_classes: int
        +process(): void
        +download(): void
    }
    
    class DglNodePropPredDataset {
        +name: str
        +root: str
        +graph: DGLGraph
        +labels: tensor
        +meta_info: dict
        +__init__(name, root, meta_dict)
        +get_idx_split(split_type): dict
        +num_classes: int
        +pre_process(): void
        +__getitem__(idx): tuple
        +__len__(): int
    }
    
    PygNodePropPredDataset --> "1" MetaData: reads
    DglNodePropPredDataset --> "1" MetaData: reads
    
    class MetaData {
        +num_tasks: int
        +num_classes: int
        +eval_metric: str
        +task_type: str
        +download_name: str
        +version: int
        +url: str
        +add_inverse_edge: bool
        +has_node_attr: bool
        +has_edge_attr: bool
        +split: str
        +additional_node_files: str
        +additional_edge_files: str
        +is_hetero: bool
        +binary: bool
    }
```

Sources: [ogb/nodeproppred/dataset_pyg.py:11-198](), [ogb/nodeproppred/dataset_dgl.py:12-218]()

### PyTorch Geometric Implementation

The `PygNodePropPredDataset` class in [ogb/nodeproppred/dataset_pyg.py]() provides the PyG implementation for node property prediction datasets. It inherits from PyG's `InMemoryDataset` class and implements the following key methods:

- `__init__`: Initializes the dataset, checking for local copies and metadata
- `download`: Downloads the dataset if it doesn't exist locally
- `process`: Processes the raw dataset files into PyG format
- `get_idx_split`: Returns the training/validation/test splits

For PyG, the dataset is stored as a single `Data` object with:
- `data.x`: Node features
- `data.edge_index`: Graph connectivity
- `data.edge_attr`: Edge features (if available)
- `data.y`: Node labels

For heterogeneous graphs, the dataset uses PyG's heterogeneous graph format with dictionaries for node features, edge indices, and labels.

### DGL Implementation

The `DglNodePropPredDataset` class in [ogb/nodeproppred/dataset_dgl.py]() provides the DGL implementation with similar functionality:

- `__init__`: Initializes the dataset
- `pre_process`: Handles downloading and processing
- `get_idx_split`: Returns the training/validation/test splits
- `__getitem__`: Returns the graph and labels

For DGL, the dataset is stored as a `DGLGraph` object for homogeneous graphs or a heterogeneous graph object for heterogeneous graphs, along with node labels.

Sources: [ogb/nodeproppred/dataset_pyg.py:11-198](), [ogb/nodeproppred/dataset_dgl.py:12-218]()

## Dataset Loading and Processing Flow

The dataset loading and processing pipeline follows these steps:

```mermaid
flowchart TD
    Start["Dataset Constructor Called"] --> A{Dataset exists\nlocally?}
    A -->|No| B["Download Dataset\ndownload()"]
    A -->|Yes| C{Latest version?}
    C -->|No| D["Ask user to update"]
    C -->|Yes| E{Processed file\nexists?}
    D -->|Yes| B
    D -->|No| End["Exit"]
    B --> F["Extract Files"]
    F --> G["Process Raw Files\nprocess()"]
    E -->|No| G
    E -->|Yes| H["Load Processed Data"]
    G --> H
    H --> I["Return Dataset Object"]
    
    subgraph "Dataset Access"
        I --> J["Access Graph Structure\ndata.edge_index / graph"]
        I --> K["Access Node Features\ndata.x / graph.ndata"]
        I --> L["Access Labels\ndata.y / labels"]
        I --> M["Get Train/Val/Test Splits\nget_idx_split()"]
    end
```

Sources: [ogb/nodeproppred/dataset_pyg.py:11-135](), [ogb/nodeproppred/dataset_dgl.py:12-118]()

## Dataset Format and Structure

### Raw Format

The raw dataset files are stored in the `raw` directory within each dataset's folder. Depending on the dataset, they may include:

- For non-binary format:
  - `edge.csv.gz`: Edge list (source, target)
  - `node-feat.csv.gz`: Node features (if available)
  - `edge-feat.csv.gz`: Edge features (if available)
  - `node-label.csv.gz`: Node labels
  - Additional files: e.g., `node_year.csv.gz`, `node_species.csv.gz`, etc.

- For binary format (for large datasets):
  - `data.npz`: Contains all graph information in compressed NumPy format
  - `node-label.npz`: Node labels

- For heterogeneous graphs:
  - `num-node-dict.csv.gz`: Number of nodes for each node type
  - `triplet-type-list.csv.gz`: Edge list with node and edge types
  - Multiple label files for different node types

Sources: [ogb/nodeproppred/dataset_pyg.py:102-117](), [ogb/nodeproppred/dataset_dgl.py:85-92]()

### Processed Format

After processing, the data is stored in a format that can be efficiently loaded by the respective graph learning libraries:

- For PyG: `geometric_data_processed.pt` - A PyTorch saved object containing the graph data and slices
- For DGL: `dgl_data_processed` - A DGL saved graph object

Sources: [ogb/nodeproppred/dataset_pyg.py:121](), [ogb/nodeproppred/dataset_dgl.py:73]()

## Train/Validation/Test Splits

Each dataset comes with predefined train/validation/test splits, which are designed to simulate realistic application scenarios:

```mermaid
flowchart TD
    splits["Dataset Splits"] --> time["Time-based Split\n(arxiv, mag, papers100M)"]
    splits --> sales["Sales Ranking Split\n(products)"]
    splits --> species["Species Split\n(proteins)"]
    
    time --> |"train"| past["Past Papers"]
    time --> |"validation"| recent["Recent Papers"]
    time --> |"test"| future["Future Papers"]
    
    sales --> |"train"| popular["Popular Products"]
    sales --> |"validation"| medium["Medium Popularity"]
    sales --> |"test"| unpopular["Less Popular Products"]
    
    species --> |"train"| species1["Species Group 1"]
    species --> |"validation"| species2["Species Group 2"]
    species --> |"test"| species3["Species Group 3"]
```

The splits are accessed using the `get_idx_split()` method, which returns a dictionary with keys 'train', 'valid', and 'test', each containing the node indices for the respective split.

Sources: [ogb/nodeproppred/dataset_pyg.py:71-95](), [ogb/nodeproppred/dataset_dgl.py:184-208]()

## Usage Examples

### Loading a Dataset (PyG)

```python
from ogb.nodeproppred import PygNodePropPredDataset

# Load the dataset
dataset = PygNodePropPredDataset(name='ogbn-arxiv')

# Get graph data
data = dataset[0]  # Only one graph in the dataset

# Access node features and labels
x = data.x  # Node features
y = data.y  # Node labels

# Get the train/validation/test splits
split_idx = dataset.get_idx_split()
train_idx, valid_idx, test_idx = split_idx["train"], split_idx["valid"], split_idx["test"]
```

### Loading a Dataset (DGL)

```python
from ogb.nodeproppred import DglNodePropPredDataset

# Load the dataset
dataset = DglNodePropPredDataset(name='ogbn-arxiv')

# Get graph data
graph, labels = dataset[0]  # Only one graph in the dataset

# Access node features and labels
x = graph.ndata['feat']  # Node features
y = labels  # Node labels

# Get the train/validation/test splits
split_idx = dataset.get_idx_split()
train_idx, valid_idx, test_idx = split_idx["train"], split_idx["valid"], split_idx["test"]
```

For heterogeneous graphs like `ogbn-mag`, the usage is slightly different as it involves accessing node features and labels for specific node types.

Sources: [ogb/nodeproppred/dataset_pyg.py:201-205](), [ogb/nodeproppred/dataset_dgl.py:220-225]()

## Conclusion

The OGB Node Property Prediction Datasets provide a standardized way to benchmark graph neural networks on node classification tasks. With datasets from diverse domains and predefined splits that simulate realistic application scenarios, they enable fair and meaningful evaluation of model performance. The datasets are compatible with both PyG and DGL, making them accessible to researchers using either framework.

---

# Page: Large Scale Challenge Datasets

# Large Scale Challenge Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/graphproppred/code2/utils.py](examples/graphproppred/code2/utils.py)
- [examples/lsc/mag240m/README.md](examples/lsc/mag240m/README.md)
- [examples/lsc/pcqm4m-v2/README.md](examples/lsc/pcqm4m-v2/README.md)
- [examples/lsc/pcqm4m/README.md](examples/lsc/pcqm4m/README.md)
- [examples/lsc/wikikg90m-v2/README.md](examples/lsc/wikikg90m-v2/README.md)
- [examples/lsc/wikikg90m/README.md](examples/lsc/wikikg90m/README.md)
- [ogb/lsc/__init__.py](ogb/lsc/__init__.py)
- [ogb/lsc/mag240m.py](ogb/lsc/mag240m.py)
- [ogb/lsc/pcqm4m.py](ogb/lsc/pcqm4m.py)
- [ogb/lsc/pcqm4m_dgl.py](ogb/lsc/pcqm4m_dgl.py)
- [ogb/lsc/pcqm4m_pyg.py](ogb/lsc/pcqm4m_pyg.py)
- [ogb/lsc/utils.py](ogb/lsc/utils.py)
- [ogb/lsc/wikikg90m.py](ogb/lsc/wikikg90m.py)
- [ogb/lsc/wikikg90mv2.py](ogb/lsc/wikikg90mv2.py)

</details>



## Purpose and Scope

This document provides a technical overview of the Large Scale Challenge (LSC) datasets in the Open Graph Benchmark (OGB). These datasets are specifically designed to test graph machine learning algorithms on massive-scale, real-world graphs. This page details the three main LSC datasets: MAG240M, PCQM4M/PCQM4Mv2, and WikiKG90M/WikiKG90Mv2, including their structure, implementation, and evaluation methods.

For information about standard-sized OGB datasets, see the pages for [Link Property Prediction Datasets](#3.1), [Graph Property Prediction Datasets](#3.2), and [Node Property Prediction Datasets](#3.3).

## Large Scale Challenge Overview

The LSC datasets represent significantly larger and more complex graph learning tasks than the standard OGB datasets. Each focuses on a different graph learning task:

**LSC Datasets Overview**

```mermaid
graph TD
    subgraph "OGB Large Scale Challenge Datasets"
        MAG240M["MAG240M<br>Academic Graph<br>Node Classification"]
        PCQM4M["PCQM4M/v2<br>Molecular Graphs<br>Graph Regression"]
        WikiKG90M["WikiKG90M/v2<br>Knowledge Graph<br>Link Prediction"]
    end
    
    subgraph "Dataset Statistics"
        MAG240MStats["240M nodes<br>1.7B edges<br>153 classes"]
        PCQM4MStats["3.8M graphs<br>HOMO-LUMO gap prediction"]
        WikiKG90MStats["90M entities<br>1.3B triplets"]
    end
    
    MAG240M --- MAG240MStats
    PCQM4M --- PCQM4MStats
    WikiKG90M --- WikiKG90MStats
    
    subgraph "Python Classes"
        MAG240MDS["MAG240MDataset<br>MAG240MEvaluator"]
        PCQM4MDS["PCQM4MDataset/PCQM4Mv2Dataset<br>PCQM4MEvaluator/PCQM4Mv2Evaluator"]
        WikiKG90MDS["WikiKG90MDataset/WikiKG90Mv2Dataset<br>WikiKG90MEvaluator/WikiKG90Mv2Evaluator"]
    end
    
    MAG240M --- MAG240MDS
    PCQM4M --- PCQM4MDS
    WikiKG90M --- WikiKG90MDS
```

Sources: [ogb/lsc/mag240m.py](), [ogb/lsc/pcqm4m.py](), [ogb/lsc/wikikg90m.py](), [ogb/lsc/wikikg90mv2.py](), [ogb/lsc/__init__.py]()

## Dataset Loading Pattern

All LSC datasets follow a similar pattern for data loading and processing:

```mermaid
flowchart TD
    A["Dataset Initialization"] --> B{"Check local files"}
    B -- "Not found" --> C["Download from URL"]
    C --> D["Extract files"]
    D --> E["Process data"]
    B -- "Found" --> F["Load processed data"]
    E --> F
    F --> G["Return dataset object with access methods"]
    G --> H1["Access graph structure"]
    G --> H2["Access node/edge features"]
    G --> H3["Get train/val/test splits"]
    G --> H4["Conversion utilities (e.g., to_pyg_hetero_data)"]
```

Sources: [ogb/lsc/mag240m.py:28-57](), [ogb/lsc/pcqm4m.py:16-56](), [ogb/lsc/wikikg90m.py:15-40]()

## MAG240M Dataset

### Structure and Task

MAG240M is a heterogeneous academic graph derived from the Microsoft Academic Graph with 240 million nodes. The task is to predict the subject areas of papers (node classification).

```mermaid
graph TD
    subgraph "MAG240M Heterogeneous Graph"
        Papers["Papers<br>(240M nodes)"]
        Authors["Authors"]
        Institutions["Institutions"]
        
        Papers -- "cites" --> Papers
        Authors -- "writes" --> Papers
        Authors -- "affiliated with" --> Institutions
    end
    
    subgraph "Node Properties"
        PaperFeats["Paper Features<br>(768-dim vectors)"]
        PaperLabels["Paper Labels<br>(153 subject areas)"]
        PaperYear["Publication Year"]
    end
    
    Papers --- PaperFeats
    Papers --- PaperLabels
    Papers --- PaperYear
    
    subgraph "Data Splits"
        Train["Training Papers<br>(1.4M)"]
        Valid["Validation Papers<br>(90K)"]
        Test["Test Papers<br>(146K)"]
    end
```

Sources: [ogb/lsc/mag240m.py:14-51](), [examples/lsc/mag240m/README.md:1-10]()

### Implementation Details

The `MAG240MDataset` class provides access to all aspects of the MAG240M graph:

```python
# Example usage
dataset = MAG240MDataset(root='dataset')

# Access statistics
num_papers = dataset.num_papers
num_authors = dataset.num_authors
num_institutions = dataset.num_institutions
num_classes = dataset.num_classes

# Access node features and labels
paper_feat = dataset.paper_feat  # memory-mapped access
paper_label = dataset.paper_label
paper_year = dataset.paper_year

# Access edge indices
author_paper_edge = dataset.edge_index('author', 'writes', 'paper')
author_inst_edge = dataset.edge_index('author', 'affiliated_with', 'institution')
paper_paper_edge = dataset.edge_index('paper', 'cites', 'paper')

# Get dataset splits
split_dict = dataset.get_idx_split()
train_idx = split_dict['train']
valid_idx = split_dict['valid']
test_idx = split_dict['test-dev']  # or 'test-challenge'

# Convert to PyG format (optional)
pyg_data = dataset.to_pyg_hetero_data()
```

Sources: [ogb/lsc/mag240m.py:84-159]()

### Evaluation

The evaluation metric for MAG240M is classification accuracy:

```python
# Example evaluation
evaluator = MAG240MEvaluator()
result = evaluator.eval({
    'y_pred': predictions,  # model predictions
    'y_true': ground_truth  # ground truth labels
})
print(f"Accuracy: {result['acc']}")

# Save test submission
evaluator.save_test_submission(
    input_dict={'y_pred': test_predictions},
    dir_path='results',
    mode='test-dev'  # or 'test-challenge'
)
```

Sources: [ogb/lsc/mag240m.py:162-200](), [examples/lsc/mag240m/README.md:135-147]()

## PCQM4M/PCQM4Mv2 Dataset

### Structure and Task

PCQM4M (and its updated version PCQM4Mv2) is a molecular graph dataset. The task is to predict the HOMO-LUMO gap, a quantum chemical property (graph regression).

```mermaid
graph TD
    subgraph "PCQM4M Molecular Graphs"
        Molecules["3.8M Molecular Graphs"]
        
        Atoms["Nodes: Atoms<br>Node features: Atom properties"]
        Bonds["Edges: Bonds<br>Edge features: Bond properties"]
        Target["Target: HOMO-LUMO gap<br>(regression task)"]
    end
    
    Molecules --> Atoms
    Molecules --> Bonds
    Molecules --> Target
    
    subgraph "Data Representation"
        SMILES["SMILES String<br>Textual representation"]
        Graph["Graph Structure<br>Computational representation"]
    end
    
    SMILES -- "smiles2graph()" --> Graph
    
    subgraph "Implementation Variants"
        Original["PCQM4MDataset"]
        DGL["DglPCQM4MDataset"]
        PyG["PygPCQM4MDataset"]
    end
```

Sources: [ogb/lsc/pcqm4m.py:15-57](), [examples/lsc/pcqm4m/README.md:1-5]()

### Implementation Details

The dataset is available in three variants: a library-agnostic version, a DGL-specific version, and a PyG-specific version:

```python
# Library-agnostic version
from ogb.lsc import PCQM4MDataset
dataset = PCQM4MDataset(root='dataset')

# DGL-specific version
from ogb.lsc import DglPCQM4MDataset
dgl_dataset = DglPCQM4MDataset(root='dataset')

# PyG-specific version
from ogb.lsc import PygPCQM4MDataset
pyg_dataset = PygPCQM4MDataset(root='dataset')

# Accessing data
graph, label = dataset[0]  # Get first molecule
split_dict = dataset.get_idx_split()
```

The dataset provides molecular graphs with atom (node) and bond (edge) features. The target is the HOMO-LUMO gap, a quantum chemical property measured in eV.

Sources: [ogb/lsc/pcqm4m.py:78-125](), [ogb/lsc/pcqm4m_dgl.py:14-109](), [ogb/lsc/pcqm4m_pyg.py:15-106]()

### Evaluation

The evaluation metric for PCQM4M is Mean Absolute Error (MAE):

```python
# Example evaluation
evaluator = PCQM4MEvaluator()
result = evaluator.eval({
    'y_pred': predictions,
    'y_true': ground_truth
})
print(f"MAE: {result['mae']}")

# Save test submission
evaluator.save_test_submission(
    input_dict={'y_pred': test_predictions},
    dir_path='results'
)
```

Sources: [ogb/lsc/pcqm4m.py:152-201](), [examples/lsc/pcqm4m/README.md:57-64]()

## WikiKG90M/WikiKG90Mv2 Dataset

### Structure and Task

WikiKG90M (and its updated version WikiKG90Mv2) is a knowledge graph derived from Wikidata with 90 million entities. The task is to predict missing links (link prediction).

```mermaid
graph TD
    subgraph "WikiKG90M Knowledge Graph"
        Entities["Entities<br>(90M nodes)"]
        Relations["Relations"]
        Triplets["Triplets (h,r,t)<br>head-relation-tail"]
    end
    
    subgraph "Feature Representation"
        EntityFeats["Entity Features<br>(768-dim vectors)"]
        RelationFeats["Relation Features<br>(768-dim vectors)"]
    end
    
    Entities --- EntityFeats
    Relations --- RelationFeats
    
    subgraph "Task Definition"
        InputHR["Input: (h,r,?)"]
        Predict["Predict: t"]
        Ranking["Evaluation: MRR<br>(Mean Reciprocal Rank)"]
    end
    
    InputHR --> Predict --> Ranking
```

Sources: [ogb/lsc/wikikg90m.py:13-40](), [ogb/lsc/wikikg90mv2.py:14-39](), [examples/lsc/wikikg90m/README.md:1-5]()

### Implementation Details

The WikiKG90M dataset provides access to entity and relation features, training triplets, and validation/test data:

```python
# Original version (deprecated)
from ogb.lsc import WikiKG90MDataset
dataset = WikiKG90MDataset(root='dataset')

# Updated version
from ogb.lsc import WikiKG90Mv2Dataset
dataset = WikiKG90Mv2Dataset(root='dataset')

# Access statistics and features
num_entities = dataset.num_entities
num_relations = dataset.num_relations
entity_feat = dataset.entity_feat  # memory-mapped access
relation_feat = dataset.relation_feat

# Access training triplets
train_hrt = dataset.train_hrt  # shape: (num_triplets, 3)

# Access validation data
valid_dict = dataset.valid_dict
valid_hr = valid_dict['h,r->t']['hr']
valid_t = valid_dict['h,r->t']['t']

# Access test data
test_dict = dataset.test_dict('test-dev')  # or 'test-challenge'
test_hr = test_dict['h,r->t']['hr']
```

Sources: [ogb/lsc/wikikg90m.py:65-170](), [ogb/lsc/wikikg90mv2.py:66-171]()

### Evaluation

The evaluation metric for WikiKG90M is Mean Reciprocal Rank (MRR):

```python
# Example evaluation
evaluator = WikiKG90MEvaluator()
result = evaluator.eval({
    'h,r->t': {
        't_pred_top10': predictions,  # Top-10 predictions for each (h,r) pair
        't_correct_index': correct_indices  # Index of correct tail entity
    }
})
print(f"MRR: {result['mrr']}")

# Save test submission
evaluator.save_test_submission(
    input_dict={
        'h,r->t': {
            't_pred_top10': test_predictions  # shape: (num_test_triplets, 10)
        }
    },
    dir_path='results'
)
```

Sources: [ogb/lsc/wikikg90m.py:176-252](), [examples/lsc/wikikg90m/README.md:43-53](), [ogb/lsc/wikikg90mv2.py:177-254]()

## Baseline Models and Performance

Each LSC dataset comes with baseline implementations and reported performance. Here's a summary:

### MAG240M Baselines

| Model | Valid Accuracy (%) | Test Accuracy (%) | \#Parameters | Hardware |
|:------|:-------------------|:------------------|:-------------|:---------|
| MLP | 52.67 | 52.73 | 0.5M | GeForce RTX 2080 Ti |
| Label Propagation | 58.44 | 56.29 | 0 | --- |
| SGC | 65.82 | 65.29 | 0.7M | GeForce RTX 2080 Ti |
| SIGN | 66.64 | 66.09 | 3.8M | GeForce RTX 2080 Ti |
| MLP+C&S | 66.98 | 66.18 | 0.5M | GeForce RTX 2080 Ti |
| GraphSAGE | 66.79 | 66.28 | 4.9M | GeForce RTX 2080 Ti |
| GAT | 67.15 | 66.80 | 4.9M | GeForce RTX 2080 Ti |
| R-GraphSAGE | 69.86 | 68.94 | 12.2M | GeForce RTX 2080 Ti |
| R-GAT | 70.02 | 69.42 | 12.3M | GeForce RTX 2080 Ti |

Sources: [examples/lsc/mag240m/README.md:135-150]()

### PCQM4Mv2 Baselines

| Model | Valid MAE | Test-dev MAE | \#Parameters | Hardware |
|:------|:----------|:-------------|:-------------|:---------|
| GIN | 0.1195 | 0.1218 | 3.8M | GeForce RTX 2080 |
| GIN-virtual | 0.1083 | 0.1084 | 6.7M | GeForce RTX 2080 |
| GCN | 0.1379 | 0.1398 | 2.0M | GeForce RTX 2080 |
| GCN-virtual | 0.1153 | 0.1152 | 4.9M | GeForce RTX 2080 |
| MLP+Fingerprint | 0.1753 | 0.1760 | 16.1M | GeForce RTX 2080 |

Sources: [examples/lsc/pcqm4m-v2/README.md:56-65]()

### WikiKG90M Baselines

| Model | Valid MRR | Test MRR | \#Parameters | Hardware |
|:------|:----------|:---------|:-------------|:---------|
| TransE-Shallow | 0.7559 | 0.7412 | 17.4B | Tesla P100 |
| ComplEx-Shallow | 0.6142 | 0.5883 | 17.4B | Tesla P100 |
| TransE-RoBERTa | 0.6039 | 0.6288 | 0.3M | Tesla P100 |
| ComplEx-RoBERTa | 0.7052 | 0.7186 | 0.3M | Tesla P100 |
| TransE-Concat | 0.8494 | 0.8548 | 17.4B | Tesla P100 |
| ComplEx-Concat | 0.8425 | 0.8637 | 17.4B | Tesla P100 |

Sources: [examples/lsc/wikikg90m/README.md:43-53]()

## Version and Deprecation Notice

Several datasets have been updated to newer versions:

- PCQM4M has been updated to PCQM4Mv2
- WikiKG90M has been updated to WikiKG90Mv2

When using these datasets, it's recommended to use the latest versions. The code will display a deprecation notice if you use an older version:

```python
# When using deprecated dataset:
from ogb.lsc import PCQM4MDataset
dataset = PCQM4MDataset()
# Output: The PCQM4M has been deprecated. The leaderboard is no longer maintained.
#         Please use PCQM4Mv2 instead.
```

Sources: [ogb/lsc/pcqm4m.py:16-18](), [ogb/lsc/wikikg90m.py:16-17]()

## Data Flow Pipeline

The complete data flow pipeline for LSC datasets integrates with the broader OGB system:

```mermaid
flowchart TD
    subgraph "Dataset Selection"
        UserCode["User Code"]
        DatasetClass["Dataset Class<br>(e.g., MAG240MDataset)"]
    end
    
    subgraph "Data Loading & Processing"
        Download["Download (if needed)"]
        Process["Process raw data"]
        Cache["Cache processed data"]
        Load["Load dataset"]
    end
    
    subgraph "Data Access"
        Features["Node/Edge Features"]
        Structure["Graph Structure"]
        Splits["Dataset Splits"]
    end
    
    subgraph "Model Training & Evaluation"
        Train["Train Model"]
        Evaluate["Evaluate Model"]
        Submission["Generate Submission"]
    end
    
    UserCode --> DatasetClass
    DatasetClass --> Download
    Download --> Process
    Process --> Cache
    Cache --> Load
    Load --> Features
    Load --> Structure
    Load --> Splits
    Features --> Train
    Structure --> Train
    Splits --> Train
    Train --> Evaluate
    Evaluate --> Submission
    
    subgraph "Evaluator Classes"
        Evaluator["Evaluator<br>(e.g., MAG240MEvaluator)"]
    end
    
    Evaluator --> Evaluate
    Evaluator --> Submission
```

Sources: [ogb/lsc/mag240m.py:28-57](), [ogb/lsc/pcqm4m.py:16-56](), [ogb/lsc/wikikg90m.py:15-40](), [ogb/lsc/wikikg90mv2.py:14-39]()

## Memory Efficiency Considerations

Due to the large size of these datasets, special attention is paid to memory efficiency:

1. **Memory-mapped arrays**: Node features are loaded using NumPy's `mmap_mode='r'` for out-of-core access:
   ```python
   # Memory-mapped access to node features
   paper_feat = dataset.paper_feat  # Does not load entire array into memory
   ```

2. **Separate accessor methods** for loading entire arrays:
   ```python
   # Load entire array into memory (use with caution)
   all_paper_feat = dataset.all_paper_feat
   ```

3. **Test set splitting**: The LSC datasets split the test set into "test-dev" and "test-challenge" subsets:
   ```python
   # This function in ogb/lsc/utils.py divides test set
   split_test(self.__split__)
   ```

Sources: [ogb/lsc/mag240m.py:117-136](), [ogb/lsc/wikikg90m.py:81-100](), [ogb/lsc/utils.py:4-26]()

---

# Page: Evaluation System

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ogb/graphproppred/evaluate.py](ogb/graphproppred/evaluate.py)
- [ogb/linkproppred/evaluate.py](ogb/linkproppred/evaluate.py)
- [ogb/nodeproppred/evaluate.py](ogb/nodeproppred/evaluate.py)

</details>



The Open Graph Benchmark (OGB) Evaluation System provides standardized metrics and evaluation procedures for measuring the performance of machine learning models on graph-based tasks. This document describes the architecture, components, and usage of the evaluation system in OGB.

For information about specific datasets, see [Dataset System](#3).

## Overview

The OGB Evaluation System is designed to ensure fair and consistent evaluation across different graph machine learning tasks. It provides specialized evaluators for each task type (link, graph, and node property prediction), each with metrics appropriate for that task. The system supports inputs in both numpy array and PyTorch tensor formats.

```mermaid
graph TD
    subgraph "OGB Evaluation System"
        ES["Evaluation System"] --> LE["Link Property Prediction Evaluator"]
        ES --> GE["Graph Property Prediction Evaluator"]
        ES --> NE["Node Property Prediction Evaluator"]
        
        LE --> LM["Link Metrics<br>- Hits@K<br>- MRR<br>- ROC-AUC"]
        GE --> GM["Graph Metrics<br>- ROC-AUC<br>- AP<br>- RMSE<br>- Accuracy<br>- F1"]
        NE --> NM["Node Metrics<br>- ROC-AUC<br>- Accuracy"]
    end
    
    DS["Dataset System"] --> ES
    ES --> TR["Evaluation Results"]
```

Sources: [ogb/linkproppred/evaluate.py](), [ogb/graphproppred/evaluate.py](]), [ogb/nodeproppred/evaluate.py]()

## Architecture

The Evaluation System consists of three main evaluator classes, each implemented in its own file:

1. `Evaluator` in [ogb/linkproppred/evaluate.py]() - For link property prediction tasks
2. `Evaluator` in [ogb/graphproppred/evaluate.py]() - For graph property prediction tasks
3. `Evaluator` in [ogb/nodeproppred/evaluate.py]() - For node property prediction tasks

Each evaluator follows the same core workflow but implements task-specific metrics and handling.

```mermaid
flowchart TD
    A["Model Predictions"] --> B["Evaluator.eval()"]
    C["Ground Truth"] --> B
    B --> D["_parse_and_check_input()"]
    D --> E{"Task-specific<br>evaluation"}
    E --> F["Return<br>evaluation results"]
    
    subgraph "Evaluator Initialization"
        I["Dataset Name"] --> J["Evaluator.__init__()"]
        J --> K["Read metadata from<br>master.csv"]
        K --> L["Determine<br>evaluation metric"]
    end
```

Sources: [ogb/linkproppred/evaluate.py:12-26](), [ogb/graphproppred/evaluate.py:12-26](), [ogb/nodeproppred/evaluate.py:12-26]()

## Evaluator Classes

### Common Structure

All evaluator classes share a similar structure and workflow:

1. **Initialization**: Each evaluator is initialized with a dataset name and reads dataset-specific metadata from a `master.csv` file to determine the appropriate evaluation metric.

2. **Input Parsing**: The `_parse_and_check_input` method validates input formats and converts between numpy arrays and PyTorch tensors as needed.

3. **Evaluation**: The `eval` method directs inputs to the appropriate metric computation method based on the dataset's evaluation metric.

4. **Documentation Properties**: Properties like `expected_input_format` and `expected_output_format` provide documentation on how to use the evaluator.

### Specific Evaluators

#### Link Property Prediction Evaluator

| Method | Purpose |
|--------|---------|
| `_eval_hits` | Computes Hits@K metric |
| `_eval_mrr` | Computes Mean Reciprocal Rank |
| `_eval_rocauc` | Computes ROC-AUC score |

Sources: [ogb/linkproppred/evaluate.py:214-296]()

#### Graph Property Prediction Evaluator

| Method | Purpose |
|--------|---------|
| `_eval_rocauc` | Computes ROC-AUC score |
| `_eval_ap` | Computes Average Precision |
| `_eval_rmse` | Computes Root Mean Square Error |
| `_eval_acc` | Computes Accuracy |
| `_eval_F1` | Computes F1 score |

Sources: [ogb/graphproppred/evaluate.py:168-268]()

#### Node Property Prediction Evaluator

| Method | Purpose |
|--------|---------|
| `_eval_rocauc` | Computes ROC-AUC score |
| `_eval_acc` | Computes Accuracy |

Sources: [ogb/nodeproppred/evaluate.py:116-142]()

## Evaluation Metrics

The OGB Evaluation System provides various metrics appropriate for different graph learning tasks:

```mermaid
graph TD
    subgraph "Evaluation Metrics"
        EM["Evaluation Metrics"] --> Classification["Classification Metrics"]
        EM --> Ranking["Ranking Metrics"]
        EM --> Regression["Regression Metrics"]
        
        Classification --> ROCAUC["ROC-AUC"]
        Classification --> AP["Average Precision"]
        Classification --> ACC["Accuracy"]
        Classification --> F1["F1 Score"]
        
        Ranking --> HitsK["Hits@K"]
        Ranking --> MRR["Mean Reciprocal Rank"]
        
        Regression --> RMSE["Root Mean Square Error"]
    end
    
    subgraph "Task Types"
        TT["Task Types"] --> Link["Link Property Prediction"]
        TT --> Graph["Graph Property Prediction"]
        TT --> Node["Node Property Prediction"]
    end
    
    Link --> HitsK
    Link --> MRR
    Link --> ROCAUC
    
    Graph --> ROCAUC
    Graph --> AP
    Graph --> RMSE
    Graph --> ACC
    Graph --> F1
    
    Node --> ROCAUC
    Node --> ACC
```

Sources: [ogb/linkproppred/evaluate.py:147-160](), [ogb/graphproppred/evaluate.py:89-107](), [ogb/nodeproppred/evaluate.py:69-78]()

### Link Property Prediction Metrics

1. **Hits@K**: Measures whether the positive edges are ranked within the top K according to their predicted scores. It represents the percentage of positive edges that appear in the top K.

2. **Mean Reciprocal Rank (MRR)**: Computes the mean of the reciprocal ranks of the positive edges. The reciprocal rank is the multiplicative inverse of the rank of the first relevant edge.

3. **ROC-AUC**: Area under the Receiver Operating Characteristic curve, measuring the ability to distinguish between positive and negative edges.

### Graph Property Prediction Metrics

1. **ROC-AUC**: Area under the ROC curve for binary classification tasks.

2. **Average Precision (AP)**: Computes the average precision score.

3. **Root Mean Square Error (RMSE)**: Measures the root mean square error for regression tasks.

4. **Accuracy**: Percentage of correctly classified instances for classification tasks.

5. **F1 Score**: Harmonic mean of precision and recall for sequence prediction tasks.

### Node Property Prediction Metrics

1. **ROC-AUC**: Area under the ROC curve for binary classification tasks.

2. **Accuracy**: Percentage of correctly classified nodes.

## Usage Examples

### Link Property Prediction

```python
from ogb.linkproppred import Evaluator

# Initialize evaluator for a specific dataset
evaluator = Evaluator(name="ogbl-citation2")

# Prepare predictions and ground truth
y_pred_pos = model_predictions_for_positive_edges  # Shape: (num_edges,)
y_pred_neg = model_predictions_for_negative_edges  # Shape: (num_edges,)

# Create input dictionary
input_dict = {
    "y_pred_pos": y_pred_pos,
    "y_pred_neg": y_pred_neg
}

# Evaluate
result = evaluator.eval(input_dict)
hits_at_k = result[f"hits@{evaluator.K}"]
```

### Graph Property Prediction

```python
from ogb.graphproppred import Evaluator

# Initialize evaluator for a specific dataset
evaluator = Evaluator(name="ogbg-molhiv")

# Prepare predictions and ground truth
y_true = ground_truth_labels  # Shape: (num_graphs, num_tasks)
y_pred = model_predictions  # Shape: (num_graphs, num_tasks)

# Create input dictionary
input_dict = {
    "y_true": y_true,
    "y_pred": y_pred
}

# Evaluate
result = evaluator.eval(input_dict)
rocauc = result["rocauc"]
```

### Node Property Prediction

```python
from ogb.nodeproppred import Evaluator

# Initialize evaluator for a specific dataset
evaluator = Evaluator(name="ogbn-arxiv")

# Prepare predictions and ground truth
y_true = ground_truth_labels  # Shape: (num_nodes, num_tasks)
y_pred = model_predictions  # Shape: (num_nodes, num_tasks)

# Create input dictionary
input_dict = {
    "y_true": y_true,
    "y_pred": y_pred
}

# Evaluate
result = evaluator.eval(input_dict)
accuracy = result["acc"]
```

## Implementation Details

### Metadata Handling

All evaluators read from a task-specific `master.csv` file during initialization to determine the appropriate evaluation metric for a given dataset. This centralized approach ensures consistency and makes it easy to add new datasets.

```python
meta_info = pd.read_csv(os.path.join(os.path.dirname(__file__), 'master.csv'), 
                        index_col=0, keep_default_na=False)
self.eval_metric = meta_info[self.name]['eval metric']
```

Sources: [ogb/linkproppred/evaluate.py:17-25](), [ogb/graphproppred/evaluate.py:17-26](), [ogb/nodeproppred/evaluate.py:17-26]()

### Input Format Flexibility

The evaluation system supports both numpy arrays and PyTorch tensors as inputs, with automatic conversion between formats as needed:

```python
# converting to torch.Tensor to numpy on cpu
if torch is not None and isinstance(y_true, torch.Tensor):
    y_true = y_true.detach().cpu().numpy()

if torch is not None and isinstance(y_pred, torch.Tensor):
    y_pred = y_pred.detach().cpu().numpy()
```

Sources: [ogb/linkproppred/evaluate.py:47-72](), [ogb/graphproppred/evaluate.py:42-49](), [ogb/nodeproppred/evaluate.py:43-49]()

### Special Handling for Missing Values

Some evaluators have special handling for missing values (NaN) in the data:

```python
# ignore nan values
is_labeled = y_true[:,i] == y_true[:,i]
rocauc_list.append(roc_auc_score(y_true[is_labeled,i], y_pred[is_labeled,i]))
```

Sources: [ogb/graphproppred/evaluate.py:178-180](), [ogb/nodeproppred/evaluate.py:126-127]()

## For More Information

- For details on Link Property Prediction Evaluation, see [Link Property Prediction Evaluation](#4.1)
- For details on Graph Property Prediction Evaluation, see [Graph Property Prediction Evaluation](#4.2)
- For details on Node Property Prediction Evaluation, see [Node Property Prediction Evaluation](#4.3)
- For information about the Dataset System, see [Dataset System](#3)

---

# Page: Link Property Prediction Evaluation

# Link Property Prediction Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ogb/graphproppred/evaluate.py](ogb/graphproppred/evaluate.py)
- [ogb/linkproppred/evaluate.py](ogb/linkproppred/evaluate.py)
- [ogb/nodeproppred/evaluate.py](ogb/nodeproppred/evaluate.py)

</details>



## Purpose and Scope

This document details the link property prediction evaluation system in the Open Graph Benchmark (OGB). It covers the evaluation metrics, their implementation, and usage for assessing link prediction model performance on graph data. For information about the datasets used in link property prediction, see [Link Property Prediction Datasets](#3.1).

## Overview

Link property prediction evaluation is a critical component of the OGB system that provides standardized metrics for assessing how well models predict properties of edges in graphs. The evaluation system implements several ranking-based and classification-based metrics tailored to different link prediction scenarios.

```mermaid
flowchart TD
    A["Link Prediction Model"] --> B["Model Predictions"]
    B --> |"y_pred_pos, y_pred_neg"| C["LinkPropPred Evaluator"]
    C --> D{"Metric Type"}
    D --> |"Hits@K"| E["_eval_hits()"]
    D --> |"MRR"| F["_eval_mrr()"]
    D --> |"ROC-AUC"| G["_eval_rocauc()"]
    E --> H["Evaluation Results"]
    F --> H
    G --> H
```

Sources: [ogb/linkproppred/evaluate.py:13-160]()

## Evaluation Metrics

The Link Property Prediction Evaluator in OGB supports three main evaluation metrics:

| Metric | Description | Use Case |
|--------|-------------|----------|
| Hits@K | Measures the percentage of positive edges that are ranked among the top K predictions | When evaluating recommendation quality for a fixed number of suggestions |
| MRR (Mean Reciprocal Rank) | Average of the reciprocal ranks of positive edges | When the exact ranking of positive edges matters |
| ROC-AUC (Area Under ROC Curve) | Area under the receiver operating characteristic curve | When evaluating binary classification performance |

### Hits@K

Hits@K evaluates whether positive edges are ranked higher than the Kth highest-scoring negative edge. It answers the question: "Is the true edge among the top K predicted edges?"

The implementation first identifies the score of the Kth highest-scoring negative edge, then counts what proportion of positive edges have scores exceeding this threshold.

```mermaid
graph TD
    A["Input: y_pred_pos, y_pred_neg"] --> B["Find kth highest score in y_pred_neg"]
    B --> C["Count positive edges with scores > kth highest negative"]
    C --> D["Hits@K = count / total positive edges"]
```

Sources: [ogb/linkproppred/evaluate.py:214-235]()

### Mean Reciprocal Rank (MRR)

MRR measures the average reciprocal of the rank of positive edges among all candidate edges. The implementation calculates:
1. The optimistic rank (treating the positive edge as first among ties)
2. The pessimistic rank (treating the positive edge as last among ties)
3. The final rank as the average of the two
4. The reciprocal of this rank

Additionally, the MRR evaluator also calculates Hits@1, Hits@3, and Hits@10 values.

```mermaid
graph TD
    A["Input: y_pred_pos, y_pred_neg"] --> B["Calculate optimistic rank"]
    A --> C["Calculate pessimistic rank"]
    B --> D["Average of ranks"]
    C --> D
    D --> E["Calculate reciprocal: 1/rank"]
    E --> F["Calculate Hits@1, Hits@3, Hits@10"]
    E --> G["Output: MRR and Hits metrics"]
```

Sources: [ogb/linkproppred/evaluate.py:237-278]()

### ROC-AUC

ROC-AUC measures the model's ability to distinguish between positive and negative edges. It's implemented by concatenating the positive and negative predictions and computing the area under the ROC curve using scikit-learn's `roc_auc_score` function.

```mermaid
graph TD
    A["Input: y_pred_pos, y_pred_neg"] --> B["Convert to numpy arrays if needed"]
    B --> C["Create labels (1 for pos, 0 for neg)"]
    C --> D["Concatenate predictions"]
    D --> E["Calculate ROC-AUC score"]
```

Sources: [ogb/linkproppred/evaluate.py:280-296]()

## Evaluator Class

The `Evaluator` class is the central component of the link property prediction evaluation system.

```mermaid
classDiagram
    class Evaluator {
        +name: str
        +eval_metric: str
        +K: int (for Hits@K)
        +__init__(name)
        +_parse_and_check_input(input_dict)
        +eval(input_dict)
        +_eval_hits(y_pred_pos, y_pred_neg, type_info)
        +_eval_mrr(y_pred_pos, y_pred_neg, type_info)
        +_eval_rocauc(y_pred_pos, y_pred_neg, type_info)
        +expected_input_format
        +expected_output_format
    }
```

Sources: [ogb/linkproppred/evaluate.py:13-212]()

### Initialization

The evaluator is initialized with a dataset name, which determines the evaluation metric to use. The evaluator reads a master CSV file to obtain the appropriate metric for the specified dataset.

```python
evaluator = Evaluator(name='ogbl-citation2')
```

Sources: [ogb/linkproppred/evaluate.py:13-26]()

### Input Format

The input format varies by evaluation metric:

#### For Hits@K and ROC-AUC

```python
input_dict = {
    'y_pred_pos': y_pred_pos,  # 1D array/tensor of scores for positive edges
    'y_pred_neg': y_pred_neg   # 1D array/tensor of scores for negative edges
}
```

#### For MRR

```python
input_dict = {
    'y_pred_pos': y_pred_pos,  # 1D array/tensor of scores for positive edges
    'y_pred_neg': y_pred_neg   # 2D array/tensor of scores for negative edges
}
```

The evaluator supports both NumPy arrays and PyTorch tensors as inputs.

Sources: [ogb/linkproppred/evaluate.py:33-145]()

### Output Format

The output is a dictionary containing the evaluation metrics:

#### For Hits@K

```python
{'hits@K': float}  # where K is determined by the dataset
```

#### For MRR

```python
{
    'hits@1_list': list,  # List of binary values indicating if positive edge is ranked first
    'hits@3_list': list,  # List of binary values indicating if positive edge is in top 3
    'hits@10_list': list, # List of binary values indicating if positive edge is in top 10
    'mrr_list': list      # List of reciprocal ranks for each positive edge
}
```

#### For ROC-AUC

```python
{'rocauc': float}
```

Sources: [ogb/linkproppred/evaluate.py:191-211]()

## Input Validation and Processing

The evaluator performs extensive input validation to ensure the provided data is in the correct format:

1. Checks if required keys are present in the input dictionary
2. Validates input types (NumPy arrays or PyTorch tensors)
3. Ensures correct dimensions for inputs
4. Converts inputs to a consistent format (either both NumPy or both PyTorch)

```mermaid
flowchart TD
    A["Input Dictionary"] --> B{"Check Required Keys"}
    B -->|"Missing Keys"| C["Raise RuntimeError"]
    B -->|"Keys OK"| D["Extract y_pred_pos, y_pred_neg"]
    D --> E{"Check Input Types"}
    E -->|"Invalid Types"| F["Raise ValueError"]
    E -->|"Types OK"| G{"Standardize to PyTorch or NumPy"}
    G --> H{"Validate Dimensions"}
    H -->|"Invalid Dimensions"| I["Raise RuntimeError"]
    H -->|"Dimensions OK"| J["Return Validated Inputs"]
```

Sources: [ogb/linkproppred/evaluate.py:33-145]()

## Usage Example

Here's a typical usage example for the Link Property Prediction Evaluator:

```python
from ogb.linkproppred import Evaluator

# Initialize the evaluator with a dataset name
evaluator = Evaluator(name='ogbl-citation2')

# Get model predictions for positive and negative edges
# This is typically the output of your link prediction model
y_pred_pos = model.predict(positive_edges)
y_pred_neg = model.predict(negative_edges)

# Create input dictionary
input_dict = {
    'y_pred_pos': y_pred_pos,
    'y_pred_neg': y_pred_neg
}

# Evaluate predictions
result = evaluator.eval(input_dict)

# Print results
print(result)
```

Sources: [ogb/linkproppred/evaluate.py:298-311]()

## Implementation Considerations

### Type Handling

The evaluator supports both NumPy arrays and PyTorch tensors as inputs, providing flexibility for different machine learning frameworks. When mixed types are provided, the evaluator converts NumPy arrays to PyTorch tensors.

Sources: [ogb/linkproppred/evaluate.py:47-77]()

### Computational Efficiency

For efficiency, especially with large graphs, it's recommended to use PyTorch tensors on GPU when possible. The evaluator is designed to maintain GPU acceleration if the inputs are PyTorch tensors on a GPU.

Sources: [ogb/linkproppred/evaluate.py:166-170]()

## Relationship to Other OGB Components

The Link Property Prediction Evaluator is part of OGB's broader evaluation system, which includes similar evaluators for node property prediction and graph property prediction tasks. It works alongside the link property prediction datasets to provide a standardized benchmarking framework.

```mermaid
graph TD
    A["OGB Evaluation System"] --> B["LinkPropPred Evaluator"]
    A --> C["NodePropPred Evaluator"]
    A --> D["GraphPropPred Evaluator"]
    
    E["OGB Dataset System"] --> F["LinkPropPred Datasets"]
    E --> G["NodePropPred Datasets"]
    E --> H["GraphPropPred Datasets"]
    
    B <--> F
    C <--> G
    D <--> H
```

Sources: [ogb/linkproppred/evaluate.py:1-13](), [ogb/graphproppred/evaluate.py:1-13](), [ogb/nodeproppred/evaluate.py:1-13]()

---

# Page: Graph Property Prediction Evaluation

# Graph Property Prediction Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ogb/graphproppred/evaluate.py](ogb/graphproppred/evaluate.py)
- [ogb/linkproppred/evaluate.py](ogb/linkproppred/evaluate.py)
- [ogb/nodeproppred/evaluate.py](ogb/nodeproppred/evaluate.py)

</details>



## Purpose and Scope

This document describes the evaluation system for graph property prediction tasks within the Open Graph Benchmark (OGB). It covers the evaluation metrics, input/output formats, and implementation details for measuring the performance of machine learning models on graph property prediction tasks. For information about link property prediction evaluation, see [Link Property Prediction Evaluation](#4.1), and for node property prediction evaluation, see [Node Property Prediction Evaluation](#4.3).

## Overview of Graph Property Prediction

Graph property prediction involves predicting properties of entire graphs, as opposed to individual nodes or edges. In OGB, this task category includes datasets such as molecular property prediction (e.g., toxicity, solubility) or protein-protein association network classification.

```mermaid
flowchart LR
    subgraph "Graph Property Prediction"
        Model["ML Model"] --> Predictions["Graph-level Predictions"]
        Predictions --> Evaluator["Evaluator Class"]
        GroundTruth["Ground Truth Labels"] --> Evaluator
        Evaluator --> Metrics["Evaluation Metrics"]
    end
    
    Metrics --> ROCAUC["ROC-AUC"]
    Metrics --> AP["Average Precision (AP)"]
    Metrics --> RMSE["Root Mean Squared Error"]
    Metrics --> ACC["Accuracy"]
    Metrics --> F1["F1 Score"]
```

Sources: [ogb/graphproppred/evaluate.py:13-13](), [ogb/graphproppred/evaluate.py:89-107]()

## Evaluator Class

The `Evaluator` class is the core component for evaluating graph property prediction models in OGB. It is designed to handle different types of prediction tasks using appropriate evaluation metrics based on the dataset.

```mermaid
classDiagram
    class Evaluator {
        +name: string
        +num_tasks: int
        +eval_metric: string
        +__init__(name)
        +_parse_and_check_input(input_dict)
        +eval(input_dict)
        +expected_input_format()
        +expected_output_format()
        -_eval_rocauc(y_true, y_pred)
        -_eval_ap(y_true, y_pred)
        -_eval_rmse(y_true, y_pred)
        -_eval_acc(y_true, y_pred)
        -_eval_F1(seq_ref, seq_pred)
    }
```

Sources: [ogb/graphproppred/evaluate.py:13-107]()

### Initialization

The evaluator is initialized with a dataset name, which determines the evaluation metric and number of tasks:

1. It loads metadata from a CSV file to determine the appropriate evaluation metrics
2. Validates that the provided dataset name exists
3. Sets the evaluation metric and number of tasks based on the dataset metadata

Sources: [ogb/graphproppred/evaluate.py:14-26]()

## Supported Evaluation Metrics

The evaluator supports several evaluation metrics depending on the dataset and prediction task:

| Metric | Description | Use Case | Implementation |
|--------|-------------|----------|---------------|
| ROC-AUC | Area Under the Receiver Operating Characteristic curve | Binary classification | [ogb/graphproppred/evaluate.py:168-185]() |
| AP | Average Precision | Binary classification | [ogb/graphproppred/evaluate.py:188-207]() |
| RMSE | Root Mean Squared Error | Regression | [ogb/graphproppred/evaluate.py:209-220]() |
| Accuracy | Classification accuracy | Multi-class classification | [ogb/graphproppred/evaluate.py:222-230]() |
| F1 | F1 score | Sequence prediction | [ogb/graphproppred/evaluate.py:232-268]() |

Sources: [ogb/graphproppred/evaluate.py:89-107](), [ogb/graphproppred/evaluate.py:168-268]()

## Evaluation Process

The evaluation process follows a standard flow from model predictions to evaluation results:

```mermaid
flowchart TD
    Input["Input Dictionary"] --> Parse["Parse and Check Input"]
    Parse --> Metric{"Determine Metric"}
    Metric -->|"ROC-AUC"| ROCAUC["_eval_rocauc()"]
    Metric -->|"AP"| AP["_eval_ap()"]
    Metric -->|"RMSE"| RMSE["_eval_rmse()"]
    Metric -->|"Accuracy"| ACC["_eval_acc()"]
    Metric -->|"F1"| F1["_eval_F1()"]
    
    ROCAUC --> Result["Evaluation Result"]
    AP --> Result
    RMSE --> Result
    ACC --> Result
    F1 --> Result
```

Sources: [ogb/graphproppred/evaluate.py:89-107]()

## Input Format Requirements

The evaluator expects different input formats depending on the evaluation metric being used:

### For ROC-AUC, AP, RMSE, and Accuracy

The input should be a dictionary with two keys:
- `y_true`: Ground truth labels with shape (num_graphs, num_tasks)
- `y_pred`: Predicted scores with shape (num_graphs, num_tasks)

Both can be provided as either numpy arrays or PyTorch tensors.

```mermaid
flowchart LR
    subgraph "Input Format for ROC-AUC/AP/RMSE/ACC"
        Input["input_dict"] --> YTrue["y_true: shape (num_graphs, num_tasks)"]
        Input --> YPred["y_pred: shape (num_graphs, num_tasks)"]
    end
```

Sources: [ogb/graphproppred/evaluate.py:29-64](), [ogb/graphproppred/evaluate.py:110-133]()

### For F1 Score

The input should be a dictionary with two keys:
- `seq_ref`: A list of lists of strings (reference sequences)
- `seq_pred`: A list of lists of strings (predicted sequences)

Sources: [ogb/graphproppred/evaluate.py:66-83](), [ogb/graphproppred/evaluate.py:134-140]()

## Implementation Details

### ROC-AUC Calculation

The ROC-AUC evaluation:
1. Processes each task separately
2. Ignores unlabeled data (NaN values)
3. Only calculates AUC when there are both positive and negative samples
4. Returns the average ROC-AUC across all tasks

Sources: [ogb/graphproppred/evaluate.py:168-185]()

### Average Precision Calculation

The AP evaluation:
1. Processes each task separately
2. Ignores unlabeled data (NaN values)
3. Only calculates AP when there are both positive and negative samples
4. Returns the average AP across all tasks

Sources: [ogb/graphproppred/evaluate.py:188-207]()

### RMSE Calculation

The RMSE evaluation:
1. Processes each task separately
2. Ignores unlabeled data (NaN values)
3. Calculates the square root of the mean squared error
4. Returns the average RMSE across all tasks

Sources: [ogb/graphproppred/evaluate.py:209-220]()

### Accuracy Calculation

The accuracy evaluation:
1. Processes each task separately
2. Ignores unlabeled data (NaN values)
3. Calculates the proportion of correct predictions
4. Returns the average accuracy across all tasks

Sources: [ogb/graphproppred/evaluate.py:222-230]()

### F1 Score Calculation

The F1 score evaluation:
1. Processes each sample separately
2. Treats predictions and references as sets
3. Calculates precision, recall, and F1 for each sample
4. Returns the average precision, recall, and F1 across all samples

Sources: [ogb/graphproppred/evaluate.py:232-268]()

## Usage Example

The following demonstrates how to use the Evaluator for graph property prediction tasks:

1. Initialize the evaluator with a dataset name
2. Prepare ground truth and predicted values
3. Create an input dictionary with the required format
4. Call the eval method to get evaluation results

```python
# Initialize evaluator
evaluator = Evaluator(name='ogbg-molhiv')

# Prepare data
y_true = # Ground truth labels, shape (num_graphs, 1)
y_pred = # Model predictions, shape (num_graphs, 1)

# Create input dictionary
input_dict = {'y_true': y_true, 'y_pred': y_pred}

# Get evaluation results
result = evaluator.eval(input_dict)
print(result)  # {'rocauc': 0.823}
```

Sources: [ogb/graphproppred/evaluate.py:284-299]()

## Dataset-specific Evaluation Metrics

Different graph property prediction datasets use different evaluation metrics:

| Dataset | Evaluation Metric | Number of Tasks |
|---------|-------------------|----------------|
| ogbg-molhiv | ROC-AUC | 1 |
| ogbg-molpcba | AP | 128 |
| ogbg-ppa | Accuracy | 1 |
| ogbg-code2 | F1 | 1 |
| ogbg-mollipo | RMSE | 1 |

The specific evaluation metric and number of tasks for each dataset are determined based on the metadata loaded during the initialization of the Evaluator.

Sources: [ogb/graphproppred/evaluate.py:25-26](), [ogb/graphproppred/evaluate.py:282-319]()

## Handling Edge Cases

The evaluator includes several checks to handle edge cases:

1. For ROC-AUC and AP: Only calculates metrics when there are both positive and negative samples
2. For all metrics: Ignores NaN values in ground truth labels
3. For F1 score: Handles cases where precision or recall is zero

Sources: [ogb/graphproppred/evaluate.py:177-183](), [ogb/graphproppred/evaluate.py:198-205](), [ogb/graphproppred/evaluate.py:217](), [ogb/graphproppred/evaluate.py:248-260]()

---

# Page: Node Property Prediction Evaluation

# Node Property Prediction Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ogb/graphproppred/evaluate.py](ogb/graphproppred/evaluate.py)
- [ogb/linkproppred/evaluate.py](ogb/linkproppred/evaluate.py)
- [ogb/nodeproppred/evaluate.py](ogb/nodeproppred/evaluate.py)

</details>



## Purpose and Scope

This document describes the evaluation system for node property prediction tasks in the Open Graph Benchmark (OGB). Node property prediction involves predicting labels or properties of nodes in a graph. This page covers the evaluation metrics, input/output formats, and practical usage of the evaluation system. For information about other evaluation types, see [Link Property Prediction Evaluation](#4.1) or [Graph Property Prediction Evaluation](#4.2).

## Overview of Node Property Prediction Evaluation

The OGB provides standardized evaluation metrics for node property prediction tasks through the `Evaluator` class. The evaluation process involves comparing model predictions against ground truth labels to compute performance metrics such as ROC-AUC or accuracy.

```mermaid
flowchart TD
    A["Model Predictions"] --> B["Evaluator"]
    C["Ground Truth"] --> B
    B --> D{"Evaluation Metric"}
    D -->|ROC-AUC| E["_eval_rocauc()"]
    D -->|Accuracy| F["_eval_acc()"]
    E --> G["Final Score"]
    F --> G
```

Sources: [ogb/nodeproppred/evaluate.py:69-78]()

## Evaluator Class

The `Evaluator` class is the core component for node property prediction evaluation. It's initialized with a dataset name and automatically determines the appropriate evaluation metric based on the dataset's metadata.

```mermaid
classDiagram
    class Evaluator {
        +name: str
        +num_tasks: int
        +eval_metric: str
        +__init__(name)
        +eval(input_dict): dict
        +_parse_and_check_input(input_dict): tuple
        +_eval_rocauc(y_true, y_pred): dict
        +_eval_acc(y_true, y_pred): dict
        +expected_input_format: str
        +expected_output_format: str
    }
```

Sources: [ogb/nodeproppred/evaluate.py:13-142]()

## Supported Evaluation Metrics

The node property prediction evaluator supports two primary metrics, determined based on the dataset being evaluated:

| Metric | Description | Use Case | Implementation |
|--------|-------------|----------|---------------|
| ROC-AUC | Area Under the Receiver Operating Characteristic Curve | Binary classification (e.g., protein functions) | [ogb/nodeproppred/evaluate.py:116-132]() |
| Accuracy | Proportion of correctly classified nodes | Multi-class classification (e.g., product categories, paper subjects) | [ogb/nodeproppred/evaluate.py:134-142]() |

Sources: [ogb/nodeproppred/evaluate.py:25-26](), [ogb/nodeproppred/evaluate.py:116-142]()

## Evaluation Process

The evaluation process follows a consistent pattern for all node property prediction tasks:

```mermaid
flowchart LR
    A["Input Dictionary"] --> B["Parse and Check Input"]
    B --> C["Determine Metric"]
    C --> D{"Metric Type"}
    D -->|ROC-AUC| E["Calculate ROC-AUC"]
    D -->|Accuracy| F["Calculate Accuracy"]
    E --> G["Return Results"]
    F --> G
```

Sources: [ogb/nodeproppred/evaluate.py:69-78]()

## Input and Output Formats

### Input Format

The evaluator expects a dictionary with two keys:
- `y_true`: Ground truth labels (numpy ndarray or torch tensor)
- `y_pred`: Predicted scores or labels (numpy ndarray or torch tensor)

Both should have shape `(num_nodes, num_tasks)` where:
- `num_nodes` is the number of nodes being evaluated
- `num_tasks` is the number of prediction tasks (varies by dataset)

```mermaid
flowchart TD
    A["input_dict"] --> B["y_true: shape (num_nodes, num_tasks)"]
    A --> C["y_pred: shape (num_nodes, num_tasks)"]
    B --> D["Parse and Validate"]
    C --> D
```

Sources: [ogb/nodeproppred/evaluate.py:29-67](), [ogb/nodeproppred/evaluate.py:81-100]()

### Output Format

The evaluator returns a dictionary containing the evaluation results:

- For ROC-AUC: `{'rocauc': float}`
- For Accuracy: `{'acc': float}`

The returned value is the average score across all tasks in the dataset.

Sources: [ogb/nodeproppred/evaluate.py:102-114]()

## ROC-AUC Evaluation Details

The ROC-AUC evaluation is implemented as follows:

1. For each task (column in the prediction matrix):
   - Check if there are both positive and negative examples
   - Compute the ROC-AUC score for that task
2. Average the scores across all tasks

The implementation handles missing values by only considering labeled nodes for each task.

```mermaid
flowchart TD
    A["y_true, y_pred"] --> B["For each task i"]
    B --> C{"Has positive and\nnegative examples?"}
    C -->|Yes| D["Compute ROC-AUC for task i"]
    C -->|No| E["Skip task"]
    D --> F["Add to rocauc_list"]
    E --> B
    F --> B
    B -->|All tasks processed| G["Return average ROC-AUC"]
```

Sources: [ogb/nodeproppred/evaluate.py:116-132]()

## Accuracy Evaluation Details

The accuracy evaluation follows a similar process:

1. For each task (column in the prediction matrix):
   - Identify the labeled nodes
   - Count the number of correctly classified nodes
   - Calculate the accuracy for that task
2. Average the accuracy scores across all tasks

```mermaid
flowchart TD
    A["y_true, y_pred"] --> B["For each task i"]
    B --> C["Identify labeled nodes"]
    C --> D["Calculate correct predictions"]
    D --> E["Compute accuracy for task i"]
    E --> F["Add to acc_list"]
    F --> B
    B -->|All tasks processed| G["Return average accuracy"]
```

Sources: [ogb/nodeproppred/evaluate.py:134-142]()

## Usage Examples

### Example 1: Evaluating with ROC-AUC

```python
from ogb.nodeproppred import Evaluator

# Initialize the evaluator for a specific dataset
evaluator = Evaluator(name='ogbn-proteins')

# Prepare ground truth and predictions
# y_true: binary labels of shape (num_nodes, num_tasks)
# y_pred: prediction scores of shape (num_nodes, num_tasks)

# Create input dictionary
input_dict = {
    'y_true': y_true,
    'y_pred': y_pred
}

# Evaluate predictions
result = evaluator.eval(input_dict)
print(f"ROC-AUC score: {result['rocauc']}")
```

Sources: [ogb/nodeproppred/evaluate.py:149-156]()

### Example 2: Evaluating with Accuracy

```python
from ogb.nodeproppred import Evaluator

# Initialize the evaluator for a specific dataset
evaluator = Evaluator(name='ogbn-arxiv')

# Prepare ground truth and predictions
# y_true: class labels of shape (num_nodes, 1)
# y_pred: predicted class labels of shape (num_nodes, 1)

# Create input dictionary
input_dict = {
    'y_true': y_true,
    'y_pred': y_pred
}

# Evaluate predictions
result = evaluator.eval(input_dict)
print(f"Accuracy: {result['acc']}")
```

Sources: [ogb/nodeproppred/evaluate.py:168-176]()

## Integration with Overall OGB Evaluation System

The node property prediction evaluator is part of OGB's comprehensive evaluation system, which includes similar evaluators for link property prediction and graph property prediction tasks.

```mermaid
flowchart TD
    A["OGB Evaluation System"] --> B["NodePropPredEvaluator"]
    A --> C["LinkPropPredEvaluator"]
    A --> D["GraphPropPredEvaluator"]
    
    B --> B1["ROC-AUC Evaluation"]
    B --> B2["Accuracy Evaluation"]
    
    C --> C1["Hits@K Evaluation"]
    C --> C2["MRR Evaluation"]
    C --> C3["ROC-AUC Evaluation"]
    
    D --> D1["ROC-AUC Evaluation"]
    D --> D2["AP Evaluation"]
    D --> D3["RMSE Evaluation"]
    D --> D4["Accuracy Evaluation"]
```

Sources: [ogb/nodeproppred/evaluate.py:13-142](), [ogb/linkproppred/evaluate.py:13-296](), [ogb/graphproppred/evaluate.py:13-269]()

## Summary

The node property prediction evaluation system in OGB provides standardized metrics for evaluating node classification tasks. The system supports ROC-AUC for binary classification and accuracy for multi-class classification. By using the provided `Evaluator` class, researchers can ensure consistent and fair evaluation of their node property prediction models.

---

# Page: Example Models & Baselines

# Example Models & Baselines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/lsc/mag240m/README.md](examples/lsc/mag240m/README.md)
- [examples/lsc/mag240m/correct_and_smooth.py](examples/lsc/mag240m/correct_and_smooth.py)
- [examples/lsc/mag240m/gnn.py](examples/lsc/mag240m/gnn.py)
- [examples/lsc/mag240m/preprocess_correct_and_smooth.py](examples/lsc/mag240m/preprocess_correct_and_smooth.py)
- [examples/lsc/mag240m/preprocess_sgc.py](examples/lsc/mag240m/preprocess_sgc.py)
- [examples/lsc/mag240m/rgnn.py](examples/lsc/mag240m/rgnn.py)
- [examples/lsc/mag240m/root.py](examples/lsc/mag240m/root.py)
- [examples/lsc/mag240m/sgc.py](examples/lsc/mag240m/sgc.py)
- [examples/lsc/mag240m/sign.py](examples/lsc/mag240m/sign.py)
- [examples/lsc/pcqm4m-v2/README.md](examples/lsc/pcqm4m-v2/README.md)
- [examples/lsc/pcqm4m/README.md](examples/lsc/pcqm4m/README.md)
- [examples/lsc/wikikg90m-v2/README.md](examples/lsc/wikikg90m-v2/README.md)
- [examples/lsc/wikikg90m/README.md](examples/lsc/wikikg90m/README.md)

</details>



This page provides an overview of the example models and baseline implementations included in the Open Graph Benchmark (OGB) repository. These example models serve as reference implementations for researchers to understand how to use the OGB datasets and evaluation metrics, as well as baseline performance benchmarks for comparison with novel methods.

## Purpose and Scope

The example models in OGB are organized according to the three main task categories, plus large-scale challenge datasets:

1. Node Property Prediction models
2. Link Property Prediction models
3. Graph Property Prediction models
4. Large Scale Challenge models (MAG240M, PCQM4M/v2, WikiKG90M/v2)

Each implementation demonstrates how to:
- Load and preprocess OGB datasets
- Set up appropriate model architectures
- Train models using the dataset splits provided by OGB
- Evaluate model performance using OGB evaluators
- Generate submission files for test sets

## Model Architecture Overview

The following diagram shows the main categories of example models provided in the OGB repository:

```mermaid
flowchart TD
    subgraph "Example Models"
        A["Node Property Prediction Models"]
        B["Link Property Prediction Models"]
        C["Graph Property Prediction Models"]
        D["Large Scale Challenge Models"]
    end
    
    A --> A1["GNN (GraphSAGE/GAT)"]
    A --> A2["MLP"]
    A --> A3["Label Propagation"]
    A --> A4["SGC"]
    A --> A5["SIGN"]
    A --> A6["MLP+C&S"]
    
    B --> B1["GNN"]
    B --> B2["MLP"]
    B --> B3["Matrix Factorization"]
    
    C --> C1["GIN/GIN-virtual"]
    C --> C2["GCN/GCN-virtual"]
    C --> C3["MLP+Fingerprint"]
    
    D --> D1["MAG240M"]
    D --> D2["PCQM4M/v2"]
    D --> D3["WikiKG90M/v2"]
    
    D1 --> D1_1["GNN (GraphSAGE/GAT)"]
    D1 --> D1_2["RGNN (Relational GNN)"]
    D1 --> D1_3["SGC"]
    D1 --> D1_4["SIGN"]
    D1 --> D1_5["MLP+C&S"]
    
    D2 --> D2_1["GIN/GIN-virtual"]
    D2 --> D2_2["GCN/GCN-virtual"]
    D2 --> D2_3["MLP+Fingerprint"]
    
    D3 --> D3_1["TransE"]
    D3 --> D3_2["ComplEx"]
```

Sources: [examples/lsc/mag240m/README.md](), [examples/lsc/pcqm4m/README.md](), [examples/lsc/pcqm4m-v2/README.md](), [examples/lsc/wikikg90m/README.md]()

## Node Property Prediction Models

Node property prediction models in OGB aim to predict properties of nodes in a graph. The following diagram illustrates the architecture of common node prediction models:

```mermaid
flowchart LR
    subgraph "Node Features"
        Features["Node Feature Matrix"]
    end
    
    subgraph "Graph Structure"
        AdjMatrix["Adjacency Matrix"]
    end
    
    subgraph "Model Architecture"
        subgraph "MLP"
            MLPLayers["Multiple Linear Layers\nwith Activation"]
        end
        
        subgraph "GNN"
            MessagePassing["Message Passing Layers\n(GraphSAGE/GAT)"]
            NeighborSampling["Neighbor Sampling"]
        end
        
        subgraph "SGC"
            Preprocessing["Feature Preprocessing\n(Precomputed Convolutions)"]
            SGCLayers["Linear Prediction Layer"]
        end
    end
    
    subgraph "Prediction"
        Output["Node Class Probabilities"]
    end
    
    Features --> MLPLayers
    Features --> MessagePassing
    Features --> Preprocessing
    
    AdjMatrix --> NeighborSampling
    AdjMatrix --> MessagePassing
    AdjMatrix --> Preprocessing
    
    NeighborSampling --> MessagePassing
    Preprocessing --> SGCLayers
    
    MLPLayers --> Output
    MessagePassing --> Output
    SGCLayers --> Output
```

Sources: [examples/lsc/mag240m/gnn.py](), [examples/lsc/mag240m/sgc.py](), [examples/lsc/mag240m/preprocess_sgc.py]()

### GNN (GraphSAGE/GAT)

The OGB repository provides implementations of GraphSAGE and Graph Attention Networks (GAT) for node property prediction.

Key implementation details:
- Uses neighbor sampling to efficiently handle large graphs
- Implements message passing to aggregate information from neighboring nodes
- Employs PyTorch Lightning for training management

Example GNN class for node prediction:

```python
class GNN(LightningModule):
    def __init__(self, model, in_channels, out_channels, hidden_channels, num_layers, heads=4, dropout=0.5):
        # Initialize model parameters
        # Choose between GraphSAGE and GAT architectures
        if model == 'graphsage':
            self.convs.append(SAGEConv(in_channels, hidden_channels))
        elif model == 'gat':
            self.convs.append(GATConv(in_channels, hidden_channels // heads, heads))
            
        # Forward pass implementation for message passing
        # Training, validation, and test steps
```

Sources: [examples/lsc/mag240m/gnn.py:134-213]()

### Simplified Graph Convolutional Networks (SGC)

SGC simplifies traditional GCNs by precomputing graph convolutions to enhance efficiency.

Key implementation details:
- Feature preprocessing step that performs fixed-order graph convolutions
- Simple MLP for final prediction

Sources: [examples/lsc/mag240m/sgc.py](), [examples/lsc/mag240m/preprocess_sgc.py]()

## Graph Property Prediction Models

Graph property prediction models aim to predict properties of entire graphs, such as molecular properties.

```mermaid
flowchart TD
    Input["Input Graph"]
    Features["Node Features"]
    Structure["Edge Structure"]
    
    subgraph "Model Architecture"
        subgraph "GNN variants"
            GIN["GIN/GIN-virtual\n(Graph Isomorphism Network)"]
            GCN["GCN/GCN-virtual\n(Graph Convolutional Network)"]
        end
        
        subgraph "Alternative Approach"
            MLPFP["MLP + Morgan Fingerprint"]
        end
        
        Readout["Graph-level Readout\n(Sum/Mean/Max Pooling)"]
        Prediction["Prediction Layer"]
    end
    
    Output["Graph Property Prediction"]
    
    Input --> Features
    Input --> Structure
    
    Features --> GIN
    Features --> GCN
    Features --> MLPFP
    
    Structure --> GIN
    Structure --> GCN
    
    GIN --> Readout
    GCN --> Readout
    MLPFP --> Prediction
    
    Readout --> Prediction
    Prediction --> Output
```

Sources: [examples/lsc/pcqm4m/README.md](), [examples/lsc/pcqm4m-v2/README.md]()

### GIN and GCN Models

OGB provides both GIN (Graph Isomorphism Network) and GCN (Graph Convolutional Network) implementations, with variants that include virtual nodes for enhanced graph-level information sharing.

Key implementation details:
- Virtual node variants include an additional node connected to all graph nodes
- Models can be applied to molecular graphs for property prediction

### MLP + Fingerprint

A simpler approach that uses Morgan fingerprints (a molecular feature extraction method) with MLPs.

Sources: [examples/lsc/pcqm4m/README.md](), [examples/lsc/pcqm4m-v2/README.md]()

## Link Property Prediction Models

Link property prediction models aim to predict properties of edges or links between nodes in a graph.

```mermaid
flowchart TD
    subgraph "Input"
        HeadNode["Head Node Features"]
        TailNode["Tail Node Features"]
        Relation["Relation Type"]
    end
    
    subgraph "Model Architecture"
        subgraph "Knowledge Graph Models"
            TransE["TransE\n(Translation-based Embedding)"]
            ComplEx["ComplEx\n(Complex Embedding)"]
        end
        
        subgraph "General Link Models"
            GNN_LP["GNN for Node Embedding"]
            MF["Matrix Factorization"]
            MLP_LP["MLP on Node Feature Pairs"]
        end
        
        Scoring["Scoring Function"]
    end
    
    Output["Link Property Prediction"]
    
    HeadNode --> TransE
    HeadNode --> ComplEx
    HeadNode --> GNN_LP
    HeadNode --> MLP_LP
    
    TailNode --> TransE
    TailNode --> ComplEx
    TailNode --> GNN_LP
    TailNode --> MLP_LP
    
    Relation --> TransE
    Relation --> ComplEx
    
    TransE --> Scoring
    ComplEx --> Scoring
    GNN_LP --> Scoring
    MLP_LP --> Scoring
    MF --> Scoring
    
    Scoring --> Output
```

Sources: [examples/lsc/wikikg90m/README.md]()

### Knowledge Graph Models

For knowledge graph completion tasks, OGB provides implementations of:

1. **TransE**: Translational distance model that represents relations as translations in embedding space
2. **ComplEx**: Complex embedding model that uses complex-valued embeddings to model asymmetric relations

Each model can use different encoder strategies:
- **Shallow**: Directly learns embeddings from scratch
- **RoBERTa**: Uses pre-trained RoBERTa embeddings
- **Concat**: Combines both shallow and RoBERTa embeddings

Sources: [examples/lsc/wikikg90m/README.md]()

## Large Scale Challenge Models

The OGB repository provides specialized implementations for large-scale challenge datasets.

### MAG240M Models

MAG240M (Microsoft Academic Graph with 240 million nodes) is a large-scale heterogeneous academic graph. The following diagram shows the major model architectures implemented for this dataset:

```mermaid
flowchart TD
    Input["MAG240M Dataset\n(Papers, Authors, Institutions)"]
    
    subgraph "Homogeneous Models"
        GNN["GNN\n(GraphSAGE/GAT)"]
        SGC["SGC\n(Simplified Graph Conv.)"]
        SIGN["SIGN\n(Scalable Inception GNN)"]
        MLP["MLP\n(Graph-Agnostic)"]
        LP["Label Propagation"]
        CS["MLP+C&S\n(Correct & Smooth)"]
    end
    
    subgraph "Heterogeneous Models"
        RGNN["RGNN\n(Relational GNN)"]
    end
    
    subgraph "Sampling Strategy"
        NeighborSample["Neighbor Sampling"]
    end
    
    Output["Paper Class Prediction"]
    
    Input --> GNN
    Input --> SGC
    Input --> SIGN
    Input --> MLP
    Input --> LP
    Input --> CS
    Input --> RGNN
    
    GNN --> NeighborSample
    RGNN --> NeighborSample
    
    GNN --> Output
    SGC --> Output
    SIGN --> Output
    MLP --> Output
    LP --> Output
    CS --> Output
    RGNN --> Output
```

Sources: [examples/lsc/mag240m/README.md](), [examples/lsc/mag240m/gnn.py](), [examples/lsc/mag240m/rgnn.py]()

#### RGNN (Relational GNN)

The RGNN model is specifically designed to handle heterogeneous graphs by processing different relation types separately.

Key implementation details:
- Processes each relation type with a dedicated GNN layer
- Supports both relational GraphSAGE and relational GAT variants
- Uses neighbor sampling for scalability to large graphs

Example RGNN implementation:

```python
class RGNN(LightningModule):
    def __init__(self, model, in_channels, out_channels, hidden_channels, num_relations, num_layers, heads=4, dropout=0.5):
        # Initialize model parameters
        # Choose between relational GraphSAGE and relational GAT
        if model == 'rgraphsage':
            self.convs.append(
                ModuleList([
                    SAGEConv(in_channels, hidden_channels, root_weight=False)
                    for _ in range(num_relations)
                ]))
        elif model == 'rgat':
            self.convs.append(
                ModuleList([
                    GATConv(in_channels, hidden_channels // heads, heads, add_self_loops=False)
                    for _ in range(num_relations)
                ]))
                
        # Forward pass implementation for relation-specific message passing
```

Sources: [examples/lsc/mag240m/rgnn.py:286-390]()

### PCQM4M/v2 Models

PCQM4M is a quantum chemistry dataset for molecular property prediction. The models include:

1. **GIN/GIN-virtual**: Graph Isomorphism Networks for molecular graph processing
2. **GCN/GCN-virtual**: Graph Convolutional Networks for molecular graph processing
3. **MLP+Fingerprint**: Using Morgan fingerprints with MLPs for molecular property prediction

Sources: [examples/lsc/pcqm4m/README.md](), [examples/lsc/pcqm4m-v2/README.md]()

### WikiKG90M/v2 Models

WikiKG90M is a knowledge graph completion dataset. The models include:

1. **TransE**: With different encoder strategies (Shallow, RoBERTa, Concat)
2. **ComplEx**: With different encoder strategies (Shallow, RoBERTa, Concat)

Sources: [examples/lsc/wikikg90m/README.md](), [examples/lsc/wikikg90m-v2/README.md]()

## Performance Benchmarks

The following tables summarize the performance of baseline models on OGB large-scale challenge datasets:

### MAG240M Performance

| Model | Valid Accuracy (%) | Test Accuracy (%)* | #Parameters | Hardware |
|:------|:-------------------|:-------------------|:------------|:---------|
| MLP | 52.67 | 52.73 | 0.5M | GeForce RTX 2080 Ti (11GB GPU) |
| Label Propagation | 58.44 | 56.29 | 0 | --- |
| SGC | 65.82 | 65.29 | 0.7M | GeForce RTX 2080 Ti (11GB GPU) |
| SIGN | 66.64 | 66.09 | 3.8M | GeForce RTX 2080 Ti (11GB GPU) |
| MLP+C&S | 66.98 | 66.18 | 0.5M | GeForce RTX 2080 Ti (11GB GPU) |
| GraphSAGE | 66.79 | 66.28 | 4.9M | GeForce RTX 2080 Ti (11GB GPU) |
| GAT | 67.15 | 66.80 | 4.9M | GeForce RTX 2080 Ti (11GB GPU) |
| R-GraphSAGE | 69.86 | 68.94 | 12.2M | GeForce RTX 2080 Ti (11GB GPU) |
| R-GAT | 70.02 | 69.42 | 12.3M | GeForce RTX 2080 Ti (11GB GPU) |

Sources: [examples/lsc/mag240m/README.md]()

### PCQM4Mv2 Performance

| Model | Valid MAE | Test-dev MAE* | #Parameters | Hardware |
|:------|:----------|:--------------|:------------|:---------|
| GIN | 0.1195 | 0.1218 | 3.8M | GeForce RTX 2080 (11GB GPU) |
| GIN-virtual | 0.1083 | 0.1084 | 6.7M | GeForce RTX 2080 (11GB GPU) |
| GCN | 0.1379 | 0.1398 | 2.0M | GeForce RTX 2080 (11GB GPU) |
| GCN-virtual | 0.1153 | 0.1152 | 4.9M | GeForce RTX 2080 (11GB GPU) |
| MLP+Fingerprint | 0.1753 | 0.1760 | 16.1M | GeForce RTX 2080 (11GB GPU) |

Sources: [examples/lsc/pcqm4m-v2/README.md]()

### WikiKG90M Performance

| Model | Valid MRR | Test MRR* | #Parameters | Hardware |
|:------|:----------|:----------|:------------|:---------|
| TransE-Shallow | 0.7559 | 0.7412 | 17.4B | Tesla P100 (16GB GPU) |
| ComplEx-Shallow | 0.6142 | 0.5883 | 17.4B | Tesla P100 (16GB GPU) |
| TransE-RoBERTa | 0.6039 | 0.6288 | 0.3M | Tesla P100 (16GB GPU) |
| ComplEx-RoBERTa | 0.7052 | 0.7186 | 0.3M | Tesla P100 (16GB GPU) |
| TransE-Concat | 0.8494 | 0.8548 | 17.4B | Tesla P100 (16GB GPU) |
| ComplEx-Concat | 0.8425 | 0.8637 | 17.4B | Tesla P100 (16GB GPU) |

Sources: [examples/lsc/wikikg90m/README.md]()

\* Test metrics are evaluated on the hidden test sets.

## Usage Examples

To use the example models, you typically need to:

1. Install the required dependencies
2. Download the respective dataset through OGB
3. Run the training script with appropriate parameters

For example, to train a GNN model on the MAG240M dataset:

```bash
python gnn.py --device=0 --model=gat
```

And to evaluate the model on the test set:

```bash
python gnn.py --device=0 --model=gat --evaluate
```

Each model directory contains a README file with specific instructions for training and evaluation.

Sources: [examples/lsc/mag240m/README.md](), [examples/lsc/pcqm4m/README.md](), [examples/lsc/wikikg90m/README.md]()

---

# Page: Link Prediction Models

# Link Prediction Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/linkproppred/collab/README.md](examples/linkproppred/collab/README.md)
- [examples/linkproppred/collab/gnn.py](examples/linkproppred/collab/gnn.py)
- [examples/linkproppred/collab/logger.py](examples/linkproppred/collab/logger.py)
- [examples/linkproppred/collab/mf.py](examples/linkproppred/collab/mf.py)
- [examples/linkproppred/collab/mlp.py](examples/linkproppred/collab/mlp.py)
- [examples/linkproppred/ppa/README.md](examples/linkproppred/ppa/README.md)
- [examples/linkproppred/ppa/gnn.py](examples/linkproppred/ppa/gnn.py)
- [examples/linkproppred/ppa/logger.py](examples/linkproppred/ppa/logger.py)
- [examples/linkproppred/ppa/mf.py](examples/linkproppred/ppa/mf.py)
- [examples/linkproppred/ppa/mlp.py](examples/linkproppred/ppa/mlp.py)
- [examples/linkproppred/vessel/README.md](examples/linkproppred/vessel/README.md)
- [examples/linkproppred/vessel/gnn.py](examples/linkproppred/vessel/gnn.py)
- [examples/linkproppred/vessel/gnn_config.yaml](examples/linkproppred/vessel/gnn_config.yaml)
- [examples/linkproppred/vessel/mf.py](examples/linkproppred/vessel/mf.py)
- [examples/linkproppred/vessel/mf_config.yaml](examples/linkproppred/vessel/mf_config.yaml)
- [examples/linkproppred/vessel/mlp.py](examples/linkproppred/vessel/mlp.py)
- [examples/linkproppred/vessel/mlp_config.yaml](examples/linkproppred/vessel/mlp_config.yaml)
- [examples/linkproppred/vessel/node2vec_config.yaml](examples/linkproppred/vessel/node2vec_config.yaml)

</details>



## Purpose and Scope

This document describes the link prediction models provided in the Open Graph Benchmark (OGB) framework. It covers the implementation details, architecture, and usage of three primary model types for link prediction tasks: Graph Neural Networks (GNNs), Multi-Layer Perceptrons (MLPs), and Matrix Factorization (MF). For information about evaluating these models, see the Link Property Prediction Evaluation section [Link Property Prediction Evaluation](#4.1).

## Overview of Link Prediction in OGB

Link prediction is a fundamental task in graph machine learning that aims to predict whether a link (edge) exists between two nodes in a graph. In the OGB framework, this is formalized as predicting missing edges in a graph based on observed edges and node features.

```mermaid
flowchart TD
    A["Input Graph with <br> Missing Edges"] --> B["Link Prediction <br> Model"]
    B --> C["Edge Probability <br> Predictions"]
    D["Node Features"] --> B
    E["Graph Structure"] --> B
    F["Training Edges"] --> B
    C --> G["Predicted Links"]
    
    subgraph "Model Types"
        H["Graph Neural Networks <br> (GNN)"]
        I["Multi-Layer Perceptron <br> (MLP)"]
        J["Matrix Factorization <br> (MF)"]
    end
    
    B -.-> H
    B -.-> I
    B -.-> J
```

Sources: [examples/linkproppred/vessel/README.md:14-16](), [examples/linkproppred/collab/README.md:5-7](), [examples/linkproppred/ppa/README.md:5-7]()

## Common Link Prediction Architecture

All link prediction models in OGB share a similar high-level architecture consisting of:

1. An encoder that produces node embeddings
2. A decoder (LinkPredictor) that predicts edge probabilities based on pairs of node embeddings

```mermaid
flowchart LR
    subgraph "Link Prediction Pipeline"
        direction LR
        A["Input Graph"] --> B["Encoder"]
        B --> C["Node Embeddings"]
        C --> D["Link Predictor"]
        D --> E["Edge Predictions"]
    end
    
    subgraph "Encoder Types"
        F["GNN Encoder <br> (GCN, GraphSAGE)"]
        G["Node Feature <br> Encoder (MLP)"]
        H["Embedding <br> Lookup (MF)"]
    end
    
    B -.-> F
    B -.-> G
    B -.-> H
```

Sources: [examples/linkproppred/collab/gnn.py:16-67](), [examples/linkproppred/vessel/gnn.py:14-66](), [examples/linkproppred/vessel/mf.py:11-40]()

## Link Predictor Implementation

The `LinkPredictor` class is a core component used across all link prediction model types. It takes pair-wise node embeddings and outputs a probability of link existence between the nodes.

```mermaid
classDiagram
    class LinkPredictor {
        +lins: ModuleList
        +dropout: float
        +reset_parameters()
        +forward(x_i, x_j)
    }
    
    note for LinkPredictor "Common implementation across\nall link prediction models"
```

The implementation of `LinkPredictor` includes:
- Multiple linear layers with ReLU activations
- Element-wise multiplication of node embeddings as the initial interaction mechanism
- Sigmoid activation in the final layer to output probabilities

Sources: [examples/linkproppred/collab/gnn.py:69-93](), [examples/linkproppred/vessel/mlp.py:12-36](), [examples/linkproppred/vessel/mf.py:11-40]()

## Model Types

### 1. Graph Neural Network (GNN) Models

GNN-based link prediction models use the graph structure to learn node representations that capture both local and global graph properties.

```mermaid
flowchart TD
    A["Input Graph"] --> B["GNN Encoder <br> (GCN/GraphSAGE)"]
    B --> C["Node Embeddings"]
    
    D["Source Node"] --> E["Extract Embedding"]
    F["Target Node"] --> G["Extract Embedding"]
    C --> E
    C --> G
    
    E --> H["Element-wise <br> Multiplication"]
    G --> H
    
    H --> I["Link Predictor <br> MLP"]
    I --> J["Edge Probability"]
    
    subgraph "GNN Models"
        K["GCN"]
        L["GraphSAGE"]
    end
    
    B -.-> K
    B -.-> L
```

OGB provides two GNN implementations for link prediction:

#### GCN (Graph Convolutional Network)
```python
class GCN(torch.nn.Module):
    # Convolutional layers for message passing
    # Normalization and aggregation of node features
    # Returns node embeddings
```

#### GraphSAGE
```python
class SAGE(torch.nn.Module):
    # Learns node embeddings through neighbor sampling and aggregation
    # More efficient for large graphs
    # Returns node embeddings
```

Sources: [examples/linkproppred/collab/gnn.py:16-67](), [examples/linkproppred/vessel/gnn.py:14-66]()

### 2. Multi-Layer Perceptron (MLP) Models

MLP-based link prediction uses node features directly without leveraging the graph structure during the encoding phase.

```mermaid
flowchart TD
    A["Node Features"] --> B["Node <br> Embeddings"]
    
    C["Source Node <br> Features"] --> D["Extract <br> Embedding"]
    E["Target Node <br> Features"] --> F["Extract <br> Embedding"]
    
    D --> G["Element-wise <br> Multiplication"]
    F --> G
    
    G --> H["Link Predictor <br> MLP"]
    H --> I["Edge Probability"]
    
    subgraph "Feature Types"
        J["Raw Node <br> Features"]
        K["Node2Vec <br> Embeddings"]
    end
    
    A -.-> J
    A -.-> K
```

MLP models in OGB often use pre-computed node features, such as Node2Vec embeddings, as input. The node features are directly passed to the `LinkPredictor` without any graph-based encoding.

Sources: [examples/linkproppred/vessel/mlp.py:12-36](), [examples/linkproppred/collab/mlp.py:12-36](), [examples/linkproppred/ppa/mlp.py:12-36]()

### 3. Matrix Factorization (MF) Models

Matrix factorization models learn node embeddings directly through an embedding layer, without using node features or graph structure in the encoding phase.

```mermaid
flowchart TD
    A["Embedding <br> Layer"] --> B["Node <br> Embeddings"]
    
    C["Source Node <br> ID"] --> D["Extract <br> Embedding"]
    E["Target Node <br> ID"] --> F["Extract <br> Embedding"]
    B --> D
    B --> F
    
    D --> G["Element-wise <br> Multiplication"]
    F --> G
    
    G --> H["Link Predictor <br> MLP"]
    H --> I["Edge Probability"]
```

Matrix factorization in OGB uses a trainable embedding layer to directly learn node representations:

```python
emb = torch.nn.Embedding(data.num_nodes, hidden_channels).to(device)
```

The embedding weights are optimized to predict links, essentially factorizing the adjacency matrix of the graph.

Sources: [examples/linkproppred/vessel/mf.py:11-40](), [examples/linkproppred/collab/mf.py:12-36](), [examples/linkproppred/ppa/mf.py:12-41]()

## Training Pipeline

The training pipeline for all link prediction models follows a similar structure:

```mermaid
flowchart TD
    A["Dataset Loading"] --> B["Model Initialization"]
    B --> C["Training Loop"]
    C --> D["Evaluation"]
    
    subgraph "Training Loop"
        E["Sample Positive <br> and Negative Edges"]
        F["Forward Pass"]
        G["Loss Calculation"]
        H["Backward Pass"]
        I["Parameter Update"]
        
        E --> F --> G --> H --> I
        I -.-> E
    end
    
    subgraph "Loss Calculation"
        J["Positive Edge <br> BCE Loss"]
        K["Negative Edge <br> BCE Loss"]
        L["Total Loss = <br> Pos Loss + Neg Loss"]
        
        J --> L
        K --> L
    end
```

The training procedure includes:

1. Loading the dataset and splitting edges into train/validation/test sets
2. Initializing the model (GNN, MLP, or MF)
3. For each epoch:
   - Sample positive and negative edges
   - Calculate embeddings for nodes
   - Predict edge probabilities
   - Calculate loss using binary cross-entropy
   - Update model parameters

Sources: [examples/linkproppred/collab/gnn.py:96-132](), [examples/linkproppred/vessel/mlp.py:39-70](), [examples/linkproppred/vessel/mf.py:43-73]()

## Evaluation Process

Link prediction models are evaluated using metrics specific to the dataset. The evaluation process follows these steps:

```mermaid
flowchart TD
    A["Trained Model"] --> B["Generate <br> Node Embeddings"]
    B --> C["Predict Probabilities <br> for Test Edges"]
    C --> D["Evaluate Using <br> Dataset-Specific Metrics"]
    
    subgraph "Common Metrics"
        E["Hits@K"]
        F["ROC-AUC"]
        G["Mean Reciprocal <br> Rank (MRR)"]
    end
    
    D -.-> E
    D -.-> F
    D -.-> G
```

The evaluation function applies the model to validation and test edges and computes metrics using the OGB evaluator:

```python
@torch.no_grad()
def test(model, predictor, data, split_edge, evaluator, batch_size):
    # Compute embeddings
    # Predict scores for positive and negative edges
    # Calculate metrics using evaluator
    # Return performance metrics
```

Sources: [examples/linkproppred/collab/gnn.py:135-198](), [examples/linkproppred/vessel/mlp.py:73-135](), [examples/linkproppred/vessel/mf.py:76-138]()

## Model Configurations and Hyperparameters

OGB provides configuration files and command-line arguments to customize the link prediction models. Common hyperparameters include:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `num_layers` | Number of layers in GNN or LinkPredictor | 1-4 |
| `hidden_channels` | Dimension of hidden layers | 32-256 |
| `dropout` | Dropout rate | 0-0.5 |
| `lr` | Learning rate | 1e-4 to 1e-2 |
| `batch_size` | Batch size for training | 512-65536 |
| `use_sage` | Whether to use GraphSAGE instead of GCN | Boolean flag |
| `use_node_embedding` | Whether to use pre-computed Node2Vec embeddings | Boolean flag |

Sources: [examples/linkproppred/vessel/gnn_config.yaml](), [examples/linkproppred/vessel/mlp_config.yaml](), [examples/linkproppred/vessel/mf_config.yaml]()

## Performance Comparison

Performance varies by dataset and model type. Here's an example of model performance on the OGBL-VESSEL dataset:

| Model | Accuracy (%) | Parameters | Hardware |
|-------|-------------|------------|----------|
| MF | 49.97 ± 0.05 | 8,641 | RTX 8000 Ti |
| MLP | 47.94 ± 1.33 | 1,037,577 | RTX 8000 Ti |
| GCN | 43.53 ± 9.61 | 396,289 | RTX 8000 Ti |
| GraphSAGE | 49.89 ± 6.78 | 396,289 | RTX 8000 Ti |
| GCN + Node2Vec | 49.54 ± 0.57 | 226,744,513 | RTX 8000 Ti |
| GraphSAGE + Node2Vec | 47.35 ± 1.36 | 226,892,737 | RTX 8000 Ti |

For different datasets, the relative performance of models may vary. Users are encouraged to experiment with different models and hyperparameters for their specific datasets.

Sources: [examples/linkproppred/vessel/README.md:43-50]()

## Usage Examples

To run a link prediction model with default configuration:

```bash
python gnn.py
```

With custom configuration:

```bash
python gnn.py --hidden_channels=128 --use_sage
```

To use Node2Vec embeddings with GNN:

```bash
python gnn.py --use_node_embedding
```

Sources: [examples/linkproppred/vessel/README.md:24-33](), [examples/linkproppred/collab/README.md:12-16](), [examples/linkproppred/ppa/README.md:12-16]()

---

# Page: Graph Property Prediction Models

# Graph Property Prediction Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/graphproppred/mol/README.md](examples/graphproppred/mol/README.md)
- [examples/graphproppred/mol/main_pyg.py](examples/graphproppred/mol/main_pyg.py)
- [examples/graphproppred/ppa/main_pyg.py](examples/graphproppred/ppa/main_pyg.py)

</details>



This page documents the Graph Property Prediction Models provided in the Open Graph Benchmark (OGB) examples. These models are designed to predict properties of entire graphs, such as molecular properties or protein-protein associations. For information about link prediction models, see [Link Prediction Models](#5.1), and for node property prediction, see [Node Property Prediction Models](#5.3).

## Overview

OGB provides baseline implementations for graph property prediction tasks using Graph Neural Networks (GNNs). These implementations support both molecular graph prediction tasks (`ogbg-mol*` datasets) and protein-protein association prediction (`ogbg-ppa` dataset).

```mermaid
flowchart TB
    subgraph "GraphPropPredModels"
        GNNArchitectures["GNN Architectures"]
        TrainingPipeline["Training Pipeline"]
        EvaluationMetrics["Evaluation Metrics"]
    end
    
    subgraph "Datasets"
        MoleculeDatasets["Molecule Datasets\nogbg-mol*"]
        PPADataset["Protein-Protein Association\nogbg-ppa"]
    end
    
    subgraph "GNN Variants"
        GIN["GIN"]
        GIN_V["GIN-Virtual"]
        GCN["GCN"]
        GCN_V["GCN-Virtual"]
    end
    
    GraphPropPredModels --> GNN Variants
    MoleculeDatasets --> TrainingPipeline
    PPADataset --> TrainingPipeline
    TrainingPipeline --> EvaluationMetrics
```

Sources: [examples/graphproppred/mol/main_pyg.py](), [examples/graphproppred/ppa/main_pyg.py]()

## Model Architectures

OGB provides four main GNN architectures for graph property prediction:

| Architecture | Description | Virtual Node |
|--------------|-------------|--------------|
| GIN | Graph Isomorphism Network | No |
| GIN-virtual | GIN with virtual nodes | Yes |
| GCN | Graph Convolutional Network | No |
| GCN-virtual | GCN with virtual nodes | Yes |

Virtual nodes are additional nodes connected to all nodes in the original graph, which helps facilitate long-range interactions between distant nodes.

```mermaid
flowchart TB
    InputGraph["Input Graph"] --> ModelVariant["Model Variant"]
    
    ModelVariant --> GIN["GIN\ngnn_type='gin'\nvirtual_node=False"]
    ModelVariant --> GIN_V["GIN-Virtual\ngnn_type='gin'\nvirtual_node=True"]
    ModelVariant --> GCN["GCN\ngnn_type='gcn'\nvirtual_node=False"]
    ModelVariant --> GCN_V["GCN-Virtual\ngnn_type='gcn'\nvirtual_node=True"]
    
    GIN --> Prediction["Task Prediction"]
    GIN_V --> Prediction
    GCN --> Prediction
    GCN_V --> Prediction
    
    classDef standard fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class InputGraph,ModelVariant,GIN,GIN_V,GCN,GCN_V,Prediction standard;
```

Sources: [examples/graphproppred/mol/main_pyg.py:113-122](), [examples/graphproppred/ppa/main_pyg.py:104-113]()

## Implementation Details

### Model Initialization

The GNN models are initialized based on the selected architecture, with parameters including:

- `gnn_type`: Type of GNN ('gin' or 'gcn')
- `num_tasks` or `num_class`: Number of prediction targets (for molecule datasets) or classes (for PPA dataset)
- `num_layer`: Number of GNN message passing layers (default: 5)
- `emb_dim`: Dimensionality of hidden units (default: 300)
- `drop_ratio`: Dropout ratio (default: 0.5)
- `virtual_node`: Whether to use virtual nodes (Boolean)

```mermaid
classDiagram
    class GNN {
        +gnn_type: str
        +num_layer: int
        +emb_dim: int
        +drop_ratio: float
        +virtual_node: bool
        +num_tasks/num_class: int
        +forward(batch)
    }
    
    class GINLayer {
        +mlp
        +eps
        +forward(x, edge_index)
    }
    
    class GCNLayer {
        +mlp
        +forward(x, edge_index)
    }
    
    GNN --> GINLayer: uses if gnn_type="gin"
    GNN --> GCNLayer: uses if gnn_type="gcn"
```

Sources: [examples/graphproppred/mol/main_pyg.py:113-122](), [examples/graphproppred/ppa/main_pyg.py:104-113]()

## Training and Evaluation Pipeline

The training and evaluation pipeline consists of several key components:

### Training Function

The training function (`train`) processes batches of graphs, computes predictions, calculates loss based on the task type (classification or regression), and updates model parameters:

```mermaid
flowchart TB
    DataLoader["DataLoader"] --> BatchIter["Batch Iterator"]
    BatchIter --> DeviceTransfer["Move Batch to Device"]
    DeviceTransfer --> ModelForward["Model Forward Pass"]
    ModelForward --> LossCalculation["Loss Calculation"]
    LossCalculation --> Backprop["Backpropagation"]
    Backprop --> OptimizerStep["Optimizer Step"]
    
    subgraph LossTypes
        Classification["Classification\nBCEWithLogitsLoss/CrossEntropyLoss"]
        Regression["Regression\nMSELoss"]
    end
    
    LossCalculation --> LossTypes
```

Sources: [examples/graphproppred/mol/main_pyg.py:18-36](), [examples/graphproppred/ppa/main_pyg.py:17-32]()

### Evaluation Function

The evaluation function (`eval`) collects model predictions and ground truth labels, formats them according to the evaluator's requirements, and computes evaluation metrics:

```mermaid
flowchart TB
    DataLoader["DataLoader"] --> BatchIter["Batch Iterator"]
    BatchIter --> DeviceTransfer["Move Batch to Device"]
    DeviceTransfer --> ModelForward["Model Forward Pass (No Grad)"]
    ModelForward --> CollectPreds["Collect Predictions"]
    CollectPreds --> FormatInput["Format Input Dictionary"]
    FormatInput --> Evaluator["Evaluator.eval()"]
    Evaluator --> Metrics["Return Evaluation Metrics"]
```

Sources: [examples/graphproppred/mol/main_pyg.py:38-60](), [examples/graphproppred/ppa/main_pyg.py:34-56]()

### Training Loop

The main training loop runs for a specified number of epochs, performing training and evaluation in each epoch, and tracking the best performance:

```mermaid
flowchart TB
    InitModel["Initialize Model"] --> TrainLoop["Training Loop (Epochs)"]
    TrainLoop --> TrainFunc["Train Function"]
    TrainFunc --> EvalFunc["Evaluation Function"]
    EvalFunc --> TrackPerformance["Track Performance"]
    TrackPerformance --> NextEpoch["Next Epoch"]
    
    NextEpoch -->|If epochs remain| TrainFunc
    NextEpoch -->|All epochs complete| FindBestEpoch["Find Best Validation Epoch"]
    FindBestEpoch --> ReportResults["Report Results"]
    ReportResults --> SaveModel["Save Model (Optional)"]
```

Sources: [examples/graphproppred/mol/main_pyg.py:130-158](), [examples/graphproppred/ppa/main_pyg.py:121-145]()

## Usage Examples

### Molecule Property Prediction

For molecular graph property prediction tasks (e.g., `ogbg-molhiv`, `ogbg-molpcba`):

```bash
python main_pyg.py --dataset ogbg-molhiv --gnn gin-virtual --filename results.pt
```

Key parameters:
- `--dataset`: Choose from various molecular datasets (ogbg-mol*)
- `--gnn`: Model architecture (gin, gin-virtual, gcn, gcn-virtual)
- `--num_layer`: Number of GNN layers (default: 5)
- `--emb_dim`: Embedding dimension (default: 300)
- `--drop_ratio`: Dropout ratio (default: 0.5)
- `--batch_size`: Batch size (default: 32)
- `--epochs`: Number of training epochs (default: 100)

Sources: [examples/graphproppred/mol/main_pyg.py:63-89](), [examples/graphproppred/mol/README.md:7-11]()

### Protein-Protein Association Prediction

For protein-protein association (PPA) graph prediction tasks:

```bash
python main_pyg.py --dataset ogbg-ppa --gnn gin-virtual --filename results.pt
```

The parameters are similar to those for molecule property prediction.

Sources: [examples/graphproppred/ppa/main_pyg.py:63-88]()

## Supported Datasets

### Molecule Datasets

OGB provides multiple molecular datasets for different prediction tasks:

- **Binary Classification Datasets**: `ogbg-molhiv`, `ogbg-molpcba`, `ogbg-molbace`, `ogbg-molbbbp`, `ogbg-molclintox`, `ogbg-molmuv`, `ogbg-molsider`, `ogbg-moltox21`, `ogbg-moltoxcast`
- **Regression Datasets**: `ogbg-molesol`, `ogbg-molfreesolv`, `ogbg-mollipo`

### Protein-Protein Association Dataset

- `ogbg-ppa`: Multi-class classification dataset for protein-protein association prediction

Sources: [examples/graphproppred/mol/README.md:13-30]()

## Dataset Loading and Task Types

The models handle both classification and regression tasks automatically based on the dataset's task type:

```mermaid
flowchart TB
    Dataset["PygGraphPropPredDataset"] --> TaskType{{"dataset.task_type"}}
    TaskType -->|"classification"| ClassLoss["cls_criterion\nBCEWithLogitsLoss/CrossEntropyLoss"] 
    TaskType -->|"regression"| RegLoss["reg_criterion\nMSELoss"]
    ClassLoss --> TrainFunc["Training Function"]
    RegLoss --> TrainFunc
    
    Dataset --> EvalMetric["dataset.eval_metric"]
    EvalMetric --> TrackPerf["Track Performance"]
    TrackPerf --> BestModelSelection{{"Task Type?"}}
    BestModelSelection -->|"classification"| MaxVal["argmax(valid_curve)"]
    BestModelSelection -->|"regression"| MinVal["argmin(valid_curve)"]
```

Sources: [examples/graphproppred/mol/main_pyg.py:15-16](), [examples/graphproppred/mol/main_pyg.py:146-151]()

## Performance Tracking

The implementations track and save multiple performance metrics:

- Train performance at each epoch
- Validation performance at each epoch
- Test performance at each epoch
- Best training performance
- Best validation performance and corresponding test performance

The best epoch is determined based on the validation performance, with the selection criterion (maximum or minimum) depending on the task type (classification or regression).

Sources: [examples/graphproppred/mol/main_pyg.py:142-158](), [examples/graphproppred/ppa/main_pyg.py:133-145]()

---

# Page: Node Property Prediction Models

# Node Property Prediction Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/nodeproppred/arxiv/README.md](examples/nodeproppred/arxiv/README.md)
- [examples/nodeproppred/arxiv/gnn.py](examples/nodeproppred/arxiv/gnn.py)
- [examples/nodeproppred/mag/README.md](examples/nodeproppred/mag/README.md)
- [examples/nodeproppred/papers100M/README.md](examples/nodeproppred/papers100M/README.md)
- [examples/nodeproppred/products/README.md](examples/nodeproppred/products/README.md)
- [examples/nodeproppred/products/cluster_gcn.py](examples/nodeproppred/products/cluster_gcn.py)
- [examples/nodeproppred/products/gnn.py](examples/nodeproppred/products/gnn.py)
- [examples/nodeproppred/products/mlp.py](examples/nodeproppred/products/mlp.py)
- [examples/nodeproppred/proteins/README.md](examples/nodeproppred/proteins/README.md)
- [examples/nodeproppred/proteins/gnn.py](examples/nodeproppred/proteins/gnn.py)

</details>



## Overview

This document describes the node property prediction models implemented in the Open Graph Benchmark (OGB) codebase. These models are used to predict properties of nodes within a graph, such as classifying papers into subject categories or predicting protein functions. The example implementations serve as reference code and baselines for node property prediction tasks.

For information about link prediction models, see [Link Prediction Models](#5.1), and for graph property prediction models, see [Graph Property Prediction Models](#5.2).

Sources: `examples/nodeproppred/products/README.md`, `examples/nodeproppred/arxiv/README.md`, `examples/nodeproppred/proteins/README.md`

## Model Architectures

The OGB codebase provides several model architectures for node property prediction tasks, ranging from simple Multi-Layer Perceptrons (MLPs) to advanced Graph Neural Network (GNN) architectures.

```mermaid
graph TD
    A["NodePropPredModels"] --> B["Simple Models"]
    A --> C["Graph Neural Networks"]
    A --> D["Mini-batch Training Models"]
    
    B --> B1["MLP"]
    B --> B2["Label Propagation"]
    
    C --> C1["GCN"]
    C --> C2["GraphSAGE"]
    C --> C3["GAT"]
    
    D --> D1["Cluster-GCN"]
    D --> D2["NeighborSampler"]
    D --> D3["GraphSAINT"]
    D --> D4["SIGN"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: `examples/nodeproppred/products/README.md`, `examples/nodeproppred/arxiv/README.md`, `examples/nodeproppred/proteins/README.md`, `examples/nodeproppred/papers100M/README.md`

### MLP (Multi-Layer Perceptron)

The MLP model is a simple feedforward neural network that operates only on node features without considering the graph structure. It serves as a baseline to evaluate the benefit of incorporating graph information.

```mermaid
graph LR
    X["Node Features"] --> |"Linear + ReLU + Dropout"| H1["Hidden Layer 1"]
    H1 --> |"Linear + ReLU + Dropout"| H2["Hidden Layer 2"]
    H2 --> |"Linear + LogSoftmax"| Y["Predictions"]
```

The MLP implementation consists of:
- Multiple linear layers with ReLU activation and dropout
- A final linear layer followed by log-softmax for classification tasks

Code snippet:
```python
class MLP(torch.nn.Module):
    def __init__(self, in_channels, hidden_channels, out_channels, num_layers, dropout):
        # Initialize linear layers
        # Apply dropout regularization
    
    def forward(self, x):
        # Apply linear transformations with ReLU activations and dropout
        # Final prediction with log-softmax
```

Sources: `examples/nodeproppred/products/mlp.py:11-34`

### Graph Neural Networks (GNNs)

GNNs leverage the graph structure by aggregating information from neighboring nodes. The OGB codebase implements several GNN variants.

#### GCN (Graph Convolutional Network)

The GCN model performs message passing through graph convolutions.

```mermaid
graph TD
    N1["Node"] --> |"Aggregate messages"| F1["Features"]
    N2["Neighbor 1"] --> |"Message"| N1
    N3["Neighbor 2"] --> |"Message"| N1
    F1 --> |"GCN Layer + ReLU + Dropout"| H1["Hidden Features"]
    H1 --> |"GCN Layer + LogSoftmax"| O["Output Predictions"]
```

Key components of the GCN implementation:
- GCN convolution layers (`GCNConv`)
- ReLU activation and dropout between layers
- Normalization of adjacency matrix

Sources: `examples/nodeproppred/arxiv/gnn.py:14-44`, `examples/nodeproppred/products/gnn.py:14-40`

#### GraphSAGE

GraphSAGE is an inductive framework that samples and aggregates features from a node's local neighborhood.

```mermaid
graph LR
    A["Node Features"] --> C["SAGE Conv 1"]
    B["Adjacency Matrix"] --> C
    C --> |"ReLU + Dropout"| D["Hidden Features"]
    D --> E["SAGE Conv 2"]
    B --> E
    E --> |"LogSoftmax"| F["Output Predictions"]
```

The GraphSAGE implementation consists of:
- SAGE convolution layers (`SAGEConv`)
- ReLU activation and dropout between layers

Sources: `examples/nodeproppred/arxiv/gnn.py:47-76`, `examples/nodeproppred/products/gnn.py:43-66`

## Mini-batch Training Models

For large graphs, full-batch training may be memory-inefficient. OGB provides several methods for mini-batch training.

### Cluster-GCN

Cluster-GCN partitions the graph into smaller clusters and performs mini-batch training on these clusters.

```mermaid
flowchart TD
    A["Graph"] --> B["Cluster Data"]
    B --> C["Cluster 1"]
    B --> D["Cluster 2"]
    B --> E["Cluster N"]
    C --> F["Mini-batch Training"]
    D --> F
    E --> F
    F --> G["Update Model"]
    G -->|"Next Batch"| F
```

The implementation includes:
- Graph partitioning using `ClusterData`
- Mini-batch loading with `ClusterLoader`
- SAGE convolution for message passing

Sources: `examples/nodeproppred/products/cluster_gcn.py:15-62`, `examples/nodeproppred/products/README.md:7`

### GraphSAINT

GraphSAINT uses importance sampling to create mini-batches of subgraphs for training.

```mermaid
flowchart TD
    A["Graph"] --> B["Random Walk Sampling"]
    A --> C["Node Sampling"]
    A --> D["Edge Sampling"]
    B --> E["Subgraph"]
    C --> E
    D --> E
    E --> F["Mini-batch Training"]
    F --> G["Update Model"]
    G -->|"Next Batch"| B
```

Sources: `examples/nodeproppred/products/README.md:9`

### NeighborSampler

NeighborSampler performs node-wise neighbor sampling for mini-batch training.

```mermaid
flowchart LR
    A["Target Nodes"] --> B["Sample Neighbors"]
    B --> C["Construct Computation Graph"]
    C --> D["Forward Pass"]
    D --> E["Backward Pass"]
    E --> F["Update Model"]
    F -->|"Next Batch"| A
```

Sources: `examples/nodeproppred/products/README.md:8`

### SIGN (Scalable Inception Graph Neural Networks)

SIGN precomputes GNN representations and uses them for efficient training.

```mermaid
flowchart LR
    A["Graph"] --> B["Precompute GNN Representations"]
    B --> C["Store Representations"]
    C --> D["MLP Training"]
    D --> E["Prediction"]
```

Sources: `examples/nodeproppred/products/README.md:10`

## Training and Evaluation Process

The training and evaluation process follows a standard pattern across all node property prediction models:

```mermaid
sequenceDiagram
    participant D as Dataset
    participant M as Model
    participant T as Trainer
    participant E as Evaluator
    
    D->>D: Load Dataset
    D->>D: Split Data (Train/Val/Test)
    M->>M: Initialize Model
    loop Training Epochs
        T->>M: Forward Pass
        M->>T: Predictions
        T->>T: Calculate Loss
        T->>M: Backward Pass
        T->>M: Update Parameters
        M->>E: Prediction on Validation Set
        E->>T: Validation Metrics
    end
    M->>E: Prediction on Test Set
    E->>T: Final Test Metrics
```

Sources: `examples/nodeproppred/products/gnn.py:69-101`, `examples/nodeproppred/arxiv/gnn.py:79-110`, `examples/nodeproppred/products/cluster_gcn.py:64-112`

## Dataset-Specific Models

The OGB codebase includes implementations tailored for specific datasets:

| Dataset | Models | Description |
|---------|--------|-------------|
| ogbn-products | MLP, GNN, Cluster-GCN, NeighborSampler, GraphSAINT, SIGN | Product classification in Amazon product co-purchasing network |
| ogbn-proteins | MLP, GNN | Protein function prediction |
| ogbn-arxiv | MLP, GNN | Paper subject category classification |
| ogbn-mag | MLP, GNN, R-GCN, Cluster-GCN, NeighborSampler, GraphSAINT | Heterogeneous academic graph with papers, authors, institutions |
| ogbn-papers100M | MLP, SGC, Node2Vec | Large-scale academic citation network |

Sources: `examples/nodeproppred/products/README.md`, `examples/nodeproppred/proteins/README.md`, `examples/nodeproppred/arxiv/README.md`, `examples/nodeproppred/mag/README.md`, `examples/nodeproppred/papers100M/README.md`

## Code Organization

```mermaid
classDiagram
    class Model {
        +reset_parameters()
        +forward(x, edge_index)
        +inference(optional)
    }
    
    class TrainingUtils {
        +train(model, data, train_idx, optimizer)
        +test(model, data, split_idx, evaluator)
        +main()
    }
    
    class DatasetLoading {
        +PygNodePropPredDataset
        +get_idx_split()
        +transforms
    }
    
    class Evaluation {
        +Evaluator
        +evaluation metrics
        +Logger
    }
    
    Model <-- TrainingUtils: uses
    DatasetLoading <-- TrainingUtils: uses
    Evaluation <-- TrainingUtils: uses
```

The node property prediction examples follow a consistent pattern:
1. Model class definition with forward pass implementation
2. Training function that handles minibatch processing and loss calculation
3. Test function for evaluation using the OGB evaluator
4. Main function that orchestrates the training and evaluation process

Sources: `examples/nodeproppred/products/gnn.py`, `examples/nodeproppred/products/mlp.py`, `examples/nodeproppred/products/cluster_gcn.py`

## Running the Examples

Each example can be run using the command line with various configuration options:

```
# Basic training with default parameters
python gnn.py

# Training with custom parameters
python gnn.py --hidden_channels=128 --dropout=0.5 --lr=0.001

# Using GraphSAGE instead of GCN
python gnn.py --use_sage

# Using pre-computed node embeddings with MLP
python mlp.py --use_node_embedding
```

Common command-line parameters include:
- `--hidden_channels`: Size of hidden layers
- `--num_layers`: Number of GNN/MLP layers
- `--dropout`: Dropout rate for regularization
- `--lr`: Learning rate
- `--epochs`: Number of training epochs
- `--device`: GPU device ID

Sources: `examples/nodeproppred/products/README.md:12-19`, `examples/nodeproppred/arxiv/README.md:8-16`, `examples/nodeproppred/proteins/README.md:8-16`

---

# Page: Large Scale Challenge Models

# Large Scale Challenge Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/lsc/mag240m/README.md](examples/lsc/mag240m/README.md)
- [examples/lsc/mag240m/correct_and_smooth.py](examples/lsc/mag240m/correct_and_smooth.py)
- [examples/lsc/mag240m/gnn.py](examples/lsc/mag240m/gnn.py)
- [examples/lsc/mag240m/preprocess_correct_and_smooth.py](examples/lsc/mag240m/preprocess_correct_and_smooth.py)
- [examples/lsc/mag240m/preprocess_sgc.py](examples/lsc/mag240m/preprocess_sgc.py)
- [examples/lsc/mag240m/rgnn.py](examples/lsc/mag240m/rgnn.py)
- [examples/lsc/mag240m/root.py](examples/lsc/mag240m/root.py)
- [examples/lsc/mag240m/sgc.py](examples/lsc/mag240m/sgc.py)
- [examples/lsc/mag240m/sign.py](examples/lsc/mag240m/sign.py)
- [examples/lsc/pcqm4m-v2/README.md](examples/lsc/pcqm4m-v2/README.md)
- [examples/lsc/pcqm4m/README.md](examples/lsc/pcqm4m/README.md)
- [examples/lsc/wikikg90m-v2/README.md](examples/lsc/wikikg90m-v2/README.md)
- [examples/lsc/wikikg90m/README.md](examples/lsc/wikikg90m/README.md)

</details>



## Purpose and Scope

This document describes the machine learning models implemented in the Open Graph Benchmark (OGB) for solving large-scale challenge (LSC) tasks. These models serve as baselines for the MAG240M, PCQM4M/PCQM4Mv2, and WikiKG90M/WikiKG90Mv2 datasets. This page covers the model architectures, implementation details, and usage patterns. For information about the large-scale challenge datasets themselves, see [Large Scale Challenge Datasets](#3.4).

## Overview of OGB-LSC Models

The OGB-LSC models are designed to address three distinct graph machine learning tasks on massive real-world graph datasets:

### OGB-LSC Model Taxonomy

```mermaid
graph TD
    LSC["Large Scale Challenge Models"]
    MAG["MAG240M Models"]
    PCQM["PCQM4M/PCQM4Mv2 Models"]
    WIKI["WikiKG90M/WikiKG90Mv2 Models"]
    
    LSC --> MAG
    LSC --> PCQM
    LSC --> WIKI
    
    MAG --> MAG1["GNN-based Models"]
    MAG --> MAG2["Relational GNN Models"]
    MAG --> MAG3["Scalable GNN Models"]
    MAG --> MAG4["Graph-Agnostic Models"]
    
    MAG1 --> MAG1_1["GraphSAGE"]
    MAG1 --> MAG1_2["GAT"]
    
    MAG2 --> MAG2_1["R-GraphSAGE"]
    MAG2 --> MAG2_2["R-GAT"]
    
    MAG3 --> MAG3_1["SGC"]
    MAG3 --> MAG3_2["SIGN"]
    
    MAG4 --> MAG4_1["MLP"]
    MAG4 --> MAG4_2["Label Propagation"]
    MAG4 --> MAG4_3["MLP+C&S"]
    
    PCQM --> PCQM1["GNN-based Models"]
    PCQM --> PCQM2["Non-GNN Models"]
    
    PCQM1 --> PCQM1_1["GIN"]
    PCQM1 --> PCQM1_2["GIN-virtual"]
    PCQM1 --> PCQM1_3["GCN"]
    PCQM1 --> PCQM1_4["GCN-virtual"]
    
    PCQM2 --> PCQM2_1["MLP+Fingerprint"]
    
    WIKI --> WIKI1["TransE-based Models"]
    WIKI --> WIKI2["ComplEx-based Models"]
    
    WIKI1 --> WIKI1_1["TransE-Shallow"]
    WIKI1 --> WIKI1_2["TransE-RoBERTa"]
    WIKI1 --> WIKI1_3["TransE-Concat"]
    
    WIKI2 --> WIKI2_1["ComplEx-Shallow"]
    WIKI2 --> WIKI2_2["ComplEx-RoBERTa"]
    WIKI2 --> WIKI2_3["ComplEx-Concat"]
```

Sources: [examples/lsc/mag240m/README.md](), [examples/lsc/pcqm4m/README.md](), [examples/lsc/pcqm4m-v2/README.md](), [examples/lsc/wikikg90m/README.md](), [examples/lsc/wikikg90m-v2/README.md]()

## MAG240M Models

MAG240M is a heterogeneous academic graph with paper, author, and institution nodes. The task is to predict the subject areas of papers.

### Model Implementations

#### GNN-based Models (Homogeneous Setting)

The GNN-based models for MAG240M treat the graph as homogeneous, focusing only on paper-to-paper connections.

##### GraphSAGE and GAT

Both GraphSAGE and GAT are implemented in the same file, with model selection determined by a command-line argument.

```mermaid
flowchart TD
    Input["Input: Paper features\n and adjacency matrix"]
    Sampling["Neighbor Sampling"]
    FeatAgg["Feature Aggregation"]
    MLP["MLP Prediction Layer"]
    Output["Output: Paper classes"]
    
    Input --> Sampling
    Sampling --> FeatAgg
    FeatAgg --> MLP
    MLP --> Output
    
    subgraph "GNN Structure"
        FeatAgg --> |"model=='gat'"| GAT["GAT Layers\nwith Skip Connections"]
        FeatAgg --> |"model=='graphsage'"| SAGE["GraphSAGE Layers"]
    end
    
    subgraph "Model Components (GNN class)"
        ModelInit["__init__: Set up convolution\nand normalization layers"]
        Forward["forward: Process node features\nthrough graph convolutions"]
        Training["training_step: Calculate loss"]
        Validation["validation_step: Calculate accuracy"]
        Testing["test_step: Calculate accuracy"]
        Optimizer["configure_optimizers: Set up\nAdam optimizer and scheduler"]
    end
```

Sources: [examples/lsc/mag240m/gnn.py]()

The `GNN` class in [examples/lsc/mag240m/gnn.py:134-213]() implements both GraphSAGE and GAT models. Key features include:

- Multiple graph convolution layers (GraphSAGE or GAT)
- Batch normalization after each convolution
- Dropout for regularization
- Skip connections for GAT layers
- Final MLP layer for classification

Training and evaluation are managed using PyTorch Lightning.

#### Relational GNN Models (Heterogeneous Setting)

The Relational GNN models (RGNN) leverage the heterogeneous nature of the MAG240M dataset, considering different types of relations between nodes.

```mermaid
flowchart TD
    Input["Input: Node features\nand heterogeneous edges"]
    RelProcess["Process different\nrelation types separately"]
    Combine["Combine relation-specific\noutputs"]
    MLP["MLP Prediction Layer"]
    Output["Output: Paper classes"]
    
    Input --> RelProcess
    RelProcess --> Combine
    Combine --> MLP
    MLP --> Output
    
    subgraph "RGNN Structure"
        RelProcess --> |"model=='rgat'"| RGAT["Relation-specific\nGAT layers"]
        RelProcess --> |"model=='rgraphsage'"| RSAGE["Relation-specific\nGraphSAGE layers"]
    end
    
    subgraph "Data Preprocessing"
        AdjPrep["Convert to symmetric adjacency"]
        FullAdj["Merge different relation types\ninto one tensor with type values"]
        FeatGen["Generate features for\nall node types"]
    end
```

Sources: [examples/lsc/mag240m/rgnn.py]()

The `RGNN` class in [examples/lsc/mag240m/rgnn.py:286-390]() implements R-GraphSAGE and R-GAT models with these key features:

- Separate convolution layers for each relation type
- Edge type filtering for each forward pass
- Skip connections across all relation types
- Normalization and non-linearities applied after aggregation

The dataset preparation in [examples/lsc/mag240m/rgnn.py:61-220]() handles:
1. Creating a symmetric paper-paper adjacency matrix
2. Merging different relation types (paper-paper, author-paper, author-institution)
3. Generating features for all node types (papers, authors, institutions)

#### Scalable GNN Models

For improved scalability, the MAG240M implementation includes SGC (Simplified Graph Convolutional Networks) and SIGN (Scalable Inception Graph Neural Networks).

##### SGC (Simplified Graph Convolutional Networks)

```mermaid
flowchart TD
    Preprocess["Preprocess: Compute powers\nof normalized adjacency"]
    MLPSGC["MLP on preprocessed\nnode features"]
    Output["Classification output"]
    
    Preprocess --> MLPSGC
    MLPSGC --> Output
    
    subgraph "Preprocessing (preprocess_sgc.py)"
        SymAdj["Create symmetric adjacency"]
        NormAdj["Normalize adjacency"]
        PowerComp["Compute powers of\nnormalized adjacency"]
        SplitStore["Store features for each split"]
    end
```

Sources: [examples/lsc/mag240m/preprocess_sgc.py](), [examples/lsc/mag240m/sgc.py]()

The SGC implementation separates the preprocessing step ([examples/lsc/mag240m/preprocess_sgc.py:1-89]()) from the actual model training ([examples/lsc/mag240m/sgc.py:1-136]()). This separation is key to SGC's efficiency on large datasets:

1. The preprocessing computes powers of the normalized adjacency matrix applied to node features
2. The model itself is a simple MLP that trains on these preprocessed features
3. By decoupling graph propagation from parameter learning, SGC significantly reduces training time

#### Graph-Agnostic Models

The OGB-LSC implementation also includes graph-agnostic models that don't use the graph structure during training.

##### MLP + Correct and Smooth

```mermaid
flowchart TD
    MLPTrain["Train MLP on\nnode features"]
    CSCorrect["Correction step: Adjust\npredictions using labels"]
    CSSmooth["Smoothing step: Propagate\ncorrections over graph"]
    Output["Final predictions"]
    
    MLPTrain --> CSCorrect
    CSCorrect --> CSSmooth
    CSSmooth --> Output
    
    subgraph "MLP Training (preprocess_correct_and_smooth.py)"
        Train["Train MLP on node features"]
        SavePred["Save predictions for all nodes"]
    end
    
    subgraph "C&S Process (correct_and_smooth.py)"
        LoadPred["Load node predictions"]
        Correct["Run correction diffusion"]
        Smooth["Run smoothing diffusion"]
    end
```

Sources: [examples/lsc/mag240m/preprocess_correct_and_smooth.py](), [examples/lsc/mag240m/correct_and_smooth.py]()

The MLP+C&S implementation involves:

1. Training an MLP on raw node features ([examples/lsc/mag240m/preprocess_correct_and_smooth.py:1-151]())
2. Using the Correct and Smooth post-processing technique ([examples/lsc/mag240m/correct_and_smooth.py:1-87]()):
   - The correction step adjusts prediction errors on labeled nodes
   - The smoothing step propagates these corrections across the graph

### Performance Comparison

The table below summarizes the performance of various models on the MAG240M dataset:

| Model | Valid Accuracy (%) | Test Accuracy (%)* | #Parameters | Hardware |
|:------|:-------------------|:-------------------|:------------|:---------|
| MLP | 52.67 | 52.73 | 0.5M | GeForce RTX 2080 Ti (11GB GPU) |
| Label Propagation | 58.44 | 56.29 | 0 | --- |
| SGC | 65.82 | 65.29 | 0.7M | GeForce RTX 2080 Ti (11GB GPU) |
| SIGN | 66.64 | 66.09 | 3.8M | GeForce RTX 2080 Ti (11GB GPU) |
| MLP+C&S | 66.98 | 66.18 | 0.5M | GeForce RTX 2080 Ti (11GB GPU) |
| GraphSAGE | 66.79 | 66.28 | 4.9M | GeForce RTX 2080 Ti (11GB GPU) |
| GAT | 67.15 | 66.80 | 4.9M | GeForce RTX 2080 Ti (11GB GPU) |
| R-GraphSAGE | 69.86 | 68.94 | 12.2M | GeForce RTX 2080 Ti (11GB GPU) |
| R-GAT | 70.02 | 69.42 | 12.3M | GeForce RTX 2080 Ti (11GB GPU) |

\* Test Accuracy is evaluated on the hidden test set.

Sources: [examples/lsc/mag240m/README.md:136-149]()

## PCQM4M/PCQM4Mv2 Models

PCQM4M/PCQM4Mv2 is a quantum chemistry dataset for predicting the HOMO-LUMO energy gap of molecules. The models focus on learning from molecular graphs.

### Model Implementations

```mermaid
flowchart TD
    Input["Input: Molecule Graphs"]
    
    Input --> GNNModels["GNN-based Models"]
    Input --> NonGNN["Non-GNN Models"]
    
    GNNModels --> GIN["GIN: Graph Isomorphism Network"]
    GNNModels --> GINV["GIN-virtual: GIN with\nvirtual nodes"]
    GNNModels --> GCN["GCN: Graph Convolutional\nNetwork"]
    GNNModels --> GCNV["GCN-virtual: GCN with\nvirtual nodes"]
    
    NonGNN --> MLPFP["MLP + Morgan Fingerprint"]
    
    GIN --> Output["Regression Output:\nHOMO-LUMO Gap"]
    GINV --> Output
    GCN --> Output
    GCNV --> Output
    MLPFP --> Output
    
    subgraph "Virtual Node Enhancement"
        VNode["Virtual Node: Connected\nto all graph nodes"]
        MsgPass["Message passing includes\nvirtual node"]
    end
```

Sources: [examples/lsc/pcqm4m/README.md](), [examples/lsc/pcqm4m-v2/README.md]()

The PCQM4M/PCQM4Mv2 models include:

1. **GIN (Graph Isomorphism Network)**: A powerful GNN architecture that can distinguish different graph structures
2. **GIN-virtual**: Extends GIN with a virtual node connected to all nodes in the graph to facilitate long-range interactions
3. **GCN (Graph Convolutional Network)**: A standard GNN architecture for graph learning
4. **GCN-virtual**: Extends GCN with virtual nodes
5. **MLP + Morgan Fingerprint**: A non-GNN baseline that uses molecular fingerprints as input features

### Performance Comparison

For PCQM4Mv2:

| Model | Valid MAE | Test-dev MAE* | #Parameters | Hardware |
|:------|:----------|:--------------|:------------|:---------|
| GIN | 0.1195 | 0.1218 | 3.8M | GeForce RTX 2080 (11GB GPU) |
| GIN-virtual | 0.1083 | 0.1084 | 6.7M | GeForce RTX 2080 (11GB GPU) |
| GCN | 0.1379 | 0.1398 | 2.0M | GeForce RTX 2080 (11GB GPU) |
| GCN-virtual | 0.1153 | 0.1152 | 4.9M | GeForce RTX 2080 (11GB GPU) |
| MLP+Fingerprint | 0.1753 | 0.1760 | 16.1M | GeForce RTX 2080 (11GB GPU) |

\* Test MAE is evaluated on the hidden test-dev set.

Sources: [examples/lsc/pcqm4m-v2/README.md:56-64]()

## WikiKG90M/WikiKG90Mv2 Models

WikiKG90M/WikiKG90Mv2 is a knowledge graph dataset for link prediction. The models aim to predict missing links in the graph.

### Model Implementations

```mermaid
flowchart TD
    Input["Input: Knowledge Graph Triples"]
    
    Input --> TransE["TransE-based Models"]
    Input --> ComplEx["ComplEx-based Models"]
    
    TransE --> TS["TransE-Shallow:\nShallow embeddings only"]
    TransE --> TR["TransE-RoBERTa:\nRoBERTa entity/relation encodings"]
    TransE --> TC["TransE-Concat:\nCombination of shallow\nand RoBERTa embeddings"]
    
    ComplEx --> CS["ComplEx-Shallow:\nShallow embeddings only"]
    ComplEx --> CR["ComplEx-RoBERTa:\nRoBERTa entity/relation encodings"]
    ComplEx --> CC["ComplEx-Concat:\nCombination of shallow\nand RoBERTa embeddings"]
    
    TS --> Output["Link Prediction Output"]
    TR --> Output
    TC --> Output
    CS --> Output
    CR --> Output
    CC --> Output
    
    subgraph "Encoder Types"
        Shallow["Shallow: Direct entity/relation\nembedding lookup"]
        RoBERTa["RoBERTa: Language model\nencoding of entity/relation text"]
        Concat["Concat: Concatenate shallow\nand RoBERTa embeddings"]
    end
    
    subgraph "Decoder Types"
        TransEDec["TransE: Translation-based\nscoring function"]
        ComplExDec["ComplEx: Complex embedding\nscoring function"]
    end
```

Sources: [examples/lsc/wikikg90m/README.md]()

The WikiKG90M/WikiKG90Mv2 models combine different encoders and decoders:

1. **Encoders**:
   - **Shallow**: Simple embedding lookup table
   - **RoBERTa**: Pre-trained language model to encode entity/relation text
   - **Concat**: Concatenation of shallow and RoBERTa embeddings

2. **Decoders**:
   - **TransE**: Models relations as translations in the embedding space
   - **ComplEx**: Uses complex-valued embeddings for asymmetric relations

### Performance Comparison

For WikiKG90M:

| Model | Valid MRR | Test MRR* | #Parameters | Hardware |
|:------|:----------|:----------|:------------|:---------|
| TransE-Shallow | 0.7559 | 0.7412 | 17.4B | Tesla P100 (16GB GPU) |
| ComplEx-Shallow | 0.6142 | 0.5883 | 17.4B | Tesla P100 (16GB GPU) |
| TransE-RoBERTa | 0.6039 | 0.6288 | 0.3M | Tesla P100 (16GB GPU) |
| ComplEx-RoBERTa | 0.7052 | 0.7186 | 0.3M | Tesla P100 (16GB GPU) |
| TransE-Concat | 0.8494 | 0.8548 | 17.4B | Tesla P100 (16GB GPU) |
| ComplEx-Concat | 0.8425 | 0.8637 | 17.4B | Tesla P100 (16GB GPU) |

\* Test MRR is evaluated on the hidden test set.

Sources: [examples/lsc/wikikg90m/README.md:44-53]()

## Implementation Details and Usage

### Running MAG240M Models

Below are examples of how to run various MAG240M models:

#### GNN (GraphSAGE/GAT)

```bash
# Training
python gnn.py --device=0 --model=gat  # or --model=graphsage

# Evaluation
python gnn.py --device=0 --model=gat --evaluate
```

The model implementation uses PyTorch Lightning to manage training, with the main components:

1. `MAG240M` data module ([examples/lsc/mag240m/gnn.py:45-131]()): Handles data loading and sampling
2. `GNN` model module ([examples/lsc/mag240m/gnn.py:134-213]()): Implements the neural network architecture
3. Main script ([examples/lsc/mag240m/gnn.py:215-282]()): Coordinates training and evaluation

Sources: [examples/lsc/mag240m/gnn.py](), [examples/lsc/mag240m/README.md:77-103]()

#### Relational GNN (R-GraphSAGE/R-GAT)

```bash
# Training
python rgnn.py --device=0 --model=rgat  # or --model=rgraphsage

# Evaluation
python rgnn.py --device=0 --model=rgat --evaluate
```

The relational GNN implementation follows a similar structure to the basic GNN, with key differences in how relation types are handled.

Sources: [examples/lsc/mag240m/rgnn.py](), [examples/lsc/mag240m/README.md:105-133]()

### Running PCQM4M/PCQM4Mv2 Models

For GNN-based models:

```bash
python main_gnn.py --gnn gin-virtual --log_dir $LOG_DIR --checkpoint_dir $CHECKPOINT_DIR --save_test_dir $TEST_DIR
```

For MLP+Fingerprint:

```bash
python main_mlpfp.py --log_dir $LOG_DIR --checkpoint_dir $CHECKPOINT_DIR --save_test_dir $TEST_DIR
```

Sources: [examples/lsc/pcqm4m-v2/README.md:20-43]()

### Running WikiKG90M/WikiKG90Mv2 Models

The WikiKG90M models are based on the DGL-KE framework, and the implementation details are available in the repository. After training, the test submission can be saved using:

```bash
python save_test_submission.py $SAVE_PATH $NUM_PROC
```

Sources: [examples/lsc/wikikg90m/README.md:34-40](), [examples/lsc/wikikg90m-v2/README.md]()

## Best Practices and Efficiency Considerations

When working with these large-scale challenge models, consider:

1. **Memory Efficiency**: Some scripts require up to 256GB RAM due to the large size of feature matrices
2. **Preprocessing**: For models like SGC and SIGN, preprocessing significantly improves training efficiency
3. **Model Selection**: 
   - For MAG240M, relational models (R-GAT, R-GraphSAGE) achieve the best performance
   - For PCQM4M/PCQM4Mv2, virtual node variants consistently outperform their base counterparts
   - For WikiKG90M, combined encoder approaches (Concat) show the strongest results

4. **Inference Time**: Test-time inference should be efficient:
   - For PCQM4M, total inference time must be less than 12 hours
   - For PCQM4Mv2, total inference time must be less than 4 hours

Sources: [examples/lsc/mag240m/README.md](), [examples/lsc/pcqm4m/README.md:47-52](), [examples/lsc/pcqm4m-v2/README.md:45-52]()

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [examples/nodeproppred/mag/cluster_gcn.py](examples/nodeproppred/mag/cluster_gcn.py)
- [examples/nodeproppred/mag/graph_saint.py](examples/nodeproppred/mag/graph_saint.py)
- [examples/nodeproppred/mag/sampler.py](examples/nodeproppred/mag/sampler.py)
- [ogb/utils/mol.py](ogb/utils/mol.py)
- [ogb/utils/url.py](ogb/utils/url.py)
- [ogb/version.py](ogb/version.py)
- [setup.py](setup.py)

</details>



The Open Graph Benchmark (OGB) provides a set of utility functions that support its data handling, processing, and management operations. These utilities form the backbone of OGB's functionality, enabling efficient dataset downloading, graph processing, and molecular data handling.

This page provides an overview of the utility modules in OGB. For more detailed information about specific components, refer to the subpages:
- [URL & Download Utilities](#6.1)
- [Graph Processing Utilities](#6.2)
- [Molecule Processing Utilities](#6.3)

## Utility System Architecture

The utilities in OGB are organized into several modules that provide specialized functionality for different aspects of graph data handling.

```mermaid
flowchart TB
    utils["OGB Utilities"]
    url["URL & Download Utilities"]
    mol["Molecule Processing Utilities"]
    ver["Version Checking Utilities"]
    
    utils --> url
    utils --> mol
    utils --> ver
    
    subgraph "URL & Download"
        decide["decide_download()"]
        download["download_url()"]
        extract["extract_zip()"]
        makedirs["makedirs()"]
    end
    
    subgraph "Molecule Processing"
        smiles2graph["smiles2graph()"]
        reorder["ReorderCanonicalRankAtoms()"]
        atom_feat["atom_to_feature_vector()"]
        bond_feat["bond_to_feature_vector()"]
    end
    
    subgraph "Version Checking"
        version["__version__"]
        check["check()"]
    end
    
    url --> decide
    url --> download
    url --> extract
    url --> makedirs
    
    mol --> smiles2graph
    mol --> reorder
    mol --> atom_feat
    mol --> bond_feat
    
    ver --> version
    ver --> check
```

Sources: [ogb/utils/url.py:1-91](), [ogb/utils/mol.py:1-69](), [ogb/version.py:1-28]()

## URL and Download Utilities

The URL and download utilities provide functionality for retrieving datasets from remote sources. These utilities handle tasks such as creating directories, downloading files with progress indicators, and extracting compressed archives.

### Key Components

```mermaid
sequenceDiagram
    participant Dataset as "Dataset Loader"
    participant URL as "URL Utilities"
    participant FS as "File System"
    
    Dataset->>URL: decide_download(url)
    URL->>Dataset: confirmation
    
    alt Download confirmed
        Dataset->>URL: download_url(url, folder)
        URL->>URL: makedirs(folder)
        URL->>FS: Open file for writing
        loop Until download complete
            URL->>URL: Read chunk
            URL->>FS: Write chunk
            URL->>Dataset: Update progress
        end
        URL->>Dataset: Return file path
        
        Dataset->>URL: extract_zip(path, folder)
        URL->>FS: Extract archive
    end
```

Sources: [ogb/utils/url.py:1-91]()

### Key Functions

- `decide_download(url)`: Checks file size and prompts for confirmation before downloading large files (>1GB)
- `makedirs(path)`: Creates directories recursively, handling existing directories
- `download_url(url, folder, log=True)`: Downloads a file from a URL to a specified folder with progress tracking
- `extract_zip(path, folder, log=True)`: Extracts a ZIP archive to a specified folder

Sources: [ogb/utils/url.py:11-89]()

## Molecule Processing Utilities

The molecule processing utilities convert molecular representations (such as SMILES strings) into graph structures that can be used by graph neural networks. These utilities are essential for working with chemical and biological datasets in OGB.

### SMILES to Graph Conversion Flow

```mermaid
flowchart TD
    smiles["SMILES String"] --> mol["RDKit Molecule"]
    mol --> atoms["Process Atoms"]
    mol --> bonds["Process Bonds"]
    
    atoms --> atom_features["Extract Atom Features"]
    bonds --> edge_index["Build Edge Index"]
    bonds --> edge_features["Extract Bond Features"]
    
    atom_features --> graph["Graph Dictionary"]
    edge_index --> graph
    edge_features --> graph
    
    subgraph "Return Values"
        graph --> node_feat["node_feat: Atom Features"]
        graph --> edge_index2["edge_index: Connectivity"]
        graph --> edge_feat["edge_feat: Bond Features"]
        graph --> num_nodes["num_nodes: Number of Atoms"]
    end
```

Sources: [ogb/utils/mol.py:12-63]()

### Key Functions

- `ReorderCanonicalRankAtoms(mol)`: Reorders atoms in a molecule based on canonical ranking
- `smiles2graph(smiles_string, removeHs=True, reorder_atoms=False)`: Converts a SMILES string to a graph dictionary containing:
  - `node_feat`: Node feature matrix with atom features
  - `edge_index`: Edge connectivity in COO format
  - `edge_feat`: Edge feature matrix with bond features
  - `num_nodes`: Number of nodes in the graph

The function uses `atom_to_feature_vector` and `bond_to_feature_vector` from the features module to convert chemical properties into feature vectors.

Sources: [ogb/utils/mol.py:7-63]()

## Version Utilities

OGB includes a version checking system that helps users stay up-to-date with the latest releases. This lightweight utility runs in a background thread to avoid interrupting the normal workflow.

### Version Checking Flow

```mermaid
flowchart LR
    import["Import OGB"] --> init["Initialize Version Module"]
    init --> thread["Create Background Thread"]
    thread --> check["check()"]
    check --> compare["Compare Current vs Latest Version"]
    
    compare -->|"If outdated"| warn["Log Warning Message"]
    compare -->|"If up-to-date or error"| silent["No Action"]
```

Sources: [ogb/version.py:1-28]()

### Implementation Details

The version checking utility:
- Stores the current version in `__version__` variable
- Uses the `outdated` package to check if the installed version is outdated
- Runs the check in a separate thread to avoid blocking the main execution
- Logs a warning message if an update is available

The version checking happens automatically when OGB is imported, running in the background to avoid impacting performance.

Sources: [ogb/version.py:5-27]()

## Integration with OGB Components

The utilities form the foundation upon which other OGB components are built. They are integrated throughout the system to support data loading, processing, and evaluation.

```mermaid
flowchart TD
    utils["OGB Utilities"]
    
    subgraph "Core OGB Components"
        datasets["Dataset System"]
        evaluators["Evaluation System"]
        examples["Example Models"]
    end
    
    utils -->|"Download & Extract"| datasets
    utils -->|"Molecular Processing"| datasets
    utils -->|"Graph Conversion"| datasets
    utils -->|"Ensure Compatibility"| evaluators
    utils -->|"Support Model Building"| examples
    
    datasets --> nodedata["Node Property\nPrediction Datasets"]
    datasets --> linkdata["Link Property\nPrediction Datasets"]
    datasets --> graphdata["Graph Property\nPrediction Datasets"]
    datasets --> lscdata["Large Scale\nChallenge Datasets"]
```

Sources: [README.md:10-32](), [setup.py:20-51]()

## Packages and Dependencies

The utilities depend on several external packages for their functionality:

| Package | Purpose | Used By |
|---------|---------|---------|
| `urllib` | URL handling and file downloading | URL Utilities |
| `tqdm` | Progress bar visualization | URL Utilities |
| `rdkit` | Molecular manipulation and processing | Molecule Utilities |
| `numpy` | Numerical operations and array handling | Molecule Utilities |
| `outdated` | Version comparison | Version Utilities |

These dependencies are automatically installed when OGB is installed through pip.

Sources: [setup.py:29-38](), [ogb/utils/url.py:1-7](), [ogb/utils/mol.py:1-4](), [ogb/version.py:7-11]()

## Usage Examples

The utility functions are primarily used internally by OGB components but can also be used directly in user code. Here are some common usage patterns:

### URL Utilities in Data Loading

The URL utilities are used by dataset classes to download and extract dataset files. This typically happens behind the scenes when a dataset is first instantiated:

```python
from ogb.graphproppred import PygGraphPropPredDataset

# This will use the URL utilities to download the dataset if needed
dataset = PygGraphPropPredDataset(name='ogbg-molhiv')
```

### Molecule Processing in Custom Applications

The molecule utilities can be used directly to process SMILES strings in custom applications:

```python
from ogb.utils.mol import smiles2graph

# Convert a SMILES string to a graph dictionary
graph = smiles2graph('CC(=O)OC1=CC=CC=C1C(=O)O')
print(graph['num_nodes'])  # Number of atoms
```

Sources: [README.md:71-84](), [ogb/utils/mol.py:66-68]()

---

# Page: URL & Download Utilities

# URL & Download Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ogb/utils/url.py](ogb/utils/url.py)
- [ogb/version.py](ogb/version.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

The URL & Download Utilities in OGB provide essential functionality for downloading, checking, and extracting datasets from remote sources. These utilities form a critical foundation for OGB's dataset handling system, ensuring that datasets can be automatically downloaded when needed, properly stored, and extracted for use in graph machine learning tasks. This page documents the key components of these utilities and how they fit into the broader OGB architecture.

For information about graph processing after download, see [Graph Processing Utilities](#6.2).

## Core Components

The URL & Download Utilities consist of several key functions that work together to provide seamless data acquisition capabilities:

| Function | Purpose |
|----------|---------|
| `decide_download(url)` | Checks file size and asks for user confirmation before large downloads |
| `makedirs(path)` | Creates directories safely, handling existing directories |
| `download_url(url, folder, log=True)` | Downloads file from URL with progress tracking |
| `extract_zip(path, folder, log=True)` | Extracts downloaded ZIP archives |
| `maybe_log(path, log=True)` | Helper function for conditional logging |

Sources: [ogb/utils/url.py:1-90]()

## Download Process Flow

The download utilities follow a systematic process to efficiently download and extract datasets while providing user feedback and handling potential errors.

```mermaid
flowchart TD
    A["download_url(url, folder, log)"] --> B{"Does file\nalready exist?"}
    B -->|Yes| C["Return existing file path"]
    B -->|No| D["Create destination directory"]
    D --> E["Open URL connection"]
    E --> F["Get file size"]
    F --> G["Initialize progress bar"]
    G --> H["Download in chunks"]
    H --> I["Return downloaded file path"]
    
    J["extract_zip(path, folder, log)"] --> K["Log extraction if enabled"]
    K --> L["Extract all files from ZIP"]
```

Sources: [ogb/utils/url.py:28-89]()

## Size-Aware Download Management

OGB implements size-aware download management to handle large datasets efficiently and respect user preferences.

```mermaid
flowchart TD
    A["decide_download(url)"] --> B["Get file size from URL metadata"]
    B --> C{"Is file larger\nthan 1GB?"}
    C -->|Yes| D["Prompt user for confirmation"]
    C -->|No| E["Return True (proceed)"]
    D -->|User confirms| E
    D -->|User declines| F["Return False (abort)"]
    
    subgraph "Download Progress Tracking"
        G["Calculate chunks needed"] --> H["Initialize progress bar"]
        H --> I["Download chunk"]
        I --> J["Update progress (GB downloaded)"]
        J --> K{"More chunks?"}
        K -->|Yes| I
        K -->|No| L["Complete download"]
    end
```

The system uses a GBFACTOR constant (1 << 30) to convert bytes to gigabytes for readable progress reporting.

Sources: [ogb/utils/url.py:9-19](), [ogb/utils/url.py:51-65]()

## Integration with Dataset System

The URL & Download Utilities are a foundational layer in OGB's dataset handling architecture, working closely with the dataset classes to enable on-demand dataset acquisition.

```mermaid
graph TD
    subgraph "Dataset Classes"
        A["GraphPropPredDataset"] 
        B["NodePropPredDataset"]
        C["LinkPropPredDataset"]
    end
    
    subgraph "URL & Download Utilities"
        D["download_url()"]
        E["extract_zip()"]
        F["decide_download()"]
    end
    
    A --> D
    B --> D
    C --> D
    
    D --> E
    D --> F
    
    subgraph "Local Storage"
        G["Downloaded ZIP files"]
        H["Extracted dataset files"]
    end
    
    D --> G
    E --> H
    
    I["Dataset Loading Flow"] --> J{"Dataset\nexists locally?"}
    J -->|No| D
    J -->|Yes| K["Load dataset"]
    D --> E
    E --> K
```

When a dataset is requested through one of OGB's dataset classes, the system first checks if the dataset exists locally. If not, it uses these download utilities to retrieve the dataset from remote storage, extract it, and then load it for use.

Sources: [ogb/utils/url.py:1-90]()

## Error Handling

The download utilities include robust error handling to manage issues that may occur during the download process:

1. **Download Interruptions**: If a download is interrupted, the system removes the partially downloaded file to prevent corruption and raises a clear error message.

2. **Directory Creation**: The `makedirs` function handles cases where directories already exist, preventing errors when trying to create existing paths.

3. **File Existence Checking**: Before downloading, the system checks if a file already exists and has content, avoiding unnecessary downloads.

```mermaid
flowchart TD
    A["download_url()"] --> B["Try downloading file"]
    B --> C{"Download\ninterrupted?"}
    C -->|Yes| D["Remove partial file"]
    D --> E["Raise RuntimeError"]
    C -->|No| F["Return file path"]
    
    G["makedirs()"] --> H["Try to create directory"]
    H --> I{"Directory\nalready exists?"}
    I -->|Yes| J["Skip creation"]
    I -->|No| K["Create directory"]
    J --> L["Continue"]
    K --> L
```

Sources: [ogb/utils/url.py:22-27](), [ogb/utils/url.py:58-69]()

## Implementation Details

### Content Length and Chunked Downloading

The download utility uses chunked downloading to efficiently handle large files. It reads the `Content-Length` header from the URL response to determine the total file size, then calculates the appropriate number of chunks for downloading.

```python
size = int(data.info()["Content-Length"])
chunk_size = 1024*1024  # 1MB chunks
num_iter = int(size/chunk_size) + 2
```

This enables the system to provide accurate progress tracking during downloads, showing the downloaded amount in gigabytes.

Sources: [ogb/utils/url.py:51-55]()

### File Extraction

After downloading, ZIP archives are extracted using Python's built-in `zipfile` module. The extraction process is also logged to keep users informed about the operation's progress.

```python
with zipfile.ZipFile(path, 'r') as f:
    f.extractall(folder)
```

Sources: [ogb/utils/url.py:78-89]()

## Dependencies

The URL & Download Utilities rely on the following Python modules:

1. `urllib.request` - For handling URL connections and downloads
2. `zipfile` - For extracting ZIP archives
3. `os` and `os.path` - For file system operations
4. `six.moves.urllib` - For URL handling with Python 2/3 compatibility
5. `tqdm` - For progress bar display during downloads

These dependencies are automatically installed with OGB as specified in the package's `setup.py` requirements.

Sources: [ogb/utils/url.py:1-7](), [setup.py:29-38]()

## Usage in OGB Version Management

The URL and download components also play a role in OGB's version management system, which checks whether the installed version of OGB is outdated:

```python
def check():
    try:
        is_outdated, latest = check_outdated('ogb', __version__)
        if is_outdated:
            logging.warning(
                f'The OGB package is out of date. Your version is '
                f'{__version__}, while the latest version is {latest}.')
    except Exception:
        pass
```

This check runs in a separate thread to avoid blocking the main program flow.

Sources: [ogb/version.py:14-27]()

---

# Page: Graph Processing Utilities

# Graph Processing Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [examples/nodeproppred/mag/cluster_gcn.py](examples/nodeproppred/mag/cluster_gcn.py)
- [examples/nodeproppred/mag/graph_saint.py](examples/nodeproppred/mag/graph_saint.py)
- [examples/nodeproppred/mag/sampler.py](examples/nodeproppred/mag/sampler.py)
- [ogb/io/read_graph_dgl.py](ogb/io/read_graph_dgl.py)
- [ogb/io/read_graph_pyg.py](ogb/io/read_graph_pyg.py)
- [ogb/io/read_graph_raw.py](ogb/io/read_graph_raw.py)
- [ogb/utils/mol.py](ogb/utils/mol.py)

</details>



## Overview

The Graph Processing Utilities module provides essential tools for reading, manipulating, and converting graph data within the Open Graph Benchmark (OGB) ecosystem. These utilities serve as the backbone for efficient graph data handling, supporting various graph formats (homogeneous and heterogeneous) and facilitating seamless integration with popular graph neural network libraries.

For utilities related to downloading datasets, see [URL & Download Utilities](#6.1). For molecular data-specific processing tools, see [Molecule Processing Utilities](#6.3).

## Graph Data Flow

The graph processing utilities implement a consistent data flow from raw files to machine learning-ready graph objects.

```mermaid
flowchart TD
    A["Raw Graph Files (.csv.gz/.npz)"] --> B["Raw Graph Reading"]
    B --> C["Internal Graph Representation"]
    C --> D1["PyTorch Geometric Format"]
    C --> D2["Deep Graph Library Format"]
    C --> D3["Graph Manipulation"]
    
    subgraph "Raw Graph Reading"
        B1["read_csv_graph_raw"] 
        B2["read_binary_graph_raw"]
        B3["read_csv_heterograph_raw"]
        B4["read_binary_heterograph_raw"]
    end
    
    subgraph "Format Conversion"
        D11["read_graph_pyg"]
        D12["read_heterograph_pyg"]
        D21["read_graph_dgl"]
        D22["read_heterograph_dgl"]
    end
    
    subgraph "Additional Utilities"
        E1["read_node_label_hetero"]
        E2["read_nodesplitidx_split_hetero"]
        E3["read_npz_dict"]
    end
```

Sources: [ogb/io/read_graph_raw.py:8-224](), [ogb/io/read_graph_dgl.py:9-84](), [ogb/io/read_graph_pyg.py:9-107]()

## Raw Graph Reading Utilities

The core of the graph processing utilities is a set of functions for reading graph data from raw files in different formats.

### Homogeneous Graph Reading

Homogeneous graphs have a single node type and edge type. Two functions handle reading homogeneous graph data:

1. `read_csv_graph_raw` - Reads homogeneous graph data from CSV files
2. `read_binary_graph_raw` - Reads homogeneous graph data from binary (NPZ) files

```mermaid
classDiagram
    class "read_csv_graph_raw" {
        +raw_dir: path to raw directory
        +add_inverse_edge: bool
        +additional_node_files: list
        +additional_edge_files: list
        +Returns: list of graph dictionaries
    }
    
    class "read_binary_graph_raw" {
        +raw_dir: path to raw directory
        +add_inverse_edge: bool
        +Returns: list of graph dictionaries
    }
    
    class "Graph Dictionary" {
        +edge_index: np.ndarray (2, num_edges)
        +edge_feat: np.ndarray (optional)
        +node_feat: np.ndarray (optional)
        +num_nodes: int
        +additional attributes...
    }
    
    "read_csv_graph_raw" --> "Graph Dictionary": creates
    "read_binary_graph_raw" --> "Graph Dictionary": creates
```

Sources: [ogb/io/read_graph_raw.py:10-144](), [ogb/io/read_graph_raw.py:150-223]()

The `read_csv_graph_raw` function reads homogeneous graph data from CSV files with the following parameters:
- `raw_dir`: Path to the directory containing raw graph files
- `add_inverse_edge`: Boolean flag to add reverse edges
- `additional_node_files`: List of additional node feature files to load
- `additional_edge_files`: List of additional edge feature files to load

Expected file structure:
- `edge.csv.gz`: Edge connectivity (2 × num_edges)
- `num-node-list.csv.gz`: Number of nodes per graph
- `num-edge-list.csv.gz`: Number of edges per graph
- `node-feat.csv.gz` (optional): Node features
- `edge-feat.csv.gz` (optional): Edge features
- Additional node/edge files specified by parameters

The `read_binary_graph_raw` function provides similar functionality but reads from NPZ files, which offers faster loading for large graphs.

### Heterogeneous Graph Reading

Heterogeneous graphs have multiple node and edge types. Two functions handle reading heterogeneous graph data:

1. `read_csv_heterograph_raw` - Reads heterogeneous graph data from CSV files
2. `read_binary_heterograph_raw` - Reads heterogeneous graph data from binary (NPZ) files

```mermaid
classDiagram
    class "read_csv_heterograph_raw" {
        +raw_dir: path to raw directory
        +add_inverse_edge: bool
        +additional_node_files: list
        +additional_edge_files: list
        +Returns: list of heterograph dictionaries
    }
    
    class "read_binary_heterograph_raw" {
        +raw_dir: path to raw directory
        +add_inverse_edge: bool
        +Returns: list of heterograph dictionaries
    }
    
    class "Heterograph Dictionary" {
        +edge_index_dict: dict of edge indices
        +edge_feat_dict: dict of edge features
        +node_feat_dict: dict of node features
        +num_nodes_dict: dict of node counts
        +additional attributes...
    }
    
    "read_csv_heterograph_raw" --> "Heterograph Dictionary": creates
    "read_binary_heterograph_raw" --> "Heterograph Dictionary": creates
```

Sources: [ogb/io/read_graph_raw.py:228-469](), [ogb/io/read_graph_raw.py:472-609]()

The heterogeneous graph readers follow a similar pattern to their homogeneous counterparts but handle the additional complexity of multiple node and edge types through dictionary structures keyed by node type or edge triplet `(head, relation, tail)`.

## Graph Format Conversion Utilities

The OGB provides utilities to convert the internal graph representation to formats compatible with popular graph neural network libraries: PyTorch Geometric (PyG) and Deep Graph Library (DGL).

### Conversion to PyTorch Geometric (PyG)

```mermaid
flowchart LR
    A["Raw Files"] --> B["read_csv_graph_raw /\nread_binary_graph_raw"]
    B --> C["Internal Graph Representation"]
    C --> D["read_graph_pyg"]
    D --> E["PyG Data Objects"]
    
    A2["Raw Files"] --> B2["read_csv_heterograph_raw /\nread_binary_heterograph_raw"]
    B2 --> C2["Internal Heterograph Representation"]
    C2 --> D2["read_heterograph_pyg"]
    D2 --> E2["PyG Heterograph Data Objects"]
```

Sources: [ogb/io/read_graph_pyg.py:9-48](), [ogb/io/read_graph_pyg.py:51-107]()

The `read_graph_pyg` function converts homogeneous graph data to PyTorch Geometric (`torch_geometric.data.Data`) objects, while `read_heterograph_pyg` handles heterogeneous graphs. Key attributes are mapped as follows:

| Internal Representation | PyG Object Attribute |
|-------------------------|----------------------|
| `edge_index`            | `edge_index`         |
| `edge_feat`             | `edge_attr`          |
| `node_feat`             | `x`                  |
| `num_nodes`             | `num_nodes`          |

For heterogeneous graphs, attributes are stored in dictionaries keyed by node/edge types:
- `edge_index_dict`
- `edge_attr_dict`
- `x_dict`
- `num_nodes_dict`

### Conversion to Deep Graph Library (DGL)

```mermaid
flowchart LR
    A["Raw Files"] --> B["read_csv_graph_raw /\nread_binary_graph_raw"]
    B --> C["Internal Graph Representation"]
    C --> D["read_graph_dgl"]
    D --> E["DGL Graph Objects"]
    
    A2["Raw Files"] --> B2["read_csv_heterograph_raw /\nread_binary_heterograph_raw"]
    B2 --> C2["Internal Heterograph Representation"]
    C2 --> D2["read_heterograph_dgl"]
    D2 --> E2["DGL Heterograph Objects"]
```

Sources: [ogb/io/read_graph_dgl.py:9-39](), [ogb/io/read_graph_dgl.py:42-84]()

The `read_graph_dgl` function converts homogeneous graph data to DGL graph objects, while `read_heterograph_dgl` handles heterogeneous graphs. For DGL graphs, features are stored as node/edge data:

| Internal Representation | DGL Object Data |
|-------------------------|-----------------|
| `edge_feat`             | `g.edata['feat']` |
| `node_feat`             | `g.ndata['feat']` |

Additional features are stored with their original names (removing the `node_`/`edge_` prefix).

## Auxiliary Graph Reading Functions

The OGB provides several auxiliary functions to support graph data processing:

### Node Label and Split Reading for Heterogeneous Graphs

Two functions handle reading node labels and train/valid/test splits for heterogeneous graphs:

1. `read_node_label_hetero` - Reads node labels for heterogeneous graphs
2. `read_nodesplitidx_split_hetero` - Reads train/valid/test split indices for heterogeneous graphs

```mermaid
classDiagram
    class "read_node_label_hetero" {
        +raw_dir: path to raw directory
        +Returns: dict mapping node types to labels
    }
    
    class "read_nodesplitidx_split_hetero" {
        +split_dir: path to split directory
        +Returns: train_dict, valid_dict, test_dict
    }
```

Sources: [ogb/io/read_graph_raw.py:619-630](), [ogb/io/read_graph_raw.py:633-648]()

### Binary File Reading Helper

The `read_npz_dict` function is a helper utility for reading NumPy's NPZ files into a Python dictionary:

```python
def read_npz_dict(path):
    tmp = np.load(path)
    dict = {}
    for key in tmp.keys():
        dict[key] = tmp[key]
    del tmp
    return dict
```

Sources: [ogb/io/read_graph_raw.py:611-617]()

## Molecule Processing Integration

While molecular processing utilities are covered in detail in [Molecule Processing Utilities](#6.3), the `smiles2graph` function deserves mention here as it generates graph representations from molecular SMILES strings:

```mermaid
flowchart LR
    A["SMILES String"] --> B["smiles2graph"]
    B --> C["Graph Dictionary"]
    C --> D["Graph Learning Models"]
    
    subgraph "Graph Dictionary"
        E1["edge_index: Bonds"]
        E2["edge_feat: Bond features"]
        E3["node_feat: Atom features"]
        E4["num_nodes: Number of atoms"]
    end
```

Sources: [ogb/utils/mol.py:12-63]()

## Integration with OGB Components

The graph processing utilities form a crucial bridge between raw data and the OGB's dataset and model components.

```mermaid
flowchart TD
    subgraph "Graph Processing Utilities"
        A1["Raw Graph Reading"]
        A2["Format Conversion"]
        A3["Auxiliary Functions"]
    end
    
    subgraph "Dataset System"
        B1["LinkPropPredDataset"]
        B2["GraphPropPredDataset"]
        B3["NodePropPredDataset"]
    end
    
    subgraph "Model Examples"
        C1["Link Prediction Models"]
        C2["Graph Property Prediction"]
        C3["Node Property Prediction"]
    end
    
    A1 --> A2
    A2 --> B1
    A2 --> B2
    A2 --> B3
    
    B1 --> C1
    B2 --> C2
    B3 --> C3
    
    A3 --> B1
    A3 --> B2
    A3 --> B3
```

Sources: [ogb/io/read_graph_raw.py](), [ogb/io/read_graph_dgl.py](), [ogb/io/read_graph_pyg.py](), [examples/nodeproppred/mag/graph_saint.py:70-75](), [examples/nodeproppred/mag/sampler.py:67-68](), [examples/nodeproppred/mag/cluster_gcn.py:67-68]()

## Usage in Graph Neural Networks

The graph processing utilities enable the preparation of input data for various graph neural network models. Examples from the MAG dataset (ogbn-mag) demonstrate how processed graphs are used in:

1. GraphSAINT sampling (random walk-based sampling)
2. Neighbor sampling
3. Cluster-GCN approaches

A key pattern seen across these examples is the transformation of heterogeneous graphs into a unified representation using the `group_hetero_graph` utility function:

```python
out = group_hetero_graph(data.edge_index_dict, data.num_nodes_dict)
edge_index, edge_type, node_type, local_node_idx, local2global, key2int = out
```

This transformation allows efficient neighborhood sampling across different node and edge types, which is crucial for scaling graph neural networks to large heterogeneous graphs.

Sources: [examples/nodeproppred/mag/graph_saint.py:58-75](), [examples/nodeproppred/mag/sampler.py:57-69](), [examples/nodeproppred/mag/cluster_gcn.py:57-69]()

## Summary

The OGB graph processing utilities provide a comprehensive toolkit for handling graph data across various formats and structures. These utilities support:

1. Reading homogeneous and heterogeneous graphs from CSV and binary files
2. Converting to popular graph neural network library formats (PyG and DGL)
3. Reading node labels and dataset splits
4. Processing molecular data into graph representations
5. Transforming heterogeneous graphs for efficient model training

These components form an essential foundation for the OGB's capabilities in graph machine learning benchmarking and research.

---

# Page: Molecule Processing Utilities

# Molecule Processing Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [examples/nodeproppred/mag/cluster_gcn.py](examples/nodeproppred/mag/cluster_gcn.py)
- [examples/nodeproppred/mag/graph_saint.py](examples/nodeproppred/mag/graph_saint.py)
- [examples/nodeproppred/mag/sampler.py](examples/nodeproppred/mag/sampler.py)
- [ogb/utils/mol.py](ogb/utils/mol.py)

</details>



## Introduction

The Molecule Processing Utilities provide essential functionality for converting molecular structures into graph representations suitable for graph-based machine learning models in the Open Graph Benchmark (OGB). These utilities primarily focus on transforming SMILES (Simplified Molecular Input Line Entry System) strings into graph data structures where atoms are represented as nodes and bonds as edges, complete with appropriate feature vectors.

For information about general graph processing utilities, see [Graph Processing Utilities](#6.2).

Sources: [ogb/utils/mol.py:1-69]()

## Molecular Graph Representation

Molecules naturally lend themselves to graph representations, with atoms serving as nodes and chemical bonds as edges. In OGB, this representation is essential for applying graph neural networks to molecular property prediction tasks.

```mermaid
graph TD
    subgraph "Chemical Representation"
        A["SMILES String"] --> B["RDKit Molecule"]
    end
    
    subgraph "Graph Representation"
        B --> C["Atoms (Nodes)"]
        B --> D["Bonds (Edges)"]
        C --> E["Node Features"]
        D --> F["Edge Features"]
        E --> G["Graph Dictionary"]
        F --> G
    end
    
    G --> H["Machine Learning Models"]
```

Diagram: Conversion Pipeline from SMILES to Graph Representation

Sources: [ogb/utils/mol.py:12-63]()

## Core Functions

### SMILES to Graph Conversion

The `smiles2graph` function is the central utility for converting molecular structures to graph data. It performs the following operations:

1. Converts a SMILES string to an RDKit molecule object
2. Extracts atom features for each atom in the molecule
3. Extracts bond information and features
4. Constructs a graph dictionary with node features, edge indices, and edge features

```mermaid
flowchart TD
    A["smiles2graph Function"] --> B{"Parse SMILES string"}
    B -->|"Success"| C["Create RDKit molecule"]
    B -->|"Invalid SMILES"| Z["Return Error"]
    C --> D["Process Atoms"]
    C --> E["Process Bonds"]
    
    D --> F["Extract atom features"]
    E --> G["Extract bond features"]
    E --> H["Create edge index"]
    
    F --> I["node_feat"]
    G --> J["edge_feat"]
    H --> K["edge_index"]
    
    I --> L["Assemble graph dictionary"]
    J --> L
    K --> L
    
    L --> M["Return graph"]
```

Diagram: Function Flow for SMILES to Graph Conversion

Sources: [ogb/utils/mol.py:12-63]()

### Function Signature and Parameters

```
smiles2graph(smiles_string, removeHs=True, reorder_atoms=False)
```

**Parameters:**
- `smiles_string`: A string containing the SMILES representation of a molecule
- `removeHs`: Boolean flag to determine whether to remove hydrogen atoms (default: True)
- `reorder_atoms`: Boolean flag to reorder atoms according to canonical ranking (default: False)

**Return Value:**
- A dictionary containing the graph representation with keys:
  - `edge_index`: Edge connectivity in COO format [2, num_edges]
  - `edge_feat`: Edge feature matrix [num_edges, num_edge_features]
  - `node_feat`: Node feature matrix [num_nodes, num_node_features]
  - `num_nodes`: Number of nodes in the graph

Sources: [ogb/utils/mol.py:12-63]()

### Atom Reordering

The `ReorderCanonicalRankAtoms` function provides an option to reorder atoms in a molecule according to their canonical ranking, which can be useful for ensuring consistent node ordering in graph representations:

```
ReorderCanonicalRankAtoms(mol)
```

This function:
1. Gets the canonical rank of each atom in the molecule
2. Creates a mapping from rank to atom index
3. Reorders the atoms according to this mapping
4. Returns the reordered molecule and the order used

Sources: [ogb/utils/mol.py:7-10]()

## Feature Extraction

The molecule processing utilities rely on feature extraction functions imported from `ogb.utils.features` to convert atom and bond properties into numerical feature vectors.

### Atom Features

Each atom in a molecule is converted to a feature vector using the `atom_to_feature_vector` function. The features extracted include:

| Feature | Description | Possible Values |
|---------|-------------|----------------|
| Atom Type | Chemical element | C, N, O, F, etc. |
| Degree | Number of bonds | 0, 1, 2, 3, 4, 5 |
| Formal Charge | Electrical charge | -1, 0, 1 |
| Chirality | Stereochemical configuration | R, S, None |
| Hybridization | Orbital hybridization | sp, sp2, sp3 |
| Aromaticity | Whether atom is part of aromatic ring | True, False |
| Number of Hydrogens | Count of attached H atoms | 0, 1, 2, 3, 4 |

Sources: [ogb/utils/mol.py:1-2](), [ogb/utils/mol.py:25-28]()

### Bond Features

Bond features are extracted using the `bond_to_feature_vector` function, capturing:

| Feature | Description | Possible Values |
|---------|-------------|----------------|
| Bond Type | Type of chemical bond | Single, Double, Triple, Aromatic |
| Bond Stereo | Stereochemical configuration | None, Z, E, Cis, Trans |
| Conjugation | Whether bond is conjugated | True, False |

Sources: [ogb/utils/mol.py:1-2](), [ogb/utils/mol.py:31-45]()

## Graph Construction

The conversion process assembles a graph representation with the following components:

```mermaid
graph TD
    A["RDKit Molecule"] --> B["Extract Atom Features"]
    A --> C["Extract Bond Information"]
    
    B --> D["node_feat (numpy array)"]
    
    C --> E["edge_index (COO format)"]
    C --> F["edge_feat (numpy array)"]
    
    D --> G["graph dictionary"]
    E --> G
    F --> G
    
    G --> H["Return Graph"]
```

Diagram: Graph Construction Process

During the graph construction:
1. For every atom, a feature vector is generated and stored in `node_feat`
2. For every bond:
   - Source and target atom indices are stored in `edge_index`
   - Bond features are stored in `edge_feat`
   - Bonds are represented in both directions (i→j and j→i)
3. All data is assembled into a dictionary with standardized keys

Sources: [ogb/utils/mol.py:24-62]()

## Integration with OGB

The molecule processing utilities form a crucial part of the OGB pipeline for molecular datasets:

```mermaid
flowchart LR
    A["SMILES Strings"] --> B["smiles2graph"]
    B --> C["Graph Dictionary"]
    
    subgraph "OGB Dataset Loading"
        C --> D["GraphPropPredDataset"]
        D --> E["Convert to PyG/DGL Format"]
        E --> F["Model Training"]
    end
```

Diagram: Integration with OGB Dataset System

These utilities are particularly important for graph property prediction datasets like ogbg-molhiv, ogbg-molpcba, and ogbg-ppa, which involve molecular graphs.

Sources: [ogb/utils/mol.py:12-63]()

## Example Usage

Below is an example of how to use the `smiles2graph` function to convert a molecule:

```python
from ogb.utils.mol import smiles2graph

# Example SMILES string for aspirin
smiles = "CC(=O)OC1=CC=CC=C1C(=O)O"

# Convert to graph
graph = smiles2graph(smiles)

# Access graph components
node_features = graph['node_feat']
edge_index = graph['edge_index']
edge_features = graph['edge_feat']
num_nodes = graph['num_nodes']
```

The output graph dictionary can be used directly with OGB datasets or converted to PyTorch Geometric or DGL graph objects.

Sources: [ogb/utils/mol.py:66-68]()

## Performance Considerations

When processing large datasets containing many molecules, consider these performance aspects:

- The conversion process is deterministic for a given SMILES string
- Processing is performed on-the-fly and can be cached for repeated use
- For large datasets, the conversion can be pre-computed and stored
- Setting `removeHs=True` (default) reduces graph size by omitting hydrogen atoms
- The `reorder_atoms` parameter can ensure consistent node ordering but adds computational overhead

Sources: [ogb/utils/mol.py:12-63]()