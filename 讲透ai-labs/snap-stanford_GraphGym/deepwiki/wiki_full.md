# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



GraphGym is a comprehensive platform for designing, evaluating, and analyzing Graph Neural Networks (GNNs). It provides a modular, reproducible, and scalable framework that enables systematic exploration of GNN architectures and their performance on various graph-based tasks.

For installation instructions, see [Installation and Setup](#1.1). For getting started with basic examples, see [Basic Usage](#1.2).

Sources: [README.md:1-6]()

## Purpose and Design Philosophy

GraphGym addresses several key challenges in GNN research and application development:

1. **Systematic GNN Design Space Exploration**: With hundreds of possible GNN architectures, selecting the optimal model for a specific task is challenging. GraphGym enables systematic evaluation of design choices.

2. **Reproducibility**: Every experiment is fully specified through configuration files, ensuring results can be reproduced.

3. **Scalability**: Supports running thousands of experiments in parallel and automatically aggregates results.

4. **Extensibility**: Modular architecture allows for easy customization of any component.

Sources: [README.md:44-70]()

## High-Level Architecture

The following diagram illustrates the high-level architecture of GraphGym:

```mermaid
graph TD
    subgraph "Core Components"
        Config["Configuration System\n(cfg)"] --> ModelBuilder["Model Builder\n(create_model)"]
        Config --> Loader["Data Loader\n(load_dataset)"]
        Config --> Optimizer["Optimizer/Scheduler\n(create_optimizer)"]
        Config --> Logger["Logger\n(create_logger)"]
        Config --> DeviceUtils["Device Utilities"]
    end
    
    subgraph "Execution Flow"
        Loader --> Training["Training Pipeline\n(train)"]
        ModelBuilder --> Training
        Optimizer --> Training
        DeviceUtils --> Training
        Logger <--> Training
        Training --> ResultsAggregation["Results Aggregation\n(agg_runs)"]
    end
    
    subgraph "Model Components"
        ModelBuilder --> GNNLayers["GNN Layers\n(GeneralLayer, GCNConv, etc.)"]
        ModelBuilder --> GNNModels["GNN Models\n(GNN)"]
        ModelBuilder --> Pooling["Pooling\n(GlobalPooling)"]
        ModelBuilder --> Heads["GNN Heads\n(GNNNodeHead, GNNEdgeHead, etc.)"]
        ModelBuilder --> FeatureEncoding["Feature Encoding"]
    end
    
    subgraph "Experiment Management"
        Scripts["Shell Scripts\n(run_batch.sh, parallel.sh)"] --> Config
        Scripts --> BatchExecution["Batch Execution\n(configs_gen.py)"]
        BatchExecution --> Config
    end
```

Sources: [README.md:8-13](), [README.md:195-225]()

## Key Features

### 1. Modularized GNN Pipeline

GraphGym implements a highly modular pipeline covering all aspects of GNN experimentation:

| Component | Description | Example Implementations |
|-----------|-------------|------------------------|
| Data | Loading and processing graph datasets | PyG datasets, OGB, custom loaders |
| Model | Building blocks for GNN implementation | GNN layers, stages, heads, pooling methods |
| Tasks | Different graph machine learning tasks | Node/edge/graph-level prediction |
| Evaluation | Performance metrics and visualization | Accuracy, ROC AUC, automated result analysis |

Sources: [README.md:8-13]()

### 2. Reproducible Experiment Configuration

Each experiment is fully described by a configuration file:

- YAML format specifies all experiment parameters
- Unspecified parameters use defaults from `graphgym/config.py`
- Configuration objects accessible throughout the system
- Grid search files enable systematic parameter exploration

```mermaid
flowchart LR
    subgraph "Configuration System"
        config["Config Files (.yaml)"]
        grid["Grid Files (.txt)"]
        configs_gen["configs_gen.py"]
        
        grid --> configs_gen
        config --> configs_gen
        configs_gen --> experiment_configs["Generated Config Files"]
    end
    
    subgraph "Execution Pipeline"
        parallel["parallel.sh"]
        main["main.py/main_pyg.py"]
        
        experiment_configs --> parallel
        parallel --> main
        main --> train["train()"]
        train --> results["Results"]
    end
```

Sources: [README.md:15-16](), [README.md:200-225]()

### 3. Scalable Experiment Management

GraphGym includes tools for managing large batches of experiments:

- Parallel execution with controlled concurrency using `parallel.sh`
- Automatic aggregation of results across random seeds
- Summary statistics and comparative visualizations
- Integration with external analysis tools

Sources: [README.md:18-20](), [README.md:257-276]()

### 4. Component Registration System

The registration system enables users to easily extend GraphGym with custom components:

```mermaid
graph TD
    subgraph "Registration System"
        layer_dict["layer_dict"]
        network_dict["network_dict"]
        loss_dict["loss_dict"]
        stage_dict["stage_dict"]
        train_dict["train_dict"]
        optimizer_dict["optimizer_dict"]
        
        register_layer["register_layer()"]
        register_network["register_network()"]
        register_loss["register_loss()"]
        register_stage["register_stage()"]
        register_train["register_train()"]
        register_optimizer["register_optimizer()"]
        
        register_layer --> layer_dict
        register_network --> network_dict
        register_loss --> loss_dict
        register_stage --> stage_dict
        register_train --> train_dict
        register_optimizer --> optimizer_dict
    end
    
    subgraph "User Extensions"
        contrib["graphgym/contrib/"]
        contrib --> custom_layer["Custom Layer"]
        contrib --> custom_network["Custom Network"]
        contrib --> custom_loss["Custom Loss"]
        contrib --> custom_stage["Custom Stage"]
        contrib --> custom_train["Custom Training"]
        contrib --> custom_optimizer["Custom Optimizer"]
        
        custom_layer --> register_layer
        custom_network --> register_network
        custom_loss --> register_loss
        custom_stage --> register_stage
        custom_train --> register_train
        custom_optimizer --> register_optimizer
    end
    
    subgraph "Framework Usage"
        layer_dict --> create_model["create_model()"]
        network_dict --> create_model
        loss_dict --> compute_loss["compute_loss()"]
        stage_dict --> create_model
        train_dict --> train_module["train()"]
        optimizer_dict --> create_optimizer["create_optimizer()"]
    end
```

Customizable components include:

| Component Type | Purpose | Directory |
|----------------|---------|-----------|
| Activation | Custom activation functions | `graphgym/contrib/act/` |
| Configuration | Additional configuration fields | `graphgym/contrib/config/` |
| Feature augmentation | Methods for feature enhancement | `graphgym/contrib/feature_augment/` |
| Feature encoder | Feature transformation methods | `graphgym/contrib/feature_encoder/` |
| GNN head | Task-specific prediction components | `graphgym/contrib/head/` |
| GNN layer | Graph convolution implementations | `graphgym/contrib/layer/` |
| Data loader | Custom dataset loading | `graphgym/contrib/loader/` |
| Loss function | Task-specific loss functions | `graphgym/contrib/loss/` |
| GNN network | Overall network architectures | `graphgym/contrib/network/` |
| Optimizer | Custom optimization algorithms | `graphgym/contrib/optimizer/` |
| Pooling | Global graph pooling methods | `graphgym/contrib/pooling/` |
| GNN stage | Layer organization structures | `graphgym/contrib/stage/` |
| Training | Custom training procedures | `graphgym/contrib/train/` |
| Transformation | Data transformation methods | `graphgym/contrib/transform/` |

Sources: [README.md:22-25](), [README.md:292-315]()

## GNN Model Architecture

GraphGym uses a modular approach to construct GNN models. The typical architecture follows this pattern:

```mermaid
classDiagram
    class GNN {
        +preprocess
        +layers_pre_mp
        +mp
        +post_mp
        +forward(batch)
    }
    
    class GNNStackStage {
        +layers
        +forward(batch)
    }
    
    class GNNSkipStage {
        +blocks
        +forward(batch)
    }
    
    class GNNLayer {
        +dim_in
        +dim_out
        +has_act
        +has_norm
        +forward(batch)
    }
    
    class GeneralLayer {
        +layer
        +post_layer
        +forward(batch)
    }
    
    class MessagePassing {
        +propagate()
        +message()
        +update()
    }
    
    GNN *-- GNNStackStage : contains
    GNN *-- GNNSkipStage : contains
    GNNStackStage *-- GNNLayer : contains
    GNNSkipStage *-- GNNLayer : contains
    GNNLayer <|-- GeneralLayer
    MessagePassing <|-- GeneralLayer
```

The architecture consists of:

1. **Preprocessing**: Initial feature transformation
2. **Pre-Message Passing**: Feature encoding before message passing
3. **Message Passing**: Core GNN convolution operations
4. **Post-Message Passing**: Final transformations and prediction heads

For more details on the GNN architecture, see [GNN Architecture](#3).

Sources: [README.md:54-56]()

## Integration with Graph Libraries

GraphGym supports multiple backend libraries:

1. **DeepSNAP** (default): A flexible graph library built on NetworkX
2. **PyTorch Geometric** (PyG): Efficient GNN operations with a native PyG backend

The PyG backend can be used by running:
```bash
bash run_single_pyg.sh  # for single experiment
bash run_batch_pyg.sh   # for batch experiments
```

GraphGym also integrates with:
- **Open Graph Benchmark** (OGB): For standardized GNN benchmarking
- **TensorboardX**: For experiment monitoring and visualization
- **Analysis tools**: For result aggregation and visualization

Sources: [README.md:29-34](), [README.md:192-193](), [setup.py:17-25]()

## Notable Use Cases

GraphGym has been used in several significant research projects:

1. **Design Space for Graph Neural Networks** (NeurIPS 2020): Systematically evaluated over 10 million GNN design choices
2. **Identity-aware Graph Neural Networks** (AAAI 2021): Extended GNNs to capture structural identities
3. **Relational Multi-Task Learning** (ICLR 2022): Modeling relations between data and tasks
4. **ROLAND** (KDD 2022): Graph learning framework for dynamic graphs

Sources: [README.md:36-41](), [README.md:324-384]()

## Summary

GraphGym provides a comprehensive platform for GNN research and development with a focus on reproducibility, modularity, and scalability. Its design makes it suitable for users ranging from beginners to advanced researchers, and its extensible architecture enables continuous innovation in GNN design.

For detailed information on specific components and how to use them, please refer to the corresponding sections in this wiki.

Sources: [README.md:44-88]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document provides step-by-step instructions for installing and setting up GraphGym, a platform for designing and evaluating Graph Neural Networks (GNN). For information about basic usage after installation, see [Basic Usage](#1.2).

## Overview

GraphGym requires several key dependencies, including PyTorch and PyTorch Geometric, which must be installed in a specific sequence. This guide walks through the complete installation process and includes instructions for testing your installation.

```mermaid
flowchart TD
    subgraph "GraphGym Dependencies"
        PyTorch["PyTorch (>=1.4.0)"]
        PyG["PyTorch Geometric"]
        PyGDeps["PyG Dependencies
        - torch-scatter
        - torch-sparse
        - torch-cluster
        - torch-spline-conv"]
        CoreDeps["Core Dependencies
        - yacs
        - tensorboardx
        - networkx
        - numpy
        - deepsnap
        - ogb"]
        OptDeps["Optional Dependencies
        - pandas
        - scipy
        - scikit-learn
        - matplotlib
        - seaborn
        - notebook"]
        
        Python["Python 3.6+"] --> PyTorch
        Python --> PyGDeps
        PyTorch --> PyG
        PyGDeps --> PyG
        PyG --> GraphGym["GraphGym"]
        CoreDeps --> GraphGym
        OptDeps -.-> GraphGym
    end
```

Sources: [README.md:93-141](). [setup.py:6-33]()

## System Requirements

Before installing GraphGym, ensure your system meets the following requirements:

- **Operating System**: Linux (recommended)
- **Python**: Version 3.6 or higher (3.7 recommended)
- **Hardware**: CPU or NVIDIA GPU (recommended for larger experiments)

Sources: [README.md:96-98]()

## Installation Process

```mermaid
flowchart LR
    subgraph "Installation Steps"
        direction TB
        A["1. Set up Python Environment"] --> B["2. Install PyTorch"]
        B --> C["3. Install PyTorch Geometric"]
        C --> D["4. Install GraphGym"]
        D --> E["5. Test Installation"]
    end
```

### 1. Setting up a Python Environment

Creating a dedicated Python environment for GraphGym is recommended to avoid conflicts with other packages.

```bash
conda create -n graphgym python=3.7
source activate graphgym
```

Sources: [README.md:101-107]()

### 2. Installing PyTorch

GraphGym has been verified with PyTorch 1.8.0, but should work with PyTorch 1.4.0 or newer. Choose the appropriate CUDA version based on your GPU:

```bash
# CUDA versions: cpu, cu92, cu101, cu102, cu111
pip install torch==1.8.0+cu101 -f https://download.pytorch.org/whl/torch_stable.html
```

For systems without a GPU, use the CPU version:

```bash
pip install torch==1.8.0+cpu -f https://download.pytorch.org/whl/torch_stable.html
```

Sources: [README.md:109-115]()

### 3. Installing PyTorch Geometric

PyTorch Geometric (PyG) is a key dependency for GraphGym. Installation requires several related packages which must be installed with specific versions matching your PyTorch and CUDA versions:

```bash
# Set variables for your CUDA and PyTorch versions
CUDA=cu101  # Options: cpu, cu92, cu101, cu102, cu111
TORCH=1.8.0  # Options: 1.4.0, 1.5.0, 1.6.0, 1.7.0, 1.8.0

# Install PyG dependencies
pip install torch-scatter -f https://pytorch-geometric.com/whl/torch-${TORCH}+${CUDA}.html
pip install torch-sparse -f https://pytorch-geometric.com/whl/torch-${TORCH}+${CUDA}.html
pip install torch-cluster -f https://pytorch-geometric.com/whl/torch-${TORCH}+${CUDA}.html
pip install torch-spline-conv -f https://pytorch-geometric.com/whl/torch-${TORCH}+${CUDA}.html

# Install PyG
pip install torch-geometric
```

Sources: [README.md:117-130]()

### 4. Installing GraphGym

You can install GraphGym in one of two ways:

#### Option 1: Install from PyPI (stable version)

```bash
pip install graphgym
```

#### Option 2: Install from source (latest version)

```bash
git clone https://github.com/snap-stanford/GraphGym
cd GraphGym
pip install -r requirements.txt
pip install -e .  # Install in development mode
```

Installing from source is recommended for users who want to extend GraphGym with custom modules or contribute to the codebase.

Sources: [README.md:132-141](), [setup.py:6-33](), [requirements.txt:1-13]()

## Testing Your Installation

GraphGym provides scripts to verify that your installation is working correctly. These tests will run simple GNN experiments on included datasets.

### Test 1: Single Experiment

Run a test GNN experiment using the provided script:

```bash
cd run
bash run_single.sh
```

This script runs a node classification experiment on the Cora dataset using the configuration in `configs/example.yaml`. Results will be saved in `run/results/example/`.

### Test 2: Batch Experiments

To test running multiple experiments in parallel:

```bash
cd run
bash run_batch.sh
```

This script runs a batch of 96 different GNN models on two graph classification datasets, as specified in `configs/example.yaml` and `grids/example.txt`. Results will be saved in `run/results/example_grid_example/`.

### Test 3: CPU Backend (Optional)

To test GraphGym with CPU backend:

```bash
cd run
bash run_single_cpu.sh
```

### Test 4: PyG Backend (Optional)

To test GraphGym with PyTorch Geometric backend:

```bash
cd run
bash run_single_pyg.sh
```

Sources: [README.md:144-188]()

## Understanding the Installation Components

```mermaid
flowchart TD
    subgraph "GraphGym Architecture"
        Config["Configuration System
        (YAML files)"]
        ModelBuilder["Model Builder
        (create_model())"]
        Loader["Data Loader
        (load_dataset())"]
        GNN["GNN Models 
        (GNN class)"]
        Training["Training Pipeline
        (train())"]
        Results["Results Aggregation
        (agg_runs())"]
        
        Config --> ModelBuilder
        Config --> Loader
        Config --> Training
        ModelBuilder --> GNN
        GNN --> Training
        Loader --> Training
        Training --> Results
    end
```

GraphGym's installation sets up a comprehensive framework where each component has specific dependencies:

| Component | Key Files | Dependencies |
|-----------|-----------|--------------|
| Configuration System | `graphgym/config.py` | yacs |
| Model Builder | `graphgym/models/gnn.py` | torch, torch-geometric |
| Data Loader | `graphgym/loader.py` | deepsnap, ogb, networkx |
| Training Pipeline | `graphgym/train.py` | torch, tensorboardx |
| Results Aggregation | `graphgym/agg_runs.py` | pandas, numpy |

Sources: [README.md:9-20](), [setup.py:17-26](), [requirements.txt:1-13]()

## Troubleshooting Common Issues

### CUDA Version Mismatches

If you encounter errors related to CUDA versions, ensure that:
1. Your PyTorch version matches your CUDA toolkit version
2. All PyG dependencies use the same CUDA version
3. Your GPU drivers are up to date

### ImportError for GraphGym Modules

If import errors occur after installation:
1. Verify that you're in the correct conda environment
2. Try reinstalling with `pip install -e .` from the GraphGym directory
3. Check that all dependencies in `requirements.txt` are installed

### Performance Issues

If you experience slow performance:
1. Ensure you're using the GPU version of PyTorch if a GPU is available
2. Check GPU memory usage and reduce batch size if needed
3. Consider using the PyG backend which may be more efficient than the default DeepSNAP backend

Sources: [README.md:178-188]()

## Next Steps

After successful installation, you can begin using GraphGym to design and evaluate GNN models. See [Basic Usage](#1.2) for getting started with GraphGym's features.

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run/main.py](run/main.py)

</details>



This page provides a quick start guide for using GraphGym, a platform for designing and evaluating Graph Neural Networks (GNNs). You'll learn how to run basic experiments, configure models, and understand the results. For installation instructions, see [Installation and Setup](#1.1).

## GraphGym Workflow Overview

GraphGym uses a configuration-driven approach to design and evaluate GNN models. The typical workflow is:

```mermaid
flowchart LR
    subgraph "Experiment Setup"
        config["Configuration Files (.yaml)"] --> mainScript["Main Script (main.py)"]
    end
    
    subgraph "Machine Learning Pipeline"
        mainScript --> dataset["Dataset Creation"]
        dataset --> loader["Data Loader"]
        loader --> model["GNN Model"]
        model --> train["Training Loop"]
        train --> results["Results Analysis"]
    end
```

Sources: [README.md:194-195](), [run/main.py:19-58]()

## Running a Single Experiment

To run a single GNN experiment, GraphGym uses a main script that sets up the entire machine learning pipeline based on a configuration file.

```mermaid
flowchart TD
    subgraph "Single Experiment Execution"
        loadConfig["Load Config"] --> setupEnv["Setup Environment"]
        setupEnv --> createComponents["Create Components"]
        createComponents --> trainModel["Train Model"]
        trainModel --> aggregateResults["Aggregate Results"]
    end
    
    subgraph "Create Components"
        createDataset["create_dataset()"]
        createLoader["create_loader()"]
        createLogger["create_logger()"]
        createModel["create_model()"]
        createOpt["create_optimizer()"]
        createSched["create_scheduler()"]
    end
```

The basic command to run a single experiment is:

```bash
python main.py --cfg configs/example.yaml --repeat 3
```

This runs an experiment using the configuration in `example.yaml` and repeats it with 3 different random seeds.

Sources: [README.md:197-214](), [run/main.py:19-58]()

## Configuration System

GraphGym uses YAML files to fully specify experiments. The configuration system controls all aspects of the experiment, from dataset selection to model architecture.

### Example Configuration

A minimal configuration file might include:

```yaml
# Dataset configuration
dataset:
  name: Cora  # Dataset name
  task: node  # Task type: node, edge, graph

# Model configuration
model:
  type: gnn  # Model type
  layers_pre_mp: 1  # Number of layers before message passing
  layers_mp: 3  # Number of message passing layers
  layers_post_mp: 1  # Number of layers after message passing

# GNN configuration
gnn:
  layer_type: gcnconv  # Type of GNN layer
  dim_inner: 64  # Hidden dimension

# Training configuration
train:
  batch_size: 32  # Batch size
  epochs: 100  # Number of training epochs
```

Unspecified configurations will use default values from `config.py`.

Sources: [README.md:200-207](), [README.md:15-16]()

## Understanding Results

After running an experiment, results are automatically saved in the `results` directory.

```mermaid
flowchart TD
    subgraph "Results Directory Structure"
        results["results/"] --> configDir["{config_name}/"]
        configDir --> seed1["1/ (Seed 1)"]
        configDir --> seed2["2/ (Seed 2)"]
        configDir --> seed3["3/ (Seed 3)"]
        configDir --> agg["agg/ (Aggregated)"]
        
        seed1 --> train1["train/"]
        seed1 --> val1["val/"]
        seed1 --> test1["test/"]
        
        agg --> trainAgg["train/"]
        agg --> valAgg["val/"]
        agg --> testAgg["test/"]
        
        valAgg --> statsJson["stats.json (All Epochs)"]
        valAgg --> bestJson["best.json (Best Epoch)"]
    end
```

Key result files include:
- `stats.json`: Results after each epoch
- `best.json`: Results at the epoch with the highest validation accuracy

Sources: [README.md:216-225]()

## Running Batch Experiments

For systematic exploration of GNN designs, GraphGym supports running batches of experiments through grid search.

```mermaid
flowchart LR
    subgraph "Batch Experiment Pipeline"
        baseConfig["Base Config (.yaml)"] --> configGen["configs_gen.py"]
        gridFile["Grid File (.txt)"] --> configGen
        configGen --> generatedConfigs["Generated Configs"]
        generatedConfigs --> parallelScript["parallel.sh"]
        parallelScript --> experiments["Multiple Experiments"]
        experiments --> aggregatedResults["Aggregated Results"]
    end
```

The process involves:

1. Specify a base configuration file
2. Create a grid file that defines parameter variations
3. Generate multiple configuration files using `configs_gen.py`
4. Run all configurations using `parallel.sh`

Example grid file format:
```
# Format: parameter_name parameter_value1 parameter_value2 ...
gnn.layer_type gcnconv gatconv sageconv
gnn.layers_mp 2 3 4
```

Basic command to run batch experiments:
```bash
# Generate configs
python configs_gen.py --config configs/example.yaml --grid grids/example.txt --out_dir configs

# Run experiments
bash parallel.sh configs/example_grid_example 3 8
```

This runs experiments with all combinations of parameters in the grid file, repeating each 3 times, with 8 concurrent jobs.

Sources: [README.md:226-275]()

## Backend Options

GraphGym supports two backends for handling graph data:

1. **DeepSNAP backend** (default): Uses the DeepSNAP library for graph data representation
2. **PyTorch Geometric (PyG) backend**: Uses PyG's native implementation

```mermaid
flowchart TD
    subgraph "GraphGym Backends"
        config["Configuration"] --> backendChoice{"Backend Selection"}
        backendChoice -->|"Default"| deepsnap["DeepSNAP Backend"]
        backendChoice -->|"cfg.pyg.use_pyg = True"| pyg["PyG Backend"]
    end
    
    subgraph "Backend Differences"
        deepsnap --> dsBenefits["+ Full GraphGym feature support\n+ Custom dataset splitting"]
        pyg --> pygBenefits["+ More efficient\n+ Native PyG datasets\n+ OGB dataset support"]
    end
```

To use the PyG backend, you can run:
```bash
# Single experiment with PyG backend
bash run_single_pyg.sh

# Batch experiments with PyG backend
bash run_batch_pyg.sh
```

Sources: [README.md:177-188]()

## Example Workflow

Below is a complete example workflow for running a node classification experiment on the Cora dataset:

1. Create a configuration file `configs/my_experiment.yaml`:
   ```yaml
   dataset:
     name: Cora
     task: node
   model:
     type: gnn
   gnn:
     layer_type: gcnconv
     layers_mp: 3
     dim_inner: 64
   train:
     epochs: 200
     batch_size: 32
   ```

2. Run the experiment:
   ```bash
   cd run
   python main.py --cfg configs/my_experiment.yaml --repeat 3
   ```

3. View the results in `run/results/my_experiment/agg/val/best.json`

Sources: [README.md:144-153](), [run/main.py:19-58]()

## Analyzing Results

GraphGym provides tools to analyze experiment results:

```mermaid
flowchart LR
    subgraph "Results Analysis"
        results["Experiment Results"] --> analysis["analysis/example.ipynb"]
        analysis --> visualizations["Visualizations"]
        analysis --> metrics["Performance Metrics"]
        analysis --> insights["Design Insights"]
    end
```

After running experiments, you can use the Jupyter notebook `analysis/example.ipynb` to automatically generate visualizations and comparisons of model performance.

Sources: [README.md:281-288]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [graphgym/config.py](graphgym/config.py)

</details>



The Configuration System in GraphGym is the central mechanism that controls all aspects of experiments. It provides a standardized way to configure, save, load, and validate settings for Graph Neural Network experiments. This document explains how the configuration system works, its structure, and how to use it effectively.

## Overview

GraphGym's configuration system is built on the YACS (Yet Another Configuration System) library and centers around a global configuration object that holds all experiment parameters. This design enables reproducible experiments where each experiment is fully described by a configuration file.

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        yaml["YAML Files (.yaml)"] 
        cmd["Command Line Arguments"]
        defaults["Default Values"]
    end
    
    subgraph "Configuration Processing"
        parser["Configuration Parser"]
        validate["Validation & Post-processing"]
    end
    
    subgraph "Global Config"
        cfg["Global cfg Object"]
    end
    
    subgraph "Experiment Components"
        model["Model Builder"]
        dataset["Data Loader"]
        train["Training Pipeline"]
        optimizer["Optimizer Setup"]
        output["Output Directory"]
    end
    
    yaml --> parser
    cmd --> parser
    defaults --> cfg
    
    parser --> cfg
    cfg --> validate
    validate --> cfg
    
    cfg --> model
    cfg --> dataset
    cfg --> train
    cfg --> optimizer
    cfg --> output
```

Sources: [graphgym/config.py:9-18](), [graphgym/config.py:508-519]()

## Configuration Structure

The configuration is hierarchically organized into sections, each controlling a specific aspect of the experiment. Each section is represented as a CfgNode object with its own set of parameters.

```mermaid
classDiagram
    class CfgNode {
        +merge_from_file()
        +merge_from_list()
        +dump()
    }
    
    class cfg {
        +device: str
        +out_dir: str
        +seed: int
        +print: str
        +custom_metrics: list
    }
    
    class share {
        +dim_in: int
        +dim_out: int
        +num_splits: int
    }
    
    class dataset {
        +name: str
        +format: str
        +task: str
        +dir: str
        +transform: str
    }
    
    class train {
        +batch_size: int
        +eval_period: int
        +mode: str
    }
    
    class model {
        +type: str
        +loss_fun: str
        +graph_pooling: str
    }
    
    class gnn {
        +layers_pre_mp: int
        +layers_mp: int
        +layers_post_mp: int
        +dim_inner: int
        +layer_type: str
    }
    
    class optim {
        +optimizer: str
        +base_lr: float
        +max_epoch: int
    }
    
    CfgNode <|-- cfg
    cfg *-- share
    cfg *-- dataset
    cfg *-- train
    cfg *-- model
    cfg *-- gnn
    cfg *-- optim
```

Sources: [graphgym/config.py:31-461]()

### Key Configuration Sections

| Section | Purpose | Key Parameters |
|---------|---------|----------------|
| Basic Options | Core settings | `device`, `out_dir`, `seed`, `print` |
| `cfg.share` | Shared variables | `dim_in`, `dim_out` (set automatically) |
| `cfg.dataset` | Dataset configuration | `name`, `format`, `task`, `dir` |
| `cfg.train` | Training settings | `batch_size`, `eval_period`, `mode` |
| `cfg.val` | Validation settings | `sampler`, `node_per_graph` |
| `cfg.model` | Model settings | `type`, `loss_fun`, `graph_pooling` |
| `cfg.gnn` | GNN architecture | `layers_mp`, `dim_inner`, `layer_type` |
| `cfg.optim` | Optimization settings | `optimizer`, `base_lr`, `max_epoch` |
| `cfg.bn` | Batch normalization | `eps`, `mom` |
| `cfg.mem` | Memory options | `inplace` |

Sources: [graphgym/config.py:31-461]()

## Working with Configurations

### Default Configuration

GraphGym provides default values for all configuration parameters through the `set_cfg` function. These defaults are applied when initializing the global configuration object.

Sources: [graphgym/config.py:18-464](), [graphgym/config.py:606-607]()

### Loading Configuration Files

Configuration files are written in YAML format and loaded using the `load_cfg` function:

```mermaid
flowchart LR
    yaml["YAML File (.yaml)"]
    args["Command Line Arguments"]
    load["load_cfg()"]
    cfg["Global cfg Object"]
    assert["assert_cfg()"]
    
    yaml --> load
    args --> load
    load --> cfg
    cfg --> assert
    assert --> cfg
```

Sources: [graphgym/config.py:508-519]()

#### Example YAML Configuration

YAML configuration files specify the parameters for an experiment. Parameters not specified in the YAML file use their default values from `set_cfg()`.

Sources: [graphgym/config.py:17-24](), [README.md:148-149]()

### Saving Configurations

Configurations are automatically saved to the output directory using `dump_cfg`. This ensures reproducibility by storing the exact configuration used for an experiment.

Sources: [graphgym/config.py:493-506]()

### Configuration Validation

The `assert_cfg` function performs validation and post-processing on configurations, ensuring they are consistent and appropriate for the specified task. For example:

- For classification tasks, it ensures the appropriate loss function is used
- For regression tasks, it sets the correct loss function
- For graph-level tasks, it sets `transductive` to False

Sources: [graphgym/config.py:467-491]()

## Directory Structure for Experiments

The configuration system manages output directories for experiments based on the configuration name and random seed:

```mermaid
flowchart TD
    subgraph "Output Directory Structure"
        out_dir["out_dir (Base Directory)"]
        config_dir["config_name (Experiment Directory)"]
        seed_dirs["seed_1, seed_2, ... (Run Directories)"]
        agg["agg (Aggregated Results)"]
        
        out_dir --> config_dir
        config_dir --> seed_dirs
        config_dir --> agg
        
        seed_dirs --> train["train (Training Results)"]
        seed_dirs --> val["val (Validation Results)"]
        seed_dirs --> test["test (Test Results)"]
        
        agg --> agg_train["train (Aggregated Training)"]
        agg --> agg_val["val (Aggregated Validation)"]
        agg --> agg_test["test (Aggregated Test)"]
    end
```

Sources: [graphgym/config.py:542-575](), [README.md:218-225]()

## Batch Experiment Configuration

GraphGym supports running batches of experiments with grid searches over configuration parameters:

```mermaid
flowchart TD
    subgraph "Batch Experiment Configuration"
        base_config["Base Config (.yaml)"]
        grid_file["Grid Search File (.txt)"]
        config_gen["configs_gen.py"]
        
        base_config --> config_gen
        grid_file --> config_gen
        
        config_gen --> generated["Generated Config Files"]
        generated --> parallel["parallel.sh (Executor)"]
        
        parallel --> exp1["Experiment 1"]
        parallel --> exp2["Experiment 2"]
        parallel --> expN["Experiment N"]
    end
```

Sources: [README.md:155-162](), [README.md:242-262]()

## Configuration Extensions

The configuration system is extensible, allowing custom modules to register their own configuration parameters:

```mermaid
flowchart LR
    subgraph "Configuration Registration"
        contrib["graphgym/contrib/config/"]
        register["register.config_dict"]
        cfg["Global cfg Object"]
        
        contrib -- "register_config()" --> register
        register -- "Apply registered configs" --> cfg
    end
```

Sources: [graphgym/config.py:462-464](), [graphgym/config.py:609-614](), [README.md:312-314]()

## Configuration Decorator

GraphGym provides a handy `from_config` decorator that automatically injects configuration values into function arguments:

```mermaid
flowchart LR
    subgraph "from_config Decorator"
        func["Function or Class"]
        decorator["@from_config"]
        cfg["Configuration"]
        params["Function Parameters"]
        
        decorator --> func
        cfg --> params
        params --> func
    end
```

Sources: [graphgym/config.py:578-602]()

## Conclusion

The Configuration System is at the heart of GraphGym, enabling reproducible research by fully specifying experiments through configuration files. This system makes it easy to:

1. Create standardized experiments with clear parameter definitions
2. Run large-scale grid searches over the design space of GNNs
3. Ensure experiment reproducibility by saving and loading configurations
4. Extend with custom parameters for new modules

For information about how to use the configuration system to define experiments, see [Basic Usage](#1.2).

---

# Page: Configuration Object

# Configuration Object

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphgym/config.py](graphgym/config.py)

</details>



This document details the central configuration object in GraphGym - a powerful, hierarchical configuration system that controls all aspects of the framework. The configuration object (`cfg`) serves as the single source of truth for experiment settings, from dataset selection to model architecture and training parameters.

For information about configuration files and how to create them, see [Configuration Files](#2.2). For details on running grid searches with configurations, see [Grid Search](#2.3).

## Overview

GraphGym uses a hierarchical configuration object based on YACS (Yet Another Configuration System) that allows for flexible experiment design. The configuration object is globally accessible and provides a centralized way to manage all settings used throughout the framework.

```mermaid
graph TD
    subgraph "Configuration System"
        cfg["cfg (CN)"] --> basic["Basic Settings\n(device, seed, etc.)"]
        cfg --> dataset["Dataset Settings\n(name, task, etc.)"]
        cfg --> model["Model Settings\n(type, loss, etc.)"]
        cfg --> gnn["GNN Settings\n(layers, dim, etc.)"]
        cfg --> train["Training Settings\n(batch_size, eval_period, etc.)"]
        cfg --> val["Validation Settings\n(sampler, etc.)"]
        cfg --> optim["Optimizer Settings\n(optimizer, lr, etc.)"]
        cfg --> bn["BatchNorm Settings\n(eps, momentum)"]
        cfg --> mem["Memory Settings\n(inplace)"]
        cfg --> share["Shared Variables\n(dim_in, dim_out, etc.)"]
    end
```

Sources: [graphgym/config.py:10-15](), [graphgym/config.py:31-460]()

## Configuration Life Cycle

The configuration object follows a specific lifecycle from initialization to usage in various components of GraphGym:

```mermaid
flowchart LR
    init["Initialize Default Config\nset_cfg()"] --> load["Load User Config\nload_cfg()"]
    load --> validate["Validate Config\nassert_cfg()"]
    validate --> save["Save Config\ndump_cfg()"]
    save --> use["Use in Framework\n(model, dataset, etc.)"]
    
    subgraph "Extension Points"
        extend["Register Custom Config\nregister.config_dict"]
        extend --> init
    end
```

Sources: [graphgym/config.py:18-27](), [graphgym/config.py:467-490](), [graphgym/config.py:493-506](), [graphgym/config.py:508-519]()

## Configuration Structure

The configuration object is organized hierarchically with main sections dedicated to different aspects of the framework. Each section contains related parameters and settings.

| Section     | Purpose                                       | Example Parameters                            |
|-------------|-----------------------------------------------|----------------------------------------------|
| `basic`     | Basic framework settings                      | `device`, `seed`, `out_dir`                   |
| `dataset`   | Dataset loading and processing                | `name`, `task`, `split`                      |
| `train`     | Training pipeline settings                    | `batch_size`, `eval_period`, `mode`           |
| `val`       | Validation settings                           | `sampler`, `node_per_graph`                   |
| `model`     | Model type and loss function                  | `type`, `loss_fun`, `graph_pooling`           |
| `gnn`       | GNN architecture settings                     | `layers_mp`, `dim_inner`, `layer_type`        |
| `optim`     | Optimization settings                         | `optimizer`, `base_lr`, `weight_decay`        |
| `bn`        | Batch normalization settings                  | `eps`, `mom`                                  |
| `mem`       | Memory optimization                           | `inplace`                                     |
| `share`     | Dynamically set shared variables              | `dim_in`, `dim_out`, `num_splits`             |

Sources: [graphgym/config.py:31-460]()

## Configuration Initialization

The configuration object is initialized with sensible defaults through the `set_cfg` function. This establishes baseline settings that can be later overridden by user configurations.

```mermaid
classDiagram
    class CN {
        +merge_from_file(file)
        +merge_from_list(opts)
        +dump(stream)
    }
    
    class cfg {
        +device: str
        +out_dir: str
        +seed: int
        +dataset: CN
        +train: CN
        +model: CN
        +gnn: CN
        +optim: CN
        +bn: CN
        +mem: CN
        +share: CN
    }
    
    CN <|-- cfg
```

Sources: [graphgym/config.py:10-15](), [graphgym/config.py:18-464]()

## Key Configuration Sections

### Basic Settings

These settings control fundamental aspects of the framework:

- `device`: Computing device (`'cpu'`, `'cuda:0'`, or `'auto'`)
- `out_dir`: Directory for saving results
- `seed`: Random seed for reproducibility
- `num_threads`: Maximum number of PyTorch threads

### Dataset Configuration

The `dataset` section controls data loading and preprocessing:

- `name`: Dataset name (e.g., `'Cora'`)
- `format`: Dataset format (`'PyG'` or `'NetworkX'`)
- `task`: Task type (`'node'`, `'edge'`, `'graph'`, or `'link_pred'`)
- `task_type`: Type of prediction task (`'classification'`, `'regression'`)
- `transductive`: Whether the task is transductive or inductive
- `split`: Dataset split ratios (e.g., `[0.8, 0.1, 0.1]` for train/val/test)

### GNN Configuration

The `gnn` section defines the GNN architecture:

- `layers_pre_mp`: Number of layers before message passing
- `layers_mp`: Number of message passing layers
- `layers_post_mp`: Number of layers after message passing
- `dim_inner`: Hidden layer dimension
- `layer_type`: Type of graph convolution layer
- `stage_type`: How layers are connected (`'stack'`, `'skipsum'`, `'skipconcat'`)
- `batchnorm`: Whether to use batch normalization
- `act`: Activation function
- `dropout`: Dropout rate

### Training Configuration

The `train` section controls the training process:

- `mode`: Training pipeline mode
- `batch_size`: Batch size for training
- `eval_period`: Epochs between evaluations
- `ckpt_period`: Epochs between checkpoints
- `auto_resume`: Whether to resume from the latest checkpoint

### Optimizer Configuration

The `optim` section configures optimization:

- `optimizer`: Optimizer type (`'sgd'`, `'adam'`)
- `base_lr`: Base learning rate
- `weight_decay`: L2 regularization
- `max_epoch`: Maximum number of training epochs
- `scheduler`: Learning rate scheduler (`'none'`, `'steps'`, `'cos'`)

Sources: [graphgym/config.py:31-460]()

## Shared Variables

The `share` section contains variables that are set dynamically based on the input dataset:

- `dim_in`: Size of input dimension
- `dim_out`: Size of output dimension
- `num_splits`: Number of dataset splits

These values are typically set by dataset loaders and are used by models and other components.

Sources: [graphgym/config.py:85-95]()

## Working with the Configuration Object

### Loading and Modifying Configurations

Configurations are loaded from YAML files and can be overridden by command-line arguments:

```python
# Load configuration
load_cfg(cfg, args)  # Merges from file and command-line arguments
```

### Validating Configurations

The `assert_cfg` function performs validations and adjustments to ensure the configuration is consistent:

```python
assert_cfg(cfg)  # Checks values and makes necessary adjustments
```

This includes checks like ensuring the loss function matches the task type, and adjusting transductive settings for graph tasks.

### Saving Configurations

Configurations are saved to disk for record-keeping:

```python
dump_cfg(cfg)  # Saves the configuration to disk
```

Sources: [graphgym/config.py:467-490](), [graphgym/config.py:493-506](), [graphgym/config.py:508-519]()

## Helper Function: from_config

GraphGym provides a `from_config` decorator that simplifies function and class initialization with configuration objects:

```mermaid
flowchart LR
    function["Original Function/Class\nwith parameters"] --> decorator["@from_config\nDecorator"]
    decorator --> wrapped["Wrapped Function/Class\naccepts cfg"]
    cfg["Configuration Object"] --> wrapped
    wrapped --> result["Function Result"]
```

This decorator allows functions to automatically extract their parameters from a configuration object:

```python
@from_config
def my_function(param1, param2, param3=default):
    # Function body
    pass

# Can be called with:
my_function(cfg=cfg)  # Parameters extracted from cfg
```

Sources: [graphgym/config.py:578-602]()

## Configuration Extension

GraphGym allows extending the configuration system with custom parameters. This is done through the registration system:

```python
# In your extension module
@register.register_config('my_extension')
def register_my_config(cfg):
    """Add custom configuration options."""
    cfg.my_extension = CN()
    cfg.my_extension.param1 = default_value
    cfg.my_extension.param2 = default_value
```

This registers a new configuration section that will be included when the configuration is initialized.

Sources: [graphgym/config.py:462-464](), [graphgym/config.py:610-614]()

## Practical Usage Examples

### Accessing Configuration Values

Configuration values can be accessed using attribute notation:

```python
# Access basic settings
device = cfg.device
seed = cfg.seed

# Access nested settings
dataset_name = cfg.dataset.name
layer_type = cfg.gnn.layer_type
learning_rate = cfg.optim.base_lr
```

### Setting Output Directory

GraphGym provides functions to set up output directories:

```python
set_out_dir(cfg.out_dir, args.cfg_file)  # Sets the experiment output directory
set_run_dir(cfg.out_dir)  # Sets the run-specific output directory
```

Sources: [graphgym/config.py:522-575]()

## Summary

The configuration object is the central control mechanism for GraphGym, providing a unified interface for all settings. It offers:

1. Hierarchical organization of settings by functional area
2. Default values that can be overridden by user configurations
3. Validation to ensure configuration consistency
4. Extension points for custom configurations
5. Helper functions for working with configurations

By understanding and leveraging the configuration object, users can fully control all aspects of the GraphGym framework without changing the codebase.

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [graphgym/config.py](graphgym/config.py)

</details>



This page explains the configuration file system in GraphGym, which provides a reproducible and scalable approach to defining and running GNN experiments. Configuration files are YAML documents that fully describe all aspects of a GraphGym experiment, from dataset selection to model architecture to training parameters. For information about programmatically working with configuration objects, see [Configuration Object](#2.1). For details on using configuration files to run multiple experiments with parameter variations, see [Grid Search](#2.3).

## Configuration File Overview

GraphGym configuration files are the cornerstone of reproducible experimentation in the framework. Each experiment in GraphGym is fully defined by a YAML configuration file, which specifies all parameters needed to reproduce the experiment exactly. This design allows users to easily share, version, and document their experimental setups.

```mermaid
flowchart TD
    subgraph "Configuration System"
        cfg_file["YAML Config File (.yaml)"]
        cfg_obj["Configuration Object (cfg)"]
        experiment["GNN Experiment"]
        
        cfg_file -->|"load_cfg()"| cfg_obj
        cfg_obj -->|"Controls all aspects"| experiment
    end
    
    subgraph "Config Categories"
        basic["Basic Options"]
        dataset["Dataset Options"]
        train["Training Options"]
        val["Validation Options"]
        model["Model Options"]
        gnn["GNN Options"]
        optim["Optimizer Options"]
        bn["Batch Norm Options"]
        mem["Memory Options"]
        
        cfg_obj --- basic
        cfg_obj --- dataset
        cfg_obj --- train
        cfg_obj --- val
        cfg_obj --- model
        cfg_obj --- gnn
        cfg_obj --- optim
        cfg_obj --- bn
        cfg_obj --- mem
    end
```

Sources: [graphgym/config.py:15-27](), [README.md:15-16]()

## File Format and Structure

Configuration files in GraphGym use the YAML format, which provides a human-readable way to represent hierarchical data. GraphGym supports up to two levels of configuration hierarchy, allowing for organized grouping of related parameters.

A basic configuration file has sections corresponding to the main configuration categories in GraphGym:

```
# Basic options
device: auto
out_dir: results

# Dataset options
dataset:
  name: Cora
  format: PyG
  task: node
  
# Training options
train:
  batch_size: 16
  eval_period: 10
  
# Model options
model:
  type: gnn
  loss_fun: cross_entropy
  
# GNN options
gnn:
  layers_mp: 2
  dim_inner: 16
  layer_type: generalconv
  
# Optimizer options
optim:
  optimizer: adam
  base_lr: 0.01
  max_epoch: 200
```

GraphGym's configuration system uses a hierarchical structure with the following main categories:

| Category | Purpose | Examples |
|----------|---------|----------|
| Basic    | General settings for experiments | Device selection, output directory, random seed |
| Dataset  | Dataset loading and processing | Dataset name, format, task type, transformations |
| Train    | Training settings | Batch size, evaluation frequency, checkpoint handling |
| Val      | Validation settings | Validation sampling, data loading strategy |
| Model    | Model architecture | Model type, loss function, specific task settings |
| GNN      | GNN architecture | Layer configuration, activation functions, message passing |
| Optim    | Optimization settings | Optimizer choice, learning rate, scheduler, epochs |
| BN       | Batch normalization | Epsilon, momentum parameters |
| Mem      | Memory optimization | Inplace operations |

Sources: [graphgym/config.py:31-461]()

## Configuration Default Values

GraphGym defines sensible default values for all configuration parameters. These defaults are defined in the `set_cfg` function in `config.py`. Users only need to specify parameters they want to override in their configuration files.

```mermaid
flowchart LR
    YAML["User YAML Config\n(partial)"] -->|"merge_from_file()"| CFG["Complete Config Object\n(cfg)"]
    Defaults["Default Values\nfrom set_cfg()"] -->|"Initialize"| CFG
    CommandLine["Command Line Args\n(--opts)"] -->|"merge_from_list()"| CFG
```

Sources: [graphgym/config.py:18-465](), [graphgym/config.py:508-519]()

## Creating Configuration Files

Creating a configuration file involves setting only the parameters you wish to override from the defaults. GraphGym will automatically populate all unspecified fields with default values.

When modifying existing configuration files or creating new ones, it's important to understand the relationships between different configuration parameters. For example, if `dataset.task_type` is set to 'classification', the `model.loss_fun` should be set to 'cross_entropy', and GraphGym will automatically enforce this if not explicitly set.

Here's a simple example configuration file for a node classification task:

```yaml
# Output directory
out_dir: results/node_classification

# Dataset options
dataset:
  name: Cora
  task: node
  task_type: classification

# Training options
train:
  batch_size: 32
  eval_period: 5

# GNN architecture
gnn:
  layers_mp: 3
  dim_inner: 64
  layer_type: gcnconv
  
# Optimizer options
optim:
  base_lr: 0.005
  max_epoch: 100
```

Sources: [graphgym/config.py:467-490](), [README.md:148-152]()

## Using Configuration Files

To run a single experiment with a configuration file, you use the `main.py` script with the `--cfg` argument:

```bash
python main.py --cfg configs/example.yaml
```

You can also specify multiple runs with different random seeds using the `--repeat` flag:

```bash
python main.py --cfg configs/example.yaml --repeat 3
```

GraphGym will automatically create directories for output files based on the configuration filename and the random seed. For a configuration file named `example.yaml`, the results will be stored in `results/example/` with subdirectories for each random seed.

```mermaid
flowchart TD
    config_file["Config File\nexample.yaml"] -->|"python main.py --cfg"| experiment["Run Experiment"]
    experiment --> results["Results Directory\n(results/example/)"]
    results --> seed1["Seed 0\n(results/example/0/)"]
    results --> seed2["Seed 1\n(results/example/1/)"]
    results --> seed3["Seed 2\n(results/example/2/)"]
    results --> agg["Aggregated Results\n(results/example/agg/)"]
    
    subgraph "Single Seed Directory"
        seed1 --> ckpt["Checkpoints"]
        seed1 --> stats["Statistics"]
        seed1 --> config_copy["Config Copy"]
    end
    
    subgraph "Aggregated Results"
        agg --> train_agg["Train Stats"]
        agg --> val_agg["Validation Stats"]
        agg --> test_agg["Test Stats"]
    end
```

Sources: [README.md:145-154](), [README.md:216-225]()

## Configuration File Handling

GraphGym includes several utility functions for handling configuration files:

1. `load_cfg(cfg, args)` - Loads configuration from a file and command line arguments
2. `assert_cfg(cfg)` - Validates configuration values and performs necessary adjustments
3. `dump_cfg(cfg)` - Saves the configuration to a file for reproducibility
4. `set_out_dir(out_dir, fname)` - Sets up the output directory based on the config filename
5. `set_run_dir(out_dir)` - Sets up the run directory for a specific random seed

When an experiment is run, GraphGym automatically saves a copy of the complete configuration (including all default values) to the output directory. This ensures that experiments can be reproduced exactly, even if the default values in the codebase change over time.

GraphGym also performs validation on configuration files, checking for incompatible settings and adjusting them when necessary. For example, if a graph-level task is specified with transductive learning, GraphGym will automatically switch to inductive learning and log a warning.

Sources: [graphgym/config.py:493-576](), [README.md:224-225]()

## Configuration File Organization

When running multiple experiments, it's good practice to organize configuration files in a structured way. GraphGym suggests keeping configuration files in a dedicated directory, such as `configs/`:

```
configs/
  ├── example.yaml          # Base configuration
  ├── node_classification/
  │   ├── gcn.yaml          # GCN for node classification
  │   └── gat.yaml          # GAT for node classification
  ├── graph_classification/
  │   ├── gcn.yaml          # GCN for graph classification
  │   └── gin.yaml          # GIN for graph classification
  └── link_prediction/
      ├── gcn.yaml          # GCN for link prediction
      └── sage.yaml         # GraphSAGE for link prediction
```

When generating configuration files for batch experiments, GraphGym will create files with names based on the base configuration and grid file, such as `example_grid_example.yaml`.

Sources: [README.md:247-254](), [README.md:266-267]()

## Advanced Configuration

### Extended Configuration Through Registration

GraphGym allows for extending the configuration system with custom configuration fields. Users can register custom configuration sections through the registration system in `graphgym/contrib/config/`.

To register custom configuration options, create a Python function that modifies the configuration object and register it:

```python
import graphgym.register as register

@register.register_config
def custom_cfg(cfg):
    # Add custom configuration fields
    cfg.custom = CN()
    cfg.custom.new_option = 'default_value'
```

These custom configurations will be automatically included in the configuration object.

Sources: [graphgym/config.py:462-464](), [graphgym/config.py:609-614](), [README.md:312-314]()

### Configuration Validation

GraphGym performs automatic validation of configurations through the `assert_cfg` function. This function checks for incompatible settings and makes necessary adjustments:

1. Ensures the task type is valid (node, edge, graph, link_pred)
2. Matches the loss function to the task type (cross_entropy for classification, mse for regression)
3. Enforces inductive learning for graph-level tasks
4. Ensures at least one layer after message passing
5. Sets the default head based on the task type

These validations help prevent common errors and ensure the configuration is internally consistent.

Sources: [graphgym/config.py:467-490]()

## Conclusion

Configuration files are a core component of GraphGym, enabling reproducible and scalable GNN experimentation. By encapsulating all aspects of an experiment in a single YAML file, GraphGym makes it easy to share, document, and reproduce experimental setups.

Understanding how to create and use configuration files is essential for working effectively with GraphGym. For more advanced use cases, see [Grid Search](#2.3) to learn how to run batches of experiments with parameter variations.

---

# Page: Grid Search

# Grid Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run/parallel.sh](run/parallel.sh)
- [run/run_batch.sh](run/run_batch.sh)
- [run/run_batch_pyg.sh](run/run_batch_pyg.sh)

</details>



## Purpose and Scope

This document describes the Grid Search functionality in GraphGym, which is a powerful system for exploring the design space of Graph Neural Networks (GNNs). Grid Search allows users to systematically generate and evaluate hundreds or thousands of GNN model configurations in parallel. This functionality is core to GraphGym's ability to help users discover optimal GNN architectures for specific tasks.

For information about the configuration system that powers grid search, see [Configuration System](#2) and [Configuration Files](#2.2). For analyzing the results of grid search experiments, see [Result Aggregation](#6.3).

## Grid Search Overview

Grid Search in GraphGym enables systematic experimentation by generating multiple model configurations through the combined specification of:

1. A base configuration file (YAML format)
2. A grid file that defines configuration parameters to vary (TXT format)
3. Optional computational budget constraints

```mermaid
flowchart TD
    subgraph "Grid Search System"
        direction TB
        config_file["Base Config File (.yaml)"]
        grid_file["Grid File (.txt)"]
        budget_file["Budget Config (optional)"]
        config_gen["configs_gen.py"]
        
        config_file --> config_gen
        grid_file --> config_gen
        budget_file --> config_gen
        
        config_gen --> config_dir["Generated Configs Directory"]
        config_dir --> parallel["parallel.sh"]
        
        parallel -->|"Runs N jobs simultaneously"| exp1["Experiment 1"]
        parallel --> |"..."| exp2["..."]
        parallel --> |"Runs N jobs simultaneously"| expN["Experiment N"]
        
        exp1 --> results["Results Directory"]
        exp2 --> results
        expN --> results
        
        results --> agg_batch["agg_batch.py"]
        agg_batch --> agg_results["Aggregated Results"]
    end
```

Sources: [README.md:203-268](). [run/run_batch.sh:1-25]()

## Grid File Structure

The grid file defines which configuration parameters to vary in the grid search. Each line in a grid file follows this syntax:

```
[parameter_name] [value1] [value2] ...
```

Where:
- `parameter_name` is a configuration parameter path (e.g., `dataset.name`)
- `value1`, `value2`, etc. are the values to try for that parameter

Example grid file structure:

```
dataset.name cora citeseer pubmed
gnn.layers 2 3 4
gnn.dim_inner 64 128
```

This will generate configurations for all combinations of these parameters (3 datasets × 3 layer counts × 2 inner dimensions = 18 configurations).

Sources: [README.md:240-244]()

## Grid Search Workflow

The grid search workflow involves several steps: configuration generation, parallel execution, and result aggregation.

```mermaid
sequenceDiagram
    participant User
    participant configs_gen as "configs_gen.py"
    participant parallel as "parallel.sh"
    participant main as "main.py / main_pyg.py"
    participant agg_batch as "agg_batch.py"
    
    User->>configs_gen: Provide base config, grid file
    configs_gen->>configs_gen: Generate all config combinations
    configs_gen->>User: Store configs in output directory
    
    User->>parallel: Run with config directory, repeat count, max jobs
    parallel->>main: Launch experiment 1
    parallel->>main: Launch experiment 2
    parallel->>main: ...
    parallel->>main: Launch experiment N
    Note over parallel,main: Runs up to MAX_JOBS experiments in parallel
    
    main->>main: Train and evaluate models
    main->>User: Store results in results directory
    
    User->>agg_batch: Aggregate results across experiments
    agg_batch->>User: Generate CSV files with aggregated metrics
```

Sources: [run/run_batch.sh:1-25](), [run/parallel.sh:1-21]()

## Configuration Generation

The first step in grid search is generating configuration files for all parameter combinations using the `configs_gen.py` script:

```bash
python configs_gen.py --config configs/${CONFIG}.yaml \
  --config_budget configs/${CONFIG}.yaml \
  --grid grids/${GRID}.txt \
  --out_dir configs
```

### Parameters

| Parameter | Description |
|-----------|-------------|
| `--config` | Path to base configuration file |
| `--config_budget` | (Optional) Path to configuration file for computational budget control |
| `--grid` | Path to grid file specifying parameters to vary |
| `--out_dir` | Output directory for generated configurations |

When executed, this script reads the base configuration and grid file, generates all possible combinations of parameters, and creates a configuration file for each combination. The generated files are named based on the base configuration file and include a numerical index.

Sources: [README.md:240-244](), [run/run_batch.sh:8-14]()

## Controlling Computational Budget

GraphGym provides an option to control the computational budget across all experiments in a grid search. This ensures that model comparisons are fair by maintaining similar model sizes across different architectures.

When providing the `--config_budget` parameter, GraphGym automatically adjusts the hidden dimension sizes to maintain approximately equal numbers of trainable parameters across different model architectures.

For example, deeper models will have smaller hidden dimensions than shallower models to maintain a similar parameter count, ensuring that performance differences are due to architectural choices rather than model capacity.

Sources: [README.md:234-239]()

## Parallel Execution

After generating configuration files, the `parallel.sh` script runs the experiments in parallel:

```bash
bash parallel.sh configs/${CONFIG}_grid_${GRID} $REPEAT $MAX_JOBS
```

### Parameters

| Parameter | Description |
|-----------|-------------|
| `configs/${CONFIG}_grid_${GRID}` | Directory containing generated configurations |
| `$REPEAT` | Number of times to repeat each experiment with different random seeds |
| `$MAX_JOBS` | Maximum number of jobs to run in parallel |

```mermaid
flowchart LR
    subgraph "parallel.sh"
        direction TB
        init["Initialize job counter"]
        loop["For each config file"]
        check["Check if at max jobs"]
        launch["Launch job"]
        wait["Wait for a job to finish"]
        incr["Increment job counter"]
        
        init --> loop
        loop --> check
        check --> |"Jobs < MAX_JOBS"| launch
        check --> |"Jobs >= MAX_JOBS"| wait
        wait --> launch
        launch --> incr
        incr --> loop
    end
```

The script creates a job for each configuration file and manages parallel execution based on the `MAX_JOBS` parameter. It uses the trap command to ensure all jobs are properly terminated if the script is interrupted.

Sources: [run/parallel.sh:1-21](), [README.md:262-266]()

## Result Aggregation

After running all experiments, results are aggregated using the `agg_batch.py` script:

```bash
python agg_batch.py --dir results/${CONFIG}_grid_${GRID}
```

This script processes the results of all experiments and generates aggregated statistics, including:

1. `val.csv`: Validation metrics for each model at the final epoch
2. `val_best.csv`: Best validation metrics for each model across all epochs
3. `val_best_epoch.csv`: Epoch at which each model achieved its best validation performance
4. `test.csv`: Test metrics for each model at the final epoch (when test set is available)
5. `test_best.csv`: Test metrics for each model at the epoch with best validation performance

These aggregated files make it easy to compare the performance of different model configurations and identify the best architectures for a given task.

Sources: [README.md:267-276]()

## Example Grid Search Execution

Below is a complete example of running a grid search experiment:

```bash
# Define experiment parameters
CONFIG=example
GRID=example
REPEAT=3
MAX_JOBS=8

# Generate configurations
python configs_gen.py --config configs/${CONFIG}.yaml \
  --config_budget configs/${CONFIG}.yaml \
  --grid grids/${GRID}.txt \
  --out_dir configs

# Run experiments in parallel
bash parallel.sh configs/${CONFIG}_grid_${GRID} $REPEAT $MAX_JOBS

# Aggregate results
python agg_batch.py --dir results/${CONFIG}_grid_${GRID}
```

This example will:
1. Generate configurations by varying parameters defined in `grids/example.txt` based on `configs/example.yaml`
2. Run each configuration 3 times with different random seeds
3. Run up to 8 experiments in parallel
4. Aggregate results into summary statistics

Sources: [run/run_batch.sh:1-25]()

## Tips for Effective Grid Search

1. **Start small**: Begin with a limited parameter search to ensure your setup works correctly
2. **Prioritize parameters**: Focus on parameters that are likely to have the most impact on performance
3. **Use computational budgeting**: For fair comparisons between architectures with different depths/widths
4. **Repeat experiments**: Use the `--repeat` parameter to run with multiple random seeds for reliable results
5. **Manage resources**: Set `MAX_JOBS` appropriately based on your available computational resources

By following these guidelines, you can effectively explore the GNN design space and identify optimal architectures for your specific graph learning tasks.

---

# Page: GNN Architecture

# GNN Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [graphgym/model_builder.py](graphgym/model_builder.py)
- [graphgym/models/gnn.py](graphgym/models/gnn.py)

</details>



This page provides a comprehensive overview of GraphGym's approach to building graph neural networks (GNNs). It covers the fundamental components, architectural patterns, and design principles used in GraphGym's GNN implementation. For information about configuring GNN models, see [Configuration System](#2), and for details about specific layer types, see [Layer Types](#3.2).

## 1. Architectural Overview

GraphGym implements a highly modular and configurable GNN architecture that follows a multi-level hierarchical design. The architecture is organized into the following key components, from simplest to most complex:

1. **Layers**: Individual graph neural network layers
2. **Blocks**: Collections of layers with skip connections
3. **Stages**: Higher-level structures composed of multiple layers or blocks
4. **Model**: Complete GNN models with preprocessing, message passing, and prediction components

```mermaid
flowchart TD
    subgraph "GNN Model Structure"
        A["GNN"]
        B["Preprocess"]
        C["Pre-MP Layers"]
        D["Message Passing Stage"]
        E["Post-MP Head"]
        
        A --> B
        A --> C
        A --> D
        A --> E
        
        subgraph "Stage Types"
            F["GNNStackStage"]
            G["GNNSkipStage"]
        end
        
        D --> F
        D --> G
        
        subgraph "Block Types"
            H["GNNSkipBlock"]
        end
        
        G --> H
        
        subgraph "Layer Types"
            I["GNNLayer"]
        end
        
        F --> I
        H --> I
    end
```

Sources: [graphgym/models/gnn.py:18-183](), [graphgym/model_builder.py:7-10]()

## 2. Model Building Process

Models in GraphGym are created through the `create_model` function, which uses the configuration system to determine which components to include and how to connect them.

```mermaid
sequenceDiagram
    participant User
    participant create_model as "create_model()"
    participant network_dict as "network_dict"
    participant GNN as "GNN Class"
    participant Layers as "GNN Layers"
    
    User->>create_model: Call with dim_in, dim_out
    create_model->>network_dict: Look up model type
    network_dict-->>create_model: Return GNN class
    create_model->>GNN: Instantiate(dim_in, dim_out)
    GNN->>GNN: Initialize node/edge encoders
    GNN->>GNN: Create preprocess module
    GNN->>GNN: Create pre_mp layers
    GNN->>GNN: Create mp stage
    GNN->>GNN: Create post_mp head
    GNN->>GNN: Apply weight initialization
    GNN-->>create_model: Return initialized model
    create_model-->>User: Return complete model
```

Sources: [graphgym/model_builder.py:13-31]()

## 3. GNN Class Structure

The core of GraphGym's GNN architecture is the `GNN` class, which serves as the main model class for graph neural networks.

```mermaid
classDiagram
    class GNN {
        +preprocess: Preprocess
        +pre_mp: GNNPreMP (optional)
        +mp: GNNStage
        +post_mp: GNNHead
        +node_encoder: NodeEncoder (optional)
        +edge_encoder: EdgeEncoder (optional)
        +forward(batch)
    }
    
    class GNNStage {
        <<interface>>
        +forward(batch)
    }
    
    class GNNStackStage {
        +dim_out: int
        +forward(batch)
    }
    
    class GNNSkipStage {
        +dim_out: int
        +forward(batch)
    }
    
    class GNNSkipBlock {
        +f: nn.Sequential
        +act: activation function
        +forward(batch)
    }
    
    class GNNLayer {
        +forward(batch)
    }
    
    GNN o-- GNNStage
    GNNStage <|-- GNNStackStage
    GNNStage <|-- GNNSkipStage
    GNNSkipStage o-- GNNSkipBlock
    GNNSkipBlock o-- GNNLayer
    GNNStackStage o-- GNNLayer
```

Sources: [graphgym/models/gnn.py:139-183](), [graphgym/models/gnn.py:84-99](), [graphgym/models/gnn.py:102-126](), [graphgym/models/gnn.py:50-80](), [graphgym/models/gnn.py:18-28]()

## 4. GNN Components in Detail

### 4.1 GNN Layer

`GNNLayer` is a wrapper function that creates a generalized GNN layer. It uses the configuration to determine the specific layer type.

```
dim_in (int) → GNNLayer → dim_out (int)
```

Key aspects:
- Configurable layer type via `cfg.gnn.layer_type`
- Optional activation function
- Implemented using `GeneralLayer` which handles various layer types

Sources: [graphgym/models/gnn.py:18-28]()

### 4.2 Pre-Message Passing Layers

The `GNNPreMP` function creates a multi-layer neural network applied before message passing.

```
dim_in (int) → Linear → [Linear → ...]* → dim_out (int)
```

Key aspects:
- Uses `GeneralMultiLayer` to create a sequence of linear layers
- Configured via `cfg.gnn.layers_pre_mp` (number of layers)
- Typically used to transform node features before message passing

Sources: [graphgym/models/gnn.py:31-46]()

### 4.3 GNN Stages

GraphGym implements two main types of GNN stages:

1. **Stack Stage (`GNNStackStage`)**: A simple stage that sequentially applies GNN layers

```
Input → GNNLayer → GNNLayer → ... → GNNLayer → Output
```

2. **Skip Stage (`GNNSkipStage`)**: A stage with skip connections between blocks of layers

```
Input → GNNSkipBlock → GNNSkipBlock → ... → GNNSkipBlock → Output
```

The skip stage type is further specified by `cfg.gnn.stage_type`:
- `skipsum`: Skip connections use element-wise addition
- `skipconcat`: Skip connections use feature concatenation

Sources: [graphgym/models/gnn.py:84-99](), [graphgym/models/gnn.py:102-126]()

### 4.4 GNN Skip Blocks

`GNNSkipBlock` implements a residual/skip connection block for GNNs.

```mermaid
flowchart LR
    A["Input"] --> B["GNNLayers"]
    A --> D{{"Operation"}}
    B --> D
    D --> E["Activation"]
    E --> F["Output"]
    
    subgraph "Skip Connection"
        D
    end
    
    subgraph "GNNLayers"
        B
    end
```

Key aspects:
- Supports two types of skip connections:
  - `skipsum`: Sum the input with the layer output (requires same dimensions)
  - `skipconcat`: Concatenate the input with the layer output
- Applies activation function after skip connection

Sources: [graphgym/models/gnn.py:50-80]()

## 5. Complete GNN Model

The `GNN` class represents a complete GNN model with the following components:

```mermaid
flowchart LR
    A["Input Batch"] --> B["Node/Edge Encoding"]
    B --> C["Preprocess"]
    C --> D["Pre-MP Layers"]
    D --> E["Message Passing"]
    E --> F["Post-MP Head"]
    F --> G["Output"]
    
    subgraph "Optional Components"
        B
        D
    end
    
    subgraph "Core Components"
        C
        E
        F
    end
```

Components in detail:

1. **Node/Edge Encoding**: Optional encoding of integer node/edge features using embeddings
2. **Preprocess**: Feature augmentation and preprocessing
3. **Pre-MP Layers**: Optional feedforward layers before message passing
4. **Message Passing**: Core GNN stage implementing graph message passing
5. **Post-MP Head**: Task-specific prediction head (e.g., for classification, regression)

Sources: [graphgym/models/gnn.py:139-183]()

## 6. Model Building Process

The model building process in GraphGym is implemented in the `create_model` function:

```mermaid
flowchart TD
    A["create_model(dim_in, dim_out)"] --> B{"Get model type\nfrom config"}
    B --> C["Instantiate model\nclass from network_dict"]
    C --> D["Initialize model\ncomponents"]
    D --> E["Transfer model\nto device"]
    E --> F["Return model"]
```

Key aspects:
- Uses a registry pattern with `network_dict` to map model types to implementations
- Handles special cases like binary classification
- Transfers the model to the specified device
- Configurable through the configuration system

Sources: [graphgym/model_builder.py:13-31]()

## 7. Forward Pass

The forward pass in a GNN model follows a simple sequential pattern:

```mermaid
sequenceDiagram
    participant Batch
    participant GNN
    participant NodeEncoder
    participant Preprocess
    participant PreMP
    participant MP
    participant PostMP
    
    Batch->>GNN: forward(batch)
    
    alt Has node encoder
        GNN->>NodeEncoder: forward(batch)
        NodeEncoder-->>GNN: Updated batch
    end
    
    GNN->>Preprocess: forward(batch)
    Preprocess-->>GNN: Updated batch
    
    alt Has pre_mp layers
        GNN->>PreMP: forward(batch)
        PreMP-->>GNN: Updated batch
    end
    
    alt Has mp layers
        GNN->>MP: forward(batch)
        MP-->>GNN: Updated batch
    end
    
    GNN->>PostMP: forward(batch)
    PostMP-->>GNN: Updated batch
    
    GNN-->>Batch: Return updated batch
```

Key aspects:
- Each module in the GNN sequentially processes the batch
- The batch object contains node features, edge features, and other graph data
- Each module updates the batch and passes it to the next module

Sources: [graphgym/models/gnn.py:180-183]()

## 8. Integration with Configuration System

The GNN architecture is highly configurable through GraphGym's configuration system. Key configuration options include:

| Configuration | Description | Impact on GNN Architecture |
|---------------|-------------|----------------------------|
| `cfg.gnn.layer_type` | Type of GNN layer to use | Determines the message passing mechanism |
| `cfg.gnn.layers_pre_mp` | Number of layers before message passing | Controls feature transformation before MP |
| `cfg.gnn.layers_mp` | Number of message passing layers | Depth of the GNN |
| `cfg.gnn.dim_inner` | Inner dimension of GNN layers | Width of the GNN |
| `cfg.gnn.stage_type` | Type of GNN stage | Controls layer connectivity (stack vs. skip) |
| `cfg.gnn.skip_every` | Number of layers in each skip block | Frequency of skip connections |
| `cfg.dataset.task` | Task type | Determines the head component |
| `cfg.dataset.node_encoder` | Whether to use node encoding | Controls feature preprocessing |
| `cfg.dataset.edge_encoder` | Whether to use edge encoding | Controls edge feature preprocessing |

Sources: [graphgym/models/gnn.py:18-28](), [graphgym/models/gnn.py:84-99](), [graphgym/models/gnn.py:102-126](), [graphgym/models/gnn.py:139-183]()

## Summary

GraphGym's GNN architecture provides a flexible and modular framework for building graph neural networks. The architecture follows a hierarchical design with layers, blocks, stages, and complete models. This design allows for easy experimentation with different GNN architectures by configuring the various components through the configuration system.

The architecture supports various GNN design patterns, including:
1. Layer stacking
2. Skip connections (both sum and concatenation-based)
3. Feature preprocessing and transformation
4. Task-specific heads

This flexibility makes GraphGym an ideal platform for researching and developing new GNN architectures.

---

# Page: Message Passing Framework

# Message Passing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphgym/contrib/layer/generalconv.py](graphgym/contrib/layer/generalconv.py)
- [graphgym/contrib/network/example.py](graphgym/contrib/network/example.py)
- [graphgym/contrib/stage/example.py](graphgym/contrib/stage/example.py)
- [graphgym/models/layer.py](graphgym/models/layer.py)
- [graphgym/models/transform.py](graphgym/models/transform.py)

</details>



This document describes the message passing framework in GraphGym, which forms the foundation of how Graph Neural Networks (GNNs) operate on graph-structured data. For information about specific layer types built on this framework, see [Layer Types](#3.2), and for how complete GNN models are structured, see [GNN Models](#3.3).

## Overview of Message Passing

Message passing is the fundamental computational paradigm that powers modern Graph Neural Networks. The core idea is to update node representations by aggregating information from neighboring nodes in an iterative fashion.

```mermaid
flowchart TD
    subgraph "Message Passing Framework"
        direction LR
        A["Node A"] -->|"message"| msg_A_to_B["Message A→B"]
        B["Node B"] -->|"message"| msg_B_to_A["Message B→A"]
        C["Node C"] -->|"message"| msg_C_to_A["Message C→A"]
        
        msg_B_to_A -->|"aggregate"| agg_A["Aggregated Messages to A"]
        msg_C_to_A -->|"aggregate"| agg_A
        
        msg_A_to_B -->|"aggregate"| agg_B["Aggregated Messages to B"]
        
        agg_A -->|"update"| A_new["Updated Node A"]
        agg_B -->|"update"| B_new["Updated Node B"]
    end
```

Sources: [graphgym/contrib/layer/generalconv.py:11-126]()

The message passing process follows these steps:
1. **Message Creation**: Each node computes messages to send to its neighbors
2. **Aggregation**: Messages received by a node are aggregated (e.g., summed, averaged)
3. **Update**: Each node updates its representation based on the aggregated messages

## GraphGym's Message Passing Implementation

GraphGym builds on the message passing architecture from PyTorch Geometric. It implements a flexible framework that allows for different message passing schemes, aggregation functions, and update mechanisms.

```mermaid
classDiagram
    class MessagePassing {
        +propagate(edge_index, x, ...)
        +message()
        +aggregate()
        +update()
    }
    
    class GeneralConvLayer {
        +in_channels
        +out_channels
        +improved
        +cached
        +normalize
        +weight
        +bias
        +forward(x, edge_index, edge_weight, edge_feature)
        +message(x_j, norm, edge_feature)
        +update(aggr_out)
    }
    
    class GeneralEdgeConvLayer {
        +in_channels
        +out_channels
        +improved
        +cached
        +normalize
        +msg_direction
        +linear_msg
        +linear_self
        +bias
        +forward(x, edge_index, edge_weight, edge_feature)
        +message(x_i, x_j, norm, edge_feature)
        +update(aggr_out)
    }
    
    MessagePassing <|-- GeneralConvLayer
    MessagePassing <|-- GeneralEdgeConvLayer
```

Sources: [graphgym/contrib/layer/generalconv.py:12-242]()

### Core Message Passing Classes

GraphGym provides two primary message passing layer implementations:

1. **GeneralConvLayer**: A general graph convolution layer that transforms node features based on neighborhood information.
2. **GeneralEdgeConvLayer**: An extension that also incorporates edge features into the message passing process.

Both implementations extend PyTorch Geometric's `MessagePassing` base class and customize the message and update functions.

## Message Computation

The `message()` method defines how messages are created between nodes. In GraphGym, this can include normalization and integration of edge features:

```mermaid
flowchart LR
    subgraph "Message Computation"
        x_j["Source Node Feature (x_j)"]
        norm["Normalization (optional)"]
        edge_feat["Edge Feature (optional)"]
        
        x_j --> combine["Combine"]
        edge_feat -->|"If present"| combine
        combine --> norm_msg["Apply Normalization"]
        norm -->|"If enabled"| norm_msg
        norm_msg --> msg["Final Message"]
    end
```

Sources: [graphgym/contrib/layer/generalconv.py:111-117](), [graphgym/contrib/layer/generalconv.py:227-233]()

For `GeneralConvLayer`, the message computation is relatively simple:
```python
def message(self, x_j, norm, edge_feature):
    if edge_feature is None:
        return norm.view(-1, 1) * x_j if norm is not None else x_j
    else:
        return norm.view(-1, 1) * (
            x_j + edge_feature) if norm is not None else (x_j + edge_feature)
```

For `GeneralEdgeConvLayer`, the message can incorporate both source and target node features along with edge features:
```python
def message(self, x_i, x_j, norm, edge_feature):
    if self.msg_direction == 'both':
        x_j = torch.cat((x_i, x_j, edge_feature), dim=-1)
    else:
        x_j = torch.cat((x_j, edge_feature), dim=-1)
    x_j = self.linear_msg(x_j)
    return norm.view(-1, 1) * x_j if norm is not None else x_j
```

## Aggregation Functions

The aggregation function determines how messages from multiple neighbors are combined. GraphGym supports several aggregation types through a configuration setting:

| Aggregation Type | Description |
|------------------|-------------|
| `add` | Sum of all incoming messages |
| `mean` | Average of all incoming messages |
| `max` | Element-wise maximum of incoming messages |

The aggregation type is specified in the configuration through `cfg.gnn.agg` and is passed to the `MessagePassing` constructor:

```python
super(GeneralConvLayer, self).__init__(aggr=cfg.gnn.agg, **kwargs)
```

Sources: [graphgym/contrib/layer/generalconv.py:22](), [graphgym/contrib/layer/generalconv.py:139]()

## Update Function

After messages are aggregated, the node features are updated through the `update()` method. In GraphGym, this typically involves applying a bias term if present:

```python
def update(self, aggr_out):
    if self.bias is not None:
        aggr_out = aggr_out + self.bias
    return aggr_out
```

Sources: [graphgym/contrib/layer/generalconv.py:119-122](), [graphgym/contrib/layer/generalconv.py:235-238]()

## Self-Message Handling

A key feature of GraphGym's message passing framework is the handling of "self-messages" - how a node's own features are incorporated with the aggregated neighbor information. This is controlled through the `cfg.gnn.self_msg` configuration:

| Self-Message Mode | Description |
|-------------------|-------------|
| `none` | Only use the aggregated messages |
| `add` | Add the original node features to the messages |
| `concat` | Apply a separate linear transformation to the node's own features and combine |

```mermaid
flowchart LR
    x["Node Feature"] --> W["Weight Matrix"] --> transformed["Transformed Feature"]
    transformed --> propagate["propagate()"]
    propagate --> msg["Aggregated Messages (x_msg)"]
    
    subgraph "self_msg Modes"
        direction TB
        
        none["'none': return x_msg"]
        add["'add': return x_msg + x"]
        concat["'concat': return x_msg + W_self(x)"]
    end
    
    msg --> none
    msg --> add
    x --> add
    msg --> concat
    x -->|"Different weight"| concat
```

Sources: [graphgym/contrib/layer/generalconv.py:74-109](), [graphgym/contrib/layer/generalconv.py:219-225]()

## Normalization Options

GraphGym supports normalization of the adjacency matrix during message passing, which is particularly important for certain GNN designs like GCN. This is controlled through the `cfg.gnn.normalize_adj` setting.

When enabled, the normalization applies a symmetric transformation: 

```
Â = D^(-1/2) A D^(-1/2)
```

where A is the adjacency matrix and D is the degree matrix. This is implemented in the `norm()` method:

Sources: [graphgym/contrib/layer/generalconv.py:50-70](), [graphgym/contrib/layer/generalconv.py:172-191]()

## Edge Features in Message Passing

One of the strengths of GraphGym's message passing framework is its ability to incorporate edge features into the message computation. The `GeneralEdgeConvLayer` is specifically designed for this purpose:

```mermaid
flowchart LR
    x_i["Source Node Feature"]
    x_j["Target Node Feature"]
    edge_feat["Edge Feature"]
    
    subgraph "Message with Edge Features"
        direction TB
        
        single["Single Direction: concat(x_j, edge_feat)"]
        both["Both Direction: concat(x_i, x_j, edge_feat)"]
    end
    
    x_j --> single
    edge_feat --> single
    
    x_i --> both
    x_j --> both
    edge_feat --> both
    
    single --> linear["Linear Transformation"]
    both --> linear
    
    linear --> msg["Final Message"]
```

Sources: [graphgym/contrib/layer/generalconv.py:227-233]()

The direction of message passing is controlled by `cfg.gnn.msg_direction`, which can be:
- `single`: Only uses target node features with edge features
- `both`: Uses both source and target node features with edge features

## Using Message Passing Layers

GraphGym provides convenient wrapper classes for using these message passing layers:

```python
class GeneralConv(nn.Module):
    def __init__(self, dim_in, dim_out, bias=False, **kwargs):
        super(GeneralConv, self).__init__()
        self.model = GeneralConvLayer(dim_in, dim_out, bias=bias)

    def forward(self, batch):
        batch.node_feature = self.model(batch.node_feature, batch.edge_index)
        return batch
```

```python
class GeneralEdgeConv(nn.Module):
    def __init__(self, dim_in, dim_out, bias=False, **kwargs):
        super(GeneralEdgeConv, self).__init__()
        self.model = GeneralEdgeConvLayer(dim_in, dim_out, bias=bias)

    def forward(self, batch):
        batch.node_feature = self.model(batch.node_feature,
                                        batch.edge_index,
                                        edge_feature=batch.edge_feature)
        return batch
```

Sources: [graphgym/models/layer.py:211-230]()

These wrapper classes can be used directly or through the GraphGym registration system, which maps layer names to implementations:

```python
layer_dict = {
    'generalconv': GeneralConv,
    'generaledgeconv': GeneralEdgeConv,
    # ... other layers
}
```

Sources: [graphgym/models/layer.py:248-262]()

## Message Passing in GNN Architectures

Message passing layers are the building blocks of more complex GNN architectures. In GraphGym, these layers are typically organized into stages and then into complete models:

```mermaid
flowchart TD
    subgraph "GNN Architecture"
        direction TB
        
        subgraph "Input Processing"
            input["Input Graph"] --> preprocess["Feature Preprocessing"]
            preprocess --> pre_mp["Pre-Message Passing Layers"]
        end
        
        subgraph "Message Passing"
            mp_layer1["Message Passing Layer 1"]
            mp_layer2["Message Passing Layer 2"]
            mp_layerN["Message Passing Layer N"]
            
            pre_mp --> mp_layer1
            mp_layer1 --> mp_layer2
            mp_layer2 --> mp_layerN
        end
        
        subgraph "Output Processing"
            mp_layerN --> post_mp["Post-Message Passing Layers"]
            post_mp --> output["Output Predictions"]
        end
    end
```

Sources: [graphgym/contrib/stage/example.py:9-25](), [graphgym/contrib/network/example.py:33-68]()

For a more detailed understanding of how message passing layers are assembled into stages and complete models, see [GNN Models](#3.3).

## Configuration Options

GraphGym's message passing framework can be configured through several options in the configuration system:

| Configuration Parameter | Description |
|-------------------------|-------------|
| `cfg.gnn.agg` | Aggregation function (`add`, `mean`, `max`) |
| `cfg.gnn.normalize_adj` | Whether to normalize the adjacency matrix |
| `cfg.gnn.self_msg` | How to handle self-messages (`none`, `add`, `concat`) |
| `cfg.gnn.msg_direction` | Direction for edge features (`single`, `both`) |
| `cfg.gnn.keep_edge` | For `GeneralSampleEdgeConv`, what fraction of edges to keep |

For more details about the configuration system, see [Configuration System](#2).

Sources: [graphgym/contrib/layer/generalconv.py:22-29](), [graphgym/contrib/layer/generalconv.py:139-146]()

---

# Page: Layer Types

# Layer Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphgym/contrib/layer/attconv.py](graphgym/contrib/layer/attconv.py)
- [graphgym/contrib/layer/generalconv.py](graphgym/contrib/layer/generalconv.py)
- [graphgym/contrib/layer/generalconv_v2.py](graphgym/contrib/layer/generalconv_v2.py)
- [graphgym/contrib/layer/idconv.py](graphgym/contrib/layer/idconv.py)
- [graphgym/contrib/network/example.py](graphgym/contrib/network/example.py)
- [graphgym/contrib/stage/example.py](graphgym/contrib/stage/example.py)
- [graphgym/contrib/transform/identity.py](graphgym/contrib/transform/identity.py)
- [graphgym/models/layer.py](graphgym/models/layer.py)
- [graphgym/models/transform.py](graphgym/models/transform.py)

</details>



This page documents the different types of graph neural network (GNN) layers available in GraphGym and their implementations. It covers both basic layer types like linear transformations and standard GNN layers, as well as specialized layer types with advanced features. For information about how layers are combined to form complete GNN models, see [GNN Models](#3.3).

## Layer Architecture

GraphGym provides a flexible architecture for defining and using different types of layers in graph neural networks. The core component of this architecture is the `GeneralLayer` class, which acts as a wrapper for specific layer implementations, handling common functionality like activation functions, batch normalization, and dropout.

```mermaid
classDiagram
    class GeneralLayer {
        +layer
        +post_layer
        +has_l2norm
        +forward(batch)
    }
    
    class MessagePassing {
        +propagate()
        +message()
        +update()
    }
    
    class BaseLayer {
        +forward(batch)
    }
    
    BaseLayer <|-- Linear
    BaseLayer <|-- MLP
    MessagePassing <|-- GCNConv
    MessagePassing <|-- SAGEConv
    MessagePassing <|-- GATConv
    MessagePassing <|-- GINConv
    MessagePassing <|-- SplineConv
    MessagePassing <|-- GeneralConvLayer
    MessagePassing <|-- GeneralEdgeConvLayer
    
    GeneralLayer o-- BaseLayer
    GeneralLayer o-- MessagePassing
    
    note for GeneralLayer "Wrapper that adds norm, activation, dropout"
    note for MessagePassing "PyG base class for all graph conv ops"
```

### General Layer Structure

The `GeneralLayer` class wraps any GNN layer with additional functionality:

```mermaid
flowchart LR
    Input["Input Features"] --> Layer["Layer Operation"]
    Layer --> BN["Batch Norm (optional)"]
    BN --> Dropout["Dropout (optional)"]
    Dropout --> Activation["Activation Function (optional)"]
    Activation --> L2Norm["L2 Normalization (optional)"]
    L2Norm --> Output["Output Features"]
```

Sources: [graphgym/models/layer.py:14-54]()

### Layer Registration System

GraphGym uses a registration system that allows users to add custom layer implementations. The system maintains a dictionary mapping layer names to their implementations, which is used when creating GNN models.

```mermaid
flowchart LR
    Core["Core Layers\n(layer_dict)"] --> Create["create_model()"]
    Custom["Custom Layers\n(register_layer())"] --> Registry["register.layer_dict"] --> Core
    Create --> Model["GNN Model"]
```

Sources: [graphgym/models/layer.py:248-262]()

## Basic Layer Types

GraphGym provides several basic layer types for building GNNs, ranging from simple linear transformations to standard GNN layers from PyTorch Geometric.

### Linear and MLP Layers

These layers perform basic feature transformations without considering the graph structure:

1. **Linear**: Simple linear transformation of node features
2. **MLP**: Multi-layer perceptron with configurable number of layers

Sources: [graphgym/models/layer.py:84-151]()

### Standard GNN Layers

GraphGym includes wrapper implementations for standard GNN layers from PyTorch Geometric:

1. **GCNConv**: Graph Convolutional Network layer
2. **SAGEConv**: GraphSAGE layer
3. **GATConv**: Graph Attention Network layer
4. **GINConv**: Graph Isomorphism Network layer
5. **SplineConv**: Spline-based Convolutional layer (supports edge features)

Each of these layers follows the message passing paradigm, where node features are updated based on information from neighboring nodes. The input format for these layers is a batch object containing node features and an edge index.

```mermaid
flowchart TD
    Input["Input: Batch with node_feature, edge_index"] --> Layer["GNN Layer"]
    Layer --> MP["Message Passing"]
    MP --> Message["Message Function: Compute messages from neighbors"]
    Message --> Aggregate["Aggregation Function: Combine neighbor messages"]
    Aggregate --> Update["Update Function: Update node representations"]
    Update --> Output["Output: Updated node_feature in Batch"]
```

Sources: [graphgym/models/layer.py:154-192]()

## Specialized Layer Types

GraphGym includes several specialized layer types with advanced functionality not found in standard GNN layers.

### General Convolution Layers

The `GeneralConv` layer is a flexible GNN layer that provides various configuration options for message passing:

1. **Aggregation method**: Controls how messages from neighbors are combined (sum, mean, max)
2. **Self-message handling**: Different ways to incorporate the node's own features (none, add, concat)
3. **Normalization**: Options for normalizing the adjacency matrix

```mermaid
flowchart TD
    subgraph "GeneralConvLayer Message Passing"
        Input["Node Features x"] --> Transform["Feature Transformation (W)"]
        Transform --> Normalize["Normalize Edge Weights (optional)"]
        Normalize --> Propagate["Propagate Messages"]
        Propagate --> Aggregate["Aggregate (sum/mean/max)"]
        Aggregate --> SelfMsg["Self-Message Handling"]
        SelfMsg --> Output["Updated Node Features"]
    end
    
    subgraph "Self-Message Options"
        None["None: Just use neighbor messages"]
        Add["Add: Add original features"]
        Concat["Concat: Use separate weight matrix for self-features"]
    end
    
    SelfMsg --> None
    SelfMsg --> Add
    SelfMsg --> Concat
```

Sources: [graphgym/contrib/layer/generalconv.py:12-126]()

### Edge Feature Layers

GraphGym provides specialized layers that can incorporate edge features into the message passing process:

1. **GeneralEdgeConv**: Uses edge features along with node features
2. **GeneralSampleEdgeConv**: Randomly samples a subset of edges during propagation

These layers concatenate edge features with node features before computing messages, allowing the network to consider both node and edge attributes.

```mermaid
flowchart TD
    subgraph "Edge Feature Message Passing"
        Node["Node Features xi, xj"] --> Concat["Concatenate with Edge Features"]
        Concat --> Linear["Linear Transformation"]
        Linear --> Normalize["Apply Normalization"]
        Normalize --> Message["Final Message"]
    end
    
    subgraph "Message Direction Options"
        Single["Single: Use target node + edge features"]
        Both["Both: Use source node + target node + edge features"]
    end
    
    Concat --> Single
    Concat --> Both
```

Sources: [graphgym/contrib/layer/generalconv.py:129-242](), [graphgym/models/layer.py:221-245]()

### ID-GNN Layers

ID-GNN layers extend standard GNN layers by incorporating node identity information, which helps distinguish structurally identical but semantically different nodes:

1. **GeneralIDConv**: General convolution with identity features
2. **GCNIDConv**, **SAGEIDConv**, **GATIDConv**, **GINIDConv**: Variants of standard GNN layers with identity information

These layers use a separate weight matrix for the identity transformation, allowing the model to learn different weights for a node's own features versus features from its neighbors.

Sources: [graphgym/contrib/layer/idconv.py:15-480]()

### Attention-based Layers

GraphGym includes attention-based layers that assign different importance to different neighbors:

1. **GeneralAddAttConv**: Uses additive attention mechanism
2. **GeneralMulAttConv**: Uses multiplicative attention mechanism
3. **GeneralEdgeAttConv**: Incorporates edge features into the attention computation

These layers compute attention coefficients for each neighbor, which are used to weight the messages during aggregation.

Sources: [graphgym/contrib/layer/attconv.py:14-606]()

## Layer Configuration

GraphGym provides various configuration options for layers through the configuration system:

### Configuration Parameters

| Parameter | Description | Default | Options |
|-----------|-------------|---------|---------|
| `gnn.layer_type` | Type of GNN layer to use | `gcnconv` | Any key in `layer_dict` |
| `gnn.layers_mp` | Number of message passing layers | 2 | Integer ≥ 0 |
| `gnn.act` | Activation function | `relu` | relu, leaky_relu, elu, tanh, etc. |
| `gnn.normalize_adj` | Whether to normalize adjacency matrix | `False` | True, False |
| `gnn.batchnorm` | Whether to use batch normalization | `True` | True, False |
| `gnn.dropout` | Dropout probability | 0.0 | Float between 0 and 1 |
| `gnn.agg` | Aggregation method | `add` | add, mean, max |
| `gnn.self_msg` | Self-message handling | `concat` | none, add, concat |

### Layer Message Passing Flow

The standard message passing flow in GraphGym layers follows this pattern:

```mermaid
sequenceDiagram
    participant N as Node Features
    participant L as Layer
    participant M as Message Function
    participant A as Aggregation
    participant U as Update Function
    
    N->>L: Input node features
    L->>M: Calculate messages for each edge
    M->>A: Aggregate messages for each node
    A->>U: Update node features
    U->>N: Return updated node features
```

Sources: [graphgym/contrib/layer/generalconv.py:70-117](), [graphgym/models/layer.py:14-54]()

## Layer Implementation Example

To understand how layers are implemented in GraphGym, let's look at the `GeneralConv` layer as an example:

```mermaid
classDiagram
    class GeneralConv {
        +model: GeneralConvLayer
        +forward(batch)
    }
    
    class GeneralConvLayer {
        +in_channels
        +out_channels
        +weight
        +bias
        +normalize
        +cached
        +forward(x, edge_index, edge_weight, edge_feature)
        +message(x_j, norm, edge_feature)
        +update(aggr_out)
    }
    
    GeneralConv *-- GeneralConvLayer
```

The `GeneralConv` class wraps the `GeneralConvLayer` and adapts it to the batch-based interface used in GraphGym. The `GeneralConvLayer` implements the message passing logic, including feature transformation, normalization, and aggregation.

Sources: [graphgym/models/layer.py:211-218](), [graphgym/contrib/layer/generalconv.py:12-126]()

## Adding Custom Layers

GraphGym allows users to add custom layer implementations through the registration system. Custom layers should be defined in a file in the `contrib/layer` directory and registered using the `register_layer` function:

```mermaid
flowchart LR
    CustomLayer["Custom Layer Class"] --> Register["register_layer('name', CustomLayerClass)"]
    Register --> LayerDict["layer_dict"]
    LayerDict --> UseLayer["Use as cfg.gnn.layer_type = 'name'"]
```

All registered layers can be used by specifying their name in the configuration file.

Sources: [graphgym/contrib/layer/idconv.py:483-487](), [graphgym/contrib/layer/attconv.py:257-258](), [graphgym/contrib/layer/attconv.py:605-606]()

---

# Page: GNN Models

# GNN Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [graphgym/model_builder.py](graphgym/model_builder.py)
- [graphgym/models/gnn.py](graphgym/models/gnn.py)

</details>



This document details how Graph Neural Network (GNN) models are structured and implemented in GraphGym. It covers the architecture of GNN models, their components, and how they are created and configured in the framework. For information about specific layer types, see [Layer Types](#3.2). For information about GNN heads and pooling mechanisms, see [GNN Heads and Pooling](#3.4).

## Model Architecture Overview

The GNN models in GraphGym follow a modular design with standardized components that can be customized through the configuration system. The architecture consists of several sequential stages:

```mermaid
flowchart TD
    Input["Input Graph"] --> NodeEncoder["Node Encoder (optional)"]
    Input --> EdgeEncoder["Edge Encoder (optional)"]
    NodeEncoder --> Preprocess["Preprocess"]
    EdgeEncoder --> Preprocess
    Preprocess --> PreMP["Pre-Message Passing Layers (optional)"]
    PreMP --> MP["Message Passing Stage"]
    MP --> PostMP["Post-Message Passing (Head)"]
    PostMP --> Output["Output Predictions"]
    
    subgraph "GNN Model"
        NodeEncoder
        EdgeEncoder
        Preprocess
        PreMP
        MP
        PostMP
    end
```

**Diagram: GNN Model Architecture in GraphGym**

Sources: [graphgym/models/gnn.py:139-183](). [graphgym/model_builder.py:13-31]()

## Model Components

### Node and Edge Encoding

GraphGym supports encoding of discrete node and edge features into continuous embeddings:

- **Node Encoding**: Transforms node features using a configurable encoder
- **Edge Encoding**: Transforms edge features using a configurable encoder

These encoders are optional and activated through the configuration.

Sources: [graphgym/models/gnn.py:151-164]()

### Preprocessing

The `Preprocess` component applies initial feature transformations:

- Applies feature augmentation if configured
- Potentially normalizes features
- Prepares features for subsequent GNN processing

Sources: [graphgym/models/gnn.py:166]()

### Pre-Message Passing Layers

Pre-message passing layers (`GNNPreMP`) are optional feed-forward layers applied before the graph convolution:

- Implements `cfg.gnn.layers_pre_mp` linear layers
- Transforms node features to the inner dimension
- Enables initial feature transformation before graph-based operations

Sources: [graphgym/models/gnn.py:31-46](), [graphgym/models/gnn.py:168-170]()

### Message Passing Stage

The message passing stage is the core of the GNN, implementing graph convolutions:

- Applies `cfg.gnn.layers_mp` graph convolutional layers
- Supports different stage types: stack or skip connections
- Processes node features based on graph connectivity

Sources: [graphgym/models/gnn.py:84-126](), [graphgym/models/gnn.py:171-175]()

### Post-Message Passing (Head)

The post-message passing layer (head) transforms node/graph representations to final outputs:

- Implements task-specific prediction mechanisms
- Selected based on the dataset task (e.g., node/graph classification)
- Produces the final output of the model

Sources: [graphgym/models/gnn.py:176]()

## Stage Types

GraphGym implements two main types of GNN stages:

```mermaid
flowchart LR
    subgraph "GNNStackStage"
        L1["Layer 1"] --> L2["Layer 2"] --> L3["Layer 3"] --> L4["Layer n"]
    end

    subgraph "GNNSkipStage"
        direction TB
        SB1["Skip Block 1"] --> SB2["Skip Block 2"] --> SB3["Skip Block n"]
        
        subgraph "Skip Block"
            direction LR
            In["Input"] --> Layers["GNN Layers"] --> Skip["Skip Connection"] --> Act["Activation"] --> Out["Output"]
        end
    end
```

**Diagram: GNN Stage Types**

Sources: [graphgym/models/gnn.py:84-126]()

### Stack Stage

The `GNNStackStage` simply stacks multiple GNN layers sequentially:

- Each layer's output becomes the next layer's input
- Supports optional L2 normalization after all layers
- Implements a straightforward deep GNN architecture

Sources: [graphgym/models/gnn.py:84-99]()

### Skip Stage

The `GNNSkipStage` implements skip connections between blocks of GNN layers:

- Divides layers into blocks of `cfg.gnn.skip_every` layers
- Supports two types of skip connections:
  - `skipsum`: Element-wise addition of input and output features
  - `skipconcat`: Concatenation of input and output features
- Facilitates training of deeper GNN architectures by mitigating vanishing gradients

Sources: [graphgym/models/gnn.py:102-126]()

### Skip Block

The `GNNSkipBlock` is the building block of the `GNNSkipStage`:

- Contains `cfg.gnn.skip_every` GNN layers
- Implements the skip connection (sum or concat)
- Applies activation after the skip connection

```mermaid
classDiagram
    class GNN {
        +preprocess
        +pre_mp (optional)
        +mp
        +post_mp
        +forward(batch)
    }
    
    class GNNStackStage {
        +layer1, layer2, ..., layerN
        +forward(batch)
    }
    
    class GNNSkipStage {
        +block1, block2, ..., blockN
        +forward(batch)
    }
    
    class GNNSkipBlock {
        +f (Sequential layers)
        +act
        +forward(batch)
    }
    
    class GNNLayer {
        +dim_in
        +dim_out
        +has_act
    }
    
    GNN *-- GNNStackStage : uses
    GNN *-- GNNSkipStage : uses
    GNNStackStage *-- GNNLayer : contains
    GNNSkipStage *-- GNNSkipBlock : contains
    GNNSkipBlock *-- GNNLayer : contains
```

**Diagram: GNN Class Hierarchy**

Sources: [graphgym/models/gnn.py:50-80]()

## Model Creation

GNN models are created using the `create_model` function:

1. Determines input and output dimensions from configuration
2. Instantiates the appropriate model type from the network dictionary
3. Transfers the model to the specified device

```python
# Simplified model creation process
model = network_dict[cfg.model.type](dim_in=dim_in, dim_out=dim_out)
model.to(torch.device(cfg.device))
```

The default model type is `'gnn'`, which maps to the `GNN` class, but custom model types can be registered through GraphGym's registration system.

Sources: [graphgym/model_builder.py:13-31]()

## Model Forward Pass

The GNN model processes input data in a sequential manner:

```mermaid
sequenceDiagram
    participant Batch as Graph Batch
    participant NodeEncoder as Node Encoder
    participant EdgeEncoder as Edge Encoder
    participant Preprocess as Preprocess
    participant PreMP as Pre-Message Passing
    participant MP as Message Passing
    participant PostMP as Post-Message Passing
    
    Batch->>NodeEncoder: Encode node features (if enabled)
    Batch->>EdgeEncoder: Encode edge features (if enabled)
    Batch->>Preprocess: Preprocess features
    Batch->>PreMP: Apply pre-MP layers (if enabled)
    Batch->>MP: Apply message passing layers
    Batch->>PostMP: Apply post-MP head
    PostMP->>Batch: Return predictions
```

**Diagram: GNN Forward Pass**

The forward method in the `GNN` class iterates through all child modules and applies them to the batch object. This modular design allows for flexible composition of GNN architectures.

Sources: [graphgym/models/gnn.py:180-183]()

## Configuration Options

The following configuration options control GNN model architecture:

| Configuration Parameter | Description |
|-------------------------|-------------|
| `cfg.gnn.layer_type` | Type of GNN layer used |
| `cfg.gnn.layers_pre_mp` | Number of pre-message passing layers |
| `cfg.gnn.layers_mp` | Number of message passing layers |
| `cfg.gnn.dim_inner` | Hidden dimension of the GNN |
| `cfg.gnn.stage_type` | Type of stage (`stack`, `skipsum`, or `skipconcat`) |
| `cfg.gnn.skip_every` | Number of layers in each skip block |
| `cfg.gnn.l2norm` | Whether to apply L2 normalization after message passing |
| `cfg.dataset.node_encoder` | Whether to use node feature encoding |
| `cfg.dataset.edge_encoder` | Whether to use edge feature encoding |

Sources: [graphgym/models/gnn.py:139-183]()

## Extending GNN Models

GraphGym allows extending the default GNN model by:

1. Creating custom components (layers, stages, heads)
2. Registering them with the registration system
3. Configuring the model to use the custom components

```python
# Example of how components are registered
stage_dict = {
    'stack': GNNStackStage,
    'skipsum': GNNSkipStage,
    'skipconcat': GNNSkipStage,
}
stage_dict = {**register.stage_dict, **stage_dict}

network_dict = {
    'gnn': GNN,
}
network_dict = {**register.network_dict, **network_dict}
```

Sources: [graphgym/models/gnn.py:129-135](), [graphgym/model_builder.py:7-10]()

---

# Page: GNN Heads and Pooling

# GNN Heads and Pooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [graphgym/models/feature_encoder.py](graphgym/models/feature_encoder.py)
- [graphgym/models/gnn.py](graphgym/models/gnn.py)
- [graphgym/models/head.py](graphgym/models/head.py)
- [graphgym/models/pooling.py](graphgym/models/pooling.py)
- [graphgym/optimizer.py](graphgym/optimizer.py)

</details>



## Purpose and Scope

This document describes the GNN heads and pooling mechanisms in GraphGym. GNN heads are the final layers of a Graph Neural Network model that transform node representations into task-specific predictions. Pooling functions aggregate node-level features into graph-level representations for graph-level prediction tasks. Together, these components enable GraphGym to support various graph learning tasks including node classification, edge prediction, and graph classification.

For information about the overall GNN architecture and message passing layers, see [GNN Architecture](#3) and [Message Passing Framework](#3.1).

## Overview

GraphGym's prediction pipeline uses specialized heads that correspond to different prediction tasks, with pooling mechanisms being utilized specifically for graph-level tasks.

```mermaid
flowchart TB
    subgraph "GNN Architecture"
        node_features["Node Features"] --> mp["Message Passing Layers"]
        mp --> node_embeddings["Final Node Embeddings"]
        
        node_embeddings --> head_selector{"Task Type"}
        head_selector -->|"node task"| node_head["Node Head"]
        head_selector -->|"edge/link task"| edge_head["Edge Head"]
        head_selector -->|"graph task"| pooling["Graph Pooling"] --> graph_head["Graph Head"]
        
        node_head --> node_pred["Node Predictions"]
        edge_head --> edge_pred["Edge Predictions"]
        graph_head --> graph_pred["Graph Predictions"]
    end

    subgraph "Configuration"
        cfg_task["cfg.dataset.task"]
        cfg_pooling["cfg.model.graph_pooling"]
        cfg_edge_decoding["cfg.model.edge_decoding"]
        
        cfg_task --> head_selector
        cfg_pooling --> pooling
        cfg_edge_decoding --> edge_head
    end
```

Sources: [graphgym/models/head.py:1-131](), [graphgym/models/pooling.py:1-42](), [graphgym/models/gnn.py:139-183]()

## GNN Heads

GNN heads are the final layers that convert node embeddings into predictions for specific tasks. The head to use is determined by `cfg.dataset.task` and is selected during model initialization.

```mermaid
classDiagram
    class GNNNodeHead {
        +layer_post_mp: MLP
        +forward(batch)
        +_apply_index(batch)
    }
    
    class GNNEdgeHead {
        +layer_post_mp: MLP
        +decode_module: function
        +forward(batch)
        +_apply_index(batch)
    }
    
    class GNNGraphHead {
        +layer_post_mp: MLP
        +pooling_fun: function
        +forward(batch)
        +_apply_index(batch)
    }
    
    class head_dict {
        +node: GNNNodeHead
        +edge: GNNEdgeHead
        +link_pred: GNNEdgeHead
        +graph: GNNGraphHead
    }
```

Sources: [graphgym/models/head.py:15-130](), [graphgym/models/gnn.py:149-150]()

### Node Prediction Head

The `GNNNodeHead` class handles node-level prediction tasks:

- Takes node embeddings as input
- Applies a Multi-Layer Perceptron (MLP) to transform node features to the target dimension
- Selects nodes to make predictions on using node_label_index
- Returns node predictions and corresponding labels

```
Node Embeddings → MLP → Predictions for Selected Nodes
```

Sources: [graphgym/models/head.py:16-35]()

### Edge Prediction Head

The `GNNEdgeHead` class handles edge-level prediction tasks, including link prediction:

- Takes node embeddings as input
- Has two edge decoding modes controlled by `cfg.model.edge_decoding`:
  - `concat`: Concatenates features of the two endpoint nodes and applies an MLP
  - `dot`: Computes dot product between endpoint node features
  - `cosine_similarity`: Computes cosine similarity between endpoint node features
- Returns edge predictions and corresponding labels

```
Node Embeddings → [Edge Decoding] → Edge Predictions
```

Sources: [graphgym/models/head.py:38-90]()

### Graph Prediction Head

The `GNNGraphHead` class handles graph-level prediction tasks:

- Takes node embeddings as input
- Uses a pooling function to aggregate node features into graph representations
- Applies an MLP to the pooled graph features
- Returns graph predictions and corresponding labels

```
Node Embeddings → Pooling → Graph Embeddings → MLP → Graph Predictions
```

Sources: [graphgym/models/head.py:92-119]()

## Pooling Functions

Pooling functions aggregate node-level features into graph-level representations. GraphGym provides three standard pooling methods:

```mermaid
flowchart LR
    subgraph "Pooling Functions"
        direction TB
        node_features["Node Features\n[num_nodes × emb_dim]"] --> pooling{"Pooling Type"}
        batch["Batch Indices\n[num_nodes]"] --> pooling
        
        pooling -->|"add"| add_pool["global_add_pool"]
        pooling -->|"mean"| mean_pool["global_mean_pool"]
        pooling -->|"max"| max_pool["global_max_pool"]
        
        add_pool --> graph_features["Graph Features\n[num_graphs × emb_dim]"]
        mean_pool --> graph_features
        max_pool --> graph_features
    end
```

Sources: [graphgym/models/pooling.py:8-39]()

### Add Pooling

Sums node features for each graph in the batch:

- For each graph in the batch, adds up the feature vectors of all nodes belonging to that graph
- Results in a graph representation that captures the total signal across all nodes
- Implemented using scatter add operation

Sources: [graphgym/models/pooling.py:11-16]()

### Mean Pooling

Averages node features for each graph in the batch:

- For each graph in the batch, averages the feature vectors of all nodes belonging to that graph
- Results in a normalized graph representation that is invariant to graph size
- Implemented using scatter mean operation

Sources: [graphgym/models/pooling.py:19-24]()

### Max Pooling

Takes the maximum value of each feature dimension across all nodes in a graph:

- For each feature dimension, selects the maximum value among all nodes in the graph
- Captures the strongest signal for each feature across the graph
- Implemented using scatter max operation

Sources: [graphgym/models/pooling.py:27-32]()

## Integration with GNN Models

GNN heads and pooling functions are integrated into the GNN architecture during model initialization:

```mermaid
sequenceDiagram
    participant User
    participant GNN as "GNN (Model Class)"
    participant HeadDict as "head_dict"
    participant PoolingDict as "pooling_dict"
    participant Head as "GNN*Head"
    
    User->>GNN: __init__(dim_in, dim_out)
    GNN->>HeadDict: Get head class for cfg.dataset.task
    HeadDict-->>GNN: Return appropriate head class
    
    alt graph prediction task
        GNN->>PoolingDict: Get pooling function for cfg.model.graph_pooling
        PoolingDict-->>GNN: Return appropriate pooling function
        GNN->>Head: Create head with pooling function
    else node or edge prediction task
        GNN->>Head: Create head without pooling
    end
    
    GNN-->>User: Fully initialized GNN model
```

Sources: [graphgym/models/gnn.py:139-183](), [graphgym/models/head.py:123-130](), [graphgym/models/pooling.py:35-41]()

## Configuration Options

The following configuration parameters control the behavior of GNN heads and pooling:

| Parameter | Description | Options |
|-----------|-------------|---------|
| `cfg.dataset.task` | Defines the prediction task | `node`, `edge`, `link_pred`, `graph` |
| `cfg.model.graph_pooling` | Pooling method for graph tasks | `add`, `mean`, `max` |
| `cfg.model.edge_decoding` | Decoding method for edge tasks | `concat`, `dot`, `cosine_similarity` |
| `cfg.gnn.layers_post_mp` | Number of layers in the head MLP | Integer (default varies) |

Sources: [graphgym/models/head.py:15-130](), [graphgym/models/pooling.py:35-41](), [graphgym/models/gnn.py:149-176]()

## Extending Heads and Pooling

GraphGym allows for custom heads and pooling functions through its registration system:

### Adding Custom Heads

Custom heads can be added by:
1. Creating a new head class that follows the same interface as the existing heads
2. Registering the head using the register module

```python
# Example (not actual code)
import register

@register.register_head('custom')
def custom_head():
    return CustomHeadClass
```

Sources: [graphgym/models/head.py:129-130]()

### Adding Custom Pooling Functions

Custom pooling functions can be added by:
1. Creating a new pooling function that takes node features and batch indices
2. Registering the function using the register module

```python
# Example (not actual code)
import register

@register.register_pooling('custom')
def custom_pooling_function(x, batch):
    # Implementation
    return pooled_representation
```

Sources: [graphgym/models/pooling.py:41]()

## Data Flow Example

Let's trace the data flow for different prediction tasks:

```mermaid
flowchart LR
    subgraph "Input"
        batch["PyG Batch\n- node_feature\n- edge_index\n- batch\n- node_label/edge_label/graph_label"]
    end
    
    subgraph "GNN Layers"
        mp["Message Passing\nLayers"]
    end
    
    subgraph "Prediction"
        node_head["GNNNodeHead\n(for node task)"]
        edge_head["GNNEdgeHead\n(for edge task)"]
        graph_pool["Pooling\n(for graph task)"]
        graph_head["GNNGraphHead\n(after pooling)"]
    end
    
    subgraph "Output"
        node_pred["Node Predictions\n+ Node Labels"]
        edge_pred["Edge Predictions\n+ Edge Labels"]
        graph_pred["Graph Predictions\n+ Graph Labels"]
    end
    
    batch --> mp
    mp --> node_head
    mp --> edge_head
    mp --> graph_pool
    
    graph_pool --> graph_head
    
    node_head --> node_pred
    edge_head --> edge_pred
    graph_head --> graph_pred
```

Sources: [graphgym/models/gnn.py:179-183](), [graphgym/models/head.py:16-119](), [graphgym/models/pooling.py:11-32]()

## Summary

GNN heads and pooling mechanisms are essential components that enable GraphGym to perform various graph learning tasks:

- **Heads** transform node embeddings into task-specific predictions
- **Pooling** aggregates node features into graph-level representations
- Both components are configurable through GraphGym's configuration system
- The system is extensible, allowing for custom heads and pooling functions

Understanding these components is crucial for effectively using GraphGym for different graph learning tasks and for extending its functionality with custom implementations.

---

# Page: Data Pipeline

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphgym/loader.py](graphgym/loader.py)

</details>



This document provides a comprehensive overview of GraphGym's data pipeline, which handles the loading, transformation, and preparation of graph datasets for GNN training and evaluation. The data pipeline is a crucial component that bridges raw graph data and the training process.

For information about the training process itself, see [Training and Evaluation](#5). For details about specific dataset loading mechanisms, see [Dataset Loading](#4.1).

## Overview

GraphGym's data pipeline follows a well-defined sequence of steps that prepare graph data for GNN training:

1. **Dataset Loading**: Load graph datasets from various sources and formats
2. **Pre-split Transformation**: Apply transformations to the entire dataset
3. **Dataset Splitting**: Divide the dataset into train/validation/test sets
4. **Post-split Transformation**: Apply transformations to each split separately
5. **DataLoader Creation**: Create efficient data loaders for training

The diagram below illustrates the high-level data pipeline workflow:

```mermaid
flowchart TB
    subgraph "GraphGym Data Pipeline"
        A["load_dataset()"] --> B["filter_graphs()"]
        B --> C["create_dataset()"]
        C --> D["transform_before_split()"]
        D --> E["Dataset Split"]
        E --> F["transform_after_split()"]
        F --> G["create_loader()"]
        G --> H["DataLoaders for Training"]
    end
```

Sources: [graphgym/loader.py:93-124, 217-270, 273-291]()

## Dataset Loading

GraphGym supports multiple data formats and sources, allowing researchers to work with a wide variety of graph datasets.

### Supported Data Formats

The data pipeline can load graphs from these primary formats:

- **PyG Format**: PyTorch Geometric datasets (TUDataset, Planetoid, etc.)
- **NetworkX Format**: Graphs stored as `.pkl` or `.gpickle` files
- **OGB Format**: Open Graph Benchmark datasets
- **Custom Formats**: User-defined data loaders through the registration system

### Loading Process

The main entry point for dataset loading is the `load_dataset()` function, which delegates to format-specific loading functions:

```mermaid
flowchart TD
    A["load_dataset()"] --> B{Registered Custom Loader?}
    B -->|Yes| C["Call Custom Loader"]
    B -->|No| D{Format Type?}
    D -->|PyG| E["load_pyg()"]
    D -->|NetworkX| F["load_nx()"]
    D -->|OGB| G["PygGraphPropPredDataset"]
    
    E --> H["GraphDataset.pyg_to_graphs()"]
    F --> I["Read from .pkl/.gpickle"]
    G --> J["GraphDataset.pyg_to_graphs()"]
    
    C --> K["List of Graphs"]
    H --> K
    I --> K
    J --> K
```

Sources: [graphgym/loader.py:23-124]()

## Data Transformation

GraphGym applies transformations to datasets at two different stages: before and after splitting the dataset into train/validation/test sets.

### Pre-split Transformations

Transformations applied to the entire dataset before splitting:

1. **Feature Removal**: Optionally remove node features
2. **Feature Augmentation**: Add synthetic node/edge/graph features
3. **Label Augmentation**: Replace or augment labels
4. **Path Length Calculation**: For ID-GNN path prediction tasks

The `transform_before_split()` function orchestrates these transformations:

```mermaid
flowchart LR
    A["Dataset"] --> B["transform_before_split()"]
    B --> C{Remove Features?}
    C -->|Yes| D["remove_node_feature"]
    C -->|No| E["Feature Augmentation"]
    D --> E
    E --> F{Augment Label?}
    F -->|Yes| G["_replace_label"]
    F -->|No| H["Path Length Calculation (ID-GNN)"]
    G --> H
    H --> I["Transformed Dataset"]
```

Sources: [graphgym/loader.py:139-167]()

### Post-split Transformations

Transformations applied to each train/validation/test split separately:

1. **Ego-net Transformation**: Convert graphs to ego-networks
2. **Edge-net Transformation**: Convert graphs to edge-networks

These transformations are applied based on configuration settings in `transform_after_split()`:

```mermaid
flowchart TD
    A["Split Datasets"] --> B["transform_after_split()"]
    B --> C{Transform Type?}
    C -->|"ego"| D["ego_nets Transform"]
    C -->|"edge"| E["edge_nets Transform"]
    C -->|None| F["No Transform"]
    D --> G["Transformed Split Datasets"]
    E --> G
    F --> G
```

Sources: [graphgym/loader.py:170-189]()

## Dataset Preparation

The dataset preparation process involves filtering, creating the dataset object, and splitting it into training, validation, and test sets.

### Filtering Graphs

GraphGym can filter graphs based on a minimum number of nodes, which is determined by the task type:

```
For node/edge tasks: Minimum 5 nodes
For graph tasks: No minimum requirement
```

Sources: [graphgym/loader.py:127-136]()

### Dataset Creation

The DeepSnap `GraphDataset` class is used to create a unified dataset representation from the loaded graphs. This handles task-specific configurations such as edge sampling for link prediction:

```mermaid
classDiagram
    class GraphDataset {
        +graphs: List[Graph]
        +task: String
        +edge_train_mode: String
        +edge_message_ratio: Float
        +edge_negative_sampling_ratio: Float
        +resample_disjoint: Bool
        +minimum_node_per_graph: Int
    }
```

Sources: [graphgym/loader.py:217-237]()

### Dataset Splitting

GraphGym supports two approaches for splitting datasets:

1. **Custom Splits**: For OGB datasets, using predefined splits
2. **Random Splits**: For other datasets, using DeepSnap's split functionality

```mermaid
flowchart TD
    A["Dataset"] --> B{Dataset Format?}
    B -->|OGB| C["Use OGB Custom Splits"]
    B -->|Other| D["Random Split with DeepSnap"]
    C --> E["Train/Val/Test Datasets"]
    D --> E
    E --> F["set_dataset_info()"]
    F --> G["Configure dim_in, dim_out, num_splits"]
```

Sources: [graphgym/loader.py:243-262]()

## Data Loaders

The final step in the data pipeline is creating PyTorch DataLoaders for efficiently loading and batching graphs during training.

### DataLoader Creation

The `create_loader()` function creates DataLoaders for each dataset split:

- **Training loader**: Configured with shuffling enabled
- **Validation/Test loaders**: Configured with shuffling disabled

Each DataLoader uses DeepSnap's `Batch.collate()` function to properly batch graph data:

```mermaid
flowchart LR
    A["Split Datasets"] --> B["create_loader()"]
    B --> C["Training DataLoader"]
    B --> D["Validation DataLoader"]
    B --> E["Test DataLoader"]
    C --> F["Batch.collate()"]
    D --> F
    E --> F
    F --> G["Batched Graphs for Training"]
```

Sources: [graphgym/loader.py:273-291]()

## Complete Data Pipeline Flow

The entire data pipeline is orchestrated by the `create_dataset()` function, which calls the other components in sequence. Here's the complete flow:

```mermaid
sequenceDiagram
    participant ML as Main Logic
    participant LD as load_dataset()
    participant FG as filter_graphs()
    participant GD as GraphDataset
    participant TB as transform_before_split()
    participant DS as Dataset Split
    participant TA as transform_after_split()
    participant CL as create_loader()
    
    ML->>LD: Call load_dataset()
    LD-->>ML: Return raw graphs
    ML->>FG: Call filter_graphs()
    FG-->>ML: Return min_node requirement
    ML->>GD: Create GraphDataset
    GD-->>ML: Return dataset
    ML->>TB: Apply pre-split transforms
    TB-->>ML: Return transformed dataset
    ML->>DS: Split dataset
    DS-->>ML: Return split datasets
    ML->>TA: Apply post-split transforms
    TA-->>ML: Return transformed splits
    ML->>CL: Create data loaders
    CL-->>ML: Return train/val/test loaders
```

Sources: [graphgym/loader.py:217-291]()

## Configuration Options

The data pipeline is highly configurable through GraphGym's configuration system. Key configuration options include:

| Configuration | Description |
|---------------|-------------|
| `cfg.dataset.format` | Data format (PyG, nx, OGB) |
| `cfg.dataset.name` | Dataset name |
| `cfg.dataset.dir` | Dataset directory |
| `cfg.dataset.task` | Task type (node, edge, graph) |
| `cfg.dataset.transductive` | Transductive or inductive setting |
| `cfg.dataset.split` | Train/val/test split ratio |
| `cfg.dataset.transform` | Transform type (ego, edge) |
| `cfg.dataset.edge_train_mode` | Edge training mode for link prediction |
| `cfg.dataset.edge_message_ratio` | Ratio of edges for message passing |
| `cfg.dataset.edge_negative_sampling_ratio` | Ratio for negative edge sampling |
| `cfg.train.batch_size` | Batch size for data loading |

Sources: [graphgym/loader.py:97-104, 230-236, 252-254, 274-290]()

## Extension Points

GraphGym's data pipeline provides several extension points for customization:

1. **Custom Data Loaders**: Register custom data loading functions
2. **Feature Augmentation**: Define custom feature augmentation logic
3. **Custom Transformations**: Implement custom graph transformations

For details on extending these components, see [Extension and Customization](#7).

Sources: [graphgym/loader.py:102-106]()

---

# Page: Dataset Loading

# Dataset Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [graphgym/loader.py](graphgym/loader.py)

</details>



This document explains how dataset loading works in GraphGym. It covers how to load datasets from different sources, apply transformations to the data, and create data loaders for training and evaluation. For information about data transformations, see [Data Transformation](#4.2).

## Overview

GraphGym provides a comprehensive data loading pipeline that supports multiple dataset formats, including PyTorch Geometric (PyG), NetworkX, Open Graph Benchmark (OGB), and custom formats. The dataset loading process involves loading raw data, applying transformations, splitting the dataset into train/validation/test sets, and creating data loaders.

```mermaid
flowchart TD
    A["load_dataset()"] --> B["filter_graphs()"]
    B --> C["GraphDataset Creation"]
    C --> D["transform_before_split()"]
    D --> E["Dataset Split"]
    E --> F["transform_after_split()"]
    F --> G["create_loader()"]
```

Sources: [graphgym/loader.py:93-125](), [graphgym/loader.py:217-270](), [graphgym/loader.py:273-291]()

## Supported Dataset Formats

GraphGym supports multiple dataset formats through different loading functions:

```mermaid
flowchart LR
    Config["cfg.dataset
    (Configuration)"] --> Format["Dataset Format"]
    
    Format --> PyG["PyG Format
    (load_pyg)"]
    Format --> NX["NetworkX Format
    (load_nx)"]
    Format --> OGB["OGB Format
    (PygGraphPropPredDataset)"]
    Format --> Custom["Custom Format
    (register.loader_dict)"]
    
    PyG --> |"pyg_to_graphs()"| Dataset["GraphDataset"]
    NX --> Dataset
    OGB --> Dataset
    Custom --> Dataset
```

Sources: [graphgym/loader.py:23-73](), [graphgym/loader.py:76-90](), [graphgym/loader.py:93-125]()

### PyG Datasets

The `load_pyg` function supports loading various PyTorch Geometric datasets:

| Dataset Type | Supported Datasets |
|--------------|-------------------|
| Planetoid | Cora, CiteSeer, PubMed |
| TUDataset | Various graph datasets with TU_ prefix |
| Others | KarateClub, Coauthor (CS/Physics), Amazon (Computers/Photo), MNISTSuperpixels, PPI, QM7b |

Example configuration:
```yaml
dataset:
  format: PyG
  name: Cora
  dir: ./datasets
```

Sources: [graphgym/loader.py:23-73]()

### NetworkX Datasets

NetworkX graphs can be loaded from pickle files using the `load_nx` function:

```yaml
dataset:
  format: nx
  name: my_graph_dataset
  dir: ./datasets
```

Sources: [graphgym/loader.py:76-90]()

### OGB Datasets

Open Graph Benchmark datasets are loaded using the OGB library:

```yaml
dataset:
  format: OGB
  name: ogbg-molhiv
  dir: ./datasets
```

Sources: [graphgym/loader.py:115-121]()

### Custom Datasets

GraphGym allows for custom dataset loaders through its registration system:

```python
# Register a custom loader function
@register.register_loader('my_format')
def my_loader(format, name, dataset_dir):
    # Custom loading logic
    return graphs
```

Sources: [graphgym/loader.py:93-125]()

## Dataset Creation and Filtering

After loading raw graph data, GraphGym creates a `GraphDataset` object and applies filters:

```mermaid
flowchart LR
    Raw["Raw Graphs"] --> Filter["filter_graphs()
    min_node"]
    
    Filter --> Create["GraphDataset
    - task: node/edge/graph
    - edge_train_mode
    - edge_message_ratio
    - edge_negative_sampling_ratio"]
```

The filtering step removes graphs with too few nodes, based on the task type.

Sources: [graphgym/loader.py:127-136](), [graphgym/loader.py:230-237]()

## Data Transformations

GraphGym applies transformations in two stages:

1. **Before Splitting** (`transform_before_split`):
   - Feature removal (optional)
   - Feature augmentation
   - Label augmentation (optional)
   - Path length computation for ID-GNN tasks

2. **After Splitting** (`transform_after_split`):
   - Ego-network transformation
   - Edge-network transformation

These transformations prepare the data for specific GNN tasks and architectures.

Sources: [graphgym/loader.py:139-167](), [graphgym/loader.py:170-189]()

## Dataset Splitting

GraphGym supports both custom splits (provided by datasets like OGB) and random splits:

```mermaid
flowchart TD
    Dataset["GraphDataset"] --> SplitType{"Split Type?"}
    
    SplitType -->|"Custom (OGB)" | OGBSplit["Use dataset.get_idx_split()"]
    SplitType -->|"Random" | RandomSplit["dataset.split()
    - transductive/inductive
    - split_ratio
    - shuffle"]
    
    OGBSplit --> Splits["Train/Val/Test
    Datasets"]
    RandomSplit --> Splits
```

Configuration options for dataset splitting:

```yaml
dataset:
  transductive: True  # Transductive or inductive setting
  split: [0.8, 0.1, 0.1]  # Train/val/test split ratios
  shuffle_split: True  # Whether to shuffle before splitting
```

Sources: [graphgym/loader.py:243-254]()

## DataLoader Creation

Finally, GraphGym creates `DataLoader` objects for efficient batch processing:

```python
loader_train = DataLoader(datasets[0],
                         collate_fn=Batch.collate(),
                         batch_size=cfg.train.batch_size,
                         shuffle=True,
                         num_workers=cfg.num_workers)
```

For validation and test sets, similar loaders are created but with `shuffle=False`.

Sources: [graphgym/loader.py:273-291]()

## Complete Dataset Loading Pipeline

The entire dataset loading pipeline is orchestrated by the `create_dataset` function, which:

1. Loads raw graph data
2. Filters graphs based on minimum node count
3. Creates a GraphDataset object
4. Applies pre-split transformations
5. Splits the dataset into train/validation/test sets
6. Applies post-split transformations
7. Sets global dataset information (input/output dimensions)

```mermaid
flowchart TB
    subgraph "Dataset Loading Pipeline"
        Load["load_dataset()"] --> Raw["Raw Graphs"]
        Raw --> Filter["filter_graphs()"]
        Filter --> Create["GraphDataset Creation"]
        Create --> PreTransform["transform_before_split()"]
        PreTransform --> Split["Dataset Split"]
        Split --> PostTransform["transform_after_split()"]
        PostTransform --> SetInfo["set_dataset_info()"]
    end
    
    subgraph "DataLoader Creation"
        SetInfo --> CreateLoader["create_loader()"]
        CreateLoader --> Train["Train DataLoader"]
        CreateLoader --> Val["Validation DataLoader"]
        CreateLoader --> Test["Test DataLoader"]
    end
    
    Train --> |"Used by"| Training["Training Loop"]
    Val --> |"Used by"| Evaluation["Validation"]
    Test --> |"Used by"| Testing["Testing"]
```

Sources: [graphgym/loader.py:217-270](), [graphgym/loader.py:273-291]()

## Usage Example

To load a dataset in GraphGym, you typically don't need to call these functions directly. Instead, you configure the dataset in the configuration file and GraphGym handles the loading process:

```yaml
dataset:
  format: PyG  # Dataset format: PyG, nx, OGB
  name: Cora  # Dataset name
  task: node  # Task type: node, edge, graph
  transductive: True  # Transductive or inductive
  split: [0.8, 0.1, 0.1]  # Train/val/test split
  transform: none  # Dataset transformation
```

Then, in the training script, the dataset is loaded with:

```python
datasets = create_dataset()
loaders = create_loader(datasets)
```

Sources: [graphgym/loader.py:217-270](), [graphgym/loader.py:273-291]()

---

# Page: Data Transformation

# Data Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphgym/contrib/network/example.py](graphgym/contrib/network/example.py)
- [graphgym/contrib/stage/example.py](graphgym/contrib/stage/example.py)
- [graphgym/loader.py](graphgym/loader.py)
- [graphgym/models/feature_augment.py](graphgym/models/feature_augment.py)
- [graphgym/models/layer.py](graphgym/models/layer.py)
- [graphgym/models/transform.py](graphgym/models/transform.py)

</details>



This page documents the data transformation system in GraphGym, which is responsible for preparing and augmenting graph data before and after dataset splitting. For information about dataset loading, see [Dataset Loading](#4.1), and for batch processing details, see [Batch Processing](#4.3).

## Overview

GraphGym provides a comprehensive data transformation pipeline that enables:
- Feature augmentation by adding structural properties as node/edge/graph features
- Graph structure modification (ego networks, edge networks)
- Task-specific transformations for node, edge, and graph prediction tasks
- Pre-processing that happens before and after train/val/test splits

The transformation system is configured through GraphGym's configuration system and integrates with the dataset loading pipeline.

```mermaid
flowchart TD
    subgraph "Data Transformation Pipeline"
        dataset["Raw Graph Dataset"] --> transform_before["transform_before_split()"]
        transform_before --> split["Dataset Split (train/val/test)"]
        split --> transform_after["transform_after_split()"]
        transform_after --> loaders["Data Loaders"]
    end

    subgraph "Key Transformations"
        feature_aug["Feature Augmentation"] -.-> transform_before
        remove_feat["Remove Node Feature"] -.-> transform_before
        ego_nets["Ego Networks"] -.-> transform_after
        edge_nets["Edge Networks"] -.-> transform_after
        path_len["Path Length"] -.-> transform_before
    end

    subgraph "Configuration"
        cfg_dataset["cfg.dataset"] --> |"controls"| transform_before
        cfg_dataset --> |"controls"| transform_after
    end
```

Sources: [graphgym/loader.py:139-189]()

## Transformation Workflow

GraphGym separates data transformation into two phases: transformations applied before splitting the dataset and transformations applied after splitting.

### Pre-Split Transformations

Pre-split transformations are applied to the entire dataset before it's divided into train/validation/test sets. These transformations typically focus on feature augmentation and preparation.

The main function handling pre-split transformations is `transform_before_split()` in the loader module:

```mermaid
flowchart LR
    subgraph "transform_before_split()"
        check_remove["Check if remove_feature is enabled"] --> remove["Remove node features if needed"]
        remove --> augment["Apply FeatureAugment"]
        augment --> augment_label["Augment label if configured"]
        augment_label --> update_dims["Update feature/label dimensions"]
        update_dims --> path["Apply path_len for ID-GNN if needed"]
    end
```

Sources: [graphgym/loader.py:139-167]()

Key pre-split transformations include:

1. **Feature Removal**: Optionally removes existing node features if `cfg.dataset.remove_feature` is set to `True`.
2. **Feature Augmentation**: Adds additional features based on graph structure (degree, centrality, etc.).
3. **Label Augmentation**: Transforms labels or creates synthetic labels if needed.
4. **Special Task Transforms**: Applies specific transformations for specialized tasks like path length prediction.

### Post-Split Transformations

Post-split transformations are applied separately to each data split (train/validation/test). These transformations focus on graph structure and task-specific modifications.

The main function handling post-split transformations is `transform_after_split()`:

```mermaid
flowchart LR
    subgraph "transform_after_split()"
        check_transform["Check transform type"] -->|"ego"| ego["Apply ego_nets transform"]
        check_transform -->|"edge"| edge["Apply edge_nets transform"]
        edge --> update_task["Update task type to node"]
    end
```

Sources: [graphgym/loader.py:170-189]()

Key post-split transformations include:

1. **Ego Networks**: Transforms graphs into ego networks (subgraphs centered around each node) with a specified radius.
2. **Edge Networks**: Transforms the dataset for edge prediction tasks, converting them to node prediction tasks.

## Feature Augmentation

Feature augmentation is a key component of GraphGym's data transformation system. It allows adding various structural properties as features to nodes, edges, or graphs.

### Feature Augmentation System

The feature augmentation system is implemented in the `FeatureAugment` class:

```mermaid
classDiagram
    class FeatureAugment {
        +feature_dict: Dict
        +register_feature_fun()
        +_augment_feature()
        +augment()
    }
    
    class StructuralFeatures {
        <<external>>
        node_degree
        node_centrality
        node_path_len
        node_pagerank
        node_clustering_coefficient
        graph_laplacian_spectrum
        graph_path_len
        graph_clustering_coefficient
    }
    
    class FeatureRepresentations {
        <<external>>
        original
        position
        balanced
        equal_width
        bounded
    }
    
    FeatureAugment -- StructuralFeatures: contains
    FeatureAugment -- FeatureRepresentations: uses
```

Sources: [graphgym/models/feature_augment.py:42-329]()

### Available Feature Functions

GraphGym provides several built-in feature functions that can be used for augmentation:

| Feature Function | Description | Level |
|-----------------|-------------|-------|
| `node_degree` | Node degree (number of connections) | Node |
| `node_betweenness_centrality` | Betweenness centrality of nodes | Node |
| `node_path_len` | Average shortest path length from node | Node |
| `node_pagerank` | PageRank of nodes | Node |
| `node_clustering_coefficient` | Clustering coefficient of nodes | Node |
| `node_identity` | Identity encoding | Node |
| `node_const` | Constant feature (all ones) | Node |
| `node_onehot` | One-hot encoding of node IDs | Node |
| `edge_path_len` | Path length for edges | Edge |
| `graph_laplacian_spectrum` | Eigenvalues of graph Laplacian | Graph |
| `graph_path_len` | Average path length in graph | Graph |
| `graph_clustering_coefficient` | Average clustering coefficient | Graph |

Sources: [graphgym/models/feature_augment.py:47-122]()

### Feature Representation Methods

Features can be represented in different ways, controlled by `cfg.dataset.augment_feature_repr`:

1. **Original**: Uses the raw feature values directly
2. **Position**: Applies positional encoding (similar to Transformers)
3. **Balanced**: Bins features ensuring balanced class distribution
4. **Equal Width**: Bins features with bins of equal size
5. **Bounded**: Upper-bounds integer features and uses bins of width 1

Sources: [graphgym/models/feature_augment.py:214-253]()

### Augmentation Process

The feature augmentation process follows these steps:

```mermaid
flowchart TD
    config["Configure features to add via cfg.dataset.augment_feature"] --> compute["Compute raw features using feature functions"]
    compute --> represent["Apply feature representation method"]
    represent --> update["Update graph with augmented features"]
    update --> dimensions["Update feature dimensions"]
```

Sources: [graphgym/models/feature_augment.py:255-329]()

## Specialized Transformations

GraphGym provides several specialized transformations for different graph learning tasks.

### Node Feature Removal

```python
def remove_node_feature(graph):
    '''set node feature to be constant'''
    graph.node_feature = torch.ones(graph.num_nodes, 1)
```

This transformation replaces all node features with a constant vector of ones, which is useful for testing the importance of node features versus graph structure.

Sources: [graphgym/models/transform.py:6-9]()

### Ego Networks Transformation

The `ego_nets` transformation converts a graph dataset into a collection of ego networks (subgraphs centered around each node):

```mermaid
flowchart LR
    G["Original Graph"] --> |"Extract ego networks"| E["Ego Networks Collection"]
    E --> |"Relabel nodes"| R["Relabeled Ego Networks"]
```

This transformation is particularly useful for node prediction tasks in larger graphs, as it allows the model to focus on local neighborhoods.

Sources: [graphgym/models/transform.py:11-38]()

### Edge Networks Transformation

The `edge_nets` transformation modifies the dataset for edge prediction tasks, effectively converting them to node classification tasks through a graph transformation:

```mermaid
flowchart TD
    original["Original Graph"] --> replicated["Multiple Replicated Graphs"]
    replicated --> relabeled["Relabeled Node IDs"]
    relabeled --> converted["Edge Labels Converted to Node Labels"]
```

Sources: [graphgym/models/transform.py:41-66]()

### Path Length Transformation

The `path_len` transformation calculates the shortest path between randomly sampled pairs of nodes and uses these as labels:

```python
def path_len(graph):
    '''get networks for mini batch shortest path prediction tasks'''
    # Compute shortest paths between random node pairs
    # Label these paths for prediction
```

This is especially useful for tasks like link prediction or path-based reasoning.

Sources: [graphgym/models/transform.py:68-92]()

## Usage and Configuration

### Configuring Transformations

Data transformations are configured through the GraphGym configuration system:

```yaml
dataset:
  # Pre-split transformations
  remove_feature: False  # Whether to remove node features
  augment_feature: ['node_degree']  # Features to augment
  augment_feature_dims: [5]  # Dimensions for augmented features
  augment_feature_repr: 'balanced'  # How to represent features
  augment_label: False  # Whether to augment labels
  augment_label_dims: 0  # Dimensions for augmented labels
  
  # Post-split transformations
  transform: null  # Type of transformation ('ego' or 'edge')
```

To enable feature augmentation, specify the features to add and their dimensions:

```yaml
dataset:
  augment_feature: ['node_degree', 'node_clustering_coefficient']
  augment_feature_dims: [5, 3]
```

Sources: [graphgym/loader.py:139-167](), [graphgym/models/feature_augment.py:316-328]()

### Integration in the Data Pipeline

The data transformation system is integrated into GraphGym's data pipeline via the `create_dataset()` function:

```mermaid
flowchart TD
    create_dataset["create_dataset()"] --> load["Load dataset"]
    load --> filter["Filter graphs"]
    filter --> dataset["Create GraphDataset"]
    dataset --> transform_before["Apply transform_before_split()"]
    transform_before --> split["Split dataset"]
    split --> transform_after["Apply transform_after_split()"]
    transform_after --> set_info["Set dataset info"]
```

Sources: [graphgym/loader.py:217-270]()

## Example: Feature Augmentation

Here's an example of how feature augmentation works in GraphGym:

1. Configure feature augmentation in your config file:
```yaml
dataset:
  augment_feature: ['node_degree', 'node_pagerank']
  augment_feature_dims: [5, 3]
  augment_feature_repr: 'balanced'
```

2. When `transform_before_split()` is called, it:
   - Creates a `FeatureAugment` object
   - Calls the appropriate feature functions to compute raw degree and PageRank values
   - Bins these values into 5 and 3 bins respectively with balanced distribution
   - Adds these features to the graph data

3. After augmentation, each node will have original features plus:
   - A 5-dimensional one-hot encoded node degree feature
   - A 3-dimensional one-hot encoded PageRank feature

Sources: [graphgym/loader.py:139-167](), [graphgym/models/feature_augment.py:42-329]()

## Extending the Transformation System

GraphGym supports extending the transformation system with custom components:

1. **Custom Feature Functions**: Register new feature functions via the registration system
2. **Custom Transformations**: Add new transformation functions and integrate them with `transform_before_split()` or `transform_after_split()`

To register a custom feature function:

```python
from graphgym.register import register_feature_augment

@register_feature_augment('my_feature')
def my_feature_fun(graph, **kwargs):
    # Compute and return some graph property
    return [property_value for node in graph.G.nodes]
```

Sources: [graphgym/models/feature_augment.py:134-136]()

---

# Page: Batch Processing

# Batch Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphgym/loader.py](graphgym/loader.py)
- [run/main.py](run/main.py)

</details>



This page documents the batch processing system in GraphGym, which enables efficient training by grouping graph data into batches. Batch processing is an essential part of the data pipeline, positioned between data loading/transformation and model training.

For information about dataset loading and transformation, see [Dataset Loading](#4.1) and [Data Transformation](#4.2).

## Overview

GraphGym uses PyTorch's `DataLoader` in conjunction with DeepSNAP's `Batch` functionality to create and process batches of graph data efficiently. This system handles the conversion of individual graph data structures into batched tensors that can be processed by graph neural networks.

```mermaid
flowchart LR
    subgraph "Data Pipeline"
        Dataset["GraphDataset"] --> |"create_loader()"| DataLoader["PyTorch DataLoader"]
        DataLoader --> |"Batch.collate()"| BatchedGraphs["Batched Graph Data"]
        BatchedGraphs --> Training["Training Loop"]
    end
```

Sources: [graphgym/loader.py:273-291]()

## Batch Creation Process

The batch creation process involves the following steps:

1. Datasets are created and split into training, validation, and test sets
2. For each dataset split, a `DataLoader` is created with appropriate parameters
3. The `Batch.collate()` function from DeepSNAP is used to combine multiple graphs into a single batch
4. During training, these loaders provide batches of data to the GNN models

```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant DatasetCreator as "create_dataset()"
    participant LoaderCreator as "create_loader()"
    participant DataLoader as "PyTorch DataLoader"
    participant Batch as "DeepSNAP Batch"
    participant TrainLoop as "Train Loop"
    
    Main->>DatasetCreator: Call create_dataset()
    DatasetCreator->>Main: Return datasets (train/val/test)
    Main->>LoaderCreator: Call create_loader(datasets)
    LoaderCreator->>DataLoader: Create DataLoader for each split
    LoaderCreator->>Main: Return loaders
    Main->>TrainLoop: Pass loaders
    TrainLoop->>DataLoader: Request next batch
    DataLoader->>Batch: Call Batch.collate()
    Batch->>DataLoader: Return batched graph data
    DataLoader->>TrainLoop: Return batch
```

Sources: [run/main.py:37-39](), [graphgym/loader.py:273-291]()

## DataLoader Configuration

GraphGym creates data loaders with different configurations for training and evaluation:

| Parameter | Training Loader | Validation/Test Loaders | Description |
|-----------|----------------|--------------------------|-------------|
| `batch_size` | `cfg.train.batch_size` | `cfg.train.batch_size` | Number of graphs in each batch |
| `shuffle` | `True` | `False` | Whether to shuffle the data |
| `collate_fn` | `Batch.collate()` | `Batch.collate()` | Function to collate individual samples |
| `num_workers` | `cfg.num_workers` | `cfg.num_workers` | Number of subprocesses for data loading |
| `pin_memory` | `False` | `False` | Whether to copy tensors to CUDA pinned memory |

The `create_loader` function creates these configured data loaders:

```python
def create_loader(datasets):
    loader_train = DataLoader(datasets[0],
                              collate_fn=Batch.collate(),
                              batch_size=cfg.train.batch_size,
                              shuffle=True,
                              num_workers=cfg.num_workers,
                              pin_memory=False)

    loaders = [loader_train]
    for i in range(1, len(datasets)):
        loaders.append(
            DataLoader(datasets[i],
                       collate_fn=Batch.collate(),
                       batch_size=cfg.train.batch_size,
                       shuffle=False,
                       num_workers=cfg.num_workers,
                       pin_memory=False))

    return loaders
```

Sources: [graphgym/loader.py:273-291]()

## DeepSNAP Batch.collate()

The heart of GraphGym's batch processing is the `Batch.collate()` method from DeepSNAP, which is used as the collate function for all data loaders. This function performs several important operations:

1. Combines multiple graph objects into a single batch
2. Stacks node features, edge features, and graph features into tensors
3. Adjusts edge indices to account for the batched structure
4. Handles node, edge, and graph-level tasks appropriately

```mermaid
classDiagram
    class DataLoader {
        +dataset: Dataset
        +batch_size: int
        +collate_fn: function
        +__iter__()
        +__next__()
    }
    
    class Batch {
        +graphs: List[Graph]
        +node_feature: Tensor
        +edge_feature: Tensor
        +edge_index: Tensor
        +graph_feature: Tensor
        +node_label: Tensor
        +edge_label: Tensor
        +graph_label: Tensor
        +batch: Tensor
        +static collate()
    }
    
    class Graph {
        +node_feature: Tensor
        +edge_feature: Tensor
        +edge_index: Tensor
        +graph_feature: Tensor
        +node_label: Tensor
        +edge_label: Tensor
        +graph_label: Tensor
    }
    
    DataLoader ..> Batch: uses
    Batch *-- Graph: contains
```

Sources: [graphgym/loader.py:274-276](), [graphgym/loader.py:284-289]()

## Configuring Batch Size

The batch size is a critical parameter that affects both training performance and memory usage. In GraphGym, the batch size is controlled by the `cfg.train.batch_size` configuration parameter.

Larger batch sizes generally lead to faster training but require more memory. When working with large graphs, a smaller batch size may be necessary to fit the data in GPU memory.

## Integration with Training Pipeline

The batch processing system is integrated with the training pipeline in GraphGym through the following steps:

1. Datasets are created in `create_dataset()`
2. Data loaders are created in `create_loader()`
3. Loaders are passed to the training function
4. During training, batches are obtained by iterating through the loader
5. Batched data is then passed to the GNN model for forward propagation

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        LoadData["load_dataset()"] --> CreateDataset["create_dataset()"]
        CreateDataset --> CreateLoader["create_loader()"]
        CreateLoader --> |"loaders"| Train["train()"]
        
        subgraph "Training Loop"
            Train --> |"for each epoch"| ForEachBatch["for batch in loader"]
            ForEachBatch --> Forward["model(batch)"]
            Forward --> Loss["compute_loss()"]
            Loss --> Backward["optimizer.backward()"]
            Backward --> Update["optimizer.step()"]
        end
    end
```

Sources: [run/main.py:37-52]()

## Parallel Data Loading

GraphGym supports parallel data loading to speed up the training process. This is controlled by the `cfg.num_workers` configuration parameter, which specifies the number of worker processes to use for data loading.

When `num_workers` is set to a value greater than 0, PyTorch's `DataLoader` will use multiple worker processes to load data in parallel, which can significantly reduce data loading time, especially for large datasets.

Sources: [graphgym/loader.py:277](), [graphgym/loader.py:288]()

## Conclusion

The batch processing system in GraphGym provides an efficient mechanism for handling graph data during training and evaluation. By leveraging PyTorch's `DataLoader` and DeepSNAP's `Batch.collate()` function, GraphGym can effectively batch graph data while preserving the graph structure.

Understanding this system is essential for optimizing training performance and memory usage when working with graph neural networks in GraphGym.

---

# Page: Training and Evaluation

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphgym/logger.py](graphgym/logger.py)
- [run/main.py](run/main.py)

</details>



This page provides an overview of GraphGym's training and evaluation system, explaining how models are trained and how their performance is assessed. For specific details about the training loop implementation, see [Training Loop](#5.1); for loss functions, see [Loss Functions](#5.2); for optimization strategies, see [Optimization](#5.3); and for logging mechanisms, see [Logging and Metrics](#5.4).

## Overview

GraphGym provides a comprehensive framework for training and evaluating Graph Neural Networks (GNNs). The training and evaluation process is highly configurable through the configuration system and follows a standard machine learning workflow. The system supports various training modes, evaluation metrics, and logging mechanisms.

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        direction TB
        cfg["Configuration"]
        model["GNN Model"]
        data["Data Loaders"]
        optim["Optimizer"]
        sched["Scheduler"]
        logger["Loggers"]
        
        cfg -->|controls| model
        cfg -->|controls| data
        cfg -->|controls| optim
        cfg -->|controls| sched
        cfg -->|controls| logger
        
        model -->|forward pass| train["train()"]
        data -->|batches| train
        optim -->|updates parameters| train
        sched -->|adjusts learning rate| train
        train -->|logs metrics| logger
    end
    
    subgraph "Evaluation Components"
        direction TB
        metrics["Evaluation Metrics"]
        custom["Custom Metrics"]
        default["Default Metrics"]
        agg["Results Aggregation"]
        
        metrics --> custom
        metrics --> default
        logger -->|writes stats| agg
    end
```

Sources: [run/main.py:35-53](), [graphgym/logger.py:160-213]()

## Training Setup

The training process in GraphGym is initialized in the main script. The system first sets up the necessary components based on the configuration:

1. Datasets and data loaders
2. Loggers for train, validation, and test splits
3. Model based on the specified architecture
4. Optimizer for parameter updates
5. Learning rate scheduler

```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant Config as "Configuration"
    participant Dataset as "create_dataset()"
    participant Loader as "create_loader()"
    participant Logger as "create_logger()"
    participant ModelBuilder as "create_model()"
    participant Optimizer as "create_optimizer()"
    participant Scheduler as "create_scheduler()"
    participant Train as "train()"
    
    Main->>Config: load_cfg()
    Main->>Dataset: create_dataset()
    Dataset-->>Main: datasets
    Main->>Loader: create_loader(datasets)
    Loader-->>Main: loaders
    Main->>Logger: create_logger()
    Logger-->>Main: loggers
    Main->>ModelBuilder: create_model()
    ModelBuilder-->>Main: model
    Main->>Optimizer: create_optimizer(model.parameters())
    Optimizer-->>Main: optimizer
    Main->>Scheduler: create_scheduler(optimizer)
    Scheduler-->>Main: scheduler
    Main->>Train: train(loggers, loaders, model, optimizer, scheduler)
```

Sources: [run/main.py:36-53]()

## Training Process

After setup, GraphGym executes the training process. The default training mode is 'standard', but the system supports custom training modes registered via the `train_dict` registry. The training function handles:

1. Epoch-based training loops
2. Forward and backward passes
3. Model parameter updates
4. Metrics calculation
5. Logging of results

The training process runs for a configurable number of epochs (`cfg.optim.max_epoch`) and evaluates the model on validation and test sets at regular intervals.

Sources: [run/main.py:49-53]()

## Evaluation Metrics

GraphGym automatically selects appropriate evaluation metrics based on the task type (regression, binary classification, or multi-class classification).

### Default Metrics

- **Regression tasks**: Mean Absolute Error (MAE), Mean Squared Error (MSE), Root Mean Squared Error (RMSE)
- **Binary classification tasks**: Accuracy, Precision, Recall, F1 Score, AUC-ROC
- **Multi-class classification tasks**: Accuracy

```mermaid
flowchart TD
    task["Task Type"]
    
    task -->|"regression"| reg["Regression Metrics"]
    task -->|"classification_binary"| bin["Binary Classification Metrics"]
    task -->|"classification_multi"| multi["Multi-class Classification Metrics"]
    
    reg --> mae["MAE"]
    reg --> mse["MSE"]
    reg --> rmse["RMSE"]
    
    bin --> acc1["Accuracy"]
    bin --> prec["Precision"]
    bin --> rec["Recall"]
    bin --> f1["F1 Score"]
    bin --> auc["AUC-ROC"]
    
    multi --> acc2["Accuracy"]
```

Sources: [graphgym/logger.py:89-132]()

### Custom Metrics

GraphGym also supports custom evaluation metrics that can be registered and used during evaluation. These custom metrics are specified in the configuration via `cfg.custom_metrics`.

Sources: [graphgym/logger.py:167-174]()

## Logging System

GraphGym uses a comprehensive logging system to track training progress and evaluation results. The `Logger` class maintains statistics for:

1. Basic metrics (loss, learning rate, parameter count, time per iteration)
2. Task-specific metrics (based on task type)
3. Custom metrics (user-defined)

```mermaid
classDiagram
    class Logger {
        +name: str
        +task_type: str
        +out_dir: str
        +tb_writer: SummaryWriter
        +reset()
        +update_stats()
        +write_epoch()
        +close()
        -_true: List
        -_pred: List
        -_loss: float
        -_iter: int
        -_custom_stats: Dict
    }
    
    Logger "1" --> "*" Metrics: calculates
    
    class Metrics {
        <<interface>>
        +classification_binary()
        +classification_multi()
        +regression()
    }
    
    class Output {
        <<interface>>
        +console_output
        +json_files
        +tensorboard
    }
    
    Logger "1" --> "*" Output: writes to
```

The logging system outputs results to:
- Console (configurable via `cfg.print`)
- JSON files (for later aggregation and analysis)
- TensorBoard (if enabled via `cfg.tensorboard_each_run`)

Sources: [graphgym/logger.py:34-218]()

## Results Aggregation

After multiple training runs (with different random seeds), GraphGym aggregates the results using the `agg_runs()` function. This provides statistical summaries of model performance across different runs, which is useful for assessing model robustness and variability.

Sources: [run/main.py:54-55]()

## Training Configuration Options

The training and evaluation process in GraphGym can be customized using various configuration parameters:

| Configuration | Description | Default |
|---------------|-------------|---------|
| `cfg.optim.max_epoch` | Maximum number of training epochs | - |
| `cfg.train.mode` | Training mode (standard or custom) | 'standard' |
| `cfg.custom_metrics` | List of custom metric functions to use | [] |
| `cfg.tensorboard_each_run` | Whether to log to TensorBoard | False |
| `cfg.metric_best` | Metric to use for selecting the best model | - |
| `cfg.seed` | Random seed for reproducibility | - |
| `cfg.print` | Where to print logs (file, stdout, or both) | 'both' |

Sources: [run/main.py:29-34](), [graphgym/logger.py:44-46](), [graphgym/logger.py:211-212]()

## Task Type Inference

GraphGym automatically infers the task type based on the dataset and configuration. This determines which evaluation metrics to use:

```mermaid
flowchart TD
    infer["infer_task()"]
    dataset["cfg.dataset.task_type"]
    dim_out["cfg.share.dim_out"]
    
    infer -->|check| dataset
    infer -->|check| dim_out
    
    dataset -->|"regression"| reg["regression"]
    dataset -->|"classification"| class["classification check"]
    
    class -->|"dim_out <= 2"| binary["classification_binary"]
    class -->|"dim_out > 2"| multi["classification_multi"]
    
    reg --> task["task_type"]
    binary --> task
    multi --> task
```

Sources: [graphgym/logger.py:220-229]()

---

# Page: Training Loop

# Training Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphgym/contrib/train/__init__.py](graphgym/contrib/train/__init__.py)
- [graphgym/contrib/train/example.py](graphgym/contrib/train/example.py)
- [graphgym/register.py](graphgym/register.py)
- [run/main.py](run/main.py)
- [run/main_pyg.py](run/main_pyg.py)

</details>



This page documents the training loop implementation in GraphGym - the core mechanism responsible for training and evaluating Graph Neural Network (GNN) models. The training loop handles the iterative process of feeding data through the model, computing losses, updating parameters, and evaluating model performance.

For information about loss functions specifically, see [Loss Functions](#5.2). For details about optimizers and schedulers, see [Optimization](#5.3).

## Training Loop Overview

The training loop in GraphGym follows a standard deep learning training paradigm with specific adaptations for graph-based data. It provides a flexible framework that supports both standard training and custom training routines through a registration system.

```mermaid
flowchart TD
    subgraph "Main Script Initialization"
        config["Configuration Loading"]
        dataLoaders["Create Data Loaders"]
        model["Create Model"]
        optimizer["Create Optimizer"]
        scheduler["Create Scheduler"]
        loggers["Create Loggers"]
    end

    subgraph "Training Loop"
        epoch["Epoch Loop"]
        train["train_epoch()"]
        eval["eval_epoch()"]
        checkpoint["Checkpoint Management"]
        logging["Logging & Metrics"]
    end

    subgraph "Inner Training Loop"
        batch["Batch Processing"]
        forward["Forward Pass"]
        loss["Loss Computation"]
        backward["Backward Pass"]
        update["Parameter Update"]
    end

    config --> dataLoaders
    config --> model
    config --> optimizer
    config --> scheduler
    config --> loggers

    dataLoaders --> train
    model --> train
    optimizer --> train
    scheduler --> train
    loggers --> train

    dataLoaders --> eval
    model --> eval
    loggers --> eval

    epoch --> train
    epoch --> eval
    epoch --> checkpoint
    epoch --> logging

    train --> batch
    batch --> forward
    forward --> loss
    loss --> backward
    backward --> update
```

Sources: [run/main.py:49-53](), [graphgym/contrib/train/example.py:49-74]()

## Standard Training Execution

The training process in GraphGym is initiated from the main script, which sets up all necessary components and then calls the appropriate training function. The training mode is determined by the configuration parameter `cfg.train.mode`.

```mermaid
sequenceDiagram
    participant Main as "main.py/main_pyg.py"
    participant Config as "cfg.train.mode"
    participant TrainDict as "train_dict"
    participant StandardTrain as "train()"
    participant CustomTrain as "custom_train()"
    
    Main->>Config: Check training mode
    
    alt mode == "standard"
        Main->>StandardTrain: train(loggers, loaders, model, optimizer, scheduler)
    else mode == custom
        Main->>TrainDict: Look up custom training function
        TrainDict->>CustomTrain: Invoke with same parameters
    end
    
    StandardTrain->>StandardTrain: Execute training loop
    CustomTrain->>CustomTrain: Execute custom training loop
```

Sources: [run/main.py:49-53](), [run/main_pyg.py:48-52]()

## Training Loop Components

### Epoch Management

The training loop iterates through epochs, with each epoch consisting of a training phase and potentially an evaluation phase. The evaluation frequency is controlled by configuration parameters and utility functions like `is_eval_epoch()`.

```python
# Pseudocode for the main training loop structure
for cur_epoch in range(start_epoch, cfg.optim.max_epoch):
    # Training phase
    train_epoch(loggers[0], loaders[0], model, optimizer, scheduler)
    loggers[0].write_epoch(cur_epoch)
    
    # Evaluation phase (if it's an evaluation epoch)
    if is_eval_epoch(cur_epoch):
        for i in range(1, num_splits):
            eval_epoch(loggers[i], loaders[i], model)
            loggers[i].write_epoch(cur_epoch)
            
    # Checkpoint saving (if it's a checkpoint epoch)
    if is_ckpt_epoch(cur_epoch):
        save_ckpt(model, optimizer, scheduler, cur_epoch)
```

Sources: [graphgym/contrib/train/example.py:59-67]()

### Training and Evaluation Phases

The training loop has two distinct phases:

1. **Training Phase** (`train_epoch`): Model is in training mode, processes batches, computes gradients, and updates parameters.
2. **Evaluation Phase** (`eval_epoch`): Model is in evaluation mode, computes forward passes without gradients to assess performance.

```mermaid
flowchart TD
    subgraph "train_epoch()"
        ta["model.train()"]
        tb["Loop through batches"]
        tc["optimizer.zero_grad()"]
        td["Forward pass: pred, true = model(batch)"]
        te["Compute loss"]
        tf["loss.backward()"]
        tg["optimizer.step()"]
        th["Update logger statistics"]
        ti["scheduler.step()"]
        
        ta --> tb --> tc --> td --> te --> tf --> tg --> th --> ti
    end
    
    subgraph "eval_epoch()"
        ea["model.eval()"]
        eb["Loop through batches"]
        ec["Forward pass: pred, true = model(batch)"]
        ed["Compute loss"]
        ee["Update logger statistics"]
        
        ea --> eb --> ec --> ed --> ee
    end
```

Sources: [graphgym/contrib/train/example.py:13-46]()

### Batch Processing

Each batch of graph data is processed through the following steps:

1. Send batch to the appropriate device (CPU/GPU)
2. Forward pass through the model
3. Compute loss between predictions and ground truth
4. Update model parameters (training phase only)
5. Log statistics about the batch processing

Sources: [graphgym/contrib/train/example.py:16-29](), [graphgym/contrib/train/example.py:36-46]()

## Checkpointing System

GraphGym includes a robust checkpointing system that allows training to be resumed from specific points. The checkpointing frequency is controlled by configuration parameters and utility functions like `is_ckpt_epoch()`.

Key features:
- Automatic checkpoint saving at specified intervals
- Automatic resumption from the latest checkpoint
- Checkpoint cleaning to manage disk space

Sources: [graphgym/contrib/train/example.py:51-52](), [graphgym/contrib/train/example.py:66-67](), [graphgym/contrib/train/example.py:70-71]()

## Customizing the Training Loop

One of GraphGym's key strengths is its support for custom training loops. This is achieved through a registration system that allows users to define and register their own training functions.

### Registration System

Custom training functions are registered using the `register_train` decorator/function and stored in the `train_dict` dictionary.

```mermaid
flowchart LR
    subgraph "Registration Mechanism"
        regFunc["register_train(name, function)"]
        trainDict["train_dict"]
        
        regFunc -->|"Adds to"| trainDict
    end
    
    subgraph "Usage in Main Script"
        cfg["cfg.train.mode"]
        main["main.py"]
        
        cfg -->|"Specifies mode"| main
        main -->|"Looks up in"| trainDict
        trainDict -->|"Returns function"| main
    end
```

Sources: [graphgym/register.py:17](), [graphgym/register.py:119-121](), [graphgym/contrib/train/example.py:76]()

### Example Custom Training Function

The example below illustrates how a custom training function is defined and registered:

```python
# Pseudocode for a custom training function
def train_example(loggers, loaders, model, optimizer, scheduler):
    # Initialize and possibly resume from checkpoint
    start_epoch = 0
    if cfg.train.auto_resume:
        start_epoch = load_ckpt(model, optimizer, scheduler)
    
    # Main training loop
    for cur_epoch in range(start_epoch, cfg.optim.max_epoch):
        # Training phase
        train_epoch(loggers[0], loaders[0], model, optimizer, scheduler)
        loggers[0].write_epoch(cur_epoch)
        
        # Evaluation phases (conditionally)
        if is_eval_epoch(cur_epoch):
            for i in range(1, len(loggers)):
                eval_epoch(loggers[i], loaders[i], model)
                loggers[i].write_epoch(cur_epoch)
                
        # Checkpoint saving (conditionally)
        if is_ckpt_epoch(cur_epoch):
            save_ckpt(model, optimizer, scheduler, cur_epoch)
            
    # Cleanup
    for logger in loggers:
        logger.close()
    if cfg.train.ckpt_clean:
        clean_ckpt()

# Register the custom training function
register_train('example', train_example)
```

Sources: [graphgym/contrib/train/example.py:49-76]()

## Configuration Parameters

The training loop behavior is controlled by various configuration parameters:

| Parameter | Description |
|-----------|-------------|
| `cfg.train.mode` | Training mode to use (standard or custom) |
| `cfg.train.auto_resume` | Whether to automatically resume from checkpoints |
| `cfg.train.ckpt_clean` | Whether to clean checkpoints after training |
| `cfg.optim.max_epoch` | Maximum number of training epochs |
| `cfg.train.eval_period` | How often to run evaluation (every N epochs) |
| `cfg.train.ckpt_period` | How often to save checkpoints (every N epochs) |

Sources: [graphgym/contrib/train/example.py:51-52](), [graphgym/contrib/train/example.py:59](), [graphgym/contrib/train/example.py:70-71](), [run/main.py:49-50]()

## Training Loop Data Flow

The following diagram illustrates the data flow through the training loop:

```mermaid
flowchart TD
    batch["Graph Batch Data"] -->|"to(device)"| deviceBatch["Batch on Device"]
    deviceBatch --> model["GNN Model"]
    model -->|"Forward Pass"| output["Predictions"]
    output --> loss["Loss Computation"]
    groundTruth["Ground Truth"] --> loss
    
    loss -->|"backward()"| gradients["Compute Gradients"]
    gradients --> optimizer["Optimizer Step"]
    optimizer --> parameters["Updated Parameters"]
    parameters --> model
    
    loss -->|"item()"| lossValue["Loss Value"]
    output -->|"detach().cpu()"| predCPU["Predictions on CPU"]
    groundTruth -->|"detach().cpu()"| trueCPU["Ground Truth on CPU"]
    
    predCPU --> logger["Logger"]
    trueCPU --> logger
    lossValue --> logger
    time["Time Measurement"] --> logger
```

Sources: [graphgym/contrib/train/example.py:16-29](), [graphgym/contrib/train/example.py:36-46]()

## Relationship to Other Components

The training loop interacts with several other GraphGym components:

1. **Models**: Receives models created via the model builder system
2. **Data Loaders**: Iterates through batches provided by data loaders
3. **Optimizers/Schedulers**: Updates model parameters and learning rates
4. **Loggers**: Records training progress and performance metrics
5. **Loss Functions**: Computes task-specific losses for gradient computation

Sources: [run/main.py:38-42](), [run/main_pyg.py:37-41]()

---

# Page: Loss Functions

# Loss Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphgym/loss.py](graphgym/loss.py)

</details>



This document details the loss function system in GraphGym, which provides mechanisms for computing losses between model predictions and ground truth targets during training. For information about the broader training process, see [Training Loop](#5.1) and for optimization strategies, see [Optimization](#5.3).

## Overview

GraphGym's loss system is designed to be flexible and extensible, supporting both built-in loss functions and custom implementations. The system centers around the `compute_loss` function, which processes model predictions and ground truth labels to produce a loss value and normalized predictions for metrics calculation.

Sources: [graphgym/loss.py:9-48]()

## Loss Computation Process

The loss computation in GraphGym follows a standardized pipeline:

1. Input tensors are normalized (dimensions are squeezed if needed)
2. Custom loss functions (if registered) are checked first
3. If no custom function applies, built-in losses are used based on configuration
4. The function returns both the computed loss and normalized predictions

### Loss Computation Flow Diagram

```mermaid
flowchart TD
    Input["compute_loss(pred, true)"] --> DimNorm["Dimension Normalization\npred.squeeze(-1)\ntrue.squeeze(-1)"]
    DimNorm --> CustomCheck{"Custom Loss Check\nfor func in register.loss_dict.values()"}
    CustomCheck -->|"func(pred, true) is not None"| CustomReturn["Return custom result"]
    CustomCheck -->|"All return None"| LossTypeCheck{"cfg.model.loss_fun check"}
    
    LossTypeCheck -->|"'cross_entropy'"| ShapeCheck{"pred.ndim > 1 && true.ndim == 1"}
    ShapeCheck -->|"True"| MultiClass["pred = F.log_softmax(pred, dim=-1)\nF.nll_loss(pred, true)"]
    ShapeCheck -->|"False"| BinaryML["true = true.float()\nbce_loss(pred, true)"]
    
    LossTypeCheck -->|"'mse'"| MSE["true = true.float()\nmse_loss(pred, true)"]
    LossTypeCheck -->|"other"| Error["ValueError"]
    
    MultiClass --> ReturnValue["return loss, normalized_pred"]
    BinaryML --> ReturnValue
    MSE --> ReturnValue
    CustomReturn --> ReturnValue
```

Sources: [graphgym/loss.py:9-48]()

## Built-in Loss Functions

GraphGym provides two built-in loss functions that handle most common machine learning tasks:

### Cross-Entropy Loss
Used for classification tasks and configured with `cfg.model.loss_fun = 'cross_entropy'`.

- **Multi-class classification**: When `pred` has multiple dimensions (output classes) and `true` is one-dimensional (class indices), the system applies `log_softmax` to the predictions and uses `nll_loss`.
- **Binary or multi-label classification**: For other cases, it applies `BCEWithLogitsLoss` which combines sigmoid activation and binary cross-entropy in one efficient operation.

### Mean Squared Error (MSE)
Used for regression tasks and configured with `cfg.model.loss_fun = 'mse'`.

- Applies standard mean squared error calculation using PyTorch's `MSELoss`.

For both loss types, the `cfg.model.size_average` parameter controls whether losses are averaged or summed over the batch.

Sources: [graphgym/loss.py:20-45]()

## Integration with Training Pipeline

Loss functions are a critical component in the training pipeline. The following diagram illustrates how `compute_loss` fits within the broader training process:

```mermaid
flowchart LR
    Batch["batch from dataloader"] --> GNNModel["model.forward(batch)"]
    GNNModel --> Pred["pred (model output)"]
    
    Batch --> TrueLabel["true (ground truth)"]
    
    Pred --> ComputeLoss["loss, pred = compute_loss(pred, true)"]
    TrueLabel --> ComputeLoss
    
    ComputeLoss --> LossValue["loss (scalar tensor)"]
    ComputeLoss --> NormPred["pred (normalized)"]
    
    LossValue --> Backward["loss.backward()"]
    Backward --> OptStep["optimizer.step()"]
    
    NormPred --> Metrics["logger.update_stats(loss, pred, true)"]
```

The normalized predictions returned by `compute_loss` are used not only for backpropagation but also for calculating evaluation metrics, providing a consistent interface for both loss computation and performance evaluation.

Sources: [graphgym/loss.py:9-48]()

## Customizing Loss Functions

GraphGym supports custom loss functions through a registration system. Custom implementations can be added to handle specialized tasks or novel loss formulations.

### Loss Function Registration System

```mermaid
flowchart TD
    CustomFunction["def my_custom_loss(pred, true):\n    # Custom logic\n    return loss, norm_pred"] --> RegisterFunction["register.register_loss('my_loss', my_custom_loss)"]
    RegisterFunction --> LossDict["register.loss_dict"]
    
    ComputeFunction["compute_loss(pred, true)"] --> IterateDict["for func in register.loss_dict.values()"]
    LossDict --> IterateDict
    
    IterateDict --> FuncCall["value = func(pred, true)"]
    FuncCall --> CheckValue{"value is not None"}
    CheckValue -->|"True"| ReturnValue["return value"]
    CheckValue -->|"False"| ContinueCheck["Continue to next or use built-in"]
```

When implementing a custom loss function:

1. Create a function that takes `pred` and `true` tensors as inputs
2. Return either a tuple `(loss, normalized_pred)` or `None` if the function doesn't apply
3. Register the function using GraphGym's registration system
4. The `compute_loss` function will automatically check all registered functions before falling back to built-in losses

Sources: [graphgym/loss.py:28-32]()

## Configuration Parameters

The loss function behavior is controlled through the following configuration parameters:

| Parameter | Description | Possible Values |
|-----------|-------------|----------------|
| `cfg.model.loss_fun` | Specifies which loss function to use | `'cross_entropy'`, `'mse'` |
| `cfg.model.size_average` | Controls whether losses are averaged or summed | `'mean'`, `'sum'` |

These parameters are typically set in the configuration files and can be modified to suit the specific requirements of different tasks.

Sources: [graphgym/loss.py:20-21](), [graphgym/loss.py:34-47]()

## Example Usage

In typical usage, the loss computation happens automatically as part of the training loop. The system determines which loss function to apply based on the configuration and model output format.

For classification tasks:
```yaml
model:
  loss_fun: cross_entropy
  size_average: mean
```

For regression tasks:
```yaml
model:
  loss_fun: mse
  size_average: mean
```

Sources: [graphgym/loss.py:34-45]()

---

# Page: Optimization

# Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphgym/models/feature_encoder.py](graphgym/models/feature_encoder.py)
- [graphgym/models/head.py](graphgym/models/head.py)
- [graphgym/models/pooling.py](graphgym/models/pooling.py)
- [graphgym/optimizer.py](graphgym/optimizer.py)
- [run/main.py](run/main.py)

</details>



This document provides a technical overview of the optimization components in GraphGym. It covers how optimizers and learning rate schedulers are configured, created, and integrated into the GNN training pipeline. For information about the training loop itself, see [Training Loop](#5.1), and for loss functions, see [Loss Functions](#5.2).

## Overview

GraphGym's optimization system provides a flexible, configuration-driven approach to managing model parameter updates during training. The system consists of two primary components:

1. **Optimizers** - Algorithms that update model parameters based on computed gradients
2. **Learning Rate Schedulers** - Mechanisms for adjusting learning rates throughout the training process

```mermaid
flowchart TD
    subgraph "Optimization System"
        cfg["cfg.optim"]
        create_optimizer["create_optimizer()"]
        create_scheduler["create_scheduler()"]
        optimizer_dict["register.optimizer_dict"]
        scheduler_dict["register.scheduler_dict"]
        
        cfg --> create_optimizer
        cfg --> create_scheduler
        optimizer_dict --> create_optimizer
        scheduler_dict --> create_scheduler
        
        create_optimizer --> optimizer["optimizer (Adam/SGD/Custom)"]
        create_scheduler --> scheduler["scheduler (None/Step/Cosine/Custom)"]
    end
    
    subgraph "Training Process"
        model["GNN Model"]
        forward["Forward Pass"]
        loss["Loss Computation"]
        backward["Backward Pass"]
        optim_step["optimizer.step()"]
        sched_step["scheduler.step()"]
        
        model --> forward
        forward --> loss
        loss --> backward
        backward --> optim_step
        optim_step --> sched_step
    end
    
    optimizer --> optim_step
    scheduler --> sched_step
```
**Diagram: Optimization System Overview**

Sources: [graphgym/optimizer.py:1-52](), [run/main.py:40-42]()

## Optimizer Configuration

GraphGym uses a configuration-driven approach for setting up optimizers. The optimizer settings are controlled through the `cfg.optim` configuration object.

### Built-in Optimizers

GraphGym provides two standard optimizers out of the box:

| Optimizer | Description | Key Parameters |
|-----------|-------------|----------------|
| `adam` | Adam optimizer | `base_lr`, `weight_decay` |
| `sgd` | Stochastic Gradient Descent | `base_lr`, `momentum`, `weight_decay` |

### Common Configuration Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `optimizer` | Type of optimizer to use (`adam` or `sgd`) | `adam` |
| `base_lr` | Base learning rate | `0.01` |
| `weight_decay` | L2 regularization strength | `0.0` |
| `momentum` | Momentum factor (for SGD) | `0.9` |

```mermaid
classDiagram
    class "create_optimizer()" {
        +Filter parameters that require gradients
        +Check for custom optimizers
        +Create optimizer based on configuration
        +Return the optimizer instance
    }
    
    class "Adam" {
        +lr: Base learning rate
        +weight_decay: L2 regularization
    }
    
    class "SGD" {
        +lr: Base learning rate
        +momentum: Momentum factor
        +weight_decay: L2 regularization
    }
    
    class "CustomOptimizer" {
        +Custom implementation
    }
    
    "create_optimizer()" --> "Adam": Creates if cfg.optim.optimizer == 'adam'
    "create_optimizer()" --> "SGD": Creates if cfg.optim.optimizer == 'sgd'
    "create_optimizer()" --> "CustomOptimizer": Creates if registered in optimizer_dict
```
**Diagram: Optimizer Creation Process**

Sources: [graphgym/optimizer.py:7-28]()

## Learning Rate Schedulers

Learning rate schedulers adjust the learning rate during training to improve convergence. GraphGym provides several scheduler options controlled through configuration.

### Built-in Schedulers

| Scheduler | Description | Key Parameters |
|-----------|-------------|----------------|
| `none` | Maintains a constant learning rate | - |
| `step` | Reduces learning rate at specified milestones | `steps`, `lr_decay` |
| `cos` | Reduces learning rate following a cosine curve | `max_epoch` |

### Common Configuration Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `scheduler` | Type of scheduler to use (`none`, `step`, or `cos`) | `none` |
| `steps` | Epochs at which to reduce learning rate (for `step`) | `[30, 60, 90]` |
| `lr_decay` | Factor by which to reduce learning rate (for `step`) | `0.1` |
| `max_epoch` | Maximum number of epochs (for `cos`) | `200` |

```mermaid
classDiagram
    class "create_scheduler()" {
        +Check for custom schedulers
        +Create scheduler based on configuration
        +Return the scheduler instance
    }
    
    class "StepLR" {
        +Uses very large step size
        +Effectively constant learning rate
    }
    
    class "MultiStepLR" {
        +milestones: When to reduce LR
        +gamma: Factor to reduce LR by
    }
    
    class "CosineAnnealingLR" {
        +T_max: Total epochs
        +Smoothly reduces LR
    }
    
    class "CustomScheduler" {
        +Custom implementation
    }
    
    "create_scheduler()" --> "StepLR": Creates if cfg.optim.scheduler == 'none'
    "create_scheduler()" --> "MultiStepLR": Creates if cfg.optim.scheduler == 'step'
    "create_scheduler()" --> "CosineAnnealingLR": Creates if cfg.optim.scheduler == 'cos'
    "create_scheduler()" --> "CustomScheduler": Creates if registered in scheduler_dict
```
**Diagram: Scheduler Creation Process**

Sources: [graphgym/optimizer.py:31-52]()

## Integration with Training Pipeline

The optimizer and scheduler are integrated into GraphGym's training pipeline as follows:

1. The optimizer and scheduler are created during the initialization phase of training
2. During each iteration of training:
   - Forward pass computes model predictions
   - Loss is calculated
   - Backward pass computes gradients
   - Optimizer updates parameters
   - Scheduler adjusts learning rate as needed

```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant OptimModule as "optimizer.py"
    participant TrainLoop as "Training Loop"
    participant Model as "GNN Model"
    
    Main->>OptimModule: create_optimizer(model.parameters())
    OptimModule-->>Main: optimizer
    
    Main->>OptimModule: create_scheduler(optimizer)
    OptimModule-->>Main: scheduler
    
    Main->>TrainLoop: train(loggers, loaders, model, optimizer, scheduler)
    
    loop For each epoch
        loop For each batch
            TrainLoop->>Model: Forward pass
            Model-->>TrainLoop: Predictions
            
            TrainLoop->>TrainLoop: Compute loss
            TrainLoop->>Model: Backward pass
            
            TrainLoop->>TrainLoop: optimizer.zero_grad()
            TrainLoop->>TrainLoop: optimizer.step()
        end
        
        TrainLoop->>TrainLoop: scheduler.step()
        TrainLoop->>TrainLoop: Evaluation and logging
    end
```
**Diagram: Optimization in Training Pipeline**

Sources: [run/main.py:40-52]()

## Extending the Optimization System

GraphGym's optimization system can be extended with custom optimizers and schedulers through the registration system.

### Registering Custom Optimizers

Custom optimizers can be implemented and registered in the `register.optimizer_dict` dictionary. When `create_optimizer()` is called, it first checks for custom implementations before falling back to the built-in options.

### Registering Custom Schedulers

Similarly, custom schedulers can be implemented and registered in the `register.scheduler_dict` dictionary. The `create_scheduler()` function will check for custom implementations before using the built-in schedulers.

```mermaid
flowchart TD
    subgraph "Customization Process"
        custom_optimizer["Custom Optimizer Implementation"]
        custom_scheduler["Custom Scheduler Implementation"]
        
        register_optimizer["register_optimizer()"]
        register_scheduler["register_scheduler()"]
        
        optimizer_dict["register.optimizer_dict"]
        scheduler_dict["register.scheduler_dict"]
        
        custom_optimizer --> register_optimizer
        register_optimizer --> optimizer_dict
        
        custom_scheduler --> register_scheduler
        register_scheduler --> scheduler_dict
    end
    
    subgraph "Usage in System"
        create_optimizer["create_optimizer()"]
        create_scheduler["create_scheduler()"]
        
        optimizer_dict --> create_optimizer
        scheduler_dict --> create_scheduler
    end
```
**Diagram: Registration of Custom Optimizers and Schedulers**

Sources: [graphgym/optimizer.py:10-14](), [graphgym/optimizer.py:33-37]()

## Example Configuration

Below is an example of how to configure the optimization components in a GraphGym configuration file:

```yaml
optim:
  optimizer: adam
  base_lr: 0.001
  weight_decay: 0.0001
  
  scheduler: cos
  max_epoch: 300
```

This configuration uses the Adam optimizer with a learning rate of 0.001 and weight decay of 0.0001, along with a cosine annealing learning rate scheduler that runs for 300 epochs.

Sources: [graphgym/optimizer.py:1-52]()

---

# Page: Logging and Metrics

# Logging and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [graphgym/logger.py](graphgym/logger.py)

</details>



This document describes the logging and metrics system in GraphGym, which is responsible for tracking, computing, and presenting performance metrics and statistics during model training, validation, and testing. The system provides comprehensive evaluation capabilities for different task types and allows for custom metric integration.

For information about training and evaluation loops, see [Training Loop](#5.1). For details on optimizers and training strategies, see [Optimization](#5.3).

## Logger Architecture

GraphGym's logging system is built around the `Logger` class, which handles metrics collection, computation, and output to various destinations. Each experiment typically creates multiple loggers - one each for training, validation, and testing phases.

```mermaid
classDiagram
    class Logger {
        +name: str
        +task_type: str
        +_epoch_total: int
        +_time_total: float
        +out_dir: str
        +tb_writer: SummaryWriter
        +reset()
        +basic()
        +custom()
        +classification_binary()
        +classification_multi()
        +regression()
        +update_stats()
        +write_epoch()
        +close()
    }

    class CustomMetrics {
        +register_metric(name, func)
    }

    class OutputChannels {
        +File: JSON
        +Console: Stdout
        +TensorBoard: SummaryWriter
    }

    Logger --> CustomMetrics: uses
    Logger --> OutputChannels: outputs to
```

The `Logger` class maintains internal state about metrics, losses, and timing during training or evaluation. It provides methods to update statistics and output them at appropriate intervals.

Sources: [graphgym/logger.py:34-218]()

## Logging Setup and Configuration

The logging system can be configured to output to different destinations (file, stdout, or both). This is controlled through the GraphGym configuration system.

```mermaid
flowchart TD
    Config["Configuration System"] --> LoggingSetup["setup_printing()"]
    LoggingSetup --> FileHandler["File Handler"]
    LoggingSetup --> StdoutHandler["Stdout Handler"]
    
    FileHandler --> LoggingLog["logging.log"]
    
    Config --> CreateLogger["create_logger()"]
    CreateLogger --> TrainLogger["Logger(name='train')"]
    CreateLogger --> ValLogger["Logger(name='val')"]
    CreateLogger --> TestLogger["Logger(name='test')"]
    
    subgraph "Logger Outputs"
        TrainLogger --> TrainStats["train/stats.json"]
        ValLogger --> ValStats["val/stats.json"]
        TestLogger --> TestStats["test/stats.json"]
        
        TrainLogger --> TensorBoard["TensorBoard (if enabled)"]
        ValLogger --> TensorBoard
        TestLogger --> TensorBoard
    end
```

The logging configuration includes:

- **Output destination**: File, stdout, or both (`cfg.print`)
- **Logging directory**: Where log files are stored (`cfg.run_dir`)
- **TensorBoard support**: Enable/disable TensorBoard logging (`cfg.tensorboard_each_run`)
- **Precision**: Number of decimal places for reported metrics (`cfg.round`)

Sources: [graphgym/logger.py:13-31](), [graphgym/logger.py:232-243]()

## Metrics System

The metrics system automatically computes appropriate performance metrics based on the task type (binary classification, multi-class classification, or regression).

### Built-in Metrics

GraphGym provides built-in metrics for common task types:

| Task Type | Available Metrics |
|-----------|------------------|
| Binary Classification | Accuracy, Precision, Recall, F1 Score, AUC |
| Multi-class Classification | Accuracy |
| Regression | MAE (Mean Absolute Error), MSE (Mean Squared Error), RMSE (Root Mean Squared Error) |

The task type is inferred automatically based on configuration parameters:

```mermaid
flowchart LR
    InferTask["infer_task()"] --> CheckTaskType
    
    CheckTaskType{{"cfg.dataset.task_type?"}}
    CheckTaskType -->|"classification"| CheckLabels
    CheckTaskType -->|"regression"| Regression["task_type = 'regression'"]
    
    CheckLabels{{"num_label ≤ 2?"}}
    CheckLabels -->|"Yes"| Binary["task_type = 'classification_binary'"]
    CheckLabels -->|"No"| MultiClass["task_type = 'classification_multi'"]
```

Sources: [graphgym/logger.py:96-132](), [graphgym/logger.py:220-229]()

## Statistics Tracking

The `Logger` class tracks several types of statistics:

### Basic Statistics

- **Loss**: Average loss value
- **Learning Rate**: Current learning rate
- **Parameters**: Number of model parameters
- **Time per Iteration**: Average time per training iteration
- **GPU Memory Usage**: Current GPU memory usage (if available)

### Task-specific Metrics

Metrics are computed based on the task type when `write_epoch()` is called:

- For binary classification: accuracy, precision, recall, F1, AUC
- For multi-class classification: accuracy
- For multi-label classification: accuracy
- For regression: MAE, MSE, RMSE

### Custom Statistics

Custom statistics can be passed to the `update_stats()` method as keyword arguments.

```mermaid
flowchart TD
    UpdateStats["update_stats(true, pred, loss, lr, time_used, params, **kwargs)"] --> TrackBasic["Track basic stats"]
    UpdateStats --> StorePred["Store predictions"]
    UpdateStats --> StoreTrue["Store true values"]
    UpdateStats --> StoreCustom["Store custom stats from kwargs"]
    
    WriteEpoch["write_epoch(cur_epoch)"] --> ComputeBasic["Compute basic stats"]
    WriteEpoch --> CheckCustomMetrics["Check for custom metrics"]
    WriteEpoch --> ComputeTaskStats["Compute task-specific stats"]
    WriteEpoch --> LoggingInfo["Log to console"]
    WriteEpoch --> JsonOutput["Write to JSON"]
    WriteEpoch --> TensorboardOutput["Write to TensorBoard (if enabled)"]
    WriteEpoch --> ResetStats["Reset statistics"]
```

Sources: [graphgym/logger.py:67-87](), [graphgym/logger.py:142-158](), [graphgym/logger.py:163-213]()

## Custom Metrics

GraphGym supports custom metrics through its registration system. Custom metrics are functions that take true labels, predictions, and the task type as inputs and return a metric value.

```mermaid
flowchart LR
    CustomMetric["Custom Metric Function"] --> RegisterMetric["register.metric_dict[name] = function"]
    
    ConfigMetrics["cfg.custom_metrics list"] --> WriteEpoch["Logger.write_epoch()"]
    WriteEpoch --> LookupMetric["Look up metric in register.metric_dict"]
    LookupMetric --> ComputeMetric["Compute custom metric"]
    ComputeMetric --> AddToStats["Add to task_stats dictionary"]
```

Custom metrics are specified in the configuration via `cfg.custom_metrics` list. When `write_epoch()` is called, these custom metrics are computed and included in the output.

If no custom metrics are specified, the logger falls back to the default metrics for the task type.

Sources: [graphgym/logger.py:163-184]()

## Usage Example

The logger is typically created at the beginning of training and updated after each iteration:

1. **Setup**: Create loggers for train, validation, and test sets
```python
loggers = create_logger()  # Creates train, val, test loggers
```

2. **Update Statistics**: After each batch/iteration
```python
# During training loop
loggers[0].update_stats(
    true=true_labels,
    pred=predictions,
    loss=loss.item(),
    lr=optimizer.param_groups[0]['lr'],
    time_used=batch_time,
    params=params,
    # Optional custom statistics
    gradient_norm=grad_norm
)
```

3. **Report Epoch Results**: At the end of each epoch
```python
loggers[0].write_epoch(cur_epoch)  # Write training statistics
```

4. **Cleanup**: Close loggers at the end
```python
for logger in loggers:
    logger.close()
```

Sources: [graphgym/logger.py:142-158](), [graphgym/logger.py:163-213]()

## Output Format and Visualization

Logger outputs statistics in multiple formats:

1. **Console Output**: Human-readable statistics printed to the console during training
2. **JSON Files**: Detailed statistics saved as JSON files in the run directory
3. **TensorBoard**: If enabled, metrics are sent to TensorBoard for visualization

For each logger (train, val, test), statistics are stored in a corresponding subdirectory within the run directory:
- `{cfg.run_dir}/train/stats.json`
- `{cfg.run_dir}/val/stats.json`
- `{cfg.run_dir}/test/stats.json`

This enables easy post-processing, visualization, and comparison of experimental results.

Sources: [graphgym/logger.py:206-212]()

---

# Page: Experiment Orchestration

# Experiment Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run/parallel.sh](run/parallel.sh)
- [run/run_batch.sh](run/run_batch.sh)
- [run/run_batch_pyg.sh](run/run_batch_pyg.sh)

</details>



## Purpose and Scope

This document explains GraphGym's experiment orchestration system, which enables users to efficiently run, manage, and analyze batches of Graph Neural Network (GNN) experiments. The focus is on the tooling and workflows that facilitate systematic exploration of the GNN design space through controlled experimentation. For information about the configuration system itself, see [Configuration System](#2), and for details on training and evaluation processes, see [Training and Evaluation](#5).

## Overview

GraphGym's experiment orchestration is designed to support large-scale experimentation, allowing researchers to:

1. Generate multiple experiment configurations using grid search
2. Execute experiments in parallel with managed concurrency
3. Automatically aggregate and analyze results

```mermaid
flowchart TD
    subgraph "Configuration Generation"
        config["Base Config (.yaml)"] --> cfg_gen["configs_gen.py"]
        grid["Grid File (.txt)"] --> cfg_gen
        budget["Budget Config (.yaml)"] -.-> cfg_gen
        cfg_gen --> exp_configs["Generated Configs"]
    end
    
    subgraph "Parallel Execution"
        exp_configs --> parallel["parallel.sh"]
        parallel --> exp1["Experiment 1"]
        parallel --> exp2["Experiment 2"]
        parallel --> expN["Experiment N..."]
    end
    
    subgraph "Result Collection"
        exp1 --> res1["Results 1"]
        exp2 --> res2["Results 2"]
        expN --> resN["Results N..."]
    end
    
    subgraph "Result Aggregation"
        res1 --> agg["agg_batch.py"]
        res2 --> agg
        resN --> agg
        agg --> agg_results["Aggregated Results"]
    end
```

Sources: [README.md:15-20]()

## Configuration Generation

The first step in orchestrating experiments is generating configuration files for each experiment variant using GraphGym's configuration system.

### Base Configuration and Grid Files

The configuration generation process combines:

- **Base Configuration File**: A YAML file defining the default parameters (e.g., `configs/example.yaml`)
- **Grid File**: A text file specifying parameter variations (e.g., `grids/example.txt`)
- **Budget Configuration File** (Optional): Controls computational budget by auto-adjusting hidden dimensions

```mermaid
flowchart LR
    subgraph "Input Files"
        base["Base Config\n(example.yaml)"] --> gen["configs_gen.py"]
        grid["Grid File\n(example.txt)"] --> gen
        budget["Budget Config\n(Optional)"] -.-> gen
    end
    
    subgraph "Generated Configs"
        gen --> cfg1["Config 1\ndataset: Cora\nmodel: GCN"]
        gen --> cfg2["Config 2\ndataset: Cora\nmodel: GAT"]
        gen --> cfg3["Config 3\ndataset: PubMed\nmodel: GCN"]
        gen --> cfg4["Config 4\ndataset: PubMed\nmodel: GAT"]
        gen --> cfgN["..."]
    end
```

### Configuration Generation Command

To generate experiment configurations:

```bash
python configs_gen.py --config configs/example.yaml \
  --config_budget configs/example.yaml \
  --grid grids/example.txt \
  --out_dir configs
```

This will produce multiple configuration files in the output directory (e.g., `configs/example_grid_example/`), one for each combination of parameters specified in the grid file.

Sources: [run/run_batch.sh:8-14](), [README.md:229-249]()

## Parallel Execution

Once the configuration files are generated, GraphGym can execute the experiments in parallel with controlled concurrency.

### Parallel Execution System

The `parallel.sh` script implements a job queue system that:

1. Takes a directory of configuration files as input
2. Launches experiments up to a maximum concurrent job limit
3. Automatically starts new jobs as running jobs complete
4. Handles clean termination when interrupted (via SIGINT)

```mermaid
flowchart TB
    parallel["parallel.sh"] --> loop["For each config file"]
    
    loop --> check["Check if MAX_JOBS\nreached"]
    check -->|"Yes"| wait["Wait for a job\nto complete"]
    check -->|"No"| launch["Launch job"]
    
    wait --> launch
    launch --> job["python main.py\n--cfg CONFIG\n--repeat REPEAT\n--mark_done"]
    
    job --> results["Experiment Results"]
```

Sources: [run/parallel.sh:1-21]()

### Parallel Execution Command

To execute experiments in parallel:

```bash
bash parallel.sh configs/example_grid_example 3 8
```

This runs all configurations in the specified directory, repeating each experiment 3 times with different random seeds, and running up to 8 jobs concurrently.

### Ensuring Experiment Completion

GraphGym typically runs the parallel execution multiple times to ensure all experiments complete successfully:

```bash
bash parallel.sh configs/example_grid_example 3 8
# Rerun to catch any missed experiments
bash parallel.sh configs/example_grid_example 3 8
# Rerun again for good measure
bash parallel.sh configs/example_grid_example 3 8
```

Each run only executes experiments that haven't been marked as done, so subsequent runs catch any experiments that failed or were interrupted.

Sources: [run/run_batch.sh:16-21](), [README.md:256-262]()

## Result Management

After experiments complete, GraphGym provides tools for aggregating and analyzing the results.

### Result Directory Structure

Results are organized hierarchically:

```
results/example_grid_example/
├── config1/
│   ├── 1/                  # First random seed
│   ├── 2/                  # Second random seed
│   ├── 3/                  # Third random seed
│   └── agg/                # Aggregated across seeds
├── config2/
│   └── ...
└── agg/                    # Aggregated across configs
    ├── val.csv             # Validation results at final epoch
    ├── val_best.csv        # Best validation results
    ├── test.csv            # Test results at final epoch
    └── test_best.csv       # Test results at best validation epoch
```

### Result Aggregation Command

To aggregate results across all experiments:

```bash
python agg_batch.py --dir results/example_grid_example
```

This generates aggregate statistics in the `results/example_grid_example/agg/` directory, including CSV files with performance metrics for all model configurations.

```mermaid
flowchart TD
    subgraph "Individual Experiment Results"
        config1["Config 1 Results"]
        config2["Config 2 Results"]
        configN["Config N Results..."]
    end
    
    config1 --> agg_batch["agg_batch.py"]
    config2 --> agg_batch
    configN --> agg_batch
    
    agg_batch --> agg_dir["Aggregated Results Directory"]
    
    subgraph "Aggregated Result Files"
        agg_dir --> val["val.csv"]
        agg_dir --> val_best["val_best.csv"]
        agg_dir --> test["test.csv"]
        agg_dir --> test_best["test_best.csv"]
    end
```

Sources: [run/run_batch.sh:23-24](), [README.md:265-276]()

## Complete Batch Experiment Workflow

The complete workflow for running batch experiments is encapsulated in the `run_batch.sh` script. This shell script coordinates all the steps described above:

1. Generate configurations using `configs_gen.py`
2. Run the experiments in parallel using `parallel.sh`, with multiple passes to ensure completion
3. Aggregate results using `agg_batch.py`

```bash
# Example batch script
CONFIG=example
GRID=example
REPEAT=3
MAX_JOBS=8

# Generate configs
python configs_gen.py --config configs/${CONFIG}.yaml \
  --config_budget configs/${CONFIG}.yaml \
  --grid grids/${GRID}.txt \
  --out_dir configs

# Run experiments
bash parallel.sh configs/${CONFIG}_grid_${GRID} $REPEAT $MAX_JOBS
bash parallel.sh configs/${CONFIG}_grid_${GRID} $REPEAT $MAX_JOBS
bash parallel.sh configs/${CONFIG}_grid_${GRID} $REPEAT $MAX_JOBS

# Aggregate results
python agg_batch.py --dir results/${CONFIG}_grid_${GRID}
```

Sources: [run/run_batch.sh:1-25]()

## Alternative Backends

GraphGym supports both DeepSNAP (default) and PyTorch Geometric (PyG) backends. For PyG, the workflow is similar but uses `run_batch_pyg.sh` instead, which invokes `main_pyg.py` rather than `main.py`.

```bash
# PyG backend execution
bash run_batch_pyg.sh
```

This allows users to leverage the same experimental framework with different GNN implementations.

Sources: [run/run_batch_pyg.sh:1-25](), [README.md:177-188]()

## Result Analysis

After aggregating results, researchers can use GraphGym's analysis tools to visualize and interpret experiment outcomes. The package includes a Jupyter notebook (`analysis/example.ipynb`) that automatically generates visualizations comparing different model configurations.

This analysis capability is particularly useful for understanding which GNN design choices are most effective for specific tasks, as demonstrated in GraphGym's example use cases such as the "Design Space for Graph Neural Networks" paper.

Sources: [README.md:280-288]()

## Conclusion

GraphGym's experiment orchestration system provides a robust framework for conducting systematic explorations of the GNN design space. By automating configuration generation, parallel execution, and result aggregation, it enables researchers to efficiently run large-scale experiments and identify optimal GNN designs for their specific applications.

---

# Page: Batch Experiments

# Batch Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run/parallel.sh](run/parallel.sh)
- [run/run_batch.sh](run/run_batch.sh)
- [run/run_batch_pyg.sh](run/run_batch_pyg.sh)

</details>



This document explains how to configure and run batch experiments in GraphGym. Batch experiments allow you to systematically explore the design space of Graph Neural Networks (GNNs) by running multiple model configurations in parallel. For information about running a single experiment, see [Basic Usage](#1.2), and for details on parallel execution, see [Parallel Execution](#6.2).

## Overview of Batch Experiments

Batch experiments in GraphGym enable running numerous GNN configurations as part of a single experiment campaign. This is particularly useful for:

1. Exploring the GNN design space (architecture, hyperparameters)
2. Comparing model performance across different datasets
3. Conducting systematic ablation studies
4. Parameter sensitivity analysis

```mermaid
flowchart TD
    subgraph "Batch Experiment Workflow"
        base["Base Config File (YAML)"] --> config_gen["configs_gen.py"]
        grid["Grid File (TXT)"] --> config_gen
        budget["Budget Config (optional)"] --> config_gen
        
        config_gen --> configs["Generated Config Files"]
        configs --> parallel["parallel.sh"]
        
        parallel --> exp1["Experiment 1"]
        parallel --> exp2["Experiment 2"]
        parallel --> expN["Experiment N"]
        
        exp1 --> results["Results Directory"]
        exp2 --> results
        expN --> results
        
        results --> agg["agg_batch.py"]
        agg --> analysis["Analysis & Visualization"]
    end
```

*Sources: [README.md:155-276](), [run/run_batch.sh:1-25]()*

## Setting Up Batch Experiments

To set up a batch experiment in GraphGym, you need three key components:

1. **Base Configuration File**: A YAML file that defines the base architecture and experiment settings
2. **Grid File**: A TXT file that defines the dimensions along which to vary the base configuration
3. **Optional Budget Configuration**: Controls computational resources by adjusting the hidden dimension size

### Base Configuration File

The base configuration file is a standard GraphGym YAML file that defines the default settings for all experiments in the batch.

*Sources: [README.md:200-207]()*

### Grid File Structure

The grid file defines which parameters to vary and what values to use. Each line in a grid file typically follows this format:

```
parameter_name parameter_values
```

For example:
```
gnn.layers [2,3,4]
gnn.dim_inner [64,128]
dataset.name ['ogbg-molhiv','ogbg-molpcba']
```

This would create experiments for all combinations of these parameters (2×3×2 = 12 experiments).

*Sources: [README.md:240-245]()*

### Optional Budget Configuration

GraphGym allows controlling the computational budget for experiments by automatically adjusting hidden dimensions. This helps ensure fair comparisons between architectures.

*Sources: [README.md:234-238]()*

## Generating Configuration Files

Configuration files for all experiments in the batch are generated using the `configs_gen.py` script. This takes the base config, grid file, and optional budget config as inputs.

```mermaid
flowchart LR
    subgraph "Configuration Generation"
        direction TB
        
        base["Base Config\n(example.yaml)"] --> configs_gen["configs_gen.py"]
        grid["Grid File\n(example.txt)"] --> configs_gen
        budget["Budget Config\n(optional)"] --> configs_gen
        
        configs_gen --> out["Output Directory\n(configs/)"]
        
        out --> conf1["config_1.yaml"]
        out --> conf2["config_2.yaml"]
        out --> confN["config_N.yaml"]
    end
```

Example command:

```bash
python configs_gen.py --config configs/example.yaml \
  --config_budget configs/example.yaml \
  --grid grids/example.txt \
  --out_dir configs
```

This creates a set of configuration files in the specified output directory, with naming convention `${CONFIG}_grid_${GRID}`.

*Sources: [run/run_batch.sh:8-14](), [README.md:247-254]()*

## Running Batch Experiments

Once the configuration files are generated, you can run the batch of experiments using the `parallel.sh` script:

```bash
bash parallel.sh configs/${CONFIG}_grid_${GRID} $REPEAT $MAX_JOBS
```

Where:
- `configs/${CONFIG}_grid_${GRID}` is the directory containing the generated configuration files
- `$REPEAT` is the number of times to repeat each experiment (with different random seeds)
- `$MAX_JOBS` is the maximum number of concurrent jobs to run

```mermaid
flowchart TD
    subgraph "Parallel Execution"
        configs["Configuration Files Directory"] --> parallel["parallel.sh"]
        repeat["Number of Repeats"] --> parallel
        max_jobs["Maximum Concurrent Jobs"] --> parallel
        
        parallel --> job_queue["Job Queue"]
        
        job_queue --> job1["Job 1\nConfig A, Seed 1"]
        job_queue --> job2["Job 2\nConfig A, Seed 2"]
        job_queue --> job3["Job 3\nConfig B, Seed 1"]
        job_queue --> jobN["...\nMore Jobs"]
        
        subgraph "Job Execution"
            direction LR
            main_py["main.py / main_pyg.py"] --> train["Training Process"]
            train --> results["Results Storage"]
        end
        
        job1 --> main_py
        job2 --> main_py
        job3 --> main_py
        jobN --> main_py
    end
```

The `parallel.sh` script:
1. Takes all YAML files in the specified directory
2. Launches each configuration as a separate process
3. Maintains a maximum number of concurrent jobs
4. Waits for all jobs to complete

*Sources: [run/parallel.sh:1-21](), [run/run_batch.sh:16-21](), [README.md:255-262]()*

## Result Structure and Analysis

After running a batch of experiments, results are organized in the following structure:

```
results/${CONFIG}_grid_${GRID}/
├── config_1/
│   ├── 1/               # First random seed
│   ├── 2/               # Second random seed
│   └── agg/             # Aggregated results across seeds
├── config_2/
│   ├── ...
└── agg/                 # Aggregated results across all configurations
    ├── val.csv          # Validation results at final epoch
    ├── val_best.csv     # Best validation results
    ├── test.csv         # Test results at final epoch
    └── test_best.csv    # Test results at epoch with best validation
```

The aggregation of results is handled by the `agg_batch.py` script:

```bash
python agg_batch.py --dir results/${CONFIG}_grid_${GRID}
```

This script compiles metrics across all experiments and creates CSV files in the `agg/` directory for analysis.

*Sources: [run/run_batch.sh:23-24](), [README.md:265-275]()*

## Visualizing and Analyzing Results

GraphGym provides tools for analyzing batch experiment results in the `analysis` directory. You can use the provided Jupyter notebooks to automatically generate visualizations and insights from your experiments.

Example usage:
```bash
cd analysis
jupyter notebook
example.ipynb   # automatically provide an overview of a batch of experiments
```

The analysis tools can:
1. Compare performance across different model architectures
2. Identify the most important design choices
3. Visualize the effect of specific parameters on model performance
4. Generate tables and plots for reporting results

*Sources: [README.md:281-288]()*

## Example Batch Experiment

A complete example of running a batch experiment in GraphGym is provided in `run/run_batch.sh`. This script:

1. Defines the base configuration (`example.yaml`)
2. Specifies the grid file for parameter exploration (`example.txt`)
3. Generates configuration files
4. Runs all experiments in parallel with 3 random seeds each
5. Aggregates and analyzes the results

Additional variations exist for different backends, such as `run_batch_pyg.sh` for the PyTorch Geometric backend.

*Sources: [run/run_batch.sh:1-25](), [run/run_batch_pyg.sh:1-25]()*

## Advanced Use Cases

Batch experiments are a key feature for several research papers using GraphGym:

1. **Design Space for Graph Neural Networks (NeurIPS 2020)** - Explored 315K GNN designs in the first round and 96 focused designs in the second round
2. **Identity-aware Graph Neural Networks (AAAI 2021)** - Used batch experiments to compare ID-GNN against baseline models
3. **Relational Multi-Task Learning (ICLR 2022)** - Leveraged batch experiments for meta-learning across graph tasks

These papers demonstrate how batch experiments can be used to systematically explore the GNN design space and make robust conclusions about model architecture choices.

*Sources: [README.md:323-386]()*

---

# Page: Parallel Execution

# Parallel Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphgym/utils/device.py](graphgym/utils/device.py)
- [run/configs/example_cpu.yaml](run/configs/example_cpu.yaml)
- [run/parallel.sh](run/parallel.sh)
- [run/run_batch.sh](run/run_batch.sh)
- [run/run_batch_pyg.sh](run/run_batch_pyg.sh)
- [run/run_single_cpu.sh](run/run_single_cpu.sh)

</details>



This document explains GraphGym's parallel execution system, which enables running multiple experiments concurrently across CPUs or GPUs. For information about batch experiment configuration, see [Batch Experiments](#6.1), and for details on result aggregation, see [Result Aggregation](#6.3).

## Overview

GraphGym's parallel execution system allows researchers to run multiple GNN experiments simultaneously, maximizing hardware utilization and research throughput. The system handles:

- Parallel execution of multiple configurations
- Automatic GPU selection and resource management
- Experiment repetition with different random seeds
- Failure handling and experiment retry mechanisms

Sources: [run/parallel.sh](), [run/run_batch.sh](), [run/run_batch_pyg.sh]()

## Parallel Execution Architecture

The parallel execution system consists of shell scripts and Python utilities that work together to distribute and manage experiments.

```mermaid
flowchart TB
    subgraph "Experiment Generation"
        config_gen["configs_gen.py"]
        config_files["Config Files (.yaml)"]
    end

    subgraph "Parallel Execution"
        parallel["parallel.sh"]
        max_jobs["MAX_JOBS parameter"]
        job_control["Process Control & Waiting"]
    end
    
    subgraph "Device Management"
        auto_select["auto_select_device()"]
        get_gpu_mem["get_gpu_memory_map()"]
        device_selection["GPU Selection Strategy"]
    end
    
    subgraph "Experiment Runs"
        job1["python main.py --cfg config1.yaml"]
        job2["python main.py --cfg config2.yaml"]
        job3["python main.py --cfg config3.yaml"]
        jobN["..."]
    end

    config_gen --> config_files
    config_files --> parallel
    max_jobs --> parallel
    parallel --> job_control
    job_control --> job1
    job_control --> job2
    job_control --> job3
    job_control --> jobN
    
    job1 --> auto_select
    job2 --> auto_select
    job3 --> auto_select
    
    auto_select --> get_gpu_mem
    get_gpu_mem --> device_selection
```

Sources: [run/parallel.sh](), [graphgym/utils/device.py:41-76]()

## Core Components

### Parallel Script

The core component for parallel execution is the `parallel.sh` script, which manages the execution of multiple experiments:

```mermaid
flowchart TB
    subgraph "parallel.sh"
        direction TB
        input["Inputs:
        CONFIG_DIR
        REPEAT
        MAX_JOBS
        MAIN"]
        
        init["Initialize job counter"]
        trap["Set up SIGINT trap to kill all child processes"]
        
        loop["For each config file in CONFIG_DIR"]
        
        check["Check if MAX_JOBS reached"]
        wait["Wait for a job to finish"]
        
        launch["Launch new job:
        python $MAIN.py --cfg $CONFIG --repeat $REPEAT --mark_done"]
        
        increment["Increment job counter"]
        
        final_wait["Wait for all jobs to finish"]
        
        input --> init --> trap --> loop
        loop --> check
        check -- "Yes" --> wait --> launch
        check -- "No" --> launch
        launch --> increment --> loop
        loop -- "Done" --> final_wait
    end
```

Key features:
- Takes configuration directory, repetition count, and max jobs as parameters
- Manages concurrent jobs, keeping their number below the specified maximum
- Sets up signal handling to ensure clean termination of all child processes
- Launches each configuration with the specified main script

Sources: [run/parallel.sh:1-20]()

### Batch Runner Scripts

The batch runner scripts (`run_batch.sh` and `run_batch_pyg.sh`) orchestrate the entire experiment workflow:

```mermaid
flowchart TB
    config_define["Define experiment parameters:
    CONFIG, GRID, REPEAT, MAX_JOBS"]
    
    config_gen["Generate configurations:
    python configs_gen.py --config configs/${CONFIG}.yaml
    --grid grids/${GRID}.txt --out_dir configs"]
    
    run_parallel["Run experiments in parallel:
    bash parallel.sh configs/${CONFIG}_grid_${GRID} $REPEAT $MAX_JOBS"]
    
    retry1["Re-run missed experiments (1st retry)"]
    retry2["Re-run missed experiments (2nd retry)"]
    
    agg["Aggregate results:
    python agg_batch.py --dir results/${CONFIG}_grid_${GRID}"]
    
    config_define --> config_gen --> run_parallel --> retry1 --> retry2 --> agg
```

Key features:
- Configures experiment parameters
- Generates experiment configurations using grid search
- Runs experiments in parallel with specified concurrency
- Includes retry mechanisms for resilience
- Aggregates results from all experiments

Sources: [run/run_batch.sh:1-24](), [run/run_batch_pyg.sh:1-24]()

## Device Management

GraphGym includes sophisticated GPU management capabilities to optimize resource utilization during parallel execution.

### Automatic GPU Selection

The `auto_select_device` function intelligently selects the most appropriate GPU for each experiment:

```mermaid
flowchart TB
    start["auto_select_device()"]
    
    check_gpu["Check if GPU is requested 
    and available"]
    
    get_mem["Get GPU memory map"]
    
    strategy_check["Check selection strategy"]
    
    greedy["Greedy strategy:
    Select GPU with minimum memory usage"]
    
    random["Random strategy:
    Select GPU with probability inversely 
    proportional to memory usage"]
    
    memory_threshold["Filter out GPUs with 
    memory usage > memory_max"]
    
    set_device["Set cfg.device to 
    selected GPU"]
    
    use_cpu["Set cfg.device to 'cpu'"]
    
    start --> check_gpu
    
    check_gpu -- "GPU requested & available" --> get_mem --> strategy_check
    
    strategy_check -- "greedy OR all GPUs over threshold" --> greedy --> set_device
    strategy_check -- "random" --> memory_threshold --> random --> set_device
    
    check_gpu -- "GPU not available/requested" --> use_cpu
```

Key features:
- Automatically selects GPUs based on memory usage
- Supports both greedy (minimum memory usage) and random selection strategies
- Sets threshold to deprioritize GPUs with high memory usage
- Falls back to CPU when GPUs are unavailable

Sources: [graphgym/utils/device.py:41-76]()

### GPU Memory Utilities

GraphGym provides utilities to monitor GPU memory:

| Function | Purpose |
|----------|---------|
| `get_gpu_memory_map()` | Returns current memory usage of all GPUs |
| `get_current_gpu_usage()` | Gets memory usage of the current process |

Sources: [graphgym/utils/device.py:11-38]()

## Usage

### Basic Usage

To run a batch of experiments in parallel:

```bash
# Define parameters
CONFIG=example
GRID=example
REPEAT=3
MAX_JOBS=8

# Generate experiment configurations
python configs_gen.py --config configs/${CONFIG}.yaml \
  --grid grids/${GRID}.txt \
  --out_dir configs

# Run experiments in parallel
bash parallel.sh configs/${CONFIG}_grid_${GRID} $REPEAT $MAX_JOBS
```

Sources: [run/run_batch.sh:3-17]()

### Parameters

| Parameter | Description |
|-----------|-------------|
| `CONFIG` | Base configuration file |
| `GRID` | Grid file for parameter sweep |
| `REPEAT` | Number of repetitions (with different random seeds) |
| `MAX_JOBS` | Maximum number of concurrent jobs |
| `MAIN` | Main script to execute (default: `main.py`) |

Sources: [run/parallel.sh:1-4](), [run/run_batch.sh:3-6](), [run/run_batch_pyg.sh:3-7]()

### Running the Parallel Script Directly

The parallel script can be used directly to run any set of configurations:

```bash
# Run configurations in parallel
# Arguments: config_directory repeat_count max_jobs [main_script]
bash parallel.sh configs/my_experiment 3 8
```

Sources: [run/parallel.sh:1-20]()

## CPU vs GPU Execution

GraphGym supports both CPU and GPU execution:

1. GPU execution is the default when available and is configured through device selection utilities
2. CPU execution can be explicitly specified in configuration files:

```yaml
# Example CPU configuration
device: cpu
```

Sources: [run/configs/example_cpu.yaml:2-3](), [run/run_single_cpu.sh:1-4]()

## Best Practices

1. **Resource Allocation**: Set `MAX_JOBS` based on available hardware resources
   - For GPU experiments: Consider setting it to the number of available GPUs
   - For CPU experiments: Set it based on CPU cores and memory availability

2. **Failure Handling**: Include multiple calls to `parallel.sh` as shown in the batch runner scripts to automatically retry failed experiments

3. **Configuration Organization**: Keep configurations organized in specific directories to make parallel execution more manageable

4. **GPU Memory Management**: Use the `memory_max` parameter in `auto_select_device` to avoid selecting GPUs that are already heavily utilized

Sources: [run/run_batch.sh:17-21](), [graphgym/utils/device.py:41-52]()

## Integration with Other Components

The parallel execution system integrates with other GraphGym components:

```mermaid
flowchart TB
    subgraph "Configuration System"
        config_yaml["YAML Config Files"]
        grid_files["Grid Files (.txt)"]
        config_gen["configs_gen.py"]
    end
    
    subgraph "Parallel Execution"
        parallel["parallel.sh"]
        device_utils["Device Utilities"]
    end
    
    subgraph "Experiment Runner"
        main["main.py/main_pyg.py"]
        cfg["cfg Configuration Object"]
        train["Training Loop"]
    end
    
    subgraph "Result Processing"
        agg_batch["agg_batch.py"]
        metrics["Metrics & Visualizations"]
    end
    
    config_yaml --> config_gen
    grid_files --> config_gen
    config_gen --> parallel
    
    parallel --> main
    device_utils --> main
    
    main --> cfg --> train
    
    main --> agg_batch
    agg_batch --> metrics
```

Sources: [run/run_batch.sh:1-24](), [run/run_batch_pyg.sh:1-24](), [graphgym/utils/device.py:41-76]()

---

# Page: Result Aggregation

# Result Aggregation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [graphgym/logger.py](graphgym/logger.py)
- [run/main.py](run/main.py)

</details>



This page explains how GraphGym's result aggregation system works, detailing how experimental results from multiple runs are automatically collected, processed, and presented for analysis. For information about setting up batch experiments, see [Batch Experiments](#6.1) and for details on parallel execution, see [Parallel Execution](#6.2).

## Overview of Result Aggregation

GraphGym provides a robust system for aggregating experimental results across different random seeds and model configurations. This automation simplifies the process of comparing GNN model performance and identifying trends across different design choices.

```mermaid
flowchart TD
    subgraph "Experiment Execution"
        R1["Run 1 (seed 1)"] --> E1["Experiment Results"]
        R2["Run 2 (seed 2)"] --> E2["Experiment Results"]
        R3["Run 3 (seed 3)"] --> E3["Experiment Results"]
    end
    
    subgraph "Result Aggregation"
        E1 --> AGG["agg_runs()"]
        E2 --> AGG
        E3 --> AGG
        AGG --> STATS["Aggregated Statistics"]
    end
    
    subgraph "Output Files"
        STATS --> JSON["JSON Statistics"]
        STATS --> CSV["CSV Reports"]
        JSON --> VIZ["Visualization & Analysis"]
        CSV --> VIZ
    end
```

Sources: [run/main.py:54-55](), [README.md:220-224]()

## Directory Structure and File Organization

GraphGym automatically organizes experimental results in a structured directory hierarchy that makes it easy to navigate and understand the outcomes of different experiments.

```mermaid
flowchart TD
    subgraph "Single Experiment"
        RD["run/results/${CONFIG_NAME}/"] --> S1["Seed 1/"]
        RD --> S2["Seed 2/"]
        RD --> S3["Seed 3/"]
        RD --> AGG1["agg/"]
        AGG1 --> TR["train/"]
        AGG1 --> VAL["val/"]
        AGG1 --> TST["test/"]
        VAL --> STJ["stats.json"]
        VAL --> BJ["best.json"]
    end
    
    subgraph "Batch Experiments"
        RDG["run/results/${CONFIG_NAME}_grid_${GRID_NAME}/"] --> M1["Model1/"]
        RDG --> M2["Model2/"]
        RDG --> M3["Model3/"]
        RDG --> AGGG["agg/"]
        AGGG --> VCS["val.csv"]
        AGGG --> VBCS["val_best.csv"]
        AGGG --> VBECS["val_best_epoch.csv"]
        AGGG --> TCS["test.csv"]
        AGGG --> TBCS["test_best.csv"]
        AGGG --> TBECS["test_best_epoch.csv"]
    end
```

Sources: [README.md:220-224](), [README.md:266-275]()

## Aggregation Process

The result aggregation process in GraphGym is performed by the `agg_runs()` function, which is automatically called after all experiment runs are completed. This process involves computing statistics across different random seeds and, for batch experiments, across different model configurations.

```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant AggRuns as "agg_runs()"
    participant FileSystem as "File System"

    Main->>AggRuns: Call with cfg.out_dir and cfg.metric_best
    AggRuns->>FileSystem: Read JSON stats from individual runs
    FileSystem-->>AggRuns: Return run statistics
    
    loop For each metric
        AggRuns->>AggRuns: Compute mean and standard deviation
    end
    
    AggRuns->>FileSystem: Write aggregated results to agg/
    FileSystem-->>Main: Confirmation
```

Sources: [run/main.py:54-55]()

## Single Experiment Aggregation

For single experiments run with multiple random seeds, GraphGym aggregates the results to provide robust statistics that account for the randomness in training.

| File | Description |
|------|-------------|
| `stats.json` | Contains results after each epoch, averaged across random seeds |
| `best.json` | Contains results at the epoch with highest validation performance |

Key metrics aggregated include:
- Loss values
- Accuracy metrics (for classification tasks)
- MAE, MSE, RMSE (for regression tasks)
- Custom metrics defined in the configuration

Sources: [README.md:220-224]()

## Batch Experiment Aggregation

For batch experiments that test multiple model configurations, GraphGym provides aggregated results that help compare different design choices systematically.

| File | Description |
|------|-------------|
| `val.csv` | Validation metrics for each model configuration at the final epoch |
| `val_best.csv` | Results at the epoch with highest average validation performance |
| `val_best_epoch.csv` | Results at best epoch, averaged over random seeds |
| `test.csv` | Test metrics for each model configuration at the final epoch |
| `test_best.csv` | Test results at the epoch with highest average validation performance |
| `test_best_epoch.csv` | Test results at best epoch, averaged over random seeds |

Sources: [README.md:266-275]()

## Result Analysis and Visualization

GraphGym provides built-in tools for analyzing and visualizing the aggregated results, particularly through the provided Jupyter notebook.

```mermaid
graph TD
    subgraph "Result Analysis Pipeline"
        AGG["Aggregated Results"] --> JN["analysis/example.ipynb"]
        JN --> VIZ["Visualizations"]
        JN --> STAT["Statistical Analysis"]
        VIZ --> INS["Design Insights"]
        STAT --> INS
    end
    
    subgraph "Visualization Types"
        VIZ --> BR["Bar Charts (Model Comparison)"]
        VIZ --> HM["Heatmaps (Parameter Sensitivity)"]
        VIZ --> LP["Line Plots (Training Curves)"]
        VIZ --> BP["Box Plots (Performance Distribution)"]
    end
```

Sources: [README.md:282-288]()

## Implementation Details

The result aggregation functionality is primarily implemented in the `agg_runs()` function from the `graphgym.utils.agg_runs` module, which is called after all experiment runs are completed.

```mermaid
classDiagram
    class agg_runs {
        +dir: str
        +metric_best: str
        +process_batch_experiment()
        +process_single_experiment()
        +compute_stats(results)
        +write_results(stats, out_file)
    }
    
    class Logger {
        +name: str
        +task_type: str
        +write_epoch(cur_epoch)
        +update_stats(true, pred, loss, lr, time_used, params)
    }
    
    agg_runs --> Logger: reads output from
```

Sources: [run/main.py:54-55](), [graphgym/logger.py:163-213]()

## Customizing Result Aggregation

GraphGym allows for customization of the result aggregation process through custom metrics. These can be defined and registered with GraphGym's registration system.

```mermaid
flowchart TD
    subgraph "Custom Metrics Registration"
        CM["Custom Metric"] --> RD["register.metric_dict"]
        RD --> LG["Logger.write_epoch()"]
        LG --> AGG["agg_runs()"]
    end
```

Sources: [graphgym/logger.py:166-174]()

## Using Aggregated Results

The aggregated results can be used for various purposes:

1. **Model Selection**: Identifying the best performing model configuration
2. **Hyperparameter Tuning**: Understanding the impact of different hyperparameters
3. **Design Space Exploration**: Analyzing trends across different GNN architectures
4. **Performance Reporting**: Generating robust performance metrics for publication

The included Jupyter notebook in `analysis/example.ipynb` provides an easy way to visualize and understand these aggregated results.

Sources: [README.md:282-288]()

---

# Page: Extension and Customization

# Extension and Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphgym/checkpoint.py](graphgym/checkpoint.py)
- [graphgym/cmd_args.py](graphgym/cmd_args.py)
- [graphgym/contrib/__init__.py](graphgym/contrib/__init__.py)
- [graphgym/contrib/train/__init__.py](graphgym/contrib/train/__init__.py)
- [graphgym/contrib/train/example.py](graphgym/contrib/train/example.py)
- [graphgym/register.py](graphgym/register.py)

</details>



This page explains how to extend and customize GraphGym to adapt it to specific research needs. GraphGym provides a flexible registration system that allows users to add custom components without modifying the core codebase. This document focuses on the mechanisms for extending GraphGym with custom implementations of layers, training loops, and other components.

For information on specific configurations of existing components, see [Configuration System](#2).

## Registration System Overview

GraphGym implements a comprehensive registration system that allows users to register custom implementations of various framework components. The registration system maps component names to their implementations, making them available for use in experiments through configuration files.

```mermaid
flowchart TD
    subgraph "Registration Mechanism"
        register["register_base()"] --> dictionaries["Component Dictionaries"]
        dictionaries --> create["Component Creation Functions"]
        create --> experiment["Experiment Pipeline"]
    end

    subgraph "Component Types"
        layers["Layers"]
        networks["Networks"]
        heads["Heads"]
        pooling["Pooling"]
        encoders["Feature Encoders"]
        stages["GNN Stages"]
        training["Training Functions"]
        loss["Loss Functions"]
        opt["Optimizers"]
        sched["Schedulers"]
        metrics["Metrics"]
        feature_aug["Feature Augmentation"]
    end

    layers --> register
    networks --> register
    heads --> register
    pooling --> register
    encoders --> register
    stages --> register
    training --> register
    loss --> register
    opt --> register
    sched --> register
    metrics --> register
    feature_aug --> register
```

The registration system maintains separate dictionaries for each component type, allowing GraphGym to look up component implementations by name during the experiment setup.

Sources: [graphgym/register.py:4-20](), [graphgym/register.py:23-46]()

### Registration Functions

GraphGym provides specialized registration functions for each component type:

| Component Type | Registration Function | Dictionary |
|----------------|------------------------|-----------|
| Activation Functions | `register_act` | `act_dict` |
| Node Encoders | `register_node_encoder` | `node_encoder_dict` |
| Edge Encoders | `register_edge_encoder` | `edge_encoder_dict` |
| GNN Stages | `register_stage` | `stage_dict` |
| GNN Heads | `register_head` | `head_dict` |
| GNN Layers | `register_layer` | `layer_dict` |
| Pooling Operations | `register_pooling` | `pooling_dict` |
| Network Architectures | `register_network` | `network_dict` |
| Configurations | `register_config` | `config_dict` |
| Datasets | `register_dataset` | `dataset_dict` |
| Data Loaders | `register_loader` | `loader_dict` |
| Optimizers | `register_optimizer` | `optimizer_dict` |
| Learning Rate Schedulers | `register_scheduler` | `scheduler_dict` |
| Loss Functions | `register_loss` | `loss_dict` |
| Training Procedures | `register_train` | `train_dict` |
| Metrics | `register_metric` | `metric_dict` |
| Feature Augmentation | `register_feature_augment` | `feature_augment_dict` |

Sources: [graphgym/register.py:49-130]()

## Contrib System

GraphGym uses a modular directory structure called `contrib` to organize custom components. Each component type has its own subdirectory where custom implementations can be placed.

```mermaid
graph TD
    subgraph "Contrib System"
        contrib["contrib/"]
        act["act/"]
        config["config/"]
        feat_aug["feature_augment/"]
        feat_enc["feature_encoder/"]
        head["head/"]
        layer["layer/"]
        loader["loader/"]
        loss["loss/"]
        network["network/"]
        optimizer["optimizer/"]
        pooling["pooling/"]
        stage["stage/"]
        train["train/"]
        transform["transform/"]
    end

    contrib --> act
    contrib --> config
    contrib --> feat_aug
    contrib --> feat_enc
    contrib --> head
    contrib --> layer
    contrib --> loader
    contrib --> loss
    contrib --> network
    contrib --> optimizer
    contrib --> pooling
    contrib --> stage
    contrib --> train
    contrib --> transform

    subgraph "Import System"
        init["__init__.py"]
        auto_import["Auto-import *.py files"]
    end

    train --> init
    init --> auto_import
```

Files in these directories are automatically imported when GraphGym is initialized, and any registered components become available for use in experiments.

Sources: [graphgym/contrib/__init__.py:1-14](), [graphgym/contrib/train/__init__.py:1-8]()

## Registration Methods

There are two ways to register custom components in GraphGym:

### 1. Decorator Method

```python
from graphgym.register import register_layer

@register_layer('my_custom_layer')
class MyCustomLayer(torch.nn.Module):
    def __init__(self, dim_in, dim_out, **kwargs):
        # Implementation...
        
    def forward(self, batch):
        # Implementation...
```

### 2. Direct Registration

```python
from graphgym.register import register_train

def my_custom_train_function(loggers, loaders, model, optimizer, scheduler):
    # Implementation...

register_train('my_custom_train', my_custom_train_function)
```

Sources: [graphgym/register.py:23-46](), [graphgym/contrib/train/example.py:76]()

## Custom Training Procedures

Training procedures in GraphGym define how models are trained, evaluated, and checkpointed. Custom training procedures can be implemented to support specialized training regimes.

```mermaid
flowchart TB
    subgraph "Custom Training Flow"
        train_func["train_function()"]
        train_epoch["train_epoch()"]
        eval_epoch["eval_epoch()"]
        ckpt["save_ckpt()/load_ckpt()"]
        loggers["loggers.update_stats()"]
    end

    train_func --> |"For each epoch"| train_epoch
    train_func --> |"Evaluation epochs"| eval_epoch
    train_func --> |"Checkpoint epochs"| ckpt
    train_epoch --> loggers
    eval_epoch --> loggers

    subgraph "Components Used"
        model["GNN Model"]
        loaders["Data Loaders"]
        optimizer["Optimizer"]
        scheduler["Scheduler"]
        loss["compute_loss()"]
    end

    train_epoch --> model
    eval_epoch --> model
    model --> loss
    train_epoch --> optimizer
    train_epoch --> scheduler
    train_epoch --> loaders
    eval_epoch --> loaders
```

### Example Custom Training Procedure

The `train_example` function in `graphgym/contrib/train/example.py` shows a typical structure for a custom training procedure:

1. Resume from checkpoint if `auto_resume` is enabled
2. Loop through epochs:
   - Train for one epoch
   - Log training metrics
   - Evaluate on validation/test sets at specified intervals
   - Save checkpoints at specified intervals
3. Clean up checkpoints if needed
4. Close loggers

To register this custom training procedure:

```python
register_train('example', train_example)
```

Sources: [graphgym/contrib/train/example.py:13-76](), [graphgym/checkpoint.py:15-87]()

## Custom Layers

Custom GNN layers are one of the most common extensions to GraphGym. A custom layer typically needs to:

1. Process node features
2. Perform message passing or other graph operations
3. Update node representations

```mermaid
flowchart LR
    subgraph "GNN Layer Registration Flow"
        CustomLayer["CustomLayer class"]
        register["@register_layer"]
        layer_dict["layer_dict"]
        create_model["create_model()"]
        experiment["GNN Experiment"]
    end

    CustomLayer --> register
    register --> layer_dict
    layer_dict --> create_model
    create_model --> experiment

    subgraph "Layer Implementation"
        init["__init__()"]
        forward["forward()"]
        message["message()"]
        update["update()"]
    end

    init --> CustomLayer
    forward --> CustomLayer
    message --> CustomLayer
    update --> CustomLayer
```

To implement a custom layer, create a new file in the `contrib/layer/` directory with your layer implementation, and register it using the `register_layer` decorator or function.

## Feature Augmentation

Feature augmentation allows enhancing node and edge features with additional information. Custom feature augmentation methods can be implemented to incorporate domain-specific knowledge or structural properties.

To create a custom feature augmentation method:

1. Implement a function that takes a graph as input and augments its features
2. Register the function using `register_feature_augment`

## ModuleStore for Advanced Registration

For more advanced registration needs, GraphGym provides a `ModuleStore` class that allows hierarchical organization of registered components:

```python
from graphgym.register import module

# Register a component in a custom group
@module.register('my_group', 'my_component')
class MyComponent:
    # Implementation...
```

This creates a nested structure where components can be organized by groups.

Sources: [graphgym/register.py:133-169]()

## Extending the Command Line Interface

GraphGym's command-line interface can be extended with additional arguments by modifying the `parse_args` function in `cmd_args.py`. This allows adding custom command-line options for your extensions.

Sources: [graphgym/cmd_args.py:1-26]()

## Best Practices for Customization

1. **Use the contrib structure**: Place custom components in the appropriate subdirectory of `contrib/`.

2. **Register all components**: Always register custom components so they can be accessed through configuration.

3. **Maintain compatibility**: Custom components should follow the same interfaces as the built-in components they extend.

4. **Documentation**: Include docstrings in your custom components explaining their purpose and requirements.

5. **Configurations**: Create example configuration files demonstrating how to use your custom components.

## Complete Extension Workflow

```mermaid
flowchart TD
    subgraph "Extension Workflow"
        direction LR
        implement["Implement Custom Component"]
        register["Register with Appropriate Function"]
        create_config["Create/Update Configuration"]
        run["Run Experiment"]
    end

    implement --> register
    register --> create_config
    create_config --> run

    subgraph "Code Organization"
        contrib["contrib/ Directory"]
        component_files["*.py Files"]
        init["__init__.py"]
    end

    implement --> contrib
    contrib --> component_files
    contrib --> init
```

By following this workflow and leveraging GraphGym's registration system, you can extend and customize the framework to meet your specific research needs without modifying the core codebase.

---

# Page: Registration System

# Registration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphgym/checkpoint.py](graphgym/checkpoint.py)
- [graphgym/cmd_args.py](graphgym/cmd_args.py)
- [graphgym/contrib/__init__.py](graphgym/contrib/__init__.py)
- [graphgym/contrib/train/__init__.py](graphgym/contrib/train/__init__.py)
- [graphgym/contrib/train/example.py](graphgym/contrib/train/example.py)
- [graphgym/register.py](graphgym/register.py)

</details>



## Purpose and Scope

The Registration System is a core component of GraphGym that enables extensibility by allowing users to register custom implementations of various components. This modular architecture makes it possible to expand GraphGym's functionality without modifying the core codebase. This page explains how the registration system works, how to use it, and the types of components that can be registered.

For information about implementing specific custom components, see [Custom Layers](#7.2), [Custom Training Loops](#7.3), and [Feature Augmentation](#7.4).

## Overview

The Registration System is built around a collection of dictionaries that store registered modules by type. Each component type has its own registration function and dictionary. When GraphGym needs to create or use a component, it looks up the appropriate implementation in these dictionaries based on configuration parameters.

```mermaid
graph TD
    subgraph "Registration System"
        register["register_base()"] --> dictionaries["Component Dictionaries"]
        dictionaries --> |"Used by"| factory["Factory Functions"]
        factory --> |"Creates"| components["GraphGym Components"]
        
        subgraph "Component Dictionaries"
            layer_dict["layer_dict"]
            network_dict["network_dict"]
            loss_dict["loss_dict"]
            stage_dict["stage_dict"]
            train_dict["train_dict"]
            optimizer_dict["optimizer_dict"]
            scheduler_dict["scheduler_dict"]
            head_dict["head_dict"]
            pooling_dict["pooling_dict"]
            act_dict["act_dict"]
            others["...other dictionaries"]
        end
        
        subgraph "Registration Functions"
            register_layer["register_layer()"]
            register_network["register_network()"]
            register_loss["register_loss()"]
            register_stage["register_stage()"]
            register_train["register_train()"]
            register_optimizer["register_optimizer()"]
            register_scheduler["register_scheduler()"]
            register_head["register_head()"]
            register_pooling["register_pooling()"]
            register_act["register_act()"] 
            other_funcs["...other functions"]
        end
        
        register_layer --> layer_dict
        register_network --> network_dict
        register_loss --> loss_dict
        register_stage --> stage_dict
        register_train --> train_dict
        register_optimizer --> optimizer_dict
        register_scheduler --> scheduler_dict
        register_head --> head_dict
        register_pooling --> pooling_dict
        register_act --> act_dict
        other_funcs --> others
    end
    
    subgraph "User Extensions"
        custom_comp["Custom Components"] --> |"Uses"| Registration Functions
    end
    
    subgraph "GraphGym Core"
        model_builder["Model Builder"]
        training["Training Pipeline"]
        evaluation["Evaluation Pipeline"]
        others_core["Other Core Components"]
    end
    
    factory --> model_builder
    factory --> training
    factory --> evaluation
    factory --> others_core
```

**Registration System Architecture**

Sources: [graphgym/register.py:1-170]()

## Registration Dictionaries

At the core of the registration system is a set of dictionaries that store registered modules by type. Each dictionary maps string keys to module implementations.

| Dictionary | Purpose | Related Registration Function |
|------------|---------|-------------------------------|
| `layer_dict` | GNN layers | `register_layer()` |
| `network_dict` | GNN models | `register_network()` |
| `stage_dict` | GNN stages | `register_stage()` |
| `head_dict` | GNN prediction heads | `register_head()` |
| `pooling_dict` | Graph pooling operations | `register_pooling()` |
| `act_dict` | Activation functions | `register_act()` |
| `node_encoder_dict` | Node feature encoders | `register_node_encoder()` |
| `edge_encoder_dict` | Edge feature encoders | `register_edge_encoder()` |
| `optimizer_dict` | Optimization algorithms | `register_optimizer()` |
| `scheduler_dict` | Learning rate schedulers | `register_scheduler()` |
| `loss_dict` | Loss functions | `register_loss()` |
| `train_dict` | Training functions | `register_train()` |
| `dataset_dict` | Dataset loaders | `register_dataset()` |
| `loader_dict` | Data loaders | `register_loader()` |
| `feature_augment_dict` | Feature augmentation methods | `register_feature_augment()` |
| `metric_dict` | Evaluation metrics | `register_metric()` |
| `config_dict` | Configuration groups | `register_config()` |

Sources: [graphgym/register.py:4-20]()

## Registration Functions

GraphGym provides specialized registration functions for each component type. All these functions are built on top of the base registration function `register_base()`.

### Base Registration Function

The `register_base()` function serves as the foundation for all other registration functions:

```python
def register_base(mapping: Dict[str, Any],
                 key: str,
                 module: Any = None) -> Union[None, Callable]:
    """Base function for registering a module in GraphGym."""
    # Implementation details...
```

This function handles two registration patterns:
1. Direct registration: `register_base(mapping, key, module)`
2. Decorator-based registration: `@register_base(mapping, key)`

Sources: [graphgym/register.py:23-46]()

### Specialized Registration Functions

Each component type has its own registration function that wraps `register_base()` with the appropriate dictionary:

```mermaid
classDiagram
    class register_base {
        +register_base(mapping, key, module)
    }
    
    class ComponentRegistrations {
        +register_layer(key, module)
        +register_network(key, module)
        +register_stage(key, module)
        +register_head(key, module)
        +register_pooling(key, module)
        +register_loss(key, module)
        +register_train(key, module)
        +register_optimizer(key, module)
        +register_scheduler(key, module)
        +register_act(key, module)
        +register_node_encoder(key, module)
        +register_edge_encoder(key, module)
        +register_feature_augment(key, module)
        +register_metric(key, module)
        +register_config(key, module)
        +register_dataset(key, module)
        +register_loader(key, module)
    }
    
    ComponentRegistrations --> register_base : Uses
```

**Registration Function Hierarchy**

Sources: [graphgym/register.py:49-130]()

## Using the Registration System

### Direct Registration

The simplest way to register a component is by directly calling the appropriate registration function:

```python
from graphgym.register import register_train

def my_custom_train_function(loggers, loaders, model, optimizer, scheduler):
    # Implementation of custom training logic...
    pass

register_train('my_custom_train', my_custom_train_function)
```

This registers `my_custom_train_function` with the key `'my_custom_train'` in the `train_dict` dictionary.

### Decorator-Based Registration

Alternatively, you can use the registration function as a decorator:

```python
from graphgym.register import register_train

@register_train('my_custom_train')
def my_custom_train_function(loggers, loaders, model, optimizer, scheduler):
    # Implementation of custom training logic...
    pass
```

This approach is more concise and is the recommended way to register components.

Sources: [graphgym/register.py:23-46](), [graphgym/contrib/train/example.py:76]()

## Example: Registering a Custom Training Function

Here's a practical example of how to register a custom training function:

```python
import logging
import time

import torch

from graphgym.checkpoint import clean_ckpt, load_ckpt, save_ckpt
from graphgym.config import cfg
from graphgym.loss import compute_loss
from graphgym.register import register_train
from graphgym.utils.epoch import is_ckpt_epoch, is_eval_epoch

def train_epoch(logger, loader, model, optimizer, scheduler):
    # Training logic for a single epoch...
    pass

def eval_epoch(logger, loader, model):
    # Evaluation logic for a single epoch...
    pass

@register_train('example')
def train_example(loggers, loaders, model, optimizer, scheduler):
    # Custom training logic...
    start_epoch = 0
    if cfg.train.auto_resume:
        start_epoch = load_ckpt(model, optimizer, scheduler)
    if start_epoch == cfg.optim.max_epoch:
        logging.info('Checkpoint found, Task already done')
    else:
        logging.info('Start from epoch {}'.format(start_epoch))

    # Training loop implementation...
    
    logging.info('Task done, results saved in {}'.format(cfg.out_dir))
```

This custom training function is registered with the key `'example'` in the `train_dict` dictionary. It can then be selected in the configuration file by setting `cfg.train.mode = 'example'`.

Sources: [graphgym/contrib/train/example.py:13-76]()

## Component Organization in GraphGym

The registration system enables a well-organized modular architecture for GraphGym. Custom components are organized in the `contrib` directory by type:

```mermaid
graph TD
    subgraph "graphgym/"
        register["register.py"] --> contrib["contrib/"]
        
        subgraph "contrib/"
            act["act/"]
            layer["layer/"]
            head["head/"]
            network["network/"]
            pooling["pooling/"]
            stage["stage/"]
            loss["loss/"]
            train["train/"]
            optimizer["optimizer/"]
            scheduler["scheduler/"]
            feature_augment["feature_augment/"]
        end
    end
    
    act --> |"imports"| register
    layer --> |"imports"| register
    head --> |"imports"| register
    network --> |"imports"| register
    pooling --> |"imports"| register
    stage --> |"imports"| register
    loss --> |"imports"| register
    train --> |"imports"| register
    optimizer --> |"imports"| register
    scheduler --> |"imports"| register
    feature_augment --> |"imports"| register
    
    subgraph "Registration Process"
        user_component["User-Defined Component"] --> specific_register["Specific Register Function"]
        specific_register --> component_dict["Component Dictionary"]
        component_dict --> |"Accessed by"| factory_functions["Factory Functions"]
        factory_functions --> |"Creates"| runtime_components["Runtime Components"]
    end
```

**Component Organization and Registration Flow**

Sources: [graphgym/contrib/__init__.py:1-14](), [graphgym/contrib/train/__init__.py:1-8]()

## The ModuleStore Class

GraphGym also provides a more advanced registration mechanism through the `ModuleStore` class. This class allows registering modules in a hierarchical structure by module group.

```python
class ModuleStore(dict):
    def __init__(self):
        super().__init__()

    def register(self,
                 module_group: str,
                 key: str,
                 module: Any = None) -> Union[None, Callable]:
        """Base function for registering a module in GraphGym."""
        # Implementation details...
```

The `ModuleStore` organizes modules in a two-level hierarchy:
1. First level: Module group (e.g., 'layer', 'network')
2. Second level: Module key within a group

This allows for more flexible organization of registered modules, especially when there are many modules of the same general type but with different subgroups.

The `module` variable is a global instance of `ModuleStore` that can be used to register and access modules in this hierarchical manner.

Sources: [graphgym/register.py:133-169]()

## Conclusion

The Registration System is a key architectural component of GraphGym that enables its extensibility and modularity. By providing a standardized way to register custom components, it allows users to extend GraphGym's functionality without modifying the core codebase. The system supports a wide range of component types, from layers and networks to optimizers and training functions, making GraphGym a highly customizable framework for GNN research and development.

---

# Page: Custom Layers

# Custom Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphgym/checkpoint.py](graphgym/checkpoint.py)
- [graphgym/cmd_args.py](graphgym/cmd_args.py)
- [graphgym/contrib/__init__.py](graphgym/contrib/__init__.py)
- [graphgym/contrib/layer/generalconv.py](graphgym/contrib/layer/generalconv.py)
- [graphgym/contrib/train/__init__.py](graphgym/contrib/train/__init__.py)
- [graphgym/contrib/train/example.py](graphgym/contrib/train/example.py)
- [graphgym/register.py](graphgym/register.py)

</details>



## Purpose and Scope

This document explains how to create and register custom Graph Neural Network (GNN) layers in GraphGym. Custom layers allow users to implement specialized graph operations beyond the standard library, such as novel GNN architectures or domain-specific graph operations. This page covers the layer registration system, the process of creating custom GNN layers, and examples of custom layer implementations.

For information about the overall GNN architecture, see [GNN Architecture](#3). For details on how to integrate custom layers into a complete model, see [GNN Models](#3.3).

## Layer Registration System

GraphGym uses a registration system that allows custom layers to be referenced by name in configuration files. This system maintains a dictionary called `layer_dict` that maps layer names to their implementations.

```mermaid
flowchart TD
    subgraph "Registration Process"
        customLayer["Custom Layer Class"] --> registerFunc["register_layer('name', LayerClass)"]
        registerFunc --> layerDict["layer_dict"]
    end
    
    subgraph "Usage in Framework"
        cfg["cfg.gnn.layer_type"] --> lookupLayer["layer_dict[layer_type]"]
        layerDict --> lookupLayer
        lookupLayer --> createModel["Model Creation"]
    end
```

To register a custom layer, use the `register_layer` function:

```python
from graphgym.register import register_layer

@register_layer('my_custom_layer')
class MyCustomLayer(MessagePassing):
    # Layer implementation
    ...
```

After registration, the layer can be used in your configuration by setting `cfg.gnn.layer_type: my_custom_layer`.

Sources: [graphgym/register.py:73-76]()

## Creating Custom GNN Layers

Custom GNN layers in GraphGym typically extend PyTorch Geometric's `MessagePassing` class, which implements the message passing paradigm.

### Message Passing Framework

The message passing paradigm consists of three main operations:

```mermaid
flowchart LR
    subgraph "Message Passing Operations"
        direction TB
        message["message()
        Define messages between nodes"] --> aggregate["aggregate()
        Combine neighbor messages"]
        aggregate --> update["update()
        Update node features"]
    end
    
    subgraph "Forward Pass Flow"
        input["Input Node Features"] --> transform["Transform Features"]
        transform --> propagate["propagate()
        Calls message, aggregate, update"]
        propagate --> outputFeatures["Output Node Features"]
    end
```

### Key Methods to Implement

When creating a custom layer, you need to implement several methods:

| Method | Purpose | Typical Implementation |
|--------|---------|------------------------|
| `__init__` | Initialize layer parameters | Define weights, biases, and configuration parameters |
| `reset_parameters` | Initialize learnable parameters | Use methods like `glorot` or `zeros` |
| `forward` | Main computation flow | Transform features, call `propagate` |
| `message` | Define messages between nodes | Create messages based on node features and edge attributes |
| `update` | Update node features | Process aggregated messages to update node features |

Sources: [graphgym/contrib/layer/generalconv.py:12-126](), [graphgym/contrib/layer/generalconv.py:129-242]()

## Example Custom Layers

GraphGym provides example implementations of custom layers in the `contrib/layer` directory.

### GeneralConvLayer

The `GeneralConvLayer` is a general-purpose graph convolutional layer with customizable behavior:

```mermaid
classDiagram
    class MessagePassing {
        +propagate()
        +message()
        +update()
        +aggregate()
    }
    
    class GeneralConvLayer {
        +in_channels: int
        +out_channels: int
        +improved: bool
        +cached: bool
        +normalize: bool
        +weight: Parameter
        +weight_self: Parameter
        +bias: Parameter
        +reset_parameters()
        +norm(edge_index, num_nodes, edge_weight)
        +forward(x, edge_index, edge_weight, edge_feature)
        +message(x_j, norm, edge_feature)
        +update(aggr_out)
    }
    
    MessagePassing <|-- GeneralConvLayer
```

Key features of `GeneralConvLayer`:
- Uses the aggregation function specified in `cfg.gnn.agg`
- Supports normalization of the adjacency matrix with `cfg.gnn.normalize_adj`
- Offers different self-message handling options via `cfg.gnn.self_msg`
- Caches normalization calculations for efficiency

Sources: [graphgym/contrib/layer/generalconv.py:12-126]()

### GeneralEdgeConvLayer

The `GeneralEdgeConvLayer` extends the basic convolutional layer to explicitly handle edge features:

```mermaid
classDiagram
    class MessagePassing {
        +propagate()
        +message()
        +update()
        +aggregate()
    }
    
    class GeneralEdgeConvLayer {
        +in_channels: int
        +out_channels: int
        +improved: bool
        +cached: bool
        +normalize: bool
        +msg_direction: str
        +linear_msg: Linear
        +linear_self: Linear
        +bias: Parameter
        +reset_parameters()
        +norm(edge_index, num_nodes, edge_weight)
        +forward(x, edge_index, edge_weight, edge_feature)
        +message(x_i, x_j, norm, edge_feature)
        +update(aggr_out)
    }
    
    MessagePassing <|-- GeneralEdgeConvLayer
```

Key features of `GeneralEdgeConvLayer`:
- Incorporates edge features in message computation
- Supports different message directions with `cfg.gnn.msg_direction`
- Uses linear transformations to combine node and edge features
- Handles self-message options similar to `GeneralConvLayer`

Sources: [graphgym/contrib/layer/generalconv.py:129-242]()

## Implementation Details

### Forward Pass Implementation

The `forward` method defines the computation performed during the forward pass:

1. Transform input node features using weight matrices
2. Prepare edge indices and weights
3. Cache normalization coefficients if needed
4. Call `propagate` to perform message passing
5. Apply self-message handling based on configuration
6. Return the updated node features

For example, in `GeneralConvLayer`, the forward pass handles self-message options:

```python
if cfg.gnn.self_msg == 'none':
    return x_msg
elif cfg.gnn.self_msg == 'add':
    return x_msg + x
elif cfg.gnn.self_msg == 'concat':
    return x_msg + x_self
```

Sources: [graphgym/contrib/layer/generalconv.py:72-109]()

### Message Function Implementation

The `message` function defines how messages are computed between nodes:

- For `GeneralConvLayer`, messages are based on the features of neighboring nodes
- For `GeneralEdgeConvLayer`, messages combine features from source nodes, target nodes, and edges

In `GeneralEdgeConvLayer`, the message function concatenates features before applying a linear transformation:

```python
if self.msg_direction == 'both':
    x_j = torch.cat((x_i, x_j, edge_feature), dim=-1)
else:
    x_j = torch.cat((x_j, edge_feature), dim=-1)
x_j = self.linear_msg(x_j)
```

Sources: [graphgym/contrib/layer/generalconv.py:111-117](), [graphgym/contrib/layer/generalconv.py:227-233]()

## Steps to Create a Custom Layer

To create a custom layer in GraphGym:

1. Create a new Python file in the `contrib/layer` directory
2. Define your layer class by extending `MessagePassing`
3. Implement the required methods (`__init__`, `reset_parameters`, `forward`, `message`, `update`)
4. Register your layer using the `register_layer` decorator or function
5. Import your module in `contrib/layer/__init__.py` to ensure it's loaded

```mermaid
flowchart TD
    subgraph "Custom Layer Creation Process"
        createFile["1. Create Python file
        in contrib/layer/"] --> defineClass["2. Define layer class
        extending MessagePassing"]
        defineClass --> implementMethods["3. Implement required methods
        __init__, reset_parameters, etc."]
        implementMethods --> registerLayer["4. Register layer with
        @register_layer decorator"]
        registerLayer --> importModule["5. Import module in
        contrib/layer/__init__.py"]
    end
    
    subgraph "Framework Integration"
        importModule --> availableInConfig["Layer available in
        configuration system"]
        availableInConfig --> useInModel["Use layer in
        GNN models"]
    end
```

Sources: [graphgym/contrib/layer/generalconv.py:12-242](), [graphgym/register.py:73-76](), [graphgym/contrib/__init__.py:6]()

## Best Practices

When implementing custom layers:

- **Follow the MessagePassing paradigm** for consistency with the rest of the framework
- **Cache computations** that are reused for efficiency, as shown in the `GeneralConvLayer` implementation
- **Make layers configurable** through the configuration system rather than hardcoding parameters
- **Document your layer's behavior** and parameters for other users
- **Test with different graph structures** to ensure robustness

## Conclusion

Custom layers enable extending GraphGym with specialized GNN operations. By leveraging the registration system and the MessagePassing paradigm, you can implement novel graph operations that integrate seamlessly with the rest of the framework.

---

# Page: Custom Training Loops

# Custom Training Loops

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphgym/contrib/train/__init__.py](graphgym/contrib/train/__init__.py)
- [graphgym/contrib/train/example.py](graphgym/contrib/train/example.py)
- [graphgym/register.py](graphgym/register.py)
- [run/main.py](run/main.py)

</details>



## Purpose and Overview

This document explains how to create and register custom training loops in GraphGym. While GraphGym provides a standard training procedure, you may need to implement specialized training algorithms for advanced research or custom optimization techniques. This page covers the registration system for custom training functions, their implementation, and integration with the rest of GraphGym.

For information about the standard training process, see [Training Loop](#5.1). For custom loss functions, see [Loss Functions](#5.2).

## Training Loop Registration System

GraphGym uses a registration system to allow users to define and access custom training loops. Custom training functions are registered in a dictionary called `train_dict` and can be selected through configuration.

```mermaid
flowchart LR
    subgraph "Registration System"
        register_train["register_train()"]
        train_dict["train_dict{}"]
        register_train --> train_dict
    end

    subgraph "Custom Training Functions"
        train_example["train_example()"]
        other_custom["other_custom_train()"]
        train_example --> register_train
        other_custom --> register_train
    end

    subgraph "Main Execution"
        cfg["cfg.train.mode"]
        main["main.py"]
        standard["standard training"]
        custom["custom training"]
        
        main --> cfg
        cfg -- "mode=='standard'" --> standard
        cfg -- "mode!='standard'" --> train_dict
        train_dict --> custom
    end
```

**Training Function Selection Flow**

Sources: [run/main.py:49-53](), [graphgym/register.py:18-121]()

### How the Registration Works

1. GraphGym maintains a dictionary called `train_dict` that maps names to training functions
2. Custom training functions are registered using the `register_train` decorator
3. In the main execution, the system checks the `cfg.train.mode` value:
   - If set to 'standard', it uses the built-in training loop
   - Otherwise, it looks up the specified training function in `train_dict`

```python
# Example registration of a custom training function
@register_train('my_custom_method')
def train_my_way(loggers, loaders, model, optimizer, scheduler):
    # Custom training implementation
    pass
```

## Implementing Custom Training Loops

Custom training loops must follow a specific signature and handle several responsibilities. The function typically implements the training logic, evaluation, checkpointing, and logging.

```mermaid
flowchart TD
    subgraph "Custom Training Function Structure"
        train_func["Custom Training Function"]
        
        subgraph "Initialization"
            resume["Resume from checkpoint?"]
            start_epoch["Determine start epoch"]
        end
        
        subgraph "Training Loop"
            epoch_loop["Epoch loop"]
            train_epoch["Train epoch"]
            eval_epoch["Eval epoch (if needed)"]
            checkpoint["Save checkpoint (if needed)"]
            log["Update loggers"]
        end
        
        subgraph "Finalization" 
            cleanup["Cleanup resources"]
            close_logger["Close loggers"]
        end
        
        train_func --> Initialization
        Initialization --> Training Loop
        epoch_loop --> train_epoch
        epoch_loop --> eval_epoch
        epoch_loop --> checkpoint
        epoch_loop --> log
        Training Loop --> Finalization
    end
```

**Custom Training Function Structure**

Sources: [graphgym/contrib/train/example.py:49-73]()

### Required Parameters

Custom training functions must accept these parameters:

- `loggers`: List of logger objects for different data splits (train, validation, test)
- `loaders`: List of data loaders for different data splits
- `model`: The GNN model to train
- `optimizer`: The optimizer for parameter updates
- `scheduler`: The learning rate scheduler

### Core Responsibilities

1. **Checkpoint Handling**: Load checkpoints if auto-resume is enabled
2. **Epoch Iteration**: Loop through the configured number of epochs
3. **Training**: Process training batches, compute loss, and update model parameters
4. **Evaluation**: Periodically evaluate on validation/test sets
5. **Checkpointing**: Save model state at designated epochs
6. **Logging**: Update and write training metrics at appropriate intervals
7. **Cleanup**: Close resources and clean checkpoints if configured

## Example Custom Training Loop

The GraphGym repository includes an example custom training implementation that demonstrates the structure and key components.

```mermaid
classDiagram
    class train_example {
        +train_example(loggers, loaders, model, optimizer, scheduler)
    }
    
    class train_epoch {
        +train_epoch(logger, loader, model, optimizer, scheduler)
    }
    
    class eval_epoch {
        +eval_epoch(logger, loader, model)
    }
    
    train_example --> train_epoch: calls for training
    train_example --> eval_epoch: calls for evaluation
    
    class Config {
        +cfg.train.auto_resume
        +cfg.optim.max_epoch
        +cfg.train.ckpt_clean
    }
    
    class Checkpoint {
        +load_ckpt()
        +save_ckpt()
        +clean_ckpt()
    }
    
    class Epoch {
        +is_eval_epoch()
        +is_ckpt_epoch()
    }
    
    train_example --> Config: reads settings
    train_example --> Checkpoint: manages checkpoints
    train_example --> Epoch: checks epoch conditions
```

**Example Training Function Components**

Sources: [graphgym/contrib/train/example.py:13-76]()

### Key Components in the Example

The example implementation includes three main functions:

1. **`train_epoch()`**: Handles a single training epoch
   - Processes batches from the training loader
   - Updates model parameters with gradient descent
   - Logs statistics like loss, accuracy, and learning rate

2. **`eval_epoch()`**: Handles a single evaluation epoch
   - Processes batches from a validation/test loader
   - Computes predictions and loss without gradient updates
   - Logs evaluation metrics

3. **`train_example()`**: Main training function that orchestrates the process
   - Handles checkpoint resumption
   - Iterates through epochs
   - Calls training and evaluation functions at appropriate times
   - Manages checkpoint saving
   - Closes resources at completion

## Integration with Main Execution Flow

Custom training loops are seamlessly integrated with GraphGym's execution flow via the configuration system.

```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant Config as "Configuration"
    participant Registry as "train_dict"
    participant CustomTrain as "Custom Training Function"
    participant Model as "GNN Model"
    participant Data as "Data Loaders"
    participant Logger as "Loggers"
    
    Main->>Config: Read cfg.train.mode
    
    alt mode == "standard"
        Main->>Main: Use standard train()
    else mode != "standard"
        Main->>Registry: Look up train_dict[cfg.train.mode]
        Registry->>CustomTrain: Return registered function
        Main->>CustomTrain: Call with required parameters
    end
    
    CustomTrain->>Model: Training iterations
    CustomTrain->>Data: Process batches
    CustomTrain->>Logger: Update metrics
    
    CustomTrain-->>Main: Training complete
    Main->>Main: Aggregate results
```

**Custom Training Loop Execution Flow**

Sources: [run/main.py:19-58](), [graphgym/contrib/train/example.py:49-73]()

## Creating Your Own Custom Training Loop

To implement your own custom training loop:

1. Create a new Python file in the `graphgym/contrib/train/` directory
2. Define your training function with the required parameters 
3. Register it using the `register_train` decorator
4. Set `cfg.train.mode` to your registered name in your configuration

Here's a template for creating custom training loops:

### File Structure

```
graphgym/
└── contrib/
    └── train/
        ├── __init__.py
        ├── example.py
        └── your_custom_train.py   # Create this file
```

### Registration Process

```
# In your_custom_train.py
from graphgym.register import register_train

@register_train('your_method_name')
def train_your_method(loggers, loaders, model, optimizer, scheduler):
    # Your custom training implementation
    pass
```

### Configuration Usage

```yaml
# In your YAML config file
train:
  mode: your_method_name  # Name used in registration
```

## Advanced Customization Possibilities

With custom training loops, you can implement various advanced training techniques:

| Training Technique | Description | Key Components to Modify |
|---|---|---|
| Curriculum Learning | Gradually increase task difficulty | Custom batch ordering in epochs |
| Multi-task Learning | Train on multiple objectives | Modified loss computation |
| Adversarial Training | Add adversarial examples | Custom batch manipulation |
| Knowledge Distillation | Train using teacher model guidance | Additional teacher model, modified loss |
| Self-supervised Learning | Pre-train without labels | Custom loss functions, data transforms |
| Meta-learning | Learn to learn | Nested optimization loops |

Sources: [graphgym/contrib/train/example.py](), [run/main.py:49-53](), [graphgym/register.py:119-121]()

## Considerations and Best Practices

When creating custom training loops, keep these guidelines in mind:

1. **Maintain Consistency**: Follow the signature and conventions of GraphGym's existing training functions
2. **Handle Checkpoints**: Always implement proper checkpoint loading/saving for experiment reproducibility
3. **Support Evaluation**: Include evaluation logic to track model performance on validation/test sets
4. **Update Loggers**: Consistently update loggers to ensure metrics are properly recorded
5. **Clean Resources**: Close file handlers and clean up temporary files when training completes
6. **Configuration Integration**: Design your training loop to be configurable through GraphGym's config system

Sources: [graphgym/contrib/train/example.py:49-73]()

---

# Page: Feature Augmentation

# Feature Augmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphgym/contrib/train/__init__.py](graphgym/contrib/train/__init__.py)
- [graphgym/contrib/train/example.py](graphgym/contrib/train/example.py)
- [graphgym/models/feature_augment.py](graphgym/models/feature_augment.py)
- [graphgym/register.py](graphgym/register.py)

</details>



## Purpose and Scope

The Feature Augmentation system in GraphGym provides mechanisms to enhance graph data with additional structural and topological features. This system allows users to supplement the original node, edge, and graph features with computed attributes such as degree centrality, betweenness centrality, or spectral properties, which can improve model performance for various graph learning tasks.

This document covers the feature augmentation architecture, available augmentation methods, representation techniques, and how to extend the system with custom augmentations. For information about node and edge encoding, see [GNN Architecture](#3).

Sources: [graphgym/models/feature_augment.py:13-329]()

## System Architecture

Feature augmentation in GraphGym follows a two-stage process: first, various graph properties are computed and added as raw features; second, these features are preprocessed (e.g., through binning, one-hot encoding) and integrated with the original features during model training.

```mermaid
flowchart TD
    subgraph "Feature Augmentation System"
        reg["Registration System"]
        feat["FeatureAugment Class"]
        preproc["Preprocess Module"]
        
        reg -->|"Registers"| feat
        feat -->|"Computes features"| preproc
        preproc -->|"Combines with original features"| output["Augmented Graph"]
    end
    
    subgraph "Feature Functions"
        degree["node_degree"]
        centrality["node_betweenness_centrality"]
        pagerank["node_pagerank"]
        identity["node_identity"]
        clustering["node_clustering_coefficient"]
        laplacian["graph_laplacian_spectrum"]
        custom["Custom Feature Functions"]
        
        feat -->|"Contains"| degree
        feat -->|"Contains"| centrality
        feat -->|"Contains"| pagerank
        feat -->|"Contains"| identity
        feat -->|"Contains"| clustering
        feat -->|"Contains"| laplacian
        reg -->|"Registers"| custom
        custom -->|"Added to"| feat
    end
    
    subgraph "Configuration"
        cfg_feature["cfg.dataset.augment_feature"]
        cfg_dims["cfg.dataset.augment_feature_dims"]
        cfg_repr["cfg.dataset.augment_feature_repr"]
        
        cfg_feature -->|"Specifies features"| feat
        cfg_dims -->|"Specifies dimensions"| feat
        cfg_repr -->|"Specifies representation"| feat
    end
```

Diagram: Feature Augmentation System Architecture

Sources: [graphgym/models/feature_augment.py:43-136](), [graphgym/register.py:19-130]()

## Registration System

GraphGym uses a registration system to manage feature augmentation functions, allowing for easy extension with custom implementations.

```mermaid
classDiagram
    class register {
        +feature_augment_dict: Dict
        +register_feature_augment(key, module)
    }
    
    class FeatureAugment {
        -feature_dict: Dict
        +register_feature_fun(name, feature_fun)
        +augment(dataset)
        -_augment_feature(dataset, features, feature_dims, as_label)
    }
    
    register --> FeatureAugment : "Provides registered functions"
```

Diagram: Feature Augmentation Registration System

The registration system enables:
1. Centralized storage of feature augmentation functions
2. Dynamic registration of custom functions
3. Consistent interface for all augmentation types

Sources: [graphgym/register.py:19-130](), [graphgym/models/feature_augment.py:124-135]()

## Available Feature Augmentations

GraphGym provides a variety of predefined feature augmentation functions that capture different aspects of graph structure:

| Feature Name | Type | Description |
|--------------|------|-------------|
| `node_degree` | Node | Number of edges connected to each node |
| `node_betweenness_centrality` | Node | Measure of node importance based on shortest paths |
| `node_path_len` | Node | Average shortest path length from a node to all other nodes |
| `node_pagerank` | Node | PageRank score reflecting node importance |
| `node_clustering_coefficient` | Node | Measure of how nodes tend to cluster together |
| `node_identity` | Node | Identity encodings for nodes |
| `node_const` | Node | Constant value (1) for each node |
| `node_onehot` | Node | One-hot encoding for nodes |
| `edge_path_len` | Edge | Path length features for edges |
| `graph_laplacian_spectrum` | Graph | Eigenvalues of the graph Laplacian matrix |
| `graph_path_len` | Graph | Average shortest path length in the graph |
| `graph_clustering_coefficient` | Graph | Average clustering coefficient of the graph |

Each function computes features from the graph structure using NetworkX functions or custom implementations.

Sources: [graphgym/models/feature_augment.py:48-123]()

## Feature Representation Methods

After computing raw features, GraphGym offers several methods to represent these features, controlled by `cfg.dataset.augment_feature_repr`:

```mermaid
flowchart TD
    subgraph "Raw Features"
        degree["Node Degree"]
        centrality["Centrality Measures"]
        otherFeats["Other Graph Features"]
    end
    
    subgraph "Representation Methods"
        original["original"]
        position["position"]
        binning["Binning Methods"]
        
        balanced["balanced"]
        equal_width["equal_width"]
        bounded["bounded"]
        
        binning --> balanced
        binning --> equal_width
        binning --> bounded
    end
    
    subgraph "Final Features"
        tensorFeat["Feature Tensors"]
    end
    
    degree --> representation
    centrality --> representation
    otherFeats --> representation
    
    representation{{"Representation Method"}}
    
    representation -->|"cfg.augment_feature_repr = original"| original
    representation -->|"cfg.augment_feature_repr = position"| position
    representation -->|"Binning methods"| binning
    
    original -->|"Preserves raw values"| tensorFeat
    position -->|"Positional encoding"| tensorFeat
    binning -->|"One-hot encoding"| tensorFeat
```

Diagram: Feature Representation Methods

### Representation Methods:

1. **Original**: Uses the raw feature values directly, preserving the original scale and distribution.

2. **Position**: Applies positional encoding (similar to Transformers) to convert scalar values into higher-dimensional features.

3. **Binning Methods**:
   - **Balanced**: Creates bins such that each bin contains roughly the same number of examples
   - **Equal Width**: Creates bins of equal size across the feature range
   - **Bounded**: For integer features, creates bins of width 1 up to a specified dimension

Sources: [graphgym/models/feature_augment.py:138-253](), [graphgym/models/feature_augment.py:255-314]()

## Feature Augmentation Process

The feature augmentation process occurs during dataset preparation and consists of several steps:

```mermaid
sequenceDiagram
    participant Config as "Configuration"
    participant Dataset as "Graph Dataset"
    participant FeatureAug as "FeatureAugment"
    participant Preproc as "Preprocess"
    participant Model as "GNN Model"
    
    Config->>FeatureAug: Specify features & dimensions
    activate FeatureAug
    loop For each feature
        FeatureAug->>Dataset: Apply feature function
        Dataset-->>FeatureAug: Raw feature values
        
        alt representation method
            FeatureAug->>Dataset: Apply original representation
        else
            FeatureAug->>Dataset: Apply position encoding
        else
            FeatureAug->>Dataset: Apply binning & one-hot encoding
        end
    end
    FeatureAug-->>Config: Return actual feature dimensions
    deactivate FeatureAug
    
    Dataset->>Preproc: Pass augmented dataset
    activate Preproc
    Preproc->>Preproc: Concatenate features
    Preproc-->>Model: Forward augmented features
    deactivate Preproc
```

Diagram: Feature Augmentation Process Flow

Sources: [graphgym/models/feature_augment.py:255-328](), [graphgym/models/feature_augment.py:331-352]()

## Configuration Parameters

The feature augmentation system is controlled by several configuration parameters:

| Parameter | Description |
|-----------|-------------|
| `cfg.dataset.augment_feature` | List of feature augmentation functions to apply |
| `cfg.dataset.augment_feature_dims` | Dimensions for each augmented feature |
| `cfg.dataset.augment_feature_repr` | Representation method for features |
| `cfg.dataset.augment_label` | Feature augmentation function to apply to labels |
| `cfg.dataset.augment_label_dims` | Dimension for augmented label |

Example configuration:
```python
cfg.dataset.augment_feature = ['node_degree', 'node_clustering_coefficient']
cfg.dataset.augment_feature_dims = [16, 16]
cfg.dataset.augment_feature_repr = 'balanced'
```

Sources: [graphgym/models/feature_augment.py:316-328](), [graphgym/models/feature_augment.py:331-347]()

## Preprocessing Implementation

The `Preprocess` class is responsible for combining original node features with augmented features:

```mermaid
classDiagram
    class Preprocess {
        +dim_dict: Dict
        +dim_out: int
        +forward(batch): Batch
    }
    
    class nn.Module {
        +forward()
    }
    
    nn.Module <|-- Preprocess
```

Diagram: Preprocess Module Structure

During forward pass, the `Preprocess` module:
1. Takes a batch of graph data
2. Concatenates original features with all augmented features
3. Returns the batch with updated node features

This preprocessing step occurs transparently as part of the GNN model's forward pass, making feature augmentation seamless to the user.

Sources: [graphgym/models/feature_augment.py:331-352]()

## Extending with Custom Feature Augmentations

Users can extend GraphGym with custom feature augmentation functions in two ways:

### Method 1: Using the Registration System

```python
from graphgym.register import register_feature_augment

@register_feature_augment('my_custom_feature')
def custom_feature_fun(graph, **kwargs):
    # Compute and return feature values
    # Example: return some property of each node
    return [compute_property(node) for node in graph.G.nodes]
```

### Method 2: Using the FeatureAugment Class Directly

```python
from graphgym.models.feature_augment import FeatureAugment

def custom_feature_fun(graph, **kwargs):
    # Compute and return feature values
    return [compute_property(node) for node in graph.G.nodes]

feature_augment = FeatureAugment()
feature_augment.register_feature_fun('my_custom_feature', custom_feature_fun)
```

Custom feature functions should:
1. Accept a graph object and optional keyword arguments
2. Return a list or tensor of feature values
3. Be registered with a unique name

Sources: [graphgym/register.py:129-130](), [graphgym/models/feature_augment.py:134-135]()

## Usage Example

To use feature augmentation in GraphGym:

1. In your configuration file, specify the features and dimensions:
   ```yaml
   dataset:
     augment_feature: ['node_degree', 'node_clustering_coefficient']
     augment_feature_dims: [16, 8]
     augment_feature_repr: 'balanced'
   ```

2. The augmentation will be automatically applied during dataset preparation and model training

3. The augmented features will be concatenated with original features during the forward pass

Sources: [graphgym/models/feature_augment.py:316-328](), [graphgym/models/feature_augment.py:331-352]()

---

# Page: Advanced Examples

# Advanced Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run/scripts/IDGNN/run_idgnn_edge.sh](run/scripts/IDGNN/run_idgnn_edge.sh)
- [run/scripts/design/run_design_round1.sh](run/scripts/design/run_design_round1.sh)

</details>



This document provides an overview of advanced experiment examples included in GraphGym. These examples demonstrate how to use GraphGym for specific research tasks and architecture exploration. The page covers ready-to-run experiment scripts for Identity-aware Graph Neural Networks (IDGNN), GNN architecture design exploration, and Open Graph Benchmark (OGB) datasets.

For basic usage of GraphGym, please refer to [Basic Usage](#1.2). For information about extending GraphGym with custom components, see [Extension and Customization](#7).

## General Workflow for Advanced Experiments

Advanced experiments in GraphGym follow a consistent workflow that leverages the platform's modular design:

```mermaid
flowchart TD
    subgraph "Experiment Setup"
        config_yaml["Configuration YAML\n(configs/DIR/CONFIG.yaml)"]
        grid_txt["Grid Search Parameters\n(grids/DIR/GRID.txt)"]
        sample_alias["Sample Alias File\n(sample/ALIAS.txt)"]
        
        config_yaml --> configs_gen["configs_gen.py"]
        grid_txt --> configs_gen
        sample_alias -- "Optional for design experiments" --> configs_gen
        
        configs_gen --> generated_configs["Generated Configs\n(configs/CONFIG_grid_GRID/)"]
    end
    
    subgraph "Experiment Execution"
        generated_configs --> parallel["parallel.sh"]
        parallel --> main_py["main.py/main_pyg.py"]
        main_py --> results["Experiment Results\n(results/CONFIG_grid_GRID/)"]
    end
    
    subgraph "Analysis"
        results --> agg_batch["agg_batch.py"]
        agg_batch --> aggregated["Aggregated Results\n(results/CONFIG_grid_GRID/agg)"]
    end
```

Sources: [run/scripts/IDGNN/run_idgnn_edge.sh:12-26](), [run/scripts/design/run_design_round1.sh:14-30]()

## IDGNN Experiments

IDGNN (Identity-aware Graph Neural Networks) experiments demonstrate how to use GraphGym to implement and evaluate identity-aware GNNs, which can distinguish vertices with identical structural roles.

### IDGNN Edge Prediction Experiments

The IDGNN edge prediction experiments evaluate the performance of identity-aware GNNs on link prediction tasks:

```mermaid
flowchart LR
    subgraph "Configuration Files"
        config["configs/IDGNN/edge.yaml"]
        grid["grids/IDGNN/link.txt"]
    end
    
    subgraph "Execution Workflow"
        config --> configs_gen["configs_gen.py"]
        grid --> configs_gen
        configs_gen --> generated_configs["configs/edge_grid_link/"]
        generated_configs --> parallel["parallel.sh"]
        parallel --> results["results/edge_grid_link/"]
        results --> agg_batch["agg_batch.py"]
        agg_batch --> agg_results["results/edge_grid_link/agg/"]
    end
```

To run IDGNN edge prediction experiments:

1. Navigate to the GraphGym root directory
2. Execute the script: `bash run/scripts/IDGNN/run_idgnn_edge.sh`
3. The script will:
   - Generate configurations using `configs/IDGNN/edge.yaml` and `grids/IDGNN/link.txt`
   - Run experiments in parallel (3 repeats)
   - Aggregate results in `results/edge_grid_link/agg/`

Sources: [run/scripts/IDGNN/run_idgnn_edge.sh:3-27]()

### IDGNN Path Prediction Experiments

IDGNN path prediction experiments are particularly focused on the enzymes dataset:

```mermaid
flowchart LR
    subgraph "Configuration Files"
        config["configs/IDGNN/edge.yaml"]
        grid["grids/IDGNN/path.txt"]
    end
    
    subgraph "Execution Workflow"
        config --> configs_gen["configs_gen.py"]
        grid --> configs_gen
        configs_gen --> generated_configs["configs/edge_grid_path/"]
        generated_configs --> parallel["parallel.sh"]
        parallel --> results["results/edge_grid_path/"]
        results --> agg_batch["agg_batch.py"]
        agg_batch --> agg_results["results/edge_grid_path/agg/"]
    end
```

The path prediction experiments use the same base configuration file but a different grid file. The script for these experiments is included in the same shell script as the edge prediction experiments and runs after them.

Sources: [run/scripts/IDGNN/run_idgnn_edge.sh:31-54]()

## Design Experiments

Design experiments systematically explore the design space of Graph Neural Networks to identify optimal architectures for different tasks.

### Design Space Exploration

GraphGym provides a framework for sampling and evaluating various GNN architectures:

```mermaid
flowchart TD
    subgraph "Design Configuration"
        config["configs/design/design_v1.yaml"]
        grid["grids/design/round1.txt"]
        sample_alias["sample/dimensions.txt"]
    end
    
    subgraph "Sampling Process"
        config --> configs_gen["configs_gen.py"]
        grid --> configs_gen
        sample_alias --> configs_gen
        configs_gen -- "Sample 96 configurations" --> sampled_configs["configs/design_v1_grid_round1/"]
    end
    
    subgraph "Execution & Analysis"
        sampled_configs --> parallel["parallel.sh"]
        parallel --> results["results/design_v1_grid_round1/"]
        results --> agg_batch["agg_batch.py"]
        agg_batch --> agg_results["results/design_v1_grid_round1/agg/"]
    end
```

The design experiments use a sampling mechanism to select a manageable subset of configurations from the full design space. This is controlled by:
- The sample alias file (`sample/dimensions.txt`) which defines the dimensions of the design space
- The sample number parameter (96) which determines how many configurations to sample

To run design experiments:

1. Navigate to the GraphGym root directory
2. Execute: `bash run/scripts/design/run_design_round1.sh`
3. The script will:
   - Sample 96 configurations from the design space
   - Run experiments in parallel (3 repeats)
   - Aggregate results in `results/design_v1_grid_round1/agg/`

Sources: [run/scripts/design/run_design_round1.sh:1-30]()

## Design Experiment Components

```mermaid
graph TD
    subgraph "Design Experiment Structure"
        config["configs/design/design_v1.yaml"]
        grid["grids/design/round1.txt"]
        
        subgraph "Design Dimensions"
            sample_file["sample/dimensions.txt"]
            dimensions[["Design Dimensions:\n- GNN Layer Types\n- Layer Connectivity\n- Message Passing Steps\n- Hidden Dimensions\n- Batch Normalization\n- Dropout Rate\n- Task Type"]]
            
            sample_file --- dimensions
        end
        
        config --> experiment["Design Space Exploration"]
        grid --> experiment
        dimensions --> experiment
        
        experiment --> results["Aggregated Results\n(Accuracy per Design Choice)"]
    end
```

Sources: [run/scripts/design/run_design_round1.sh:8-19]()

## OGB Experiments

Open Graph Benchmark (OGB) experiments demonstrate how to use GraphGym with standardized graph benchmark datasets. While we don't have specific file examples in the provided information, GraphGym supports OGB datasets through its data pipeline.

### Running OGB Experiments

To run experiments on OGB datasets:

1. Ensure OGB is installed: `pip install ogb`
2. Create a configuration file that specifies an OGB dataset
3. Use the standard GraphGym workflow to generate configurations and run experiments
4. Results can be compared against published leaderboard results on the OGB website

The OGB datasets are particularly useful for benchmarking GNN architectures and comparing against state-of-the-art methods. They include node classification, link prediction, and graph classification tasks.

## Experiment Configuration Table

The following table summarizes the key configuration parameters for the advanced examples:

| Experiment Type | Config File | Grid File | Repeats | Special Parameters |
|-----------------|-------------|-----------|---------|-------------------|
| IDGNN Edge      | configs/IDGNN/edge.yaml | grids/IDGNN/link.txt | 3 | - |
| IDGNN Path      | configs/IDGNN/edge.yaml | grids/IDGNN/path.txt | 3 | - |
| Design Round1   | configs/design/design_v1.yaml | grids/design/round1.txt | 3 | sample_alias=dimensions.txt, sample_num=96 |

Sources: [run/scripts/IDGNN/run_idgnn_edge.sh:5-9](), [run/scripts/IDGNN/run_idgnn_edge.sh:33-37](), [run/scripts/design/run_design_round1.sh:5-11]()

## Complete Experiment Workflow

```mermaid
sequenceDiagram
    participant User
    participant Script as Shell Script
    participant ConfigGen as configs_gen.py
    participant Parallel as parallel.sh
    participant Main as main.py
    participant Agg as agg_batch.py
    
    User->>Script: Execute experiment script
    Note over Script: run/scripts/IDGNN/run_idgnn_edge.sh or<br>run/scripts/design/run_design_round1.sh
    
    Script->>ConfigGen: Generate configurations
    Note over ConfigGen: Combines base config with grid search<br>and optional sampling
    
    ConfigGen-->>Script: Created configuration files
    
    Script->>Parallel: Run experiments in parallel
    
    loop For each configuration
        Parallel->>Main: Execute GraphGym main script
        Main-->>Parallel: Experiment completed
    end
    
    Script->>Parallel: Rerun failed experiments (2x)
    
    Script->>Agg: Aggregate results
    Agg-->>Script: Created aggregate statistics
    
    Script-->>User: Experiment completed
```

Sources: [run/scripts/IDGNN/run_idgnn_edge.sh:13-26](), [run/scripts/design/run_design_round1.sh:15-30]()

---

# Page: IDGNN Experiments

# IDGNN Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run/scripts/IDGNN/run_idgnn_edge.sh](run/scripts/IDGNN/run_idgnn_edge.sh)
- [run/scripts/IDGNN/run_idgnn_graph.sh](run/scripts/IDGNN/run_idgnn_graph.sh)
- [run/scripts/IDGNN/run_idgnn_node.sh](run/scripts/IDGNN/run_idgnn_node.sh)

</details>



## Purpose and Scope

This document details the Identity-aware Graph Neural Network (IDGNN) experiments implemented in GraphGym. IDGNN is an architecture that enhances the expressive power of GNNs by considering structural identity information of nodes. This page covers how to run IDGNN experiments across different prediction tasks (node, edge, and graph level), configure experiment parameters, and analyze results. For general information about running experiments in GraphGym, see [Experiment Orchestration](#6).

## Overview of IDGNN Experiments

GraphGym provides ready-to-run IDGNN experiments across three main prediction tasks:

```mermaid
flowchart TB
    subgraph "IDGNN Experiments"
        direction TB
        idgnn["IDGNN Experiments"]
        node["Node-level Tasks"]
        edge["Edge-level Tasks"]
        graph["Graph-level Tasks"]
        
        idgnn --> node
        idgnn --> edge
        idgnn --> graph
        
        subgraph "Node Tasks"
            direction TB
            node_class["Node Classification"]
            node_clustering["Clustering Coefficient\nPrediction"]
            
            node --> node_class
            node --> node_clustering
        end
        
        subgraph "Edge Tasks"
            direction TB
            link_pred["Link Prediction"]
            path_pred["Path Prediction"]
            
            edge --> link_pred
            edge --> path_pred
        end
        
        subgraph "Graph Tasks"
            direction TB
            graph_class["Graph Classification"]
            enzyme_pred["Enzyme Prediction"]
            ogb_pred["OGB Dataset\nPrediction"]
            
            graph --> graph_class
            graph --> enzyme_pred
            graph --> ogb_pred
        end
    end
```

Sources: [run/scripts/IDGNN/run_idgnn_node.sh](), [run/scripts/IDGNN/run_idgnn_edge.sh](), [run/scripts/IDGNN/run_idgnn_graph.sh]()

## Experiment Execution Workflow

IDGNN experiments follow GraphGym's standard execution workflow:

```mermaid
flowchart LR
    config["Config Files\n(configs/IDGNN/*.yaml)"]
    grid["Grid Files\n(grids/IDGNN/*.txt)"]
    config_gen["configs_gen.py"]
    parallel["parallel.sh"]
    experiments["Multiple Experiment\nRuns"]
    agg["agg_batch.py"]
    results["Aggregated\nResults"]
    
    config --> config_gen
    grid --> config_gen
    config_gen --> parallel
    parallel --> experiments
    experiments --> agg
    agg --> results
```

Sources: [run/scripts/IDGNN/run_idgnn_node.sh](), [run/scripts/IDGNN/run_idgnn_edge.sh](), [run/scripts/IDGNN/run_idgnn_graph.sh]()

## Running IDGNN Experiments

### Node-Level Experiments

Node-level experiments focus on predicting node properties, including standard node classification and clustering coefficient prediction.

To run node-level IDGNN experiments:

```bash
# Navigate to GraphGym root directory
cd run/scripts/IDGNN
bash run_idgnn_node.sh
```

This script will:
1. Generate configurations based on `configs/IDGNN/node.yaml` and `grids/IDGNN/node.txt`
2. Run node classification experiments with multiple repeats
3. Run node clustering coefficient prediction experiments
4. Aggregate results for both experiment types

Sources: [run/scripts/IDGNN/run_idgnn_node.sh:1-54]()

### Edge-Level Experiments

Edge-level experiments include link prediction and path prediction tasks.

To run edge-level IDGNN experiments:

```bash
# Navigate to GraphGym root directory
cd run/scripts/IDGNN
bash run_idgnn_edge.sh
```

The script will:
1. Generate configurations based on `configs/IDGNN/edge.yaml` 
2. Run link prediction experiments using `grids/IDGNN/link.txt`
3. Run path prediction experiments using `grids/IDGNN/path.txt`
4. Aggregate results for both experiment types

Sources: [run/scripts/IDGNN/run_idgnn_edge.sh:1-54]()

### Graph-Level Experiments

Graph-level experiments include standard graph classification, enzyme prediction, and OGB dataset prediction.

To run graph-level IDGNN experiments:

```bash
# Navigate to GraphGym root directory
cd run/scripts/IDGNN
bash run_idgnn_graph.sh
```

This script will:
1. Run standard graph classification experiments
2. Run enzyme prediction experiments with a smaller model
3. Run OGB dataset prediction experiments with a larger model
4. Aggregate results for all experiment types

Sources: [run/scripts/IDGNN/run_idgnn_graph.sh:1-82]()

## Experiment Configuration Structure

Each IDGNN experiment type uses specific configuration and grid files:

| Experiment Type | Base Config File | Grid Files |
|-----------------|------------------|------------|
| Node-level | `configs/IDGNN/node.yaml` | `grids/IDGNN/node.txt`, `grids/IDGNN/node_clustering.txt` |
| Edge-level | `configs/IDGNN/edge.yaml` | `grids/IDGNN/link.txt`, `grids/IDGNN/path.txt` |
| Graph-level | `configs/IDGNN/graph.yaml`, `configs/IDGNN/graph_enzyme.yaml`, `configs/IDGNN/graph_ogb.yaml` | `grids/IDGNN/graph.txt`, `grids/IDGNN/graph_enzyme.txt`, `grids/IDGNN/graph_ogb.txt` |

Sources: [run/scripts/IDGNN/run_idgnn_node.sh](), [run/scripts/IDGNN/run_idgnn_edge.sh](), [run/scripts/IDGNN/run_idgnn_graph.sh]()

## Experiment Configuration Generation

All IDGNN experiment scripts use the `configs_gen.py` script to generate experiment configurations by combining base configuration files with grid search parameters:

```mermaid
flowchart LR
    subgraph "Configuration Generation"
        direction LR
        base_config["Base Config\n(e.g., node.yaml)"]
        grid_file["Grid File\n(e.g., node.txt)"]
        config_gen["configs_gen.py"]
        budget["Computational\nBudget Control"]
        gen_configs["Generated\nConfigurations"]
        
        base_config --> config_gen
        grid_file --> config_gen
        budget --> config_gen
        config_gen --> gen_configs
    end
```

The command used for configuration generation is:

```bash
python configs_gen.py --config configs/IDGNN/CONFIG.yaml \
  --config_budget configs/IDGNN/CONFIG.yaml \
  --grid grids/IDGNN/GRID.txt \
  --out_dir configs
```

Where `CONFIG` and `GRID` are replaced with the appropriate values for each experiment type.

Sources: [run/scripts/IDGNN/run_idgnn_node.sh:13-16](), [run/scripts/IDGNN/run_idgnn_edge.sh:13-16](), [run/scripts/IDGNN/run_idgnn_graph.sh:13-16]()

## Experiment Execution

IDGNN experiments are executed using the `parallel.sh` script, which handles parallel execution of multiple experiment configurations:

```bash
bash parallel.sh configs/CONFIG_grid_GRID REPEAT MAX_JOBS
```

Where:
- `CONFIG_grid_GRID` is the directory containing generated configurations
- `REPEAT` is the number of times each experiment is repeated (typically 3)
- `MAX_JOBS` is the maximum number of parallel jobs (typically 4)

Each experiment script runs the `parallel.sh` command multiple times to ensure all experiments complete successfully, even if some fail initially.

Sources: [run/scripts/IDGNN/run_idgnn_node.sh:19-23](), [run/scripts/IDGNN/run_idgnn_edge.sh:19-23](), [run/scripts/IDGNN/run_idgnn_graph.sh:19-23]()

## Result Aggregation

After experiment execution, results are aggregated using the `agg_batch.py` script:

```bash
python agg_batch.py --dir results/CONFIG_grid_GRID
```

This script analyzes the results directory and produces summary statistics and performance metrics across all experiment runs.

Sources: [run/scripts/IDGNN/run_idgnn_node.sh:26](), [run/scripts/IDGNN/run_idgnn_edge.sh:26](), [run/scripts/IDGNN/run_idgnn_graph.sh:26]()

## IDGNN Experiment Types in Detail

### Node Classification and Clustering Coefficient Prediction

```mermaid
flowchart TB
    subgraph "Node-level Experiments"
        direction TB
        standard["Standard Node\nClassification"]
        clustering["Clustering Coefficient\nPrediction"]
        
        subgraph "Configuration"
            direction LR
            node_config["configs/IDGNN/node.yaml"]
            node_grid["grids/IDGNN/node.txt"]
            clustering_grid["grids/IDGNN/node_clustering.txt"]
            
            node_config --> node_grid
            node_config --> clustering_grid
        end
        
        node_grid --> standard
        clustering_grid --> clustering
    end
```

Sources: [run/scripts/IDGNN/run_idgnn_node.sh:5-26](), [run/scripts/IDGNN/run_idgnn_node.sh:33-54]()

### Link Prediction and Path Prediction

```mermaid
flowchart TB
    subgraph "Edge-level Experiments"
        direction TB
        link["Link Prediction"]
        path["Path Prediction"]
        
        subgraph "Configuration"
            direction LR
            edge_config["configs/IDGNN/edge.yaml"]
            link_grid["grids/IDGNN/link.txt"]
            path_grid["grids/IDGNN/path.txt"]
            
            edge_config --> link_grid
            edge_config --> path_grid
        end
        
        link_grid --> link
        path_grid --> path
    end
```

Sources: [run/scripts/IDGNN/run_idgnn_edge.sh:5-26](), [run/scripts/IDGNN/run_idgnn_edge.sh:33-54]()

### Graph Classification, Enzyme Prediction, and OGB Prediction

```mermaid
flowchart TB
    subgraph "Graph-level Experiments"
        direction TB
        graph_class["Graph Classification"]
        enzyme["Enzyme Prediction\n(Smaller Model)"]
        ogb["OGB Dataset Prediction\n(Larger Model)"]
        
        subgraph "Configuration"
            direction LR
            graph_config["configs/IDGNN/graph.yaml"]
            enzyme_config["configs/IDGNN/graph_enzyme.yaml"]
            ogb_config["configs/IDGNN/graph_ogb.yaml"]
            
            graph_grid["grids/IDGNN/graph.txt"]
            enzyme_grid["grids/IDGNN/graph_enzyme.txt"]
            ogb_grid["grids/IDGNN/graph_ogb.txt"]
            
            graph_config --> graph_grid
            enzyme_config --> enzyme_grid
            ogb_config --> ogb_grid
        end
        
        graph_grid --> graph_class
        enzyme_grid --> enzyme
        ogb_grid --> ogb
    end
```

Sources: [run/scripts/IDGNN/run_idgnn_graph.sh:5-26](), [run/scripts/IDGNN/run_idgnn_graph.sh:33-54](), [run/scripts/IDGNN/run_idgnn_graph.sh:61-82]()

## Summary

IDGNN experiments in GraphGym provide a comprehensive framework for evaluating Identity-aware Graph Neural Networks across different prediction tasks:

1. **Node-level tasks**: Standard node classification and clustering coefficient prediction
2. **Edge-level tasks**: Link prediction and path prediction
3. **Graph-level tasks**: Graph classification, enzyme prediction, and OGB dataset prediction

Each experiment type follows GraphGym's standard workflow for configuration generation, parallel execution, and result aggregation. The scripts provided in the `run/scripts/IDGNN/` directory allow for easy execution of these experiments with minimal setup required.

---

# Page: Design Experiments

# Design Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run/scripts/design/run_design_round1.sh](run/scripts/design/run_design_round1.sh)
- [run/scripts/design/run_design_round2.sh](run/scripts/design/run_design_round2.sh)
- [run/scripts/design/run_design_round2ogb.sh](run/scripts/design/run_design_round2ogb.sh)

</details>



## Purpose and Overview

Design experiments in GraphGym provide a systematic approach to exploring the architectural design space of Graph Neural Networks (GNNs). These experiments allow researchers to automatically generate, execute, and analyze multiple GNN model configurations to determine optimal architectures for specific tasks and datasets.

For information on running experiments with specific datasets like OGB (Open Graph Benchmark), see [OGB Experiments](#8.3).

## Design Experiment Workflow

Design experiments in GraphGym follow a structured workflow that enables systematic exploration of GNN design spaces through configuration generation, parallel execution, and result aggregation.

```mermaid
flowchart TD
    subgraph "Configuration Generation"
        A["Base Config YAML"] --> D
        B["Grid File"] --> D
        C["Sample Parameters (optional)"] --> D
        D["configs_gen.py"] --> E["Generated Configs"]
    end
    
    subgraph "Experiment Execution"
        E --> F["parallel.sh"]
        F --> G["Multiple Repeats"]
        G --> H["Execution Results"]
    end
    
    subgraph "Result Analysis"
        H --> I["agg_batch.py"]
        I --> J["Aggregated Results"]
    end
```

Sources: [run/scripts/design/run_design_round1.sh:13-20](), [run/scripts/design/run_design_round1.sh:21-27](), [run/scripts/design/run_design_round1.sh:29-30]()

## Running Design Experiments

GraphGym includes several predefined design experiment scripts, organized into different rounds that focus on different aspects of GNN architecture design:

```mermaid
graph TD
    subgraph "Design Experiments"
        Round1["Round 1: Initial Design Space Exploration"] 
        Round2["Round 2: Refined Design Space"] 
        Round2OGB["Round 2 OGB: Specialized for OGB datasets"]
    end
    
    subgraph "Key Components"
        ConfigFiles["Configuration Files: design_v1.yaml, design_v2.yaml, design_v2ogb.yaml"] 
        GridFiles["Grid Files: round1.txt, round2.txt, round2ogb.txt"]
        SampleFiles["Sample File: dimensions.txt (Round 1 only)"]
    end
    
    Round1 --> ConfigFiles
    Round1 --> GridFiles
    Round1 --> SampleFiles
    Round2 --> ConfigFiles
    Round2 --> GridFiles
    Round2OGB --> ConfigFiles
    Round2OGB --> GridFiles
```

Sources: [run/scripts/design/run_design_round1.sh:5-11](), [run/scripts/design/run_design_round2.sh:5-9](), [run/scripts/design/run_design_round2ogb.sh:6-10]()

### Round 1: Initial Design Space Exploration

Round 1 performs a broad exploration of the GNN design space using dimension sampling to efficiently explore a large parameter space.

Key characteristics:
- Uses `design_v1.yaml` as the base configuration
- Employs dimension sampling through `sample/dimensions.txt`
- Samples 96 configurations from the design space

To run Round 1 experiments:

```bash
# Navigate to the GraphGym root directory
cd path/to/graphgym

# Execute the Round 1 design experiment script
bash run/scripts/design/run_design_round1.sh
```

Sources: [run/scripts/design/run_design_round1.sh]()

### Round 2: Refined Design Space

Round 2 focuses on a more refined design space, likely informed by the results of Round 1.

Key characteristics:
- Uses `design_v2.yaml` as the base configuration
- Explores a more focused parameter grid without sampling

To run Round 2 experiments:

```bash
# Navigate to the GraphGym root directory
cd path/to/graphgym

# Execute the Round 2 design experiment script
bash run/scripts/design/run_design_round2.sh
```

Sources: [run/scripts/design/run_design_round2.sh]()

### Round 2 OGB: For Open Graph Benchmark Datasets

Round 2 OGB applies design space exploration specifically to Open Graph Benchmark datasets.

Key characteristics:
- Uses `design_v2ogb.yaml` as the base configuration
- Contains parameters optimized for OGB datasets

To run Round 2 OGB experiments:

```bash
# Navigate to the GraphGym root directory
cd path/to/graphgym

# Execute the Round 2 OGB design experiment script
bash run/scripts/design/run_design_round2ogb.sh
```

Sources: [run/scripts/design/run_design_round2ogb.sh]()

## Experiment Configuration Components

Design experiments rely on several key configuration components that work together to define the experimental space.

```mermaid
classDiagram
    class BaseConfig {
        YAML file
        Contains default parameters
        Defines computational budget
    }
    
    class GridFile {
        Text file
        Defines parameter variations
        Specifies design space
    }
    
    class SampleFile {
        Text file (optional)
        Defines sampling dimensions
        Controls exploration breadth
    }
    
    class GeneratedConfigs {
        Multiple YAML files
        Each represents one experiment
        Created by configs_gen.py
    }
    
    BaseConfig --> GeneratedConfigs: provides defaults
    GridFile --> GeneratedConfigs: provides parameter variations
    SampleFile --> GeneratedConfigs: guides sampling
```

Sources: [run/scripts/design/run_design_round1.sh:15-20](), [run/scripts/design/run_design_round2.sh:13-16](), [run/scripts/design/run_design_round2ogb.sh:14-17]()

### Configuration Generation

The configuration generation process is handled by `configs_gen.py`, which takes the following parameters:

| Parameter | Description |
|-----------|-------------|
| `--config` | Path to the base configuration YAML file |
| `--config_budget` | Path to a file defining computational budget constraints |
| `--grid` | Path to the grid file defining parameter variations |
| `--sample_alias` | Path to a file defining sampling dimensions (optional) |
| `--sample_num` | Number of configurations to sample (optional) |
| `--out_dir` | Output directory for generated configurations |

The script generates multiple configuration files, each representing a single experiment with specific parameter values.

Sources: [run/scripts/design/run_design_round1.sh:15-20](), [run/scripts/design/run_design_round2.sh:13-16](), [run/scripts/design/run_design_round2ogb.sh:14-17]()

## Execution and Result Aggregation

After generating configurations, the experiments are executed and their results are aggregated.

```mermaid
flowchart LR
    subgraph "Execution"
        A["Generated Configs"] --> B["parallel.sh"]
        B --> C["Each config run REPEAT times"]
        C --> D["Individual experiment results"]
    end
    
    subgraph "Aggregation"
        D --> E["agg_batch.py"]
        E --> F["Aggregated statistics"]
        F --> G["Performance visualizations"]
    end
```

Sources: [run/scripts/design/run_design_round1.sh:21-30](), [run/scripts/design/run_design_round2.sh:18-26](), [run/scripts/design/run_design_round2ogb.sh:19-27]()

### Parallel Execution

The `parallel.sh` script manages the execution of multiple experiments in parallel:

| Parameter | Description |
|-----------|-------------|
| First argument | Directory containing generated configuration files |
| Second argument | Number of repeats per configuration (for statistical significance) |
| Third argument | Maximum number of concurrent jobs |

This script runs each configuration multiple times (specified by `REPEAT`) and ensures that no more than `MAX_JOBS` are running simultaneously.

Sources: [run/scripts/design/run_design_round1.sh:22-27](), [run/scripts/design/run_design_round2.sh:19-23](), [run/scripts/design/run_design_round2ogb.sh:20-24]()

### Result Aggregation

After all experiments are completed, the `agg_batch.py` script aggregates the results:

```bash
python agg_batch.py --dir results/${CONFIG}_grid_${GRID}
```

This script:
1. Collects metrics from all experiment runs
2. Calculates statistical summaries (mean, standard deviation, etc.)
3. Generates visualizations of model performance
4. Identifies the best-performing model configurations

Sources: [run/scripts/design/run_design_round1.sh:30](), [run/scripts/design/run_design_round2.sh:26](), [run/scripts/design/run_design_round2ogb.sh:27]()

## Customizing Design Experiments

To create your own design experiments, you can:

1. Create a new base configuration YAML file in `configs/design/`
2. Define a grid file specifying parameter variations in `grids/design/`
3. Optionally create a sample file to guide exploration
4. Create a script based on the provided examples to run your experiment

### Example Script Structure

```bash
#!/usr/bin/env bash

cd path/to/graphgym

DIR=design
CONFIG=your_config_name
GRID=your_grid_name
REPEAT=3
MAX_JOBS=8

# Generate configurations
python configs_gen.py --config configs/${DIR}/${CONFIG}.yaml \
  --config_budget configs/${DIR}/${CONFIG}.yaml \
  --grid grids/${DIR}/${GRID}.txt \
  --out_dir configs

# Run experiments
bash parallel.sh configs/${CONFIG}_grid_${GRID} $REPEAT $MAX_JOBS

# Aggregate results
python agg_batch.py --dir results/${CONFIG}_grid_${GRID}
```

Sources: [run/scripts/design/run_design_round2.sh]()

## Common Parameters for Design Space Exploration

When creating grid files for design space exploration, consider including these common GNN design parameters:

| Parameter Category | Examples |
|-------------------|----------|
| GNN Layer Types | GCN, GraphSAGE, GAT, GIN |
| Layer Connectivity | Stack, Skip connections, Dense connections |
| Width | Number of hidden channels |
| Depth | Number of GNN layers |
| Aggregation Functions | Mean, Sum, Max |
| Activation Functions | ReLU, PReLU, SELU |
| Normalization | BatchNorm, LayerNorm, None |
| Dropout | Various rates |
| Pooling Strategies | Mean, Max, Sum, Attention |

Sources: Based on GraphGym's architectural components and typical GNN design parameters

## Summary

Design experiments in GraphGym provide a systematic framework for exploring the vast design space of GNN architectures. Through automated configuration generation, parallel execution, and result aggregation, researchers can efficiently identify optimal architectures for specific graph learning tasks without manual trial and error.

---

# Page: OGB Experiments

# OGB Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphgym/contrib/layer/generalconv_ogb.py](graphgym/contrib/layer/generalconv_ogb.py)
- [run/scripts/design/run_design_round2ogb.sh](run/scripts/design/run_design_round2ogb.sh)

</details>



This document explains how to use GraphGym with the Open Graph Benchmark (OGB) datasets, including specialized components for OGB and experiment execution workflows. For more general information about running experiments, see [Experiment Orchestration](#6) and [Batch Experiments](#6.1).

## What is OGB?

The Open Graph Benchmark (OGB) is a collection of realistic, large-scale, and diverse benchmark datasets for graph machine learning. OGB datasets include molecular graphs, knowledge graphs, and social networks, offering standardized evaluation protocols for various graph-related tasks.

GraphGym provides specialized components and workflows to efficiently work with OGB datasets, allowing researchers to easily benchmark their GNN designs on these standardized datasets.

Sources: [graphgym/contrib/layer/generalconv_ogb.py:3-13]()

## OGB-specific Components in GraphGym

### Bond Feature Encoder

For molecular datasets in OGB, bonds (edges) have specific features that need proper encoding. The `BondEncoder` component is designed to handle these edge features:

```mermaid
classDiagram
    class BondEncoder {
        +bond_embedding_list: ModuleList
        +__init__(emb_dim)
        +forward(edge_feature)
    }
    
    class ModuleList {
        +Embedding modules
    }
    
    BondEncoder --> ModuleList: contains
```

The `BondEncoder` takes bond features and converts them into learned embeddings of a specified dimension, allowing the GNN to process the chemical information in the bonds.

Sources: [graphgym/contrib/layer/generalconv_ogb.py:16-33]()

### OGB-specific Convolution Layer

GraphGym provides a specialized convolution layer for OGB datasets:

```mermaid
classDiagram
    class MessagePassing {
        +propagate()
        +message()
        +update()
    }
    
    class GeneralOGBConvLayer {
        +in_channels: int
        +out_channels: int
        +weight: Parameter
        +bias: Parameter
        +bond_encoder: BondEncoder
        +forward(x, edge_index, edge_feature, edge_weight)
        +message(x_j, norm, edge_feature)
        +update(aggr_out)
    }
    
    class GeneralOGBConv {
        +model: GeneralOGBConvLayer
        +forward(batch)
    }
    
    class BondEncoder {
        +forward(edge_feature)
    }
    
    MessagePassing <|-- GeneralOGBConvLayer
    GeneralOGBConvLayer --> BondEncoder: uses
    GeneralOGBConv --> GeneralOGBConvLayer: wraps
```

The `GeneralOGBConvLayer` extends PyTorch Geometric's `MessagePassing` class to handle OGB-specific graph structures and features. The key features include:

1. Integration with `BondEncoder` to process edge features
2. Support for normalized aggregation based on configuration
3. Customizable message and update functions

The `GeneralOGBConv` class wraps `GeneralOGBConvLayer` to provide an interface compatible with GraphGym's layer registration system.

Sources: [graphgym/contrib/layer/generalconv_ogb.py:36-139]()

## Running OGB Experiments

### Experiment Workflow

```mermaid
flowchart TD
    A["Config Files & Grid Files"] --> B["configs_gen.py"]
    B --> C["Generated Configurations"]
    C --> D["parallel.sh (Execution)"]
    D --> E["GNN Training & Evaluation"]
    E --> F["agg_batch.py (Result Aggregation)"]
    F --> G["Analysis & Visualization"]
```

The workflow for running OGB experiments follows GraphGym's standard experiment orchestration pattern, with specific configurations for OGB datasets.

Sources: [run/scripts/design/run_design_round2ogb.sh:1-28]()

### Configuration Setup

OGB experiments are configured using a combination of base configuration files and grid search files:

1. Base configuration file (`configs/design/design_v2ogb.yaml`): Specifies the model architecture, dataset, and training parameters
2. Grid search file (`grids/design/round2ogb.txt`): Defines parameters to vary across experiments

These files are processed by `configs_gen.py` to generate a set of experiment configurations.

Sources: [run/scripts/design/run_design_round2ogb.sh:12-17]()

### Execution Script

The provided script `run_design_round2ogb.sh` demonstrates a complete workflow for OGB experiments:

```
# OGB results
DIR=design
CONFIG=design_v2ogb
GRID=round2ogb
REPEAT=3
MAX_JOBS=8

# generate configs (after controlling computational budget)
python configs_gen.py --config configs/${DIR}/${CONFIG}.yaml \
  --config_budget configs/${DIR}/${CONFIG}.yaml \
  --grid grids/${DIR}/${GRID}.txt \
  --out_dir configs
  
# run batch of configs
bash parallel.sh configs/${CONFIG}_grid_${GRID} $REPEAT $MAX_JOBS

# aggregate results for the batch
python agg_batch.py --dir results/${CONFIG}_grid_${GRID}
```

Key components of this workflow:

1. **Configuration Generation**: Uses `configs_gen.py` to generate experiment configurations based on the base config and grid file
2. **Parallel Execution**: Uses `parallel.sh` to run multiple experiments simultaneously
3. **Result Aggregation**: Uses `agg_batch.py` to collect and aggregate results from all experiments

Sources: [run/scripts/design/run_design_round2ogb.sh:3-27]()

## OGB Message Passing Details

The OGB-specific message passing mechanism extends the standard GNN message passing with special handling for bond features:

```mermaid
sequenceDiagram
    participant Batch as "Input Batch"
    participant Conv as "GeneralOGBConv"
    participant Layer as "GeneralOGBConvLayer"
    participant BondEnc as "BondEncoder"
    participant MP as "MessagePassing"
    
    Batch->>Conv: forward(batch)
    Conv->>Layer: forward(node_feature, edge_index, edge_feature)
    Layer->>Layer: x = matmul(x, weight)
    Layer->>BondEnc: bond_encoder(edge_feature)
    BondEnc-->>Layer: encoded edge features
    
    Note over Layer: Normalize edge weights if configured
    
    Layer->>MP: propagate(edge_index, x, norm, edge_feature)
    MP->>Layer: message(x_j, norm, edge_feature)
    Note over Layer: message combines node features with edge features
    MP->>Layer: update(aggregated_messages)
    Note over Layer: update applies bias if configured
    
    Layer-->>Conv: Updated node features
    Conv-->>Batch: Updated batch
```

In this mechanism:

1. Node features are linearly transformed using a weight matrix
2. Edge features are encoded using the `BondEncoder`
3. In the message function, node features are combined with the encoded edge features
4. The combined features are aggregated according to the configured aggregation method (e.g., sum, mean)
5. The aggregated features are optionally updated with a bias term

This approach allows the GNN to effectively utilize both node and edge information in molecular graphs.

Sources: [graphgym/contrib/layer/generalconv_ogb.py:86-121]()

## Data Flow in OGB Experiments

```mermaid
flowchart LR
    subgraph "Dataset Loading"
        A["OGB Dataset"] --> B["Node Features"]
        A --> C["Edge Features"]
        A --> D["Edge Indices"]
        A --> E["Labels"]
    end
    
    subgraph "Feature Processing"
        C --> F["BondEncoder"]
        F --> G["Encoded Edge Features"]
    end
    
    subgraph "GNN Forward Pass"
        B --> H["Node Transformation"]
        G --> I["Message Passing"]
        D --> I
        H --> I
        I --> J["Updated Node Features"]
    end
    
    subgraph "Prediction"
        J --> K["GNN Head"]
        K --> L["Predictions"]
        L --> M["Loss Computation"]
        E --> M
    end
```

This diagram illustrates the data flow when processing OGB datasets with GraphGym's specialized components. The key distinction from standard GNN processing is the inclusion of the `BondEncoder` for processing edge features, which is particularly important for molecular datasets.

Sources: [graphgym/contrib/layer/generalconv_ogb.py:16-139]()

## Edge Feature Integration in OGB Models

The key technical innovation in GraphGym's OGB handling is how edge features are incorporated into the message passing mechanism:

| Component | Function | Role in OGB Processing |
|-----------|----------|------------------------|
| BondEncoder | Embedding edge features | Transforms categorical bond features into continuous embeddings |
| GeneralOGBConvLayer.forward | Main processing logic | Applies linear transformation to node features and processes edge features |
| GeneralOGBConvLayer.message | Message creation | Combines node features with edge features during message passing |
| GeneralOGBConvLayer.update | Update function | Applies bias to aggregated features |

The message function specifically shows how edge features are integrated into the message passing:

```python
def message(self, x_j, norm, edge_feature):
    return norm.view(-1, 1) * (x_j + edge_feature) if norm is not None else (x_j + edge_feature)
```

This adds the encoded edge features directly to the sender node features before normalization, ensuring that chemical bond information contributes to the learned representation.

Sources: [graphgym/contrib/layer/generalconv_ogb.py:113-116]()

## Conclusion

GraphGym provides specialized components and workflows for working with OGB datasets, with particular focus on molecular graphs that have rich edge features. The `GeneralOGBConv` layer and `BondEncoder` are designed to effectively process these edge features, enabling GraphGym to perform well on OGB benchmark tasks.

To use these components in your experiments, configure your model to use the `generalogbconv` layer type, which is registered in the GraphGym layer registry.

Sources: [graphgym/contrib/layer/generalconv_ogb.py:139]()