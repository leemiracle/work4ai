<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/nni · page 1 NNI Overview · fetched 2026-11-19 -->

# NNI Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/img/nni_arch_overview.png](docs/img/nni_arch_overview.png)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/experiment/overview.rst](docs/source/experiment/overview.rst)
- [docs/source/feature_engineering/overview.rst](docs/source/feature_engineering/overview.rst)
- [docs/source/hpo/hpo_benchmark.rst](docs/source/hpo/hpo_benchmark.rst)
- [docs/source/release.rst](docs/source/release.rst)
- [docs/source/sharings/efficientnet.rst](docs/source/sharings/efficientnet.rst)
- [docs/source/sharings/hpo_comparison.rst](docs/source/sharings/hpo_comparison.rst)
- [docs/source/sharings/nni_colab_support.rst](docs/source/sharings/nni_colab_support.rst)
- [docs/source/sharings/op_evo_examples.rst](docs/source/sharings/op_evo_examples.rst)
- [docs/source/sharings/rocksdb_examples.rst](docs/source/sharings/rocksdb_examples.rst)
- [docs/source/sharings/squad_evolution_examples.rst](docs/source/sharings/squad_evolution_examples.rst)
- [setup.py](setup.py)

</details>



Neural Network Intelligence (NNI) is an open-source automated machine learning toolkit designed to help researchers and engineers streamline the process of neural network optimization and deployment. NNI automates feature engineering, neural architecture search, hyperparameter tuning, and model compression while supporting multiple deep learning frameworks and training environments.

## System Architecture

The following diagram illustrates the high-level architecture of NNI:

```mermaid
graph TD
    User(User) --> |uses| CLI["nnictl CLI"]
    User --> |uses| WebUI["Web UI"]
    CLI --> |manages| NNIManager["NNI Manager"]
    WebUI --> |displays data from| NNIManager
    NNIManager --> |schedules| TS["Training Services"]
    TS --> |runs| Trials["Trial Jobs"]
    NNIManager <--> |communicates with| Tuner["Tuners/Assessors"]
    Tuner --> |suggests parameters| NNIManager
    Trials --> |report metrics| NNIManager
    
    subgraph "Core Components"
        NNIManager
        Tuner
        TS
    end
```

