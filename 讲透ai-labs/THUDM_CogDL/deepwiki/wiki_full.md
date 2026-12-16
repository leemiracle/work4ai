# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [cogdl/__init__.py](cogdl/__init__.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/install.rst](docs/source/install.rst)

</details>



This document provides an overview of CogDL, a comprehensive graph deep learning toolkit designed for researchers and developers working with graph-structured data. CogDL enables efficient training and comparison of models for node classification, graph classification, link prediction, and other graph-based machine learning tasks.

For detailed installation instructions, see [Installation and Setup](#1.1). For a hands-on introduction, see [Quick Start](#1.2). For in-depth coverage of specific components, see [Core Concepts](#2), [Datasets](#3), [Models](#4), and [Training and Tasks](#5).

## Purpose and Key Features

CogDL serves as a unified framework for graph deep learning research and applications, built on PyTorch. The toolkit addresses three primary objectives:

- **Efficiency**: Utilizes optimized operators including custom CUDA kernels for sparse matrix operations to accelerate GNN training and reduce GPU memory usage
- **Ease of Use**: Provides simple APIs for running experiments with automatic hyperparameter search capabilities
- **Extensibility**: Offers a modular architecture that allows easy integration of custom datasets, models, and training procedures

Sources: [README.md:14-20](), [docs/source/index.rst:8-14]()

## High-Level Architecture

CogDL follows a layered architecture that separates concerns between user interfaces, orchestration logic, data management, model implementations, and performance optimizations.

### System Architecture Overview

```mermaid
graph TB
    subgraph "User Interface Layer"
        EXP["experiment()"]
        PIPE["pipeline()"]
        CLI["Command Line Interface"]
    end
    
    subgraph "Core Orchestration"
        TRAIN["train() Function"]
        BUILDER["Factory System"]
        TRAINER["Trainer Classes"]
    end
    
    subgraph "Data Management"
        DATASETS["Dataset Implementations"]
        GRAPH["Graph Data Structure"]
        WRAPPERS["Data/Model Wrappers"]
    end
    
    subgraph "Model Layer"
        GNN["Graph Neural Networks"]
        EMB["Embedding Models"]
        SSL["Self-Supervised Models"]
    end
    
    subgraph "Optimization Layer"
        SPMM["Optimized SPMM Operations"]
        LAYERS["Optimized Layers"]
        OPS["Graph Operations"]
    end
    
    EXP --> TRAIN
    PIPE --> BUILDER
    CLI --> TRAIN
    TRAIN --> BUILDER
    TRAIN --> TRAINER
    BUILDER --> DATASETS
    BUILDER --> GNN
    DATASETS --> GRAPH
    GRAPH --> GNN
    GNN --> LAYERS
    LAYERS --> SPMM
```

The architecture enables flexible experimentation through multiple entry points while maintaining consistent data flow and optimization across all components.

Sources: README.md, cogdl/__init__.py:3-4

## Primary Usage Patterns

CogDL supports three main usage patterns, each targeting different user needs and complexity levels.

### API Usage Pattern

```mermaid
graph LR
    subgraph "Simple API Usage"
        USER["User Code"]
        EXP_CALL["experiment(dataset, model)"]
        RESULTS["Results"]
    end
    
    subgraph "Advanced API Usage"
        SEARCH["search_space() Function"]
        AUTOML["AutoML Features"]
        MULTI["Multi-seed Experiments"]
    end
    
    USER --> EXP_CALL
    EXP_CALL --> RESULTS
    USER --> SEARCH
    SEARCH --> AUTOML
    AUTOML --> MULTI
    MULTI --> RESULTS
```

The `experiment` function serves as the primary entry point, supporting both basic usage and advanced features like hyperparameter optimization and multi-configuration experiments.

Sources: [README.md:94-114](), [cogdl/__init__.py:3]()

### Command Line Usage Pattern

For users preferring command-line interfaces, CogDL provides a script-based approach:

```bash
python scripts/train.py --dataset cora --model gcn gat --seed 0 1 2 3 4
```

This pattern supports batch experiments across multiple datasets, models, and random seeds with parallel GPU execution.

Sources: [README.md:117-130]()

## Core Component System

CogDL's modular design centers around several key component types that work together to provide comprehensive graph learning capabilities.

### Component Interaction Flow

```mermaid
graph TD
    subgraph "Configuration Phase"
        ARGS["Argument Processing"]
        CONFIG["Configuration Merging"]
    end
    
    subgraph "Component Factory"
        BUILD_DS["build_dataset()"]
        BUILD_MD["build_model()"]
        REGISTRY["Component Registry"]
    end
    
    subgraph "Execution Framework"
        WRAPPER["Wrapper System"]
        TRAINING["Training Loop"]
        EVALUATION["Evaluation"]
    end
    
    ARGS --> CONFIG
    CONFIG --> BUILD_DS
    CONFIG --> BUILD_MD
    BUILD_DS --> REGISTRY
    BUILD_MD --> REGISTRY
    REGISTRY --> WRAPPER
    WRAPPER --> TRAINING
    TRAINING --> EVALUATION
```

The system uses a factory pattern with string-based component registration, enabling dynamic loading of datasets and models without requiring code changes to the core framework.

Sources: README.md, system architecture diagrams provided

## Dataset and Model Ecosystem

CogDL provides extensive built-in support for common graph learning scenarios while maintaining extensibility for custom use cases.

### Supported Categories

| Category | Examples | Use Cases |
|----------|----------|-----------|
| **Classic Graph Embeddings** | DeepWalk, Node2vec, LINE | Node similarity, graph analysis |
| **Graph Neural Networks** | GCN, GAT, GraphSAGE | Node/graph classification |
| **Self-Supervised Learning** | DGI, GRACE, GraphMAE | Representation learning |
| **Heterogeneous Graphs** | GTN, HAN, Metapath2vec | Multi-type node/edge graphs |
| **Graph Classification** | DiffPool, GIN, InfoGraph | Graph-level predictions |
| **Link Prediction** | CompGCN, RGCN | Knowledge graphs, recommendations |

The framework supports automatic dataset downloading, preprocessing, and caching, with standardized interfaces across all dataset types.

Sources: [README.md:122-124](), system diagrams

## Performance Optimization Features

CogDL includes several performance optimization mechanisms designed to handle large-scale graph data efficiently.

### Optimization Components

```mermaid
graph LR
    subgraph "Memory Optimization"
        SPMM_OPT["Custom SPMM Kernels"]
        EDGE_SOFT["Edge Softmax"]
        SCATTER["Scatter Operations"]
    end
    
    subgraph "Training Acceleration"
        FP16["Mixed Precision Training"]
        BATCH["Efficient Batching"]
        SAMPLE["Graph Sampling"]
    end
    
    subgraph "Third-Party Integration"
        FASTMOE["FastMoE Integration"]
        ACTNN["ActNN Support"]
        JITTOR["Jittor Backend"]
    end
    
    SPMM_OPT --> FP16
    BATCH --> SAMPLE
    FASTMOE --> ACTNN
```

These optimizations are automatically applied when available, requiring no changes to user code while providing significant speedups for GNN training.

Sources: [README.md:18](), [README.md:160-162](), [README.md:28]()

## Extension Points

CogDL's architecture provides clear extension points for researchers and developers to integrate custom components.

### Extensibility Framework

The framework supports custom implementations through:

- **Custom Datasets**: Inherit from base dataset classes and implement required methods
- **Custom Models**: Extend `BaseModel` with task-specific forward passes
- **Custom Training**: Implement custom `DataWrapper` and `ModelWrapper` classes
- **Custom Pipelines**: Create task-specific workflows using the `pipeline` API

Each extension point maintains compatibility with the existing experiment framework and optimization features.

Sources: README.md, architectural patterns from provided diagrams

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/tutorial/results.rst](docs/source/tutorial/results.rst)
- [docs/source/tutorial/training.rst](docs/source/tutorial/training.rst)
- [setup.py](setup.py)

</details>



This document covers the installation process for CogDL, including system requirements, dependencies, installation methods, and verification procedures. CogDL is a comprehensive graph deep learning toolkit that requires specific dependencies for optimal performance.

For information about running your first experiment after installation, see [Quick Start](#1.2). For details about CogDL's architecture and components, see [Overview](#1).

## System Requirements

CogDL supports multiple Python versions and platforms with specific hardware and software prerequisites.

### Python Version Support

CogDL officially supports Python versions as specified in [setup.py:55-59]():

| Python Version | Support Status |
|---------------|----------------|
| Python 3.6    | Supported      |
| Python 3.7    | Supported      |
| Python 3.8    | Supported      |
| Python 3.9    | Supported      |
| Python 3.10   | Supported      |

### Hardware Requirements

- **CPU**: x86_64 architecture recommended
- **Memory**: Minimum 4GB RAM, 8GB+ recommended for large graphs
- **GPU** (Optional): CUDA-compatible GPU for acceleration
- **Storage**: Minimum 2GB free space for installation and datasets

**Installation Workflow**
```mermaid
graph TD
    START["Start Installation"]
    CHECK_PYTHON["Check Python Version\n(3.6-3.10)"]
    CHOOSE_METHOD["Choose Installation Method"]
    PIP_INSTALL["pip install cogdl"]
    SOURCE_INSTALL["Install from Source"]
    
    TORCH_DEPS["Install PyTorch Dependencies\ntorch, torch_scatter, torch_sparse"]
    METIS_SETUP["Setup METIS (Optional)\nfor Graph Partitioning"]
    CORE_DEPS["Install Core Dependencies\nnumpy, networkx, scipy"]
    ML_DEPS["Install ML Dependencies\nscikit_learn, optuna, ogb"]
    
    VERIFY["Verify Installation\nimport cogdl"]
    END["Installation Complete"]
    
    START --> CHECK_PYTHON
    CHECK_PYTHON --> CHOOSE_METHOD
    CHOOSE_METHOD --> PIP_INSTALL
    CHOOSE_METHOD --> SOURCE_INSTALL
    
    PIP_INSTALL --> VERIFY
    SOURCE_INSTALL --> TORCH_DEPS
    TORCH_DEPS --> METIS_SETUP
    METIS_SETUP --> CORE_DEPS
    CORE_DEPS --> ML_DEPS
    ML_DEPS --> VERIFY
    VERIFY --> END
```

Sources: [setup.py:32-123](), [.travis.yml:6-16]()

## Installation Methods

### Method 1: Install from PyPI (Recommended)

The simplest installation method uses pip to install the stable release:

```bash
pip install cogdl
```

This automatically installs core dependencies listed in [setup.py:74-94]().

### Method 2: Install from Source

For development or latest features, install from the GitHub repository:

```bash
git clone https://github.com/THUDM/CogDL.git
cd CogDL
pip install -e .
```

The `-e` flag installs in editable mode for development.

### Method 3: Development Installation

For contributors working on CogDL itself, use the full development setup following the CI process in [.travis.yml:6-16]():

```bash
# Install PyTorch with specific version (example for CPU)
pip install https://download.pytorch.org/whl/cpu/torch-1.7.1%2Bcpu-cp37-cp37m-linux_x86_64.whl

# Install PyTorch Geometric components
pip install https://pytorch-geometric.com/whl/torch-1.7.0+cpu/torch_scatter-2.0.7-cp37-cp37m-linux_x86_64.whl
pip install https://pytorch-geometric.com/whl/torch-1.7.0+cpu/torch_sparse-0.6.9-cp37-cp37m-linux_x86_64.whl

# Setup METIS for graph partitioning (optional)
bash ./scripts/installation/metis.sh
source ./scripts/installation/gcc.sh
pip install metis

# Install documentation dependencies
pip install -r docs/requirements.txt

# Install CogDL in development mode
pip install -e .
```

Sources: [.travis.yml:6-16](), [setup.py:32-123]()

## Core Dependencies

CogDL's dependency structure is organized into several categories, each serving specific functionality within the system.

**Dependency Architecture**
```mermaid
graph TB
    subgraph "Core ML Framework"
        TORCH["torch\nPyTorch Framework"]
        TORCH_GEOM["torch_scatter\ntorch_sparse\nPyTorch Geometric"]
    end
    
    subgraph "Scientific Computing"
        NUMPY["numpy>=1.21\nNumerical Computing"]
        SCIPY["scipy\nScientific Computing"]
        NETWORKX["networkx\nGraph Operations"]
    end
    
    subgraph "Machine Learning"
        SKLEARN["scikit_learn\nML Algorithms"]
        OPTUNA["optuna==2.4.0\nHyperparameter Tuning"]
        OGB["ogb\nGraph Benchmarks"]
    end
    
    subgraph "NLP & Embeddings"
        GENSIM["gensim>=4.0\nWord Embeddings"]
        TRANSFORMERS["transformers\nPretrrained Models"]
        SENTENCEPIECE["sentencepiece\nTokenization"]
    end
    
    subgraph "Utilities & Visualization"
        TQDM["tqdm\nProgress Bars"]
        MATPLOTLIB["matplotlib\nVisualization"]
        TABULATE["tabulate\nTable Formatting"]
        GRAVE["grave\nGraph Visualization"]
    end
    
    subgraph "Performance & Compilation"
        NUMBA["numba\nJIT Compilation"]
        NINJA["ninja\nBuild System"]
        METIS["metis\nGraph Partitioning"]
    end
    
    COGDL["CogDL Package"]
    
    TORCH --> COGDL
    TORCH_GEOM --> COGDL
    NUMPY --> COGDL
    SCIPY --> COGDL
    NETWORKX --> COGDL
    SKLEARN --> COGDL
    OPTUNA --> COGDL
    OGB --> COGDL
    GENSIM --> COGDL
    TRANSFORMERS --> COGDL
    SENTENCEPIECE --> COGDL
    TQDM --> COGDL
    MATPLOTLIB --> COGDL
    TABULATE --> COGDL
    GRAVE --> COGDL
    NUMBA --> COGDL
    NINJA --> COGDL
    METIS --> COGDL
```

Sources: [setup.py:74-94](), [docs/requirements.txt:6-28]()

### Essential Dependencies

The following table describes the role of each core dependency:

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | Latest | Core PyTorch framework for neural networks |
| `numpy` | >=1.21 | Numerical computations and array operations |
| `networkx` | Latest | Graph data structures and algorithms |
| `scipy` | Latest | Scientific computing and sparse matrices |
| `scikit_learn` | Latest | Machine learning utilities and evaluation |
| `optuna` | ==2.4.0 | Hyperparameter optimization framework |
| `ogb` | Latest | Open Graph Benchmark datasets |
| `gensim` | >=4.0 | Word embeddings and topic modeling |

### Optional Dependencies

| Package | Purpose |
|---------|---------|
| `metis` | Graph partitioning for large-scale processing |
| `numba` | JIT compilation for performance optimization |
| `transformers` | Pre-trained language models integration |
| `sentencepiece` | Tokenization for text processing |

Sources: [setup.py:74-94]()

## Platform-Specific Installation

### Linux (Recommended)

Linux provides the most stable experience with full GPU support:

```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install build-essential

# Install CogDL
pip install cogdl
```

### macOS

macOS installation works but may require additional setup for some dependencies:

```bash
# Install Xcode command line tools
xcode-select --install

# Install CogDL
pip install cogdl
```

### Windows

Windows installation requires careful dependency management:

```bash
# Use conda for better Windows compatibility
conda install pytorch -c pytorch
pip install cogdl
```

Sources: [.travis.yml:1-32]()

## Installation Verification

After installation, verify that CogDL is properly installed and functional.

**Verification Process**
```mermaid
graph LR
    IMPORT["import cogdl"]
    CHECK_VERSION["cogdl.__version__"]
    TEST_EXPERIMENT["experiment() function"]
    TEST_DATASET["build_dataset_from_name()"]
    TEST_MODEL["build_model()"]
    SUCCESS["Installation Verified"]
    
    IMPORT --> CHECK_VERSION
    CHECK_VERSION --> TEST_EXPERIMENT
    TEST_EXPERIMENT --> TEST_DATASET
    TEST_DATASET --> TEST_MODEL
    TEST_MODEL --> SUCCESS
```

### Basic Import Test

```python
import cogdl
print(f"CogDL version: {cogdl.__version__}")
```

### Functional Test

```python
from cogdl import experiment
from cogdl.datasets import build_dataset_from_name

# Test dataset loading
dataset = build_dataset_from_name("cora")
print(f"Loaded dataset with {dataset[0].num_nodes} nodes")

# Test experiment function
result = experiment(model="gcn", dataset="cora", epochs=1)
print("Basic functionality verified")
```

### Component Availability Test

```python
# Test core components
from cogdl.models import build_model
from cogdl.layers import GCNLayer
from cogdl.trainers import Trainer

print("All core components available")
```

Sources: [cogdl/__init__.py:34](), [docs/source/tutorial/training.rst:87-88]()

## Troubleshooting

### Common Installation Issues

**PyTorch Compatibility**
- Ensure PyTorch version matches CUDA version if using GPU
- Use CPU-only PyTorch if no GPU is available
- Check [.travis.yml:7-9]() for known working versions

**METIS Installation Failures**
- METIS is optional for most use cases
- Skip METIS installation if it fails: `pip install cogdl --no-deps`
- Install other dependencies manually

**Memory Issues During Installation**
- Use `pip install --no-cache-dir cogdl` to reduce memory usage
- Install dependencies incrementally

**Import Errors**
```python
# Check specific component availability
try:
    from cogdl import experiment
    print("Core functionality available")
except ImportError as e:
    print(f"Import error: {e}")
```

### Environment Variables

Set these environment variables if needed:

```bash
# For METIS library
export METIS_DLL=~/.local/lib/libmetis.so

# For CUDA (if applicable)
export CUDA_HOME=/usr/local/cuda
```

### Development Dependencies

For development work, install additional dependencies from [docs/requirements.txt:1-28]():

```bash
pip install -r docs/requirements.txt
```

This includes documentation tools, testing frameworks, and code formatting utilities.

Sources: [.travis.yml:12-24](), [docs/requirements.txt:1-28](), [setup.py:99-103]()

## Next Steps

After successful installation:

1. **Quick Start**: Follow [Quick Start](#1.2) for your first experiment
2. **Core Concepts**: Learn about CogDL's architecture in [Core Concepts](#2)
3. **Datasets**: Explore available datasets in [Built-in Datasets](#3.1)
4. **Models**: Review model implementations in [Models](#4)

The installation process sets up CogDL's factory system for dynamic component loading, unified trainer for flexible training workflows, and comprehensive dataset and model ecosystem as shown in the system architecture diagrams above.

---

# Page: Quick Start

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [cogdl/__init__.py](cogdl/__init__.py)
- [cogdl/datasets/geom_data.py](cogdl/datasets/geom_data.py)
- [cogdl/datasets/rd2cd_data.py](cogdl/datasets/rd2cd_data.py)
- [cogdl/models/nn/actgcn.py](cogdl/models/nn/actgcn.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/install.rst](docs/source/install.rst)
- [docs/source/quickstart.rst](docs/source/quickstart.rst)
- [tests/datasets/test_geom_data.py](tests/datasets/test_geom_data.py)
- [tests/datasets/test_rd2cd_data.py](tests/datasets/test_rd2cd_data.py)
- [tests/test_options.py](tests/test_options.py)

</details>



This page provides simple examples to get users running their first CogDL experiment quickly. It covers the basic usage patterns of the `experiment()` API and command-line interface for common graph learning tasks. For detailed information about the experiment framework architecture, see [Experiment Framework](#2.2). For task-specific workflows like embedding generation, see [Pipeline System](#2.3).

## Entry Points Overview

CogDL provides three main entry points for running experiments, each targeting different use cases and user preferences.

```mermaid
graph LR
    User["User"] --> API["experiment() API<br/>Python Interface"]
    User --> CLI["scripts/train.py<br/>Command Line"]  
    User --> PIPE["pipeline() API<br/>Task-Specific"]
    
    API --> CORE["Core Training System"]
    CLI --> CORE
    PIPE --> CORE
    
    CORE --> BUILD_DS["build_dataset()"]
    CORE --> BUILD_MODEL["build_model()"]
    CORE --> TRAIN["train() Function"]
```

**Quick Start Entry Points**

| Interface | Use Case | Entry Point |
|-----------|----------|-------------|
| Python API | Interactive experimentation | `experiment()` function |
| Command Line | Batch experiments, scripting | `scripts/train.py` |
| Pipeline | Task-specific workflows | `pipeline()` function |

Sources: [cogdl/__init__.py:3-4](), [README.md:89-140]()

## Basic API Usage

The simplest way to run a graph learning experiment is using the `experiment()` function. This function handles all the complexity of dataset loading, model construction, training, and evaluation.

### Minimal Example

```python
from cogdl import experiment

# Run GCN on Cora dataset with default settings
experiment(dataset="cora", model="gcn")
```

This single line will:
1. Download and process the Cora dataset
2. Initialize a GCN model with default hyperparameters 
3. Train the model for node classification
4. Report test accuracy results

Sources: [README.md:94-98](), [cogdl/__init__.py:3]()

### Parameter Customization

```python
from cogdl import experiment

# Customize hyperparameters
experiment(
    dataset="cora", 
    model="gcn", 
    hidden_size=32, 
    epochs=200,
    lr=0.01,
    dropout=0.5
)
```

### Multiple Models and Seeds

```python
from cogdl import experiment

# Compare multiple models with different random seeds
experiment(
    dataset="cora", 
    model=["gcn", "gat"], 
    seed=[1, 2, 3, 4, 5]
)
```

This will run a 2×5 = 10 total experiments and report aggregated results with standard deviations.

Sources: [README.md:100-104]()

### Hyperparameter Search

```python
from cogdl import experiment

def search_space(trial):
    return {
        "lr": trial.suggest_categorical("lr", [1e-3, 5e-3, 1e-2]),
        "hidden_size": trial.suggest_categorical("hidden_size", [32, 64, 128]),
        "dropout": trial.suggest_uniform("dropout", 0.5, 0.8),
    }

# AutoML hyperparameter optimization
experiment(
    dataset="cora", 
    model="gcn", 
    seed=[1, 2], 
    search_space=search_space
)
```

Sources: [README.md:106-115]()

## Command-Line Usage

For batch experiments and scripting, use the command-line interface via `scripts/train.py`.

### Basic Command Structure

```bash
python scripts/train.py --dataset DATASET --model MODEL [OPTIONS]
```

### Single Experiment

```bash
python scripts/train.py --dataset cora --model gcn
```

### Multiple Models and Datasets

```bash
python scripts/train.py --dataset cora citeseer --model gcn gat --seed 0 1 2 3 4
```

Expected output format:
| Variant | test_acc | val_acc |
|---------|----------|---------|
| ('cora', 'gcn') | 0.8050±0.0047 | 0.7940±0.0063 |
| ('cora', 'gat') | 0.8234±0.0042 | 0.8088±0.0016 |
| ('citeseer', 'gcn') | 0.6938±0.0133 | 0.7108±0.0148 |
| ('citeseer', 'gat') | 0.7098±0.0053 | 0.7244±0.0039 |

### Parallel GPU Execution

```bash
python scripts/train.py --dataset cora --model gcn gat --devices 0 1 --seed 0 1 2 3 4
```

This runs experiments in parallel across GPUs 0 and 1.

Sources: [README.md:117-138](), [docs/source/quickstart.rst:34-74]()

## Experiment Execution Flow

This diagram shows how the high-level APIs connect to the core training system, with specific function and class names from the codebase.

```mermaid
graph TD
    EXP["experiment()"] --> ARGS["get_default_args()"]
    CLI["scripts/train.py"] --> ARGS
    
    ARGS --> BUILD_DS["build_dataset()"]
    ARGS --> BUILD_MODEL["build_model()"] 
    
    BUILD_DS --> FACTORY_DS["SUPPORTED_DATASETS<br/>Registry Lookup"]
    BUILD_MODEL --> FACTORY_MD["SUPPORTED_MODELS<br/>Registry Lookup"]
    
    FACTORY_DS --> DATASET["Dataset Classes<br/>CoraDataset, CiteSeerDataset"]
    FACTORY_MD --> MODEL["Model Classes<br/>GCN, GAT, GraphSAGE"]
    
    DATASET --> GRAPH["Graph Object<br/>x, edge_index, y"]
    MODEL --> WRAPPER["ModelWrapper<br/>SupervisedMW"]
    
    GRAPH --> TRAIN["train() Function"]
    WRAPPER --> TRAIN
    
    TRAIN --> TRAINER["Trainer.run()"]
    TRAINER --> RESULTS["Performance Metrics"]
```

**Key Components by Function**

| Component | File Location | Purpose |
|-----------|---------------|---------|
| `experiment()` | cogdl/__init__.py | Main API entry point |
| `get_default_args()` | cogdl/options.py | Argument processing |
| `build_dataset()` | cogdl/datasets/__init__.py | Dataset factory |
| `build_model()` | cogdl/models/__init__.py | Model factory |
| `train()` | cogdl/experiments/experiment.py | Core training loop |

Sources: [cogdl/__init__.py:3](), [README.md:89-115](), [docs/source/quickstart.rst:6-33]()

## Supported Datasets and Models

### Common Datasets

CogDL supports numerous built-in datasets for different tasks:

| Dataset | Nodes | Task | Usage |
|---------|-------|------|-------|
| cora | 2,708 | Node Classification | `dataset="cora"` |
| citeseer | 3,327 | Node Classification | `dataset="citeseer"` |
| pubmed | 19,717 | Node Classification | `dataset="pubmed"` |
| ppi | 56,944 | Node Classification | `dataset="ppi"` |
| chameleon | 2,277 | Node Classification | `dataset="chameleon"` |
| github | 37,700 | Node Classification | `dataset="github"` |

### Common Models

| Model | Type | Description | Usage |
|-------|------|-------------|-------|
| gcn | GNN | Graph Convolutional Network | `model="gcn"` |
| gat | GNN | Graph Attention Network | `model="gat"` |
| graphsage | GNN | GraphSAGE | `model="graphsage"` |
| deepwalk | Embedding | Random Walk Embedding | `model="deepwalk"` |
| node2vec | Embedding | Biased Random Walk | `model="node2vec"` |

Sources: [tests/datasets/test_geom_data.py:5-68](), [tests/datasets/test_rd2cd_data.py:5-15](), [README.md:121-124]()

## Factory System Architecture

CogDL uses a dynamic factory system to load datasets and models by string identifiers. This enables easy extensibility without modifying core code.

```mermaid
graph TD
    STR_DS["Dataset String<br/>'cora', 'citeseer'"] --> SUPP_DS["SUPPORTED_DATASETS<br/>Registry Dict"]
    STR_MD["Model String<br/>'gcn', 'gat'"] --> SUPP_MD["SUPPORTED_MODELS<br/>Registry Dict"]
    
    SUPP_DS --> BUILD_DS_NAME["build_dataset_from_name()"]
    SUPP_MD --> BUILD_MD["build_model()"]
    
    BUILD_DS_NAME --> IMPORT_DS["importlib.import_module()<br/>Dynamic Import"]
    BUILD_MD --> IMPORT_MD["importlib.import_module()<br/>Dynamic Import"]
    
    IMPORT_DS --> CLASS_DS["Dataset Classes<br/>CoraDataset, CiteSeerDataset"]
    IMPORT_MD --> CLASS_MD["Model Classes<br/>GCN, GAT"]
    
    CLASS_DS --> INSTANCE_DS["Dataset Instance"]
    CLASS_MD --> INSTANCE_MD["Model Instance"]
    
    INSTANCE_DS --> GRAPH["Graph Data<br/>Ready for Training"]
    INSTANCE_MD --> READY["Model Ready<br/>for Training"]
```

**Registry Pattern Implementation**

The factory system maps string identifiers to module paths, then uses Python's `importlib` for dynamic loading:

1. **Registration**: `SUPPORTED_DATASETS["cora"] = "cogdl.datasets.planetoid"`
2. **Dynamic Import**: `importlib.import_module("cogdl.datasets.planetoid")`  
3. **Class Retrieval**: `getattr(module, "CoraDataset")`
4. **Instantiation**: `CoraDataset(args)`

Sources: [cogdl/datasets/geom_data.py:85-150](), [cogdl/datasets/rd2cd_data.py:68-116]()

## Next Steps

Once you've run your first experiment, explore these advanced features:

- **Custom Datasets**: Learn to add your own graph data - see [Custom Datasets](#3.2)
- **Model Customization**: Implement custom GNN architectures - see [Custom Models](#4.7) 
- **Hyperparameter Tuning**: Use AutoML for optimal performance - see [Hyperparameter Optimization](#5.2)
- **Large Scale Training**: Handle big graphs efficiently - see [Data Loading and Sampling](#3.3)

Sources: [README.md:140-227]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [cogdl/__init__.py](cogdl/__init__.py)
- [cogdl/data/data.py](cogdl/data/data.py)
- [cogdl/layers/gcn_layer.py](cogdl/layers/gcn_layer.py)
- [cogdl/models/nn/gat.py](cogdl/models/nn/gat.py)
- [cogdl/models/nn/gcn.py](cogdl/models/nn/gcn.py)
- [cogdl/models/nn/grand.py](cogdl/models/nn/grand.py)
- [cogdl/utils/utils.py](cogdl/utils/utils.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/install.rst](docs/source/install.rst)
- [scripts/train.py](scripts/train.py)
- [tests/tasks/test_node_classification.py](tests/tasks/test_node_classification.py)

</details>



This page introduces the fundamental abstractions and architectural patterns in CogDL. It covers the primary data structures, model patterns, and execution frameworks that form the foundation of the toolkit. For specific implementation details about datasets, see [Datasets](#3). For model implementations, see [Models](#4). For training configuration, see [Training and Tasks](#5).

## Primary Abstractions

CogDL is built around several core abstractions that work together to provide a unified interface for graph deep learning tasks.

### Graph Data Structure

The `Graph` class serves as the primary data container, encapsulating both node features and graph topology. It provides a unified interface for different graph representations and operations.

```mermaid
graph TD
    subgraph "Graph Object"
        GRAPH["Graph"]
        ADJ["Adjacency"]
        FEATURES["Node Features (x)"]
        LABELS["Labels (y)"]
        MASKS["Train/Val/Test Masks"]
        METADATA["Metadata"]
    end
    
    subgraph "Adjacency Representation"
        COO["COO Format<br/>(row, col)"]
        CSR["CSR Format<br/>(row_ptr, col_indices)"]
        WEIGHT["Edge Weights"]
        ATTR["Edge Attributes"]
    end
    
    subgraph "Graph Operations"
        NORM["Normalization<br/>sym_norm(), row_norm()"]
        SAMPLE["Sampling<br/>sample_adj()"]
        CONVERT["Format Conversion<br/>_to_csr()"]
        WALK["Random Walk<br/>random_walk()"]
    end
    
    GRAPH --> ADJ
    GRAPH --> FEATURES
    GRAPH --> LABELS
    GRAPH --> MASKS
    GRAPH --> METADATA
    
    ADJ --> COO
    ADJ --> CSR
    ADJ --> WEIGHT
    ADJ --> ATTR
    
    GRAPH --> NORM
    GRAPH --> SAMPLE
    GRAPH --> CONVERT
    GRAPH --> WALK
```

**Graph Data Structure Components**

| Component | Description | Key Methods |
|-----------|-------------|-------------|
| `Graph` | Main container for graph data | `train()`, `eval()`, `sym_norm()`, `row_norm()` |
| `Adjacency` | Manages edge connectivity and weights | `edge_index`, `get_weight()`, `convert_csr()` |
| Node Features | Feature matrix for nodes | `x`, `num_features` |
| Labels | Target values for supervised learning | `y`, `num_classes` |
| Masks | Train/validation/test splits | `train_mask`, `val_mask`, `test_mask` |

The `Graph` class supports both transductive and inductive learning scenarios through separate adjacency matrices for training and full graphs.

Sources: [cogdl/data/data.py:474-791](), [cogdl/data/data.py:134-452]()

### Model Architecture Pattern

CogDL models follow a consistent architecture pattern based on the `BaseModel` class. This pattern enables modular model construction and standardized interfaces.

```mermaid
graph TD
    subgraph "Model Definition Pattern"
        BASE["BaseModel"]
        CONCRETE["Concrete Model<br/>(GCN, GAT, etc.)"]
        ARGS["add_args()"]
        BUILD["build_model_from_args()"]
        FORWARD["forward()"]
        INIT["__init__()"]
    end
    
    subgraph "Model Components"
        LAYERS["Neural Layers<br/>(GCNLayer, GATLayer)"]
        PARAMS["Model Parameters"]
        CONFIG["Configuration"]
    end
    
    subgraph "Model Lifecycle"
        CREATE["Model Creation"]
        TRAIN["Training"]
        EVAL["Evaluation"]
        PREDICT["Prediction"]
    end
    
    BASE --> CONCRETE
    CONCRETE --> ARGS
    CONCRETE --> BUILD
    CONCRETE --> FORWARD
    CONCRETE --> INIT
    
    CONCRETE --> LAYERS
    CONCRETE --> PARAMS
    CONCRETE --> CONFIG
    
    BUILD --> CREATE
    CREATE --> TRAIN
    TRAIN --> EVAL
    EVAL --> PREDICT
```

**Model Architecture Components**

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `add_args()` | Define model-specific arguments | Static method adding parser arguments |
| `build_model_from_args()` | Factory method for model creation | Class method returning configured instance |
| `__init__()` | Model initialization | Constructor with layers and parameters |
| `forward()` | Forward pass computation | Core model logic with graph input |
| `embed()` | Feature extraction | Optional method for embeddings |
| `predict()` | Prediction interface | Wrapper around forward for inference |

Sources: [cogdl/models/nn/gcn.py:7-78](), [cogdl/models/nn/gat.py:8-107](), [cogdl/models/nn/grand.py:9-130]()

### Experiment Framework

The experiment framework provides high-level APIs for running experiments and applying models to specific tasks.

```mermaid
graph LR
    subgraph "User Interface"
        EXP["experiment()"]
        PIPE["pipeline()"]
        CLI["Command Line<br/>scripts/train.py"]
    end
    
    subgraph "Configuration"
        ARGS["Arguments"]
        DEFAULTS["Default Args"]
        SEARCH["Search Space<br/>(AutoML)"]
    end
    
    subgraph "Execution"
        TRAIN_FUNC["train()"]
        BUILD_DS["build_dataset()"]
        BUILD_MD["build_model()"]
        WRAPPERS["Data/Model Wrappers"]
    end
    
    subgraph "Results"
        METRICS["Performance Metrics"]
        TABLES["Result Tables"]
        MODELS["Trained Models"]
    end
    
    EXP --> ARGS
    PIPE --> ARGS
    CLI --> ARGS
    
    ARGS --> DEFAULTS
    ARGS --> SEARCH
    
    DEFAULTS --> TRAIN_FUNC
    SEARCH --> TRAIN_FUNC
    
    TRAIN_FUNC --> BUILD_DS
    TRAIN_FUNC --> BUILD_MD
    TRAIN_FUNC --> WRAPPERS
    
    WRAPPERS --> METRICS
    METRICS --> TABLES
    METRICS --> MODELS
```

**Experiment Framework APIs**

| API | Purpose | Usage Pattern |
|-----|---------|---------------|
| `experiment()` | Run complete experiments with hyperparameter search | `experiment(dataset="cora", model="gcn")` |
| `pipeline()` | Task-specific workflows (embedding, recommendation) | `pipeline(task="embedding", model="node2vec")` |
| `train()` | Core training function | Called internally by experiment framework |
| Command Line | Script-based execution | `python scripts/train.py --dataset cora --model gcn` |

Sources: [cogdl/__init__.py:1-5](), [scripts/train.py:1-10](), [README.md:94-115]()

## System Architecture

CogDL follows a layered architecture that separates concerns and enables modularity.

```mermaid
graph TB
    subgraph "User Interface Layer"
        EXP_API["experiment()"]
        PIPE_API["pipeline()"]
        CLI_API["Command Line Interface"]
    end
    
    subgraph "Orchestration Layer"
        TRAIN_CORE["train() Function"]
        ARG_PARSER["Argument Processing"]
        FACTORY["Factory System"]
    end
    
    subgraph "Component Layer"
        DATASETS["Dataset Implementations"]
        MODELS["Model Implementations"]
        WRAPPERS["Wrapper Classes"]
    end
    
    subgraph "Data Layer"
        GRAPH_DATA["Graph Data Structure"]
        ADJACENCY["Adjacency Management"]
        FEATURES["Feature Processing"]
    end
    
    subgraph "Computation Layer"
        LAYERS["Neural Network Layers"]
        OPS["Graph Operations"]
        OPTIM["Optimized Kernels"]
    end
    
    EXP_API --> TRAIN_CORE
    PIPE_API --> TRAIN_CORE
    CLI_API --> TRAIN_CORE
    
    TRAIN_CORE --> ARG_PARSER
    TRAIN_CORE --> FACTORY
    
    ARG_PARSER --> DATASETS
    ARG_PARSER --> MODELS
    FACTORY --> WRAPPERS
    
    DATASETS --> GRAPH_DATA
    MODELS --> GRAPH_DATA
    WRAPPERS --> GRAPH_DATA
    
    GRAPH_DATA --> ADJACENCY
    GRAPH_DATA --> FEATURES
    
    MODELS --> LAYERS
    LAYERS --> OPS
    OPS --> OPTIM
```

**Architecture Layer Responsibilities**

| Layer | Components | Responsibilities |
|-------|------------|------------------|
| User Interface | `experiment()`, `pipeline()`, CLI | Entry points, parameter specification |
| Orchestration | `train()`, argument parsing, factories | Workflow coordination, component assembly |
| Component | Datasets, models, wrappers | Domain-specific implementations |
| Data | `Graph`, `Adjacency`, features | Data representation and manipulation |
| Computation | Layers, operations, kernels | Core computation primitives |

Sources: [cogdl/__init__.py:3-4](), [tests/tasks/test_node_classification.py:4-5](), [cogdl/data/data.py:474-791]()

## Key Workflows

### Experiment Execution Flow

The typical workflow from user input to results follows a structured pipeline:

```mermaid
graph TD
    subgraph "Input Processing"
        USER_INPUT["User Input<br/>dataset, model, args"]
        ARG_MERGE["Argument Merging<br/>defaults + custom"]
        VALIDATION["Input Validation"]
    end
    
    subgraph "Component Assembly"
        BUILD_DATASET["build_dataset()"]
        BUILD_MODEL["build_model()"]
        CREATE_WRAPPER["Create Wrappers"]
    end
    
    subgraph "Training Loop"
        INIT_TRAIN["Initialize Training"]
        FORWARD_PASS["Forward Pass"]
        LOSS_COMPUTE["Loss Computation"]
        BACKWARD_PASS["Backward Pass"]
        UPDATE_PARAMS["Parameter Update"]
        EVALUATE["Evaluation"]
    end
    
    subgraph "Result Generation"
        COLLECT_METRICS["Collect Metrics"]
        FORMAT_RESULTS["Format Results"]
        SAVE_MODEL["Save Model/Embeddings"]
    end
    
    USER_INPUT --> ARG_MERGE
    ARG_MERGE --> VALIDATION
    VALIDATION --> BUILD_DATASET
    VALIDATION --> BUILD_MODEL
    
    BUILD_DATASET --> CREATE_WRAPPER
    BUILD_MODEL --> CREATE_WRAPPER
    
    CREATE_WRAPPER --> INIT_TRAIN
    INIT_TRAIN --> FORWARD_PASS
    FORWARD_PASS --> LOSS_COMPUTE
    LOSS_COMPUTE --> BACKWARD_PASS
    BACKWARD_PASS --> UPDATE_PARAMS
    UPDATE_PARAMS --> EVALUATE
    EVALUATE --> FORWARD_PASS
    
    EVALUATE --> COLLECT_METRICS
    COLLECT_METRICS --> FORMAT_RESULTS
    FORMAT_RESULTS --> SAVE_MODEL
```

### Dynamic Component Loading

CogDL uses a registry-based system for dynamic component loading:

```mermaid
graph TD
    subgraph "Registry System"
        DATASET_REG["SUPPORTED_DATASETS"]
        MODEL_REG["SUPPORTED_MODELS"]
        WRAPPER_REG["SUPPORTED_WRAPPERS"]
    end
    
    subgraph "Factory Functions"
        BUILD_DS_NAME["build_dataset_from_name()"]
        BUILD_MODEL["build_model()"]
        FETCH_WRAPPER["fetch_wrapper()"]
    end
    
    subgraph "Dynamic Loading"
        IMPORT_LIB["importlib.import_module()"]
        GET_ATTR["getattr()"]
        INSTANTIATE["Class Instantiation"]
    end
    
    subgraph "Component Instances"
        DATASET_INST["Dataset Instance"]
        MODEL_INST["Model Instance"]
        WRAPPER_INST["Wrapper Instance"]
    end
    
    DATASET_REG --> BUILD_DS_NAME
    MODEL_REG --> BUILD_MODEL
    WRAPPER_REG --> FETCH_WRAPPER
    
    BUILD_DS_NAME --> IMPORT_LIB
    BUILD_MODEL --> IMPORT_LIB
    FETCH_WRAPPER --> IMPORT_LIB
    
    IMPORT_LIB --> GET_ATTR
    GET_ATTR --> INSTANTIATE
    
    INSTANTIATE --> DATASET_INST
    INSTANTIATE --> MODEL_INST
    INSTANTIATE --> WRAPPER_INST
```

**Component Registration Pattern**

Each component type follows a consistent registration pattern:

1. **String Identifier**: Components are registered with string names
2. **Module Path**: Registry maps names to module paths
3. **Dynamic Import**: `importlib.import_module()` loads modules at runtime
4. **Class Retrieval**: `getattr()` extracts the class from the module
5. **Instantiation**: Classes are instantiated with configuration arguments

This pattern enables extensibility without modifying core framework code.

Sources: [cogdl/utils/utils.py:24-34](), [tests/tasks/test_node_classification.py:27-31]()

---

# Page: Graph Data Structure

# Graph Data Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cogdl/data/data.py](cogdl/data/data.py)
- [cogdl/datasets/customized_data.py](cogdl/datasets/customized_data.py)
- [cogdl/layers/gcn_layer.py](cogdl/layers/gcn_layer.py)
- [cogdl/models/nn/gat.py](cogdl/models/nn/gat.py)
- [cogdl/models/nn/gcn.py](cogdl/models/nn/gcn.py)
- [cogdl/models/nn/grand.py](cogdl/models/nn/grand.py)
- [cogdl/utils/utils.py](cogdl/utils/utils.py)
- [docs/source/tutorial/custom_dataset.rst](docs/source/tutorial/custom_dataset.rst)
- [docs/source/tutorial/custom_gnn.rst](docs/source/tutorial/custom_gnn.rst)
- [docs/source/tutorial/graph.rst](docs/source/tutorial/graph.rst)
- [scripts/train.py](scripts/train.py)
- [tests/tasks/test_node_classification.py](tests/tasks/test_node_classification.py)

</details>



This document covers CogDL's core graph data structure implementation, including the `Graph` class, `Adjacency` class, and related sparse matrix operations. The graph data structure serves as the fundamental building block for all graph neural network operations in CogDL.

For information about dataset implementations that produce these graph structures, see [Built-in Datasets](#3.1). For details about how models consume these graph structures, see [Graph Neural Networks](#4.1).

## Core Graph Classes

CogDL's graph representation is built around a hierarchy of classes that manage both node/edge data and efficient sparse matrix operations:

```mermaid
classDiagram
    class BaseGraph {
        +keys : property
        +__getitem__(key)
        +__setitem__(key, value)
        +apply(func, *keys)
        +to(device, *keys)
        +cuda(*keys)
    }
    
    class Adjacency {
        +row : Tensor
        +col : Tensor  
        +row_ptr : Tensor
        +weight : Tensor
        +attr : Tensor
        +num_nodes : int
        +num_edges : int
        +edge_index : property
        +get_weight()
        +sym_norm()
        +row_norm()
        +col_norm()
        +degrees()
        +to_scipy_csr()
        +to_networkx()
    }
    
    class Graph {
        +x : Tensor
        +y : Tensor
        +_adj_full : Adjacency
        +_adj_train : Adjacency
        +_adj : Adjacency
        +edge_index : property
        +edge_weight : property
        +edge_attr : property
        +num_nodes : int
        +num_features : int
        +num_classes : int
        +train()
        +eval()
        +subgraph(node_idx)
        +sample_adj(batch, size)
        +normalize(key)
    }
    
    BaseGraph <|-- Adjacency
    BaseGraph <|-- Graph
    Graph *-- Adjacency : contains
```

**Sources:** [cogdl/data/data.py:23-133](), [cogdl/data/data.py:134-452](), [cogdl/data/data.py:474-950]()

## Graph Representation Formats

CogDL supports two primary sparse matrix representations that are automatically converted between as needed:

### COO (Coordinate) Format
- **Edge Index**: `(row, col)` tensors storing source and target node indices
- **Advantages**: Easy edge addition/removal, simple edge operations
- **Usage**: Input format, edge manipulation operations

### CSR (Compressed Sparse Row) Format  
- **Row Pointer**: `row_ptr` tensor indicating start positions for each row
- **Column Indices**: `col` tensor storing column indices
- **Advantages**: Fast matrix-vector multiplication, efficient neighbor access
- **Usage**: Message passing operations, sampling

```mermaid
graph TD
    subgraph "COO Format"
        COO_ROW["row = [0,1,1,3,4,2]"]
        COO_COL["col = [1,3,3,1,2,1]"] 
        COO_EDGE["edge_index = (row, col)"]
    end
    
    subgraph "CSR Format"
        CSR_PTR["row_ptr = [0,2,3,4,4,5]"]
        CSR_COL["col = [1,3,3,1,2]"]
        CSR_IND["row_indptr, col_indices"]
    end
    
    subgraph "Conversion"
        CONVERT["_to_csr()"]
    end
    
    COO_EDGE --> CONVERT
    CONVERT --> CSR_IND
    
    subgraph "Operations"
        SPMM["spmm() - Fast Message Passing"]
        SAMPLE["sample_adj() - Neighbor Sampling"]
    end
    
    CSR_IND --> SPMM
    CSR_IND --> SAMPLE
```

**Sources:** [cogdl/data/data.py:276-288](), [cogdl/data/data.py:305-344]()

## Node and Edge Data

The `Graph` class stores both structural information (edges) and feature information (node/edge attributes):

| Attribute | Type | Shape | Description |
|-----------|------|-------|-------------|
| `x` | `torch.Tensor` | `[num_nodes, num_features]` | Node feature matrix |
| `y` | `torch.Tensor` | `[num_nodes]` or `[num_nodes, num_classes]` | Node labels |
| `edge_index` | `Tuple[Tensor, Tensor]` | `[2, num_edges]` | Edge indices in COO format |
| `edge_weight` | `torch.Tensor` | `[num_edges]` | Edge weights |
| `edge_attr` | `torch.Tensor` | `[num_edges, num_edge_features]` | Edge feature matrix |
| `row_indptr` | `torch.Tensor` | `[num_nodes + 1]` | CSR row pointers |
| `col_indices` | `torch.Tensor` | `[num_edges]` | CSR column indices |

### Dynamic Properties
The `Graph` class provides computed properties that adapt to the underlying data:

- `num_nodes`: Computed from node features or edge indices [cogdl/data/data.py:740-746]()
- `num_features`: Derived from feature matrix dimensions [cogdl/data/data.py:733-737]()
- `num_classes`: Inferred from label tensor [cogdl/data/data.py:749-751]()
- `num_edges`: Returns total number of edges [cogdl/data/data.py:728-730]()

**Sources:** [cogdl/data/data.py:475-517](), [cogdl/data/data.py:733-751]()

## Graph Operations

CogDL provides a comprehensive set of graph manipulation operations:

### Normalization Operations
```mermaid
graph LR
    subgraph "Normalization Methods"
        SYM["sym_norm()"]
        ROW["row_norm()"] 
        COL["col_norm()"]
    end
    
    subgraph "Matrix Operations"
        SYM_MATH["D^(-1/2) A D^(-1/2)"]
        ROW_MATH["D^(-1) A"]
        COL_MATH["A D^(-1)"]
    end
    
    subgraph "Use Cases"
        GCN_USE["GCN Models"]
        SAGE_USE["GraphSAGE"]
        CUSTOM_USE["Custom Models"]
    end
    
    SYM --> SYM_MATH
    ROW --> ROW_MATH  
    COL --> COL_MATH
    
    SYM_MATH --> GCN_USE
    ROW_MATH --> SAGE_USE
    COL_MATH --> CUSTOM_USE
```

### Structural Operations
- **`add_remaining_self_loops()`**: Adds self-loops to nodes that don't have them [cogdl/data/data.py:534-538]()
- **`remove_self_loops()`**: Removes all self-loop edges [cogdl/data/data.py:544-548]()
- **`subgraph(node_idx)`**: Extracts subgraph containing specified nodes [cogdl/data/data.py:876-910]()
- **`edge_subgraph(edge_idx)`**: Extracts subgraph containing specified edges [cogdl/data/data.py:912-935]()

### Sampling Operations
```mermaid
graph TD
    subgraph "Sampling Methods"
        SAMPLE_ADJ["sample_adj(batch, size)"]
        SUBGRAPH["subgraph(node_idx)"]
        EDGE_SUB["edge_subgraph(edge_idx)"]
    end
    
    subgraph "Sampling Strategies"
        FIXED["Fixed Size Sampling"]
        NEIGHBOR["Neighbor Sampling"]
        CLUSTER["Cluster Sampling"]
    end
    
    subgraph "Output Formats"
        NODES["nodes: Tensor"]
        ADJ_GRAPH["adj_graph: Graph"]
        SUB_GRAPH["sub_graph: Graph"]
    end
    
    SAMPLE_ADJ --> FIXED
    SAMPLE_ADJ --> NEIGHBOR
    FIXED --> NODES
    FIXED --> ADJ_GRAPH
    
    SUBGRAPH --> CLUSTER
    EDGE_SUB --> CLUSTER
    CLUSTER --> SUB_GRAPH
```

**Sources:** [cogdl/data/data.py:550-562](), [cogdl/data/data.py:792-848](), [cogdl/data/data.py:876-935]()

## Sparse Matrix Management

The `Adjacency` class handles efficient sparse matrix operations and format conversions:

### Weight Management
- **`get_weight(indicator=None)`**: Returns edge weights with optional normalization [cogdl/data/data.py:156-173]()
- **`set_weight(weight)`**: Updates edge weights and invalidates cached normalizations [cogdl/data/data.py:150-154]()

### Format Conversion
- **`_to_csr()`**: Converts COO to CSR format with reindexing [cogdl/data/data.py:279-287]()
- **`convert_csr()`**: Public interface for CSR conversion [cogdl/data/data.py:276-277]()

### External Format Support
- **`to_scipy_csr()`**: Exports to SciPy sparse matrix [cogdl/data/data.py:411-422]()
- **`to_networkx(weighted=True)`**: Exports to NetworkX graph [cogdl/data/data.py:424-437]()

**Sources:** [cogdl/data/data.py:150-173](), [cogdl/data/data.py:276-287](), [cogdl/data/data.py:411-437]()

## Training and Evaluation Modes

CogDL supports inductive learning scenarios where different graph structures are used for training and evaluation:

```mermaid
stateDiagram-v2
    [*] --> Initialization
    Initialization --> TrainingMode : graph.train()
    Initialization --> EvaluationMode : graph.eval()
    
    state Initialization {
        [*] --> FullGraph : _adj_full
        [*] --> TrainGraph : _adj_train (optional)
    }
    
    state TrainingMode {
        ActiveAdjacency --> TrainAdjacency : if _adj_train exists
        ActiveAdjacency --> FullAdjacency : if _adj_train is None
    }
    
    state EvaluationMode {
        ActiveAdjacency --> FullAdjacency : always
    }
    
    TrainingMode --> EvaluationMode : graph.eval()
    EvaluationMode --> TrainingMode : graph.train()
```

### Mode-Specific Behavior
- **Training Mode**: Uses `_adj_train` if available, otherwise uses `_adj_full` [cogdl/data/data.py:523-527]()
- **Evaluation Mode**: Always uses `_adj_full` for complete graph structure [cogdl/data/data.py:529-532]()
- **Inductive Learning**: Different adjacency matrices for training/evaluation phases [cogdl/data/data.py:572-573]()

**Sources:** [cogdl/data/data.py:523-532](), [cogdl/data/data.py:572-573]()

## Device Management and Tensor Operations

The graph structure provides unified device management for all contained tensors:

### Device Operations
- **`to(device)`**: Moves all graph tensors to specified device [cogdl/data/data.py:123-128]()
- **`cuda()`**: Moves all tensors to CUDA device [cogdl/data/data.py:130-131]()
- **`device` property**: Returns device of the adjacency matrix [cogdl/data/data.py:691-692]()

### Tensor Operations
- **`apply(func, *keys)`**: Applies function to specified tensor attributes [cogdl/data/data.py:104-115]()
- **`contiguous(*keys)`**: Ensures contiguous memory layout [cogdl/data/data.py:117-121]()

**Sources:** [cogdl/data/data.py:104-131](), [cogdl/data/data.py:691-692]()

## Usage in Model Training

The graph structure integrates seamlessly with CogDL's model ecosystem:

```mermaid
graph TD
    subgraph "Model Forward Pass"
        GRAPH_INPUT["graph: Graph"]
        NORM_STEP["graph.sym_norm()"]
        FEATURE_EXTRACT["x = graph.x"]
        SPMM_OP["spmm(graph, x)"]
        OUTPUT["model output"]
    end
    
    subgraph "Example: GCN Layer"
        GCN_FORWARD["GCNLayer.forward()"]
        LINEAR["linear(x)"]
        MESSAGE_PASS["spmm(graph, support)"]
    end
    
    GRAPH_INPUT --> NORM_STEP
    NORM_STEP --> FEATURE_EXTRACT
    FEATURE_EXTRACT --> SPMM_OP
    SPMM_OP --> OUTPUT
    
    GCN_FORWARD --> LINEAR
    LINEAR --> MESSAGE_PASS
```

### Integration Examples
- **GCN Model**: Applies symmetric normalization before message passing [cogdl/models/nn/gcn.py:66](), [cogdl/models/nn/gcn.py:73]()
- **GAT Model**: Uses graph structure for attention computation [cogdl/models/nn/gat.py:98-100]()
- **Custom Layers**: Access graph via `spmm(graph, features)` operation [cogdl/layers/gcn_layer.py:51-53]()

**Sources:** [cogdl/models/nn/gcn.py:65-77](), [cogdl/models/nn/gat.py:96-103](), [cogdl/layers/gcn_layer.py:51-64]()

---

# Page: Experiment Framework

# Experiment Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [cogdl/__init__.py](cogdl/__init__.py)
- [cogdl/data/dataset.py](cogdl/data/dataset.py)
- [cogdl/datasets/__init__.py](cogdl/datasets/__init__.py)
- [cogdl/experiments.py](cogdl/experiments.py)
- [cogdl/models/__init__.py](cogdl/models/__init__.py)
- [cogdl/options.py](cogdl/options.py)
- [cogdl/trainer/trainer.py](cogdl/trainer/trainer.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/install.rst](docs/source/install.rst)

</details>



The Experiment Framework is CogDL's primary orchestration system for conducting graph deep learning experiments. It provides a unified interface for training, evaluating, and comparing models across different datasets with minimal code. The framework handles dataset loading, model instantiation, training configuration, and result collection through a streamlined API.

This document covers the core experiment execution flow and configuration system. For task-specific workflows like embedding generation, see [Pipeline System](#2.3). For custom dataset creation, see [Custom Datasets](#3.2).

## Core Components

The experiment framework consists of several key components that work together to orchestrate training:

```mermaid
graph TD
    subgraph "User Interface"
        EXPERIMENT_API["experiment()"]
        CLI["Command Line Interface"]
    end
    
    subgraph "Configuration Layer"
        GET_DEFAULT_ARGS["get_default_args()"]
        PARSE_ARGS["parse_args_and_arch()"]
        BEST_CONFIG["set_best_config()"]
    end
    
    subgraph "Factory System"
        BUILD_DATASET["build_dataset()"]
        BUILD_MODEL["build_model()"]
        FETCH_MW["fetch_model_wrapper()"]
        FETCH_DW["fetch_data_wrapper()"]
    end
    
    subgraph "Execution Layer"
        TRAIN_FUNC["train()"]
        TRAINER_CLASS["Trainer"]
        AUTOML["AutoML"]
    end
    
    EXPERIMENT_API --> GET_DEFAULT_ARGS
    CLI --> GET_DEFAULT_ARGS
    GET_DEFAULT_ARGS --> PARSE_ARGS
    PARSE_ARGS --> BEST_CONFIG
    BEST_CONFIG --> BUILD_DATASET
    BEST_CONFIG --> BUILD_MODEL
    BEST_CONFIG --> FETCH_MW
    BEST_CONFIG --> FETCH_DW
    BUILD_DATASET --> TRAIN_FUNC
    BUILD_MODEL --> TRAIN_FUNC
    FETCH_MW --> TRAIN_FUNC
    FETCH_DW --> TRAIN_FUNC
    TRAIN_FUNC --> TRAINER_CLASS
    EXPERIMENT_API --> AUTOML
```

**Experiment Framework Architecture**

The framework provides multiple entry points but converges on a unified execution path through the `train()` function and `Trainer` class.

Sources: [cogdl/experiments.py:1-371](), [cogdl/__init__.py:1-5](), [cogdl/options.py:1-186]()

## Experiment Function

The `experiment()` function serves as the primary API for conducting experiments. It accepts a dataset name, model name, and optional parameters, then orchestrates the entire training process.

### Basic Usage

```python
from cogdl import experiment

# Simple experiment
experiment(dataset="cora", model="gcn")

# With hyperparameters
experiment(dataset="cora", model="gcn", hidden_size=64, epochs=200)

# Multiple models and seeds
experiment(dataset="cora", model=["gcn", "gat"], seed=[1, 2, 3])
```

### Experiment Execution Flow

```mermaid
graph LR
    subgraph "Input Processing"
        USER_INPUT["User Parameters"]
        VALIDATE_INPUT["Input Validation"]
        GEN_VARIANTS["gen_variants()"]
    end
    
    subgraph "Configuration Setup"
        GET_ARGS["get_default_args()"]
        MERGE_CONFIG["Merge User Args"]
        SET_BEST["set_best_config()"]
    end
    
    subgraph "Experiment Execution"
        RAW_EXP["raw_experiment()"]
        AUTO_EXP["auto_experiment()"]
        TRAIN_LOOP["train() per variant"]
    end
    
    subgraph "Result Processing"
        COLLECT_RESULTS["Collect Results"]
        TABULATE["tabulate_results()"]
        OUTPUT["Output Table"]
    end
    
    USER_INPUT --> VALIDATE_INPUT
    VALIDATE_INPUT --> GET_ARGS
    GET_ARGS --> MERGE_CONFIG
    MERGE_CONFIG --> SET_BEST
    SET_BEST --> GEN_VARIANTS
    GEN_VARIANTS --> RAW_EXP
    GEN_VARIANTS --> AUTO_EXP
    RAW_EXP --> TRAIN_LOOP
    AUTO_EXP --> TRAIN_LOOP
    TRAIN_LOOP --> COLLECT_RESULTS
    COLLECT_RESULTS --> TABULATE
    TABULATE --> OUTPUT
```

**Experiment Execution Pipeline**

The execution flow handles both regular experiments and AutoML scenarios with hyperparameter search.

Sources: [cogdl/experiments.py:335-371](), [cogdl/experiments.py:269-300]()

### Function Signature and Parameters

The `experiment()` function accepts the following key parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `dataset` | `str` or `list` | Dataset name(s) to use |
| `model` | `str` or `list` | Model name(s) to train |
| `seed` | `int` or `list` | Random seed(s) for reproducibility |
| `epochs` | `int` | Number of training epochs |
| `lr` | `float` | Learning rate |
| `hidden_size` | `int` | Hidden layer dimensions |
| `search_space` | `function` | AutoML search space definition |

Sources: [cogdl/experiments.py:335-371]()

## Training Function

The `train()` function implements the core training logic for a single experiment configuration. It coordinates dataset loading, model building, wrapper setup, and trainer execution.

### Training Workflow

```mermaid
graph TD
    subgraph "Setup Phase"
        EXTRACT_PARAMS["Extract Parameters"]
        SET_SEED["set_random_seed()"]
        BUILD_DS["build_dataset()"]
        BUILD_MD["build_model()"]
    end
    
    subgraph "Wrapper Configuration"
        FETCH_DW["fetch_data_wrapper()"]
        FETCH_MW["fetch_model_wrapper()"]
        SETUP_DW["Setup DataWrapper"]
        SETUP_MW["Setup ModelWrapper"]
    end
    
    subgraph "Training Execution"
        CREATE_TRAINER["Create Trainer"]
        CONFIG_TRAINER["Configure Trainer"]
        RUN_TRAINER["trainer.run()"]
    end
    
    subgraph "Result Collection"
        COLLECT_METRICS["Collect Metrics"]
        RETURN_RESULTS["Return Results"]
    end
    
    EXTRACT_PARAMS --> SET_SEED
    SET_SEED --> BUILD_DS
    BUILD_DS --> BUILD_MD
    BUILD_MD --> FETCH_DW
    FETCH_DW --> FETCH_MW
    FETCH_MW --> SETUP_DW
    SETUP_DW --> SETUP_MW
    SETUP_MW --> CREATE_TRAINER
    CREATE_TRAINER --> CONFIG_TRAINER
    CONFIG_TRAINER --> RUN_TRAINER
    RUN_TRAINER --> COLLECT_METRICS
    COLLECT_METRICS --> RETURN_RESULTS
```

**Training Function Workflow**

The training function serves as the central coordination point between all framework components.

Sources: [cogdl/experiments.py:92-231]()

### Key Training Steps

1. **Parameter Processing**: Extract and validate individual parameters from lists
2. **Environment Setup**: Set random seeds and device configurations
3. **Component Building**: Dynamically load datasets and models using factory functions
4. **Wrapper Setup**: Create DataWrapper and ModelWrapper instances with appropriate arguments
5. **Trainer Configuration**: Initialize Trainer with optimization and logging settings
6. **Execution**: Run the training loop and collect results

Sources: [cogdl/experiments.py:92-231]()

## Configuration System

The configuration system handles argument parsing, default value setting, and hyperparameter management through a hierarchical approach.

### Argument Processing Pipeline

```mermaid
graph TD
    subgraph "Argument Sources"
        CLI_ARGS["Command Line Arguments"]
        API_KWARGS["API Keyword Arguments"] 
        DEFAULT_CONFIGS["Default Configurations"]
        BEST_CONFIGS["Best Known Configs"]
    end
    
    subgraph "Processing Steps"
        GET_PARSER["get_training_parser()"]
        PARSE_KNOWN["parse_known_args()"]
        ADD_SPECIFIC["Add Model/Dataset Args"]
        PARSE_FINAL["Final parse_args()"]
        MERGE_CONFIGS["Merge All Sources"]
    end
    
    subgraph "Output"
        FINAL_ARGS["Final Args Object"]
    end
    
    CLI_ARGS --> GET_PARSER
    API_KWARGS --> GET_PARSER
    GET_PARSER --> PARSE_KNOWN
    PARSE_KNOWN --> ADD_SPECIFIC
    ADD_SPECIFIC --> PARSE_FINAL
    PARSE_FINAL --> MERGE_CONFIGS
    DEFAULT_CONFIGS --> MERGE_CONFIGS
    BEST_CONFIGS --> MERGE_CONFIGS
    MERGE_CONFIGS --> FINAL_ARGS
```

**Configuration Processing Pipeline**

The system uses a two-pass parsing approach to handle model-specific and dataset-specific arguments.

Sources: [cogdl/options.py:121-139](), [cogdl/options.py:149-186]()

### Argument Categories

| Category | Description | Example Arguments |
|----------|-------------|------------------|
| **General** | Core training parameters | `epochs`, `lr`, `seed`, `devices` |
| **Model-Specific** | Parameters added by model classes | `hidden_size`, `num_layers`, `dropout` |
| **Dataset-Specific** | Parameters added by dataset classes | `split`, `data_path` |
| **Wrapper-Specific** | Parameters for data/model wrappers | `batch_size`, `num_workers` |
| **System** | Infrastructure settings | `cpu`, `distributed`, `fp16` |

Sources: [cogdl/options.py:13-58]()

## Factory System

The factory system enables dynamic loading of datasets and models using string identifiers mapped to module paths. This design supports extensibility without modifying core framework code.

### Dataset Factory

```mermaid
graph LR
    subgraph "Dataset Registry"
        SUPPORTED_DS["SUPPORTED_DATASETS"]
        DS_MAPPING["String -> Module Path"]
    end
    
    subgraph "Loading Process"
        BUILD_DS_NAME["build_dataset_from_name()"]
        IMPORTLIB["importlib.import_module()"]
        GETATTR["getattr(module, class_name)"]
        INSTANTIATE["Class Instantiation"]
    end
    
    subgraph "Dataset Classes"
        PLANETOID["CoraDataset, CiteSeerDataset"]
        OGB["OGBArxivDataset, OGBProductsDataset"]
        CUSTOM["Custom Dataset Classes"]
    end
    
    SUPPORTED_DS --> DS_MAPPING
    DS_MAPPING --> BUILD_DS_NAME
    BUILD_DS_NAME --> IMPORTLIB
    IMPORTLIB --> GETATTR
    GETATTR --> INSTANTIATE
    INSTANTIATE --> PLANETOID
    INSTANTIATE --> OGB
    INSTANTIATE --> CUSTOM
```

**Dataset Factory System**

The factory uses Python's importlib to dynamically load dataset classes at runtime.

Sources: [cogdl/datasets/__init__.py:41-94](), [cogdl/datasets/__init__.py:118-223]()

### Model Factory

The model factory follows the same pattern as the dataset factory, mapping model names to implementation classes:

```python
SUPPORTED_MODELS = {
    "gcn": "cogdl.models.nn.gcn.GCN",
    "gat": "cogdl.models.nn.gat.GAT", 
    "graphsage": "cogdl.models.nn.graphsage.Graphsage",
    # ... more models
}
```

The `build_model()` function loads models using the same importlib pattern and calls `build_model_from_args()` on the loaded class.

Sources: [cogdl/models/__init__.py:33-44](), [cogdl/models/__init__.py:46-121]()

## AutoML Integration

The framework includes built-in hyperparameter optimization through Optuna integration, enabling automated hyperparameter search.

### AutoML Workflow

```mermaid
graph TD
    subgraph "AutoML Setup"
        SEARCH_SPACE["define search_space()"]
        AUTOML_INIT["AutoML.__init__()"]
        CREATE_STUDY["optuna.create_study()"]
    end
    
    subgraph "Optimization Loop"
        SUGGEST_PARAMS["trial.suggest_*()"]
        MERGE_PARAMS["Merge with defaults"]
        RUN_EXPERIMENT["raw_experiment()"]
        EXTRACT_METRIC["Extract validation metric"]
        UPDATE_BEST["Update best parameters"]
    end
    
    subgraph "Result Collection"
        BEST_PARAMS["Best Parameters"]
        BEST_RESULTS["Best Results"]
        FINAL_OUTPUT["Final Output"]
    end
    
    SEARCH_SPACE --> AUTOML_INIT
    AUTOML_INIT --> CREATE_STUDY
    CREATE_STUDY --> SUGGEST_PARAMS
    SUGGEST_PARAMS --> MERGE_PARAMS
    MERGE_PARAMS --> RUN_EXPERIMENT
    RUN_EXPERIMENT --> EXTRACT_METRIC
    EXTRACT_METRIC --> UPDATE_BEST
    UPDATE_BEST --> SUGGEST_PARAMS
    UPDATE_BEST --> BEST_PARAMS
    BEST_PARAMS --> BEST_RESULTS
    BEST_RESULTS --> FINAL_OUTPUT
```

**AutoML Hyperparameter Optimization Flow**

The AutoML system runs multiple experiments with different hyperparameter combinations to find optimal settings.

Sources: [cogdl/experiments.py:25-77](), [cogdl/experiments.py:302-317]()

### Search Space Definition

Users can define custom search spaces for hyperparameter optimization:

```python
def search_space(trial):
    return {
        "lr": trial.suggest_categorical("lr", [1e-3, 5e-3, 1e-2]),
        "hidden_size": trial.suggest_categorical("hidden_size", [32, 64, 128]),
        "dropout": trial.suggest_uniform("dropout", 0.5, 0.8),
    }

experiment(dataset="cora", model="gcn", search_space=search_space)
```

The framework includes a default search space that covers common hyperparameters across different model types.

Sources: [cogdl/experiments.py:319-333]()

## Trainer Integration

The experiment framework delegates actual training execution to the `Trainer` class, which handles the training loop, evaluation, checkpointing, and distributed training.

### Trainer Configuration

The `train()` function configures the Trainer with parameters extracted from the parsed arguments:

| Configuration | Source | Purpose |
|---------------|--------|---------|
| `epochs` | `args.epochs` | Training duration |
| `device_ids` | `args.devices` | GPU allocation |
| `checkpoint_path` | `args.checkpoint_path` | Model saving |
| `distributed` | `args.distributed` | Multi-GPU training |
| `patience` | `args.patience` | Early stopping |
| `fp16` | `args.fp16` | Mixed precision |

Sources: [cogdl/experiments.py:202-225]()

### Training Execution

The Trainer handles the core training loop including:
- Model wrapper and data wrapper coordination
- Optimizer setup and learning rate scheduling
- Validation and early stopping
- Checkpoint saving and loading
- Distributed training synchronization

For detailed information about the training process, see the Trainer implementation at [cogdl/trainer/trainer.py:183-563]().

## Multi-Experiment Support

The framework supports running multiple experiments in parallel across different configurations, datasets, models, and random seeds.

### Variant Generation

```mermaid
graph LR
    subgraph "Input Lists"
        DATASETS["['cora', 'citeseer']"]
        MODELS["['gcn', 'gat']"] 
        SEEDS["[1, 2, 3]"]
        SPLITS["[0]"]
    end
    
    subgraph "Cartesian Product"
        GEN_VARIANTS["gen_variants()"]
        VARIANTS["List of (dataset, model, seed, split) tuples"]
    end
    
    subgraph "Execution"
        VARIANT_ARGS["variant_args_generator()"]
        PARALLEL_TRAIN["Parallel train() calls"]
        COLLECT_RESULTS["Results collection"]
    end
    
    DATASETS --> GEN_VARIANTS
    MODELS --> GEN_VARIANTS
    SEEDS --> GEN_VARIANTS
    SPLITS --> GEN_VARIANTS
    GEN_VARIANTS --> VARIANTS
    VARIANTS --> VARIANT_ARGS
    VARIANT_ARGS --> PARALLEL_TRAIN
    PARALLEL_TRAIN --> COLLECT_RESULTS
```

**Multi-Experiment Variant Generation**

The system generates all combinations of provided parameters and executes them in parallel when multiple GPUs are available.

Sources: [cogdl/experiments.py:233-243](), [cogdl/experiments.py:269-300]()

### Parallel Execution

For multi-GPU setups, experiments are distributed across available devices using Python's multiprocessing:

```python
# Parallel execution across multiple GPUs
experiment(dataset=["cora", "citeseer"], model=["gcn", "gat"], devices=[0, 1, 2, 3])
```

Each process handles a subset of experiment variants, with results collected and aggregated at the end.

Sources: [cogdl/experiments.py:277-295]()

---

# Page: Pipeline System

# Pipeline System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cogdl/models/nn/dgi.py](cogdl/models/nn/dgi.py)
- [cogdl/models/nn/mvgrl.py](cogdl/models/nn/mvgrl.py)
- [cogdl/pipelines.py](cogdl/pipelines.py)
- [tests/models/ssl/test_generative_models.py](tests/models/ssl/test_generative_models.py)
- [tests/test_pipelines.py](tests/test_pipelines.py)

</details>



The Pipeline System provides a high-level, task-specific API for common graph machine learning workflows in CogDL. It offers pre-configured pipelines for dataset analysis, embedding generation, visualization, and specialized tasks like recommendation systems and OAG-BERT inference. This system is designed for users who want to quickly perform specific tasks without setting up full training experiments.

For general model training and experimentation, see [Experiment Framework](#2.2). For working with graph data structures directly, see [Graph Data Structure](#2.1).

## Architecture Overview

The Pipeline System follows a factory pattern where string identifiers are mapped to specific pipeline implementations. Each pipeline encapsulates a complete workflow from data preprocessing to result generation.

### Pipeline Class Hierarchy

```mermaid
classDiagram
    class Pipeline {
        +string app
        +dict kwargs
        +__init__(app, **kwargs)
        +__call__(**kwargs)*
    }
    
    class DatasetPipeline {
        +__call__(dataset, **kwargs)
        +_call(dataset, **kwargs)*
    }
    
    class DatasetStatsPipeline {
        +_call(dataset, **kwargs)
        +tabulate_stats()
    }
    
    class DatasetVisualPipeline {
        +_call(dataset, seed, depth, **kwargs)
        +create_ego_network()
        +save_visualization()
    }
    
    class GenerateEmbeddingPipeline {
        +string method_type
        +args
        +__call__(edge_index, x, edge_weight)
        +handle_emb_models()
        +handle_gnn_models()
    }
    
    class OAGBertInferencePipepline {
        +tokenizer
        +bert_model
        +__call__(sequence, **kwargs)
    }
    
    class RecommendationPipepline {
        +dataset
        +model
        +user_emb
        +item_emb
        +__call__(user_batch, **kwargs)
    }
    
    Pipeline <|-- DatasetPipeline
    Pipeline <|-- OAGBertInferencePipepline
    Pipeline <|-- GenerateEmbeddingPipeline
    Pipeline <|-- RecommendationPipepline
    DatasetPipeline <|-- DatasetStatsPipeline
    DatasetPipeline <|-- DatasetVisualPipeline
```

Sources: [cogdl/pipelines.py:20-275]()

### Pipeline Factory System

```mermaid
graph TB
    subgraph "Pipeline Registry"
        SUPPORTED_APPS["SUPPORTED_APPS<br/>{'dataset-stats': {...}, 'dataset-visual': {...}, ...}"]
    end
    
    subgraph "Factory Function"
        pipeline_func["pipeline(app, **kwargs)"]
        check_app["check_app(app)"]
    end
    
    subgraph "Pipeline Creation"
        task_class["task_class = targeted_app['impl']"]
        default_args["default_args = targeted_app['default']"]
        instantiate["task_class(app=app, **merged_args)"]
    end
    
    subgraph "Pipeline Instances"
        DatasetStatsPipeline_inst["DatasetStatsPipeline Instance"]
        DatasetVisualPipeline_inst["DatasetVisualPipeline Instance"]
        GenerateEmbeddingPipeline_inst["GenerateEmbeddingPipeline Instance"]
        OAGBertInferencePipepline_inst["OAGBertInferencePipepline Instance"]
        RecommendationPipepline_inst["RecommendationPipepline Instance"]
    end
    
    pipeline_func --> check_app
    check_app --> SUPPORTED_APPS
    SUPPORTED_APPS --> task_class
    SUPPORTED_APPS --> default_args
    task_class --> instantiate
    default_args --> instantiate
    
    instantiate --> DatasetStatsPipeline_inst
    instantiate --> DatasetVisualPipeline_inst
    instantiate --> GenerateEmbeddingPipeline_inst
    instantiate --> OAGBertInferencePipepline_inst
    instantiate --> RecommendationPipepline_inst
```

Sources: [cogdl/pipelines.py:277-300]()

## Pipeline Types

### Dataset Analysis Pipelines

#### DatasetStatsPipeline
Generates statistical summaries of datasets including node count, edge count, feature dimensions, and class information.

| Feature | Implementation |
|---------|----------------|
| **Purpose** | Dataset statistics analysis |
| **Input** | Dataset name(s) |
| **Output** | Tabulated statistics |
| **Key Methods** | `_call()` method with tabulate formatting |

**Usage Example:**
```python
stats = pipeline("dataset-stats")
outputs = stats("cora")
# Returns: [("cora", 2708, 10556, 1433, 7, 140)]
```

#### DatasetVisualPipeline
Creates network visualizations using ego network sampling and graph plotting.

| Feature | Implementation |
|---------|----------------|
| **Purpose** | Graph visualization |
| **Input** | Dataset name, seed node, depth |
| **Output** | PNG visualization file |
| **Key Methods** | BFS ego network sampling, NetworkX integration |

**Visualization Process:**
```mermaid
graph LR
    subgraph "Data Loading"
        dataset_name["Dataset Name"] --> build_dataset["build_dataset_from_name()"]
        build_dataset --> graph_data["Graph Data"]
    end
    
    subgraph "Ego Network Sampling"
        graph_data --> networkx_graph["NetworkX Graph Creation"]
        networkx_graph --> bfs_sampling["BFS Sampling from Seed"]
        bfs_sampling --> ego_network["Ego Network Subgraph"]
    end
    
    subgraph "Visualization"
        ego_network --> color_mapping["Color/Size Mapping by Distance"]
        color_mapping --> plot_network["plot_network() with grave"]
        plot_network --> save_png["Save PNG File"]
    end
```

Sources: [cogdl/pipelines.py:75-121]()

### Embedding Generation Pipeline

The `GenerateEmbeddingPipeline` supports both traditional embedding methods and GNN-based approaches.

#### Supported Models

| Model Type | Models | Input Requirements |
|------------|--------|--------------------|
| **Embedding Models** | prone, netmf, netsmf, deepwalk, line, node2vec, hope, sdne, grarep, dngr, spectral | Edge index, optional edge weights |
| **GNN Models** | dgi, mvgrl, grace, unsup_graphsage | Edge index, node features, num_features |

#### Execution Flow

```mermaid
graph TD
    subgraph "Initialization"
        model_type["Determine Model Type<br/>(emb vs gnn)"]
        get_args["get_default_args()"]
        setup_params["Setup Parameters"]
    end
    
    subgraph "Embedding Models Path"
        build_graph_emb["Build Graph Object"]
        build_model_emb["build_model(args)"]
        generate_emb["model(data)"]
    end
    
    subgraph "GNN Models Path"
        build_graph_gnn["Build Graph with Features"]
        save_temp_data["Save Temporary Data"]
        create_dataset["Create NodeDataset"]
        train_model["train(args)"]
        extract_embeddings["model.embed(data)"]
    end
    
    model_type --> get_args
    get_args --> setup_params
    
    setup_params --> build_graph_emb
    build_graph_emb --> build_model_emb
    build_model_emb --> generate_emb
    
    setup_params --> build_graph_gnn
    build_graph_gnn --> save_temp_data
    save_temp_data --> create_dataset
    create_dataset --> train_model
    train_model --> extract_embeddings
```

Sources: [cogdl/pipelines.py:140-209]()

### OAG-BERT Inference Pipeline

Provides text processing capabilities using OAG-BERT models for academic text understanding.

```mermaid
graph LR
    subgraph "Model Loading"
        model_spec["Model Specification<br/>(e.g., 'oagbert-v1')"]
        load_oagbert["oagbert(model, load_weights)"]
        tokenizer["Tokenizer"]
        bert_model["BERT Model"]
    end
    
    subgraph "Inference"
        text_input["Text Input"]
        tokenize["tokenizer(sequence)"]
        bert_forward["bert_model(**tokens)"]
        outputs["Model Outputs"]
    end
    
    model_spec --> load_oagbert
    load_oagbert --> tokenizer
    load_oagbert --> bert_model
    
    text_input --> tokenize
    tokenize --> bert_forward
    bert_forward --> outputs
```

Sources: [cogdl/pipelines.py:123-138]()

### Recommendation Pipeline

Implements recommendation systems using graph-based collaborative filtering models.

#### Architecture

```mermaid
graph TB
    subgraph "Data Preparation"
        input_data["Recommendation Data<br/>(user-item interactions)"]
        build_rec_data["build_recommendation_data()"]
        create_dataset["Create NodeDataset"]
    end
    
    subgraph "Model Setup"
        get_default_args_rec["get_default_args(task='recommendation')"]
        build_model_rec["build_model(args)"]
        generate_embeddings["model.generate()"]
        user_emb["User Embeddings"]
        item_emb["Item Embeddings"]
    end
    
    subgraph "Inference"
        user_batch["User Batch"]
        batch_item_scoring["Batch Item Scoring"]
        topk_selection["Top-K Selection"]
        recommendation_results["Recommendation Results"]
    end
    
    input_data --> build_rec_data
    build_rec_data --> create_dataset
    create_dataset --> get_default_args_rec
    get_default_args_rec --> build_model_rec
    build_model_rec --> generate_embeddings
    generate_embeddings --> user_emb
    generate_embeddings --> item_emb
    
    user_batch --> batch_item_scoring
    user_emb --> batch_item_scoring
    item_emb --> batch_item_scoring
    batch_item_scoring --> topk_selection
    topk_selection --> recommendation_results
```

Sources: [cogdl/pipelines.py:211-275]()

## Pipeline Registry and Factory

The `SUPPORTED_APPS` registry maps application names to pipeline implementations and default configurations.

### Registry Structure

```python
SUPPORTED_APPS = {
    "dataset-stats": {"impl": DatasetStatsPipeline, "default": {"dataset": "cora"}},
    "dataset-visual": {"impl": DatasetVisualPipeline, "default": {"dataset": "cora"}},
    "oagbert": {"impl": OAGBertInferencePipepline, "default": {"model": "oagbert-v1"}},
    "generate-emb": {"impl": GenerateEmbeddingPipeline, "default": {"model": "prone"}},
    "recommendation": {"impl": RecommendationPipepline, "default": {"model": "lightgcn"}},
}
```

### Factory Function Workflow

```mermaid
graph TD
    subgraph "Input Processing"
        app_name["App Name<br/>(e.g., 'dataset-stats')"]
        user_kwargs["User Kwargs"]
    end
    
    subgraph "Registry Lookup"
        check_app_func["check_app(app)"]
        lookup_registry["SUPPORTED_APPS[app]"]
        get_impl["targeted_app['impl']"]
        get_defaults["targeted_app['default']"]
    end
    
    subgraph "Configuration Merging"
        copy_defaults["default_args.copy()"]
        merge_kwargs["default_args.update(kwargs)"]
        final_config["Final Configuration"]
    end
    
    subgraph "Instantiation"
        create_instance["task_class(app=app, **final_config)"]
        pipeline_instance["Pipeline Instance"]
    end
    
    app_name --> check_app_func
    user_kwargs --> merge_kwargs
    check_app_func --> lookup_registry
    lookup_registry --> get_impl
    lookup_registry --> get_defaults
    get_defaults --> copy_defaults
    copy_defaults --> merge_kwargs
    merge_kwargs --> final_config
    get_impl --> create_instance
    final_config --> create_instance
    create_instance --> pipeline_instance
```

Sources: [cogdl/pipelines.py:286-300]()

## Usage Patterns

### Basic Pipeline Usage

```python
# Dataset statistics
stats_pipeline = pipeline("dataset-stats")
results = stats_pipeline("cora")

# Dataset visualization  
visual_pipeline = pipeline("dataset-visual")
visual_pipeline("cora", seed=0, depth=3)

# Embedding generation
emb_pipeline = pipeline("generate-emb", model="prone")
embeddings = emb_pipeline(edge_index)

# OAG-BERT inference
bert_pipeline = pipeline("oagbert", model="oagbert-v1")
outputs = bert_pipeline("Academic text for processing")
```

### Advanced Configuration

```python
# Custom embedding generation with GNN
gnn_pipeline = pipeline(
    "generate-emb", 
    model="mvgrl",
    num_features=1433,
    hidden_size=128,
    epochs=100
)
embeddings = gnn_pipeline(edge_index, x=node_features)

# Custom recommendation system
rec_pipeline = pipeline(
    "recommendation",
    model="lightgcn", 
    data=interaction_data,
    epochs=50,
    batch_size=1024
)
recommendations = rec_pipeline([user_id], topk=10)
```

### Error Handling and Validation

The pipeline system includes validation through the `check_app()` function that ensures only supported pipeline types are instantiated.

```python
def check_app(app: str):
    if app in SUPPORTED_APPS:
        targeted_app = SUPPORTED_APPS[app]
        return targeted_app
    raise KeyError("Unknown app {}, available apps are {}".format(app, list(SUPPORTED_APPS.keys())))
```

Sources: [cogdl/pipelines.py:286-291](), [tests/test_pipelines.py:1-63]()

## Implementation Details

### Base Pipeline Class

The `Pipeline` base class provides the interface contract that all pipelines must implement:

- `__init__(app: str, **kwargs)`: Initialize with application name and configuration
- `__call__(**kwargs)`: Execute the pipeline (must be implemented by subclasses)

### DatasetPipeline Abstraction

The `DatasetPipeline` class provides common functionality for dataset-related pipelines:
- Handles both single dataset names and lists of dataset names
- Delegates to `_call()` method for actual implementation
- Standardizes dataset parameter handling

### Model Integration

Pipelines integrate with CogDL's model system through:
- `build_model()` for model instantiation
- `get_default_args()` for configuration setup
- `train()` function for GNN model training
- Direct model invocation for embedding generation

Sources: [cogdl/pipelines.py:20-38]()

---

# Page: Datasets

# Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cogdl/data/dataset.py](cogdl/data/dataset.py)
- [cogdl/datasets/__init__.py](cogdl/datasets/__init__.py)
- [cogdl/datasets/gatne.py](cogdl/datasets/gatne.py)
- [cogdl/datasets/gcc_data.py](cogdl/datasets/gcc_data.py)
- [cogdl/datasets/gtn_data.py](cogdl/datasets/gtn_data.py)
- [cogdl/datasets/han_data.py](cogdl/datasets/han_data.py)
- [cogdl/datasets/kg_data.py](cogdl/datasets/kg_data.py)
- [cogdl/datasets/matlab_matrix.py](cogdl/datasets/matlab_matrix.py)
- [cogdl/datasets/planetoid_data.py](cogdl/datasets/planetoid_data.py)
- [cogdl/datasets/saint_data.py](cogdl/datasets/saint_data.py)
- [cogdl/datasets/tu_data.py](cogdl/datasets/tu_data.py)
- [cogdl/experiments.py](cogdl/experiments.py)
- [cogdl/models/__init__.py](cogdl/models/__init__.py)
- [cogdl/models/nn/pprgo.py](cogdl/models/nn/pprgo.py)
- [cogdl/options.py](cogdl/options.py)
- [cogdl/trainer/trainer.py](cogdl/trainer/trainer.py)
- [cogdl/utils/evaluator.py](cogdl/utils/evaluator.py)
- [tests/datasets/test_saint_data.py](tests/datasets/test_saint_data.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This document covers CogDL's comprehensive dataset ecosystem, including the dataset registry system, factory methods for dynamic loading, base dataset interfaces, and the wide variety of pre-implemented datasets. This page focuses on how datasets are organized, loaded, and processed within the CogDL framework.

For information about the Graph data structure that datasets produce, see [Core Concepts > Graph Data Structure](#2.1). For details about custom dataset implementation, see [Custom Datasets](#3.2).

## Dataset Architecture Overview

CogDL's dataset system is built around a registry-based factory pattern that enables dynamic loading of datasets by name. The architecture consists of three main layers: the registry system, base dataset classes, and concrete dataset implementations.

**Dataset System Architecture**
```mermaid
graph TB
    subgraph "Registry Layer"
        REGISTRY["SUPPORTED_DATASETS<br/>Registry Dictionary"]
        BUILD_DATASET["build_dataset()"]
        BUILD_FROM_NAME["build_dataset_from_name()"]
    end
    
    subgraph "Base Classes"
        DATASET["Dataset<br/>Base Class"]
        MULTI_DATASET["MultiGraphDataset<br/>Multi-Graph Base"]
    end
    
    subgraph "Concrete Implementations"
        PLANETOID["Planetoid Datasets<br/>Cora, CiteSeer, PubMed"]
        SAINT["SAINT Datasets<br/>Yelp, Amazon, Flickr"]
        TU["TU Datasets<br/>MUTAG, IMDB-BINARY"]
        GTN["GTN Datasets<br/>ACM, DBLP, IMDB"]
        KG["Knowledge Graph<br/>FB15K, WN18"]
        MATLAB["Matlab Matrix<br/>Blogcatalog, Wikipedia"]
    end
    
    subgraph "Data Processing"
        DOWNLOAD["download()"]
        PROCESS["process()"]
        CACHE["Processed Cache<br/>.pt files"]
    end
    
    REGISTRY --> BUILD_FROM_NAME
    BUILD_FROM_NAME --> BUILD_DATASET
    BUILD_DATASET --> DATASET
    BUILD_DATASET --> MULTI_DATASET
    
    DATASET --> PLANETOID
    DATASET --> SAINT
    DATASET --> GTN
    DATASET --> KG
    DATASET --> MATLAB
    
    MULTI_DATASET --> TU
    
    PLANETOID --> DOWNLOAD
    SAINT --> DOWNLOAD
    TU --> DOWNLOAD
    GTN --> DOWNLOAD
    KG --> DOWNLOAD
    MATLAB --> DOWNLOAD
    
    DOWNLOAD --> PROCESS
    PROCESS --> CACHE
```

Sources: [cogdl/datasets/__init__.py:1-223](), [cogdl/data/dataset.py:24-273]()

## Dataset Registry and Factory System

The dataset registry system uses the `SUPPORTED_DATASETS` dictionary to map dataset names to their implementation module paths. This enables dynamic loading without requiring imports of all dataset classes at startup.

**Dataset Registry System**
```mermaid
graph LR
    subgraph "Registry Dictionary"
        CORA['"cora"<br/>"cogdl.datasets.planetoid_data.CoraDataset"']
        CITESEER['"citeseer"<br/>"cogdl.datasets.planetoid_data.CiteSeerDataset"']
        YELP['"yelp"<br/>"cogdl.datasets.saint_data.YelpDataset"']
        MUTAG['"mutag"<br/>"cogdl.datasets.tu_data.MUTAGDataset"']
    end
    
    subgraph "Factory Functions"
        BUILD_FROM_NAME["build_dataset_from_name()"]
        IMPORTLIB["importlib.import_module()"]
        GETATTR["getattr()"]
        INSTANTIATE["Class.__init__()"]
    end
    
    subgraph "Concrete Classes"
        CORA_CLASS["CoraDataset"]
        CITESEER_CLASS["CiteSeerDataset"] 
        YELP_CLASS["YelpDataset"]
        MUTAG_CLASS["MUTAGDataset"]
    end
    
    CORA --> BUILD_FROM_NAME
    CITESEER --> BUILD_FROM_NAME
    YELP --> BUILD_FROM_NAME
    MUTAG --> BUILD_FROM_NAME
    
    BUILD_FROM_NAME --> IMPORTLIB
    IMPORTLIB --> GETATTR
    GETATTR --> INSTANTIATE
    
    INSTANTIATE --> CORA_CLASS
    INSTANTIATE --> CITESEER_CLASS
    INSTANTIATE --> YELP_CLASS
    INSTANTIATE --> MUTAG_CLASS
```

The registry contains over 80 datasets spanning multiple domains. Key factory functions include:

- `build_dataset_from_name(dataset, split=0)` - Primary factory method for loading datasets by string name
- `build_dataset(args)` - High-level builder that handles argument processing and dataset configuration
- `try_adding_dataset_args(dataset, parser)` - Dynamically adds dataset-specific command line arguments

Sources: [cogdl/datasets/__init__.py:118-223](), [cogdl/datasets/__init__.py:41-61](), [cogdl/datasets/__init__.py:80-93]()

## Dataset Base Classes

CogDL provides two primary base classes for dataset implementations:

### Dataset Class

The `Dataset` class provides the foundation for single-graph datasets with automatic download and processing capabilities:

```mermaid
graph TD
    subgraph "Dataset Lifecycle"
        INIT["__init__()"]
        DOWNLOAD_CHECK["Check raw_paths"]
        DOWNLOAD["download()"]
        PROCESS_CHECK["Check processed_paths"]
        PROCESS["process()"]
        LOAD["Load processed data"]
    end
    
    subgraph "Abstract Methods"
        RAW_NAMES["raw_file_names"]
        PROCESSED_NAMES["processed_file_names"] 
        DOWNLOAD_IMPL["download()"]
        PROCESS_IMPL["process()"]
        GET["get(idx)"]
    end
    
    subgraph "Properties"
        NUM_FEATURES["num_features"]
        NUM_CLASSES["num_classes"]
        NUM_NODES["num_nodes"]
        EVALUATOR["get_evaluator()"]
        LOSS_FN["get_loss_fn()"]
    end
    
    INIT --> DOWNLOAD_CHECK
    DOWNLOAD_CHECK --> DOWNLOAD
    DOWNLOAD --> PROCESS_CHECK
    PROCESS_CHECK --> PROCESS
    PROCESS --> LOAD
    
    DOWNLOAD --> DOWNLOAD_IMPL
    PROCESS --> PROCESS_IMPL
```

Key abstract methods that subclasses must implement:
- `raw_file_names` - List of files expected in the raw directory
- `processed_file_names` - List of files expected in the processed directory  
- `download()` - Download raw data files
- `process()` - Transform raw data into processed format
- `get(idx)` - Return the data object at index

Sources: [cogdl/data/dataset.py:24-173]()

### MultiGraphDataset Class

For datasets containing multiple graphs (like graph classification tasks), `MultiGraphDataset` extends the base functionality:

- Handles collections of graphs with slicing operations
- Provides batch access to multiple graphs
- Implements specialized indexing for graph collections
- Supports both list-based and slice-based graph storage

Sources: [cogdl/data/dataset.py:175-273]()

## Dataset Categories

CogDL's datasets span multiple graph learning domains:

| Category | Datasets | Use Cases |
|----------|----------|-----------|
| **Citation Networks** | Cora, CiteSeer, PubMed | Node classification |
| **Social Networks** | Blogcatalog, Flickr, YouTube | Network embedding, link prediction |
| **Large-scale Graphs** | Yelp, Amazon, Reddit, PPI | Scalable graph learning |
| **Heterogeneous** | ACM, DBLP, IMDB (GTN/HAN) | Heterogeneous graph learning |
| **Knowledge Graphs** | FB15K, WN18, FB15K237 | Knowledge graph completion |
| **Graph Classification** | MUTAG, IMDB-BINARY, PROTEINS | Molecular/social graph classification |
| **Academic** | OGB datasets, GCC datasets | Standardized benchmarks |

### Key Dataset Examples

**Planetoid Datasets** (Citation Networks):
- `CoraDataset`, `CiteSeerDataset`, `PubMedDataset` 
- Include train/validation/test masks
- Normalized features and standard evaluation protocols

**SAINT Datasets** (Large-scale):
- `YelpDataset`, `AmazonDataset`, `FlickrDataset`, `RedditDataset`
- Support inductive learning settings
- Include separate training and full adjacency matrices

**TU Datasets** (Graph Classification):
- `MUTAGDataset`, `ImdbBinaryDataset`, `ProteinsDataset`
- Multi-graph format for graph-level tasks
- Standardized benchmark collections

Sources: [cogdl/datasets/planetoid_data.py:184-211](), [cogdl/datasets/saint_data.py:133-234](), [cogdl/datasets/tu_data.py:259-364]()

## Dataset Processing Pipeline

All datasets follow a standardized processing pipeline that handles data downloading, caching, and transformation:

**Dataset Processing Flow**
```mermaid
graph TD
    subgraph "Initialization"
        CONSTRUCT["Dataset Construction"]
        CHECK_RAW["files_exist(raw_paths)"]
        CHECK_PROCESSED["files_exist(processed_paths)"]
    end
    
    subgraph "Download Phase"
        MAKEDIRS_RAW["makedirs(raw_dir)"]
        DOWNLOAD_FILES["download()"]
        RAW_FILES["Raw Files<br/>.mat, .txt, .npz"]
    end
    
    subgraph "Processing Phase"
        MAKEDIRS_PROC["makedirs(processed_dir)"]
        PARSE_DATA["Parse Raw Data"]
        CREATE_GRAPH["Create Graph Objects"]
        SAVE_PROCESSED["torch.save(data.pt)"]
    end
    
    subgraph "Loading Phase"
        LOAD_DATA["torch.load(processed_paths)"]
        DATA_READY["Dataset Ready"]
    end
    
    CONSTRUCT --> CHECK_RAW
    CHECK_RAW -->|"Missing"| MAKEDIRS_RAW
    CHECK_RAW -->|"Exists"| CHECK_PROCESSED
    MAKEDIRS_RAW --> DOWNLOAD_FILES
    DOWNLOAD_FILES --> RAW_FILES
    RAW_FILES --> CHECK_PROCESSED
    
    CHECK_PROCESSED -->|"Missing"| MAKEDIRS_PROC
    CHECK_PROCESSED -->|"Exists"| LOAD_DATA
    MAKEDIRS_PROC --> PARSE_DATA
    PARSE_DATA --> CREATE_GRAPH
    CREATE_GRAPH --> SAVE_PROCESSED
    SAVE_PROCESSED --> LOAD_DATA
    LOAD_DATA --> DATA_READY
```

The pipeline ensures:
- Automatic downloading of missing raw data
- Caching of processed data to avoid recomputation
- Consistent graph data structures across all datasets
- Error handling for corrupted or missing files

Sources: [cogdl/data/dataset.py:112-128](), [cogdl/datasets/planetoid_data.py:55-106]()

## Integration with Training System

Datasets integrate seamlessly with CogDL's training pipeline through the experiment and training system:

**Dataset Training Integration**
```mermaid
graph TB
    subgraph "Experiment Layer"
        EXPERIMENT["experiment()"]
        TRAIN_FUNC["train()"]
        BUILD_DATASET_CALL["build_dataset(args)"]
    end
    
    subgraph "Dataset Layer" 
        DATASET_INSTANCE["Dataset Instance"]
        NUM_FEATURES["dataset.num_features"]
        NUM_CLASSES["dataset.num_classes"]
        DATA_ACCESS["dataset.data"]
    end
    
    subgraph "Wrapper Layer"
        DATA_WRAPPER["DataWrapper"]
        MODEL_WRAPPER["ModelWrapper"]
        TRAIN_LOADER["Training Loader"]
        VAL_LOADER["Validation Loader"]
    end
    
    subgraph "Training Layer"
        TRAINER["Trainer"]
        TRAIN_STEP["Training Steps"]
        EVALUATION["Evaluation"]
    end
    
    EXPERIMENT --> TRAIN_FUNC
    TRAIN_FUNC --> BUILD_DATASET_CALL
    BUILD_DATASET_CALL --> DATASET_INSTANCE
    
    DATASET_INSTANCE --> NUM_FEATURES
    DATASET_INSTANCE --> NUM_CLASSES
    DATASET_INSTANCE --> DATA_ACCESS
    
    NUM_FEATURES --> DATA_WRAPPER
    NUM_CLASSES --> MODEL_WRAPPER
    DATA_ACCESS --> DATA_WRAPPER
    
    DATA_WRAPPER --> TRAIN_LOADER
    DATA_WRAPPER --> VAL_LOADER
    
    TRAIN_LOADER --> TRAINER
    VAL_LOADER --> TRAINER
    TRAINER --> TRAIN_STEP
    TRAINER --> EVALUATION
```

Key integration points:

- `args.num_features` and `args.num_classes` are automatically set from dataset properties
- Dataset evaluation metrics and loss functions are used as defaults for model wrappers
- Data wrappers handle dataset-specific loading and sampling strategies
- Trainers coordinate between datasets and models during training

Sources: [cogdl/experiments.py:121-165](), [cogdl/trainer/trainer.py:183-228]()

---

# Page: Built-in Datasets

# Built-in Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cogdl/datasets/gatne.py](cogdl/datasets/gatne.py)
- [cogdl/datasets/gcc_data.py](cogdl/datasets/gcc_data.py)
- [cogdl/datasets/geom_data.py](cogdl/datasets/geom_data.py)
- [cogdl/datasets/gtn_data.py](cogdl/datasets/gtn_data.py)
- [cogdl/datasets/han_data.py](cogdl/datasets/han_data.py)
- [cogdl/datasets/kg_data.py](cogdl/datasets/kg_data.py)
- [cogdl/datasets/matlab_matrix.py](cogdl/datasets/matlab_matrix.py)
- [cogdl/datasets/ogb.py](cogdl/datasets/ogb.py)
- [cogdl/datasets/planetoid_data.py](cogdl/datasets/planetoid_data.py)
- [cogdl/datasets/rd2cd_data.py](cogdl/datasets/rd2cd_data.py)
- [cogdl/datasets/saint_data.py](cogdl/datasets/saint_data.py)
- [cogdl/datasets/tu_data.py](cogdl/datasets/tu_data.py)
- [cogdl/models/nn/actgcn.py](cogdl/models/nn/actgcn.py)
- [cogdl/models/nn/pprgo.py](cogdl/models/nn/pprgo.py)
- [cogdl/utils/evaluator.py](cogdl/utils/evaluator.py)
- [docs/source/quickstart.rst](docs/source/quickstart.rst)
- [tests/datasets/test_geom_data.py](tests/datasets/test_geom_data.py)
- [tests/datasets/test_ogb.py](tests/datasets/test_ogb.py)
- [tests/datasets/test_rd2cd_data.py](tests/datasets/test_rd2cd_data.py)
- [tests/datasets/test_saint_data.py](tests/datasets/test_saint_data.py)
- [tests/test_options.py](tests/test_options.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



CogDL provides a comprehensive collection of built-in datasets covering various graph learning tasks including node classification, graph classification, link prediction, and graph embedding. This document catalogs all available datasets, their properties, and implementation patterns.

For information about creating custom datasets, see [Custom Datasets](#3.2). For data loading and sampling strategies, see [Data Loading and Sampling](#3.3).

## Dataset Categories

CogDL organizes datasets into several categories based on their source, format, and intended use cases:

### Dataset Category Overview

```mermaid
graph TB
    subgraph "Citation Networks"
        PLANETOID["Planetoid Datasets<br/>Cora, CiteSeer, PubMed"]
        GEOM_CITE["Geometric Citation<br/>CoraGeom, CiteSeerGeom"]
    end
    
    subgraph "Open Graph Benchmark"
        OGBN["OGB Node Classification<br/>ogbn-arxiv, ogbn-products"]
        OGBG["OGB Graph Classification<br/>ogbg-molhiv, ogbg-molbace"]
        OGBL["OGB Link Prediction<br/>ogbl-ppa, ogbl-collab"]
    end
    
    subgraph "Large-Scale Networks"
        SAINT["SAINT Datasets<br/>Yelp, Amazon, Reddit"]
        RD2CD["RD2CD Datasets<br/>Github, Elliptic, Film"]
    end
    
    subgraph "Heterogeneous Networks"
        GTN["GTN Datasets<br/>gtn-acm, gtn-dblp"]
        HAN["HAN Datasets<br/>han-acm, han-imdb"]
        GATNE["GATNE Datasets<br/>Amazon, Twitter"]
    end
    
    subgraph "Knowledge Graphs"
        KG["Knowledge Graph Datasets<br/>FB15K, WN18, FB15K237"]
    end
    
    subgraph "Social Networks"
        MATLAB["MATLAB Matrix Datasets<br/>Blogcatalog, Flickr"]
        GEOM_SOCIAL["Geometric Social<br/>Chameleon, Squirrel"]
    end
    
    subgraph "Chemical/Biological"
        TU_CHEM["TU Chemical<br/>MUTAG, NCI1, PROTEINS"]
        OGB_MOL["OGB Molecular<br/>Various molecular datasets"]
    end
    
    subgraph "Pre-training/SSL"
        GCC["GCC Datasets<br/>Academic, IMDB, Facebook"]
    end
```

Sources: [cogdl/datasets/planetoid_data.py:109-212](), [cogdl/datasets/ogb.py:13-320](), [cogdl/datasets/saint_data.py:67-235](), [cogdl/datasets/gtn_data.py:10-150](), [cogdl/datasets/han_data.py:17-164](), [cogdl/datasets/matlab_matrix.py:13-185](), [cogdl/datasets/geom_data.py:85-360](), [cogdl/datasets/kg_data.py:240-354](), [cogdl/datasets/gatne.py:41-103](), [cogdl/datasets/tu_data.py:210-376](), [cogdl/datasets/gcc_data.py:13-288](), [cogdl/datasets/rd2cd_data.py:68-192]()

## Implementation Architecture

### Dataset Class Hierarchy

```mermaid
graph TB
    BASE[Dataset<br/>Base class]
    
    subgraph "Single Graph Datasets"
        OGB_NODE[OGBNDataset<br/>Node classification]
        PLANETOID[Planetoid<br/>Citation networks]
        SAINT[SAINTDataset<br/>Large-scale networks]
        MATLAB[MatlabMatrix<br/>Social networks]
        GEOM[GeomDataset<br/>Geometric datasets]
        KG[KnowledgeGraphDataset<br/>Knowledge graphs]
        RD2CD[RD2CD<br/>Real-world datasets]
    end
    
    subgraph "Multi-Graph Datasets"
        OGB_GRAPH[OGBGDataset<br/>Graph classification]
        TU[TUDataset<br/>Graph kernels]
        MULTI[MultiGraphDataset<br/>Base for collections]
    end
    
    subgraph "Heterogeneous Datasets"
        GTN_DS[GTNDataset<br/>Graph transformer networks]
        HAN_DS[HANDataset<br/>Heterogeneous attention]
        GATNE_DS[GatneDataset<br/>Attributed multiplex]
    end
    
    subgraph "Special Purpose"
        GCC_DS[GCCDataset<br/>Pre-training pairs]
        OGB_LINK[OGBLDataset<br/>Link prediction]
        EDGELIST[Edgelist<br/>Simple edge lists]
    end
    
    BASE --> OGB_NODE
    BASE --> PLANETOID
    BASE --> SAINT
    BASE --> MATLAB
    BASE --> GEOM
    BASE --> KG
    BASE --> RD2CD
    BASE --> OGB_GRAPH
    BASE --> GTN_DS
    BASE --> HAN_DS
    BASE --> GATNE_DS
    BASE --> GCC_DS
    BASE --> OGB_LINK
    BASE --> EDGELIST
    
    MULTI --> TU
```

Sources: [cogdl/datasets/ogb.py:13-242](), [cogdl/datasets/planetoid_data.py:109](), [cogdl/datasets/saint_data.py:67](), [cogdl/datasets/matlab_matrix.py:13](), [cogdl/datasets/geom_data.py:85](), [cogdl/datasets/kg_data.py:240](), [cogdl/datasets/rd2cd_data.py:68](), [cogdl/datasets/gtn_data.py:10](), [cogdl/datasets/han_data.py:17](), [cogdl/datasets/gatne.py:41](), [cogdl/datasets/gcc_data.py:13](), [cogdl/datasets/tu_data.py:210]()

### Dataset Lifecycle

```mermaid
graph LR
    INIT[Dataset.__init__<br/>Initialize paths]
    CHECK[Check processed files<br/>processed_file_names]
    DOWNLOAD[download()<br/>Fetch raw data]
    PROCESS[process()<br/>Parse and convert]
    CACHE[Save processed<br/>.pt files]
    LOAD[Load cached data<br/>torch.load()]
    GET[get(idx)<br/>Return data]
    
    INIT --> CHECK
    CHECK -->|"Files missing"| DOWNLOAD
    CHECK -->|"Files exist"| LOAD
    DOWNLOAD --> PROCESS
    PROCESS --> CACHE
    CACHE --> LOAD
    LOAD --> GET
```

Sources: [cogdl/datasets/planetoid_data.py:150-158](), [cogdl/datasets/ogb.py:32-71](), [cogdl/datasets/saint_data.py:90-97]()

## Core Dataset Properties

All CogDL datasets implement a common interface with these key properties and methods:

| Property/Method | Description | Example Usage |
|----------------|-------------|---------------|
| `num_classes` | Number of classes for classification | `dataset.num_classes` |
| `num_features` | Dimension of node features | `dataset.num_features` |
| `num_nodes` | Number of nodes in the graph | `dataset.num_nodes` |
| `get(idx)` | Retrieve data by index | `data = dataset.get(0)` |
| `get_evaluator()` | Get appropriate evaluator | `evaluator = dataset.get_evaluator()` |
| `get_loss_fn()` | Get appropriate loss function | `loss_fn = dataset.get_loss_fn()` |

Sources: [cogdl/datasets/planetoid_data.py:141-172](), [cogdl/datasets/ogb.py:26-31](), [cogdl/datasets/saint_data.py:83-107]()

## Dataset Catalog

### Citation Networks

#### Planetoid Datasets
The classic citation network datasets from the Planetoid paper:

| Dataset | Nodes | Edges | Features | Classes | Task |
|---------|-------|-------|----------|---------|------|
| Cora | 2,708 | 5,429 | 1,433 | 7 | Node classification |
| CiteSeer | 3,327 | 4,732 | 3,703 | 6 | Node classification |
| PubMed | 19,717 | 44,338 | 500 | 3 | Node classification |

**Implementation classes:**
- `CoraDataset` - [cogdl/datasets/planetoid_data.py:184-192]()
- `CiteSeerDataset` - [cogdl/datasets/planetoid_data.py:194-202]()
- `PubMedDataset` - [cogdl/datasets/planetoid_data.py:204-212]()

Sources: [cogdl/datasets/planetoid_data.py:184-212](), [tests/datasets/test_geom_data.py:53-59]()

### Open Graph Benchmark (OGB)

#### Node Classification
Large-scale node classification datasets:

| Dataset | Nodes | Edges | Features | Classes | Domain |
|---------|-------|-------|----------|---------|--------|
| ogbn-arxiv | 169,343 | 1,166,243 | 128 | 40 | Academic papers |
| ogbn-products | 2,449,029 | 61,859,140 | 100 | 47 | Amazon products |
| ogbn-proteins | 132,534 | 39,561,252 | 8 | 112 | Protein associations |

**Implementation classes:**
- `OGBArxivDataset` - [cogdl/datasets/ogb.py:74-78]()
- `OGBProductsDataset` - [cogdl/datasets/ogb.py:80-84]()
- `OGBProteinsDataset` - [cogdl/datasets/ogb.py:86-149]()

#### Graph Classification
Molecular and biological graph datasets:

| Dataset | Graphs | Avg Nodes | Avg Edges | Features | Task |
|---------|--------|-----------|-----------|----------|------|
| ogbg-molhiv | 41,127 | 25.5 | 27.5 | 9 | HIV activity |
| ogbg-molbace | 1,513 | 34.1 | 36.9 | 9 | BACE inhibition |
| ogbg-molpcba | 437,929 | 26.0 | 28.1 | 9 | Bioassay activity |

**Implementation classes:**
- `OGBMolhivDataset` - [cogdl/datasets/ogb.py:215-218]()
- `OGBMolbaceDataset` - [cogdl/datasets/ogb.py:209-213]()
- `OGBMolpcbaDataset` - [cogdl/datasets/ogb.py:221-225]()

Sources: [cogdl/datasets/ogb.py:74-225](), [tests/datasets/test_ogb.py:5-34]()

### Large-Scale Networks

#### SAINT Datasets
Scalable inductive learning datasets:

| Dataset | Nodes | Edges | Features | Classes | Type |
|---------|-------|-------|----------|---------|------|
| Yelp | 716,847 | 13,954,819 | 300 | Multi-label | Business reviews |
| Amazon | 1,598,960 | 132,169,734 | 200 | Multi-label | Product co-purchase |
| Reddit | 232,965 | 11,606,919 | 602 | 41 | Social posts |
| Flickr | 89,250 | 899,756 | 500 | 7 | Image sharing |

**Implementation classes:**
- `YelpDataset` - [cogdl/datasets/saint_data.py:133-148]()
- `AmazonDataset` - [cogdl/datasets/saint_data.py:150-165]()
- `RedditDataset` - [cogdl/datasets/saint_data.py:184-199]()
- `FlickrDataset` - [cogdl/datasets/saint_data.py:167-182]()

Sources: [cogdl/datasets/saint_data.py:133-216](), [tests/datasets/test_saint_data.py:37-44]()

### Heterogeneous Networks

#### GTN Datasets
Graph Transformer Network datasets with multiple relation types:

| Dataset | Nodes | Relations | Features | Classes | Domain |
|---------|-------|-----------|----------|---------|--------|
| gtn-acm | 4,019 | 4 | 1,902 | 3 | Academic papers |
| gtn-dblp | 4,057 | 4 | 334 | 4 | Research venues |
| gtn-imdb | 4,278 | 4 | 3,066 | 5 | Movie database |

**Implementation classes:**
- `ACM_GTNDataset` - [cogdl/datasets/gtn_data.py:131-136]()
- `DBLP_GTNDataset` - [cogdl/datasets/gtn_data.py:138-143]()
- `IMDB_GTNDataset` - [cogdl/datasets/gtn_data.py:145-150]()

Sources: [cogdl/datasets/gtn_data.py:131-150]()

### Knowledge Graphs

#### Knowledge Graph Completion Datasets

| Dataset | Entities | Relations | Triples | Domain |
|---------|----------|-----------|---------|--------|
| FB15K | 14,951 | 1,345 | 592,213 | Freebase |
| FB15K237 | 14,541 | 237 | 310,116 | Freebase (filtered) |
| WN18 | 40,943 | 18 | 151,442 | WordNet |
| WN18RR | 40,943 | 11 | 93,003 | WordNet (filtered) |

**Implementation classes:**
- `FB15kDatset` - [cogdl/datasets/kg_data.py:321-326]()
- `FB15k237Datset` - [cogdl/datasets/kg_data.py:328-333]()
- `WN18Datset` - [cogdl/datasets/kg_data.py:335-340]()
- `WN18RRDataset` - [cogdl/datasets/kg_data.py:342-347]()

Sources: [cogdl/datasets/kg_data.py:314-347]()

### Social Networks

#### MATLAB Matrix Datasets
Social network datasets stored in MATLAB format:

| Dataset | Nodes | Edges | Features | Classes | Type |
|---------|-------|-------|----------|---------|------|
| Blogcatalog | 10,312 | 333,983 | - | 39 | Blog categories |
| Flickr | 80,513 | 5,899,882 | - | 195 | Photo sharing |
| Wikipedia | 4,777 | 184,812 | - | 40 | Word co-occurrence |

**Implementation classes:**
- `BlogcatalogDataset` - [cogdl/datasets/matlab_matrix.py:72-78]()
- `FlickrDataset` - [cogdl/datasets/matlab_matrix.py:80-86]()
- `WikipediaDataset` - [cogdl/datasets/matlab_matrix.py:88-94]()

Sources: [cogdl/datasets/matlab_matrix.py:72-94]()

### Graph Classification

#### TU Datasets
Benchmark datasets from TU Dortmund:

| Dataset | Graphs | Avg Nodes | Avg Edges | Classes | Type |
|---------|--------|-----------|-----------|---------|------|
| MUTAG | 188 | 17.9 | 19.8 | 2 | Chemical compounds |
| PROTEINS | 1,113 | 39.1 | 72.8 | 2 | Protein structures |
| IMDB-BINARY | 1,000 | 19.8 | 96.5 | 2 | Movie collaborations |
| NCI1 | 4,110 | 29.9 | 32.3 | 2 | Chemical screening |

**Implementation classes:**
- `MUTAGDataset` - [cogdl/datasets/tu_data.py:259-266]()
- `ProteinsDataset` - [cogdl/datasets/tu_data.py:295-302]()
- `ImdbBinaryDataset` - [cogdl/datasets/tu_data.py:268-275]()
- `NCI1Dataset` - [cogdl/datasets/tu_data.py:340-347]()

Sources: [cogdl/datasets/tu_data.py:259-347]()

## Usage Examples

### Basic Dataset Loading

```python
from cogdl.datasets import build_dataset
from cogdl.utils import build_args_from_dict

# Load a Planetoid dataset
args = build_args_from_dict({"dataset": "cora"})
dataset = build_dataset(args)
data = dataset.data

# Access dataset properties
print(f"Nodes: {dataset.num_nodes}")
print(f"Features: {dataset.num_features}")
print(f"Classes: {dataset.num_classes}")
```

### Multi-Graph Dataset Usage

```python
# Load TU dataset for graph classification
args = build_args_from_dict({"dataset": "mutag"})
dataset = build_dataset(args)

# Access individual graphs
for i in range(len(dataset)):
    graph = dataset.get(i)
    print(f"Graph {i}: {graph.num_nodes} nodes, {graph.edge_index.shape[1]} edges")
```

### OGB Dataset with Splits

```python
# Load OGB dataset with predefined splits
args = build_args_from_dict({"dataset": "ogbn-arxiv"})
dataset = build_dataset(args)
data = dataset.data

# Access train/val/test masks
train_mask = data.train_mask
val_mask = data.val_mask
test_mask = data.test_mask
```

Sources: [tests/datasets/test_ogb.py:5-11](), [tests/datasets/test_geom_data.py:5-11](), [docs/source/quickstart.rst:11-33]()

---

# Page: Custom Datasets

# Custom Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cogdl/datasets/customized_data.py](cogdl/datasets/customized_data.py)
- [docs/source/tutorial/custom_dataset.rst](docs/source/tutorial/custom_dataset.rst)
- [docs/source/tutorial/custom_gnn.rst](docs/source/tutorial/custom_gnn.rst)
- [docs/source/tutorial/graph.rst](docs/source/tutorial/graph.rst)

</details>



This document covers how to create and integrate custom datasets into CogDL's training and evaluation pipeline. Custom datasets allow you to work with proprietary or novel graph data sources while leveraging CogDL's standardized model training and evaluation infrastructure.

For information about CogDL's built-in datasets, see [Built-in Datasets](#3.1). For general information about CogDL's Graph data structure, see [Graph Data Structure](#2.1).

## Overview

CogDL provides two main abstract classes for implementing custom datasets: `NodeDataset` for node-level tasks and `GraphDataset` for graph-level tasks. These classes handle data loading, preprocessing, caching, metric evaluation, and integration with CogDL's experiment framework.

### Custom Dataset System Architecture

```mermaid
graph TB
    subgraph "Abstract Base Classes"
        Dataset["Dataset<br/>(Base Class)"]
        MultiGraphDataset["MultiGraphDataset<br/>(Multi-Graph Base)"]
    end
    
    subgraph "Custom Dataset Classes"
        NodeDataset["NodeDataset<br/>cogdl.datasets.customized_data"]
        GraphDataset["GraphDataset<br/>cogdl.datasets.customized_data"]
    end
    
    subgraph "User Implementation"
        MyNodeDataset["MyNodeDataset<br/>(User Subclass)"]
        MyGraphDataset["MyGraphDataset<br/>(User Subclass)"]
    end
    
    subgraph "Core Components"
        ProcessMethod["process()<br/>Data Loading Logic"]
        Graph["Graph<br/>cogdl.data.Graph"]
        Evaluator["get_evaluator()<br/>Accuracy, F1, etc."]
        LossFn["get_loss_fn()<br/>CrossEntropy, BCE, etc."]
    end
    
    subgraph "Integration Layer"
        BuildDataset["build_dataset()<br/>Factory Function"]
        ExperimentAPI["experiment()<br/>Training Pipeline"]
    end
    
    Dataset --> NodeDataset
    MultiGraphDataset --> GraphDataset
    NodeDataset --> MyNodeDataset
    GraphDataset --> MyGraphDataset
    
    MyNodeDataset --> ProcessMethod
    MyGraphDataset --> ProcessMethod
    ProcessMethod --> Graph
    
    NodeDataset --> Evaluator
    NodeDataset --> LossFn
    GraphDataset --> Evaluator
    GraphDataset --> LossFn
    
    MyNodeDataset --> BuildDataset
    MyGraphDataset --> BuildDataset
    BuildDataset --> ExperimentAPI
```

Sources: [cogdl/datasets/customized_data.py:57-150](), [docs/source/tutorial/custom_dataset.rst:1-109]()

## Dataset Class Hierarchy

CogDL's custom dataset system follows a clear inheritance hierarchy that separates concerns between node-level and graph-level tasks:

| Class | Purpose | Task Type | Key Methods |
|-------|---------|-----------|-------------|
| `Dataset` | Abstract base class | General | `download()`, `process()`, `get()` |
| `MultiGraphDataset` | Multiple graph container | Graph-level | Batch handling, indexing |
| `NodeDataset` | Single graph with nodes | Node classification | `get_evaluator()`, `get_loss_fn()` |
| `GraphDataset` | Multiple graphs | Graph classification | `get_evaluator()`, `get_loss_fn()` |

### Implementation Workflow

```mermaid
graph LR
    subgraph "User Implementation Phase"
        UserClass["User Subclass<br/>MyNodeDataset/MyGraphDataset"]
        ProcessImpl["Implement process()<br/>Load & Transform Data"]
    end
    
    subgraph "Data Processing Phase"
        LoadRaw["Load Raw Data<br/>Files, URLs, etc."]
        CreateGraph["Create Graph Objects<br/>Graph(x, edge_index, y)"]
        SetMasks["Set Train/Val/Test Masks<br/>(Node tasks only)"]
    end
    
    subgraph "Framework Integration Phase"
        SaveCache["Save to Cache<br/>.pt files"]
        AutoMetric["Auto-detect Metrics<br/>accuracy vs multilabel_f1"]
        CreateEvaluator["Create Evaluator<br/>_get_evaluator()"]
        CreateLoss["Create Loss Function<br/>_get_loss_fn()"]
    end
    
    subgraph "Training Integration"
        BuildDataset["build_dataset()<br/>Factory Loading"]
        ExperimentRun["experiment() API<br/>Training Pipeline"]
    end
    
    UserClass --> ProcessImpl
    ProcessImpl --> LoadRaw
    LoadRaw --> CreateGraph
    CreateGraph --> SetMasks
    SetMasks --> SaveCache
    SaveCache --> AutoMetric
    AutoMetric --> CreateEvaluator
    AutoMetric --> CreateLoss
    CreateEvaluator --> BuildDataset
    CreateLoss --> BuildDataset
    BuildDataset --> ExperimentRun
```

Sources: [cogdl/datasets/customized_data.py:83-108](), [docs/source/tutorial/custom_dataset.rst:16-24]()

## NodeDataset Implementation

`NodeDataset` is designed for node-level prediction tasks where a single graph contains multiple nodes to be classified. The most common use case is node classification.

### Key Features

- **Automatic caching**: Processed data is saved to avoid reprocessing
- **Feature scaling**: Optional standardization with `StandardScaler`
- **Metric auto-detection**: Automatically chooses between accuracy and multilabel F1
- **Mask handling**: Supports train/validation/test splits via boolean masks

### Required Implementation

```python
class MyNodeDataset(NodeDataset):
    def process(self):
        # Load your raw data
        # Create Graph object with required attributes
        # Return single Graph object
```

#### Essential Graph Attributes for Node Tasks

| Attribute | Type | Purpose | Required |
|-----------|------|---------|----------|
| `x` | `torch.Tensor` | Node features `[num_nodes, num_features]` | Yes |
| `edge_index` | `torch.Tensor` | COO format edges `[2, num_edges]` | Yes |
| `y` | `torch.Tensor` | Node labels `[num_nodes]` or `[num_nodes, num_labels]` | Yes |
| `train_mask` | `torch.Tensor` | Training nodes boolean mask | Yes |
| `val_mask` | `torch.Tensor` | Validation nodes boolean mask | Yes |
| `test_mask` | `torch.Tensor` | Test nodes boolean mask | Yes |

### Constructor Parameters

The `NodeDataset` constructor in [cogdl/datasets/customized_data.py:63-82]() accepts:

- `path`: Cache file path (default: `"data.pt"`)
- `data`: Pre-loaded Graph object (optional)
- `scale_feat`: Apply feature standardization (default: `True`)
- `metric`: Evaluation metric (`"auto"`, `"accuracy"`, `"multilabel_f1"`, `"multiclass_f1"`)

Sources: [cogdl/datasets/customized_data.py:57-111](), [docs/source/tutorial/custom_dataset.rst:9-76]()

## GraphDataset Implementation

`GraphDataset` handles collections of multiple graphs for graph-level prediction tasks like graph classification. Each graph in the dataset represents a separate instance.

### Key Features

- **Multi-graph storage**: Handles lists of Graph objects
- **Batch processing**: Integrates with DataLoader for mini-batch training
- **Label aggregation**: Collects labels from individual graphs

### Required Implementation

```python
class MyGraphDataset(GraphDataset):
    def process(self):
        # Load your raw data
        # Create list of Graph objects
        # Return list of Graph objects
```

#### Essential Graph Attributes for Graph Tasks

| Attribute | Type | Purpose | Required |
|-----------|------|---------|----------|
| `x` | `torch.Tensor` | Node features `[num_nodes, num_features]` | Optional |
| `edge_index` | `torch.Tensor` | COO format edges `[2, num_edges]` | Yes |
| `y` | `torch.Tensor` | Graph label `[1]` or `[num_labels]` | Yes |

### Constructor Parameters

The `GraphDataset` constructor in [cogdl/datasets/customized_data.py:114-130]() accepts:

- `path`: Cache file path (default: `"cus_graph_data.pt"`)
- `metric`: Evaluation metric (`"accuracy"` by default)

Sources: [cogdl/datasets/customized_data.py:113-149](), [docs/source/tutorial/custom_dataset.rst:79-109]()

## Evaluation Metrics and Loss Functions

CogDL automatically configures appropriate evaluation metrics and loss functions based on the dataset characteristics:

### Metric Configuration

```mermaid
graph TD
    subgraph "Metric Detection Logic"
        MetricAuto["metric='auto'"]
        CheckShape["Check y.shape"]
        Multi["len(y.shape) > 1"]
        Single["len(y.shape) == 1"]
    end
    
    subgraph "Metric Assignment"
        MultilabelF1["multilabel_f1<br/>MultiLabelMicroF1()"]
        Accuracy["accuracy<br/>Accuracy()"]
        MulticlassF1["multiclass_f1<br/>MultiClassMicroF1()"]
    end
    
    subgraph "Loss Function Assignment"
        BCE["BCEWithLogitsLoss<br/>Multi-label tasks"]
        CrossEntropy["CrossEntropyLoss<br/>Single-label tasks"]
    end
    
    MetricAuto --> CheckShape
    CheckShape --> Multi
    CheckShape --> Single
    Multi --> MultilabelF1
    Single --> Accuracy
    
    MultilabelF1 --> BCE
    Accuracy --> CrossEntropy
    MulticlassF1 --> CrossEntropy
```

### Supported Metrics

| Metric | Use Case | Evaluator Class | Loss Function |
|--------|----------|-----------------|---------------|
| `accuracy` | Multi-class classification | `Accuracy` | `CrossEntropyLoss` |
| `multilabel_f1` | Multi-label classification | `MultiLabelMicroF1` | `BCEWithLogitsLoss` |
| `multiclass_f1` | Multi-class with F1 score | `MultiClassMicroF1` | `CrossEntropyLoss` |

The metric selection logic is implemented in [cogdl/datasets/customized_data.py:76-82]() and [cogdl/datasets/customized_data.py:124-130]().

Sources: [cogdl/datasets/customized_data.py:10-28](), [cogdl/datasets/customized_data.py:76-82]()

## Feature Scaling

CogDL provides automatic feature standardization through the `scale_feats()` function:

```python
def scale_feats(data):
    scaler = StandardScaler()
    feats = data.x.numpy()
    scaler.fit(feats)
    feats = torch.from_numpy(scaler.transform(feats)).float()
    data.x = feats
    return data
```

This applies z-score normalization: `z = (x - μ) / σ` where `μ` is the mean and `σ` is the standard deviation.

Feature scaling is controlled by the `scale_feat` parameter in `NodeDataset` and is applied in [cogdl/datasets/customized_data.py:73-74]().

Sources: [cogdl/datasets/customized_data.py:30-36]()

## Utility Functions

### Random Graph Generation

CogDL provides `generate_random_graph()` for testing and prototyping:

```python
def generate_random_graph(num_nodes=100, num_edges=1000, num_feats=64):
    # Creates random graph with train/val/test masks
    # Returns Graph object ready for node classification
```

This function generates:
- Random edge connectivity
- Random node features
- Random binary labels
- Proper train/validation/test masks (30%/40%/30% split)

The implementation is in [cogdl/datasets/customized_data.py:39-54]().

Sources: [cogdl/datasets/customized_data.py:39-54]()

## Integration with Experiment Framework

Custom datasets integrate seamlessly with CogDL's experiment system:

### Direct Usage

```python
# Method 1: Subclass approach
dataset = MyNodeDataset()
experiment(dataset=dataset, model="gcn")

# Method 2: Data injection approach
data = generate_random_graph(num_nodes=100, num_edges=300, num_feats=30)
dataset = NodeDataset(data=data)
experiment(dataset=dataset, model="gcn")
```

### Factory Integration

Custom datasets can be registered in CogDL's factory system by adding entries to the `SUPPORTED_DATASETS` registry, allowing them to be referenced by string names in the experiment API.

The integration points are shown in [docs/source/tutorial/custom_dataset.rst:67-75]() and [docs/source/tutorial/custom_gnn.rst:103-106]().

Sources: [docs/source/tutorial/custom_dataset.rst:67-76](), [docs/source/tutorial/custom_gnn.rst:103-107]()

---

# Page: Data Loading and Sampling

# Data Loading and Sampling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cogdl/data/sampler.py](cogdl/data/sampler.py)

</details>



This document covers CogDL's data loading and sampling mechanisms for efficiently handling large graphs during training and inference. The sampling strategies enable scalable graph neural network training by creating manageable subgraphs from large graph structures.

For information about dataset implementations and data formats, see [Built-in Datasets](#3.1). For custom dataset creation, see [Custom Datasets](#3.2).

## Overview

CogDL provides several sampling strategies to handle large graphs that cannot fit entirely in memory or require efficient mini-batch processing. The sampling system is built around PyTorch's `DataLoader` interface and integrates seamlessly with the training pipeline.

## Sampling Architecture

The sampling system follows a layered architecture where samplers extend PyTorch's `DataLoader` and delegate to specialized dataset classes that implement the actual sampling logic.

```mermaid
graph TD
    subgraph "Sampling Interface Layer"
        NeighborSampler["NeighborSampler"]
        UnsupNeighborSampler["UnsupNeighborSampler"] 
        ClusteredLoader["ClusteredLoader"]
    end
    
    subgraph "Dataset Implementation Layer"
        NeighborSamplerDataset["NeighborSamplerDataset"]
        UnsupNeighborSamplerDataset["UnsupNeighborSamplerDataset"]
        ClusteredDataset["ClusteredDataset"]
        RandomPartitionDataset["RandomPartitionDataset"]
    end
    
    subgraph "Core Graph Operations"
        GraphSampleAdj["Graph.sample_adj()"]
        GraphSubgraph["Graph.subgraph()"] 
        RandomWalker["RandomWalker"]
    end
    
    subgraph "External Dependencies"
        MetisPartition["metis.part_graph()"]
        TorchDataLoader["torch.utils.data.DataLoader"]
    end
    
    NeighborSampler --> NeighborSamplerDataset
    UnsupNeighborSampler --> UnsupNeighborSamplerDataset
    ClusteredLoader --> ClusteredDataset
    ClusteredLoader --> RandomPartitionDataset
    
    NeighborSamplerDataset --> GraphSampleAdj
    UnsupNeighborSamplerDataset --> GraphSampleAdj
    UnsupNeighborSamplerDataset --> RandomWalker
    ClusteredDataset --> GraphSubgraph
    RandomPartitionDataset --> GraphSubgraph
    
    NeighborSampler -.-> TorchDataLoader
    UnsupNeighborSampler -.-> TorchDataLoader
    ClusteredLoader -.-> TorchDataLoader
    
    ClusteredDataset --> MetisPartition
```

**Sources:** [cogdl/data/sampler.py:1-295]()

## Neighborhood Sampling

Neighborhood sampling is the most common strategy for scaling GNN training, where each mini-batch consists of target nodes and their sampled k-hop neighborhoods.

### Supervised Neighborhood Sampling

The `NeighborSampler` implements multi-hop neighborhood sampling for supervised learning tasks. It samples a fixed number of neighbors at each hop to create subgraphs around target nodes.

```mermaid
graph LR
    subgraph "Batch Processing Flow"
        BatchNodes["batch nodes"]
        SampleHop1["sample hop 1 neighbors"]
        SampleHop2["sample hop 2 neighbors"]
        AdjList["adjacency list"]
        
        BatchNodes --> SampleHop1
        SampleHop1 --> SampleHop2
        SampleHop2 --> AdjList
    end
    
    subgraph "Data Structures"
        NodeIdx["node_idx: target nodes"]
        Sizes["sizes: [hop1_size, hop2_size]"]
        SrcId["src_id: sampled source nodes"]
        GraphAdj["graph: sampled adjacency"]
        
        NodeIdx --> BatchNodes
        Sizes --> SampleHop1
        Sizes --> SampleHop2
        AdjList --> SrcId
        AdjList --> GraphAdj
    end
```

The sampling process works as follows:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `NeighborSampler` | DataLoader wrapper | `collate_fn()`, `shuffle()` |
| `NeighborSamplerDataset` | Core sampling logic | `__getitem__()`, `sample_adj()` |
| Batch Processing | Mini-batch creation | Index slicing, neighbor sampling |

**Sources:** [cogdl/data/sampler.py:16-37](), [cogdl/data/sampler.py:62-117]()

### Unsupervised Neighborhood Sampling

The `UnsupNeighborSampler` extends neighborhood sampling for unsupervised learning by incorporating positive and negative sampling through random walks.

The key differences from supervised sampling:

1. **Positive Sampling**: Uses `RandomWalker` to generate positive node pairs via 2-hop random walks
2. **Negative Sampling**: Randomly samples nodes as negative examples
3. **Combined Batching**: Merges target, positive, and negative nodes for joint sampling

```mermaid
graph TD
    subgraph "Unsupervised Sampling Process"
        TargetBatch["target batch nodes"]
        RandomWalk["RandomWalker.walk(length=2)"]
        PosBatch["positive batch (walk results)"]
        NegBatch["negative batch (random)"]
        CombinedBatch["combined batch"]
        NeighborSample["multi-hop neighbor sampling"]
        
        TargetBatch --> RandomWalk
        RandomWalk --> PosBatch
        TargetBatch --> NegBatch
        TargetBatch --> CombinedBatch
        PosBatch --> CombinedBatch
        NegBatch --> CombinedBatch
        CombinedBatch --> NeighborSample
    end
```

**Sources:** [cogdl/data/sampler.py:39-61](), [cogdl/data/sampler.py:119-186]()

## Clustering-Based Sampling

For very large graphs, clustering-based sampling partitions the graph into clusters and processes entire clusters as mini-batches. This approach maintains more graph structure compared to neighborhood sampling.

### Graph Partitioning with METIS

The `ClusteredDataset` uses the METIS library to partition graphs into balanced clusters:

```mermaid
graph TD
    subgraph "Clustering Workflow"
        EdgeIndex["edge_index"]
        AdjMatrix["scipy.sparse.csr_matrix"]
        MetisPartition["metis.part_graph()"]
        ClusterAssignment["cluster assignments"]
        ClusterCache["cached .cluster file"]
        
        EdgeIndex --> AdjMatrix
        AdjMatrix --> MetisPartition
        MetisPartition --> ClusterAssignment
        ClusterAssignment --> ClusterCache
    end
    
    subgraph "Batch Generation"
        ClusterIdx["cluster indices"]
        NodeSelection["concatenate cluster nodes"]
        Subgraph["Graph.subgraph()"]
        BatchedSubgraph["batched subgraph"]
        
        ClusterAssignment --> ClusterIdx
        ClusterIdx --> NodeSelection  
        NodeSelection --> Subgraph
        Subgraph --> BatchedSubgraph
    end
```

The clustering process includes:

1. **Preprocessing**: Convert edge index to sparse adjacency matrix
2. **Partitioning**: Use METIS to create balanced partitions
3. **Caching**: Save cluster assignments to disk for reuse
4. **Batch Creation**: Generate subgraphs from cluster node sets

**Sources:** [cogdl/data/sampler.py:188-244](), [cogdl/data/sampler.py:221-243]()

### Random Partitioning Alternative

For simpler partitioning without external dependencies, `RandomPartitionDataset` provides random cluster assignment:

| Method | Approach | Dependencies | Use Case |
|--------|----------|--------------|----------|
| METIS Clustering | Graph-aware partitioning | `metis` library | Balanced, structure-preserving clusters |
| Random Partitioning | Random node assignment | None | Simple partitioning, debugging |

**Sources:** [cogdl/data/sampler.py:272-294]()

## Data Loading Integration

All samplers integrate with PyTorch's data loading ecosystem while providing graph-specific optimizations.

### Common DataLoader Pattern

```mermaid
graph LR
    subgraph "PyTorch Integration"
        Dataset["Dataset Implementation"]
        Sampler["CogDL Sampler"]
        DataLoader["torch.utils.data.DataLoader"]
        CollateFn["custom collate_fn"]
        
        Dataset --> Sampler
        Sampler --> DataLoader
        DataLoader --> CollateFn
    end
    
    subgraph "Graph-Specific Features"
        BatchSize1["batch_size=1"]
        NoShuffle["shuffle=False"]
        CustomCollate["collate_fn extracts first item"]
        ShuffleMethod["custom shuffle() method"]
        
        DataLoader --> BatchSize1
        DataLoader --> NoShuffle
        CollateFn --> CustomCollate
        Sampler --> ShuffleMethod
    end
```

Key design patterns:

- **Batch Size Override**: Set `batch_size=1` and handle batching internally
- **Custom Collation**: Extract single items since internal batching is used
- **Manual Shuffling**: Implement custom `shuffle()` methods for dataset reordering
- **Mask Support**: Optional node masking for train/val/test splits

**Sources:** [cogdl/data/sampler.py:17-29](), [cogdl/data/sampler.py:31-37]()

## Sampling Configuration

Samplers are configured through constructor parameters that control the sampling behavior:

| Parameter | Type | Purpose | Example |
|-----------|------|---------|---------|
| `sizes` | `List[int]` | Neighbors per hop | `[10, 5]` for 10 1-hop, 5 2-hop neighbors |
| `batch_size` | `int` | Nodes per batch | `256` target nodes |
| `mask` | `torch.Tensor` | Node subset selection | Training mask for target nodes |
| `n_cluster` | `int` | Number of clusters | `100` clusters for large graphs |

The sampling sizes directly control the computational complexity and memory usage:

- **Full Graph**: `sizes=[-1]` includes all neighbors (no sampling)
- **Fixed Sampling**: `sizes=[10, 5]` samples exactly 10 and 5 neighbors per hop
- **Adaptive Sampling**: Larger graphs may require smaller sampling sizes

**Sources:** [cogdl/data/sampler.py:17-23](), [cogdl/data/sampler.py:104-116]()

---

# Page: Models

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [cogdl/__init__.py](cogdl/__init__.py)
- [cogdl/models/base_model.py](cogdl/models/base_model.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/install.rst](docs/source/install.rst)

</details>



This document covers CogDL's comprehensive model ecosystem, including the base model architecture, model categories, registration system, and factory patterns. For information about training models, see [Training and Tasks](#5). For custom model implementation, see [Custom Models](#4.7).

CogDL provides a wide range of graph deep learning models organized into distinct categories, each serving different graph learning tasks. The model system is built around a common `BaseModel` interface with a dynamic registration and factory system for easy extensibility.

## Model Architecture Overview

The following diagram illustrates the overall model architecture and how different components interact:

**Model System Architecture**

```mermaid
graph TD
    subgraph "User Interface"
        EXPERIMENT["experiment()"]
        PIPELINE["pipeline()"]
        CLI["scripts/train.py"]
    end
    
    subgraph "Model Factory System"
        BUILD_MODEL["build_model()"]
        SUPPORTED_MODELS["SUPPORTED_MODELS Registry"]
        MODEL_WRAPPER["ModelWrapper Classes"]
    end
    
    subgraph "Base Architecture"
        BASE_MODEL["BaseModel"]
        BUILD_FROM_ARGS["build_model_from_args()"]
        ADD_ARGS["add_args()"]
    end
    
    subgraph "Model Categories"
        NN_MODELS["cogdl/models/nn/"]
        EMB_MODELS["cogdl/models/emb/"]
        
        GCN["GCN"]
        GAT["GAT"]
        GRAPHSAGE["GraphSAGE"]
        DEEPWALK["DeepWalk"]
        NODE2VEC["Node2vec"]
        DGI["DGI"]
    end
    
    EXPERIMENT --> BUILD_MODEL
    PIPELINE --> BUILD_MODEL
    CLI --> BUILD_MODEL
    
    BUILD_MODEL --> SUPPORTED_MODELS
    SUPPORTED_MODELS --> BASE_MODEL
    
    BASE_MODEL --> BUILD_FROM_ARGS
    BASE_MODEL --> ADD_ARGS
    BASE_MODEL --> MODEL_WRAPPER
    
    NN_MODELS --> GCN
    NN_MODELS --> GAT
    NN_MODELS --> GRAPHSAGE
    NN_MODELS --> DGI
    
    EMB_MODELS --> DEEPWALK
    EMB_MODELS --> NODE2VEC
    
    GCN --> BASE_MODEL
    GAT --> BASE_MODEL
    GRAPHSAGE --> BASE_MODEL
    DGI --> BASE_MODEL
    DEEPWALK --> BASE_MODEL
    NODE2VEC --> BASE_MODEL
```

Sources: [cogdl/models/base_model.py:5-37](), [README.md:14-25](), [README.md:94-115]()

## Model Categories

CogDL organizes models into several distinct categories based on their learning paradigms and target tasks:

**Model Category Hierarchy**

```mermaid
graph TD
    subgraph "Supervised Learning"
        GNN_SUP["Graph Neural Networks"]
        NODE_CLASS["Node Classification"]
        GRAPH_CLASS["Graph Classification"]
        LINK_PRED["Link Prediction"]
        
        GCN_MODEL["GCN"]
        GAT_MODEL["GAT"]
        SAGE_MODEL["GraphSAGE"]
        GIN_MODEL["GIN"]
        DIFFPOOL["DiffPool"]
        COMPGCN["CompGCN"]
    end
    
    subgraph "Unsupervised Learning"
        CLASSIC["Classical Methods"]
        SSL["Self-Supervised Learning"]
        
        DEEPWALK_MODEL["DeepWalk"]
        NODE2VEC_MODEL["Node2vec"]
        LINE_MODEL["LINE"]
        DGI_MODEL["DGI"]
        GRACE_MODEL["GRACE"]
        GRAPHMAE["GraphMAE"]
    end
    
    subgraph "Specialized Tasks"
        HETERO["Heterogeneous Graphs"]
        KG["Knowledge Graphs"]
        
        GTN_MODEL["GTN"]
        HAN_MODEL["HAN"]
        METAPATH2VEC["Metapath2vec"]
        TRANSE["TransE"]
        ROTATE["RotatE"]
    end
    
    GNN_SUP --> GCN_MODEL
    GNN_SUP --> GAT_MODEL
    GNN_SUP --> SAGE_MODEL
    
    NODE_CLASS --> GCN_MODEL
    NODE_CLASS --> GAT_MODEL
    
    GRAPH_CLASS --> GIN_MODEL
    GRAPH_CLASS --> DIFFPOOL
    
    LINK_PRED --> COMPGCN
    
    CLASSIC --> DEEPWALK_MODEL
    CLASSIC --> NODE2VEC_MODEL
    CLASSIC --> LINE_MODEL
    
    SSL --> DGI_MODEL
    SSL --> GRACE_MODEL
    SSL --> GRAPHMAE
    
    HETERO --> GTN_MODEL
    HETERO --> HAN_MODEL
    HETERO --> METAPATH2VEC
    
    KG --> TRANSE
    KG --> ROTATE
```

Sources: [README.md:123-124](), [docs/source/index.rst:19-30]()

### Graph Neural Networks

The largest category consists of neural network-based models for supervised learning tasks:

| Model Type | Key Models | Primary Use Case |
|------------|------------|------------------|
| **Message Passing** | GCN, GAT, GraphSAGE, GIN | Node/graph classification |
| **Attention-based** | GAT, Transformer variants | Complex node relationships |
| **Sampling-based** | GraphSAINT, FastGCN | Large-scale graphs |
| **Deep Networks** | GCNII, DAGNN, JKNet | Deep representation learning |

### Graph Embedding Models

Classical unsupervised methods for learning node representations:

| Model Family | Models | Technique |
|--------------|--------|-----------|
| **Random Walk** | DeepWalk, Node2vec | Skip-gram on graph walks |
| **Matrix Factorization** | HOPE, GraRep, NetMF | Spectral methods |
| **Proximity** | LINE, SDNE | Local/global structure preservation |

### Self-Supervised Learning Models

Modern contrastive and generative approaches:

| Approach | Models | Method |
|----------|--------|--------|
| **Contrastive** | DGI, GRACE, BGRL | Mutual information maximization |
| **Generative** | GraphMAE, GraphMAE2 | Masked autoencoding |
| **Augmentation** | GraphCL, SimGRACE | Data augmentation strategies |

Sources: [README.md:24](), [docs/source/index.rst:19]()

## BaseModel Interface

All models in CogDL inherit from the `BaseModel` class, which provides a standardized interface:

**BaseModel Class Structure**

```mermaid
classDiagram
    class BaseModel {
        +model_name: str
        +loss_fn: Optional
        +evaluator: Optional
        +add_args(parser)*
        +build_model_from_args(args)*
        +forward(*args)*
        +predict(data)
        +device: property
        +set_loss_fn(loss_fn)
    }
    
    class GCN {
        +num_features: int
        +num_classes: int
        +hidden_size: int
        +dropout: float
        +build_model_from_args(args)
        +forward(graph)
    }
    
    class GAT {
        +num_features: int
        +num_classes: int
        +hidden_size: int
        +num_heads: int
        +build_model_from_args(args)
        +forward(graph)
    }
    
    class DeepWalk {
        +embedding_size: int
        +walk_length: int
        +num_walks: int
        +build_model_from_args(args)
        +forward(graph)
    }
    
    BaseModel <|-- GCN
    BaseModel <|-- GAT
    BaseModel <|-- DeepWalk
```

The `BaseModel` class defines the core interface that all models must implement:

- `add_args()`: Add model-specific command-line arguments
- `build_model_from_args()`: Factory method to construct model instances
- `forward()`: Core model computation
- `predict()`: Inference interface (defaults to forward pass)

Sources: [cogdl/models/base_model.py:5-37]()

## Model Registration System

CogDL uses a registration system to dynamically load models based on string identifiers:

**Model Registration Flow**

```mermaid
sequenceDiagram
    participant USER as "User Code"
    participant BUILD as "build_model()"
    participant REG as "SUPPORTED_MODELS"
    participant IMPORT as "importlib"
    participant MODEL as "Model Class"
    
    USER->>BUILD: build_model("gcn", args)
    BUILD->>REG: lookup "gcn"
    REG->>BUILD: return "cogdl.models.nn.gcn"
    BUILD->>IMPORT: import_module("cogdl.models.nn.gcn")
    IMPORT->>BUILD: return module
    BUILD->>MODEL: getattr(module, "GCN")
    MODEL->>BUILD: return GCN class
    BUILD->>MODEL: GCN.build_model_from_args(args)
    MODEL->>BUILD: return model instance
    BUILD->>USER: return configured model
```

The registration system maps model names to their module paths, enabling:

- **Dynamic Loading**: Models are imported only when needed
- **Extensibility**: New models can be added without modifying core code
- **String-based Access**: Models can be specified by name in experiments

**Model Registry Structure**

```mermaid
graph LR
    subgraph "SUPPORTED_MODELS Dictionary"
        GCN_REG['"gcn" → "cogdl.models.nn.gcn"']
        GAT_REG['"gat" → "cogdl.models.nn.gat"']
        SAGE_REG['"graphsage" → "cogdl.models.nn.graphsage"']
        DW_REG['"deepwalk" → "cogdl.models.emb.deepwalk"']
        N2V_REG['"node2vec" → "cogdl.models.emb.node2vec"']
        DGI_REG['"dgi" → "cogdl.models.nn.dgi"']
    end
    
    subgraph "Module Paths"
        NN_DIR["cogdl/models/nn/"]
        EMB_DIR["cogdl/models/emb/"]
        
        GCN_FILE["gcn.py"]
        GAT_FILE["gat.py"]
        SAGE_FILE["graphsage.py"]
        DW_FILE["deepwalk.py"]
        N2V_FILE["node2vec.py"]
        DGI_FILE["dgi.py"]
    end
    
    GCN_REG --> NN_DIR
    GAT_REG --> NN_DIR
    SAGE_REG --> NN_DIR
    DGI_REG --> NN_DIR
    
    DW_REG --> EMB_DIR
    N2V_REG --> EMB_DIR
    
    NN_DIR --> GCN_FILE
    NN_DIR --> GAT_FILE
    NN_DIR --> SAGE_FILE
    NN_DIR --> DGI_FILE
    
    EMB_DIR --> DW_FILE
    EMB_DIR --> N2V_FILE
```

Sources: Based on CogDL's factory pattern described in high-level diagrams

## Model Directory Structure

CogDL organizes models into a clear directory hierarchy:

| Directory | Purpose | Example Models |
|-----------|---------|----------------|
| **`cogdl/models/nn/`** | Neural network models | GCN, GAT, GraphSAGE, DGI, GRACE |
| **`cogdl/models/emb/`** | Embedding models | DeepWalk, Node2vec, LINE, HOPE |
| **`cogdl/models/kg/`** | Knowledge graph models | TransE, RotatE, ComplEx |

Each model file typically contains:
- Model class inheriting from `BaseModel`
- Layer implementations
- Helper functions and utilities
- Model-specific configuration parameters

The consistent structure enables easy navigation and maintenance of the large model collection.

Sources: [README.md:123-124](), [cogdl/models/base_model.py:5-37]()

---

# Page: Graph Neural Networks

# Graph Neural Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cogdl/data/data.py](cogdl/data/data.py)
- [cogdl/layers/gcn_layer.py](cogdl/layers/gcn_layer.py)
- [cogdl/models/nn/gat.py](cogdl/models/nn/gat.py)
- [cogdl/models/nn/gcn.py](cogdl/models/nn/gcn.py)
- [cogdl/models/nn/grand.py](cogdl/models/nn/grand.py)
- [cogdl/models/nn/graphsage.py](cogdl/models/nn/graphsage.py)
- [cogdl/utils/sampling.py](cogdl/utils/sampling.py)
- [cogdl/utils/utils.py](cogdl/utils/utils.py)
- [cogdl/wrappers/data_wrapper/__init__.py](cogdl/wrappers/data_wrapper/__init__.py)
- [cogdl/wrappers/data_wrapper/node_classification/__init__.py](cogdl/wrappers/data_wrapper/node_classification/__init__.py)
- [cogdl/wrappers/data_wrapper/node_classification/unsup_graphsage_dw.py](cogdl/wrappers/data_wrapper/node_classification/unsup_graphsage_dw.py)
- [cogdl/wrappers/default_match.py](cogdl/wrappers/default_match.py)
- [cogdl/wrappers/model_wrapper/__init__.py](cogdl/wrappers/model_wrapper/__init__.py)
- [cogdl/wrappers/model_wrapper/node_classification/unsup_graphsage_mw.py](cogdl/wrappers/model_wrapper/node_classification/unsup_graphsage_mw.py)
- [scripts/train.py](scripts/train.py)
- [tests/models/ssl/test_contrastive_models.py](tests/models/ssl/test_contrastive_models.py)
- [tests/tasks/test_node_classification.py](tests/tasks/test_node_classification.py)

</details>



This document covers CogDL's comprehensive Graph Neural Network (GNN) implementations, including their architectures, layer components, and integration patterns within the framework. For graph embedding methods like DeepWalk and Node2vec, see [Graph Embedding Models](#4.2). For graph-level prediction tasks, see [Graph Classification Models](#4.3).

## Architecture Overview

CogDL implements GNNs through a layered architecture where models inherit from `BaseModel` and compose reusable layer components. The framework supports both message-passing GNNs and spectral approaches, with extensive sampling strategies for scalability.

```mermaid
graph TB
    subgraph "Model Layer"
        GCN["GCN"]
        GAT["GAT"] 
        SAGE["SAGE"]
        GRAND["Grand"]
        GCNII["GCNII"]
        OTHER["Other GNN Models"]
    end
    
    subgraph "Layer Components"
        GCNLAYER["GCNLayer"]
        GATLAYER["GATLayer"]
        SAGELAYER["SAGELayer"]
        CUSTOM["Custom Layers"]
    end
    
    subgraph "Base Infrastructure"
        BASEMODEL["BaseModel"]
        GRAPH["Graph"]
        SPMM["spmm()"]
        UTILS["Utility Functions"]
    end
    
    subgraph "Training Integration"
        WRAPPER["ModelWrapper"]
        DATAWRAPPER["DataWrapper"] 
        TRAINER["Trainer"]
    end
    
    GCN --> GCNLAYER
    GAT --> GATLAYER
    SAGE --> SAGELAYER
    GRAND --> CUSTOM
    
    GCNLAYER --> BASEMODEL
    GATLAYER --> BASEMODEL
    SAGELAYER --> BASEMODEL
    
    GCNLAYER --> SPMM
    GATLAYER --> SPMM
    SAGELAYER --> GRAPH
    
    GCN --> WRAPPER
    GAT --> WRAPPER
    SAGE --> DATAWRAPPER
    
    WRAPPER --> TRAINER
    DATAWRAPPER --> TRAINER
```

Sources: [cogdl/models/nn/gcn.py:1-78](), [cogdl/models/nn/gat.py:1-107](), [cogdl/models/nn/graphsage.py:1-207](), [cogdl/layers/gcn_layer.py:1-65]()

## Core GNN Models

### Message-Passing GNNs

CogDL implements the fundamental message-passing GNN architectures that form the basis of modern graph neural networks:

| Model | Class Name | Key Features | Layer Component |
|-------|------------|--------------|-----------------|
| GCN | `GCN` | Spectral convolution, symmetric normalization | `GCNLayer` |
| GAT | `GAT` | Multi-head attention, learnable edge weights | `GATLayer` |
| GraphSAGE | `SAGE`, `Graphsage` | Neighbor sampling, inductive learning | `SAGELayer` |
| GRAND | `Grand` | Random propagation, data augmentation | Custom implementation |
| GCNII | `GCNII` | Initial residual, identity mapping | Custom layers |
| MixHop | `MixHop` | Multi-hop neighborhoods, different powers | Custom implementation |

```mermaid
graph LR
    subgraph "GCN Family"
        GCN_MODEL["GCN"]
        GCN_LAYER["GCNLayer"] 
        GCN_FORWARD["forward()"]
        SYM_NORM["graph.sym_norm()"]
        SPMM_OP["spmm(graph, support)"]
    end
    
    subgraph "GAT Family"
        GAT_MODEL["GAT"]
        GAT_LAYER["GATLayer"]
        ATTENTION["Multi-head Attention"]
        ATTN_DROP["attn_drop"]
    end
    
    subgraph "SAGE Family"  
        SAGE_MODEL["SAGE"]
        GRAPHSAGE["Graphsage"]
        SAGE_LAYER["SAGELayer"]
        SAMPLING["sage_sampler()"]
        INFERENCE["inference()"]
    end
    
    GCN_MODEL --> GCN_LAYER
    GCN_LAYER --> GCN_FORWARD
    GCN_FORWARD --> SYM_NORM
    GCN_FORWARD --> SPMM_OP
    
    GAT_MODEL --> GAT_LAYER
    GAT_LAYER --> ATTENTION
    GAT_LAYER --> ATTN_DROP
    
    SAGE_MODEL --> SAGE_LAYER
    GRAPHSAGE --> SAGE_LAYER
    SAGE_LAYER --> SAMPLING
    GRAPHSAGE --> INFERENCE
```

Sources: [cogdl/models/nn/gcn.py:7-78](), [cogdl/models/nn/gat.py:8-107](), [cogdl/models/nn/graphsage.py:35-207](), [tests/tasks/test_node_classification.py:5-546]()

### Advanced GNN Architectures

CogDL includes sophisticated GNN variants that address specific limitations of basic message-passing:

```mermaid
graph TB
    subgraph "Deep GNNs"
        DEEPERGCN["DeeperGCN"]
        GCNII_MODEL["GCNII"] 
        RESIDUAL["Residual Connections"]
        NORMALIZATION["Layer Normalization"]
    end
    
    subgraph "Sampling-based"
        PPRGO["PPRGo"]
        SIGN_MODEL["SIGN"]
        PRECOMPUTE["Precomputed Features"]
        PPR_SAMPLING["PPR Sampling"]
    end
    
    subgraph "Regularized GNNs"
        GRAND_MODEL["Grand"]
        DROPEDGE["DropEdge variants"]
        RANDOM_PROP["rand_prop()"]
        DROP_NODE["drop_node()"]
    end
    
    subgraph "Spectral Methods"
        SGC["SGC"]
        PPNP_MODEL["PPNP/APPNP"]
        CHEBYSHEV["Chebyshev"]
        SPECTRAL_CONV["Spectral Convolution"]
    end
    
    DEEPERGCN --> RESIDUAL
    GCNII_MODEL --> NORMALIZATION
    
    PPRGO --> PPR_SAMPLING  
    SIGN_MODEL --> PRECOMPUTE
    
    GRAND_MODEL --> RANDOM_PROP
    GRAND_MODEL --> DROP_NODE
    DROPEDGE --> RANDOM_PROP
    
    SGC --> SPECTRAL_CONV
    PPNP_MODEL --> SPECTRAL_CONV
```

Sources: [tests/tasks/test_node_classification.py:233-254](), [tests/tasks/test_node_classification.py:256-268](), [tests/tasks/test_node_classification.py:271-291](), [cogdl/models/nn/grand.py:9-130]()

## Layer-Level Components

### GCNLayer Implementation

The `GCNLayer` serves as the fundamental building block for graph convolution operations:

```mermaid
graph LR
    subgraph "GCNLayer Structure"
        INPUT["Input Features"]
        LINEAR["nn.Linear()"]
        SUPPORT["support = linear(x)"]
        SPMM_CALL["spmm(graph, support)"]
        NORM_LAYER["Normalization"]
        ACTIVATION["Activation"]
        RESIDUAL_CONN["Residual Connection"]
        DROPOUT_LAYER["Dropout"]
        OUTPUT["Output Features"]
    end
    
    INPUT --> LINEAR
    LINEAR --> SUPPORT
    SUPPORT --> SPMM_CALL
    SPMM_CALL --> NORM_LAYER
    NORM_LAYER --> ACTIVATION
    ACTIVATION --> RESIDUAL_CONN
    RESIDUAL_CONN --> DROPOUT_LAYER
    DROPOUT_LAYER --> OUTPUT
```

The `GCNLayer` constructor accepts parameters for dropout, activation, residual connections, and normalization:

```python
GCNLayer(
    in_features, out_features, 
    dropout=0.0, activation=None, 
    residual=False, norm=None, bias=True
)
```

Sources: [cogdl/layers/gcn_layer.py:9-65](), [cogdl/models/nn/gcn.py:50-62]()

### Layer Composition Patterns

GNN models compose layers using consistent patterns for multi-layer architectures:

```mermaid
graph TB
    subgraph "Multi-layer GNN Pattern"
        SHAPES["shapes = [in_feats] + [hidden_size] * (num_layers-1) + [out_feats]"]
        MODULE_LIST["nn.ModuleList()"]
        LAYER_LOOP["Layer Construction Loop"]
        FORWARD_LOOP["Forward Pass Loop"]
    end
    
    subgraph "Layer Configuration"
        HIDDEN_LAYERS["Hidden Layers: dropout, activation, norm, residual"]
        OUTPUT_LAYER["Output Layer: no dropout, no activation"]
        CONDITIONAL["Conditional Parameters"]
    end
    
    SHAPES --> MODULE_LIST
    MODULE_LIST --> LAYER_LOOP
    LAYER_LOOP --> HIDDEN_LAYERS
    LAYER_LOOP --> OUTPUT_LAYER
    HIDDEN_LAYERS --> CONDITIONAL
    OUTPUT_LAYER --> CONDITIONAL
    
    MODULE_LIST --> FORWARD_LOOP
```

Sources: [cogdl/models/nn/gcn.py:49-62](), [cogdl/models/nn/gat.py:71-92](), [cogdl/models/nn/graphsage.py:162-185]()

## Sampling and Scalability

### GraphSAGE Sampling Strategy

GraphSAGE implements neighbor sampling for scalable training on large graphs:

```mermaid
graph TB
    subgraph "GraphSAGE Sampling"
        ADJLIST["adjlist = {}"]
        SAGE_SAMPLER["sage_sampler()"]
        SAMPLE_LIST["sample_list"]
        EDGE_IDX["edge_idx tensor"]
    end
    
    subgraph "Sampling Process"
        BUILD_ADJ["Build adjacency list"]
        RANDOM_SAMPLE["random.sample()"]
        NUM_SAMPLE["num_sample parameter"]
        EXTEND_LIST["extend sample_list"]
    end
    
    subgraph "Training Integration"
        MINI_FORWARD["mini_forward()"]
        LOCAL_GRAPH["graph.local_graph()"]
        CLEAR_ADJ["adjlist.clear()"]
    end
    
    ADJLIST --> BUILD_ADJ
    BUILD_ADJ --> SAGE_SAMPLER
    SAGE_SAMPLER --> RANDOM_SAMPLE
    RANDOM_SAMPLE --> NUM_SAMPLE
    NUM_SAMPLE --> EXTEND_LIST
    EXTEND_LIST --> SAMPLE_LIST
    SAMPLE_LIST --> EDGE_IDX
    
    EDGE_IDX --> MINI_FORWARD
    MINI_FORWARD --> LOCAL_GRAPH
    LOCAL_GRAPH --> CLEAR_ADJ
```

Sources: [cogdl/models/nn/graphsage.py:13-33](), [cogdl/models/nn/graphsage.py:78-90]()

### Data Wrapper Integration

GNN models integrate with specialized data wrappers for different sampling strategies:

| Model | Data Wrapper | Sampling Strategy |
|-------|--------------|------------------|
| GraphSAGE | `GraphSAGEDataWrapper` | Neighbor sampling with batch processing |
| Unsupervised GraphSAGE | `UnsupGraphSAGEDataWrapper` | Negative sampling for unsupervised learning |
| Cluster GCN | `ClusterWrapper` | Graph clustering for mini-batch training |
| PPRGo | `PPRGoDataWrapper` | Personalized PageRank sampling |
| SAGN | `SAGNDataWrapper` | Multi-hop neighborhood sampling |

Sources: [cogdl/wrappers/data_wrapper/node_classification/__init__.py:1-9](), [cogdl/wrappers/data_wrapper/node_classification/unsup_graphsage_dw.py:5-71]()

## Model Configuration and Training

### Argument System

GNN models implement standardized argument parsing through the `add_args` static method:

```mermaid
graph LR
    subgraph "Common Arguments"
        NUM_FEATURES["--num-features"]
        NUM_CLASSES["--num-classes"] 
        NUM_LAYERS["--num-layers"]
        HIDDEN_SIZE["--hidden-size"]
        DROPOUT["--dropout"]
        ACTIVATION["--activation"]
        RESIDUAL["--residual"]
        NORM["--norm"]
    end
    
    subgraph "Model-Specific Arguments"
        GAT_ARGS["GAT: --nhead, --attn-drop, --alpha"]
        SAGE_ARGS["SAGE: --aggr, --normalize, --sample-size"]
        GRAND_ARGS["GRAND: --order, --dropnode-rate, --bn"]
    end
    
    subgraph "Build Process"
        ADD_ARGS["add_args(parser)"]
        BUILD_MODEL["build_model_from_args(args)"]
        INSTANTIATE["Model Instantiation"]
    end
    
    NUM_FEATURES --> ADD_ARGS
    NUM_CLASSES --> ADD_ARGS
    GAT_ARGS --> ADD_ARGS
    SAGE_ARGS --> ADD_ARGS
    
    ADD_ARGS --> BUILD_MODEL
    BUILD_MODEL --> INSTANTIATE
```

Sources: [cogdl/models/nn/gcn.py:18-43](), [cogdl/models/nn/gat.py:21-52](), [cogdl/models/nn/graphsage.py:36-58]()

### Training Patterns

Different GNN models support various training paradigms:

```mermaid
graph TB
    subgraph "Supervised Training"
        FULL_BATCH["Full-batch Training"]
        NODE_CLASSIFICATION["Node Classification"]
        CROSS_ENTROPY["Cross-entropy Loss"]
    end
    
    subgraph "Unsupervised Training"
        UNSUP_GRAPHSAGE["UnsupGraphsage"]
        NEGATIVE_SAMPLING["Negative Sampling"]
        LOGSIGMOID_LOSS["LogSigmoid Loss"]
    end
    
    subgraph "Self-Supervised Training"
        DGI_WRAPPER["DGI Wrapper"] 
        CONTRASTIVE["Contrastive Learning"]
        MUTUAL_INFO["Mutual Information"]
    end
    
    subgraph "Multi-Task Training"
        AUXILIARY_TASK["Auxiliary Tasks"]
        CONSISTENCY_LOSS["Consistency Loss"]
        AUGMENTATION["Data Augmentation"]
    end
    
    FULL_BATCH --> NODE_CLASSIFICATION
    NODE_CLASSIFICATION --> CROSS_ENTROPY
    
    UNSUP_GRAPHSAGE --> NEGATIVE_SAMPLING
    NEGATIVE_SAMPLING --> LOGSIGMOID_LOSS
    
    DGI_WRAPPER --> CONTRASTIVE
    CONTRASTIVE --> MUTUAL_INFO
    
    AUXILIARY_TASK --> CONSISTENCY_LOSS
    CONSISTENCY_LOSS --> AUGMENTATION
```

Sources: [cogdl/wrappers/model_wrapper/node_classification/unsup_graphsage_mw.py:8-56](), [tests/tasks/test_node_classification.py:27-31](), [tests/models/ssl/test_contrastive_models.py:35-96]()

## Testing and Validation

CogDL provides comprehensive testing for all GNN implementations through the test suite:

```mermaid
graph LR
    subgraph "Test Infrastructure"
        DEFAULT_DICT["default_dict configuration"]
        GET_ARGS["get_default_args_for_nc()"]
        TRAIN_CALL["train(args)"]
        ASSERT_ACC["assert 0 <= ret['test_acc'] <= 1"]
    end
    
    subgraph "Model Test Coverage"
        GCN_TEST["test_gcn_cora()"]
        GAT_TEST["test_gat_cora()"]
        SAGE_TEST["test_graphsage_cora()"]
        GRAND_TEST["test_grand_cora()"]
        OTHERS["40+ GNN model tests"]
    end
    
    subgraph "Test Parameters"
        SMALL_CONFIG["Small model configurations"]
        FAST_TRAINING["Few epochs for speed"]
        MULTIPLE_DATASETS["Cora, CiteSeer, PubMed"]
        VARIANT_TESTING["Different hyperparameters"]
    end
    
    DEFAULT_DICT --> GET_ARGS
    GET_ARGS --> TRAIN_CALL
    TRAIN_CALL --> ASSERT_ACC
    
    GCN_TEST --> SMALL_CONFIG
    GAT_TEST --> FAST_TRAINING
    SAGE_TEST --> MULTIPLE_DATASETS
    GRAND_TEST --> VARIANT_TESTING
```

The test suite validates model functionality with configurations optimized for CI/CD pipelines while ensuring all architectural components work correctly.

Sources: [tests/tasks/test_node_classification.py:8-546](), [tests/models/ssl/test_contrastive_models.py:7-96]()

---

# Page: Graph Embedding Models

# Graph Embedding Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cogdl/models/emb/deepwalk.py](cogdl/models/emb/deepwalk.py)
- [cogdl/models/emb/dgk.py](cogdl/models/emb/dgk.py)
- [cogdl/models/emb/gatne.py](cogdl/models/emb/gatne.py)
- [cogdl/models/emb/graph2vec.py](cogdl/models/emb/graph2vec.py)
- [cogdl/models/emb/metapath2vec.py](cogdl/models/emb/metapath2vec.py)
- [cogdl/models/emb/node2vec.py](cogdl/models/emb/node2vec.py)
- [cogdl/models/nn/gdc_gcn.py](cogdl/models/nn/gdc_gcn.py)
- [cogdl/models/nn/grace.py](cogdl/models/nn/grace.py)
- [tests/datasets/test_customized_data.py](tests/datasets/test_customized_data.py)
- [tests/models/emb/test_deepwalk.py](tests/models/emb/test_deepwalk.py)
- [tests/test_experiments.py](tests/test_experiments.py)

</details>



This document covers CogDL's graph embedding model implementations, which learn low-dimensional vector representations of nodes, edges, or entire graphs without requiring labeled data. These models use techniques like random walks, matrix factorization, and neural networks to encode graph structure into embeddings suitable for downstream tasks.

For supervised graph neural networks that learn representations through task-specific training, see [Graph Neural Networks](#4.1). For self-supervised contrastive learning approaches, see [Self-Supervised Learning Models](#4.6).

## Model Architecture and Integration

Graph embedding models in CogDL inherit from the `BaseModel` class and implement the standard model interface. They are primarily unsupervised methods that learn node or graph representations through structural patterns.

### Embedding Model Hierarchy

```mermaid
graph TD
    BaseModel["BaseModel<br/>cogdl.models.BaseModel"]
    
    subgraph "Node Embedding Models"
        DeepWalk["DeepWalk<br/>cogdl.models.emb.deepwalk"]
        Node2vec["Node2vec<br/>cogdl.models.emb.node2vec"]
        Metapath2vec["Metapath2vec<br/>cogdl.models.emb.metapath2vec"]
        GATNE["GATNE<br/>cogdl.models.emb.gatne"]
    end
    
    subgraph "Graph Embedding Models"
        Graph2Vec["Graph2Vec<br/>cogdl.models.emb.graph2vec"]
        DeepGraphKernel["DeepGraphKernel<br/>cogdl.models.emb.dgk"]
    end
    
    BaseModel --> DeepWalk
    BaseModel --> Node2vec
    BaseModel --> Metapath2vec
    BaseModel --> GATNE
    BaseModel --> Graph2Vec
    BaseModel --> DeepGraphKernel
```

**Sources:** [cogdl/models/emb/deepwalk.py:8-11](), [cogdl/models/emb/node2vec.py:9-12](), [cogdl/models/emb/gatne.py:14-17](), [cogdl/models/emb/metapath2vec.py:5-8](), [cogdl/models/emb/graph2vec.py:10-13](), [cogdl/models/emb/dgk.py:8-11]()

### Model Factory Integration

Graph embedding models integrate with CogDL's factory system through standardized interfaces:

```mermaid
graph LR
    subgraph "Factory System"
        SUPPORTED_MODELS["SUPPORTED_MODELS<br/>Registry"]
        build_model["build_model()<br/>Factory Function"]
    end
    
    subgraph "Model Construction"
        add_args["add_args()<br/>Static Method"]
        build_model_from_args["build_model_from_args()<br/>Class Method"]
        ModelInstance["Model Instance"]
    end
    
    subgraph "Training Integration"
        forward["forward()<br/>Training Loop"]
        EmbeddingOutput["Embedding Matrix<br/>numpy.ndarray"]
    end
    
    SUPPORTED_MODELS --> build_model
    build_model --> add_args
    add_args --> build_model_from_args
    build_model_from_args --> ModelInstance
    ModelInstance --> forward
    forward --> EmbeddingOutput
```

**Sources:** [cogdl/models/emb/deepwalk.py:24-43](), [cogdl/models/emb/node2vec.py:27-59](), [cogdl/models/emb/gatne.py:36-79]()

## Random Walk-Based Models

### DeepWalk Implementation

The `DeepWalk` class implements the foundational random walk embedding approach:

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| Random Walk Generation | `_simulate_walks()`, `_walk()` | Generate node sequences |
| Word2Vec Training | `gensim.models.Word2Vec` | Learn embeddings from walks |
| Embedding Extraction | Numpy indexing | Convert to matrix format |

```mermaid
graph TD
    GraphInput["Graph Input<br/>cogdl.data.Graph"]
    to_networkx["to_networkx()<br/>Convert to NetworkX"]
    NetworkXGraph["NetworkX Graph<br/>self.G"]
    
    simulate_walks["_simulate_walks()<br/>Generate Random Walks"]
    walks_list["Walks List<br/>List[List[int]]"]
    
    word2vec_training["Word2Vec Training<br/>gensim.models.Word2Vec"]
    word2vec_model["Word2Vec Model<br/>Trained Embeddings"]
    
    extract_embeddings["Extract Embeddings<br/>model.wv[node_id]"]
    embedding_matrix["Embedding Matrix<br/>numpy.ndarray"]
    
    GraphInput --> to_networkx
    to_networkx --> NetworkXGraph
    NetworkXGraph --> simulate_walks
    simulate_walks --> walks_list
    walks_list --> word2vec_training
    word2vec_training --> word2vec_model
    word2vec_model --> extract_embeddings
    extract_embeddings --> embedding_matrix
```

**Sources:** [cogdl/models/emb/deepwalk.py:54-80](), [cogdl/models/emb/deepwalk.py:82-105]()

### Node2vec Biased Random Walks

The `Node2vec` class extends DeepWalk with biased random walks using return parameter `p` and in-out parameter `q`:

Key implementation details:
- **Preprocessing**: `_preprocess_transition_probs()` computes alias sampling tables [cogdl/models/emb/node2vec.py:159-195]()
- **Biased Walking**: `_node2vec_walk()` uses alias sampling for efficient biased selection [cogdl/models/emb/node2vec.py:105-126]()
- **Edge Probability Computation**: `_get_alias_edge()` handles second-order random walk probabilities [cogdl/models/emb/node2vec.py:143-157]()

**Sources:** [cogdl/models/emb/node2vec.py:72-103](), [cogdl/models/emb/node2vec.py:105-195]()

## Heterogeneous Graph Embeddings

### GATNE Architecture

The `GATNE` (Graph Attention Networks for Network Embedding) model handles multiplex heterogeneous networks:

```mermaid
graph TD
    subgraph "Input Processing"
        NetworkData["network_data<br/>Dict[edge_type, edges]"]
        GenerateWalks["generate_walks()<br/>Metapath-guided walks"]
        WalkData["all_walks<br/>List[List[walks]]"]
    end
    
    subgraph "Model Components"
        GATNEModel["GATNEModel<br/>PyTorch Module"]
        NodeEmbeddings["node_embeddings<br/>Parameter"]
        TypeEmbeddings["node_type_embeddings<br/>Parameter"]
        AttentionWeights["trans_weights_s1, s2<br/>Attention Parameters"]
    end
    
    subgraph "Loss Function"
        NSLoss["NSLoss<br/>Negative Sampling Loss"]
        SampleWeights["sample_weights<br/>Frequency-based sampling"]
    end
    
    NetworkData --> GenerateWalks
    GenerateWalks --> WalkData
    WalkData --> GATNEModel
    GATNEModel --> NodeEmbeddings
    GATNEModel --> TypeEmbeddings
    GATNEModel --> AttentionWeights
    GATNEModel --> NSLoss
    NSLoss --> SampleWeights
```

**Sources:** [cogdl/models/emb/gatne.py:111-194](), [cogdl/models/emb/gatne.py:197-241](), [cogdl/models/emb/gatne.py:244-269]()

### Metapath2vec for Heterogeneous Networks

The `Metapath2vec` class implements metapath-guided random walks for heterogeneous graph embeddings:

Key features:
- **Schema-based Walking**: Walks follow predefined metapath schemas like "0-1-0,0-2-0" [cogdl/models/emb/metapath2vec.py:87-106]()
- **Node Type Constraints**: Each step in the walk respects node type transitions [cogdl/models/emb/metapath2vec.py:98-100]()
- **Multiple Metapaths**: Supports multiple metapath patterns for comprehensive coverage [cogdl/models/emb/metapath2vec.py:108-125]()

**Sources:** [cogdl/models/emb/metapath2vec.py:66-85](), [cogdl/models/emb/metapath2vec.py:87-125]()

## Graph-Level Embeddings

### Graph2Vec Implementation

The `Graph2Vec` class learns embeddings for entire graphs using Weisfeiler-Lehman graph labeling:

| Phase | Method | Purpose |
|-------|--------|---------|
| Feature Extraction | `feature_extractor()` | Extract WL features from graphs |
| WL Iterations | `wl_iterations()` | Generate graph-level features |
| Doc2Vec Training | `gensim.models.doc2vec.Doc2Vec` | Learn graph embeddings |

```mermaid
graph TD
    GraphList["List of Graphs<br/>List[cogdl.data.Graph]"]
    FeatureExtractor["feature_extractor()<br/>Parallel Processing"]
    
    subgraph "WL Feature Generation"
        WLIterations["wl_iterations()<br/>Graph Labeling"]
        HashFeatures["Hash Features<br/>MD5 Hashing"]
        TaggedDocs["TaggedDocument<br/>Gensim Format"]
    end
    
    subgraph "Doc2Vec Training"
        Doc2VecModel["Doc2Vec<br/>gensim.models.doc2vec"]
        GraphEmbeddings["Graph Embeddings<br/>numpy.ndarray"]
    end
    
    GraphList --> FeatureExtractor
    FeatureExtractor --> WLIterations
    WLIterations --> HashFeatures
    HashFeatures --> TaggedDocs
    TaggedDocs --> Doc2VecModel
    Doc2VecModel --> GraphEmbeddings
```

**Sources:** [cogdl/models/emb/graph2vec.py:50-78](), [cogdl/models/emb/graph2vec.py:94-111]()

### DeepGraphKernel (DGK)

The `DeepGraphKernel` class combines graph kernel methods with deep learning:

- **WL Feature Generation**: Similar to Graph2Vec but uses Word2Vec instead of Doc2Vec [cogdl/models/emb/dgk.py:83-99]()
- **Kernel Matrix Construction**: Computes similarity matrix between graph representations [cogdl/models/emb/dgk.py:99-111]()
- **Graph Classification**: Suitable for supervised graph classification tasks

**Sources:** [cogdl/models/emb/dgk.py:41-68](), [cogdl/models/emb/dgk.py:83-111]()

## Training and Usage Patterns

### Standard Training Workflow

All embedding models follow a consistent training pattern:

```mermaid
graph LR
    subgraph "Model Initialization"
        Args["Arguments<br/>Hyperparameters"]
        ModelCreation["build_model_from_args()<br/>Model Instance"]
    end
    
    subgraph "Data Processing"
        GraphData["Graph Data<br/>cogdl.data.Graph"]
        ForwardPass["forward()<br/>Training Logic"]
    end
    
    subgraph "Output Generation"
        Embeddings["Embeddings<br/>numpy.ndarray or dict"]
        SaveEmbeddings["save_embedding()<br/>Optional Persistence"]
    end
    
    Args --> ModelCreation
    ModelCreation --> GraphData
    GraphData --> ForwardPass
    ForwardPass --> Embeddings
    Embeddings --> SaveEmbeddings
```

**Sources:** [cogdl/models/emb/deepwalk.py:42-43](), [cogdl/models/emb/node2vec.py:48-59](), [cogdl/models/emb/gatne.py:64-79]()

### Integration with Experiment Framework

Graph embedding models integrate seamlessly with CogDL's experiment system:

```python
# Example usage through experiment API
results = experiment(
    task="node_classification",
    dataset="cora", 
    model="deepwalk",
    hidden_size=128,
    walk_length=80,
    walk_num=40
)
```

The models are registered in CogDL's model factory and can be instantiated through string identifiers in the experiment configuration.

**Sources:** [tests/test_experiments.py:36-41](), [tests/datasets/test_customized_data.py:60-64]()

## Model-Specific Parameters

### Common Parameters

| Parameter | Models | Default | Purpose |
|-----------|--------|---------|---------|
| `hidden_size` | All node embedding models | 128 | Embedding dimension |
| `walk_length` | DeepWalk, Node2vec, Metapath2vec | 80 | Random walk length |
| `walk_num` | DeepWalk, Node2vec, Metapath2vec | 40 | Walks per node |
| `window_size` | Most models | 5 | Skip-gram context window |
| `worker` | Most models | 10 | Parallel workers |

### Model-Specific Parameters

**Node2vec**: `p` (return parameter), `q` (in-out parameter) for biased walks [cogdl/models/emb/node2vec.py:41-44]()

**GATNE**: `edge_dim`, `att_dim`, `negative_samples`, `neighbor_samples` for attention mechanisms [cogdl/models/emb/gatne.py:52-59]()

**Graph2Vec/DGK**: `iteration` for WL iterations, `min_count` for vocabulary filtering [cogdl/models/emb/graph2vec.py:33-35]()

**Sources:** [cogdl/models/emb/deepwalk.py:28-38](), [cogdl/models/emb/node2vec.py:31-45](), [cogdl/models/emb/gatne.py:40-61](), [cogdl/models/emb/graph2vec.py:28-35]()

---

# Page: Graph Classification Models

# Graph Classification Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cogdl/models/nn/diffpool.py](cogdl/models/nn/diffpool.py)
- [cogdl/models/nn/gin.py](cogdl/models/nn/gin.py)
- [cogdl/models/nn/infograph.py](cogdl/models/nn/infograph.py)
- [cogdl/models/nn/patchy_san.py](cogdl/models/nn/patchy_san.py)
- [cogdl/models/nn/sortpool.py](cogdl/models/nn/sortpool.py)

</details>



This document covers CogDL's implementation of models designed for graph-level prediction tasks, where the goal is to classify entire graphs rather than individual nodes or edges. These models handle variable-sized input graphs and produce fixed-size graph-level representations for downstream classification.

For node-level classification tasks, see [Graph Neural Networks](#4.1). For graph embedding methods that produce unsupervised representations, see [Graph Embedding Models](#4.2).

## Overview

Graph classification models in CogDL solve the fundamental challenge of learning representations for entire graphs of varying sizes and structures. Unlike node classification, these models must aggregate information across all nodes and edges to produce a single prediction for each graph.

The key technical challenges addressed include:
- **Variable graph sizes**: Input graphs can have different numbers of nodes and edges
- **Permutation invariance**: Graph representations should be invariant to node ordering
- **Hierarchical pooling**: Effective strategies for reducing graph-level information
- **Batch processing**: Efficient handling of multiple graphs in mini-batches

## Architecture Patterns

Graph classification models in CogDL follow several common architectural patterns:

```mermaid
graph TD
    subgraph "Input Processing"
        GRAPH["Graph Data<br/>(x, edge_index, batch)"]
        BATCH_PROC["Batch Processing<br/>batch.batch indices"]
    end
    
    subgraph "Feature Learning"
        GNN_LAYERS["GNN Layers<br/>GCN, GAT, SAGE, GIN"]
        NODE_REPR["Node Representations<br/>Variable size per graph"]
    end
    
    subgraph "Pooling Strategies"
        GLOBAL_POOL["Global Pooling<br/>sum, mean, max"]
        HIER_POOL["Hierarchical Pooling<br/>DiffPool, SAGPool"]
        SORT_POOL["SortPool<br/>Fixed-size via sorting"]
        SET2SET["Set2Set<br/>LSTM-based pooling"]
    end
    
    subgraph "Classification"
        GRAPH_REPR["Graph Representation<br/>Fixed-size vectors"]
        CLASSIFIER["Classification Head<br/>Linear layers"]
        PRED["Predictions<br/>Class probabilities"]
    end
    
    GRAPH --> BATCH_PROC
    BATCH_PROC --> GNN_LAYERS
    GNN_LAYERS --> NODE_REPR
    NODE_REPR --> GLOBAL_POOL
    NODE_REPR --> HIER_POOL
    NODE_REPR --> SORT_POOL
    NODE_REPR --> SET2SET
    GLOBAL_POOL --> GRAPH_REPR
    HIER_POOL --> GRAPH_REPR
    SORT_POOL --> GRAPH_REPR
    SET2SET --> GRAPH_REPR
    GRAPH_REPR --> CLASSIFIER
    CLASSIFIER --> PRED
```

**Architecture Overview**: Common patterns in CogDL graph classification models showing the flow from variable-sized graph inputs to fixed-size predictions.

Sources: [cogdl/models/nn/diffpool.py:1-429](), [cogdl/models/nn/gin.py:1-115](), [cogdl/models/nn/sortpool.py:1-137](), [cogdl/models/nn/infograph.py:1-175]()

## Model Implementations

### DiffPool (Differentiable Pooling)

DiffPool implements hierarchical graph pooling through learnable assignment matrices. The model progressively coarsens graph representations while preserving important structural information.

```mermaid
graph TD
    subgraph "DiffPool Architecture"
        INPUT["Input Graph<br/>batch.x, batch.edge_index"]
        BEFORE_POOL["GraphSAGE Layers<br/>self.before_pooling"]
        
        subgraph "Pooling Layer"
            EMBED_GNN["Embedding GNN<br/>self.embd_gnn"]
            POOL_GNN["Pooling GNN<br/>self.pool_gnn"]
            SOFTMAX["Softmax Assignment<br/>F.softmax()"]
            MATMUL["Matrix Multiplication<br/>S^T * X, S^T * A * S"]
        end
        
        AFTER_POOL["Post-pooling GNN<br/>BatchedGraphSAGE"]
        
        subgraph "Loss Components"
            LINK_LOSS["Link Prediction Loss<br/>LinkPredLoss"]
            ENTROPY_LOSS["Entropy Loss<br/>EntropyLoss"]
        end
        
        CLASSIFIER["Classification Head<br/>self.fc"]
        OUTPUT["Graph Predictions"]
    end
    
    INPUT --> BEFORE_POOL
    BEFORE_POOL --> EMBED_GNN
    BEFORE_POOL --> POOL_GNN
    EMBED_GNN --> MATMUL
    POOL_GNN --> SOFTMAX
    SOFTMAX --> MATMUL
    MATMUL --> AFTER_POOL
    AFTER_POOL --> CLASSIFIER
    CLASSIFIER --> OUTPUT
    
    SOFTMAX --> LINK_LOSS
    SOFTMAX --> ENTROPY_LOSS
```

**DiffPool Model Architecture**: Shows the dual-pathway design with embedding and pooling GNNs, plus auxiliary losses for training stability.

Key implementation details:

- **Dual GNN Architecture**: Uses separate GraphSAGE networks for node embeddings and pooling assignments [cogdl/models/nn/diffpool.py:147-148]()
- **Assignment Matrix**: Softmax-normalized pooling assignments create coarsened graph structure [cogdl/models/nn/diffpool.py:154]()
- **Auxiliary Losses**: Link prediction and entropy losses ensure meaningful pooling [cogdl/models/nn/diffpool.py:219-226]()
- **Batched Processing**: Handles multiple graphs through batch-aware tensor operations [cogdl/models/nn/diffpool.py:248-258]()

| Component | Class | Purpose |
|-----------|-------|---------|
| Main Model | `DiffPool` | Hierarchical pooling for graph classification |
| Pooling Layer | `BatchedDiffPoolLayer` | Single differentiable pooling operation |
| Base GNN | `GraphSAGE` | Node feature learning before pooling |
| Batched GNN | `BatchedGraphSAGE` | Efficient batch processing after pooling |

Sources: [cogdl/models/nn/diffpool.py:261-429](), [cogdl/models/nn/diffpool.py:113-187](), [cogdl/models/nn/diffpool.py:31-77]()

### GIN (Graph Isomorphism Network)

GIN maximizes discriminative power by using injective aggregation functions and combining representations from all layers.

```mermaid
graph TD
    subgraph "GIN Architecture"
        INPUT["batch.x<br/>Node Features"]
        
        subgraph "Multi-layer Processing"
            GIN1["GINLayer 1<br/>MLP(in_feats → hidden)"]
            BN1["BatchNorm1d<br/>self.batch_norm[0]"]
            RELU1["ReLU Activation"]
            
            GIN2["GINLayer 2<br/>MLP(hidden → hidden)"]
            BN2["BatchNorm1d<br/>self.batch_norm[1]"]
            RELU2["ReLU Activation"]
            
            DOTS["..."]
        end
        
        subgraph "Layer Combination"
            POOL_LAYERS["Per-layer Pooling<br/>scatter_add by batch"]
            LINEAR_PRED["Linear Predictions<br/>self.linear_prediction"]
            SUM_SCORES["Sum Layer Scores<br/>final_score += ..."]
        end
        
        OUTPUT["Graph Classification<br/>Combined predictions"]
    end
    
    INPUT --> GIN1
    GIN1 --> BN1
    BN1 --> RELU1
    RELU1 --> GIN2
    GIN2 --> BN2
    BN2 --> RELU2
    RELU2 --> DOTS
    
    GIN1 --> POOL_LAYERS
    GIN2 --> POOL_LAYERS
    DOTS --> POOL_LAYERS
    
    POOL_LAYERS --> LINEAR_PRED
    LINEAR_PRED --> SUM_SCORES
    SUM_SCORES --> OUTPUT
```

**GIN Model Architecture**: Demonstrates the multi-layer approach with per-layer predictions combined for final classification.

Key features:

- **Injective Aggregation**: Uses `(1 + ε) * h + neighbor_sum` for maximum discriminative power [cogdl/layers/gin_layer.py]()
- **Multi-layer Readout**: Combines predictions from all layers rather than just the final layer [cogdl/models/nn/gin.py:109-113]()
- **Batch Processing**: Uses `scatter_add` to efficiently pool nodes by graph [cogdl/models/nn/gin.py:112]()
- **Learnable Parameters**: Trainable ε parameter for better expressiveness [cogdl/models/nn/gin.py:83]()

Sources: [cogdl/models/nn/gin.py:11-115](), [cogdl/models/nn/gin.py:95-114]()

### SortPool

SortPool addresses variable graph sizes by sorting node features and selecting a fixed number of top-ranked nodes.

```mermaid
graph TD
    subgraph "SortPool Architecture"
        INPUT["batch.x<br/>Node Features"]
        
        subgraph "GNN Feature Learning"
            SAGE1["SAGELayer 1<br/>self.gnn_convs[0]"]
            RELU1["ReLU Activation"]
            SAGE2["SAGELayer 2<br/>self.gnn_convs[1]"]
            RELU2["ReLU Activation"]
        end
        
        subgraph "Sorting and Selection"
            SORT["Sort Features<br/>h.sort(dim=-1)"]
            DENSE["Convert to Dense<br/>spare2dense_batch()"]
            SELECT_K["Select Top k Nodes<br/>[:, :self.k]"]
        end
        
        subgraph "CNN Processing"
            CONV1D["1D Convolution<br/>self.conv1d"]
            FC1["Linear Layer<br/>self.fc1"]
            DROPOUT["Dropout<br/>F.dropout()"]
            FC2["Output Layer<br/>self.fc2"]
        end
        
        OUTPUT["Graph Predictions"]
    end
    
    INPUT --> SAGE1
    SAGE1 --> RELU1
    RELU1 --> SAGE2
    SAGE2 --> RELU2
    RELU2 --> SORT
    SORT --> DENSE
    DENSE --> SELECT_K
    SELECT_K --> CONV1D
    CONV1D --> FC1
    FC1 --> DROPOUT
    DROPOUT --> FC2
    FC2 --> OUTPUT
```

**SortPool Model Architecture**: Shows the unique combination of GNN feature learning followed by sorting-based pooling and CNN processing.

Implementation highlights:

- **Node Sorting**: Sorts node features to create consistent ordering across graphs [cogdl/models/nn/sortpool.py:111]()
- **Fixed-size Representation**: Always selects exactly `k` nodes, padding smaller graphs [cogdl/models/nn/sortpool.py:122-126]()
- **CNN Integration**: Uses 1D convolution on sorted node sequences [cogdl/models/nn/sortpool.py:101]()
- **Batch Dense Conversion**: Converts sparse batch representation to dense format [cogdl/models/nn/sortpool.py:21-34]()

Sources: [cogdl/models/nn/sortpool.py:37-137](), [cogdl/models/nn/sortpool.py:105-136]()

### InfoGraph

InfoGraph uses mutual information maximization to learn graph representations through contrastive learning between local and global information.

```mermaid
graph TD
    subgraph "InfoGraph Architecture"
        INPUT["Graph Batch<br/>batch.x, batch.edge_index"]
        
        subgraph "Encoder Networks"
            UNSUP_ENC["Unsupervised Encoder<br/>self.unsup_encoder"]
            SEM_ENC["Semantic Encoder<br/>self.sem_encoder"]
        end
        
        subgraph "Representation Learning"
            GRAPH_REPR["Graph Representations<br/>Global pooling"]
            NODE_REPR["Node Representations<br/>Local features"]
        end
        
        subgraph "Discriminators"
            LOCAL_DIS["Local Discriminator<br/>self.local_dis"]
            GLOBAL_DIS["Global Discriminator<br/>self.global_dis"]
        end
        
        subgraph "Training Modes"
            SUP_MODE["Supervised Mode<br/>self.sup_forward()"]
            UNSUP_MODE["Unsupervised Mode<br/>self.unsup_forward()"]
        end
        
        OUTPUT["Predictions/Embeddings"]
    end
    
    INPUT --> UNSUP_ENC
    INPUT --> SEM_ENC
    
    UNSUP_ENC --> GRAPH_REPR
    UNSUP_ENC --> NODE_REPR
    SEM_ENC --> SUP_MODE
    
    GRAPH_REPR --> GLOBAL_DIS
    NODE_REPR --> LOCAL_DIS
    
    GLOBAL_DIS --> UNSUP_MODE
    LOCAL_DIS --> UNSUP_MODE
    
    SUP_MODE --> OUTPUT
    UNSUP_MODE --> OUTPUT
```

**InfoGraph Model Architecture**: Illustrates the dual-encoder design with discriminators for mutual information maximization.

Key components:

- **Dual Training Modes**: Supports both supervised and unsupervised learning [cogdl/models/nn/infograph.py:127]()
- **GIN-based Encoders**: Uses stacked GIN layers for feature learning [cogdl/models/nn/infograph.py:32-64]()
- **Mutual Information**: Maximizes MI between local node and global graph representations [cogdl/models/nn/infograph.py:144-147]()
- **Flexible Architecture**: Can operate with or without labels depending on task requirements [cogdl/models/nn/infograph.py:156-174]()

Sources: [cogdl/models/nn/infograph.py:90-175](), [cogdl/models/nn/infograph.py:14-65]()

## Integration with CogDL Framework

All graph classification models inherit from `BaseModel` and implement standard interfaces for seamless integration with CogDL's training infrastructure.

```mermaid
graph TD
    subgraph "BaseModel Interface"
        BASE["BaseModel<br/>Abstract base class"]
        ADD_ARGS["add_args()<br/>Command-line arguments"]
        BUILD_MODEL["build_model_from_args()<br/>Factory construction"]
        SPLIT_DATA["split_dataset()<br/>Train/test splitting"]
    end
    
    subgraph "Model Implementations"
        DIFFPOOL_CLS["DiffPool"]
        GIN_CLS["GIN"]
        SORTPOOL_CLS["SortPool"]
        INFOGRAPH_CLS["InfoGraph"]
        PATCHY_CLS["PatchySAN"]
    end
    
    subgraph "Training Integration"
        EXPERIMENT["experiment() API"]
        TRAINER["Trainer classes"]
        LOSS_FN["Loss functions"]
        EVAL_METRICS["Evaluation metrics"]
    end
    
    BASE --> DIFFPOOL_CLS
    BASE --> GIN_CLS
    BASE --> SORTPOOL_CLS
    BASE --> INFOGRAPH_CLS
    BASE --> PATCHY_CLS
    
    ADD_ARGS --> BUILD_MODEL
    BUILD_MODEL --> EXPERIMENT
    SPLIT_DATA --> TRAINER
    
    DIFFPOOL_CLS --> TRAINER
    GIN_CLS --> TRAINER
    SORTPOOL_CLS --> TRAINER
    INFOGRAPH_CLS --> TRAINER
    PATCHY_CLS --> TRAINER
```

**Framework Integration**: Shows how graph classification models integrate with CogDL's experiment and training infrastructure.

Common interface methods:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `add_args()` | Define model-specific CLI arguments | Static method with parser configuration |
| `build_model_from_args()` | Factory construction from arguments | Class method returning configured instance |
| `split_dataset()` | Custom dataset splitting logic | Often uses `split_dataset_general()` |
| `forward()` | Main model computation | Batch processing with graph-level outputs |

Sources: [cogdl/models/nn/diffpool.py:291-323](), [cogdl/models/nn/gin.py:34-60](), [cogdl/models/nn/sortpool.py:63-90](), [cogdl/models/nn/infograph.py:106-125]()

## Usage Patterns

Graph classification models in CogDL are typically used through the experiment framework with dataset-specific configurations:

```python
# Example usage through experiment API
from cogdl import experiment

# DiffPool on graph classification dataset
experiment(
    model="diffpool",
    dataset="mutag",
    num_layers=2,
    hidden_size=64,
    batch_size=20
)

# GIN with custom parameters
experiment(
    model="gin",
    dataset="proteins",
    num_layers=3,
    hidden_size=32,
    num_mlp_layers=2
)
```

Each model provides sensible defaults while allowing extensive customization through command-line arguments or direct parameter specification.

Sources: [cogdl/models/nn/diffpool.py:292-304](), [cogdl/models/nn/gin.py:35-42](), [cogdl/models/nn/sortpool.py:64-73]()

---

# Page: Link Prediction Models

# Link Prediction Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cogdl/models/nn/compgcn.py](cogdl/models/nn/compgcn.py)
- [cogdl/models/nn/rgcn.py](cogdl/models/nn/rgcn.py)
- [tests/tasks/test_link_prediction.py](tests/tasks/test_link_prediction.py)

</details>



This document covers link prediction models in CogDL, which are specialized for predicting missing or future connections between nodes in graphs. Link prediction is a fundamental task in graph analysis with applications in recommendation systems, knowledge graph completion, and social network analysis.

This page focuses on model architectures and implementations. For general link prediction task setup and evaluation, see [Node Classification](#5.1). For graph embedding methods that can be used for link prediction, see [Graph Embedding Models](#4.2).

## Overview

CogDL provides three main categories of link prediction models:

| Category | Models | Use Case | Data Wrappers |
|----------|--------|----------|---------------|
| Knowledge Graph | RGCN, CompGCN | Multi-relational graphs with typed edges | `gnn_kg_link_prediction_dw/mw` |
| General GNN | GCN, GAT, GraphSAGE | Homogeneous graphs | `gnn_link_prediction_dw/mw` |
| Embedding-based | ProNE, DeepWalk | Traditional embedding approaches | `embedding_link_prediction_dw/mw` |

**Link Prediction Model Architecture**
```mermaid
graph TB
    subgraph "Base Classes"
        BaseModel["BaseModel<br/>Abstract Base"]
        GNNLinkPredict["GNNLinkPredict<br/>Link Prediction Mixin"]
    end
    
    subgraph "Knowledge Graph Models"
        LinkPredictRGCN["LinkPredictRGCN<br/>RGCN + Link Prediction"]
        LinkPredictCompGCN["LinkPredictCompGCN<br/>CompGCN + Link Prediction"]
        RGCN["RGCN<br/>Core GNN Model"]
        CompGCN["CompGCN<br/>Core GNN Model"]
    end
    
    subgraph "Traditional Models"
        ProNE["ProNE<br/>Embedding Model"]
        DeepWalk["DeepWalk<br/>Embedding Model"]
    end
    
    subgraph "General GNN Models"
        GCN_LP["GCN<br/>Link Prediction"]
        GAT_LP["GAT<br/>Link Prediction"]
    end
    
    BaseModel --> LinkPredictRGCN
    BaseModel --> LinkPredictCompGCN
    BaseModel --> ProNE
    BaseModel --> GCN_LP
    
    GNNLinkPredict --> LinkPredictRGCN
    GNNLinkPredict --> LinkPredictCompGCN
    
    LinkPredictRGCN --> RGCN
    LinkPredictCompGCN --> CompGCN
```

Sources: [tests/tasks/test_link_prediction.py:1-132](), [cogdl/models/nn/rgcn.py:40-155](), [cogdl/models/nn/compgcn.py:211-330]()

## Knowledge Graph Models

Knowledge graph link prediction models handle multi-relational graphs where edges have different types/relations. These models must learn both entity and relation representations.

### RGCN (Relational Graph Convolutional Network)

The `LinkPredictRGCN` class combines RGCN layers with link prediction capabilities for knowledge graphs.

**RGCN Architecture**
```mermaid
graph LR
    subgraph "Input Layer"
        Entities["Entity Embeddings<br/>self.emb"]
        Relations["Relation Embeddings<br/>self.rel_weight"]
    end
    
    subgraph "RGCN Core"
        RGCNLayers["RGCN Layers<br/>RGCNLayer x num_layers"]
        Regularizer["Regularizer<br/>basis/block-diagonal"]
    end
    
    subgraph "Training Pipeline"
        EdgeSampling["Edge Sampling<br/>sampling_edge_uniform()"]
        ScoreFunction["Scoring Function<br/>_loss()"]
        Regularization["L2 Regularization<br/>_regularization()"]
    end
    
    Entities --> RGCNLayers
    Relations --> RGCNLayers
    RGCNLayers --> EdgeSampling
    EdgeSampling --> ScoreFunction
    Relations --> Regularization
    Entities --> Regularization
```

Key parameters for RGCN:
- `num_bases`: Number of basis matrices for relation weight decomposition
- `regularizer`: Type of regularization ("basis" or "block-diagonal")  
- `self_loop`: Whether to include self-loop connections
- `sampling_rate`: Fraction of edges to sample during training

Sources: [cogdl/models/nn/rgcn.py:40-155](), [tests/tasks/test_link_prediction.py:70-76]()

### CompGCN (Composition-based GCN)

The `LinkPredictCompGCN` class implements compositional graph convolutions that learn entity-relation composition operations.

**CompGCN Layer Operations**
```mermaid
graph TB
    subgraph "Composition Operations"
        EntityEmb["Entity Embedding<br/>x[edge_index[1]]"]
        RelEmb["Relation Embedding<br/>rel_embed[edge_types]"]
        
        subgraph "Composition Functions"
            Sub["Subtraction<br/>ent_embed - rel_embed"]
            Mult["Multiplication<br/>ent_embed * rel_embed"]
        end
        
        Transform["Linear Transform<br/>torch.matmul(compose, weight)"]
    end
    
    subgraph "Message Passing"
        InMsg["Incoming Messages<br/>weight_in"]
        OutMsg["Outgoing Messages<br/>weight_out"]  
        LoopMsg["Self-loop Messages<br/>weight_loop"]
        
        Aggregate["Aggregation<br/>1/3 * (in + out + loop)"]
    end
    
    EntityEmb --> Sub
    EntityEmb --> Mult
    RelEmb --> Sub
    RelEmb --> Mult
    
    Sub --> Transform
    Mult --> Transform
    
    Transform --> InMsg
    Transform --> OutMsg
    Transform --> LoopMsg
    
    InMsg --> Aggregate
    OutMsg --> Aggregate
    LoopMsg --> Aggregate
```

The composition operation (`opn` parameter) determines how entities and relations are combined:
- `"sub"`: Subtraction operation (entity - relation)
- `"mult"`: Element-wise multiplication (entity * relation)

Sources: [cogdl/models/nn/compgcn.py:38-152](), [cogdl/models/nn/compgcn.py:142-151](), [tests/tasks/test_link_prediction.py:79-86]()

## Training Pipeline

Link prediction models follow a common training pattern using edge sampling and scoring functions.

**Link Prediction Training Flow**
```mermaid
graph TD
    subgraph "Data Preparation"
        GraphData["Graph Data<br/>edge_index, edge_attr"]
        EdgeSet["Edge Set Construction<br/>get_edge_set()"]
    end
    
    subgraph "Sampling Phase"
        UniformSampling["Edge Sampling<br/>sampling_edge_uniform()"]
        BatchCreation["Batch Creation<br/>batch_edges, batch_attr"]
        NegativeSampling["Negative Sampling<br/>labels with smoothing"]
    end
    
    subgraph "Forward Pass"
        ModelForward["Model Forward<br/>forward(graph)"]
        EmbeddingGeneration["Entity/Relation Embeddings<br/>node_embed, rel_embed"]
    end
    
    subgraph "Loss Computation"
        ScoreComputation["Score Computation<br/>_loss()"]
        RegularizationLoss["Regularization<br/>penalty * _regularization()"]
        TotalLoss["Total Loss<br/>loss_n + loss_r"]
    end
    
    GraphData --> EdgeSet
    EdgeSet --> UniformSampling
    UniformSampling --> BatchCreation
    UniformSampling --> NegativeSampling
    
    BatchCreation --> ModelForward
    ModelForward --> EmbeddingGeneration
    
    EmbeddingGeneration --> ScoreComputation
    EmbeddingGeneration --> RegularizationLoss
    ScoreComputation --> TotalLoss
    RegularizationLoss --> TotalLoss
```

Sources: [cogdl/models/nn/compgcn.py:296-322](), [cogdl/models/nn/rgcn.py:124-146]()

## Configuration and Usage

Link prediction models are configured through specific argument sets and data wrappers:

### Knowledge Graph Configuration

```python
# Example configuration for CompGCN on WN18RR
{
    "dataset": "wn18rr",
    "model": "compgcn", 
    "dw": "gnn_kg_link_prediction_dw",
    "mw": "gnn_kg_link_prediction_mw",
    "lbl_smooth": 0.1,
    "score_func": "distmult",
    "opn": "sub",
    "num_bases": 4
}
```

### General GNN Link Prediction

```python
# Example configuration for GCN on Cora
{
    "dataset": "cora",
    "model": "gcn",
    "dw": "gnn_link_prediction_dw", 
    "mw": "gnn_link_prediction_mw",
    "task": "link_prediction",
    "hidden_size": 32,
    "num_layers": 2
}
```

### Test Validation

The test suite validates model performance with assertions:
- Knowledge graphs: `assert 0 <= ret["mrr"] <= 1` (Mean Reciprocal Rank)
- General graphs: `assert 0.5 <= ret["auc"] <= 1.0` (Area Under Curve)
- Embedding models: `assert 0 <= ret["ROC_AUC"] <= 1` (ROC AUC Score)

Sources: [tests/tasks/test_link_prediction.py:23-131](), [tests/tasks/test_link_prediction.py:63-116]()

## Model-Specific Parameters

| Model | Key Parameters | Purpose |
|-------|---------------|---------|
| RGCN | `num_bases`, `regularizer`, `self_loop` | Control relation weight sharing and regularization |
| CompGCN | `opn`, `lbl_smooth`, `num_bases` | Composition operation and label smoothing |
| General GNN | `hidden_size`, `num_layers`, `dropout` | Standard GNN architecture parameters |

The link prediction models integrate with CogDL's experiment framework through the `GNNLinkPredict` mixin class, which provides common functionality for edge sampling, scoring, and evaluation across different model architectures.

Sources: [cogdl/models/nn/rgcn.py:42-53](), [cogdl/models/nn/compgcn.py:213-223]()

---

# Page: Heterogeneous Graph Models

# Heterogeneous Graph Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/tasks/test_heterogeneous_node_classification.py](tests/tasks/test_heterogeneous_node_classification.py)

</details>



This document covers CogDL's support for heterogeneous graph models, which are designed to handle graphs with multiple node types and edge types. These models can capture the rich semantics and structural diversity present in real-world heterogeneous networks such as academic networks, social media platforms, and knowledge graphs.

For general graph neural networks on homogeneous graphs, see [Graph Neural Networks](#4.1). For graph embedding methods on homogeneous graphs, see [Graph Embedding Models](#4.2).

## Overview

Heterogeneous graphs contain nodes and edges of different types, requiring specialized models that can:
- Handle multiple node types with different feature dimensions
- Process various edge types with distinct semantic meanings
- Learn type-specific and cross-type interactions
- Aggregate information through metapaths or attention mechanisms

CogDL provides two main categories of heterogeneous graph models:

1. **Neural Network Models**: Deep learning approaches like GTN and HAN that use attention mechanisms or graph transformations
2. **Embedding Models**: Traditional methods like Metapath2vec, PTE, and HIN2Vec that learn node representations through random walks or matrix factorization

## Model Architecture Overview

```mermaid
graph TB
    subgraph "Heterogeneous Graph Input"
        HG["Heterogeneous Graph"]
        NT["Multiple Node Types"]
        ET["Multiple Edge Types"]
        MP["Metapaths"]
    end
    
    subgraph "Neural Network Models"
        GTN["GTN (Graph Transformer Network)"]
        HAN["HAN (Heterogeneous Attention Network)"]
    end
    
    subgraph "Embedding Models"
        M2V["metapath2vec"]
        PTE["PTE (Predictive Text Embedding)"]
        H2V["hin2vec"]
    end
    
    subgraph "Data/Model Wrappers"
        HGNN_DW["heterogeneous_gnn_dw"]
        HGNN_MW["heterogeneous_gnn_mw"]
        HEMB_DW["heterogeneous_embedding_dw"]
        HEMB_MW["heterogeneous_embedding_mw"]
    end
    
    HG --> NT
    HG --> ET
    HG --> MP
    
    NT --> GTN
    ET --> GTN
    NT --> HAN
    ET --> HAN
    MP --> HAN
    
    MP --> M2V
    NT --> PTE
    ET --> PTE
    NT --> H2V
    ET --> H2V
    
    GTN --> HGNN_DW
    HAN --> HGNN_DW
    GTN --> HGNN_MW
    HAN --> HGNN_MW
    
    M2V --> HEMB_DW
    PTE --> HEMB_DW
    H2V --> HEMB_DW
    M2V --> HEMB_MW
    PTE --> HEMB_MW
    H2V --> HEMB_MW
```

Sources: [tests/tasks/test_heterogeneous_node_classification.py:19-23](), [tests/tasks/test_heterogeneous_node_classification.py:72-76]()

## Neural Network Models

### GTN (Graph Transformer Network)

GTN uses multi-channel graph convolutions to identify useful metapaths automatically and generate new graph structures for heterogeneous graph learning.

**Key Parameters:**
- `num_channels`: Number of transformation channels
- `num_layers`: Number of GTN layers

**Usage Pattern:**
```python
args = get_default_args(dataset="gtn-imdb", model="gtn", 
                       dw="heterogeneous_gnn_dw", mw="heterogeneous_gnn_mw")
args.num_channels = 2
args.num_layers = 2
```

### HAN (Heterogeneous Attention Network)

HAN employs hierarchical attention mechanisms including node-level and semantic-level attention to learn node representations in heterogeneous graphs.

**Key Parameters:**
- `num_layers`: Number of HAN layers

**Usage Pattern:**
```python
args = get_default_args(dataset="han-acm", model="han",
                       dw="heterogeneous_gnn_dw", mw="heterogeneous_gnn_mw")
args.num_layers = 2
```

Sources: [tests/tasks/test_heterogeneous_node_classification.py:26-31](), [tests/tasks/test_heterogeneous_node_classification.py:34-38](), [tests/tasks/test_heterogeneous_node_classification.py:48-52]()

## Embedding Models

### Metapath2vec

Metapath2vec performs metapath-based random walks on heterogeneous graphs and applies skip-gram model to learn node embeddings that preserve both structural and semantic relationships.

**Key Parameters:**
- `walk_length`: Length of random walks
- `walk_num`: Number of walks per node
- `window_size`: Context window size for skip-gram
- `worker`: Number of parallel workers
- `iteration`: Number of training iterations
- `schema`: Metapath schema specification

### PTE (Predictive Text Embedding)

PTE learns representations by predicting different types of relations in heterogeneous text networks, incorporating both textual content and network structure.

**Key Parameters:**
- `walk_length`: Length of random walks
- `walk_num`: Number of walks per node
- `negative`: Number of negative samples
- `batch_size`: Training batch size
- `alpha`: Learning rate
- `order`: Order of proximity to preserve

### HIN2Vec

HIN2Vec learns embeddings for heterogeneous information networks by performing neural network-based prediction on multiple types of relationships.

**Key Parameters:**
- `walk_length`: Length of random walks
- `walk_num`: Number of walks per node  
- `negative`: Number of negative samples
- `batch_size`: Training batch size
- `hop`: Number of hops for relationship prediction
- `epochs`: Number of training epochs
- `lr`: Learning rate

Sources: [tests/tasks/test_heterogeneous_node_classification.py:79-88](), [tests/tasks/test_heterogeneous_node_classification.py:103-112](), [tests/tasks/test_heterogeneous_node_classification.py:127-138]()

## Data and Model Wrapper System

```mermaid
graph LR
    subgraph "Neural Network Pipeline"
        HGNN_ARGS["Neural Network Args"]
        HGNN_DW["heterogeneous_gnn_dw"]
        HGNN_MW["heterogeneous_gnn_mw"]
        HGNN_TRAIN["Node Classification Training"]
    end
    
    subgraph "Embedding Pipeline"
        HEMB_ARGS["Embedding Args"]
        HEMB_DW["heterogeneous_embedding_dw"]
        HEMB_MW["heterogeneous_embedding_mw"]
        HEMB_TRAIN["Embedding Training"]
    end
    
    subgraph "Common Configuration"
        DEFAULT_DICT["default_dict"]
        DEFAULT_DICT_EMB["default_dict_emb"]
    end
    
    DEFAULT_DICT --> HGNN_ARGS
    DEFAULT_DICT_EMB --> HEMB_ARGS
    
    HGNN_ARGS --> HGNN_DW
    HGNN_ARGS --> HGNN_MW
    HGNN_DW --> HGNN_TRAIN
    HGNN_MW --> HGNN_TRAIN
    
    HEMB_ARGS --> HEMB_DW
    HEMB_ARGS --> HEMB_MW
    HEMB_DW --> HEMB_TRAIN
    HEMB_MW --> HEMB_TRAIN
```

The heterogeneous graph models use specialized data and model wrappers:

- **`heterogeneous_gnn_dw`**: Data wrapper for neural network models that handles heterogeneous graph preprocessing and batching
- **`heterogeneous_gnn_mw`**: Model wrapper for neural network models that manages training loops and evaluation for node classification tasks
- **`heterogeneous_embedding_dw`**: Data wrapper for embedding models that prepares data for metapath-based training
- **`heterogeneous_embedding_mw`**: Model wrapper for embedding models that handles embedding generation and downstream evaluation

Sources: [tests/tasks/test_heterogeneous_node_classification.py:19-23](), [tests/tasks/test_heterogeneous_node_classification.py:72-76]()

## Supported Datasets

CogDL supports several heterogeneous graph datasets:

| Dataset | Description | Node Types | Models Tested |
|---------|-------------|------------|---------------|
| `gtn-imdb` | Movie database network | Movies, Actors, Directors | GTN, Metapath2vec, PTE |
| `gtn-acm` | Academic publication network | Papers, Authors, Subjects | HAN, Metapath2vec |
| `gtn-dblp` | Computer science bibliography | Papers, Authors, Conferences | HAN, PTE, HIN2Vec |
| `han-imdb` | IMDB network (HAN format) | Movies, Actors, Directors | HAN |
| `han-acm` | ACM network (HAN format) | Papers, Authors, Subjects | HAN |

Sources: [tests/tasks/test_heterogeneous_node_classification.py:27](), [tests/tasks/test_heterogeneous_node_classification.py:35](), [tests/tasks/test_heterogeneous_node_classification.py:41]()

## Usage Examples

### Training GTN Model

```python
from cogdl.options import get_default_args
from cogdl.experiments import train

# Configure GTN for IMDB dataset
args = get_default_args(dataset="gtn-imdb", model="gtn",
                       dw="heterogeneous_gnn_dw", mw="heterogeneous_gnn_mw")
args.num_channels = 2
args.num_layers = 2
args.hidden_size = 8
args.epochs = 100

# Train the model
results = train(args)
print(f"Test accuracy: {results['test_acc']}")
```

### Training Metapath2vec Model

```python
# Configure Metapath2vec for ACM dataset
args = get_default_args(dataset="gtn-acm", model="metapath2vec",
                       dw="heterogeneous_embedding_dw", mw="heterogeneous_embedding_mw")
args.walk_length = 100
args.walk_num = 40
args.window_size = 5
args.worker = 10
args.iteration = 10

# Train the model
results = train(args)
print(f"F1 score: {results['f1']}")
```

Sources: [tests/tasks/test_heterogeneous_node_classification.py:26-31](), [tests/tasks/test_heterogeneous_node_classification.py:79-88]()

---

# Page: Self-Supervised Learning Models

# Self-Supervised Learning Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cogdl/models/emb/graph2vec.py](cogdl/models/emb/graph2vec.py)
- [cogdl/models/nn/gdc_gcn.py](cogdl/models/nn/gdc_gcn.py)
- [cogdl/models/nn/grace.py](cogdl/models/nn/grace.py)
- [tests/datasets/test_customized_data.py](tests/datasets/test_customized_data.py)
- [tests/test_experiments.py](tests/test_experiments.py)

</details>



This section covers CogDL's self-supervised learning models, which learn graph representations without requiring labeled data during training. These models use various pretext tasks and contrastive learning objectives to capture structural and semantic information from graphs.

For supervised graph neural networks, see [Graph Neural Networks](#4.1). For traditional graph embedding methods, see [Graph Embedding Models](#4.2).

## Overview

CogDL implements several categories of self-supervised learning approaches for graphs:

- **Contrastive Learning Models**: Learn representations by contrasting positive and negative graph views (e.g., GRACE, DGI)
- **Graph-Level Embedding Models**: Generate unsupervised representations for entire graphs (e.g., Graph2Vec)
- **Masked Modeling**: Learn by reconstructing masked parts of graphs (e.g., GraphMAE)

### Self-Supervised Model Architecture

```mermaid
graph TD
    subgraph "Self-Supervised Model Categories"
        ContrastiveModels["Contrastive Learning"]
        GraphEmbedding["Graph Embedding"]
        MaskedModeling["Masked Modeling"]
    end
    
    subgraph "Contrastive Learning Models"
        GRACE["GRACE<br/>grace.py"]
        DGI["DGI<br/>(Deep Graph Infomax)"]
    end
    
    subgraph "Graph Embedding Models"
        Graph2Vec["Graph2Vec<br/>graph2vec.py"]
        Alternatives["DeepWalk, Node2vec<br/>(see section 4.2)"]
    end
    
    subgraph "Core Components"
        BaseModel["BaseModel<br/>Base Class"]
        Encoder["Encoder Networks<br/>GraceEncoder"]
        ProjectionHead["Projection Heads<br/>project_head"]
        Augmentation["Data Augmentation<br/>drop_feature_rates, drop_edge_rates"]
    end
    
    ContrastiveModels --> GRACE
    ContrastiveModels --> DGI
    GraphEmbedding --> Graph2Vec
    GraphEmbedding --> Alternatives
    
    GRACE --> BaseModel
    Graph2Vec --> BaseModel
    GRACE --> Encoder
    GRACE --> ProjectionHead
    GRACE --> Augmentation
    
    style GRACE fill:#f9f9f9
    style Graph2Vec fill:#f9f9f9
    style BaseModel fill:#e1f5fe
```

**Sources:** [cogdl/models/nn/grace.py:29-92](), [cogdl/models/emb/graph2vec.py:13-116]()

## Contrastive Learning Models

### GRACE (Graph Contrastive Learning)

GRACE implements graph contrastive learning by creating augmented views of the input graph and learning representations that are invariant to these augmentations.

#### GRACE Architecture

```mermaid
graph TB
    subgraph "Input Processing"
        InputGraph["Graph<br/>x, edge_index"]
        Augmentation1["Augmentation 1<br/>drop_feature_rates[0]<br/>drop_edge_rates[0]"]
        Augmentation2["Augmentation 2<br/>drop_feature_rates[1]<br/>drop_edge_rates[1]"]
    end
    
    subgraph "Encoder Network"
        GraceEncoder1["GraceEncoder<br/>view 1"]
        GraceEncoder2["GraceEncoder<br/>view 2"]
        GCNLayers["GCNLayer stack<br/>shapes: [in_feats, 2*out_feats, ..., out_feats]"]
    end
    
    subgraph "Projection"
        ProjectHead1["project_head<br/>Linear->ELU->Linear"]
        ProjectHead2["project_head<br/>Linear->ELU->Linear"]
    end
    
    subgraph "Contrastive Loss"
        InfoNCE["InfoNCE Loss<br/>tau parameter"]
    end
    
    InputGraph --> Augmentation1
    InputGraph --> Augmentation2
    Augmentation1 --> GraceEncoder1
    Augmentation2 --> GraceEncoder2
    GraceEncoder1 --> GCNLayers
    GraceEncoder2 --> GCNLayers
    GraceEncoder1 --> ProjectHead1
    GraceEncoder2 --> ProjectHead2
    ProjectHead1 --> InfoNCE
    ProjectHead2 --> InfoNCE
    
    style GraceEncoder1 fill:#f9f9f9
    style GraceEncoder2 fill:#f9f9f9
    style InfoNCE fill:#ffebee
```

**Sources:** [cogdl/models/nn/grace.py:12-27](), [cogdl/models/nn/grace.py:57-79]()

#### Key Components

The `GRACE` class inherits from `BaseModel` and implements several key components:

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| `GraceEncoder` | [cogdl/models/nn/grace.py:12-27]() | Multi-layer GCN encoder with configurable activation |
| `project_head` | [cogdl/models/nn/grace.py:76-78]() | Projection network for contrastive learning |
| Data augmentation | [cogdl/models/nn/grace.py:36-37]() | Feature and edge dropout rates |
| Temperature `tau` | [cogdl/models/nn/grace.py:40]() | Contrastive loss temperature parameter |

The model's `forward` method processes graphs through the encoder:

```python
# Simplified flow from grace.py:81-87
def forward(self, graph: Graph, x: torch.Tensor = None):
    if x is None:
        x = graph.x
    graph.sym_norm()  # Symmetric normalization
    return self.encoder(graph, x)
```

**Sources:** [cogdl/models/nn/grace.py:81-87]()

## Graph-Level Embedding Models

### Graph2Vec

Graph2Vec learns distributed representations of entire graphs using a combination of Weisfeiler-Lehman graph labeling and Doc2Vec.

#### Graph2Vec Processing Pipeline

```mermaid
graph LR
    subgraph "Input Processing"
        GraphList["List of Graphs<br/>graphs parameter"]
        GraphData["Graph Data<br/>x, edge_index, y"]
    end
    
    subgraph "Feature Extraction"
        WLIterations["wl_iterations()<br/>Weisfeiler-Lehman labeling"]
        FeatureExtractor["feature_extractor()<br/>Extract graph features"]
        HashFeatures["MD5 Hash<br/>Neighborhood features"]
    end
    
    subgraph "Document Creation"
        TaggedDoc["TaggedDocument<br/>words=graph_wl_features<br/>tags=['g_' + name]"]
        DocCollections["doc_collections<br/>Parallel processing"]
    end
    
    subgraph "Embedding Learning"
        Doc2Vec["Doc2Vec Model<br/>vector_size, window, min_count"]
        VectorOutput["Graph Embeddings<br/>numpy array"]
    end
    
    GraphList --> GraphData
    GraphData --> FeatureExtractor
    FeatureExtractor --> WLIterations
    WLIterations --> HashFeatures
    HashFeatures --> TaggedDoc
    TaggedDoc --> DocCollections
    DocCollections --> Doc2Vec
    Doc2Vec --> VectorOutput
    
    style WLIterations fill:#f9f9f9
    style Doc2Vec fill:#e8f5e8
```

**Sources:** [cogdl/models/emb/graph2vec.py:50-61](), [cogdl/models/emb/graph2vec.py:62-78](), [cogdl/models/emb/graph2vec.py:94-111]()

#### Weisfeiler-Lehman Labeling

The core innovation of Graph2Vec is the use of Weisfeiler-Lehman iterations to create structural features:

| Step | Method | Description |
|------|--------|-------------|
| 1. Initial features | [cogdl/models/emb/graph2vec.py:54-57]() | Use node features or degree if no features |
| 2. WL iterations | [cogdl/models/emb/graph2vec.py:63-78]() | Hash neighborhood features iteratively |
| 3. Feature collection | [cogdl/models/emb/graph2vec.py:76]() | Accumulate all WL features |
| 4. Document creation | [cogdl/models/emb/graph2vec.py:59]() | Create TaggedDocument for Doc2Vec |

The `wl_iterations` method implements the core WL algorithm:

```python
# Key logic from graph2vec.py:69-75
for node in nodes:
    neighbors = graph.neighbors(node)
    neigh_feats = [features[x] for x in neighbors]
    neigh_feats = [features[node]] + sorted(neigh_feats)
    hash_feat = hashlib.md5("_".join([str(x) for x in neigh_feats]).encode())
```

**Sources:** [cogdl/models/emb/graph2vec.py:69-75]()

## Training and Usage Patterns

### Model Registration and Factory Pattern

Self-supervised models follow CogDL's standard factory pattern for model creation:

```mermaid
graph TD
    subgraph "Model Registration"
        ModelRegistry["SUPPORTED_MODELS<br/>String -> Module Path"]
        ModelName["Model Name<br/>'grace', 'graph2vec'"]
    end
    
    subgraph "Factory Creation"
        BuildModel["build_model_from_args()<br/>Factory method"]
        AddArgs["add_args()<br/>Model-specific arguments"]
        ModelInstance["Model Instance<br/>Configured model"]
    end
    
    subgraph "Training Integration"
        Experiment["experiment() API"]
        ModelWrapper["ModelWrapper<br/>Unsupervised wrapper"]
        TrainingLoop["Training Loop<br/>Self-supervised objective"]
    end
    
    ModelRegistry --> ModelName
    ModelName --> BuildModel
    BuildModel --> AddArgs
    AddArgs --> ModelInstance
    ModelInstance --> Experiment
    Experiment --> ModelWrapper
    ModelWrapper --> TrainingLoop
    
    style BuildModel fill:#e1f5fe
    style ModelWrapper fill:#f3e5f5
```

**Sources:** [cogdl/models/nn/grace.py:43-55](), [cogdl/models/emb/graph2vec.py:37-48]()

### Argument Configuration

Each self-supervised model defines its configuration through the `add_args` static method:

| Model | Key Arguments | Purpose |
|-------|---------------|---------|
| GRACE | `hidden_size`, `num_layers`, `drop_feature_rates`, `drop_edge_rates`, `tau` | Contrastive learning parameters |
| Graph2Vec | `hidden_size`, `window_size`, `min_count`, `iteration`, `lr` | Doc2Vec and WL parameters |

**Sources:** [cogdl/models/nn/grace.py:31-41](), [cogdl/models/emb/graph2vec.py:28-36]()

### Integration with Experiment Framework

Self-supervised models can be used through the standard experiment API:

```python
# Example usage patterns
experiment(model="grace", dataset="cora", task="node_classification")
experiment(model="graph2vec", dataset=custom_graph_dataset, task="graph_classification")
```

The models automatically integrate with CogDL's data wrappers and training infrastructure, handling the specific requirements of self-supervised learning objectives.

**Sources:** [tests/datasets/test_customized_data.py:62-64](), [tests/test_experiments.py:36-41]()

---

# Page: Custom Models

# Custom Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cogdl/datasets/customized_data.py](cogdl/datasets/customized_data.py)
- [cogdl/models/base_model.py](cogdl/models/base_model.py)
- [docs/source/tutorial/custom_dataset.rst](docs/source/tutorial/custom_dataset.rst)
- [docs/source/tutorial/custom_gnn.rst](docs/source/tutorial/custom_gnn.rst)
- [docs/source/tutorial/graph.rst](docs/source/tutorial/graph.rst)

</details>



This document covers how to implement custom model architectures in CogDL by extending the `BaseModel` interface. It explains the required methods, integration patterns, and provides examples for different model types.

For information about using CogDL's built-in models, see [Graph Neural Networks](#4.1), [Graph Embedding Models](#4.2), and other model-specific pages. For custom datasets, see [Custom Datasets](#3.2).

## BaseModel Interface

All models in CogDL inherit from the `BaseModel` class, which defines the core interface for model implementation, training integration, and argument handling.

```mermaid
classDiagram
    class BaseModel {
        +String model_name
        +loss_fn
        +evaluator
        +add_args(parser)* 
        +build_model_from_args(args)*
        +forward(*args)*
        +predict(data)
        +set_loss_fn(loss_fn)
        +device: property
    }
    
    class CustomModel1 {
        +add_args(parser)
        +build_model_from_args(args)
        +forward(graph)
    }
    
    class CustomModel2 {
        +add_args(parser) 
        +build_model_from_args(args)
        +forward(graph)
    }
    
    BaseModel <|-- CustomModel1
    BaseModel <|-- CustomModel2
    
    note for BaseModel "Abstract base class\nDefines interface for all models"
    note for CustomModel1 "Node classification\ncustom architecture"
    note for CustomModel2 "Graph classification\ncustom architecture"
```

**Sources:** [cogdl/models/base_model.py:5-37]()

The `BaseModel` class requires implementation of three key methods:

| Method | Purpose | Required |
|--------|---------|----------|
| `add_args(parser)` | Add model-specific command line arguments | Yes |
| `build_model_from_args(cls, args)` | Class method to construct model instance from arguments | Yes |
| `forward(*args)` | Core model computation | Yes |

## Implementation Approaches

CogDL supports two primary approaches for implementing custom models: using existing optimized layers or implementing everything from scratch.

### Using Existing Layers

CogDL provides optimized implementations of common GNN layers in `cogdl.layers` that can be composed to create new architectures.

```mermaid
graph TD
    subgraph "CogDL Layers"
        GCNLayer["GCNLayer"]
        GATLayer["GATLayer"] 
        SAGELayer["SAGELayer"]
        DropEdge["DropEdge"]
        MultiHeadSPMM["MultiHeadSPMM"]
    end
    
    subgraph "Custom Model"
        CustomArch["Custom Architecture"]
        Forward["forward() method"]
        BuildMethod["build_model_from_args()"]
    end
    
    subgraph "Integration"
        ExperimentAPI["experiment() API"]
        TrainLoop["Training Loop"]
        ModelWrapper["ModelWrapper"]
    end
    
    GCNLayer --> CustomArch
    GATLayer --> CustomArch
    SAGELayer --> CustomArch
    DropEdge --> CustomArch
    MultiHeadSPMM --> CustomArch
    
    CustomArch --> Forward
    Forward --> BuildMethod
    BuildMethod --> ExperimentAPI
    ExperimentAPI --> TrainLoop
    TrainLoop --> ModelWrapper
```

**Sources:** [docs/source/tutorial/custom_gnn.rst:26-51]()

Example implementation using existing layers:

```python
class JKNet(BaseModel):
    def __init__(self, in_feats, out_feats, hidden_size, num_layers):
        super(JKNet, self).__init__()
        shapes = [in_feats] + [hidden_size] * num_layers
        self.layers = nn.ModuleList([
            GCNLayer(shapes[i], shapes[i+1])
            for i in range(num_layers)
        ])
        self.fc = nn.Linear(hidden_size * num_layers, out_feats)

    def forward(self, graph):
        graph.sym_norm()
        h = graph.x
        out = []
        for layer in self.layers:
            h = layer(graph, h)
            out.append(h)
        out = torch.cat(out, dim=1)
        return self.fc(out)
```

**Sources:** [docs/source/tutorial/custom_gnn.rst:32-51]()

### Implementing from Scratch

For novel architectures, you can implement custom layers using CogDL's optimized sparse operations like `spmm`, `edge_softmax`, and `multi_head_spmm`.

```mermaid
graph LR
    subgraph "Sparse Operations"
        SPMM["spmm()"]
        EdgeSoftmax["edge_softmax()"] 
        MultiHeadSPMM["multi_head_spmm()"]
    end
    
    subgraph "Custom Layer"
        MessagePassing["Message Passing"]
        Aggregation["Aggregation"] 
        Update["Node Update"]
    end
    
    subgraph "Graph Data"
        EdgeIndex["edge_index"]
        EdgeWeight["edge_weight"]
        NodeFeatures["node features"]
    end
    
    EdgeIndex --> SPMM
    EdgeWeight --> SPMM
    NodeFeatures --> SPMM
    
    SPMM --> MessagePassing
    EdgeSoftmax --> Aggregation
    MultiHeadSPMM --> MessagePassing
    
    MessagePassing --> Update
    Aggregation --> Update
```

**Sources:** [docs/source/tutorial/custom_gnn.rst:66-94]()

Example custom layer implementation:

```python
class GCNLayer(torch.nn.Module):
    def __init__(self, in_feats, out_feats):
        super(GCNLayer, self).__init__()
        self.fc = torch.nn.Linear(in_feats, out_feats)

    def forward(self, graph, x):
        h = self.fc(x)
        h = spmm(graph, h)
        return h
```

**Sources:** [docs/source/tutorial/custom_gnn.rst:66-81]()

## Integration with Training System

Custom models integrate with CogDL's training system through the factory pattern and wrapper system. The integration flow follows a standardized process:

```mermaid
sequenceDiagram
    participant User
    participant ExperimentAPI as "experiment()"
    participant BuildModel as "build_model()"
    participant CustomModel as "CustomModel"
    participant TrainLoop as "train()"
    participant ModelWrapper as "ModelWrapper"

    User->>ExperimentAPI: model=CustomModel, dataset=...
    ExperimentAPI->>BuildModel: args.model, args
    BuildModel->>CustomModel: build_model_from_args(args)
    CustomModel->>BuildModel: model_instance
    BuildModel->>ExperimentAPI: model_instance
    ExperimentAPI->>TrainLoop: model, dataset, wrapper
    TrainLoop->>ModelWrapper: wrap model
    ModelWrapper->>TrainLoop: wrapped_model
    TrainLoop->>CustomModel: forward(graph)
    CustomModel->>TrainLoop: predictions
```

**Sources:** [docs/source/tutorial/custom_gnn.rst:101-107]()

## Required Method Implementations

### add_args Static Method

Defines command-line arguments specific to your model:

```python
@staticmethod
def add_args(parser):
    parser.add_argument("--hidden-size", type=int, default=64)
    parser.add_argument("--num-layers", type=int, default=2)
    parser.add_argument("--dropout", type=float, default=0.5)
```

**Sources:** [cogdl/models/base_model.py:6-9]()

### build_model_from_args Class Method

Factory method that constructs the model from parsed arguments:

```python
@classmethod
def build_model_from_args(cls, args):
    return cls(
        in_feats=args.num_features,
        out_feats=args.num_classes,
        hidden_size=args.hidden_size,
        num_layers=args.num_layers,
        dropout=args.dropout
    )
```

**Sources:** [cogdl/models/base_model.py:11-14]()

### forward Method

Core computation method that processes graph data:

```python
def forward(self, graph):
    # Preprocessing (normalization, etc.)
    graph.sym_norm()
    
    # Feature transformation and message passing
    h = graph.x
    for layer in self.layers:
        h = layer(graph, h)
    
    return h
```

**Sources:** [cogdl/models/base_model.py:25-26]()

## Model Categories and Examples

### Node Classification Models

Models that predict node-level properties typically process the entire graph and return node embeddings:

```python
class CustomNodeClassifier(BaseModel):
    def forward(self, graph):
        # Process entire graph
        embeddings = self.compute_embeddings(graph)
        return embeddings  # Shape: [num_nodes, num_classes]
```

**Sources:** [docs/source/tutorial/custom_gnn.rst:42-51]()

### Graph Classification Models

Models for graph-level prediction work with batched graphs and require global pooling:

```python
class CustomGraphClassifier(BaseModel):
    def forward(self, batch):
        # batch contains multiple graphs
        node_embeddings = self.gnn_layers(batch)
        # Global pooling using batch attribute
        graph_embeddings = self.global_pool(node_embeddings, batch.batch)
        return self.classifier(graph_embeddings)
```

**Sources:** [docs/source/tutorial/graph.rst:174-184]()

## Usage with Experiment Framework

Custom models integrate seamlessly with CogDL's experiment system:

```python
# Direct model instance
data = build_dataset_from_name("cora")[0]
model = JKNet(data.num_features, data.num_classes, 32, 4)
experiment(model=model, dataset="cora", 
          mw="node_classification_mw", dw="node_classification_dw")

# String-based model specification (requires registration)
experiment(model="jknet", dataset="cora")
```

**Sources:** [docs/source/tutorial/custom_gnn.rst:103-107]()

## Advanced Integration Patterns

### Loss Function Integration

Models can specify custom loss functions through the `set_loss_fn` method:

```python
def __init__(self):
    super().__init__()
    # Custom loss function
    self.set_loss_fn(torch.nn.CrossEntropyLoss())
```

**Sources:** [cogdl/models/base_model.py:35-36]()

### Device Management

The `BaseModel` provides automatic device detection through the `device` property:

```python
@property
def device(self):
    return next(self.parameters()).device
```

**Sources:** [cogdl/models/base_model.py:32-33]()

This enables automatic device placement for computations within the model without manual device management.

---

# Page: Training and Tasks

# Training and Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cogdl/data/dataset.py](cogdl/data/dataset.py)
- [cogdl/datasets/__init__.py](cogdl/datasets/__init__.py)
- [cogdl/experiments.py](cogdl/experiments.py)
- [cogdl/models/__init__.py](cogdl/models/__init__.py)
- [cogdl/options.py](cogdl/options.py)
- [cogdl/trainer/trainer.py](cogdl/trainer/trainer.py)
- [tests/tasks/test_graph_classification.py](tests/tasks/test_graph_classification.py)
- [tests/tasks/test_multiplex_link_prediction.py](tests/tasks/test_multiplex_link_prediction.py)
- [tests/tasks/test_unsupervised_graph_classification.py](tests/tasks/test_unsupervised_graph_classification.py)
- [tests/tasks/test_unsupervised_node_classification.py](tests/tasks/test_unsupervised_node_classification.py)

</details>



This document covers CogDL's training system and the various machine learning tasks it supports. The training system provides a unified interface for executing different types of graph learning tasks, from node classification to graph embedding generation, with support for hyperparameter optimization, distributed training, and various evaluation metrics.

For information about specific model implementations, see [Models](#4). For dataset handling and data processing, see [Datasets](#3).

## Task Categories

CogDL supports multiple categories of graph learning tasks, each with specific training paradigms and evaluation metrics:

### Task Types Overview

```mermaid
graph TD
    subgraph "Supervised Tasks"
        NC["Node Classification<br/>node_classification_mw"]
        GC["Graph Classification<br/>graph_classification_mw"]
        LP["Link Prediction<br/>link_prediction_mw"]
    end
    
    subgraph "Unsupervised Tasks"
        UNC["Unsupervised Node Classification<br/>network_embedding_mw"]
        UGC["Unsupervised Graph Classification<br/>graph_embedding_mw"]
        GE["Graph Embedding<br/>network_embedding_mw"]
    end
    
    subgraph "Specialized Tasks"
        ML["Multiplex Networks<br/>multiplex_embedding_mw"]
        KG["Knowledge Graphs<br/>knowledge_graph_mw"]
        HG["Heterogeneous Graphs<br/>heterogeneous_mw"]
    end
    
    TRAIN["train() Function"] --> NC
    TRAIN --> GC
    TRAIN --> LP
    TRAIN --> UNC
    TRAIN --> UGC
    TRAIN --> GE
    TRAIN --> ML
    TRAIN --> KG
    TRAIN --> HG
```

**Training Task Classification**
Sources: [tests/tasks/test_unsupervised_node_classification.py:1-194](), [tests/tasks/test_graph_classification.py:1-143](), [tests/tasks/test_unsupervised_graph_classification.py:1-129](), [tests/tasks/test_multiplex_link_prediction.py:1-85]()

| Task Type | Model Wrapper | Data Wrapper | Evaluation Metrics |
|-----------|---------------|--------------|-------------------|
| Node Classification | `node_classification_mw` | `node_classification_dw` | Accuracy, F1-score |
| Graph Classification | `graph_classification_mw` | `graph_classification_dw` | Accuracy, AUC |
| Graph Embedding | `network_embedding_mw` | `network_embedding_dw` | Micro-F1, Macro-F1 |
| Link Prediction | `link_prediction_mw` | `link_prediction_dw` | AUC, Hits@K |
| Multiplex Networks | `multiplex_embedding_mw` | `multiplex_embedding_dw` | ROC-AUC |

## Training Workflow

The core training process in CogDL follows a standardized workflow that handles different task types through a unified interface:

### Main Training Pipeline

```mermaid
graph TD
    EXP["experiment()<br/>Entry Point"] --> ARGS["get_default_args()<br/>Argument Processing"]
    ARGS --> BUILD_DS["build_dataset()<br/>Dataset Factory"]
    ARGS --> BUILD_MODEL["build_model()<br/>Model Factory"]
    
    BUILD_DS --> FETCH_DW["fetch_data_wrapper()<br/>Data Wrapper Selection"]
    BUILD_MODEL --> FETCH_MW["fetch_model_wrapper()<br/>Model Wrapper Selection"]
    
    FETCH_DW --> TRAIN_FUNC["train()<br/>Core Training Function"]
    FETCH_MW --> TRAIN_FUNC
    
    TRAIN_FUNC --> TRAINER["Trainer()<br/>Training Controller"]
    TRAINER --> TRAIN_LOOP["Training Loop<br/>train_step()"]
    TRAINER --> VAL_LOOP["Validation Loop<br/>val_step()"]
    TRAINER --> TEST_LOOP["Test Loop<br/>test_step()"]
    
    TRAIN_LOOP --> RESULTS["Final Results<br/>Performance Metrics"]
    VAL_LOOP --> RESULTS
    TEST_LOOP --> RESULTS
```

**Core Training Workflow**
Sources: [cogdl/experiments.py:92-231](), [cogdl/trainer/trainer.py:305-435]()

### Training Function Implementation

The main `train()` function orchestrates the entire training process:

```mermaid
graph LR
    subgraph "Setup Phase"
        SEED["set_random_seed()"]
        DATASET["build_dataset()"]
        WRAPPERS["fetch_model_wrapper()<br/>fetch_data_wrapper()"]
    end
    
    subgraph "Training Phase"
        TRAINER_INIT["Trainer()<br/>Initialization"]
        TRAIN_RUN["trainer.run()<br/>Execute Training"]
        EARLY_STOP["Early Stopping<br/>Patience Mechanism"]
    end
    
    subgraph "Evaluation Phase"
        VALIDATE["validate()<br/>Validation Step"]
        TEST["test()<br/>Final Testing"]
        SAVE["save_model()<br/>Checkpoint Saving"]
    end
    
    SEED --> DATASET
    DATASET --> WRAPPERS
    WRAPPERS --> TRAINER_INIT
    TRAINER_INIT --> TRAIN_RUN
    TRAIN_RUN --> EARLY_STOP
    EARLY_STOP --> VALIDATE
    VALIDATE --> TEST
    TEST --> SAVE
```

**Training Function Flow**
Sources: [cogdl/experiments.py:92-231](), [cogdl/trainer/trainer.py:183-217]()

## Model and Data Wrapper System

CogDL uses a wrapper-based architecture to abstract different training paradigms and data handling strategies:

### Wrapper Architecture

```mermaid
graph TB
    subgraph "Model Wrappers"
        MW_BASE["BaseModelWrapper<br/>Abstract Base"]
        MW_SUP["SupervisedModelWrapper<br/>Supervised Learning"]
        MW_UNSUP["UnsupervisedModelWrapper<br/>Unsupervised Learning"]
        MW_EMB["EmbeddingModelWrapper<br/>Embedding Models"]
    end
    
    subgraph "Data Wrappers"
        DW_BASE["BaseDataWrapper<br/>Abstract Base"]
        DW_FULL["FullGraphDataWrapper<br/>Full Graph Training"]
        DW_SAMPLE["SamplingDataWrapper<br/>Mini-batch Sampling"]
        DW_MULTI["MultiGraphDataWrapper<br/>Multiple Graphs"]
    end
    
    subgraph "Task Combinations"
        TASK1["Node Classification<br/>SupervisedMW + FullGraphDW"]
        TASK2["Graph Classification<br/>SupervisedMW + MultiGraphDW"]
        TASK3["Graph Embedding<br/>EmbeddingMW + FullGraphDW"]
    end
    
    MW_BASE --> MW_SUP
    MW_BASE --> MW_UNSUP
    MW_BASE --> MW_EMB
    
    DW_BASE --> DW_FULL
    DW_BASE --> DW_SAMPLE
    DW_BASE --> DW_MULTI
    
    MW_SUP --> TASK1
    MW_SUP --> TASK2
    MW_EMB --> TASK3
    DW_FULL --> TASK1
    DW_MULTI --> TASK2
    DW_FULL --> TASK3
```

**Wrapper System Architecture**
Sources: [cogdl/experiments.py:126-147](), [cogdl/trainer/trainer.py:15-16]()

### Wrapper Selection Logic

The system automatically selects appropriate wrappers based on the model and task type through the `get_wrappers_name()` function, with fallback to default configurations:

| Model Type | Default Model Wrapper | Default Data Wrapper |
|------------|----------------------|---------------------|
| GCN, GAT, GraphSAGE | `node_classification_mw` | `node_classification_dw` |
| DeepWalk, Node2vec | `network_embedding_mw` | `network_embedding_dw` |
| DiffPool, GIN | `graph_classification_mw` | `graph_classification_dw` |
| CompGCN, RGCN | `link_prediction_mw` | `link_prediction_dw` |

Sources: [cogdl/options.py:159-179]()

## Hyperparameter Optimization

CogDL includes an AutoML system for automated hyperparameter optimization using Optuna:

### AutoML Process

```mermaid
graph TD
    AUTO_EXP["auto_experiment()<br/>AutoML Entry Point"] --> AUTO_ML["AutoML()<br/>Optimization Controller"]
    
    AUTO_ML --> STUDY["optuna.create_study()<br/>Optimization Study"]
    STUDY --> OBJECTIVE["_objective()<br/>Objective Function"]
    
    OBJECTIVE --> SEARCH_SPACE["search_space()<br/>Hyperparameter Space"]
    SEARCH_SPACE --> RAW_EXP["raw_experiment()<br/>Single Trial"]
    RAW_EXP --> METRICS["Performance Metrics<br/>Val/Test Results"]
    
    METRICS --> COMPARE["Best Value Comparison<br/>Maximize Metric"]
    COMPARE --> UPDATE["Update Best Params<br/>best_params, best_value"]
    
    UPDATE --> TRIALS["n_trials Completed?"]
    TRIALS -->|No| OBJECTIVE
    TRIALS -->|Yes| RESULTS["Final Results<br/>best_results"]
```

**AutoML Optimization Flow**
Sources: [cogdl/experiments.py:25-77](), [cogdl/experiments.py:302-316]()

### Default Search Space

The `default_search_space()` function defines the hyperparameter search space for AutoML:

```python
# Key hyperparameters optimized by AutoML
{
    "dropout": trial.suggest_uniform("dropout", 0.2, 0.6),
    "norm": trial.suggest_categorical("norm", ["batchnorm", "layernorm"]),
    "activation": trial.suggest_categorical("activation", ["relu", "gelu"]),
    "layers_type": trial.suggest_categorical("layers_type", ["gcn", "gat", "grand", "gcnii", "drgat"]),
    "num_layers": trial.suggest_categorical("num_layers", [2, 4, 8]),
    "lr": trial.suggest_categorical("lr", [1e-3, 5e-3, 1e-2]),
    "hidden_size": trial.suggest_categorical("hidden_size", [32, 64, 128]),
    "weight_decay": trial.suggest_categorical("weight_decay", [0, 1e-5, 1e-4])
}
```

Sources: [cogdl/experiments.py:319-333]()

## Training Configuration

### Core Training Parameters

The training system supports extensive configuration through command-line arguments and programmatic interfaces:

| Parameter Category | Key Arguments | Description |
|-------------------|---------------|-------------|
| **Optimization** | `lr`, `weight_decay`, `epochs` | Learning rate, regularization, training duration |
| **Model Architecture** | `hidden_size`, `num_layers`, `dropout` | Model capacity and regularization |
| **Training Control** | `patience`, `eval_step`, `early_stopping` | Training termination and evaluation frequency |
| **Hardware** | `devices`, `cpu`, `distributed` | Device allocation and parallel training |
| **Checkpointing** | `checkpoint_path`, `resume_training` | Model persistence and recovery |

Sources: [cogdl/options.py:13-58]()

### Training Loop Details

The `Trainer` class implements the core training loop with support for various training modes:

```mermaid
graph LR
    subgraph "Training Step"
        BATCH["move_to_device()<br/>Batch Processing"]
        FORWARD["model_w.on_train_step()<br/>Forward Pass"]
        LOSS["Loss Computation<br/>loss.backward()"]
        OPTIM["Optimizer Step<br/>optimizer.step()"]
    end
    
    subgraph "Validation Step" 
        VAL_BATCH["move_to_device()<br/>Validation Batch"]
        VAL_FORWARD["model_w.on_val_step()<br/>Validation Forward"]
        VAL_METRICS["collect_notes()<br/>Metric Collection"]
    end
    
    subgraph "Control Flow"
        EARLY_STOP["Early Stopping<br/>Patience Check"]
        CHECKPOINT["save_model()<br/>Best Model Saving"]
        LOGGING["Logger Integration<br/>wandb, tensorboard"]
    end
    
    BATCH --> FORWARD
    FORWARD --> LOSS
    LOSS --> OPTIM
    
    VAL_BATCH --> VAL_FORWARD
    VAL_FORWARD --> VAL_METRICS
    VAL_METRICS --> EARLY_STOP
    EARLY_STOP --> CHECKPOINT
    CHECKPOINT --> LOGGING
```

**Training Loop Implementation**
Sources: [cogdl/trainer/trainer.py:500-563](), [cogdl/trainer/trainer.py:305-435]()

### Distributed Training Support

CogDL supports distributed training across multiple GPUs with automatic process management:

- **Process Spawning**: Automatic multi-process creation with `torch.multiprocessing`
- **Model Synchronization**: `DistributedDataParallel` for gradient synchronization
- **Data Distribution**: Rank-based data partitioning and loading
- **Result Aggregation**: Centralized result collection from distributed processes

Sources: [cogdl/trainer/trainer.py:253-275](), [cogdl/trainer/trainer.py:291-304]()

---

# Page: Node Classification

# Node Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cogdl/data/data.py](cogdl/data/data.py)
- [cogdl/layers/gcn_layer.py](cogdl/layers/gcn_layer.py)
- [cogdl/models/nn/gat.py](cogdl/models/nn/gat.py)
- [cogdl/models/nn/gcn.py](cogdl/models/nn/gcn.py)
- [cogdl/models/nn/grand.py](cogdl/models/nn/grand.py)
- [cogdl/utils/utils.py](cogdl/utils/utils.py)
- [scripts/train.py](scripts/train.py)
- [tests/tasks/test_graph_classification.py](tests/tasks/test_graph_classification.py)
- [tests/tasks/test_multiplex_link_prediction.py](tests/tasks/test_multiplex_link_prediction.py)
- [tests/tasks/test_node_classification.py](tests/tasks/test_node_classification.py)
- [tests/tasks/test_unsupervised_graph_classification.py](tests/tasks/test_unsupervised_graph_classification.py)
- [tests/tasks/test_unsupervised_node_classification.py](tests/tasks/test_unsupervised_node_classification.py)

</details>



Node classification in CogDL is the task of predicting labels for nodes in a graph using both the node features and graph structure. This page covers both supervised (semi-supervised) and unsupervised approaches to node classification, including the models, data handling, training process, and evaluation methods.

For graph-level classification tasks, see [Graph Classification Models](#4.3). For link prediction between nodes, see [Link Prediction Models](#4.4).

## Overview

CogDL supports two main paradigms for node classification:

1. **Supervised Node Classification**: Semi-supervised learning where models directly predict node labels using both labeled and unlabeled nodes during training
2. **Unsupervised Node Classification**: Two-stage approach that first learns node embeddings, then trains a classifier on those embeddings

## Node Classification Workflow

```mermaid
graph TD
    subgraph "Input Data"
        GRAPH["Graph Object<br/>x, edge_index, y, masks"]
        LABELS["Node Labels<br/>train/val/test splits"]
    end
    
    subgraph "Supervised Path"
        SUP_MODELS["GNN Models<br/>GCN, GAT, GraphSAGE, GRAND"]
        SUP_WRAPPER["node_classification_mw"]
        SUP_TRAIN["Direct Training<br/>on labeled nodes"]
    end
    
    subgraph "Unsupervised Path"
        EMBED_MODELS["Embedding Models<br/>DeepWalk, Node2vec, LINE"]
        EMBED_WRAPPER["network_embedding_mw"]
        EMBEDDINGS["Node Embeddings"]
        CLASSIFIER["Downstream Classifier<br/>Logistic Regression"]
    end
    
    subgraph "Evaluation"
        METRICS["Accuracy, Micro-F1<br/>Macro-F1"]
    end
    
    GRAPH --> SUP_MODELS
    LABELS --> SUP_MODELS
    SUP_MODELS --> SUP_WRAPPER
    SUP_WRAPPER --> SUP_TRAIN
    SUP_TRAIN --> METRICS
    
    GRAPH --> EMBED_MODELS
    EMBED_MODELS --> EMBED_WRAPPER
    EMBED_WRAPPER --> EMBEDDINGS
    EMBEDDINGS --> CLASSIFIER
    LABELS --> CLASSIFIER
    CLASSIFIER --> METRICS
```

**Sources:** [tests/tasks/test_node_classification.py:27-31](), [tests/tasks/test_unsupervised_node_classification.py:22-26]()

## Supervised Node Classification

### Core Components

The supervised approach uses Graph Neural Networks (GNNs) that can leverage both node features and graph structure for prediction. The training process uses the `node_classification_dw` data wrapper and `node_classification_mw` model wrapper by default.

```mermaid
graph LR
    subgraph "Data Processing"
        DATASET["Dataset<br/>cora, citeseer, pubmed"]
        DATA_WRAPPER["node_classification_dw"]
        GRAPH_OBJ["Graph Object<br/>train/val/test masks"]
    end
    
    subgraph "Model Architecture"
        BASE_MODEL["BaseModel"]
        GCN_MODEL["GCN"]
        GAT_MODEL["GAT"] 
        SAGE_MODEL["GraphSAGE"]
        GRAND_MODEL["GRAND"]
    end
    
    subgraph "Training"
        MODEL_WRAPPER["node_classification_mw"]
        TRAINER["Trainer.run()"]
        LOSS["Cross-entropy Loss"]
    end
    
    DATASET --> DATA_WRAPPER
    DATA_WRAPPER --> GRAPH_OBJ
    
    BASE_MODEL --> GCN_MODEL
    BASE_MODEL --> GAT_MODEL
    BASE_MODEL --> SAGE_MODEL
    BASE_MODEL --> GRAND_MODEL
    
    GRAPH_OBJ --> MODEL_WRAPPER
    GCN_MODEL --> MODEL_WRAPPER
    MODEL_WRAPPER --> TRAINER
    TRAINER --> LOSS
```

**Sources:** [tests/tasks/test_node_classification.py:47-51](), [cogdl/models/nn/gcn.py:7-17](), [cogdl/models/nn/gat.py:8-19]()

### Model Examples

#### GCN (Graph Convolutional Network)

The GCN model applies symmetric normalization to the adjacency matrix and uses multiple GCN layers for node classification.

| Component | Implementation |
|-----------|---------------|
| Base Class | `BaseModel` |
| Layer Type | `GCNLayer` |
| Normalization | Symmetric (`graph.sym_norm()`) |
| Forward Pass | Layer-wise propagation with dropout |

#### GAT (Graph Attention Network)

GAT uses attention mechanisms to weight neighbor contributions during message passing.

| Component | Implementation |
|-----------|---------------|
| Base Class | `BaseModel` |
| Layer Type | `GATLayer` |
| Attention Heads | Configurable multi-head attention |
| Dropout | Both feature and attention dropout |

#### GraphSAGE

GraphSAGE uses sampling-based training with specialized data and model wrappers.

| Component | Implementation |
|-----------|---------------|
| Data Wrapper | `graphsage_dw` |
| Model Wrapper | `graphsage_mw` |
| Sampling | Neighbor sampling with configurable sizes |
| Aggregation | Mean, max, or LSTM aggregation |

**Sources:** [cogdl/models/nn/gcn.py:45-77](), [cogdl/models/nn/gat.py:54-103](), [tests/tasks/test_node_classification.py:88-100]()

### Training Configuration

Common training parameters for supervised node classification:

```python
default_dict = {
    "hidden_size": 16,
    "dropout": 0.5,
    "patience": 2,
    "epochs": 3,
    "num_layers": 2,
    "activation": "relu",
    "residual": False,
    "norm": None,
}
```

**Sources:** [tests/tasks/test_node_classification.py:9-24]()

## Unsupervised Node Classification

### Two-Stage Process

Unsupervised node classification follows a two-stage approach where node embeddings are first learned without using labels, then a downstream classifier is trained on these embeddings.

```mermaid
graph TD
    subgraph "Stage 1: Embedding Learning"
        INPUT_GRAPH["Input Graph<br/>structure only"]
        EMBED_MODELS["Embedding Models"]
        DEEPWALK["DeepWalk<br/>random walks + skip-gram"]
        NODE2VEC["Node2vec<br/>biased random walks"]
        LINE["LINE<br/>1st/2nd order proximity"]
        EMBEDDINGS["Node Embeddings<br/>fixed-size vectors"]
    end
    
    subgraph "Stage 2: Classification"
        LABELS["Training Labels<br/>percentage splits"]
        CLASSIFIER["Logistic Regression<br/>or other classifier"]
        PREDICTIONS["Node Predictions"]
    end
    
    INPUT_GRAPH --> EMBED_MODELS
    EMBED_MODELS --> DEEPWALK
    EMBED_MODELS --> NODE2VEC
    EMBED_MODELS --> LINE
    DEEPWALK --> EMBEDDINGS
    NODE2VEC --> EMBEDDINGS
    LINE --> EMBEDDINGS
    
    EMBEDDINGS --> CLASSIFIER
    LABELS --> CLASSIFIER
    CLASSIFIER --> PREDICTIONS
```

**Sources:** [tests/tasks/test_unsupervised_node_classification.py:29-37](), [tests/tasks/test_unsupervised_node_classification.py:52-62]()

### Embedding Models

| Model | Description | Key Parameters |
|-------|-------------|----------------|
| DeepWalk | Random walks + Skip-gram | `walk_length`, `walk_num`, `window_size` |
| Node2vec | Biased random walks | `p`, `q`, `walk_length`, `walk_num` |
| LINE | Large-scale network embedding | `order` (1st/2nd), `negative` samples |
| HOPE | High-order proximity | `beta` regularization |
| ProNE | Sparse matrix factorization | `step`, `theta`, `mu` |

**Sources:** [tests/tasks/test_unsupervised_node_classification.py:40-70](), [tests/tasks/test_unsupervised_node_classification.py:116-133]()

### Training Percentages

Unsupervised node classification evaluates performance with different training percentages (e.g., 10%, 20%, 50%) to assess how well embeddings generalize with limited labeled data.

**Sources:** [tests/tasks/test_unsupervised_node_classification.py:15]()

## Data Handling

### Graph Structure

Node classification tasks use the `Graph` object which contains:

| Attribute | Type | Description |
|-----------|------|-------------|
| `x` | `torch.Tensor` | Node features |
| `y` | `torch.Tensor` | Node labels |
| `edge_index` | `tuple` | Edge connectivity |
| `train_mask` | `torch.Tensor` | Training node mask |
| `val_mask` | `torch.Tensor` | Validation node mask |
| `test_mask` | `torch.Tensor` | Test node mask |

### Data Splits

The masks define which nodes are used for training, validation, and testing:

```python
# Example mask usage
train_nid = graph.mask2nid("train")  # Get training node IDs
val_nid = graph.mask2nid("val")      # Get validation node IDs  
test_nid = graph.mask2nid("test")    # Get test node IDs
```

**Sources:** [cogdl/data/data.py:575-592](), [cogdl/data/data.py:474-481]()

## Training Process

### Experiment Execution

```mermaid
graph LR
    subgraph "Configuration"
        ARGS["Arguments<br/>dataset, model, hyperparameters"]
        GET_ARGS["get_default_args_for_nc()"]
    end
    
    subgraph "Setup"
        BUILD_DATASET["build_dataset()"]
        BUILD_MODEL["build_model()"]
        DATA_WRAPPER["Data Wrapper"]
        MODEL_WRAPPER["Model Wrapper"]
    end
    
    subgraph "Training Loop"
        TRAINER["Trainer.run()"]
        FORWARD["Model Forward"]
        LOSS_COMPUTE["Loss Computation"]
        BACKWARD["Backward Pass"]
        EVAL["Evaluation"]
    end
    
    ARGS --> GET_ARGS
    GET_ARGS --> BUILD_DATASET
    GET_ARGS --> BUILD_MODEL
    BUILD_DATASET --> DATA_WRAPPER
    BUILD_MODEL --> MODEL_WRAPPER
    DATA_WRAPPER --> TRAINER
    MODEL_WRAPPER --> TRAINER
    TRAINER --> FORWARD
    FORWARD --> LOSS_COMPUTE
    LOSS_COMPUTE --> BACKWARD
    BACKWARD --> EVAL
```

**Sources:** [tests/tasks/test_node_classification.py:27-31](), [tests/tasks/test_node_classification.py:47-51]()

### Loss Functions and Optimization

Node classification typically uses:
- **Loss Function**: Cross-entropy loss for multi-class classification
- **Evaluation**: Accuracy for single-label, Micro-F1/Macro-F1 for multi-label
- **Optimization**: Adam optimizer with learning rate scheduling

## Evaluation Metrics

### Supervised Metrics

| Metric | Use Case | Implementation |
|--------|----------|----------------|
| Accuracy | Single-label classification | `test_acc` |
| Micro-F1 | Multi-label classification | `test_micro_f1` |
| Macro-F1 | Multi-label classification | `test_macro_f1` |

### Unsupervised Metrics

| Metric | Description | Example |
|--------|-------------|---------|
| Micro-F1 0.1 | F1 score with 10% training labels | `ret["Micro-F1 0.1"]` |
| Micro-F1 0.2 | F1 score with 20% training labels | `ret["Micro-F1 0.2"]` |

**Sources:** [tests/tasks/test_node_classification.py:44](), [tests/tasks/test_unsupervised_node_classification.py:37]()

## Common Usage Patterns

### Basic Supervised Training

```python
args = get_default_args_for_nc("cora", "gcn")
args.num_layers = 2
ret = train(args)
assert 0 <= ret["test_acc"] <= 1
```

### GraphSAGE with Sampling

```python
args = get_default_args_for_nc("cora", "graphsage", 
                              dw="graphsage_dw", mw="graphsage_mw")
args.sample_size = [3, 5]  # 2-hop sampling
args.batch_size = 32
ret = train(args)
```

### Unsupervised Embedding

```python
args = get_default_args_ne("wikipedia", "deepwalk")
args.walk_length = 5
args.training_percents = [0.1, 0.2, 0.5]
ret = train(args)
```

**Sources:** [tests/tasks/test_node_classification.py:47-51](), [tests/tasks/test_node_classification.py:88-100](), [tests/tasks/test_unsupervised_node_classification.py:29-37]()

---

# Page: Hyperparameter Optimization

# Hyperparameter Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [cogdl/__init__.py](cogdl/__init__.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/install.rst](docs/source/install.rst)

</details>



CogDL provides comprehensive automated hyperparameter optimization (AutoML) capabilities to systematically search for optimal model configurations. This system leverages the Optuna framework to perform efficient hyperparameter tuning across different models and datasets, eliminating the need for manual hyperparameter exploration.

This page covers the search space definition, Optuna integration, and execution workflows for automated hyperparameter optimization. For general experiment configuration and execution, see [Experiment Framework](#2.2). For training procedures and task-specific configurations, see [Training and Tasks](#5).

## AutoML Architecture

CogDL's hyperparameter optimization system extends the core experiment framework with automated search capabilities. The system integrates Optuna's trial-based optimization with CogDL's experiment execution pipeline.

### Hyperparameter Optimization Flow

```mermaid
graph TD
    subgraph "User Interface"
        USER_INPUT["User Input<br/>dataset, model, search_space"]
        SEARCH_SPACE["search_space(trial)<br/>Function Definition"]
    end
    
    subgraph "Optuna Integration"
        STUDY["optuna.create_study()<br/>Optimization Study"]
        TRIAL_GEN["trial.suggest_*()<br/>Parameter Sampling"]
        OBJECTIVE["Objective Function<br/>experiment() wrapper"]
    end
    
    subgraph "Experiment Execution"
        EXP_LOOP["experiment() API<br/>Multiple Trials"]
        CONFIG_MERGE["Configuration Merging<br/>Default + Trial params"]
        TRAIN_EXEC["Training Execution<br/>Individual Trials"]
    end
    
    subgraph "Results Management"
        TRIAL_RESULTS["Trial Results<br/>Metrics Collection"]
        BEST_PARAMS["Best Parameters<br/>Optimization Target"]
        STUDY_RESULTS["Study Results<br/>All Trial History"]
    end
    
    USER_INPUT --> SEARCH_SPACE
    SEARCH_SPACE --> STUDY
    STUDY --> TRIAL_GEN
    TRIAL_GEN --> OBJECTIVE
    OBJECTIVE --> EXP_LOOP
    EXP_LOOP --> CONFIG_MERGE
    CONFIG_MERGE --> TRAIN_EXEC
    TRAIN_EXEC --> TRIAL_RESULTS
    TRIAL_RESULTS --> BEST_PARAMS
    TRIAL_RESULTS --> STUDY_RESULTS
    STUDY_RESULTS --> TRIAL_GEN
```

**Sources:** [README.md:106-114](), [docs/source/index.rst:13](), [docs/source/index.rst:28]()

## Search Space Definition

Hyperparameter search spaces are defined through functions that accept an Optuna `trial` object and return a dictionary of parameter configurations. The search space function serves as the interface between user-defined parameter ranges and Optuna's sampling algorithms.

### Search Space Structure

```mermaid
graph LR
    subgraph "Search Space Function"
        TRIAL_INPUT["trial: optuna.Trial<br/>Input Parameter"]
        SUGGEST_METHODS["Sampling Methods<br/>suggest_categorical<br/>suggest_uniform<br/>suggest_int<br/>suggest_loguniform"]
        PARAM_DICT["Parameter Dictionary<br/>Return Configuration"]
    end
    
    subgraph "Parameter Types"
        CATEGORICAL["Categorical Parameters<br/>lr, optimizer_type"]
        CONTINUOUS["Continuous Parameters<br/>dropout, weight_decay"]
        INTEGER["Integer Parameters<br/>hidden_size, num_layers"]
        LOG_SCALE["Log-scale Parameters<br/>learning_rate ranges"]
    end
    
    TRIAL_INPUT --> SUGGEST_METHODS
    SUGGEST_METHODS --> PARAM_DICT
    SUGGEST_METHODS --> CATEGORICAL
    SUGGEST_METHODS --> CONTINUOUS
    SUGGEST_METHODS --> INTEGER
    SUGGEST_METHODS --> LOG_SCALE
```

### Common Parameter Patterns

The following table shows typical hyperparameter optimization patterns used in graph deep learning:

| Parameter Type | Optuna Method | Common Usage | Example Range |
|----------------|---------------|--------------|---------------|
| Learning Rate | `suggest_categorical` or `suggest_loguniform` | Model optimization | `[1e-4, 1e-3, 5e-3, 1e-2]` |
| Hidden Dimensions | `suggest_categorical` | Architecture sizing | `[32, 64, 128, 256]` |
| Dropout Rate | `suggest_uniform` | Regularization | `[0.0, 0.8]` |
| Number of Layers | `suggest_int` | Architecture depth | `[2, 8]` |
| Weight Decay | `suggest_loguniform` | Regularization | `[1e-6, 1e-2]` |

**Sources:** [README.md:107-112]()

## Optuna Integration

CogDL seamlessly integrates with Optuna's optimization algorithms to provide efficient hyperparameter search. The integration handles trial generation, objective evaluation, and optimization strategy selection.

### Trial Execution Architecture

```mermaid
graph TD
    subgraph "Optuna Core"
        STUDY_OBJ["Study Object<br/>Optimization Management"]
        SAMPLER["Samplers<br/>TPE, Random, Grid"]
        PRUNER["Pruners<br/>MedianPruner, HyperbandPruner"]
    end
    
    subgraph "CogDL Integration"
        OBJECTIVE_FUNC["Objective Function<br/>experiment() wrapper"]
        TRIAL_EXEC["Trial Execution<br/>Single Configuration Run"]
        METRIC_EXTRACT["Metric Extraction<br/>Validation Accuracy/Loss"]
    end
    
    subgraph "Configuration Flow"
        BASE_CONFIG["Base Configuration<br/>Default Parameters"]
        TRIAL_CONFIG["Trial Configuration<br/>Suggested Parameters"]
        MERGED_CONFIG["Merged Configuration<br/>Final Parameters"]
    end
    
    STUDY_OBJ --> SAMPLER
    SAMPLER --> OBJECTIVE_FUNC
    OBJECTIVE_FUNC --> TRIAL_EXEC
    TRIAL_EXEC --> BASE_CONFIG
    BASE_CONFIG --> TRIAL_CONFIG
    TRIAL_CONFIG --> MERGED_CONFIG
    MERGED_CONFIG --> METRIC_EXTRACT
    METRIC_EXTRACT --> STUDY_OBJ
    STUDY_OBJ --> PRUNER
```

### Optimization Strategies

CogDL supports multiple optimization strategies through Optuna's sampler and pruner ecosystem:

- **TPE Sampler**: Tree-structured Parzen Estimator for efficient search
- **Random Sampler**: Baseline random search for comparison
- **Grid Sampler**: Exhaustive search over discrete spaces
- **Median Pruner**: Early stopping for unpromising trials
- **Hyperband Pruner**: Aggressive early stopping with resource allocation

**Sources:** [README.md:106-114](), [docs/source/index.rst:28]()

## Integration with Experiment Framework

The hyperparameter optimization system integrates with CogDL's core experiment framework, maintaining compatibility with all existing models, datasets, and configuration options.

### Parameter Configuration Flow

```mermaid
graph LR
    subgraph "Configuration Sources"
        DEFAULT_ARGS["get_default_args()<br/>Model/Dataset Defaults"]
        USER_ARGS["User Arguments<br/>Explicit Parameters"]
        SEARCH_PARAMS["Search Parameters<br/>Trial Suggestions"]
    end
    
    subgraph "Configuration Processing"
        ARG_MERGE["Argument Merging<br/>Priority Resolution"]
        CONFIG_VALID["Configuration Validation<br/>Parameter Checking"]
        FINAL_CONFIG["Final Configuration<br/>Experiment Parameters"]
    end
    
    subgraph "Execution Context"
        BUILD_COMPONENTS["build_dataset()<br/>build_model()"]
        TRAIN_LOOP["Training Loop<br/>Wrapper Execution"]
        RESULT_COLLECT["Result Collection<br/>Metrics Extraction"]
    end
    
    DEFAULT_ARGS --> ARG_MERGE
    USER_ARGS --> ARG_MERGE
    SEARCH_PARAMS --> ARG_MERGE
    ARG_MERGE --> CONFIG_VALID
    CONFIG_VALID --> FINAL_CONFIG
    FINAL_CONFIG --> BUILD_COMPONENTS
    BUILD_COMPONENTS --> TRAIN_LOOP
    TRAIN_LOOP --> RESULT_COLLECT
```

### Configuration Priority

The system resolves parameter conflicts using the following priority order:
1. **Search Space Parameters**: Highest priority, overrides all others
2. **User Arguments**: Manual parameter specifications
3. **Default Arguments**: Model and dataset defaults

This hierarchy ensures that optimization trials can explore the full search space while maintaining sensible defaults for unspecified parameters.

**Sources:** [README.md:98-114]()

## Usage Patterns and Examples

### Basic Hyperparameter Optimization

The most common usage pattern involves defining a search space function and passing it to the `experiment()` API:

```python
def search_space(trial):
    return {
        "lr": trial.suggest_categorical("lr", [1e-3, 5e-3, 1e-2]),
        "hidden_size": trial.suggest_categorical("hidden_size", [32, 64, 128]),
        "dropout": trial.suggest_uniform("dropout", 0.5, 0.8),
    }

experiment(dataset="cora", model="gcn", seed=[1, 2], search_space=search_space)
```

### Multi-Model Optimization

The system supports simultaneous optimization across multiple models and seeds:

```python
experiment(
    dataset="cora", 
    model=["gcn", "gat"], 
    seed=[1, 2, 3], 
    search_space=search_space
)
```

### Advanced Search Spaces

Complex search spaces can incorporate conditional parameters and model-specific configurations:

```python
def advanced_search_space(trial):
    model_type = trial.suggest_categorical("model", ["gcn", "gat"])
    params = {
        "lr": trial.suggest_loguniform("lr", 1e-4, 1e-1),
        "hidden_size": trial.suggest_categorical("hidden_size", [16, 32, 64, 128]),
        "num_layers": trial.suggest_int("num_layers", 2, 4),
    }
    
    if model_type == "gat":
        params["num_heads"] = trial.suggest_categorical("num_heads", [1, 2, 4, 8])
    
    return params
```

**Sources:** [README.md:106-114]()

## Results and Analysis

The hyperparameter optimization system provides comprehensive results including best parameters, optimization history, and performance analysis across trials.

### Results Structure

| Component | Description | Access Method |
|-----------|-------------|---------------|
| Best Parameters | Optimal configuration found | `study.best_params` |
| Best Value | Highest achieved metric | `study.best_value` |
| Trial History | All trial results | `study.trials` |
| Optimization Plots | Convergence visualization | Optuna visualization tools |

The system automatically collects and reports optimization results, enabling users to understand the search process and parameter importance.

**Sources:** [README.md:106-114](), [docs/source/index.rst:28]()

---

# Page: Performance and Optimization

# Performance and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [cogdl/layers/gat_layer.py](cogdl/layers/gat_layer.py)
- [cogdl/operators/edge_softmax.py](cogdl/operators/edge_softmax.py)
- [cogdl/operators/mhspmm.py](cogdl/operators/mhspmm.py)
- [cogdl/operators/spmm.py](cogdl/operators/spmm.py)
- [cogdl/operators/spmm/mhTranspose.cu](cogdl/operators/spmm/mhTranspose.cu)
- [cogdl/operators/spmm/multiheadSddmm.cu](cogdl/operators/spmm/multiheadSddmm.cu)
- [cogdl/operators/spmm/spmm_cpu.cpp](cogdl/operators/spmm/spmm_cpu.cpp)
- [cogdl/operators/spmm/spmm_kernel.cu](cogdl/operators/spmm/spmm_kernel.cu)
- [cogdl/utils/spmm_utils.py](cogdl/utils/spmm_utils.py)
- [third_party/README.md](third_party/README.md)

</details>



This page documents CogDL's performance optimization system, including specialized CUDA kernels, CPU optimizations, and third-party integrations that accelerate graph neural network training and inference. The system provides optimized implementations for core graph operations like sparse matrix-matrix multiplication (SPMM), edge operations, and attention mechanisms.

For information about general model architectures, see [Models](#4). For dataset handling optimizations, see [Data Loading and Sampling](#3.3).

## Core Optimization Architecture

CogDL's performance optimizations operate through a layered architecture where high-level operations automatically select the most efficient implementation based on hardware availability and tensor properties.

```mermaid
graph TB
    subgraph "High-Level Layer"
        GAT[GATLayer]
        MODELS[Other GNN Models]
        PIPELINE[Pipeline APIs]
    end
    
    subgraph "Optimization Interface Layer"
        SPMM_UTILS[spmm_utils.py<br/>Configuration & Dispatch]
        EDGE_SOFT[EdgeSoftmax]
        MH_SPMM[MultiHeadSpMM]
        FUSED_GAT[FusedGATOp]
    end
    
    subgraph "Implementation Layer"
        CUDA_SPMM[CUDA SPMM<br/>spmm.py]
        CPU_SPMM[CPU SPMM<br/>spmm_cpu.cpp]
        EDGE_CUDA[Edge Softmax CUDA<br/>edge_softmax.py]
        MHSPMM_CUDA[Multi-Head SPMM CUDA<br/>mhspmm.py]
    end
    
    subgraph "Kernel Layer"
        SPMM_KERNELS[SPMM Kernels<br/>spmm_kernel.cu]
        EDGE_KERNELS[Edge Softmax Kernels<br/>edge_softmax.cu]
        MH_KERNELS[Multi-Head Kernels<br/>multiheadSpmm.cu]
    end
    
    subgraph "Third-Party Layer"
        ACTNN[ActNN<br/>Memory Compression]
        DGNN[dgNN<br/>Fast GAT Training]
        FASTMOE[FastMoE<br/>Mixture of Experts]
    end
    
    GAT --> EDGE_SOFT
    GAT --> MH_SPMM
    GAT --> FUSED_GAT
    MODELS --> SPMM_UTILS
    PIPELINE --> SPMM_UTILS
    
    SPMM_UTILS --> CUDA_SPMM
    SPMM_UTILS --> CPU_SPMM
    EDGE_SOFT --> EDGE_CUDA
    MH_SPMM --> MHSPMM_CUDA
    
    CUDA_SPMM --> SPMM_KERNELS
    EDGE_CUDA --> EDGE_KERNELS
    MHSPMM_CUDA --> MH_KERNELS
    
    CUDA_SPMM --> ACTNN
    GAT --> DGNN
    MODELS --> FASTMOE

    style SPMM_UTILS fill:#f9f9f9
    style SPMM_KERNELS fill:#e8e8e8
```

Sources: [cogdl/utils/spmm_utils.py:1-275](), [cogdl/operators/spmm.py:1-134](), [cogdl/layers/gat_layer.py:1-90](), [third_party/README.md:1-28]()

## SPMM Operations

Sparse Matrix-Matrix Multiplication (SPMM) is the core computational primitive for most graph neural networks. CogDL provides highly optimized SPMM implementations that automatically select the best kernel based on matrix dimensions and hardware capabilities.

### SPMM Implementation Selection

```mermaid
graph TD
    START[spmm Function Call]
    CHECK_DEVICE{Device Type?}
    CHECK_CUDA_AVAIL{CUDA Available?}
    CHECK_GRAD{Requires Grad?}
    CHECK_DIMS{Matrix Dimensions?}
    
    CUDA_FAST[Fast CUDA SPMM<br/>csrspmm]
    CPU_FAST[Fast CPU SPMM<br/>spmm_cpu]
    FALLBACK[Scatter-Add Fallback<br/>spmm_scatter]
    
    SIMPLE_KERNEL[topoSimpleSPMMKernel<br/>k < 32]
    CACHE_KERNEL[topoCacheSPMMKernel<br/>k < 64]
    COARSEN_KERNEL[topoCacheCoarsenSPMMKernel<br/>k >= 64]
    
    START --> CHECK_DEVICE
    CHECK_DEVICE -->|GPU| CHECK_CUDA_AVAIL
    CHECK_DEVICE -->|CPU| CHECK_GRAD
    
    CHECK_CUDA_AVAIL -->|Yes| CUDA_FAST
    CHECK_CUDA_AVAIL -->|No| FALLBACK
    
    CHECK_GRAD -->|No| CPU_FAST
    CHECK_GRAD -->|Yes| FALLBACK
    
    CUDA_FAST --> CHECK_DIMS
    CHECK_DIMS -->|k < 32| SIMPLE_KERNEL
    CHECK_DIMS -->|32 <= k < 64| CACHE_KERNEL
    CHECK_DIMS -->|k >= 64| COARSEN_KERNEL

    style CUDA_FAST fill:#f9f9f9
    style CPU_FAST fill:#f9f9f9
    style FALLBACK fill:#ffe6e6
```

The SPMM operation selection logic in `spmm` function handles multiple scenarios:

| Condition | Implementation | Performance Characteristics |
|-----------|----------------|---------------------------|
| GPU + CUDA kernels available | `csrspmm` with optimized kernels | Highest performance, memory efficient |
| CPU + no gradients required | `spmm_cpu` with OpenMP | Multi-threaded CPU execution |
| Fallback scenarios | `spmm_scatter` with PyTorch ops | Compatible but slower |

Sources: [cogdl/utils/spmm_utils.py:85-124](), [cogdl/operators/spmm.py:24-27](), [cogdl/operators/spmm/spmm_kernel.cu:155-594]()

### CUDA Kernel Optimization Strategies

The CUDA SPMM kernels use different optimization strategies based on the feature dimension `k`:

**Simple Kernel (k < 32)**: Direct computation without shared memory caching
```
topoSimpleSPMMKernel: Each thread handles one element directly
Block size: (k, row_per_block) where row_per_block = 128/k
```

**Cache Kernel (32 ≤ k < 64)**: Uses shared memory to cache column indices
```
topoCacheSPMMKernel: 32 threads cooperatively load indices
Shared memory: 128 * sizeof(int) for caching
```

**Coarsened Kernel (k ≥ 64)**: Processes multiple outputs per thread
```
topoCacheCoarsenSPMMKernel: Each thread computes 2 output elements
Shared memory: 8 * 32 * sizeof(int) for larger cache
```

Sources: [cogdl/operators/spmm/spmm_kernel.cu:136-190](), [cogdl/operators/spmm/spmm_kernel.cu:77-134](), [cogdl/operators/spmm/spmm_kernel.cu:7-75]()

### ActNN Integration

CogDL integrates with ActNN for memory-efficient training through activation compression:

```mermaid
graph LR
    INPUT[Input Features]
    FORWARD[Forward Pass<br/>SPMMFunction]
    COMPRESS[Quantize Activation<br/>quantize_activation]
    STORE[Store Quantized<br/>in ctx.backward_csc]
    
    BACKWARD[Backward Pass<br/>ActSPMMFunction.backward]
    DECOMPRESS[Dequantize Activation<br/>dequantize_activation]
    COMPUTE_GRAD[Compute Gradients]
    
    INPUT --> FORWARD
    FORWARD --> COMPRESS
    COMPRESS --> STORE
    STORE --> BACKWARD
    BACKWARD --> DECOMPRESS
    DECOMPRESS --> COMPUTE_GRAD

    style COMPRESS fill:#f9f9f9
    style DECOMPRESS fill:#f9f9f9
```

The `ActSPMMFunction` compresses activations during forward pass and decompresses them during backward pass, reducing memory footprint significantly.

Sources: [cogdl/operators/spmm.py:89-133](), [cogdl/operators/spmm.py:83-86]()

## Specialized Graph Operations

### Edge Softmax

Edge softmax operations are critical for attention mechanisms in GAT and other attention-based models. CogDL provides optimized implementations that avoid materializing full attention matrices.

```mermaid
graph TB
    subgraph "Edge Softmax Operation Flow"
        EDGE_VAL[Edge Values<br/>shape: E x H]
        CHECK_DEVICE{Device == GPU?}
        CHECK_KERNEL{CUDA Kernel Available?}
        
        CUDA_SOFTMAX[csr_edge_softmax<br/>Optimized CUDA kernel]
        FALLBACK_SOFTMAX[edge_softmax_val<br/>PyTorch fallback]
        
        RESULT[Softmax Edge Values<br/>shape: E x H]
    end
    
    EDGE_VAL --> CHECK_DEVICE
    CHECK_DEVICE -->|Yes| CHECK_KERNEL
    CHECK_DEVICE -->|No| FALLBACK_SOFTMAX
    
    CHECK_KERNEL -->|Yes| CUDA_SOFTMAX
    CHECK_KERNEL -->|No| FALLBACK_SOFTMAX
    
    CUDA_SOFTMAX --> RESULT
    FALLBACK_SOFTMAX --> RESULT

    style CUDA_SOFTMAX fill:#f9f9f9
    style FALLBACK_SOFTMAX fill:#ffe6e6
```

Sources: [cogdl/utils/spmm_utils.py:172-189](), [cogdl/operators/edge_softmax.py:17-39]()

### Multi-Head SPMM

Multi-head sparse matrix multiplication is essential for multi-head attention mechanisms. The optimization handles multiple attention heads efficiently without materializing intermediate tensors.

**Optimized Path**: Uses `csrmhspmm` kernel for GPU execution with multiple heads
**Fallback Path**: Iterates through heads individually using standard SPMM

```mermaid
graph LR
    subgraph "Multi-Head SPMM Components"
        ATTENTION[Attention Weights<br/>E x H]
        FEATURES[Node Features<br/>N x H x F]
        
        MH_KERNEL[csrmhspmm<br/>CUDA kernel]
        INDIVIDUAL[Per-head SPMM<br/>Loop over heads]
        
        OUTPUT[Output Features<br/>N x HF]
    end
    
    ATTENTION --> MH_KERNEL
    FEATURES --> MH_KERNEL
    MH_KERNEL --> OUTPUT
    
    ATTENTION --> INDIVIDUAL
    FEATURES --> INDIVIDUAL
    INDIVIDUAL --> OUTPUT

    style MH_KERNEL fill:#f9f9f9
    style INDIVIDUAL fill:#ffe6e6
```

Sources: [cogdl/utils/spmm_utils.py:201-227](), [cogdl/operators/mhspmm.py:34-35]()

### Fused GAT Operations

For symmetric graphs with no dropout, CogDL provides fused GAT operations that combine attention computation and message passing into a single kernel.

**Conditions for Fused GAT**:
- `dropout.p == 0.0`
- `graph.is_symmetric() == True` 
- `check_fused_gat() == True`

When conditions are met, `fused_gat_op` is used instead of separate edge softmax and multi-head SPMM operations.

Sources: [cogdl/layers/gat_layer.py:68-70](), [cogdl/utils/spmm_utils.py:251-264]()

## CPU Optimizations

CogDL provides OpenMP-accelerated CPU implementations for scenarios where CUDA is not available or when processing smaller graphs.

### CPU SPMM Implementation

The CPU SPMM kernel uses OpenMP for parallel processing:

```cpp
#pragma omp parallel for schedule(dynamic)
for (int i = 0; i < m; ++i) {
    int row_start = rowptr_ptr[i], row_end = rowptr_ptr[i + 1];
    // Process row i in parallel
}
```

**Key Features**:
- Dynamic scheduling for load balancing
- Vectorized inner loops for better cache utilization
- Separate entry point `csr_spmm_cpu` with type checking

Sources: [cogdl/operators/spmm/spmm_cpu.cpp:24-36](), [cogdl/utils/spmm_utils.py:55-72]()

## Configuration System

CogDL uses a global configuration system to manage optimization states and avoid redundant initializations.

### Configuration Structure

```mermaid
graph TB
    subgraph "CONFIGS Dictionary"
        FAST_SPMM[fast_spmm<br/>CUDA SPMM function]
        CSRMHSPMM[csrmhspmm<br/>Multi-head SPMM function]
        CSR_EDGE_SOFTMAX[csr_edge_softmax<br/>Edge softmax function]
        FUSED_GAT_FUNC[fused_gat_func<br/>Fused GAT function]
        FAST_SPMM_CPU[fast_spmm_cpu<br/>CPU SPMM function]
    end
    
    subgraph "Flags"
        SPMM_FLAG[spmm_flag<br/>SPMM initialized]
        MH_SPMM_FLAG[mh_spmm_flag<br/>Multi-head initialized]
        FUSED_GAT_FLAG[fused_gat_flag<br/>Fused GAT initialized]
        SPMM_CPU_FLAG[spmm_cpu_flag<br/>CPU SPMM initialized]
    end
    
    subgraph "Initialize Functions"
        INIT_SPMM[initialize_spmm]
        INIT_EDGE_SOFT[initialize_edge_softmax]
        INIT_FUSED_GAT[initialize_fused_gat]
        INIT_SPMM_CPU[initialize_spmm_cpu]
    end
    
    INIT_SPMM --> FAST_SPMM
    INIT_SPMM --> SPMM_FLAG
    
    INIT_EDGE_SOFT --> CSRMHSPMM
    INIT_EDGE_SOFT --> CSR_EDGE_SOFTMAX
    INIT_EDGE_SOFT --> MH_SPMM_FLAG
    
    INIT_FUSED_GAT --> FUSED_GAT_FUNC
    INIT_FUSED_GAT --> FUSED_GAT_FLAG
    
    INIT_SPMM_CPU --> FAST_SPMM_CPU
    INIT_SPMM_CPU --> SPMM_CPU_FLAG

    style FAST_SPMM fill:#f9f9f9
    style CSRMHSPMM fill:#f9f9f9
    style CSR_EDGE_SOFTMAX fill:#f9f9f9
```

This system ensures that:
- CUDA extensions are compiled only once
- Failed compilations don't cause repeated attempts
- Runtime checks determine which optimizations are available

Sources: [cogdl/utils/spmm_utils.py:4-14](), [cogdl/utils/spmm_utils.py:21-41]()

## Third-Party Integrations

CogDL integrates with several third-party libraries to enhance performance and capabilities.

### Available Integrations

| Library | Purpose | Integration Point |
|---------|---------|------------------|
| **ActNN** | Memory-efficient training through activation compression | [ActSPMMFunction](#core-optimization-architecture) |
| **dgNN** | Fast GAT training with reduced GPU memory usage | GAT layer optimizations |
| **FastMoE** | Mixture of Experts for large-scale GNN models | Model architecture extensions |

### Installation and Setup

Each third-party library requires separate installation:

```bash
# dgNN installation
cd third_party/dgNN
python setup.py install

# ActNN installation  
cd third_party/actnn/actnn
pip install -v -e .

# FastMoE installation
cd third_party/fastmoe
python setup.py install
```

The libraries are included as git submodules and provide optional performance enhancements when available.

Sources: [third_party/README.md:9-27](), [.gitmodules:1-16]()

---

# Page: Optimized Operations

# Optimized Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cogdl/layers/gat_layer.py](cogdl/layers/gat_layer.py)
- [cogdl/operators/edge_softmax.py](cogdl/operators/edge_softmax.py)
- [cogdl/operators/mhspmm.py](cogdl/operators/mhspmm.py)
- [cogdl/operators/spmm.py](cogdl/operators/spmm.py)
- [cogdl/operators/spmm/mhTranspose.cu](cogdl/operators/spmm/mhTranspose.cu)
- [cogdl/operators/spmm/multiheadSddmm.cu](cogdl/operators/spmm/multiheadSddmm.cu)
- [cogdl/operators/spmm/spmm_kernel.cu](cogdl/operators/spmm/spmm_kernel.cu)
- [cogdl/utils/spmm_utils.py](cogdl/utils/spmm_utils.py)

</details>



This page covers CogDL's performance-critical operations layer, which provides highly optimized CUDA kernels and CPU implementations for graph neural network computations. These operations form the computational backbone of CogDL's models, delivering significant speedups over naive PyTorch implementations through specialized sparse matrix operations, memory optimizations, and hardware-specific acceleration.

For information about third-party performance integrations, see [Third-Party Integrations](#6.2).

## Overview

CogDL's optimized operations focus on three core computational patterns that dominate GNN workloads:

| Operation Type | Purpose | Key Benefit |
|---|---|---|
| **Sparse Matrix-Matrix Multiplication (SPMM)** | Graph convolution backbone | 10-100x speedup over scatter-gather |
| **Edge Softmax** | Attention mechanism normalization | Memory-efficient softmax over graph edges |
| **Multi-Head SPMM** | Multi-head attention computation | Fused computation for attention layers |

The system provides both CUDA and CPU implementations with automatic fallback mechanisms, ensuring compatibility across different hardware configurations.

## Architecture Overview

```mermaid
graph TB
    subgraph "High-Level Interface"
        spmm_func["spmm()"]
        edge_softmax_func["edge_softmax()"]
        mh_spmm_func["mh_spmm()"]
        fused_gat_func["fused_gat_op()"]
    end
    
    subgraph "Configuration Management"
        CONFIGS["CONFIGS Dictionary"]
        init_spmm["initialize_spmm()"]
        init_edge["initialize_edge_softmax()"]
        init_fused["initialize_fused_gat()"]
    end
    
    subgraph "CUDA Kernels"
        spmm_cuda["spmm.csr_spmm()"]
        edge_cuda["edge_softmax.edge_softmax()"]
        mhspmm_cuda["mhspmm.mhspmm()"]
        fused_cuda["fused_gat.fused_gat_func()"]
    end
    
    subgraph "CPU Fallbacks"
        spmm_cpu["spmm_cpu.csr_spmm_cpu()"]
        scatter_fallback["spmm_scatter()"]
        edge_val_fallback["edge_softmax_val()"]
    end
    
    subgraph "Autograd Functions"
        SPMMFunction["SPMMFunction"]
        ActSPMMFunction["ActSPMMFunction"]
        EdgeSoftmaxFunction["EdgeSoftmaxFunction"]
        MHSPMMFunction["MHSPMMFunction"]
    end
    
    spmm_func --> CONFIGS
    edge_softmax_func --> CONFIGS
    mh_spmm_func --> CONFIGS
    
    init_spmm --> spmm_cuda
    init_spmm --> spmm_cpu
    init_edge --> edge_cuda
    init_fused --> fused_cuda
    
    CONFIGS --> SPMMFunction
    CONFIGS --> ActSPMMFunction
    CONFIGS --> EdgeSoftmaxFunction
    CONFIGS --> MHSPMMFunction
    
    SPMMFunction --> spmm_cuda
    SPMMFunction --> scatter_fallback
    EdgeSoftmaxFunction --> edge_cuda
    EdgeSoftmaxFunction --> edge_val_fallback
    MHSPMMFunction --> mhspmm_cuda
```

**Sources:** [cogdl/utils/spmm_utils.py:4-14](), [cogdl/operators/spmm.py:11-31](), [cogdl/operators/mhspmm.py:9-41](), [cogdl/operators/edge_softmax.py:7-23]()

## SPMM Operations

### Core SPMM Implementation

The Sparse Matrix-Matrix Multiplication (SPMM) operation is the most critical component, implementing the core `A @ X` computation where `A` is a sparse adjacency matrix and `X` is a dense feature matrix.

```mermaid
graph LR
    subgraph "SPMM Interface"
        csrspmm["csrspmm()"]
        spmm_main["spmm()"]
        SpMM_class["SpMM Module"]
    end
    
    subgraph "Autograd Integration"
        SPMMFunction["SPMMFunction.apply()"]
        ActSPMMFunction["ActSPMMFunction.apply()"]
    end
    
    subgraph "CUDA Kernels"
        csr_spmm["spmm.csr_spmm()"]
        csr_no_edge["spmm.csr_spmm_no_edge_value()"]
        csr2csc["spmm.csr2csc()"]
    end
    
    subgraph "CPU Implementation"
        spmm_cpu_func["spmm_cpu.csr_spmm_cpu()"]
        scatter_add["spmm_scatter()"]
    end
    
    csrspmm --> SPMMFunction
    csrspmm --> ActSPMMFunction
    spmm_main --> SPMMFunction
    SpMM_class --> spmm_main
    
    SPMMFunction --> csr_spmm
    SPMMFunction --> csr_no_edge
    SPMMFunction --> csr2csc
    ActSPMMFunction --> csr_spmm
    
    spmm_main --> spmm_cpu_func
    spmm_main --> scatter_add
```

**Sources:** [cogdl/operators/spmm.py:24-81](), [cogdl/utils/spmm_utils.py:85-135]()

### CUDA Kernel Optimization

The CUDA kernels implement three different strategies optimized for different matrix dimensions:

| Kernel | Condition | Optimization Strategy |
|---|---|---|
| `topoSimpleSPMMKernel` | `k < 32` | Simple thread-per-element |
| `topoCacheSPMMKernel` | `k < 64` | Shared memory caching |
| `topoCacheCoarsenSPMMKernel` | `k >= 64` | Coalesced memory access |

```mermaid
graph TD
    subgraph "CUDA Kernel Selection"
        input["Input: m x k matrix"]
        k_check{"k < 32?"}
        k_check2{"k < 64?"}
        
        simple["topoSimpleSPMMKernel<br/>128/k threads per block"]
        cache["topoCacheSPMMKernel<br/>Shared memory 128*sizeof(int)"]
        coarsen["topoCacheCoarsenSPMMKernel<br/>8*32*sizeof(int) shared memory"]
        
        input --> k_check
        k_check -->|Yes| simple
        k_check -->|No| k_check2
        k_check2 -->|Yes| cache
        k_check2 -->|No| coarsen
    end
    
    subgraph "Memory Optimization"
        shared_mem["Shared Memory"]
        coalesced["Coalesced Access"]
        warp_sync["Warp Synchronization"]
        
        cache --> shared_mem
        coarsen --> shared_mem
        coarsen --> coalesced
        cache --> warp_sync
        coarsen --> warp_sync
    end
```

**Sources:** [cogdl/operators/spmm/spmm_kernel.cu:136-190](), [cogdl/operators/spmm/spmm_kernel.cu:534-594]()

## Edge Softmax Operations

### Implementation Strategy

Edge softmax computes per-node softmax over incoming edges, which is essential for attention mechanisms in GAT and similar models.

```mermaid
graph LR
    subgraph "Edge Softmax Interface"
        edge_softmax["edge_softmax()"]
        EdgeSoftmax_class["EdgeSoftmax Module"]
    end
    
    subgraph "CUDA Implementation"
        csr_edge_softmax["csr_edge_softmax()"]
        EdgeSoftmaxFunction["EdgeSoftmaxFunction"]
    end
    
    subgraph "CPU Fallback"
        edge_softmax_val["edge_softmax_val()"]
        spmm_based["SPMM-based computation"]
    end
    
    edge_softmax --> csr_edge_softmax
    edge_softmax --> edge_softmax_val
    EdgeSoftmax_class --> edge_softmax
    
    csr_edge_softmax --> EdgeSoftmaxFunction
    edge_softmax_val --> spmm_based
```

**Sources:** [cogdl/operators/edge_softmax.py:17-38](), [cogdl/utils/spmm_utils.py:149-189]()

## Multi-Head SPMM

### Specialized Multi-Head Operations

Multi-head SPMM operations are optimized for attention mechanisms that require multiple parallel attention heads.

```mermaid
graph TB
    subgraph "Multi-Head Interface"
        mh_spmm["mh_spmm()"]
        MultiHeadSpMM_class["MultiHeadSpMM Module"]
    end
    
    subgraph "Implementation Selection"
        device_check{"GPU Available?"}
        nhead_check{"nhead > 1?"}
        
        mhspmm_kernel["csrmhspmm()"]
        single_head["Single head SPMM"]
        cpu_fallback["CPU multi-head loop"]
    end
    
    subgraph "CUDA Kernels"
        MHSPMMFunction["MHSPMMFunction"]
        mhspmm_cuda["mhspmm.mhspmm()"]
        mhsddmm_cuda["mhsddmm.mhsddmm()"]
        mhtranspose["mhtranspose.mhtranspose()"]
    end
    
    mh_spmm --> device_check
    MultiHeadSpMM_class --> mh_spmm
    
    device_check -->|Yes| nhead_check
    device_check -->|No| cpu_fallback
    nhead_check -->|Yes| mhspmm_kernel
    nhead_check -->|No| single_head
    
    mhspmm_kernel --> MHSPMMFunction
    MHSPMMFunction --> mhspmm_cuda
    MHSPMMFunction --> mhsddmm_cuda
    MHSPMMFunction --> mhtranspose
```

**Sources:** [cogdl/operators/mhspmm.py:34-64](), [cogdl/utils/spmm_utils.py:201-238]()

## Fused GAT Operations

### Specialized Attention Fusion

Fused GAT operations combine attention computation and message passing into a single optimized kernel for improved performance.

```mermaid
graph LR
    subgraph "GAT Layer Integration"
        GATLayer["GATLayer.forward()"]
        condition_check{"Dropout == 0 AND<br/>Symmetric AND<br/>Fused Available?"}
    end
    
    subgraph "Fused Path"
        fused_gat_op["fused_gat_op()"]
        fused_gat_func["fused_gat_func()"]
    end
    
    subgraph "Standard Path"
        edge_attention["LeakyReLU + EdgeSoftmax"]
        mhspmm["MultiHeadSpMM"]
    end
    
    GATLayer --> condition_check
    condition_check -->|Yes| fused_gat_op
    condition_check -->|No| edge_attention
    
    fused_gat_op --> fused_gat_func
    edge_attention --> mhspmm
```

**Sources:** [cogdl/layers/gat_layer.py:68-77](), [cogdl/utils/spmm_utils.py:251-274]()

## Memory Optimizations

### ActNN Integration

The system supports ActNN integration for memory-efficient training through activation compression.

```mermaid
graph TB
    subgraph "ActNN Integration"
        ActSPMMFunction["ActSPMMFunction"]
        quantize["quantize_activation()"]
        dequantize["dequantize_activation()"]
    end
    
    subgraph "Memory Management"
        forward_path["Forward Pass"]
        backward_path["Backward Pass"]
        
        store_quantized["Store Quantized Activations"]
        restore_full["Restore Full Precision"]
    end
    
    ActSPMMFunction --> forward_path
    ActSPMMFunction --> backward_path
    
    forward_path --> quantize
    forward_path --> store_quantized
    backward_path --> dequantize
    backward_path --> restore_full
```

**Sources:** [cogdl/operators/spmm.py:89-133]()

## Configuration and Initialization

### Dynamic Loading System

The optimized operations use a dynamic loading system that handles CUDA kernel compilation and graceful fallbacks.

```mermaid
graph TD
    subgraph "Configuration Management"
        CONFIGS["CONFIGS Dictionary"]
        flags["Initialization Flags"]
    end
    
    subgraph "Dynamic Loading"
        torch_load["torch.utils.cpp_extension.load()"]
        cuda_check["torch.cuda.is_available()"]
        exception_handle["Exception Handling"]
    end
    
    subgraph "Fallback Chain"
        cuda_impl["CUDA Implementation"]
        cpu_impl["CPU Implementation"]
        pytorch_impl["PyTorch Fallback"]
    end
    
    CONFIGS --> flags
    flags --> torch_load
    torch_load --> cuda_check
    cuda_check --> exception_handle
    
    exception_handle -->|Success| cuda_impl
    exception_handle -->|CUDA Fail| cpu_impl
    exception_handle -->|All Fail| pytorch_impl
```

**Sources:** [cogdl/utils/spmm_utils.py:21-41](), [cogdl/operators/spmm.py:11-31](), [cogdl/operators/edge_softmax.py:7-23]()

## Module Integration

### PyTorch Module Wrappers

The optimized operations are wrapped in PyTorch modules for easy integration with existing model architectures.

| Module Class | Purpose | Key Methods |
|---|---|---|
| `SpMM` | SPMM operations | `forward(graph, x)` |
| `SpMM_CPU` | CPU-only SPMM | `forward(graph, x)` |
| `EdgeSoftmax` | Edge softmax | `forward(graph, edge_val)` |
| `MultiHeadSpMM` | Multi-head SPMM | `forward(graph, attention, h)` |
| `FusedGATOp` | Fused GAT operations | `forward(attn_row, attn_col, graph, negative_slope, in_feat)` |

**Sources:** [cogdl/utils/spmm_utils.py:126-275]()

---

# Page: Third-Party Integrations

# Third-Party Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [cogdl/operators/spmm/spmm_cpu.cpp](cogdl/operators/spmm/spmm_cpu.cpp)
- [third_party/README.md](third_party/README.md)

</details>



This document covers CogDL's integration with external libraries that enhance performance, memory efficiency, and specialized capabilities. These integrations are implemented as Git submodules and optional dependencies that extend CogDL's core functionality without requiring modifications to the base framework.

For information about CogDL's native performance optimizations like SPMM operations and CUDA kernels, see [Optimized Operations](#6.1). For core training and model execution, see [Training and Tasks](#5).

## Overview

CogDL integrates with three primary third-party libraries to address specific computational challenges in graph deep learning:

| Library | Purpose | Primary Use Case |
|---------|---------|------------------|
| dgNN | Memory-efficient GAT training | Large-scale Graph Attention Networks |
| ActNN | Activation compression | Memory-constrained training environments |
| FastMoE | Mixture of Experts | Scalable model capacity with sparse computation |

These libraries are integrated as Git submodules and provide optional functionality that can be enabled when specific performance or memory requirements need to be met.

Sources: [.gitmodules:1-16](), [third_party/README.md:1-28]()

## Integration Architecture

The third-party integrations are designed to plug into CogDL's existing training pipeline without disrupting the core experiment framework:

```mermaid
graph TB
    subgraph "CogDL Core"
        EXP["experiment()"]
        TRAIN["train()"]
        MODEL["Model Classes"]
        OPTIM["Optimization Loop"]
    end
    
    subgraph "Third-Party Layer"
        DGNN["dgNN Integration"]
        ACTNN["ActNN Integration"] 
        FASTMOE["FastMoE Integration"]
    end
    
    subgraph "Submodule Structure"
        DGNN_PATH["third_party/dgNN"]
        ACTNN_PATH["third_party/actnn"]
        FASTMOE_PATH["third_party/fastmoe"]
    end
    
    subgraph "Performance Targets"
        GAT_OPT["GAT Memory Optimization"]
        ACT_COMP["Activation Compression"]
        MOE_SCALE["MoE Scaling"]
    end
    
    EXP --> TRAIN
    TRAIN --> MODEL
    MODEL --> OPTIM
    
    OPTIM --> DGNN
    OPTIM --> ACTNN
    MODEL --> FASTMOE
    
    DGNN --> DGNN_PATH
    ACTNN --> ACTNN_PATH
    FASTMOE --> FASTMOE_PATH
    
    DGNN --> GAT_OPT
    ACTNN --> ACT_COMP
    FASTMOE --> MOE_SCALE
```

Sources: [.gitmodules:1-16](), [third_party/README.md:1-8]()

## Library Details

### dgNN - Memory-Efficient GAT Training

dgNN provides optimized implementations for Graph Attention Networks that significantly reduce GPU memory consumption during training.

**Key Features:**
- Specialized GAT layer implementations with reduced memory footprint
- Optimized attention computation patterns
- Integration with CogDL's GAT model variants

**Submodule Configuration:**
- Repository: `dgSPARSE/dgNN`
- Path: `third_party/dgNN`
- Branch: `main`

Sources: [.gitmodules:1-5](), [third_party/README.md:3]()

### ActNN - Activation Compression

ActNN reduces training memory footprint by compressing activations stored during the forward pass for backpropagation.

**Key Features:**
- Transparent activation compression during training
- Configurable compression levels and strategies
- Compatible with most CogDL model architectures

**Submodule Configuration:**
- Repository: `ucbrise/actnn`
- Path: `third_party/actnn`
- Branch: `main`

Sources: [.gitmodules:6-10](), [third_party/README.md:5]()

### FastMoE - Mixture of Experts

FastMoE enables the implementation of GNN models with Mixture of Experts (MoE) architectures for improved model capacity with sparse computation.

**Key Features:**
- MoE layer implementations for graph neural networks
- Expert routing and load balancing
- Scalable model capacity without proportional compute increase

**Submodule Configuration:**
- Repository: `laekov/fastmoe`
- Path: `third_party/fastmoe`
- Branch: `master`

Sources: [.gitmodules:11-16](), [third_party/README.md:7]()

## Installation and Setup

Each third-party library requires separate installation after cloning the CogDL repository with submodules:

```mermaid
graph LR
    subgraph "Installation Flow"
        CLONE["git clone --recursive"]
        DGNN_SETUP["dgNN Setup"]
        ACTNN_SETUP["ActNN Setup"] 
        FASTMOE_SETUP["FastMoE Setup"]
    end
    
    subgraph "Installation Commands"
        DGNN_CMD["python setup.py install"]
        ACTNN_CMD["pip install -v -e ."]
        FASTMOE_CMD["python setup.py install"]
    end
    
    subgraph "Working Directories"
        DGNN_DIR["third_party/dgNN/"]
        ACTNN_DIR["third_party/actnn/actnn/"]
        FASTMOE_DIR["third_party/fastmoe/"]
    end
    
    CLONE --> DGNN_SETUP
    CLONE --> ACTNN_SETUP
    CLONE --> FASTMOE_SETUP
    
    DGNN_SETUP --> DGNN_DIR
    ACTNN_SETUP --> ACTNN_DIR
    FASTMOE_SETUP --> FASTMOE_DIR
    
    DGNN_DIR --> DGNN_CMD
    ACTNN_DIR --> ACTNN_CMD
    FASTMOE_DIR --> FASTMOE_CMD
```

### Installation Steps

**dgNN Installation:**
```bash
cd third_party/dgNN
python setup.py install
```

**ActNN Installation:**
```bash
cd third_party/actnn/actnn
pip install -v -e .
```

**FastMoE Installation:**
```bash
cd third_party/fastmoe
python setup.py install
```

Sources: [third_party/README.md:9-28]()

## Integration Benefits

### Memory Efficiency Improvements

The third-party integrations address different aspects of memory consumption in graph deep learning:

| Integration | Memory Target | Typical Reduction |
|-------------|---------------|-------------------|
| dgNN | GAT attention matrices | 50-80% GPU memory |
| ActNN | Forward pass activations | 2-8x memory reduction |
| FastMoE | Model parameters | Sparse utilization |

### Performance Characteristics

These integrations enable training of larger models and graphs that would otherwise exceed available hardware resources:

- **dgNN**: Enables GAT training on graphs with millions of nodes
- **ActNN**: Allows larger batch sizes and deeper networks within memory constraints  
- **FastMoE**: Supports models with expert capacity far exceeding dense equivalents

Sources: [third_party/README.md:3-7]()

## Usage Patterns

The third-party integrations are designed to be drop-in replacements or optional enhancements that can be enabled through CogDL's configuration system. When available, they automatically integrate with compatible model architectures and training routines.

Integration detection and usage typically occurs during:
1. Model instantiation for architecture-specific optimizations
2. Training loop initialization for memory management
3. Forward/backward pass execution for computational optimizations

The modular design ensures that CogDL functions normally when these libraries are not available, with graceful fallback to standard implementations.

Sources: [.gitmodules:1-16](), [third_party/README.md:1-28]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cogdl/datasets/README.md](cogdl/datasets/README.md)
- [cogdl/models/README.md](cogdl/models/README.md)
- [cogdl/oag/README.md](cogdl/oag/README.md)
- [cogdl/oag/bert_model.py](cogdl/oag/bert_model.py)
- [cogdl/oag/dual_position_bert_model.py](cogdl/oag/dual_position_bert_model.py)
- [cogdl/oag/oagbert.py](cogdl/oag/oagbert.py)
- [cogdl/oag/oagbert_metainfo.py](cogdl/oag/oagbert_metainfo.py)
- [cogdl/oag/utils.py](cogdl/oag/utils.py)
- [examples/oagbert/calculate_paper_similarity.py](examples/oagbert/calculate_paper_similarity.py)
- [examples/oagbert/generate_title.py](examples/oagbert/generate_title.py)
- [examples/oagbert/oagbert_encode_paper.py](examples/oagbert/oagbert_encode_paper.py)
- [examples/oagbert/oagbert_metainfo_zh_similarity.py](examples/oagbert/oagbert_metainfo_zh_similarity.py)
- [examples/simple_hgn/README.md](examples/simple_hgn/README.md)
- [examples/simple_hgn/conv.py](examples/simple_hgn/conv.py)
- [examples/simple_hgn/run.py](examples/simple_hgn/run.py)
- [tests/tasks/test_encode_paper.py](tests/tasks/test_encode_paper.py)
- [tests/test_oag.py](tests/test_oag.py)

</details>



This document covers CogDL's advanced capabilities that extend beyond basic graph neural network training. These features include specialized academic language models, optimized graph operations, and advanced model architectures for complex graph learning scenarios.

For basic model training and standard GNN implementations, see [Models](#4). For performance optimizations and third-party integrations, see [Performance and Optimization](#6).

## OAG-BERT Integration

CogDL's most prominent advanced feature is its integration with OAG-BERT (Open Academic Graph BERT), a heterogeneous entity-augmented academic language model. This integration provides specialized capabilities for academic text understanding and entity-aware language modeling.

### Architecture Overview

```mermaid
graph TB
    subgraph "OAG-BERT Versions"
        V1["oagbert-v1<br/>Vanilla Academic BERT"]
        V2["oagbert-v2<br/>Entity-Augmented"]
        V2LM["oagbert-v2-lm<br/>Language Model"]
        V2SIM["oagbert-v2-sim<br/>Similarity Model"]
        V2ZH["oagbert-v2-zh<br/>Chinese Version"]
    end
    
    subgraph "Core Components"
        OAGBERT["OAGBertPretrainingModel"]
        METAINFO["OAGMetaInfoBertModel"]
        DUAL["DualPositionBertModel"]
        TOKENIZER["BertTokenizer/SentencePiece"]
    end
    
    subgraph "Advanced Capabilities"
        ENCODE["encode_paper()"]
        DECODE["decode_beamsearch()"]
        GENTITLE["generate_title()"]
        CALCPROB["calculate_span_prob()"]
    end
    
    V1 --> OAGBERT
    V2 --> METAINFO
    V2LM --> METAINFO
    V2SIM --> METAINFO
    V2ZH --> METAINFO
    
    METAINFO --> DUAL
    OAGBERT --> DUAL
    METAINFO --> TOKENIZER
    
    METAINFO --> ENCODE
    METAINFO --> DECODE
    METAINFO --> GENTITLE
    METAINFO --> CALCPROB
```

Sources: [cogdl/oag/oagbert.py:12-21](), [cogdl/oag/oagbert_metainfo.py:11-27](), [cogdl/oag/README.md:6-87]()

### Entity-Augmented Language Model

The `OAGMetaInfoBertModel` class provides advanced entity-aware language modeling capabilities, supporting multiple heterogeneous entity types within academic texts.

```mermaid
graph LR
    subgraph "Input Processing"
        TITLE["title"]
        ABSTRACT["abstract"]
        AUTHORS["authors[]"]
        VENUE["venue"]
        CONCEPTS["concepts[]"]
        AFFILIATIONS["affiliations[]"]
    end
    
    subgraph "Entity Type Mapping"
        TEXT["TEXT (0)"]
        AUTHOR["AUTHOR (1)"]
        VENUE_TYPE["VENUE (2)"]
        AFF["AFF (3)"]
        FOS["FOS (4)"]
        FUND["FUND (5)"]
    end
    
    subgraph "Core Methods"
        BUILD["build_inputs()"]
        ENCODE_PAPER["encode_paper()"]
        CALC_SPAN["calculate_span_prob()"]
        BEAM_SEARCH["decode_beamsearch()"]
    end
    
    TITLE --> TEXT
    ABSTRACT --> TEXT
    AUTHORS --> AUTHOR
    VENUE --> VENUE_TYPE
    CONCEPTS --> FOS
    AFFILIATIONS --> AFF
    
    TEXT --> BUILD
    AUTHOR --> BUILD
    VENUE_TYPE --> BUILD
    AFF --> BUILD
    FOS --> BUILD
    
    BUILD --> ENCODE_PAPER
    BUILD --> CALC_SPAN
    BUILD --> BEAM_SEARCH
```

Sources: [cogdl/oag/oagbert_metainfo.py:167-258](), [cogdl/oag/utils.py:21]()

### Key Capabilities

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `build_inputs()` | Constructs model inputs from academic paper metadata | Tuple of tensors |
| `encode_paper()` | Generates embeddings for different entity types | Dictionary with entity embeddings |
| `calculate_span_prob()` | Computes probability for entity spans using greedy decoding | Tuple of (probability, token_probs) |
| `decode_beamsearch()` | Generates entity spans using beam search | List of (span, probability) |
| `generate_title()` | Generates paper titles from other metadata | List of (title, probability) |

Sources: [cogdl/oag/oagbert_metainfo.py:167-814]()

## Advanced Graph Operations

CogDL includes optimized graph operations that enhance performance for large-scale graph processing, particularly for heterogeneous graphs.

### Multi-Head Sparse Matrix Multiplication

```mermaid
graph TB
    subgraph "Input Components"
        GRAPH["Graph Object"]
        EDGE_ATTN["edge_attention"]
        NODE_FEAT["node_features"]
    end
    
    subgraph "Operation Layers"
        MHSPMM["MultiHeadSpMM"]
        EDGE_SOFT["edge_softmax()"]
        GATCONV["myGATConv"]
    end
    
    subgraph "Optimization Path"
        GPU_CHECK["GPU Available?"]
        OPTIMIZED["Optimized SPMM"]
        FALLBACK["CPU Fallback"]
    end
    
    GRAPH --> EDGE_SOFT
    EDGE_ATTN --> MHSPMM
    NODE_FEAT --> MHSPMM
    EDGE_SOFT --> GATCONV
    
    MHSPMM --> GPU_CHECK
    GPU_CHECK -->|Yes| OPTIMIZED
    GPU_CHECK -->|No| FALLBACK
```

Sources: [examples/simple_hgn/conv.py:44-109](), [cogdl/utils:7]()

### Heterogeneous Graph Attention

The `myGATConv` class demonstrates advanced attention mechanisms for heterogeneous graphs with edge type embeddings.

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `edge_emb` | Edge type embeddings | `nn.Parameter(torch.zeros(num_etypes, edge_feats))` |
| `W_e` | Edge feature transformation | `nn.Parameter(torch.FloatTensor(edge_feats, edge_feats * nhead))` |
| `a_e` | Edge attention parameters | `nn.Parameter(torch.zeros(1, nhead, edge_feats))` |
| `mhspmm` | Multi-head sparse multiplication | `MultiHeadSpMM()` |

Sources: [examples/simple_hgn/conv.py:30-57]()

## Specialized Model Examples

### Simple-HGN Architecture

CogDL includes advanced model implementations like Simple-HGN that demonstrate sophisticated heterogeneous graph processing.

```mermaid
graph TB
    subgraph "SimpleHGN Model"
        INPUT["Input Features"]
        LAYERS["GAT Layers"]
        OUTPUT["Classification Output"]
    end
    
    subgraph "Layer Components"
        CONV1["myGATConv Layer 1"]
        CONV2["myGATConv Layer 2"]
        CONV3["myGATConv Layer 3"]
    end
    
    subgraph "Graph Processing"
        EDGE2TYPE["edge2type mapping"]
        BUILD_G["build_g_feat()"]
        GRAPH_OBJ["Graph object with edge_type"]
    end
    
    INPUT --> CONV1
    CONV1 --> CONV2
    CONV2 --> CONV3
    CONV3 --> OUTPUT
    
    EDGE2TYPE --> BUILD_G
    BUILD_G --> GRAPH_OBJ
    GRAPH_OBJ --> LAYERS
```

Sources: [examples/simple_hgn/run.py:15-132](), [examples/simple_hgn/conv.py:11-120]()

### Advanced Training Integration

The Simple-HGN example shows integration with CogDL's experiment framework for heterogeneous graph datasets.

```python
# Model instantiation pattern
hgn = SimpleHGN(in_dims=dataset.num_features, num_classes=dataset.num_classes)
experiment(dataset=dataset, model=hgn, dw="heterogeneous_gnn_dw", mw="heterogeneous_gnn_mw", args=args)
```

Sources: [examples/simple_hgn/run.py:148-149]()

## Usage Patterns

### OAG-BERT V2 Entity Encoding

```python
# Load entity-augmented model
tokenizer, model = oagbert("oagbert-v2")

# Encode academic paper with multiple entity types
paper_info = model.encode_paper(
    title=title,
    abstract=abstract,
    venue=venue,
    authors=authors,
    concepts=concepts,
    affiliations=affiliations,
    reduction="max"
)
```

Sources: [examples/oagbert/oagbert_encode_paper.py:3-19](), [tests/tasks/test_encode_paper.py:5-21]()

### Beam Search Entity Generation

```python
# Generate entity spans using beam search
candidates = model.decode_beamsearch(
    title=title,
    abstract=abstract,
    venue=venue,
    authors=authors,
    affiliations=affiliations,
    decode_span_type='FOS',
    decode_span_length=2,
    beam_width=8,
    force_forward=False
)
```

Sources: [cogdl/oag/README.md:67-77](), [tests/test_oag.py:27-30]()

### Paper Similarity Calculation

```python
# Load similarity model
tokenizer, model = oagbert("oagbert-v2-sim")

# Calculate cosine similarity between paper embeddings
sim12 = torch.mm(paper_embed_1, paper_embed_2.transpose(0, 1))
```

Sources: [examples/oagbert/calculate_paper_similarity.py:9-114](), [cogdl/oag/README.md:101-190]()

These advanced features position CogDL as a comprehensive toolkit for both traditional graph neural networks and cutting-edge academic language understanding tasks, providing researchers with sophisticated tools for complex graph and text analysis scenarios.

---

# Page: OAG-BERT Integration

# OAG-BERT Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cogdl/oag/README.md](cogdl/oag/README.md)
- [cogdl/oag/bert_model.py](cogdl/oag/bert_model.py)
- [cogdl/oag/dual_position_bert_model.py](cogdl/oag/dual_position_bert_model.py)
- [cogdl/oag/oagbert.py](cogdl/oag/oagbert.py)
- [cogdl/oag/oagbert_metainfo.py](cogdl/oag/oagbert_metainfo.py)
- [cogdl/oag/utils.py](cogdl/oag/utils.py)
- [examples/oagbert/calculate_paper_similarity.py](examples/oagbert/calculate_paper_similarity.py)
- [examples/oagbert/generate_title.py](examples/oagbert/generate_title.py)
- [examples/oagbert/oagbert_encode_paper.py](examples/oagbert/oagbert_encode_paper.py)
- [examples/oagbert/oagbert_metainfo_zh_similarity.py](examples/oagbert/oagbert_metainfo_zh_similarity.py)
- [tests/tasks/test_encode_paper.py](tests/tasks/test_encode_paper.py)
- [tests/test_oag.py](tests/test_oag.py)

</details>



This document covers CogDL's integration with OAG-BERT (Open Academic Graph BERT), a heterogeneous entity-augmented academic language model. OAG-BERT understands academic texts and heterogeneous entity knowledge from the Open Academic Graph, supporting both vanilla text processing and specialized academic entity handling.

For general model APIs and base classes, see [Model APIs](#8.3). For pipeline-based usage patterns, see [Pipeline System](#2.3).

## Architecture Overview

OAG-BERT integration provides multiple model variants with different capabilities, from basic academic text understanding to advanced entity-aware processing and generation tasks.

**OAG-BERT System Architecture**
```mermaid
graph TB
    subgraph "Entry Points"
        oagbert["oagbert()<br/>Function"]
        URLS["PRETRAINED_MODEL_ARCHIVE_MAP<br/>Model URLs"]
    end
    
    subgraph "Model Classes"
        OAGPretraining["OAGBertPretrainingModel<br/>Basic Version"]
        OAGMetaInfo["OAGMetaInfoBertModel<br/>Entity-Augmented Version"]
        DualPosition["DualPositionBertForPreTrainingPreLN<br/>Base Architecture"]
    end
    
    subgraph "Core Functionality"
        build_inputs["build_inputs()<br/>Metadata to Tensors"]
        encode_paper["encode_paper()<br/>Multi-Entity Encoding"]
        calculate_span_prob["calculate_span_prob()<br/>Probability Calculation"]
        decode_beamsearch["decode_beamsearch()<br/>Generation"]
        generate_title["generate_title()<br/>Title Generation"]
    end
    
    subgraph "Infrastructure"
        download["download_url()<br/>Model Download"]
        tokenizers["BertTokenizer & SentencePiece<br/>Text Processing"]
        bert_core["BERT Core Components<br/>Transformers Architecture"]
    end
    
    oagbert --> URLS
    oagbert --> OAGPretraining
    oagbert --> OAGMetaInfo
    OAGMetaInfo --> DualPosition
    OAGPretraining --> bert_core
    
    OAGMetaInfo --> build_inputs
    OAGMetaInfo --> encode_paper
    OAGMetaInfo --> calculate_span_prob
    OAGMetaInfo --> decode_beamsearch
    OAGMetaInfo --> generate_title
    
    URLS --> download
    build_inputs --> tokenizers
    
    style oagbert fill:#e1f5fe
    style OAGMetaInfo fill:#c8e6c9
    style build_inputs fill:#fff3e0
```

Sources: [cogdl/oag/oagbert.py:12-21](), [cogdl/oag/oagbert.py:80-86](), [cogdl/oag/oagbert_metainfo.py:11-14]()

## Model Versions and Loading

OAG-BERT provides multiple pretrained model variants accessible through the `oagbert()` function, each optimized for different academic tasks.

| Model Version | Purpose | Key Features |
|---------------|---------|--------------|
| `oagbert-v1` | Basic academic text understanding | SciBERT-like architecture |
| `oagbert-v2` | Entity-augmented processing | Multi-entity support, dual positioning |
| `oagbert-v2-lm` | Text generation | Title generation capabilities |
| `oagbert-v2-sim` | Similarity calculation | Fine-tuned for paper similarity |
| `oagbert-v2-zh` | Chinese language support | Chinese academic corpus |
| `oagbert-v2-zh-sim` | Chinese similarity | Chinese paper similarity |

**Model Loading Process**
```mermaid
graph LR
    subgraph "Model Loading Pipeline"
        request["oagbert(model_name)"]
        check_local["Check Local Cache<br/>saved/{model_name}"]
        download_model["download_url()<br/>From Archive Map"]
        extract["untar()<br/>Extract Archive"]
        load_config["Load bert_config.json<br/>BertConfig.from_dict()"]
        load_tokenizer["Load Tokenizer<br/>BertTokenizer/SentencePiece"]
        create_model["Create Model Instance<br/>Based on Version"]
        load_weights["load_state_dict()<br/>pytorch_model.bin"]
    end
    
    request --> check_local
    check_local -->|"Not Found"| download_model
    check_local -->|"Found"| load_config
    download_model --> extract
    extract --> load_config
    load_config --> load_tokenizer
    load_tokenizer --> create_model
    create_model --> load_weights
    
    create_model -->|"version==2"| OAGMetaInfoBertModel
    create_model -->|"version!=2"| OAGBertPretrainingModel
```

Sources: [cogdl/oag/oagbert.py:44-77](), [cogdl/oag/oagbert.py:12-21]()

## Core Components

The OAG-BERT integration consists of several specialized classes that handle different aspects of academic text processing and entity understanding.

**Class Hierarchy and Relationships**
```mermaid
graph TB
    subgraph "Base Architecture"
        BertPreTrainedModel["BertPreTrainedModel<br/>Base Class"]
        DualPositionBert["DualPositionBertForPreTrainingPreLN<br/>Dual Position Support"]
        DualPositionBertModel["DualPositionBertModel<br/>Core Architecture"]
    end
    
    subgraph "OAG-BERT Models"
        OAGBertPretraining["OAGBertPretrainingModel<br/>Basic Version"]
        OAGMetaInfo["OAGMetaInfoBertModel<br/>Entity-Augmented Version"]
    end
    
    subgraph "Key Methods"
        _convert_text_to_token_ids["_convert_text_to_token_ids()<br/>Text Tokenization"]
        build_inputs_method["build_inputs()<br/>Input Construction"]
        encode_paper_method["encode_paper()<br/>Paper Encoding"]
        calculate_span_prob_method["calculate_span_prob()<br/>Span Probability"]
        decode_beamsearch_method["decode_beamsearch()<br/>Beam Search"]
        generate_title_method["generate_title()<br/>Title Generation"]
    end
    
    subgraph "Supporting Components"
        BertTokenizer_comp["BertTokenizer<br/>English Tokenization"]
        SentencePiece_comp["SentencePiece<br/>Chinese Tokenization"]
        OAG_TOKEN_TYPES["OAG_TOKEN_TYPE_NAMES<br/>Entity Types"]
    end
    
    BertPreTrainedModel --> DualPositionBert
    BertPreTrainedModel --> OAGBertPretraining
    DualPositionBert --> DualPositionBertModel
    DualPositionBert --> OAGMetaInfo
    
    OAGMetaInfo --> _convert_text_to_token_ids
    OAGMetaInfo --> build_inputs_method
    OAGMetaInfo --> encode_paper_method
    OAGMetaInfo --> calculate_span_prob_method
    OAGMetaInfo --> decode_beamsearch_method
    OAGMetaInfo --> generate_title_method
    
    _convert_text_to_token_ids --> BertTokenizer_comp
    _convert_text_to_token_ids --> SentencePiece_comp
    build_inputs_method --> OAG_TOKEN_TYPES
    
    style OAGMetaInfo fill:#c8e6c9
    style build_inputs_method fill:#fff3e0
    style encode_paper_method fill:#fff3e0
```

Sources: [cogdl/oag/oagbert_metainfo.py:11-14](), [cogdl/oag/dual_position_bert_model.py:88-99](), [cogdl/oag/utils.py:21]()

### Token Type System

OAG-BERT uses a specialized token type system to distinguish between different academic entities:

```python
OAG_TOKEN_TYPE_NAMES = ["TEXT", "AUTHOR", "VENUE", "AFF", "FOS", "FUND"]
```

- `TEXT` (0): Paper title and abstract content
- `AUTHOR` (1): Author names
- `VENUE` (2): Publication venue
- `AFF` (3): Author affiliations
- `FOS` (4): Fields of study/concepts
- `FUND` (5): Funding information (Chinese version)

Sources: [cogdl/oag/utils.py:21]()

## Paper Encoding Pipeline

The core functionality of OAG-BERT centers around encoding academic papers with their rich metadata into meaningful representations.

**Paper Encoding Flow**
```mermaid
graph TD
    subgraph "Input Processing"
        paper_metadata["Paper Metadata<br/>title, abstract, authors, venue, etc."]
        build_inputs_call["build_inputs()<br/>cogdl/oag/oagbert_metainfo.py:167"]
        tokenization["Text Tokenization<br/>_convert_text_to_token_ids()"]
        span_construction["Span Construction<br/>add_span() helper"]
    end
    
    subgraph "Tensor Construction"
        input_ids_tensor["input_ids<br/>Token IDs"]
        token_type_ids_tensor["token_type_ids<br/>Entity Types"]
        position_ids_tensor["position_ids<br/>Span Positions"]
        position_ids_second_tensor["position_ids_second<br/>Token Positions"]
        attention_mask_tensor["input_masks<br/>Attention Masks"]
    end
    
    subgraph "Model Forward Pass"
        bert_forward["DualPositionBertModel.forward()<br/>Core BERT Processing"]
        sequence_output["sequence_output<br/>Token-level Representations"]
        pooled_output["pooled_output<br/>Span-level Representations"]
    end
    
    subgraph "Output Processing"
        entity_splitting["Entity Splitting<br/>Based on position_ids"]
        reduction_strategy["Reduction Strategy<br/>mean/max/first"]
        final_embeddings["Final Entity Embeddings<br/>Per Entity Type"]
    end
    
    paper_metadata --> build_inputs_call
    build_inputs_call --> tokenization
    tokenization --> span_construction
    span_construction --> input_ids_tensor
    span_construction --> token_type_ids_tensor
    span_construction --> position_ids_tensor
    span_construction --> position_ids_second_tensor
    span_construction --> attention_mask_tensor
    
    input_ids_tensor --> bert_forward
    token_type_ids_tensor --> bert_forward
    position_ids_tensor --> bert_forward
    position_ids_second_tensor --> bert_forward
    attention_mask_tensor --> bert_forward
    
    bert_forward --> sequence_output
    bert_forward --> pooled_output
    sequence_output --> entity_splitting
    entity_splitting --> reduction_strategy
    reduction_strategy --> final_embeddings
    
    style build_inputs_call fill:#fff3e0
    style bert_forward fill:#c8e6c9
    style final_embeddings fill:#e1f5fe
```

Sources: [cogdl/oag/oagbert_metainfo.py:167-258](), [cogdl/oag/oagbert_metainfo.py:260-382]()

### Dual Position Encoding

OAG-BERT v2 implements a dual position encoding system to handle heterogeneous academic entities:

- **Primary Position (`position_ids`)**: Identifies which span/entity a token belongs to
- **Secondary Position (`position_ids_second`)**: Standard sequential position within each span

This allows the model to understand both the entity structure and sequential relationships within entities.

Sources: [cogdl/oag/dual_position_bert_model.py:11-37](), [cogdl/oag/dual_position_bert_model.py:49-85]()

## Advanced Features

### Span Probability Calculation

The `calculate_span_prob()` method implements greedy decoding to calculate the probability of generating a specific academic entity given context.

**Span Probability Calculation Process**
```mermaid
graph LR
    subgraph "Probability Calculation Pipeline"
        setup["Setup Masked Input<br/>build_inputs() with masks"]
        greedy_loop["Greedy Decoding Loop<br/>Token by Token"]
        forward_pass["BERT Forward Pass<br/>Get Predictions"]
        log_softmax["Log Softmax<br/>Convert to Probabilities"]
        select_token["Select Token<br/>Greedy or Forced"]
        update_input["Update Input<br/>Fill Mask Position"]
        accumulate["Accumulate Log Probability<br/>Running Total"]
    end
    
    setup --> greedy_loop
    greedy_loop --> forward_pass
    forward_pass --> log_softmax
    log_softmax --> select_token
    select_token --> update_input
    update_input --> accumulate
    accumulate --> greedy_loop
    greedy_loop -->|"All tokens processed"| final_prob["Final Probability<br/>exp(log_prob_sum)"]
```

Sources: [cogdl/oag/oagbert_metainfo.py:384-491]()

### Beam Search Generation

The `decode_beamsearch()` method provides more sophisticated generation using beam search for academic entity prediction.

Key parameters:
- `beam_width`: Number of hypotheses to maintain
- `force_forward`: Whether to decode left-to-right strictly
- `decode_span_type`: Target entity type to generate
- `decode_span_length`: Number of tokens to generate

Sources: [cogdl/oag/oagbert_metainfo.py:493-619]()

### Title Generation

The `generate_title()` method implements specialized beam search for academic paper title generation with n-gram repetition control and length constraints.

Features:
- **N-gram repetition prevention**: Configurable `no_repeat_ngram_size`
- **Length control**: `min_length` and `max_length` parameters
- **Early stopping**: Terminates when sufficient candidates are found
- **Attention masking**: Uses triangular attention for autoregressive generation

Sources: [cogdl/oag/oagbert_metainfo.py:621-814]()

## Integration Examples

### Basic Paper Encoding

```python
from cogdl.oag import oagbert

tokenizer, model = oagbert("oagbert-v2")
paper_info = model.encode_paper(
    title="BERT: Pre-training of Deep Bidirectional Transformers",
    abstract="We introduce a new language representation model...",
    authors=["Jacob Devlin", "Ming-Wei Chang"],
    venue="NAACL",
    concepts=["language model", "natural language processing"],
    reduction="max"
)
```

### Paper Similarity Calculation

```python
tokenizer, model = oagbert("oagbert-v2-sim")
# Build inputs for two papers
inputs1 = model.build_inputs(title=title1, abstract=abstract1, ...)
inputs2 = model.build_inputs(title=title2, abstract=abstract2, ...)
# Get embeddings and calculate similarity
embed1 = model.bert.forward(**inputs1)[1]  # pooled_output
embed2 = model.bert.forward(**inputs2)[1]
similarity = F.cosine_similarity(embed1, embed2)
```

### Entity Generation

```python
model.eval()
candidates = model.decode_beamsearch(
    title="Graph Neural Networks for Node Classification",
    abstract="We propose a novel approach...",
    decode_span_type="FOS",  # Generate field of study
    decode_span_length=2,
    beam_width=8
)
```

Sources: [examples/oagbert/oagbert_encode_paper.py:1-24](), [examples/oagbert/calculate_paper_similarity.py:1-114](), [tests/tasks/test_encode_paper.py:4-29]()

# OAG-BERT Integration

This document covers CogDL's integration with OAG-BERT (Open Academic Graph BERT), a heterogeneous entity-augmented academic language model. OAG-BERT understands academic texts and heterogeneous entity knowledge from the Open Academic Graph, supporting both vanilla text processing and specialized academic entity handling.

For general model APIs and base classes, see [Model APIs](#8.3). For pipeline-based usage patterns, see [Pipeline System](#2.3).

## Architecture Overview

OAG-BERT integration provides multiple model variants with different capabilities, from basic academic text understanding to advanced entity-aware processing and generation tasks.

**OAG-BERT System Architecture**
```mermaid
graph TB
    subgraph "Entry Points"
        oagbert["oagbert()<br/>Function"]
        URLS["PRETRAINED_MODEL_ARCHIVE_MAP<br/>Model URLs"]
    end
    
    subgraph "Model Classes"
        OAGPretraining["OAGBertPretrainingModel<br/>Basic Version"]
        OAGMetaInfo["OAGMetaInfoBertModel<br/>Entity-Augmented Version"]
        DualPosition["DualPositionBertForPreTrainingPreLN<br/>Base Architecture"]
    end
    
    subgraph "Core Functionality"
        build_inputs["build_inputs()<br/>Metadata to Tensors"]
        encode_paper["encode_paper()<br/>Multi-Entity Encoding"]
        calculate_span_prob["calculate_span_prob()<br/>Probability Calculation"]
        decode_beamsearch["decode_beamsearch()<br/>Generation"]
        generate_title["generate_title()<br/>Title Generation"]
    end
    
    subgraph "Infrastructure"
        download["download_url()<br/>Model Download"]
        tokenizers["BertTokenizer & SentencePiece<br/>Text Processing"]
        bert_core["BERT Core Components<br/>Transformers Architecture"]
    end
    
    oagbert --> URLS
    oagbert --> OAGPretraining
    oagbert --> OAGMetaInfo
    OAGMetaInfo --> DualPosition
    OAGPretraining --> bert_core
    
    OAGMetaInfo --> build_inputs
    OAGMetaInfo --> encode_paper
    OAGMetaInfo --> calculate_span_prob
    OAGMetaInfo --> decode_beamsearch
    OAGMetaInfo --> generate_title
    
    URLS --> download
    build_inputs --> tokenizers
    
    style oagbert fill:#e1f5fe
    style OAGMetaInfo fill:#c8e6c9
    style build_inputs fill:#fff3e0
```

Sources: [cogdl/oag/oagbert.py:12-21](), [cogdl/oag/oagbert.py:80-86](), [cogdl/oag/oagbert_metainfo.py:11-14]()

## Model Versions and Loading

OAG-BERT provides multiple pretrained model variants accessible through the `oagbert()` function, each optimized for different academic tasks.

| Model Version | Purpose | Key Features |
|---------------|---------|--------------|
| `oagbert-v1` | Basic academic text understanding | SciBERT-like architecture |
| `oagbert-v2` | Entity-augmented processing | Multi-entity support, dual positioning |
| `oagbert-v2-lm` | Text generation | Title generation capabilities |
| `oagbert-v2-sim` | Similarity calculation | Fine-tuned for paper similarity |
| `oagbert-v2-zh` | Chinese language support | Chinese academic corpus |
| `oagbert-v2-zh-sim` | Chinese similarity | Chinese paper similarity |

**Model Loading Process**
```mermaid
graph LR
    subgraph "Model Loading Pipeline"
        request["oagbert(model_name)"]
        check_local["Check Local Cache<br/>saved/{model_name}"]
        download_model["download_url()<br/>From Archive Map"]
        extract["untar()<br/>Extract Archive"]
        load_config["Load bert_config.json<br/>BertConfig.from_dict()"]
        load_tokenizer["Load Tokenizer<br/>BertTokenizer/SentencePiece"]
        create_model["Create Model Instance<br/>Based on Version"]
        load_weights["load_state_dict()<br/>pytorch_model.bin"]
    end
    
    request --> check_local
    check_local -->|"Not Found"| download_model
    check_local -->|"Found"| load_config
    download_model --> extract
    extract --> load_config
    load_config --> load_tokenizer
    load_tokenizer --> create_model
    create_model --> load_weights
    
    create_model -->|"version==2"| OAGMetaInfoBertModel
    create_model -->|"version!=2"| OAGBertPretrainingModel
```

Sources: [cogdl/oag/oagbert.py:44-77](), [cogdl/oag/oagbert.py:12-21]()

## Core Components

The OAG-BERT integration consists of several specialized classes that handle different aspects of academic text processing and entity understanding.

**Class Hierarchy and Relationships**
```mermaid
graph TB
    subgraph "Base Architecture"
        BertPreTrainedModel["BertPreTrainedModel<br/>Base Class"]
        DualPositionBert["DualPositionBertForPreTrainingPreLN<br/>Dual Position Support"]
        DualPositionBertModel["DualPositionBertModel<br/>Core Architecture"]
    end
    
    subgraph "OAG-BERT Models"
        OAGBertPretraining["OAGBertPretrainingModel<br/>Basic Version"]
        OAGMetaInfo["OAGMetaInfoBertModel<br/>Entity-Augmented Version"]
    end
    
    subgraph "Key Methods"
        _convert_text_to_token_ids["_convert_text_to_token_ids()<br/>Text Tokenization"]
        build_inputs_method["build_inputs()<br/>Input Construction"]
        encode_paper_method["encode_paper()<br/>Paper Encoding"]
        calculate_span_prob_method["calculate_span_prob()<br/>Span Probability"]
        decode_beamsearch_method["decode_beamsearch()<br/>Beam Search"]
        generate_title_method["generate_title()<br/>Title Generation"]
    end
    
    subgraph "Supporting Components"
        BertTokenizer_comp["BertTokenizer<br/>English Tokenization"]
        SentencePiece_comp["SentencePiece<br/>Chinese Tokenization"]
        OAG_TOKEN_TYPES["OAG_TOKEN_TYPE_NAMES<br/>Entity Types"]
    end
    
    BertPreTrainedModel --> DualPositionBert
    BertPreTrainedModel --> OAGBertPretraining
    DualPositionBert --> DualPositionBertModel
    DualPositionBert --> OAGMetaInfo
    
    OAGMetaInfo --> _convert_text_to_token_ids
    OAGMetaInfo --> build_inputs_method
    OAGMetaInfo --> encode_paper_method
    OAGMetaInfo --> calculate_span_prob_method
    OAGMetaInfo --> decode_beamsearch_method
    OAGMetaInfo --> generate_title_method
    
    _convert_text_to_token_ids --> BertTokenizer_comp
    _convert_text_to_token_ids --> SentencePiece_comp
    build_inputs_method --> OAG_TOKEN_TYPES
    
    style OAGMetaInfo fill:#c8e6c9
    style build_inputs_method fill:#fff3e0
    style encode_paper_method fill:#fff3e0
```

Sources: [cogdl/oag/oagbert_metainfo.py:11-14](), [cogdl/oag/dual_position_bert_model.py:88-99](), [cogdl/oag/utils.py:21]()

### Token Type System

OAG-BERT uses a specialized token type system to distinguish between different academic entities:

```python
OAG_TOKEN_TYPE_NAMES = ["TEXT", "AUTHOR", "VENUE", "AFF", "FOS", "FUND"]
```

- `TEXT` (0): Paper title and abstract content
- `AUTHOR` (1): Author names
- `VENUE` (2): Publication venue
- `AFF` (3): Author affiliations
- `FOS` (4): Fields of study/concepts
- `FUND` (5): Funding information (Chinese version)

Sources: [cogdl/oag/utils.py:21]()

## Paper Encoding Pipeline

The core functionality of OAG-BERT centers around encoding academic papers with their rich metadata into meaningful representations.

**Paper Encoding Flow**
```mermaid
graph TD
    subgraph "Input Processing"
        paper_metadata["Paper Metadata<br/>title, abstract, authors, venue, etc."]
        build_inputs_call["build_inputs()<br/>cogdl/oag/oagbert_metainfo.py:167"]
        tokenization["Text Tokenization<br/>_convert_text_to_token_ids()"]
        span_construction["Span Construction<br/>add_span() helper"]
    end
    
    subgraph "Tensor Construction"
        input_ids_tensor["input_ids<br/>Token IDs"]
        token_type_ids_tensor["token_type_ids<br/>Entity Types"]
        position_ids_tensor["position_ids<br/>Span Positions"]
        position_ids_second_tensor["position_ids_second<br/>Token Positions"]
        attention_mask_tensor["input_masks<br/>Attention Masks"]
    end
    
    subgraph "Model Forward Pass"
        bert_forward["DualPositionBertModel.forward()<br/>Core BERT Processing"]
        sequence_output["sequence_output<br/>Token-level Representations"]
        pooled_output["pooled_output<br/>Span-level Representations"]
    end
    
    subgraph "Output Processing"
        entity_splitting["Entity Splitting<br/>Based on position_ids"]
        reduction_strategy["Reduction Strategy<br/>mean/max/first"]
        final_embeddings["Final Entity Embeddings<br/>Per Entity Type"]
    end
    
    paper_metadata --> build_inputs_call
    build_inputs_call --> tokenization
    tokenization --> span_construction
    span_construction --> input_ids_tensor
    span_construction --> token_type_ids_tensor
    span_construction --> position_ids_tensor
    span_construction --> position_ids_second_tensor
    span_construction --> attention_mask_tensor
    
    input_ids_tensor --> bert_forward
    token_type_ids_tensor --> bert_forward
    position_ids_tensor --> bert_forward
    position_ids_second_tensor --> bert_forward
    attention_mask_tensor --> bert_forward
    
    bert_forward --> sequence_output
    bert_forward --> pooled_output
    sequence_output --> entity_splitting
    entity_splitting --> reduction_strategy
    reduction_strategy --> final_embeddings
    
    style build_inputs_call fill:#fff3e0
    style bert_forward fill:#c8e6c9
    style final_embeddings fill:#e1f5fe
```

Sources: [cogdl/oag/oagbert_metainfo.py:167-258](), [cogdl/oag/oagbert_metainfo.py:260-382]()

### Dual Position Encoding

OAG-BERT v2 implements a dual position encoding system to handle heterogeneous academic entities:

- **Primary Position (`position_ids`)**: Identifies which span/entity a token belongs to
- **Secondary Position (`position_ids_second`)**: Standard sequential position within each span

This allows the model to understand both the entity structure and sequential relationships within entities.

Sources: [cogdl/oag/dual_position_bert_model.py:11-37](), [cogdl/oag/dual_position_bert_model.py:49-85]()

## Advanced Features

### Span Probability Calculation

The `calculate_span_prob()` method implements greedy decoding to calculate the probability of generating a specific academic entity given context.

**Span Probability Calculation Process**
```mermaid
graph LR
    subgraph "Probability Calculation Pipeline"
        setup["Setup Masked Input<br/>build_inputs() with masks"]
        greedy_loop["Greedy Decoding Loop<br/>Token by Token"]
        forward_pass["BERT Forward Pass<br/>Get Predictions"]
        log_softmax["Log Softmax<br/>Convert to Probabilities"]
        select_token["Select Token<br/>Greedy or Forced"]
        update_input["Update Input<br/>Fill Mask Position"]
        accumulate["Accumulate Log Probability<br/>Running Total"]
    end
    
    setup --> greedy_loop
    greedy_loop --> forward_pass
    forward_pass --> log_softmax
    log_softmax --> select_token
    select_token --> update_input
    update_input --> accumulate
    accumulate --> greedy_loop
    greedy_loop -->|"All tokens processed"| final_prob["Final Probability<br/>exp(log_prob_sum)"]
```

Sources: [cogdl/oag/oagbert_metainfo.py:384-491]()

### Beam Search Generation

The `decode_beamsearch()` method provides more sophisticated generation using beam search for academic entity prediction.

Key parameters:
- `beam_width`: Number of hypotheses to maintain
- `force_forward`: Whether to decode left-to-right strictly
- `decode_span_type`: Target entity type to generate
- `decode_span_length`: Number of tokens to generate

Sources: [cogdl/oag/oagbert_metainfo.py:493-619]()

### Title Generation

The `generate_title()` method implements specialized beam search for academic paper title generation with n-gram repetition control and length constraints.

Features:
- **N-gram repetition prevention**: Configurable `no_repeat_ngram_size`
- **Length control**: `min_length` and `max_length` parameters
- **Early stopping**: Terminates when sufficient candidates are found
- **Attention masking**: Uses triangular attention for autoregressive generation

Sources: [cogdl/oag/oagbert_metainfo.py:621-814]()

## Integration Examples

### Basic Paper Encoding

```python
from cogdl.oag import oagbert

tokenizer, model = oagbert("oagbert-v2")
paper_info = model.encode_paper(
    title="BERT: Pre-training of Deep Bidirectional Transformers",
    abstract="We introduce a new language representation model...",
    authors=["Jacob Devlin", "Ming-Wei Chang"],
    venue="NAACL",
    concepts=["language model", "natural language processing"],
    reduction="max"
)
```

### Paper Similarity Calculation

```python
tokenizer, model = oagbert("oagbert-v2-sim")
# Build inputs for two papers
inputs1 = model.build_inputs(title=title1, abstract=abstract1, ...)
inputs2 = model.build_inputs(title=title2, abstract=abstract2, ...)
# Get embeddings and calculate similarity
embed1 = model.bert.forward(**inputs1)[1]  # pooled_output
embed2 = model.bert.forward(**inputs2)[1]
similarity = F.cosine_similarity(embed1, embed2)
```

### Entity Generation

```python
model.eval()
candidates = model.decode_beamsearch(
    title="Graph Neural Networks for Node Classification",
    abstract="We propose a novel approach...",
    decode_span_type="FOS",  # Generate field of study
    decode_span_length=2,
    beam_width=8
)
```

Sources: [examples/oagbert/oagbert_encode_paper.py:1-24](), [examples/oagbert/calculate_paper_similarity.py:1-114](), [tests/tasks/test_encode_paper.py:4-29]()

---

# Page: Examples and Use Cases

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cogdl/datasets/README.md](cogdl/datasets/README.md)
- [cogdl/models/README.md](cogdl/models/README.md)
- [examples/simple_hgn/README.md](examples/simple_hgn/README.md)
- [examples/simple_hgn/conv.py](examples/simple_hgn/conv.py)
- [examples/simple_hgn/run.py](examples/simple_hgn/run.py)

</details>



This page demonstrates practical applications of CogDL across different graph learning tasks and domains. It provides complete working examples, common usage patterns, and advanced implementation techniques to help users leverage CogDL's capabilities effectively.

For basic installation and setup instructions, see [Installation and Setup](#1.1). For comprehensive API documentation, see [API Reference](#8). For details on specific model architectures, see [Models](#4).

## Complete Working Examples

### Simple-HGN for Heterogeneous Node Classification

The Simple-HGN example demonstrates how to implement a custom heterogeneous graph neural network model and integrate it with CogDL's experiment framework.

```mermaid
graph TD
    subgraph "Custom Model Implementation"
        CONV["myGATConv<br/>Custom GAT Layer"]
        MODEL["SimpleHGN<br/>extends BaseModel"]
        FORWARD["forward() method<br/>Multi-layer processing"]
    end
    
    subgraph "CogDL Integration"
        EXP["experiment() API<br/>Main entry point"]
        DATASET["GTN Datasets<br/>ACM, DBLP, IMDB"]
        WRAPPERS["heterogeneous_gnn_mw<br/>heterogeneous_gnn_dw"]
    end
    
    subgraph "Execution Flow"
        TRAIN["Training Loop"]
        EVAL["Evaluation"]
        RESULTS["Results Output"]
    end
    
    CONV --> MODEL
    MODEL --> FORWARD
    MODEL --> EXP
    DATASET --> EXP
    WRAPPERS --> EXP
    EXP --> TRAIN
    TRAIN --> EVAL
    EVAL --> RESULTS
```

The implementation consists of three main components:

1. **Custom GAT Convolution Layer** [`examples/simple_hgn/conv.py:11-119`](): Implements `myGATConv` class with multi-head attention mechanism, edge type embeddings, and optimized sparse matrix multiplication via `MultiHeadSpMM`.

2. **Heterogeneous GNN Model** [`examples/simple_hgn/run.py:15-132`](): The `SimpleHGN` class extends `BaseModel` and stacks multiple GAT layers with residual connections and attention propagation.

3. **Experiment Setup** [`examples/simple_hgn/run.py:134-149`](): Demonstrates how to configure datasets, instantiate custom models, and launch experiments using the `experiment()` API.

**Key Features Demonstrated:**
- Custom layer implementation with attention mechanisms
- Multi-head sparse matrix multiplication optimization
- Heterogeneous graph processing with edge types
- Integration with CogDL's model and data wrapper system

**Sources:** [`examples/simple_hgn/run.py`](), [`examples/simple_hgn/conv.py`](), [`examples/simple_hgn/README.md`]()

### Standard Model Training Workflows

CogDL supports streamlined training for built-in models across various tasks:

```mermaid
graph LR
    subgraph "Node Classification"
        NC_DATA["Cora, Citeseer, PubMed<br/>Planetoid datasets"]
        NC_MODELS["GCN, GAT, GraphSAGE<br/>Built-in GNN models"]
        NC_TASK["Semi-supervised<br/>Node Classification"]
    end
    
    subgraph "Graph Classification"  
        GC_DATA["MUTAG, PROTEINS, IMDB-B<br/>TU datasets"]
        GC_MODELS["GIN, DiffPool, SortPool<br/>Graph-level models"]
        GC_TASK["Supervised<br/>Graph Classification"]
    end
    
    subgraph "Network Embedding"
        NE_DATA["PPI, BlogCatalog<br/>Network datasets"]
        NE_MODELS["DeepWalk, Node2vec<br/>Embedding models"]
        NE_TASK["Unsupervised<br/>Representation Learning"]
    end
    
    NC_DATA --> NC_MODELS
    NC_MODELS --> NC_TASK
    GC_DATA --> GC_MODELS  
    GC_MODELS --> GC_TASK
    NE_DATA --> NE_MODELS
    NE_MODELS --> NE_TASK
```

**Sources:** [`cogdl/models/README.md:4-16`](), [`cogdl/datasets/README.md:4-11`]()

## Use Cases by Task Type

### Node Classification Tasks

CogDL supports both transductive and inductive node classification across various scales:

| Task Type | Datasets | Models | Key Characteristics |
|-----------|----------|--------|-------------------|
| **Transductive** | Cora, Citeseer, PubMed | GCN, GAT, GraphSAGE | Fixed graph structure, semi-supervised |
| **Inductive** | PPI, Reddit, Flickr | GraphSAINT, FastGCN | Dynamic graphs, scalable sampling |
| **Large-scale** | Amazon-SAINT, Yelp | Sampling-based GNNs | Million+ nodes, memory efficient |

**Example Dataset Statistics:**
- **Cora**: 2,708 nodes, 5,429 edges, 7 classes [`cogdl/datasets/README.md:31-38`]()
- **Reddit**: 232,965 nodes, 11M+ edges, 41 classes [`cogdl/datasets/README.md:145-152`]()
- **Amazon-SAINT**: 1.6M nodes, 132M edges, 107 classes [`cogdl/datasets/README.md:175-182`]()

**Sources:** [`cogdl/datasets/README.md:12-184`]()

### Heterogeneous Graph Processing

CogDL provides specialized support for heterogeneous graphs with multiple node and edge types:

```mermaid
graph TD
    subgraph "Heterogeneous Datasets"
        ACM["ACM Dataset<br/>8,994 nodes, 4 edge types"]  
        DBLP["DBLP Dataset<br/>18,405 nodes, 4 edge types"]
        IMDB["IMDB Dataset<br/>12,772 nodes, 4 edge types"]
    end
    
    subgraph "Heterogeneous Models"
        GTN["GTN<br/>Graph Transformer Networks"]
        HAN["HAN<br/>Heterogeneous Attention Networks"] 
        META["Metapath2vec<br/>Meta-path based embedding"]
    end
    
    subgraph "Applications"
        AUTHOR["Author Classification"]
        MOVIE["Movie Classification"] 
        VENUE["Venue Prediction"]
    end
    
    ACM --> GTN
    DBLP --> HAN
    IMDB --> META
    GTN --> AUTHOR
    HAN --> AUTHOR
    META --> MOVIE
```

**Sources:** [`cogdl/datasets/README.md:250-331`](), [`cogdl/models/README.md:10`]()

### Link Prediction and Knowledge Graphs

CogDL supports various link prediction scenarios:

| Task | Datasets | Models | Evaluation |
|------|----------|--------|------------|
| **Standard Link Prediction** | PPI, Wikipedia, BlogCatalog | Node2vec, LINE, ProNE | AUC, Precision@k |
| **Multiplex Networks** | Amazon, YouTube, Twitter | GATNE | Multi-relation prediction |
| **Knowledge Graph Completion** | FB15k, WN18, FB15k-237 | CompGCN, RGCN | MRR, Hits@k |

**Knowledge Graph Statistics:**
- **FB15k**: 14,951 entities, 592,213 triples, 1,345 relations [`cogdl/datasets/README.md:357-363`]()
- **WN18RR**: 86,835 entities, 93,003 triples, 11 relations [`cogdl/datasets/README.md:384-391`]()

**Sources:** [`cogdl/datasets/README.md:334-392`](), [`cogdl/models/README.md:12`]()

### Graph Classification Applications

CogDL provides comprehensive support for graph-level prediction tasks:

```mermaid
graph LR
    subgraph "Molecular Property Prediction"
        MOL_DATA["MUTAG, BBBP, BACE<br/>Chemical compounds"]
        MOL_MODEL["GIN, Graph U-Net<br/>Molecular GNNs"]
        MOL_TASK["Toxicity, Solubility<br/>Drug discovery"]
    end
    
    subgraph "Social Network Analysis"
        SOC_DATA["IMDB-B, REDDIT-BINARY<br/>Social graphs"] 
        SOC_MODEL["DiffPool, SortPool<br/>Hierarchical pooling"]
        SOC_TASK["Community detection<br/>Graph classification"]
    end
    
    subgraph "Bioinformatics"
        BIO_DATA["PROTEINS, NCI1<br/>Protein structures"]
        BIO_MODEL["PATCHY-SAN, DGCNN<br/>Structured approaches"]
        BIO_TASK["Function prediction<br/>Drug screening"]
    end
    
    MOL_DATA --> MOL_MODEL
    MOL_MODEL --> MOL_TASK
    SOC_DATA --> SOC_MODEL
    SOC_MODEL --> SOC_TASK  
    BIO_DATA --> BIO_MODEL
    BIO_MODEL --> BIO_TASK
```

**Sources:** [`cogdl/datasets/README.md:395-498`](), [`cogdl/models/README.md:14-16`]()

## Advanced Implementation Patterns

### Custom Model Development

The Simple-HGN example demonstrates key patterns for custom model implementation:

```mermaid
graph TD
    subgraph "Model Architecture"
        BASE["BaseModel<br/>Abstract base class"]
        INIT["__init__()<br/>Layer initialization"]  
        FORWARD["forward()<br/>Message passing"]
        LOSS["loss computation<br/>CrossEntropyLoss"]
    end
    
    subgraph "Layer Components"
        CONV["Custom Convolution<br/>myGATConv"]
        ATTN["Attention Mechanism<br/>Multi-head attention"]
        SPMM["Sparse Operations<br/>MultiHeadSpMM"]
        NORM["Normalization<br/>L2 normalize"]
    end
    
    subgraph "Integration Points"
        REG["Model Registration<br/>SUPPORTED_MODELS"]
        WRAP["Model Wrapper<br/>heterogeneous_gnn_mw"]
        EXP["Experiment API<br/>experiment()"]
    end
    
    BASE --> INIT
    INIT --> FORWARD
    FORWARD --> LOSS
    CONV --> ATTN
    ATTN --> SPMM
    SPMM --> NORM
    FORWARD --> CONV
    BASE --> REG
    REG --> WRAP
    WRAP --> EXP
```

**Key Implementation Patterns:**
1. **Layer Design** [`examples/simple_hgn/conv.py:30-56`](): Initialize parameters, implement attention mechanisms, handle multi-head processing
2. **Model Architecture** [`examples/simple_hgn/run.py:32-89`](): Stack layers, manage residual connections, configure output projections  
3. **Graph Processing** [`examples/simple_hgn/run.py:91-114`](): Build graph features, handle edge types, manage device placement

**Sources:** [`examples/simple_hgn/conv.py`](), [`examples/simple_hgn/run.py`]()

### Performance Optimization Examples

CogDL includes several performance-critical components demonstrated in the examples:

| Optimization | Implementation | Use Case |
|-------------|----------------|----------|
| **Sparse Matrix Multiplication** | `MultiHeadSpMM` | Multi-head attention in GAT variants |
| **Edge Softmax** | `edge_softmax()` | Attention weight normalization |
| **Memory Efficient Sampling** | Various samplers | Large graph processing |
| **CUDA Kernels** | Optimized operators | GPU acceleration |

**Example Usage** [`examples/simple_hgn/conv.py:44,84,109`]():
- `MultiHeadSpMM()` for efficient multi-head sparse operations
- `edge_softmax()` for attention weight computation  
- Custom forward passes with optimized kernels

**Sources:** [`examples/simple_hgn/conv.py:7-8,44,84,109`]()

## Supported Model and Dataset Matrix

The following table shows the comprehensive coverage of CogDL across different domains:

| Domain | Representative Models | Key Datasets | Primary Tasks |
|--------|----------------------|--------------|---------------|
| **Classical Methods** | DeepWalk, Node2vec, LINE | PPI, BlogCatalog, Wikipedia | Network embedding |
| **Graph Neural Networks** | GCN, GAT, GraphSAGE | Cora, Citeseer, Reddit | Node classification |
| **Graph Classification** | GIN, DiffPool, InfoGraph | MUTAG, PROTEINS, IMDB-B | Molecular property prediction |
| **Heterogeneous Graphs** | GTN, HAN, Simple-HGN | ACM, DBLP, IMDB | Multi-type node classification |
| **Knowledge Graphs** | CompGCN, RGCN | FB15k, WN18RR | Link prediction |
| **Self-Supervised** | DGI, GRACE, GraphMAE | Various | Representation learning |

**Sources:** [`cogdl/models/README.md:4-16`](), [`cogdl/datasets/README.md:4-11`]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [cogdl/__init__.py](cogdl/__init__.py)
- [cogdl/data/dataset.py](cogdl/data/dataset.py)
- [cogdl/datasets/__init__.py](cogdl/datasets/__init__.py)
- [cogdl/experiments.py](cogdl/experiments.py)
- [cogdl/models/__init__.py](cogdl/models/__init__.py)
- [cogdl/options.py](cogdl/options.py)
- [cogdl/trainer/trainer.py](cogdl/trainer/trainer.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/install.rst](docs/source/install.rst)

</details>



This document provides comprehensive documentation for all public interfaces and functions available in CogDL. It covers the primary entry points for experiments, dataset and model construction APIs, and core utilities that developers use to build graph deep learning applications.

For information about implementing custom datasets, see [Custom Datasets](#3.2). For details about creating custom models, see [Custom Models](#4.7). For training paradigms and task configuration, see [Training and Tasks](#5).

## API Architecture Overview

The following diagram illustrates the main API layers and their relationships in CogDL:

```mermaid
graph TB
    subgraph "Public_APIs" ["Public API Layer"]
        EXP["experiment()"]
        PIPE["pipeline()"]
        TRAIN["train()"]
    end
    
    subgraph "Factory_APIs" ["Factory API Layer"]
        BUILD_DS["build_dataset()"]
        BUILD_MODEL["build_model()"]
        GET_ARGS["get_default_args()"]
        FETCH_MW["fetch_model_wrapper()"]
        FETCH_DW["fetch_data_wrapper()"]
    end
    
    subgraph "Core_Classes" ["Core Class APIs"]
        DATASET["Dataset"]
        GRAPH["Graph"]
        BASE_MODEL["BaseModel"]
        TRAINER["Trainer"]
        MODEL_WRAPPER["ModelWrapper"]
        DATA_WRAPPER["DataWrapper"]
    end
    
    subgraph "Registry_APIs" ["Registry APIs"]
        SUPP_DS["SUPPORTED_DATASETS"]
        SUPP_MODELS["SUPPORTED_MODELS"]
        SUPP_MW["SUPPORTED_MW"]
        SUPP_DW["SUPPORTED_DW"]
    end
    
    EXP --> TRAIN
    EXP --> GET_ARGS
    PIPE --> BUILD_DS
    PIPE --> BUILD_MODEL
    
    TRAIN --> BUILD_DS
    TRAIN --> BUILD_MODEL
    TRAIN --> FETCH_MW
    TRAIN --> FETCH_DW
    TRAIN --> TRAINER
    
    BUILD_DS --> SUPP_DS
    BUILD_MODEL --> SUPP_MODELS
    FETCH_MW --> SUPP_MW
    FETCH_DW --> SUPP_DW
    
    BUILD_DS --> DATASET
    BUILD_MODEL --> BASE_MODEL
    FETCH_MW --> MODEL_WRAPPER
    FETCH_DW --> DATA_WRAPPER
    
    DATASET --> GRAPH
    TRAINER --> MODEL_WRAPPER
    TRAINER --> DATA_WRAPPER
```

**Sources:** [cogdl/__init__.py:1-5](), [cogdl/experiments.py:92-231](), [cogdl/datasets/__init__.py:41-94](), [cogdl/models/__init__.py:33-44]()

## Core APIs

### experiment()

The `experiment()` function is the primary entry point for running experiments in CogDL. It provides a high-level interface for training and evaluating models on datasets with automatic hyperparameter handling.

**Function Signature:**
```python
def experiment(dataset, model=None, **kwargs)
```

**Parameters:**
- `dataset`: Dataset name(s) or Dataset object(s) to use
- `model`: Model name(s) or model object(s) to train (defaults to "autognn")
- `**kwargs`: Additional arguments passed to the training configuration

**Basic Usage Examples:**
```python
from cogdl import experiment

# Basic experiment
experiment(dataset="cora", model="gcn")

# Multiple models and seeds
experiment(dataset="cora", model=["gcn", "gat"], seed=[1, 2])

# Custom hyperparameters
experiment(dataset="cora", model="gcn", hidden_size=32, epochs=200)
```

**AutoML Usage:**
```python
def search_space(trial):
    return {
        "lr": trial.suggest_categorical("lr", [1e-3, 5e-3, 1e-2]),
        "hidden_size": trial.suggest_categorical("hidden_size", [32, 64, 128]),
        "dropout": trial.suggest_uniform("dropout", 0.5, 0.8),
    }

experiment(dataset="cora", model="gcn", search_space=search_space)
```

**Sources:** [cogdl/experiments.py:335-371](), [cogdl/__init__.py:3]()

### train()

The `train()` function provides direct access to the training loop with full control over configuration parameters.

**Function Signature:**
```python
def train(args)
```

**Parameters:**
- `args`: Configuration object containing all training parameters

**Key Configuration Fields:**
- `dataset`: Dataset specification
- `model`: Model specification  
- `mw`: Model wrapper type
- `dw`: Data wrapper type
- `epochs`: Number of training epochs
- `lr`: Learning rate
- `seed`: Random seed

**Sources:** [cogdl/experiments.py:92-231]()

### get_default_args()

Creates default configuration arguments for experiments with automatic wrapper selection.

**Function Signature:**
```python
def get_default_args(dataset, model, **kwargs)
```

**Parameters:**
- `dataset`: Dataset name(s)
- `model`: Model name(s)
- `**kwargs`: Additional configuration overrides

**Returns:**
- Configured arguments object with default settings

**Sources:** [cogdl/options.py:121-139]()

## Factory System APIs

The following diagram shows how CogDL's factory system dynamically loads components:

```mermaid
graph LR
    subgraph "String_Identifiers" ["String Identifiers"]
        DS_NAME["dataset='cora'"]
        MODEL_NAME["model='gcn'"]
        MW_NAME["mw='node_classification_mw'"]
        DW_NAME["dw='node_classification_dw'"]
    end
    
    subgraph "Registry_Lookups" ["Registry Lookups"]
        DS_REG["SUPPORTED_DATASETS['cora']"]
        MODEL_REG["SUPPORTED_MODELS['gcn']"]
        MW_REG["SUPPORTED_MW"]
        DW_REG["SUPPORTED_DW"]
    end
    
    subgraph "Module_Paths" ["Module Paths"]
        DS_PATH["cogdl.datasets.planetoid_data.CoraDataset"]
        MODEL_PATH["cogdl.models.nn.gcn.GCN"]
        MW_PATH["cogdl.wrappers.model_wrapper.classification"]
        DW_PATH["cogdl.wrappers.data_wrapper.node_classification"]
    end
    
    subgraph "Factory_Functions" ["Factory Functions"]
        BUILD_DS_FUNC["build_dataset_from_name()"]
        BUILD_MODEL_FUNC["build_model()"]
        FETCH_MW_FUNC["fetch_model_wrapper()"]
        FETCH_DW_FUNC["fetch_data_wrapper()"]
    end
    
    subgraph "Instantiated_Objects" ["Instantiated Objects"]
        DS_OBJ["CoraDataset()"]
        MODEL_OBJ["GCN()"]
        MW_OBJ["NodeClassificationModelWrapper()"]
        DW_OBJ["NodeClassificationDataWrapper()"]
    end
    
    DS_NAME --> DS_REG
    MODEL_NAME --> MODEL_REG
    MW_NAME --> MW_REG
    DW_NAME --> DW_REG
    
    DS_REG --> DS_PATH
    MODEL_REG --> MODEL_PATH
    MW_REG --> MW_PATH
    DW_REG --> DW_PATH
    
    DS_PATH --> BUILD_DS_FUNC
    MODEL_PATH --> BUILD_MODEL_FUNC
    MW_PATH --> FETCH_MW_FUNC
    DW_PATH --> FETCH_DW_FUNC
    
    BUILD_DS_FUNC --> DS_OBJ
    BUILD_MODEL_FUNC --> MODEL_OBJ
    FETCH_MW_FUNC --> MW_OBJ
    FETCH_DW_FUNC --> DW_OBJ
```

**Sources:** [cogdl/datasets/__init__.py:41-61](), [cogdl/models/__init__.py:33-44](), [cogdl/wrappers/__init__.py]()

### Dataset Factory APIs

#### build_dataset()

Main dataset factory function that handles configuration and instantiation.

**Function Signature:**
```python
def build_dataset(args)
```

**Parameters:**
- `args`: Configuration object with dataset specification

**Key Configuration Fields:**
- `dataset`: Dataset name or path
- `split`: Data split index
- `pretrain`: Whether to use pretraining datasets

**Sources:** [cogdl/datasets/__init__.py:80-94]()

#### build_dataset_from_name()

Creates dataset instances from string identifiers using the registry system.

**Function Signature:**
```python
def build_dataset_from_name(dataset, split=0)
```

**Parameters:**
- `dataset`: Dataset name string
- `split`: Split index for datasets with multiple splits

**Supported Datasets Registry:**
The complete registry of supported datasets is maintained in `SUPPORTED_DATASETS`:

| Category | Examples |
|----------|----------|
| Citation Networks | `cora`, `citeseer`, `pubmed` |
| OGB Datasets | `ogbn-arxiv`, `ogbn-products`, `ogbg-molhiv` |
| Social Networks | `blogcatalog`, `flickr`, `youtube` |
| Heterogeneous | `gtn-acm`, `han-dblp`, `amazon` |
| Knowledge Graphs | `fb15k`, `wn18`, `fb15k237` |

**Sources:** [cogdl/datasets/__init__.py:41-61](), [cogdl/datasets/__init__.py:118-223]()

#### build_dataset_from_path()

Creates dataset instances from file paths for custom data.

**Function Signature:**
```python
def build_dataset_from_path(data_path, dataset=None)
```

**Parameters:**
- `data_path`: Path to dataset files
- `dataset`: Optional dataset type specification

**Sources:** [cogdl/datasets/__init__.py:96-116]()

### Model Factory APIs

#### build_model()

Main model factory function for creating model instances from configuration.

**Function Signature:**
```python
def build_model(args)
```

**Parameters:**
- `args`: Configuration object with model specification and parameters

**Supported Models Registry:**
The `SUPPORTED_MODELS` dictionary maps model names to implementation classes:

| Category | Examples |
|----------|----------|
| Graph Neural Networks | `gcn`, `gat`, `graphsage`, `gin` |
| Graph Embeddings | `deepwalk`, `node2vec`, `netmf` |
| Knowledge Graph | `transe`, `complex`, `rotate` |
| Self-Supervised | `dgi`, `grace`, `mvgrl` |
| Graph Classification | `diffpool`, `infograph`, `sortpool` |

**Sources:** [cogdl/models/__init__.py:33-44](), [cogdl/models/__init__.py:46-121]()

## Data APIs

### Dataset Base Class

The `Dataset` class provides the foundation for all dataset implementations in CogDL.

**Key Properties:**
- `num_features`: Number of node features
- `num_classes`: Number of target classes
- `num_nodes`: Number of nodes in the graph
- `data`: The underlying Graph object

**Key Methods:**
- `get_evaluator()`: Returns appropriate evaluator for the dataset
- `get_loss_fn()`: Returns appropriate loss function
- `download()`: Downloads raw dataset files
- `process()`: Processes raw files into CogDL format

**Sources:** [cogdl/data/dataset.py:24-173]()

### Graph Object

The `Graph` class is CogDL's core data structure for representing graph data.

**Core Attributes:**
- `x`: Node feature matrix
- `edge_index`: Edge connectivity in COO format
- `y`: Node or graph labels
- `edge_attr`: Edge features (optional)
- `train_mask`, `val_mask`, `test_mask`: Boolean masks for data splits

**Key Methods:**
- `to(device)`: Moves graph to specified device
- `num_nodes`: Returns number of nodes
- `num_edges`: Returns number of edges
- `degrees()`: Computes node degrees

**Sources:** [cogdl/data/graph.py](), [cogdl/trainer/trainer.py:32-45]()

### MultiGraphDataset

Extension of `Dataset` for handling collections of graphs (graph classification tasks).

**Key Properties:**
- `data`: List of Graph objects
- `slices`: Indexing information for batched graphs
- `max_graph_size`: Size of largest graph in collection

**Key Methods:**
- `get(idx)`: Retrieves specific graph by index
- `len()`: Returns number of graphs in dataset

**Sources:** [cogdl/data/dataset.py:175-273]()

## Model APIs

### BaseModel Interface

All CogDL models inherit from `BaseModel`, which provides the standard interface for model implementations.

**Key Class Methods:**
- `build_model_from_args(args)`: Factory method for model instantiation
- `add_args(parser)`: Adds model-specific arguments to parser

**Key Instance Methods:**
- `forward(graph)`: Forward pass computation
- `predict(graph)`: Prediction interface
- `loss(output, target)`: Loss computation

**Model Categories:**
- **GNN Models**: Inherit from `BaseModel` and implement graph neural networks
- **Embedding Models**: Generate node or graph embeddings
- **Knowledge Graph Models**: Handle relational data and link prediction

**Sources:** [cogdl/models/base_model.py](), [cogdl/models/__init__.py:3]()

### Model Construction Pattern

The following diagram shows the standard model construction flow:

```mermaid
graph TD
    subgraph "Model_Config" ["Model Configuration"]
        ARGS["args.model = 'gcn'"]
        PARAMS["args.hidden_size = 64"]
        FEATURES["args.num_features = 1433"]
        CLASSES["args.num_classes = 7"]
    end
    
    subgraph "Factory_Process" ["Factory Process"]
        LOOKUP["SUPPORTED_MODELS['gcn']"]
        IMPORT["importlib.import_module()"]
        GETATTR["getattr(module, 'GCN')"]
        BUILD["GCN.build_model_from_args()"]
    end
    
    subgraph "Model_Instance" ["Model Instance"]
        GCN_OBJ["GCN(in_features=1433, hidden_size=64, out_features=7)"]
        LAYERS["[GCNLayer(), GCNLayer()]"]
        PARAMS_OBJ["torch.nn.Parameter objects"]
    end
    
    ARGS --> LOOKUP
    PARAMS --> BUILD
    FEATURES --> BUILD
    CLASSES --> BUILD
    
    LOOKUP --> IMPORT
    IMPORT --> GETATTR
    GETATTR --> BUILD
    
    BUILD --> GCN_OBJ
    GCN_OBJ --> LAYERS
    GCN_OBJ --> PARAMS_OBJ
```

**Sources:** [cogdl/models/__init__.py:33-44](), [cogdl/models/base_model.py]()

## Wrapper APIs

### ModelWrapper System

Model wrappers define training, validation, and testing procedures for different types of models.

**Common Model Wrappers:**
- `NodeClassificationModelWrapper`: For node classification tasks
- `GraphClassificationModelWrapper`: For graph-level classification
- `EmbeddingModelWrapper`: For embedding generation models
- `LinkPredictionModelWrapper`: For link prediction tasks

**Key Methods:**
- `setup_optimizer()`: Configures optimizer and scheduler
- `on_train_step(batch)`: Defines training step logic
- `on_val_step(batch)`: Defines validation step logic
- `on_test_step(batch)`: Defines testing step logic

**Sources:** [cogdl/wrappers/model_wrapper/](), [cogdl/experiments.py:126-127]()

### DataWrapper System

Data wrappers handle data preparation and batching for different training scenarios.

**Common Data Wrappers:**
- `NodeClassificationDataWrapper`: For node-level tasks
- `GraphClassificationDataWrapper`: For graph-level tasks
- `LinkPredictionDataWrapper`: For edge prediction tasks

**Key Methods:**
- `train()`: Sets wrapper to training mode
- `eval()`: Sets wrapper to evaluation mode
- `on_train_wrapper()`: Returns training data loader
- `on_val_wrapper()`: Returns validation data loader
- `on_test_wrapper()`: Returns test data loader

**Sources:** [cogdl/wrappers/data_wrapper/](), [cogdl/experiments.py:127-147]()

## Trainer API

The `Trainer` class orchestrates the complete training and evaluation process.

### Trainer Configuration

**Core Parameters:**
- `epochs`: Maximum training epochs
- `patience`: Early stopping patience
- `devices`: GPU device specifications
- `distributed_training`: Enable distributed training
- `fp16`: Enable mixed precision training

**Logging and Checkpointing:**
- `checkpoint_path`: Model checkpoint save path
- `logger`: Logging backend (wandb, tensorboard)
- `save_emb_path`: Embedding save path

**Performance Options:**
- `cpu_inference`: Run evaluation on CPU
- `actnn`: Enable activation compression
- `clip_grad_norm`: Gradient clipping threshold

**Sources:** [cogdl/trainer/trainer.py:56-155]()

### Training Workflow

```mermaid
graph TD
    subgraph "Initialization" ["Initialization Phase"]
        INIT_MODEL["model_w.to(device)"]
        INIT_DATA["dataset_w.prepare_data()"]
        INIT_OPT["build_optimizer()"]
        INIT_SCHED["setup_lr_scheduler()"]
    end
    
    subgraph "Training_Loop" ["Training Loop"]
        EPOCH_START["epoch += 1"]
        TRAIN_STEP["train_step()"]
        VAL_STEP ["validate()"]
        EARLY_STOP["check_early_stopping()"]
        SAVE_BEST["save_model()"]
    end
    
    subgraph "Evaluation" ["Final Evaluation"]
        LOAD_BEST["load_best_model()"]
        TEST_STEP["test()"]
        COLLECT_RESULTS["collect_results()"]
    end
    
    INIT_MODEL --> INIT_DATA
    INIT_DATA --> INIT_OPT
    INIT_OPT --> INIT_SCHED
    INIT_SCHED --> EPOCH_START
    
    EPOCH_START --> TRAIN_STEP
    TRAIN_STEP --> VAL_STEP
    VAL_STEP --> EARLY_STOP
    EARLY_STOP --> SAVE_BEST
    SAVE_BEST --> EPOCH_START
    
    EARLY_STOP --> LOAD_BEST
    LOAD_BEST --> TEST_STEP
    TEST_STEP --> COLLECT_RESULTS
```

**Sources:** [cogdl/trainer/trainer.py:305-435]()

## Utility APIs

### Configuration and Arguments

**get_default_args()**: Creates default configuration with automatic wrapper selection
**parse_args_and_arch()**: Parses command-line arguments with model/dataset-specific options
**build_args_from_dict()**: Constructs argument objects from dictionaries

**Sources:** [cogdl/options.py:121-186](), [cogdl/utils.py]()

### Registry System

**SUPPORTED_DATASETS**: Maps dataset names to implementation classes
**SUPPORTED_MODELS**: Maps model names to implementation classes  
**SUPPORTED_MW**: Maps wrapper names to model wrapper classes
**SUPPORTED_DW**: Maps wrapper names to data wrapper classes

**Sources:** [cogdl/datasets/__init__.py:118-223](), [cogdl/models/__init__.py:46-121](), [cogdl/wrappers/__init__.py]()

### Evaluation and Metrics

**Evaluators**: Classes for computing task-specific metrics (Accuracy, F1Score, etc.)
**Loss Functions**: Standard loss functions (CrossEntropyLoss, MSELoss, etc.)

**Sources:** [cogdl/utils/evaluator.py](), [cogdl/data/dataset.py:130-134]()

---

# Page: Core APIs

# Core APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [cogdl/__init__.py](cogdl/__init__.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/install.rst](docs/source/install.rst)

</details>



This document covers CogDL's primary user-facing APIs that serve as entry points for running experiments and executing graph learning tasks. These APIs provide the main interface for researchers and developers to interact with CogDL's functionality.

For information about specific model implementations, see [Model APIs](#8.3). For dataset handling and graph data structures, see [Data APIs](#8.2).

## Overview

CogDL provides three main entry points for users:

- **`experiment()`** - The primary API for running machine learning experiments with automatic hyperparameter handling
- **`pipeline()`** - Task-specific interface for common workflows like embedding generation and recommendation
- **Command Line Interface** - Script-based execution for batch processing and automation

## experiment() API

The `experiment()` function is CogDL's primary entry point, designed to simplify the process of running graph learning experiments with minimal configuration.

### Basic Usage

```python
from cogdl import experiment

# Simple experiment
experiment(dataset="cora", model="gcn")

# With custom hyperparameters
experiment(dataset="cora", model="gcn", hidden_size=32, epochs=200)

# Multiple models and seeds
experiment(dataset="cora", model=["gcn", "gat"], seed=[1, 2])
```

### AutoML Integration

The `experiment()` API supports automated hyperparameter optimization using Optuna:

```python
def search_space(trial):
    return {
        "lr": trial.suggest_categorical("lr", [1e-3, 5e-3, 1e-2]),
        "hidden_size": trial.suggest_categorical("hidden_size", [32, 64, 128]),
        "dropout": trial.suggest_uniform("dropout", 0.5, 0.8),
    }

experiment(dataset="cora", model="gcn", seed=[1, 2], search_space=search_space)
```

### API Entry Points Architecture

```mermaid
graph TD
    User["User Code"] --> ExpAPI["experiment()"]
    User --> PipeAPI["pipeline()"]
    User --> CLI["scripts/train.py"]
    
    ExpAPI --> ExpMod["cogdl.experiments"]
    PipeAPI --> PipeMod["cogdl.pipelines"]
    CLI --> TrainScript["train.py"]
    
    ExpMod --> CoreTrain["train()"]
    PipeMod --> TaskSpecific["Task-Specific Logic"]
    TrainScript --> CoreTrain
    
    CoreTrain --> BuildDS["build_dataset()"]
    CoreTrain --> BuildMD["build_model()"]
    CoreTrain --> Trainer["Trainer Classes"]
    
    TaskSpecific --> BuildDS
    TaskSpecific --> BuildMD
```

**Sources:** [cogdl/__init__.py:3-4](), [README.md:89-115]()

## pipeline() API

The `pipeline()` function provides task-specific interfaces for common graph learning workflows, offering pre-configured pipelines for specific use cases.

### Supported Pipelines

The pipeline API supports several task-specific workflows:

- **Embedding Generation** - Generate node embeddings for downstream tasks
- **Recommendation** - Graph-based recommendation systems
- **Node Classification** - Predict node labels
- **Graph Classification** - Predict graph-level properties

### Pipeline Execution Flow

```mermaid
graph LR
    PipeCall["pipeline(task, ...)"] --> TaskRoute["Task Routing"]
    TaskRoute --> EmbPipe["Embedding Pipeline"]
    TaskRoute --> RecPipe["Recommendation Pipeline"]
    TaskRoute --> NodePipe["Node Classification Pipeline"]
    TaskRoute --> GraphPipe["Graph Classification Pipeline"]
    
    EmbPipe --> EmbOutput["Embedding Vectors"]
    RecPipe --> RecOutput["Recommendations"]
    NodePipe --> NodeOutput["Node Predictions"]
    GraphPipe --> GraphOutput["Graph Predictions"]
```

**Sources:** [cogdl/__init__.py:4](), [README.md:41-42]()

## Command Line Interface

CogDL provides a command-line interface through `scripts/train.py` for batch processing and automation scenarios.

### Basic CLI Usage

```bash
# Single model and dataset
python scripts/train.py --dataset cora --model gcn

# Multiple models and datasets
python scripts/train.py --dataset cora citeseer --model gcn gat

# Multiple seeds
python scripts/train.py --dataset cora --model gcn --seed 0 1 2 3 4

# GPU parallelization
python scripts/train.py --dataset cora --model gcn gat --devices 0 1 --seed 0 1 2 3 4
```

### CLI Parameter Mapping

| CLI Parameter | Description | Example Values |
|---------------|-------------|----------------|
| `--dataset` | Dataset name(s) | `cora`, `citeseer`, `pubmed` |
| `--model` | Model name(s) | `gcn`, `gat`, `graphsage` |
| `--seed` | Random seed(s) | `0 1 2 3 4` |
| `--devices` | GPU device(s) | `0 1` |
| `--hidden-size` | Hidden layer size | `64`, `128` |
| `--epochs` | Training epochs | `200`, `500` |

**Sources:** [README.md:117-138](), [README.md:171-183]()

## Core Training Functions

### train() Function

The `train()` function serves as the central orchestrator for the training process, called by both the `experiment()` API and command-line interface.

### Factory Functions

CogDL uses factory functions to dynamically instantiate datasets and models:

- **`build_dataset()`** - Creates dataset instances from string identifiers
- **`build_model()`** - Creates model instances from string identifiers
- **`build_dataset_from_name()`** - Dataset factory with name resolution
- **`build_dataset_from_path()`** - Dataset factory with path resolution

### Core Function Relationships

```mermaid
graph TD
    ExpAPI["experiment()"] --> ConfigMerge["Argument Processing"]
    CLI["train.py"] --> ConfigMerge
    
    ConfigMerge --> TrainFunc["train()"]
    
    TrainFunc --> BuildDS["build_dataset()"]
    TrainFunc --> BuildMD["build_model()"]
    TrainFunc --> CreateWrap["Create Wrappers"]
    
    BuildDS --> DSRegistry["SUPPORTED_DATASETS"]
    BuildMD --> MDRegistry["SUPPORTED_MODELS"]
    
    CreateWrap --> DataWrap["DataWrapper"]
    CreateWrap --> ModelWrap["ModelWrapper"]
    
    DataWrap --> TrainerRun["Trainer.run()"]
    ModelWrap --> TrainerRun
    
    TrainerRun --> Results["Results Collection"]
```

**Sources:** Based on system architecture diagrams provided in context

## Configuration and Arguments

### Default Arguments

CogDL provides a `get_default_args()` function that returns default hyperparameters for different model types. These defaults are merged with user-provided arguments.

### Argument Processing Flow

```mermaid
graph LR
    UserArgs["User Arguments"] --> DefaultArgs["get_default_args()"]
    DefaultArgs --> Merge["Argument Merging"]
    Merge --> Validation["Parameter Validation"]
    Validation --> Config["Final Configuration"]
    
    Config --> DatasetBuild["Dataset Building"]
    Config --> ModelBuild["Model Building"]
    Config --> TrainingLoop["Training Loop"]
```

### Supported Parameters

The core APIs accept various parameters that control experiment behavior:

| Parameter Category | Examples | Description |
|-------------------|----------|-------------|
| **Model Parameters** | `hidden_size`, `num_layers`, `dropout` | Architecture configuration |
| **Training Parameters** | `lr`, `epochs`, `weight_decay` | Optimization settings |
| **Data Parameters** | `dataset`, `train_ratio`, `val_ratio` | Data handling |
| **Execution Parameters** | `seed`, `device`, `fp16` | Runtime configuration |

## Error Handling and Validation

The core APIs include comprehensive error handling:

- **Parameter Validation** - Ensures valid combinations of datasets and models
- **Resource Validation** - Checks GPU availability and memory requirements  
- **Configuration Validation** - Validates hyperparameter ranges and types
- **Runtime Error Handling** - Graceful handling of training failures

**Sources:** [README.md:94-115](), [README.md:119-130](), [cogdl/__init__.py:1-4]()

---

# Page: Data APIs

# Data APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cogdl/datasets/gatne.py](cogdl/datasets/gatne.py)
- [cogdl/datasets/gcc_data.py](cogdl/datasets/gcc_data.py)
- [cogdl/datasets/gtn_data.py](cogdl/datasets/gtn_data.py)
- [cogdl/datasets/han_data.py](cogdl/datasets/han_data.py)
- [cogdl/datasets/kg_data.py](cogdl/datasets/kg_data.py)
- [cogdl/datasets/matlab_matrix.py](cogdl/datasets/matlab_matrix.py)
- [cogdl/datasets/planetoid_data.py](cogdl/datasets/planetoid_data.py)
- [cogdl/datasets/saint_data.py](cogdl/datasets/saint_data.py)
- [cogdl/datasets/tu_data.py](cogdl/datasets/tu_data.py)
- [cogdl/models/nn/pprgo.py](cogdl/models/nn/pprgo.py)
- [cogdl/utils/evaluator.py](cogdl/utils/evaluator.py)
- [tests/datasets/test_saint_data.py](tests/datasets/test_saint_data.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This page documents CogDL's data handling APIs, including dataset classes, graph data structures, data processing functions, and evaluation utilities. These APIs provide a unified interface for working with various graph datasets and formats.

For information about the core experiment framework that uses these data APIs, see [Core APIs](#8.1). For model-specific APIs that consume graph data, see [Model APIs](#8.3).

## Core Data Structures

CogDL's data system is built around two primary data structures: the `Graph` object and the `Dataset` interface. All data operations flow through these foundational components.

```mermaid
graph TB
    subgraph "Core Data Types"
        GRAPH["Graph"]
        DATASET["Dataset"]
        MULTI_GRAPH["MultiGraphDataset"]
    end
    
    subgraph "Graph Properties"
        X["x: node features"]
        EDGE_INDEX["edge_index: edge connections"]
        EDGE_ATTR["edge_attr: edge features"]
        Y["y: node/graph labels"]
        MASKS["train_mask, val_mask, test_mask"]
    end
    
    subgraph "Dataset Properties"
        RAW_FILES["raw_file_names"]
        PROCESSED_FILES["processed_file_names"]
        NUM_CLASSES["num_classes"]
        NUM_NODES["num_nodes"]
    end
    
    GRAPH --> X
    GRAPH --> EDGE_INDEX
    GRAPH --> EDGE_ATTR
    GRAPH --> Y
    GRAPH --> MASKS
    
    DATASET --> RAW_FILES
    DATASET --> PROCESSED_FILES
    DATASET --> NUM_CLASSES
    DATASET --> NUM_NODES
    
    DATASET --> GRAPH
    MULTI_GRAPH --> DATASET
```

**Core Data Structure Relationships**

Sources: [cogdl/datasets/planetoid_data.py:8-9](), [cogdl/datasets/matlab_matrix.py:9](), [cogdl/datasets/saint_data.py:10]()

## Dataset Interface and Lifecycle

All CogDL datasets follow a standardized interface with a consistent lifecycle for data acquisition, processing, and access.

```mermaid
graph LR
    subgraph "Dataset Lifecycle"
        INIT["__init__()"]
        DOWNLOAD["download()"]
        PROCESS["process()"]
        GET["get()"]
        CACHE["Cache .pt files"]
    end
    
    subgraph "Required Properties"
        RAW_NAMES["raw_file_names"]
        PROC_NAMES["processed_file_names"]
    end
    
    subgraph "Optional Properties"
        NUM_CLASSES_PROP["num_classes"]
        NUM_NODES_PROP["num_nodes"]
        EVALUATOR["get_evaluator()"]
        LOSS_FN["get_loss_fn()"]
    end
    
    INIT --> RAW_NAMES
    INIT --> PROC_NAMES
    INIT --> DOWNLOAD
    DOWNLOAD --> PROCESS
    PROCESS --> CACHE
    CACHE --> GET
    
    GET --> NUM_CLASSES_PROP
    GET --> NUM_NODES_PROP
    GET --> EVALUATOR
    GET --> LOSS_FN
```

**Dataset Interface and Processing Pipeline**

The base `Dataset` class defines the core interface that all datasets must implement:

| Method/Property | Purpose | Required |
|-----------------|---------|----------|
| `raw_file_names` | List of raw data files to download | Yes |
| `processed_file_names` | List of processed cache files | Yes |
| `download()` | Download raw data files | Yes |
| `process()` | Convert raw data to Graph objects | Yes |
| `get(idx)` | Retrieve processed data by index | Yes |
| `num_classes` | Number of classification classes | Optional |
| `num_nodes` | Number of nodes in the graph | Optional |
| `get_evaluator()` | Return appropriate evaluator | Optional |
| `get_loss_fn()` | Return appropriate loss function | Optional |

Sources: [cogdl/datasets/planetoid_data.py:109-173](), [cogdl/datasets/matlab_matrix.py:13-70](), [cogdl/datasets/saint_data.py:67-113]()

## Dataset Implementations

CogDL provides numerous dataset implementations covering different graph learning tasks and data formats.

```mermaid
graph TB
    subgraph "Citation Networks"
        PLANETOID["Planetoid"]
        CORA["CoraDataset"]
        CITESEER["CiteSeerDataset"]
        PUBMED["PubMedDataset"]
    end
    
    subgraph "Social Networks"
        MATLAB["MatlabMatrix"]
        BLOGCATALOG["BlogcatalogDataset"]
        FLICKR["FlickrDataset"]
        WIKIPEDIA["WikipediaDataset"]
    end
    
    subgraph "Large Scale"
        SAINT["SAINTDataset"]
        YELP["YelpDataset"]
        AMAZON["AmazonDataset"]
        REDDIT["RedditDataset"]
    end
    
    subgraph "Heterogeneous"
        GTN["GTNDataset"]
        HAN["HANDataset"]
        ACM_GTN["ACM_GTNDataset"]
        DBLP_GTN["DBLP_GTNDataset"]
    end
    
    subgraph "Knowledge Graphs"
        KG["KnowledgeGraphDataset"]
        FB15K["FB15kDatset"]
        WN18RR["WN18RRDataset"]
    end
    
    subgraph "Graph Classification"
        TU["TUDataset"]
        MUTAG["MUTAGDataset"]
        PROTEINS["ProteinsDataset"]
        IMDB_BINARY["ImdbBinaryDataset"]
    end
    
    PLANETOID --> CORA
    PLANETOID --> CITESEER
    PLANETOID --> PUBMED
    
    MATLAB --> BLOGCATALOG
    MATLAB --> FLICKR
    MATLAB --> WIKIPEDIA
    
    SAINT --> YELP
    SAINT --> AMAZON
    SAINT --> REDDIT
    
    GTN --> ACM_GTN
    GTN --> DBLP_GTN
    
    KG --> FB15K
    KG --> WN18RR
    
    TU --> MUTAG
    TU --> PROTEINS
    TU --> IMDB_BINARY
```

**Dataset Implementation Hierarchy**

### Citation Network Datasets

The `Planetoid` class handles citation networks like Cora, CiteSeer, and PubMed with standardized train/validation/test splits:

- **CoraDataset**: Paper classification with 2708 nodes, 7 classes
- **CiteSeerDataset**: Paper classification with 3327 nodes, 6 classes  
- **PubMedDataset**: Paper classification with 19717 nodes, 3 classes

Key functions include `read_planetoid_data()` for parsing the standard format and `edge_index_from_dict()` for converting adjacency dictionaries to edge tensors.

Sources: [cogdl/datasets/planetoid_data.py:55-107](), [cogdl/datasets/planetoid_data.py:184-212]()

### Social Network Datasets

The `MatlabMatrix` class processes .mat format social networks:

- **BlogcatalogDataset**: Social network with multi-label node classification
- **FlickrDataset**: Image sharing network
- **WikipediaDataset**: Word co-occurrence network

Sources: [cogdl/datasets/matlab_matrix.py:13-102]()

### Large-Scale Datasets

The `SAINTDataset` class handles large graphs with sampling-based training:

- **YelpDataset**: Business review network with multi-label classification
- **AmazonDataset**: Product co-purchase network
- **RedditDataset**: Social discussion network

These datasets include separate training and full adjacency matrices for efficient sampling.

Sources: [cogdl/datasets/saint_data.py:67-235]()

## Data Processing Functions

CogDL provides numerous utility functions for processing different data formats into standardized Graph objects.

```mermaid
graph TB
    subgraph "Format Parsers"
        READ_PLANETOID["read_planetoid_data()"]
        READ_SAINT["read_saint_data()"]
        READ_GTN["read_gtn_data()"]
        READ_TU["read_tu_data()"]
        READ_TRIPLET["read_triplet_data()"]
    end
    
    subgraph "Graph Construction"
        EDGE_INDEX_DICT["edge_index_from_dict()"]
        PARSE_INDEX["parse_index_file()"]
        INDEX_TO_MASK["index_to_mask()"]
        COALESCE["coalesce()"]
    end
    
    subgraph "Feature Processing"
        NORMALIZE_FEATURE["normalize_feature()"]
        SCALE_FEATS["scale_feats()"]
        CAT["cat()"]
    end
    
    subgraph "Data Utilities"
        PARSE_TXT_ARRAY["parse_txt_array()"]
        READ_TXT_ARRAY["read_txt_array()"]
        READ_FILE["read_file()"]
        SEGMENT["segment()"]
    end
    
    READ_PLANETOID --> EDGE_INDEX_DICT
    READ_PLANETOID --> PARSE_INDEX
    READ_PLANETOID --> INDEX_TO_MASK
    
    READ_TU --> COALESCE
    READ_TU --> CAT
    READ_TU --> PARSE_TXT_ARRAY
    
    SCALE_FEATS --> NORMALIZE_FEATURE
```

**Data Processing Function Categories**

### Graph Construction Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `edge_index_from_dict()` | Convert adjacency dict to edge tensor | [cogdl/datasets/planetoid_data.py:25-52]() |
| `parse_index_file()` | Parse node index files | [cogdl/datasets/planetoid_data.py:12-16]() |
| `index_to_mask()` | Convert indices to boolean masks | [cogdl/datasets/planetoid_data.py:19-23]() |
| `coalesce()` | Remove duplicate edges and sum weights | [cogdl/datasets/tu_data.py:88-120]() |

### Feature Processing Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `normalize_feature()` | Row-normalize node features | [cogdl/datasets/planetoid_data.py:175-182]() |
| `scale_feats()` | StandardScaler feature normalization | [cogdl/datasets/saint_data.py:115-121]() |
| `cat()` | Concatenate feature tensors | [cogdl/datasets/tu_data.py:42-46]() |

Sources: [cogdl/datasets/planetoid_data.py:25-52](), [cogdl/datasets/tu_data.py:42-120](), [cogdl/datasets/saint_data.py:115-121]()

## Evaluation APIs

CogDL provides a comprehensive evaluation system with pluggable metrics and loss functions.

```mermaid
graph TB
    subgraph "Evaluator Classes"
        BASE_EVAL["BaseEvaluator"]
        ACCURACY["Accuracy"]
        MULTILABEL_F1["MultiLabelMicroF1"]
        MULTICLASS_F1["MultiClassMicroF1"]
        MAE["MAE"]
    end
    
    subgraph "Loss Functions"
        CE_LOSS["CrossEntropyLoss"]
        BCE_LOSS["BCEWithLogitsLoss"]
    end
    
    subgraph "Utility Functions"
        SETUP_EVAL["setup_evaluator()"]
        ACCURACY_FUNC["accuracy()"]
        MULTILABEL_F1_FUNC["multilabel_f1()"]
        MULTICLASS_F1_FUNC["multiclass_f1()"]
    end
    
    subgraph "Core Methods"
        CALL["__call__()"]
        EVALUATE["evaluate()"]
        CLEAR["clear()"]
    end
    
    BASE_EVAL --> ACCURACY
    BASE_EVAL --> MULTILABEL_F1
    BASE_EVAL --> MULTICLASS_F1
    
    SETUP_EVAL --> ACCURACY
    SETUP_EVAL --> MULTILABEL_F1
    SETUP_EVAL --> MULTICLASS_F1
    
    ACCURACY --> CALL
    ACCURACY --> EVALUATE
    ACCURACY --> CLEAR
```

**Evaluation System Architecture**

### Evaluator Classes

All evaluators follow a consistent interface with three core methods:

| Method | Purpose | Usage |
|--------|---------|-------|
| `__call__(y_pred, y_true)` | Compute metric for current batch | Called during training |
| `evaluate()` | Compute final metric across all batches | Called at epoch end |
| `clear()` | Reset accumulated statistics | Called before new epoch |

### Key Evaluator Implementations

- **Accuracy**: Standard classification accuracy for single-label tasks
- **MultiLabelMicroF1**: Micro-averaged F1 score for multi-label tasks  
- **MultiClassMicroF1**: Micro-averaged F1 score for multi-class tasks
- **MAE**: Mean Absolute Error for regression tasks

### Loss Functions

- **CrossEntropyLoss**: Standard cross-entropy for classification
- **BCEWithLogitsLoss**: Binary cross-entropy with logits for multi-label

The `setup_evaluator()` function provides a factory method for creating evaluators from string names:

```python
evaluator = setup_evaluator("accuracy")  # Returns Accuracy()
evaluator = setup_evaluator("multilabel_microf1")  # Returns MultiLabelMicroF1()
```

Sources: [cogdl/utils/evaluator.py:11-24](), [cogdl/utils/evaluator.py:72-105](), [cogdl/utils/evaluator.py:137-151]()

## Graph Data Structure

The `Graph` class serves as the central data structure for representing graph data throughout CogDL.

```mermaid
graph TB
    subgraph "Graph Attributes"
        X_ATTR["x: torch.Tensor"]
        EDGE_INDEX_ATTR["edge_index: torch.Tensor"]
        EDGE_ATTR_ATTR["edge_attr: torch.Tensor"]
        Y_ATTR["y: torch.Tensor"]
        EDGE_WEIGHT["edge_weight: torch.Tensor"]
    end
    
    subgraph "Training Masks"
        TRAIN_MASK["train_mask: torch.Tensor"]
        VAL_MASK["val_mask: torch.Tensor"]
        TEST_MASK["test_mask: torch.Tensor"]
    end
    
    subgraph "Specialized Attributes"
        POS["pos: torch.Tensor"]
        BATCH["batch: torch.Tensor"]
        ADJ["adj: List[Tuple]"]
        TRAIN_DATA["train_data: Dict"]
    end
    
    subgraph "Methods"
        TO_DEVICE["to(device)"]
        LOCAL_GRAPH["local_graph()"]
        SYM_NORM["sym_norm()"]
        ROW_NORM["row_norm()"]
        APPLY_EDGE_FUNC["apply(func)"]
    end
    
    X_ATTR --> TO_DEVICE
    EDGE_INDEX_ATTR --> TO_DEVICE
    EDGE_ATTR_ATTR --> TO_DEVICE
    Y_ATTR --> TO_DEVICE
    
    EDGE_INDEX_ATTR --> SYM_NORM
    EDGE_INDEX_ATTR --> ROW_NORM
    EDGE_WEIGHT --> SYM_NORM
    EDGE_WEIGHT --> ROW_NORM
```

**Graph Object Structure and Methods**

### Core Tensor Attributes

| Attribute | Shape | Purpose |
|-----------|-------|---------|
| `x` | `[num_nodes, num_features]` | Node feature matrix |
| `edge_index` | `[2, num_edges]` | Edge connectivity in COO format |
| `edge_attr` | `[num_edges, num_edge_features]` | Edge feature matrix |
| `y` | `[num_nodes]` or `[1]` | Node or graph labels |
| `edge_weight` | `[num_edges]` | Edge weights for normalization |

### Training Split Masks

Boolean tensors indicating training, validation, and test splits:
- `train_mask`: Nodes used for training
- `val_mask`: Nodes used for validation  
- `test_mask`: Nodes used for testing

### Specialized Formats

Some datasets use specialized graph representations:
- **Heterogeneous graphs**: `adj` as list of `(edge_index, edge_weight)` tuples
- **Multiplex networks**: `train_data`, `valid_data`, `test_data` dictionaries
- **Knowledge graphs**: Separate handling of entity and relation embeddings

Sources: [cogdl/datasets/gtn_data.py:47-96](), [cogdl/datasets/han_data.py:84-108](), [cogdl/datasets/gatne.py:34-38]()

---

# Page: Model APIs

# Model APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cogdl/models/base_model.py](cogdl/models/base_model.py)

</details>



This document covers CogDL's model APIs, focusing on the `BaseModel` interface, model construction patterns, and the factory system for building models. This includes the core abstractions that all models inherit from and the mechanisms for dynamically loading and instantiating model classes.

For information about specific model implementations, see [Graph Neural Networks](#4.1), [Graph Embedding Models](#4.2), and other model categories. For training and execution workflows, see [Training and Tasks](#5).

## BaseModel Interface

The `BaseModel` class serves as the abstract base class for all models in CogDL, providing a standardized interface and common functionality. All model implementations must inherit from this class and implement its required methods.

### Core BaseModel Structure

```mermaid
classDiagram
    class BaseModel {
        +model_name: str
        +loss_fn: Optional
        +evaluator: Optional
        +add_args(parser)$ 
        +build_model_from_args(args)$
        +forward(*args)*
        +predict(data)
        +device: property
        +set_loss_fn(loss_fn)
    }
    
    class nn_Module {
        <<PyTorch>>
    }
    
    BaseModel --|> nn_Module
    
    note for BaseModel : "Abstract base class\nAll models inherit from this"
    note for add_args : "Static method for CLI args"
    note for build_model_from_args : "Class method factory pattern"
```

**Sources:** [cogdl/models/base_model.py:1-37]()

### Required Methods

Every model implementation must provide:

| Method | Type | Purpose | Implementation |
|--------|------|---------|----------------|
| `add_args()` | Static | Add model-specific CLI arguments | Optional override |
| `build_model_from_args()` | Class | Factory method for model construction | **Required** |
| `forward()` | Instance | Core model computation | **Required** |

The `build_model_from_args()` method follows the factory pattern and is the primary way models are instantiated:

- Takes parsed arguments as input
- Returns a fully initialized model instance
- Handles parameter extraction from arguments
- Must be implemented by all concrete model classes

The `forward()` method defines the model's computation graph and must be implemented according to PyTorch's `nn.Module` interface.

**Sources:** [cogdl/models/base_model.py:7-14](), [cogdl/models/base_model.py:25-26]()

### Built-in Properties and Methods

The `BaseModel` provides several utility methods and properties:

- `model_name`: Automatically set to the class name for identification
- `device`: Property that returns the device of model parameters
- `predict()`: Default implementation that calls `forward()`
- `set_loss_fn()`: Method to assign a loss function to the model

**Sources:** [cogdl/models/base_model.py:16-21](), [cogdl/models/base_model.py:28-36]()

## Model Factory System

The model construction system uses a registry-based factory pattern to enable dynamic model loading and instantiation. This allows users to specify models by string identifiers rather than importing classes directly.

### Model Registry and Factory Flow

```mermaid
graph TD
    REGISTRY["SUPPORTED_MODELS<br/>Registry Dict"] --> BUILD_MODEL["build_model(args)<br/>Factory Function"]
    BUILD_MODEL --> IMPORT["importlib.import_module()<br/>Dynamic Import"]
    IMPORT --> GETATTR["getattr(module, class_name)<br/>Class Retrieval"]
    GETATTR --> BUILD_ARGS["ModelClass.build_model_from_args(args)<br/>Factory Method"]
    BUILD_ARGS --> INSTANCE["Model Instance<br/>Ready for Training"]
    
    USER_INPUT["User: --model 'gcn'"] --> BUILD_MODEL
    CONFIG["Configuration Args"] --> BUILD_ARGS
    
    note for REGISTRY : "Maps string names to module paths"
    note for BUILD_ARGS : "Calls the BaseModel factory method"
```

**Sources:** Based on system diagrams and factory pattern described in overview

### Model Registration Process

Models are registered in the system through registry dictionaries that map string identifiers to module paths:

1. **String Identifier**: User-friendly name (e.g., "gcn", "gat", "deepwalk")
2. **Module Path**: Python module path containing the model class
3. **Dynamic Loading**: `importlib` loads the module at runtime
4. **Class Retrieval**: `getattr()` gets the specific model class
5. **Factory Instantiation**: Calls `build_model_from_args()` on the class

This pattern enables:
- Easy extensibility without modifying core code
- Plugin-like architecture for custom models
- Consistent interface across all model types
- Runtime model selection based on configuration

**Sources:** Based on factory system patterns from system diagrams

## Model Lifecycle and Usage Patterns

Models in CogDL follow a standard lifecycle from construction through training to inference. Understanding this lifecycle is crucial for proper model usage and custom implementations.

### Model Lifecycle Flow

```mermaid
graph LR
    CONSTRUCT["Model Construction<br/>build_model_from_args()"] --> SETUP["Setup Phase<br/>Loss Function Assignment"]
    SETUP --> WRAPPER["Wrapper Integration<br/>ModelWrapper Classes"]
    WRAPPER --> TRAINING["Training Loop<br/>forward() + backward()"]
    TRAINING --> EVAL["Evaluation<br/>predict() method"]
    EVAL --> SAVE["Model Persistence<br/>state_dict()"]
    
    ARGS["Configuration Args"] --> CONSTRUCT
    LOSS_FN["Loss Function"] --> SETUP
    DATA["Graph Data"] --> TRAINING
    TEST_DATA["Test Data"] --> EVAL
    
    note for CONSTRUCT : "Factory pattern instantiation"
    note for WRAPPER : "Task-specific execution logic"
    note for TRAINING : "Standard PyTorch training"
```

**Sources:** Based on training flow patterns from system diagrams

### Integration with Wrappers

Models are typically used through wrapper classes that provide task-specific execution logic:

- **ModelWrapper**: Handles training loops, optimization, and evaluation
- **DataWrapper**: Manages data loading and preprocessing
- **Task-Specific Logic**: Different wrappers for supervised vs. unsupervised tasks

The wrapper system abstracts away training details while allowing models to focus on their core computation logic.

**Sources:** Based on wrapper system patterns from system diagrams

## Implementation Patterns

When implementing custom models, follow these established patterns to ensure compatibility with the CogDL framework.

### Standard Model Implementation Template

A typical model implementation follows this structure:

1. **Inherit from BaseModel**: All models extend `BaseModel`
2. **Implement Required Methods**: `build_model_from_args()` and `forward()`
3. **Add CLI Arguments**: Override `add_args()` for model-specific parameters
4. **Handle Device Management**: Use the inherited `device` property
5. **Support Prediction Interface**: Default `predict()` usually sufficient

### Argument Handling Pattern

Models should extract their parameters from the args object in `build_model_from_args()`:

- Parse relevant arguments for model hyperparameters
- Handle default values and validation
- Pass extracted parameters to the model constructor
- Return fully initialized model instance

### Forward Method Conventions

The `forward()` method should:

- Accept graph data as primary input
- Return logits or embeddings as appropriate for the task
- Handle different input formats (single graphs vs. batches)
- Maintain compatibility with PyTorch's autograd system

**Sources:** [cogdl/models/base_model.py:12-14](), [cogdl/models/base_model.py:25-29]()

## Error Handling and Validation

The model API includes several mechanisms for error handling and validation:

- **NotImplementedError**: Raised when required methods are not implemented
- **Device Consistency**: Automatic device detection through the `device` property
- **Factory Validation**: Build methods should validate arguments before construction
- **Runtime Checks**: Forward method should validate input formats

Models should implement proper error handling to provide clear feedback when misconfigured or used incorrectly.

**Sources:** [cogdl/models/base_model.py:14](), [cogdl/models/base_model.py:26](), [cogdl/models/base_model.py:32-33]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/tutorial/results.rst](docs/source/tutorial/results.rst)
- [docs/source/tutorial/training.rst](docs/source/tutorial/training.rst)
- [setup.py](setup.py)

</details>



This document provides guidance for developers and contributors working on the CogDL codebase. It covers development environment setup, project organization, build processes, code quality standards, and contribution workflows.

For detailed information about the codebase organization and directory structure, see [Project Structure](#9.1). For testing frameworks and continuous integration details, see [Testing and CI](#9.2).

## Development Environment Setup

CogDL uses a standard Python package structure with setuptools for package management and distribution. The development environment requires specific versions of PyTorch and related libraries for graph neural network operations.

### Core Dependencies

The package dependencies are managed through [setup.py:74-94]() and include:

| Category | Dependencies |
|----------|-------------|
| **Core ML** | `torch`, `numpy>=1.21`, `scipy`, `scikit_learn` |
| **Graph Libraries** | `networkx`, `ogb` |
| **Optimization** | `optuna==2.4.0`, `numba`, `ninja` |
| **NLP/Text** | `transformers`, `sentencepiece`, `gensim>=4.0` |
| **Development** | `pre-commit`, `flake8`, `pytest` |
| **Visualization** | `matplotlib`, `grave`, `tabulate`, `tqdm` |

### Installation Process

The package installation process is defined in [setup.py:32-95]() with the following key configurations:

```mermaid
graph TD
    SETUP["setup.py"] --> VERSION["find_version()"]
    SETUP --> DEPS["install_requires"]
    SETUP --> EXTRAS["extra_require"]
    
    VERSION --> INIT["cogdl/__init__.py"]
    DEPS --> CORE["Core Dependencies"]
    DEPS --> ML["ML Dependencies"] 
    DEPS --> DEV["Development Tools"]
    
    EXTRAS --> TEST["test: pytest"]
    
    CORE --> TORCH["torch"]
    CORE --> NUMPY["numpy>=1.21"]
    CORE --> NETWORKX["networkx"]
    
    ML --> OPTUNA["optuna==2.4.0"]
    ML --> OGB["ogb"]
    ML --> TRANSFORMERS["transformers"]
    
    DEV --> PRECOMMIT["pre-commit"]
    DEV --> FLAKE8["flake8"]
```

**Package Structure and Metadata**
- Package name: `cogdl` [setup.py:33]()
- Version: Extracted from `cogdl/__init__.py` using regex [setup.py:15-25]()
- License: MIT [setup.py:39]()
- Python support: 3.6-3.10 [setup.py:55-59]()
- Development status: Alpha [setup.py:45]()

Sources: [setup.py:1-123]()

## Documentation System

CogDL uses Sphinx for documentation generation with several extensions for enhanced functionality. The documentation system supports both reStructuredText and Markdown formats.

### Documentation Configuration

The Sphinx configuration is managed in [docs/source/conf.py:1-252]() with the following key components:

```mermaid
graph TD
    CONF["conf.py"] --> EXTENSIONS["Extensions"]
    CONF --> THEME["HTML Theme"]
    CONF --> GALLERY["Sphinx Gallery"]
    
    EXTENSIONS --> AUTODOC["sphinx.ext.autodoc"]
    EXTENSIONS --> NAPOLEON["sphinx.ext.napoleon"]
    EXTENSIONS --> MARKDOWN["recommonmark"]
    EXTENSIONS --> TABLES["sphinx_markdown_tables"]
    
    THEME --> RTD["sphinx_rtd_theme"]
    
    GALLERY --> EXAMPLES["examples/"]
    GALLERY --> TUTORIAL["tutorial_cn/examples/"]
    
    AUTODOC --> AUTOSUMMARY["autosummary_generate = True"]
    
    MARKDOWN --> RST["source_suffix = ['.rst', '.md']"]
```

**Key Documentation Features:**
- **Auto-documentation**: Generates API docs from docstrings [docs/source/conf.py:76,101]()
- **Sphinx Gallery**: Automatic example generation [docs/source/conf.py:92-98]()
- **Multi-language**: Supports both English and Chinese tutorials [docs/source/conf.py:93-94]()
- **Multiple formats**: Accepts both `.rst` and `.md` source files [docs/source/conf.py:112]()

### Documentation Dependencies

Documentation-specific dependencies are managed separately in [docs/requirements.txt:1-28]():

- **Sphinx ecosystem**: `sphinx==4.2.0`, `sphinx_rtd_theme==1.0.0`
- **Markdown support**: `markdown==3.3.4`, `recommonmark==0.7.1`
- **Extensions**: `sphinx_gallery==0.10.0`, `sphinx-markdown-tables==0.0.15`
- **PyTorch specific**: CPU-only PyTorch and PyTorch Geometric wheels for documentation builds

Sources: [docs/source/conf.py:1-252](), [docs/requirements.txt:1-28]()

## Code Quality and Standards

CogDL enforces code quality through automated formatting and linting tools integrated into the development workflow.

### Code Quality Tools

```mermaid
graph LR
    COMMIT["Git Commit"] --> PRECOMMIT["pre-commit hooks"]
    PRECOMMIT --> BLACK["black cogdl"]
    PRECOMMIT --> FLAKE8["flake8 cogdl"]
    
    BLACK --> FORMAT["Code Formatting"]
    FLAKE8 --> LINT["Code Linting"]
    
    FORMAT --> PASS["Quality Check Pass"]
    LINT --> PASS
    
    PASS --> ALLOW["Allow Commit"]
```

**Code Formatting**: Uses `black` for consistent Python code formatting [.travis.yml:19]()
**Code Linting**: Uses `flake8` for code quality checks [.travis.yml:20]()
**Pre-commit Integration**: Configured through `pre-commit` package [setup.py:88]()

### Version Control Configuration

The project uses Git with comprehensive ignore rules defined in [.gitignore:1-120]():

| Category | Ignored Items |
|----------|---------------|
| **Python** | `__pycache__/`, `*.py[cod]`, `*.egg-info/` |
| **Build** | `build/`, `dist/`, `wheels/` |
| **Documentation** | `docs/_build/`, `docs/source/_build/` |
| **Data** | `data/`, `*.npy`, `*.pt`, `*.npz` |
| **Development** | `.vscode/`, `checkpoints/`, `saved/` |

Sources: [.travis.yml:18-21](), [setup.py:88-89](), [.gitignore:1-120]()

## Continuous Integration Pipeline

CogDL uses Travis CI for automated testing and validation. The CI pipeline ensures code quality, runs tests, and builds documentation for every commit.

### CI/CD Workflow

```mermaid
graph TD
    PUSH["Git Push"] --> TRAVIS["Travis CI"]
    
    TRAVIS --> INSTALL["Installation Phase"]
    INSTALL --> PYTORCH["Install PyTorch CPU"]
    INSTALL --> PYGEOM["Install PyTorch Geometric"]
    INSTALL --> METIS["Install METIS Library"] 
    INSTALL --> DEPS["Install Dependencies"]
    INSTALL --> PACKAGE["Install CogDL Package"]
    
    PACKAGE --> QUALITY["Code Quality Checks"]
    QUALITY --> BLACK_CHECK["black cogdl"]
    QUALITY --> FLAKE8_CHECK["flake8 cogdl"]
    
    QUALITY --> TESTING["Testing Phase"]
    TESTING --> COVERAGE["coverage run --source=cogdl -m pytest tests"]
    
    TESTING --> DOCS["Documentation Build"]
    DOCS --> SPHINX["cd docs && make clean && make html"]
    
    COVERAGE --> COVERALLS["coveralls"]
```

**CI Configuration Details:**
- **Python Version**: 3.7 [.travis.yml:4]()
- **PyTorch Version**: CPU-only 1.7.1 [.travis.yml:7]()
- **PyTorch Geometric**: 2.0.7 with CPU support [.travis.yml:8-9]()
- **External Dependencies**: METIS library installation [.travis.yml:12-14]()
- **Coverage Reporting**: Integration with Coveralls [.travis.yml:28]()

### Build Environment Setup

The CI environment requires specific system-level dependencies:

1. **METIS Installation**: Graph partitioning library [.travis.yml:12-13]()
2. **GCC Configuration**: Compiler setup [.travis.yml:13]()
3. **Environment Variables**: `METIS_DLL` path configuration [.travis.yml:23]()

Sources: [.travis.yml:1-32]()

## Contributing Workflow

The development workflow integrates all the above systems to ensure consistent code quality and functionality.

### Development Process Flow

```mermaid
graph TD
    DEV["Developer"] --> CLONE["git clone repository"]
    CLONE --> SETUP_ENV["Setup Development Environment"]
    
    SETUP_ENV --> INSTALL_DEPS["pip install -r docs/requirements.txt"]
    INSTALL_DEPS --> INSTALL_PKG["pip install -e ."]
    
    INSTALL_PKG --> CODE["Write Code"]
    CODE --> LOCAL_TEST["Local Testing"]
    
    LOCAL_TEST --> BLACK_LOCAL["black cogdl/"]
    LOCAL_TEST --> FLAKE8_LOCAL["flake8 cogdl/"]
    LOCAL_TEST --> PYTEST_LOCAL["pytest tests/"]
    
    PYTEST_LOCAL --> COMMIT["git commit"]
    COMMIT --> PUSH["git push"]
    
    PUSH --> CI_PIPELINE["Travis CI Pipeline"]
    CI_PIPELINE --> CI_PASS{"CI Pass?"}
    
    CI_PASS -->|Yes| MERGE["Ready for Merge"]
    CI_PASS -->|No| FIX["Fix Issues"]
    FIX --> CODE
```

**Development Environment Commands:**
```bash
# Install development dependencies
pip install -r docs/requirements.txt
pip install -e .

# Code quality checks
black cogdl/
flake8 cogdl/

# Run tests with coverage
coverage run --source=cogdl -m pytest tests/

# Build documentation
cd docs && make clean && make html
```

Sources: [.travis.yml:15-16](), [.travis.yml:19-20](), [.travis.yml:24](), [.travis.yml:25]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.readthedocs.yml](.readthedocs.yml)
- [cogdl/models/nn/graph_unet.py](cogdl/models/nn/graph_unet.py)

</details>



This document provides a comprehensive overview of CogDL's codebase organization, directory structure, and architectural patterns. It explains how the project is organized to support extensible graph deep learning research and development.

For information about setting up the development environment, see [Testing and CI](#9.2). For understanding the core abstractions and workflows, see [Core Concepts](#2).

## Repository Organization

CogDL follows a modular architecture with clear separation of concerns across different functional areas. The project is structured to facilitate both research and production use cases while maintaining clean interfaces between components.

### Top-Level Directory Structure

```mermaid
graph TD
    ROOT["CogDL Repository Root"]
    
    subgraph "Core Implementation"
        COGDL["cogdl/"]
        SCRIPTS["scripts/"]
    end
    
    subgraph "Documentation & Testing"
        DOCS["docs/"]
        TESTS["tests/"]
        EXAMPLES["examples/"]
    end
    
    subgraph "Configuration & Metadata"
        SETUP["setup.py"]
        REQUIREMENTS["requirements.txt"]
        README["README.md"]
        LICENSE["LICENSE"]
    end
    
    subgraph "Development Tools"
        GITIGNORE[".gitignore"]
        READTHEDOCS[".readthedocs.yml"]
        GITHUB[".github/"]
    end
    
    ROOT --> COGDL
    ROOT --> SCRIPTS
    ROOT --> DOCS
    ROOT --> TESTS
    ROOT --> EXAMPLES
    ROOT --> SETUP
    ROOT --> REQUIREMENTS
    ROOT --> README
    ROOT --> LICENSE
    ROOT --> GITIGNORE
    ROOT --> READTHEDOCS
    ROOT --> GITHUB
```

Sources: [.gitignore:1-120](), [.readthedocs.yml:1-16]()

### Core Module Architecture

The `cogdl/` directory contains the main implementation organized into logical modules that reflect the system's layered architecture:

```mermaid
graph TD
    COGDL["cogdl/"]
    
    subgraph "Data Management"
        DATA["data/"]
        DATASETS["datasets/"]
        DATALOADER["dataloader/"]
    end
    
    subgraph "Model Implementations"
        MODELS["models/"]
        LAYERS["layers/"]
        OPS["operators/"]
    end
    
    subgraph "Training & Execution"
        TRAINERS["trainers/"]
        TASKS["tasks/"]
        WRAPPERS["wrappers/"]
    end
    
    subgraph "Optimization & Performance"
        OPTIM["optim/"]
        UTILS["utils/"]
        EXPERIMENTS["experiments/"]
    end
    
    subgraph "API & Interfaces"
        API["api.py"]
        PIPELINE["pipeline.py"]
        INIT["__init__.py"]
    end
    
    COGDL --> DATA
    COGDL --> DATASETS
    COGDL --> DATALOADER
    COGDL --> MODELS
    COGDL --> LAYERS
    COGDL --> OPS
    COGDL --> TRAINERS
    COGDL --> TASKS
    COGDL --> WRAPPERS
    COGDL --> OPTIM
    COGDL --> UTILS
    COGDL --> EXPERIMENTS
    COGDL --> API
    COGDL --> PIPELINE
    COGDL --> INIT
```

Sources: [cogdl/models/nn/graph_unet.py:6-11]()

## Model Organization

CogDL organizes its extensive model collection into a hierarchical structure that reflects different learning paradigms and application domains:

### Model Hierarchy Structure

```mermaid
graph TD
    MODELS["cogdl/models/"]
    
    subgraph "Neural Network Models"
        NN["nn/"]
        GCN_FILE["gcn.py"]
        GAT_FILE["gat.py"]
        SAGE_FILE["graphsage.py"]
        UNET_FILE["graph_unet.py"]
    end
    
    subgraph "Embedding Models"
        EMB["emb/"]
        DEEPWALK["deepwalk.py"]
        NODE2VEC["node2vec.py"]
        LINE["line.py"]
    end
    
    subgraph "Self-Supervised Models"
        SSL["ssl/"]
        DGI["dgi.py"]
        GRACE["grace.py"]
        GRAPHMAE["graphmae.py"]
    end
    
    subgraph "Base Classes"
        BASE["base_model.py"]
        INIT_MODELS["__init__.py"]
    end
    
    MODELS --> NN
    MODELS --> EMB
    MODELS --> SSL
    MODELS --> BASE
    MODELS --> INIT_MODELS
    
    NN --> GCN_FILE
    NN --> GAT_FILE
    NN --> SAGE_FILE
    NN --> UNET_FILE
    
    EMB --> DEEPWALK
    EMB --> NODE2VEC
    EMB --> LINE
    
    SSL --> DGI
    SSL --> GRACE
    SSL --> GRAPHMAE
```

Sources: [cogdl/models/nn/graph_unet.py:11]()

### Model Implementation Pattern

CogDL follows a consistent pattern for implementing models, as demonstrated by the `GraphUnet` class:

```mermaid
graph TD
    BASEMODEL["BaseModel"]
    
    subgraph "Model Interface Contract"
        ADD_ARGS["add_args()"]
        BUILD_MODEL["build_model_from_args()"]
        FORWARD["forward()"]
        INIT["__init__()"]
    end
    
    subgraph "GraphUnet Implementation"
        GRAPHUNET["GraphUnet"]
        GRAPHUNET_LAYER["GraphUnetLayer"]
        POOL["Pool"]
        UNPOOL["UnPool"]
    end
    
    subgraph "Layer Dependencies"
        GCNLAYER["GCNLayer"]
        UTILS_FUNCS["get_activation(), dropout_adj()"]
        GRAPH_OBJ["Graph"]
    end
    
    BASEMODEL --> ADD_ARGS
    BASEMODEL --> BUILD_MODEL
    BASEMODEL --> FORWARD
    BASEMODEL --> INIT
    
    GRAPHUNET --> BASEMODEL
    GRAPHUNET --> GRAPHUNET_LAYER
    GRAPHUNET_LAYER --> POOL
    GRAPHUNET_LAYER --> UNPOOL
    
    GRAPHUNET --> GCNLAYER
    GRAPHUNET --> UTILS_FUNCS
    GRAPHUNET --> GRAPH_OBJ
```

Sources: [cogdl/models/nn/graph_unet.py:130-187](), [cogdl/models/nn/graph_unet.py:11]()

## Data Management Architecture

The data management system in CogDL is designed to handle diverse graph datasets with efficient loading, processing, and sampling capabilities:

### Data Layer Organization

```mermaid
graph TD
    subgraph "Dataset Interface"
        DATASET_BASE["Dataset Base Classes"]
        PLANETOID["PlanetoidDataset"]
        OGB["OGBDataset"]
        CUSTOM["CustomDataset"]
    end
    
    subgraph "Graph Representation"
        GRAPH["Graph Object"]
        EDGE_INDEX["edge_index"]
        NODE_FEATURES["x (node features)"]
        EDGE_ATTR["edge_attr"]
        LABELS["y (labels)"]
    end
    
    subgraph "Data Processing"
        LOADERS["DataLoader"]
        SAMPLERS["Sampling Strategies"]
        WRAPPERS["DataWrapper Classes"]
    end
    
    subgraph "Storage & Caching"
        RAW_DATA["Raw Data Files"]
        PROCESSED["Processed Cache (.pt)"]
        DOWNLOAD["download() Methods"]
    end
    
    DATASET_BASE --> PLANETOID
    DATASET_BASE --> OGB
    DATASET_BASE --> CUSTOM
    
    PLANETOID --> GRAPH
    OGB --> GRAPH
    CUSTOM --> GRAPH
    
    GRAPH --> EDGE_INDEX
    GRAPH --> NODE_FEATURES
    GRAPH --> EDGE_ATTR
    GRAPH --> LABELS
    
    GRAPH --> LOADERS
    LOADERS --> SAMPLERS
    SAMPLERS --> WRAPPERS
    
    RAW_DATA --> DOWNLOAD
    DOWNLOAD --> PROCESSED
    PROCESSED --> GRAPH
```

Sources: [cogdl/models/nn/graph_unet.py:6](), [.gitignore:106-119]()

## Factory System and Registration

CogDL uses a sophisticated factory system to enable dynamic loading and registration of components:

### Component Registration Pattern

```mermaid
graph TD
    subgraph "Registry Dictionaries"
        SUPP_DATASETS["SUPPORTED_DATASETS"]
        SUPP_MODELS["SUPPORTED_MODELS"]
        SUPP_MW["SUPPORTED_MW"]
        SUPP_DW["SUPPORTED_DW"]
    end
    
    subgraph "Factory Functions"
        BUILD_DATASET["build_dataset()"]
        BUILD_MODEL["build_model()"]
        FETCH_MW["fetch_model_wrapper()"]
        FETCH_DW["fetch_data_wrapper()"]
    end
    
    subgraph "Dynamic Loading"
        IMPORTLIB["importlib.import_module()"]
        GETATTR["getattr()"]
        INSTANTIATE["Class Instantiation"]
    end
    
    subgraph "String Identifiers"
        DATASET_NAMES["'cora', 'citeseer', 'pubmed'"]
        MODEL_NAMES["'gcn', 'gat', 'graphsage'"]
        WRAPPER_NAMES["'node_classification_dw'"]
    end
    
    DATASET_NAMES --> SUPP_DATASETS
    MODEL_NAMES --> SUPP_MODELS
    WRAPPER_NAMES --> SUPP_MW
    WRAPPER_NAMES --> SUPP_DW
    
    SUPP_DATASETS --> BUILD_DATASET
    SUPP_MODELS --> BUILD_MODEL
    SUPP_MW --> FETCH_MW
    SUPP_DW --> FETCH_DW
    
    BUILD_DATASET --> IMPORTLIB
    BUILD_MODEL --> IMPORTLIB
    FETCH_MW --> IMPORTLIB
    FETCH_DW --> IMPORTLIB
    
    IMPORTLIB --> GETATTR
    GETATTR --> INSTANTIATE
```

Sources: [cogdl/models/nn/graph_unet.py:146-159]()

## Development Workflow Structure

The project structure supports a standardized development workflow with clear patterns for contribution and testing:

### Development Environment Setup

| Component | Location | Purpose |
|-----------|----------|---------|
| **Package Configuration** | `setup.py` | Package metadata and dependencies |
| **Requirements** | `requirements.txt` | Core dependencies |
| **Development Requirements** | `requirements-dev.txt` | Testing and development tools |
| **Documentation Config** | `.readthedocs.yml` | ReadTheDocs build configuration |
| **Git Ignore Rules** | `.gitignore` | Version control exclusions |

### Build and Deployment Structure

```mermaid
graph TD
    subgraph "Source Code"
        SRC["cogdl/ Source"]
        TESTS["tests/ Test Suite"]
        EXAMPLES["examples/ Demonstrations"]
    end
    
    subgraph "Documentation"
        DOCS_SRC["docs/source/"]
        SPHINX_CONF["conf.py"]
        RST_FILES[".rst Files"]
        BUILD_DIR["_build/"]
    end
    
    subgraph "CI/CD Pipeline"
        GITHUB_ACTIONS[".github/workflows/"]
        PYTEST["pytest Configuration"]
        COVERAGE["Coverage Reports"]
    end
    
    subgraph "Distribution"
        WHEEL["Built Wheels"]
        PYPI["PyPI Package"]
        CONDA["Conda Package"]
    end
    
    SRC --> TESTS
    SRC --> EXAMPLES
    
    DOCS_SRC --> SPHINX_CONF
    DOCS_SRC --> RST_FILES
    RST_FILES --> BUILD_DIR
    
    SRC --> GITHUB_ACTIONS
    TESTS --> PYTEST
    PYTEST --> COVERAGE
    
    SRC --> WHEEL
    WHEEL --> PYPI
    WHEEL --> CONDA
```

Sources: [.readthedocs.yml:4-16](), [.gitignore:113]()

## Configuration and Artifact Management

CogDL manages various types of artifacts and configurations through its directory structure:

### Artifact Storage Patterns

| Artifact Type | Default Location | Git Tracking | Purpose |
|---------------|------------------|--------------|---------|
| **Raw Datasets** | `data/` | Ignored | Downloaded datasets |
| **Processed Data** | `*.pt`, `*.npz` files | Ignored | Cached processed graphs |
| **Model Checkpoints** | `checkpoints/` | Ignored | Saved model states |
| **Experiment Results** | `saved/` | Ignored | Training outputs |
| **Documentation Builds** | `docs/_build/` | Ignored | Generated documentation |

Sources: [.gitignore:106-119]()

This project structure enables CogDL to maintain clean separation between research code, production utilities, and development tools while providing clear extension points for new models, datasets, and tasks. The modular organization supports both individual component development and system-wide integration testing.

---

# Page: Testing and CI

# Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/tutorial/results.rst](docs/source/tutorial/results.rst)
- [docs/source/tutorial/training.rst](docs/source/tutorial/training.rst)
- [setup.py](setup.py)

</details>



This page covers the testing framework, continuous integration setup, and code quality tools used in CogDL development. It provides information for contributors on how to run tests, maintain code quality, and understand the automated CI pipeline.

For information about the overall project structure and development workflow, see [Project Structure](#9.1).

## Overview

CogDL employs a comprehensive testing and continuous integration strategy that ensures code quality, functionality, and documentation integrity. The system combines automated testing with code quality checks and documentation generation in a unified CI pipeline.

### Testing and CI Architecture

```mermaid
graph TB
    subgraph "Code Quality Tools"
        BLACK["black (Code Formatter)"]
        FLAKE8["flake8 (Linter)"]
        PRECOMMIT["pre-commit (Git Hooks)"]
    end
    
    subgraph "Testing Framework"
        PYTEST["pytest (Test Runner)"]
        COVERAGE["coverage (Coverage Analysis)"]
        TESTS["tests/ (Test Suite)"]
    end
    
    subgraph "CI Pipeline"
        TRAVIS[".travis.yml (Travis CI)"]
        INSTALL["Dependency Installation"]
        QUALITY["Code Quality Checks"]
        TESTING["Test Execution"]
        DOCS["Documentation Build"]
        REPORTING["Coverage Reporting"]
    end
    
    subgraph "External Services"
        COVERALLS["coveralls (Coverage Service)"]
        RTDOCS["ReadTheDocs (Documentation)"]
    end
    
    BLACK --> QUALITY
    FLAKE8 --> QUALITY
    PRECOMMIT --> BLACK
    PRECOMMIT --> FLAKE8
    
    PYTEST --> TESTING
    COVERAGE --> TESTING
    TESTS --> PYTEST
    
    TRAVIS --> INSTALL
    INSTALL --> QUALITY
    QUALITY --> TESTING
    TESTING --> DOCS
    DOCS --> REPORTING
    
    REPORTING --> COVERALLS
    DOCS --> RTDOCS
```

Sources: [.travis.yml:1-32](), [setup.py:74-103](), [docs/requirements.txt:18-20]()

## Testing Framework

CogDL uses `pytest` as its primary testing framework with coverage analysis to ensure comprehensive test coverage across the codebase.

### Test Configuration

The testing setup is configured through multiple files:

| Component | Configuration Location | Purpose |
|-----------|----------------------|---------|
| pytest | `setup.py` extra_require | Test dependency management |
| coverage | `.travis.yml` script section | Coverage analysis during CI |
| Test exclusion | `setup.py` packages exclude | Exclude test directories from package |

### Test Execution

```mermaid
graph LR
    subgraph "Test Execution Flow"
        SETUP["Test Environment Setup"]
        DEPS["Install Dependencies"]
        RUN["coverage run --source=cogdl -m pytest tests"]
        REPORT["Coverage Report Generation"]
        UPLOAD["Upload to coveralls"]
    end
    
    SETUP --> DEPS
    DEPS --> RUN
    RUN --> REPORT
    REPORT --> UPLOAD
```

The CI system executes tests using the command:
```bash
coverage run --source=cogdl -m pytest tests
```

This command runs all tests in the `tests/` directory while collecting coverage information for the `cogdl` source code.

Sources: [.travis.yml:24](), [setup.py:99-103](), [docs/requirements.txt:19-20]()

## Code Quality Tools

CogDL enforces code quality through automated formatting and linting tools that run both locally and in CI.

### Code Formatting with Black

Black is used for consistent code formatting across the entire codebase:

```mermaid
graph TB
    subgraph "Black Formatting Process"
        PRECHECK["Pre-commit Hook"]
        CICHECK["CI Format Check"]
        BLACKRUN["black cogdl"]
        PASS["Format Check Pass"]
        FAIL["Format Check Fail"]
    end
    
    PRECHECK --> BLACKRUN
    CICHECK --> BLACKRUN
    BLACKRUN --> PASS
    BLACKRUN --> FAIL
    FAIL --> |"Fix formatting"| BLACKRUN
```

### Linting with Flake8

Flake8 performs static code analysis to catch potential issues:

```mermaid
graph TB
    subgraph "Flake8 Linting Process"
        LINTCHECK["flake8 cogdl"]
        STYLECHECK["Style Violations"]
        ERRORCHECK["Code Errors"]
        COMPLEXCHECK["Complexity Issues"]
        RESULT["Linting Result"]
    end
    
    LINTCHECK --> STYLECHECK
    LINTCHECK --> ERRORCHECK
    LINTCHECK --> COMPLEXCHECK
    STYLECHECK --> RESULT
    ERRORCHECK --> RESULT
    COMPLEXCHECK --> RESULT
```

### Pre-commit Integration

Pre-commit hooks ensure code quality before commits are made:

| Tool | Stage | Purpose |
|------|-------|---------|
| black | pre-commit | Auto-format code |
| flake8 | pre-commit | Check code style |
| CI checks | before_script | Verify formatting and style |

Sources: [.travis.yml:18-21](), [setup.py:88-89](), [docs/requirements.txt:18]()

## Continuous Integration Pipeline

CogDL uses Travis CI for automated testing and quality assurance with a comprehensive pipeline that covers dependency management, testing, and documentation.

### CI Environment Setup

```mermaid
graph TB
    subgraph "Travis CI Environment"
        PYTHON["Python 3.7"]
        PYTORCH["PyTorch CPU Installation"]
        GEOMETRIC["PyTorch Geometric Dependencies"]
        METIS["METIS Graph Partitioning"]
        GCC["GCC Compiler Setup"]
        COGDL["CogDL Package Installation"]
    end
    
    subgraph "Installation Commands"
        TORCH_INSTALL["pip install torch CPU wheel"]
        SCATTER_INSTALL["pip install torch_scatter wheel"]
        SPARSE_INSTALL["pip install torch_sparse wheel"]
        METIS_SCRIPT["bash ./scripts/installation/metis.sh"]
        GCC_SCRIPT["source ./scripts/installation/gcc.sh"]
        PACKAGE_INSTALL["pip install -e ."]
    end
    
    PYTHON --> TORCH_INSTALL
    TORCH_INSTALL --> SCATTER_INSTALL
    SCATTER_INSTALL --> SPARSE_INSTALL
    SPARSE_INSTALL --> METIS_SCRIPT
    METIS_SCRIPT --> GCC_SCRIPT
    GCC_SCRIPT --> PACKAGE_INSTALL
    
    TORCH_INSTALL --> PYTORCH
    SCATTER_INSTALL --> GEOMETRIC
    SPARSE_INSTALL --> GEOMETRIC
    METIS_SCRIPT --> METIS
    GCC_SCRIPT --> GCC
    PACKAGE_INSTALL --> COGDL
```

### CI Pipeline Stages

The Travis CI pipeline executes the following stages:

| Stage | Commands | Purpose |
|-------|----------|---------|
| install | PyTorch, dependencies, package installation | Environment setup |
| before_script | `black cogdl`, `flake8 cogdl` | Code quality checks |
| script | `coverage run`, `make html` | Testing and documentation |
| after_success | `coveralls` | Coverage reporting |

### Dependency Management

The CI system handles complex dependency installation including:

- **PyTorch CPU wheels**: Specific version for CI compatibility
- **PyTorch Geometric**: torch_scatter and torch_sparse wheels
- **METIS**: Graph partitioning library with custom installation scripts
- **GCC**: Compiler setup for native extensions

Sources: [.travis.yml:6-16](), [.travis.yml:18-28]()

## Coverage Reporting

CogDL uses coverage analysis to track test coverage and ensure comprehensive testing of the codebase.

### Coverage Configuration

```mermaid
graph LR
    subgraph "Coverage Analysis Flow"
        SOURCE["--source=cogdl"]
        PYTEST["pytest tests"]
        COVERAGE["coverage run"]
        REPORT["Coverage Report"]
        COVERALLS["coveralls Upload"]
    end
    
    SOURCE --> COVERAGE
    PYTEST --> COVERAGE
    COVERAGE --> REPORT
    REPORT --> COVERALLS
```

The coverage analysis focuses on the `cogdl` source directory and excludes test files from the coverage calculation. Results are automatically uploaded to Coveralls for tracking and visualization.

### Coverage Metrics

The system tracks:
- **Line coverage**: Percentage of code lines executed during tests
- **Branch coverage**: Coverage of conditional branches in code
- **Function coverage**: Percentage of functions called during tests

Sources: [.travis.yml:24](), [.travis.yml:28](), [docs/requirements.txt:20]()

## Documentation Building

The CI pipeline includes automated documentation building to ensure documentation stays current with code changes.

### Documentation Build Process

```mermaid
graph TB
    subgraph "Documentation Build"
        SPHINX["Sphinx Documentation System"]
        CLEAN["make clean"]
        BUILD["make html"]
        RTDTHEME["sphinx_rtd_theme"]
        MARKDOWN["Markdown Support"]
        GALLERY["sphinx_gallery"]
    end
    
    subgraph "Documentation Sources"
        RST["RST Files"]
        MD["Markdown Files"]
        DOCSTRINGS["Code Docstrings"]
        EXAMPLES["Example Scripts"]
    end
    
    RST --> SPHINX
    MD --> SPHINX
    DOCSTRINGS --> SPHINX
    EXAMPLES --> GALLERY
    GALLERY --> SPHINX
    
    SPHINX --> CLEAN
    CLEAN --> BUILD
    BUILD --> RTDTHEME
    RTDTHEME --> MARKDOWN
```

### Documentation Dependencies

Key documentation tools and their purposes:

| Tool | Version | Purpose |
|------|---------|---------|
| sphinx | 4.2.0 | Documentation generation |
| sphinx_rtd_theme | 1.0.0 | ReadTheDocs theme |
| recommonmark | 0.7.1 | Markdown parsing |
| sphinx_gallery | 0.10.0 | Example gallery generation |

The documentation build process runs in the CI pipeline using:
```bash
cd docs && make clean && make html && cd ..
```

Sources: [.travis.yml:25](), [docs/requirements.txt:1-8](), [docs/requirements.txt:27](), [docs/source/conf.py:75-90]()

## Contributing Workflow

The testing and CI system supports a structured contribution workflow that ensures code quality and functionality.

### Development Process

```mermaid
graph TB
    subgraph "Local Development"
        DEVELOP["Code Development"]
        PRECOMMIT["Pre-commit Hooks"]
        LOCALTEST["Local Testing"]
        COMMIT["Git Commit"]
    end
    
    subgraph "CI Validation"
        PUSH["Git Push"]
        TRAVIS["Travis CI Trigger"]
        QUALITY["Quality Checks"]
        TESTS["Test Suite"]
        DOCS["Documentation Build"]
        SUCCESS["CI Success"]
        FAILURE["CI Failure"]
    end
    
    DEVELOP --> PRECOMMIT
    PRECOMMIT --> LOCALTEST
    LOCALTEST --> COMMIT
    COMMIT --> PUSH
    
    PUSH --> TRAVIS
    TRAVIS --> QUALITY
    QUALITY --> TESTS
    TESTS --> DOCS
    DOCS --> SUCCESS
    DOCS --> FAILURE
    FAILURE --> |"Fix Issues"| DEVELOP
```

### Quality Gates

The CI system enforces several quality gates:

1. **Code Formatting**: Black formatting compliance
2. **Code Style**: Flake8 linting without violations  
3. **Test Coverage**: All tests must pass
4. **Documentation**: Documentation must build successfully

### Notification System

Travis CI is configured with email notifications disabled to reduce noise, relying instead on GitHub integration for status reporting.

Sources: [.travis.yml:30-31](), [setup.py:88]()