Sources: [README.md:1-48](https://github.com/microsoft/nni/blob/master/README.md)

### Core Components

1. **NNI Manager**: The central component orchestrating the entire experiment. It manages the experiment lifecycle, communicates with tuners/assessors, and schedules trials on training services.

2. **Tuners/Assessors**: Algorithms that explore the search space and provide parameter suggestions based on previous trial results. Tuners generate new configurations while assessors evaluate and filter them.

3. **Training Services**: Abstractions that execute trials on different environments, including local machines, remote servers, and cloud platforms.

4. **Trial Jobs**: Individual training runs with specific hyperparameter configurations or model architectures.

5. **Web UI**: A visual interface for monitoring experiments, visualizing results, and managing trials.

6. **Command Line Interface (nnictl)**: Command-line tools for managing experiments.

Sources: [README.md:42-131](https://github.com/microsoft/nni/blob/master/README.md)

## Experiment Lifecycle

```mermaid
flowchart LR
    subgraph "User Actions"
        Create["Create Experiment"]
        View["View Experiment"]
        Update["Update Experiment"]
        Resume["Resume Experiment"]
        Stop["Stop Experiment"]
    end
    
    subgraph "Experiment Lifecycle"
        Config["Experiment Config"]
        Manager["NNI Manager"]
        Trials["Trial Jobs"]
        Results["Results Collection"]
    end
    
    Create --> Config
    Config --> Manager
    Manager --> Trials
    Trials --> Results
    Results --> Manager
    
    View --> Manager
    Update --> Manager
    Resume --> Manager
    Stop --> Manager
```

Sources: [docs/source/experiment/overview.rst:1-14](https://github.com/microsoft/nni/blob/master/docs/source/experiment/overview.rst)

A typical NNI experiment follows this workflow:

1. **Experiment Creation**: The user provides a configuration file specifying the search space, tuner algorithm, training service, and trial code.

2. **Trial Execution**: The NNI Manager coordinates with tuners to generate parameter configurations and schedules trials on the specified training service.

3. **Result Collection**: Trials report metrics back to the NNI Manager, which forwards them to tuners to guide the search process.

4. **Visualization and Control**: Users can monitor progress, view results, and control the experiment through the Web UI or CLI.

## Key Features

NNI provides four main capabilities for machine learning automation:

### 1. Hyperparameter Optimization (HPO)

NNI supports a wide range of tuning algorithms for finding optimal hyperparameters:

| Category | Algorithms |
|----------|------------|
| Exhaustive search | Grid Search, Random |
| Heuristic search | Anneal, Evolution, Hyperband, PBT |
| Bayesian optimization | BOHB, DNGO, GP, Metis, SMAC, TPE |

Sources: [README.md:62-90](https://github.com/microsoft/nni/blob/master/README.md)

### 2. Neural Architecture Search (NAS)

For automating neural network design, NNI offers:

| Category | Strategies |
|----------|------------|
| Multi-trial | Grid Search, Random, Regularized Evolution, TPE, Policy-based RL |
| One-shot | DARTS, ENAS, FBNet, ProxylessNAS, SPOS |

Sources: [README.md:92-109](https://github.com/microsoft/nni/blob/master/README.md)

### 3. Model Compression

NNI includes tools for reducing model size and improving inference efficiency:

| Category | Techniques |
|----------|------------|
| Pruning | Level, L1 Norm, Taylor FO, Movement, AGP, Auto Compress |
| Quantization | Naive, QAT, LSQ, Observer, DoReFa, BNN |

Sources: [README.md:111-134](https://github.com/microsoft/nni/blob/master/README.md)

### 4. Feature Engineering

For tabular data, NNI provides feature selection methods:

- Gradient-based Feature Selector
- GBDT-based Feature Selector

Sources: [docs/source/feature_engineering/overview.rst:1-20](https://github.com/microsoft/nni/blob/master/docs/source/feature_engineering/overview.rst)

## Training Services

NNI abstracts the computation resources through various training services:

```mermaid
graph TD
    NNIManager["NNI Manager"] --> |dispatches trials to| TS["Training Services"]
    
    subgraph "Training Platforms"
        Local["Local Machine"]
        Remote["Remote SSH Servers"]
        AzureML["Azure Machine Learning"]
        Kubernetes["Kubernetes Cluster"]
        OpenPAI["OpenPAI Platform"]
    end
    
    TS --> Local
    TS --> Remote
    TS --> AzureML
    TS --> Kubernetes
    TS --> OpenPAI
```

Sources: [README.md:155-180](https://github.com/microsoft/nni/blob/master/README.md)

| Service Type | Description |
|--------------|-------------|
| Local | Run trials on the local machine |
| Remote | Run trials on remote SSH servers |
| Azure ML | Run trials on Azure Machine Learning |
| Kubernetes-based | Run trials on Kubernetes, OpenPAI, Kubeflow, etc. |
| Hybrid | Run trials across multiple training services |

## Supported Frameworks

NNI works with multiple machine learning frameworks:

| Framework | Support |
|-----------|---------|
| PyTorch | Full support for HPO, NAS, and Compression |
| TensorFlow | Full support for HPO, NAS, and Compression |
| Scikit-learn | Support for HPO |
| XGBoost | Support for HPO |
| LightGBM | Support for HPO |
| MXNet | Support for HPO |
| Caffe2 | Support for HPO |

Sources: [README.md:154-164](https://github.com/microsoft/nni/blob/master/README.md)

## Installation and Quick Start

Install NNI using pip:

```bash
pip install nni
```

A basic NNI experiment requires:

1. **Search space definition** (JSON format)
2. **Trial code** that uses NNI APIs to receive parameters and report results
3. **Experiment configuration** (YAML format)
4. **Launch command** using `nnictl create`

Sources: [setup.py:30-47](https://github.com/microsoft/nni/blob/master/setup.py), [README.md:30-41](https://github.com/microsoft/nni/blob/master/README.md)

## Web UI

NNI provides a comprehensive Web UI for experiment monitoring:

```mermaid
graph TD
    WebUI["Web UI"] --> Overview["Overview Dashboard"]
    WebUI --> Detail["Trial Details Page"]
    WebUI --> HyperParams["Hyperparameter Page"]
    WebUI --> Intermediate["Intermediate Results"]
    
    Overview --> TrialTable["Trial Table"]
    Overview --> MetricGraph["Metric Graphs"]
    Overview --> Status["Status Charts"]
    
    Detail --> Parameters["Trial Parameters"]
    Detail --> Metrics["Trial Metrics"]
    Detail --> Log["Trial Logs"]
```

The Web UI allows users to:
- Monitor experiment progress and results
- Compare different trials
- Analyze hyperparameter importance
- View intermediate metrics during training
- Manage trial execution (kill, modify, etc.)

Sources: [README.md:206](https://github.com/microsoft/nni/blob/master/README.md)

## Recent Developments

Recent major releases have focused on:

1. New Web UI with improved usability
2. Refactored NAS framework with enhanced debuggability and expressiveness
3. Improved model compression framework with support for multi-compression fusion
4. Enhanced training services with reduced latency and better fault tolerance

Sources: [docs/source/release.rst:8-127](https://github.com/microsoft/nni/blob/master/docs/source/release.rst)

## Resources and Community

NNI is an open-source project with active community development. Resources include:

- Documentation: https://nni.readthedocs.io/
- GitHub repository: https://github.com/microsoft/nni
- Examples and tutorials: Various quickstart guides for HPO, NAS, and compression
- Community discussions: GitHub issues and discussions

Sources: [README.md:208-227](https://github.com/microsoft/nni/blob/master/README.md)

---

