# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [benchmarl/__init__.py](benchmarl/__init__.py)
- [benchmarl/environments/vmas/common.py](benchmarl/environments/vmas/common.py)
- [benchmarl/models/__init__.py](benchmarl/models/__init__.py)
- [docs/source/concepts/components.rst](docs/source/concepts/components.rst)
- [docs/source/usage/notebooks.rst](docs/source/usage/notebooks.rst)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



## Purpose and Scope

BenchMARL is a Multi-Agent Reinforcement Learning (MARL) training library designed to enable reproducibility and benchmarking across different MARL algorithms and environments. This library provides a standardized interface for comparing algorithms, environments, and models in the multi-agent domain through a unified training pipeline.

For detailed installation instructions, see [Installation](#2.1). For hands-on tutorials, see [Quick Start Tutorial](#2.2). For information about specific algorithms, environments, and models, see [Algorithms](#4), [Environments](#5), and [Models](#6) respectively.

## Core Design Principles

BenchMARL is built around six fundamental design tenets that guide its architecture and implementation:

- **Reproducibility through systematical grounding and standardization of configuration**
- **Standardised and statistically-strong plotting and reporting** 
- **Experiments that are independent of the algorithm, environment, and model choices**
- **Breadth over the MARL ecosystem**
- **Easy implementation of new algorithms, environments, and models**
- **Leveraging the know-how and infrastructure of TorchRL, without reinventing the wheel**

Sources: [README.md:36-43]()

## System Architecture Overview

### High-Level Component Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["benchmarl/run.py<br/>Command Line Interface"]
        API["Experiment Class<br/>Python API"]
        Notebooks["Jupyter Notebooks<br/>Interactive Usage"]
    end
    
    subgraph "Core Orchestration"
        EXP["Experiment<br/>benchmarl.experiment.Experiment"]
        BENCH["Benchmark<br/>benchmarl.benchmark.Benchmark"]
        CONFIG["ExperimentConfig<br/>benchmarl.experiment.ExperimentConfig"]
    end
    
    subgraph "Configuration System"
        HYDRA["Hydra Framework<br/>hydra.core.config_store"]
        YAML["YAML Configs<br/>benchmarl/conf/"]
        SCHEMAS["Config Schemas<br/>Dataclass Validation"]
    end
    
    subgraph "Algorithm Registry"
        ALGO_REG["algorithm_config_registry<br/>benchmarl.algorithms"]
        MAPPO["MappoConfig<br/>benchmarl.algorithms.Mappo"]
        QMIX["QmixConfig<br/>benchmarl.algorithms.Qmix"]
        SAC["MasacConfig<br/>benchmarl.algorithms.Masac"]
    end
    
    subgraph "Environment System"
        TASK_REG["_task_class_registry<br/>benchmarl.environments"]
        VMAS["VmasTask<br/>benchmarl.environments.VmasTask"]
        SMAC["Smacv2Task<br/>benchmarl.environments.Smacv2Task"]
        PETTING["PettingZooTask<br/>benchmarl.environments.PettingZooTask"]
    end
    
    subgraph "Model System"
        MODEL_REG["model_config_registry<br/>benchmarl.models"]
        MLP["MlpConfig<br/>benchmarl.models.MlpConfig"]
        GNN["GnnConfig<br/>benchmarl.models.GnnConfig"]
        CNN["CnnConfig<br/>benchmarl.models.CnnConfig"]
    end
    
    subgraph "Backend Infrastructure"
        TORCHRL["TorchRL<br/>torchrl.*"]
        LOGGER["Logging System<br/>torchrl.record.loggers"]
        CHECKPOINT["Checkpointing<br/>Experiment Persistence"]
    end
    
    CLI --> EXP
    API --> EXP
    API --> BENCH
    Notebooks --> API
    
    EXP --> CONFIG
    EXP --> ALGO_REG
    EXP --> TASK_REG
    EXP --> MODEL_REG
    
    BENCH --> EXP
    
    HYDRA --> YAML
    HYDRA --> SCHEMAS
    CONFIG <--> HYDRA
    ALGO_REG <--> HYDRA
    TASK_REG <--> HYDRA
    MODEL_REG <--> HYDRA
    
    EXP --> TORCHRL
    EXP --> LOGGER
    EXP --> CHECKPOINT
```

Sources: [benchmarl/__init__.py:12-16](), [benchmarl/__init__.py:25-38](), [README.md:26-34]()

### Configuration and Execution Flow

```mermaid
graph TD
    subgraph "Configuration Loading"
        A["Load YAML Configs<br/>benchmarl/conf/"]
        B["Hydra Composition<br/>hydra.core.config_store.ConfigStore"]
        C["Create ExperimentConfig<br/>benchmarl.experiment.ExperimentConfig"]
        D["Create AlgorithmConfig<br/>benchmarl.algorithms.*.Config"]
        E["Create TaskConfig<br/>benchmarl.environments.*.TaskClass"]
        F["Create ModelConfig<br/>benchmarl.models.*.Config"]
    end
    
    subgraph "Initialization"
        G["Experiment.__init__<br/>benchmarl.experiment.Experiment"]
        H["Setup Environment<br/>TaskClass.get_env_fun()"]
        I["Setup Algorithm<br/>Algorithm._get_loss()"]
        J["Setup Models<br/>Model.get_model()"]
        K["Setup Collector<br/>TorchRL DataCollector"]
    end
    
    subgraph "Training Loop"
        L["Data Collection<br/>collector.next()"]
        M["Algorithm Training<br/>loss_module.forward()"]
        N["Evaluation<br/>evaluation_env.rollout()"]
        O["Logging<br/>logger.log_scalar()"]
        P["Checkpointing<br/>experiment.save()"]
    end
    
    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
    
    C --> G
    D --> G
    E --> G
    F --> G
    
    G --> H
    G --> I
    G --> J
    G --> K
    
    K --> L
    H --> L
    I --> M
    J --> M
    L --> M
    M --> N
    N --> O
    M --> P
    L --> L
```

Sources: [benchmarl/__init__.py:29-38](), [README.md:137-175]()

## Core Abstractions

### Experiment and Benchmark Classes

The `Experiment` class represents a single training run with fixed algorithm, task, and model configurations. Multiple experiments can be grouped into a `Benchmark` for systematic comparison.

| Component | Class | Purpose |
|-----------|--------|---------|
| Single Training Run | `benchmarl.experiment.Experiment` | Orchestrates training with fixed components |
| Multiple Experiments | `benchmarl.benchmark.Benchmark` | Manages collections of experiments for comparison |
| Configuration | `benchmarl.experiment.ExperimentConfig` | Defines training hyperparameters |

Sources: [README.md:218-230]()

### Algorithm Ecosystem

BenchMARL supports multiple MARL algorithm families with different characteristics:

```mermaid
graph TB
    subgraph "On-Policy Algorithms"
        MAPPO["MAPPO<br/>benchmarl.algorithms.Mappo<br/>Centralized Critic"]
        IPPO["IPPO<br/>benchmarl.algorithms.Ippo<br/>Independent Critics"]
    end
    
    subgraph "Off-Policy Actor-Critic"
        MADDPG["MADDPG<br/>benchmarl.algorithms.Maddpg<br/>Centralized Critic"]
        IDDPG["IDDPG<br/>benchmarl.algorithms.Iddpg<br/>Independent Critics"]
        MASAC["MASAC<br/>benchmarl.algorithms.Masac<br/>Centralized Critic"]
        ISAC["ISAC<br/>benchmarl.algorithms.Isac<br/>Independent Critics"]
    end
    
    subgraph "Value-Based Methods"
        QMIX["QMIX<br/>benchmarl.algorithms.Qmix<br/>Non-linear Mixing"]
        VDN["VDN<br/>benchmarl.algorithms.Vdn<br/>Linear Mixing"]
        IQL["IQL<br/>benchmarl.algorithms.Iql<br/>Independent Q-Learning"]
    end
    
    subgraph "Action Space Support"
        CONTINUOUS["Continuous Actions<br/>DDPG/SAC families"]
        DISCRETE["Discrete Actions<br/>PPO/DQN families"]
        BOTH["Both Supported<br/>SAC/PPO families"]
    end
    
    MADDPG --> CONTINUOUS
    IDDPG --> CONTINUOUS
    
    QMIX --> DISCRETE
    VDN --> DISCRETE
    IQL --> DISCRETE
    
    MASAC --> BOTH
    ISAC --> BOTH
    MAPPO --> BOTH
    IPPO --> BOTH
```

Sources: [README.md:232-246](), [docs/source/concepts/components.rst:42-69]()

### Environment Integration

The library supports multiple multi-agent environments through a standardized interface:

| Environment | Task Enum | Task Count | Cooperation Type |
|-------------|-----------|------------|------------------|
| VMAS | `benchmarl.environments.VmasTask` | 27 | Cooperative + Competitive |
| SMACv2 | `benchmarl.environments.Smacv2Task` | 15 | Cooperative |
| PettingZoo | `benchmarl.environments.PettingZooTask` | 10 | Cooperative + Competitive |
| MeltingPot | `benchmarl.environments.MeltingPotTask` | 49 | Cooperative + Competitive |
| MAgent2 | `benchmarl.environments.MAgentTask` | 1 | Cooperative + Competitive |

Sources: [README.md:249-260](), [benchmarl/environments/vmas/common.py:85-119]()

### Model Architecture System

Neural network models are organized through a registry system supporting various architectures:

```mermaid
graph TB
    subgraph "Model Registry"
        REG["model_config_registry<br/>benchmarl.models.__init__.py"]
    end
    
    subgraph "Base Models"
        MLP["Mlp/MlpConfig<br/>benchmarl.models.mlp"]
        GNN["Gnn/GnnConfig<br/>benchmarl.models.gnn"]
        CNN["Cnn/CnnConfig<br/>benchmarl.models.cnn"]
        GRU["Gru/GruConfig<br/>benchmarl.models.gru"]
        LSTM["Lstm/LstmConfig<br/>benchmarl.models.lstm"]
        DEEPSETS["Deepsets/DeepsetsConfig<br/>benchmarl.models.deepsets"]
    end
    
    subgraph "Composition"
        SEQ["SequenceModel<br/>benchmarl.models.common.SequenceModel<br/>Layer Concatenation"]
    end
    
    REG --> MLP
    REG --> GNN
    REG --> CNN
    REG --> GRU
    REG --> LSTM
    REG --> DEEPSETS
    
    MLP --> SEQ
    GNN --> SEQ
    CNN --> SEQ
    GRU --> SEQ
    LSTM --> SEQ
    DEEPSETS --> SEQ
```

Sources: [benchmarl/models/__init__.py:36-43](), [README.md:268-281]()

## Entry Points and Usage Patterns

### Command Line Interface

The primary entry point is through the command line using Hydra configuration composition:

```bash
python benchmarl/run.py algorithm=mappo task=vmas/balance
```

Sources: [README.md:144-148]()

### Python API

Direct programmatic access through the `Experiment` and `Benchmark` classes:

```python
experiment = Experiment(
    task=VmasTask.BALANCE.get_from_yaml(),
    algorithm_config=MappoConfig.get_from_yaml(),
    model_config=MlpConfig.get_from_yaml(),
    critic_model_config=MlpConfig.get_from_yaml(),
    seed=0,
    config=ExperimentConfig.get_from_yaml(),
)
```

Sources: [README.md:165-175]()

### Dependencies and Backend

BenchMARL is built on top of several key dependencies that provide its core functionality:

| Dependency | Purpose | Version Requirement |
|------------|---------|-------------------|
| `torchrl` | Backend MARL framework | ~0.8.0 |
| `hydra-core` | Configuration management | Latest |
| `tqdm` | Progress bars | Latest |
| `torchvision` | Vision utilities | Latest |

Sources: [setup.py:49]()

The library leverages TorchRL's efficient backend while providing a higher-level interface specifically designed for multi-agent reinforcement learning research and benchmarking.

Sources: [README.md:30-31](), [setup.py:42-60]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/usage/installation.rst](docs/source/usage/installation.rst)
- [notebooks/run.ipynb](notebooks/run.ipynb)
- [test/test_magent.py](test/test_magent.py)
- [test/utils.py](test/utils.py)

</details>



This page provides an overview of how to get started with BenchMARL, including installation basics and the main ways to run experiments. It covers the essential entry points and workflows needed to begin using the library effectively.

For detailed installation instructions including environment-specific dependencies, see [Installation](#2.1). For comprehensive tutorial examples with step-by-step guidance, see [Quick Start Tutorial](#2.2). For deeper understanding of the underlying system design, see [Core Concepts](#3).

## Overview

BenchMARL provides multiple ways to run multi-agent reinforcement learning experiments, each suited to different use cases and workflows. The library is designed around a configuration-driven approach that allows experiments to be defined declaratively and executed through various interfaces.

### Entry Points and Usage Patterns

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["Command Line Interface<br/>benchmarl/run.py"]
        Python["Python API<br/>Direct Import Usage"]
        Notebook["Jupyter Notebooks<br/>Interactive Development"]
    end
    
    subgraph "Core Orchestration"
        Experiment["Experiment Class<br/>Single Experiment Runner"]
        Benchmark["Benchmark Class<br/>Multi-Experiment Manager"]
        ExperimentConfig["ExperimentConfig<br/>Training Parameters"]
    end
    
    subgraph "Configuration System"
        YAML["YAML Config Files<br/>Declarative Setup"]
        Hydra["Hydra Framework<br/>Config Composition"]
        Registry["Component Registries<br/>Available Options"]
    end
    
    CLI --> Hydra
    Python --> Experiment
    Python --> Benchmark
    Notebook --> Python
    
    Hydra --> YAML
    Hydra --> Registry
    Hydra --> ExperimentConfig
    
    Experiment --> ExperimentConfig
    Benchmark --> Experiment
    
    ExperimentConfig --> "Training Loop"
    
    style CLI fill:#f9f9f9
    style Python fill:#f9f9f9
    style Experiment fill:#e8f4f8
    style Benchmark fill:#e8f4f8
```

**Title:** BenchMARL Entry Points and Core Workflow

Sources: [benchmarl/run.py](), [notebooks/run.ipynb:154-181](), [benchmarl/experiment.py](), [benchmarl/benchmark.py]()

## Installation Overview

BenchMARL has a modular installation approach where the core library provides the essential framework, and optional dependencies can be installed based on your specific needs.

### Basic Installation

The minimal installation provides the core BenchMARL functionality:

```bash
pip install benchmarl
```

For development or to access configuration files and examples:

```bash
git clone https://github.com/facebookresearch/BenchMARL.git
pip install -e BenchMARL
```

### Component Dependencies

BenchMARL's modular design means most environment and model dependencies are optional:

| Component Type | Examples | Installation Command |
|----------------|----------|---------------------|
| Environments | VMAS, PettingZoo, SMACv2 | `pip install vmas "pettingzoo[all]"` |
| Models | GNN architectures | `pip install torch_geometric` |
| Logging | Weights & Biases, video rendering | `pip install wandb moviepy` |

For comprehensive installation details including environment-specific setup instructions, see [Installation](#2.1).

Sources: [docs/source/usage/installation.rst:17-31](), [docs/source/usage/installation.rst:48-98]()

## Quick Usage Examples

### Command Line Interface

The CLI provides the quickest way to run experiments using predefined configurations:

```bash
# Single experiment
python benchmarl/run.py algorithm=mappo task=vmas/balance experiment.max_n_frames=12000

# Multi-run benchmark
python benchmarl/run.py -m algorithm=mappo,qmix task=vmas/balance,vmas/sampling seed=0,1
```

### Python API Usage

```mermaid
graph LR
    subgraph "Configuration Loading"
        ExperimentConfig["ExperimentConfig.get_from_yaml()"]
        AlgoConfig["MappoConfig.get_from_yaml()"]
        TaskConfig["VmasTask.BALANCE.get_from_yaml()"]
        ModelConfig["MlpConfig.get_from_yaml()"]
    end
    
    subgraph "Experiment Creation"
        Experiment["Experiment(__init__)"]
        Run["experiment.run()"]
    end
    
    subgraph "Multi-Experiment"
        Benchmark["Benchmark(__init__)"]
        Sequential["benchmark.run_sequential()"]
    end
    
    ExperimentConfig --> Experiment
    AlgoConfig --> Experiment
    TaskConfig --> Experiment
    ModelConfig --> Experiment
    
    Experiment --> Run
    
    ExperimentConfig --> Benchmark
    AlgoConfig --> Benchmark
    TaskConfig --> Benchmark
    ModelConfig --> Benchmark
    
    Benchmark --> Sequential
    
    style Experiment fill:#e8f4f8
    style Benchmark fill:#e8f4f8
```

**Title:** Python API Configuration and Execution Flow

For single experiments:

```python
from benchmarl.algorithms import MappoConfig
from benchmarl.environments import VmasTask
from benchmarl.experiment import Experiment, ExperimentConfig
from benchmarl.models.mlp import MlpConfig

# Load configurations from YAML files
experiment_config = ExperimentConfig.get_from_yaml()
task = VmasTask.BALANCE.get_from_yaml()
algorithm_config = MappoConfig.get_from_yaml()
model_config = MlpConfig.get_from_yaml()

# Create and run experiment
experiment = Experiment(
    task=task,
    algorithm_config=algorithm_config,
    model_config=model_config,
    seed=0,
    config=experiment_config,
)
experiment.run()
```

For benchmarking multiple experiments:

```python
from benchmarl.benchmark import Benchmark

benchmark = Benchmark(
    algorithm_configs=[MappoConfig.get_from_yaml(), QmixConfig.get_from_yaml()],
    tasks=[VmasTask.BALANCE.get_from_yaml(), VmasTask.SAMPLING.get_from_yaml()],
    seeds={0, 1},
    experiment_config=experiment_config,
    model_config=model_config,
)
benchmark.run_sequential()
```

Sources: [notebooks/run.ipynb:112](), [notebooks/run.ipynb:130](), [notebooks/run.ipynb:154-181](), [notebooks/run.ipynb:198-230]()

## Configuration System Overview

BenchMARL uses a hierarchical configuration system built on Hydra that separates concerns into distinct configuration categories:

| Configuration Type | Purpose | Example Files |
|-------------------|---------|---------------|
| `experiment` | Training parameters, logging, device settings | `base_experiment.yaml` |
| `algorithm` | Algorithm-specific hyperparameters | `mappo.yaml`, `qmix.yaml` |
| `task` | Environment and task configuration | `vmas/balance.yaml` |
| `model` | Neural network architecture | `layers/mlp.yaml` |

The system supports both YAML-based configuration loading and programmatic configuration through dedicated config classes like `ExperimentConfig`, `MappoConfig`, and `MlpConfig`.

Sources: [notebooks/run.ipynb:160-167](), [benchmarl/conf/]()

## Next Steps

Once you have BenchMARL installed, you can:

1. **Follow the detailed tutorial**: See [Quick Start Tutorial](#2.2) for step-by-step examples
2. **Understand the system**: Read [Core Concepts](#3) to learn about experiments, algorithms, and environments
3. **Explore algorithms**: Browse [Algorithms](#4) to understand available MARL methods
4. **Try different environments**: Check [Environments](#5) for supported multi-agent tasks
5. **Customize models**: Learn about neural network options in [Models](#6)

The most common starting workflow is to begin with the command line interface using predefined configurations, then gradually move to the Python API for more customization as your needs evolve.

Sources: [notebooks/run.ipynb:94-232](), [docs/source/usage/installation.rst]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/unittest/install_dependencies.sh](.github/unittest/install_dependencies.sh)
- [.github/unittest/install_dependencies_nightly.sh](.github/unittest/install_dependencies_nightly.sh)
- [docs/source/usage/installation.rst](docs/source/usage/installation.rst)
- [test/test_magent.py](test/test_magent.py)
- [test/utils.py](test/utils.py)

</details>



This page provides comprehensive installation instructions for BenchMARL, including core dependencies, optional packages for different environments, and model-specific requirements. The installation system is designed with modular dependencies to keep the core framework lightweight while supporting extensive environment and model ecosystems.

For information about basic usage after installation, see [Quick Start Tutorial](#2.2). For details about supported environments and their configurations, see [Supported Environments](#5.2).

## Prerequisites and Core Installation

### Installing TorchRL

BenchMARL requires TorchRL as its foundational reinforcement learning library. Install it from PyPI:

```bash
pip install torchrl
```

For nightly versions or alternative installation methods, refer to the [TorchRL installation guide](https://github.com/pytorch/rl#installation).

### Installing BenchMARL

**Option 1: Install from PyPI (Recommended for users)**
```bash
pip install benchmarl
```

**Option 2: Install from source (Recommended for development)**
```bash
git clone https://github.com/facebookresearch/BenchMARL.git
pip install -e BenchMARL
```

The source installation provides access to configuration files and scripts in the repository.

**Sources:** [docs/source/usage/installation.rst:5-32]()

## Installation Dependency Architecture

```mermaid
graph TD
    subgraph "Core Dependencies"
        TorchRL["torchrl<br/>Core RL Framework"]
        Hydra["hydra-core<br/>Configuration Management"]
        PyTorch["torch<br/>Deep Learning Framework"]
    end
    
    subgraph "Optional Logging"
        WandB["wandb<br/>Experiment Tracking"]
        MoviePy["moviepy<br/>Video Generation"]
    end
    
    subgraph "Environment Dependencies"
        VMAS["vmas<br/>Vectorized Multi-Agent"]
        PettingZoo["pettingzoo[all]<br/>Multi-Agent Games"]
        MeltingPot["dm-meltingpot<br/>Social Dynamics"]
        SMACv2["smacv2<br/>StarCraft II"]
        MAgent2["MAgent2<br/>Large-Scale Simulation"]
    end
    
    subgraph "Model Dependencies"
        PyG["torch_geometric<br/>Graph Neural Networks"]
        TorchVision["torchvision<br/>Computer Vision"]
    end
    
    subgraph "Development Dependencies"
        Pytest["pytest<br/>Testing Framework"]
        Flake8["flake8<br/>Code Linting"]
        Tqdm["tqdm<br/>Progress Bars"]
    end
    
    BenchMARL --> TorchRL
    BenchMARL --> Hydra
    TorchRL --> PyTorch
    
    BenchMARL -.->|Optional| WandB
    BenchMARL -.->|Optional| MoviePy
    
    BenchMARL -.->|Optional| VMAS
    BenchMARL -.->|Optional| PettingZoo
    BenchMARL -.->|Optional| MeltingPot
    BenchMARL -.->|Optional| SMACv2
    BenchMARL -.->|Optional| MAgent2
    
    BenchMARL -.->|Optional| PyG
    BenchMARL -.->|Optional| TorchVision
    
    BenchMARL -.->|Development| Pytest
    BenchMARL -.->|Development| Flake8
    BenchMARL -.->|Development| Tqdm
```

**Sources:** [docs/source/usage/installation.rst:1-118](), [.github/unittest/install_dependencies.sh:3-11]()

## Optional Logging and Rendering Tools

BenchMARL supports various logging backends and video rendering capabilities:

```bash
pip install wandb moviepy
```

These packages enable:
- **wandb**: Weights & Biases integration for experiment tracking and visualization
- **moviepy**: Video generation from environment renderings

**Sources:** [docs/source/usage/installation.rst:39-47]()

## Environment Package Installation

All environment dependencies are optional and can be installed separately based on your needs. BenchMARL uses a dependency detection system to gracefully handle missing packages.

### VMAS
Vectorized Multi-Agent Simulator with 27 available tasks:
```bash
pip install vmas
```

### PettingZoo
Multi-agent reinforcement learning environments with 10 supported tasks:
```bash
pip install "pettingzoo[all]"
```

### MeltingPot
Google DeepMind's social dynamics environments with 49 tasks:
```bash
pip install "dm-meltingpot"
```

### SMACv2
StarCraft II Multi-Agent Challenge with 15 combat scenarios:
```bash
# Follow instructions at: https://github.com/oxwhirl/smacv2
```

The SMACv2 installation requires additional setup beyond pip installation. See the [Linux installation script](.github/unittest/install_smacv2.sh) used in CI for reference.

### MAgent2
Large-scale multi-agent environments:
```bash
pip install git+https://github.com/Farama-Foundation/MAgent2
```

**Sources:** [docs/source/usage/installation.rst:48-98]()

## Model-Specific Dependencies

### Graph Neural Networks (GNN)
GNN models require PyTorch Geometric:
```bash
pip install torch_geometric
```

This enables the use of graph-based neural architectures for multi-agent coordination.

**Sources:** [docs/source/usage/installation.rst:100-118]()

## Dependency Detection System

BenchMARL implements a robust dependency detection mechanism that allows the framework to operate with missing optional packages:

```mermaid
graph LR
    subgraph "Dependency Detection Module"
        Utils["test/utils.py<br/>_has_* variables"]
        ImportCheck["importlib.util.find_spec()"]
    end
    
    subgraph "Environment Checks"
        VMAS_Check["_has_vmas"]
        SMAC_Check["_has_smacv2"] 
        Petting_Check["_has_pettingzoo"]
        Melting_Check["_has_meltingpot"]
        MAgent_Check["_has_magent2"]
    end
    
    subgraph "Runtime Behavior"
        SkipTest["pytest.mark.skipif"]
        GracefulFail["Graceful degradation"]
    end
    
    ImportCheck --> VMAS_Check
    ImportCheck --> SMAC_Check
    ImportCheck --> Petting_Check
    ImportCheck --> Melting_Check
    ImportCheck --> MAgent_Check
    
    VMAS_Check --> SkipTest
    SMAC_Check --> SkipTest
    Petting_Check --> SkipTest
    Melting_Check --> SkipTest
    MAgent_Check --> SkipTest
    
    Utils --> GracefulFail
```

The system uses `importlib.util.find_spec()` to detect available packages at runtime. Tests automatically skip when required packages are unavailable, and the framework provides informative error messages when attempting to use unavailable environments.

**Sources:** [test/utils.py:7-14](), [test/test_magent.py:25]()

## Development Installation

For contributors and developers, additional testing and development dependencies are required:

```bash
pip install flake8 pytest pytest-cov hydra-core tqdm
pip install torch_geometric torchvision "av<14"
```

The CI system also installs nightly versions for testing compatibility:

```bash
# Nightly PyTorch (optional)
pip install --pre torch --extra-index-url https://download.pytorch.org/whl/nightly/cpu

# Development versions of core dependencies
pip install git+https://github.com/pytorch/tensordict.git
pip install git+https://github.com/pytorch/rl.git
```

**Sources:** [.github/unittest/install_dependencies.sh:3-11](), [.github/unittest/install_dependencies_nightly.sh:15-24]()

## Installation Verification

After installation, you can verify that BenchMARL is properly installed by running a simple experiment or checking the available environments and algorithms through the Python API. The framework will automatically detect which optional packages are available and configure itself accordingly.

---

# Page: Quick Start Tutorial

# Quick Start Tutorial

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [benchmarl/models/__init__.py](benchmarl/models/__init__.py)
- [docs/source/concepts/components.rst](docs/source/concepts/components.rst)
- [docs/source/usage/notebooks.rst](docs/source/usage/notebooks.rst)
- [notebooks/run.ipynb](notebooks/run.ipynb)

</details>



This tutorial provides basic examples for running MARL experiments using BenchMARL through both command line interface and Python API. It covers single experiments and multi-experiment benchmarks with simple configuration examples.

For installation instructions, see [Installation](#2.1). For detailed configuration management, see [Configuration Management](#3.2). For comprehensive component documentation, see [Component Architecture](#3.3).

## Command Line Interface

BenchMARL provides a simple command line interface through [benchmarl/run.py:1-1](). The basic syntax follows Hydra's configuration override pattern:

```bash
python benchmarl/run.py algorithm=mappo task=vmas/balance
```

### Single Experiment

Run a single training experiment with MAPPO algorithm on the VMAS balance task:

```bash
python benchmarl/run.py algorithm=mappo task=vmas/balance
```

### Multi-Run Benchmarks

Execute multiple experiments across different algorithms, tasks, and seeds using Hydra's multi-run feature:

```bash
python benchmarl/run.py -m algorithm=mappo,qmix,masac task=vmas/balance,vmas/sampling seed=0,1
```

This creates a Cartesian product: 3 algorithms × 2 tasks × 2 seeds = 12 total experiments.

### CLI Configuration Overview

```mermaid
graph TB
    CLI["python benchmarl/run.py"]
    
    subgraph "Configuration Parameters"
        ALG["algorithm=mappo"]
        TASK["task=vmas/balance"] 
        EXP["experiment.lr=0.03"]
        MODEL["model=layers/mlp"]
        SEED["seed=0"]
    end
    
    subgraph "Hydra Processing"
        HYDRA["Hydra Framework"]
        COMPOSE["Config Composition"]
        OVERRIDE["Parameter Override"]
    end
    
    subgraph "Core Classes"
        EXP_CLASS["Experiment"]
        ALG_CONFIG["AlgorithmConfig"]
        TASK_CONFIG["TaskConfig"]
        MODEL_CONFIG["ModelConfig"]
        EXP_CONFIG["ExperimentConfig"]
    end
    
    CLI --> ALG
    CLI --> TASK
    CLI --> EXP
    CLI --> MODEL
    CLI --> SEED
    
    ALG --> HYDRA
    TASK --> HYDRA
    EXP --> HYDRA
    MODEL --> HYDRA
    SEED --> HYDRA
    
    HYDRA --> COMPOSE
    COMPOSE --> OVERRIDE
    
    OVERRIDE --> EXP_CLASS
    OVERRIDE --> ALG_CONFIG
    OVERRIDE --> TASK_CONFIG
    OVERRIDE --> MODEL_CONFIG
    OVERRIDE --> EXP_CONFIG
```

Sources: [benchmarl/run.py:1-1](), [README.md:144-149](), [README.md:152-156]()

## Python API - Single Experiments

The `Experiment` class provides programmatic access to training experiments. Load configurations from YAML files and create experiments directly in Python:

```python
from benchmarl.algorithms import MappoConfig
from benchmarl.environments import VmasTask
from benchmarl.experiment import Experiment, ExperimentConfig
from benchmarl.models.mlp import MlpConfig

# Load configurations from YAML files
experiment_config = ExperimentConfig.get_from_yaml()
task = VmasTask.BALANCE.get_from_yaml()
algorithm_config = MappoConfig.get_from_yaml()
model_config = MlpConfig.get_from_yaml()
critic_model_config = MlpConfig.get_from_yaml()

# Create and run experiment
experiment = Experiment(
    task=task,
    algorithm_config=algorithm_config,
    model_config=model_config,
    critic_model_config=critic_model_config,
    seed=0,
    config=experiment_config,
)
experiment.run()
```

### Experiment Class Architecture

```mermaid
graph TB
    subgraph "Experiment Initialization"
        EXP_INIT["Experiment.__init__()"]
        TASK_INPUT["task: Task"]
        ALG_INPUT["algorithm_config: AlgorithmConfig"] 
        MODEL_INPUT["model_config: ModelConfig"]
        CRITIC_INPUT["critic_model_config: ModelConfig"]
        SEED_INPUT["seed: int"]
        CONFIG_INPUT["config: ExperimentConfig"]
    end
    
    subgraph "Configuration Loading"
        YAML_LOAD["ComponentConfig.get_from_yaml()"]
        VMAS_TASK["VmasTask.BALANCE"]
        MAPPO_CONFIG["MappoConfig"]
        MLP_CONFIG["MlpConfig"]
        EXP_CONFIG["ExperimentConfig"]
    end
    
    subgraph "Runtime Components"
        ENV_SETUP["Environment Setup"]
        ALG_SETUP["Algorithm Setup"]
        MODEL_SETUP["Model Setup"]
        LOGGER_SETUP["Logger Setup"]
        COLLECTOR_SETUP["Collector Setup"]
    end
    
    YAML_LOAD --> VMAS_TASK
    YAML_LOAD --> MAPPO_CONFIG
    YAML_LOAD --> MLP_CONFIG
    YAML_LOAD --> EXP_CONFIG
    
    VMAS_TASK --> TASK_INPUT
    MAPPO_CONFIG --> ALG_INPUT
    MLP_CONFIG --> MODEL_INPUT
    MLP_CONFIG --> CRITIC_INPUT
    EXP_CONFIG --> CONFIG_INPUT
    
    TASK_INPUT --> EXP_INIT
    ALG_INPUT --> EXP_INIT
    MODEL_INPUT --> EXP_INIT
    CRITIC_INPUT --> EXP_INIT
    SEED_INPUT --> EXP_INIT
    CONFIG_INPUT --> EXP_INIT
    
    EXP_INIT --> ENV_SETUP
    EXP_INIT --> ALG_SETUP
    EXP_INIT --> MODEL_SETUP
    EXP_INIT --> LOGGER_SETUP
    EXP_INIT --> COLLECTOR_SETUP
```

Sources: [README.md:165-176](), [notebooks/run.ipynb:149-182]()

## Python API - Benchmarks

The `Benchmark` class manages multiple experiments with different configurations. This enables systematic comparison across algorithms, tasks, and seeds:

```python
from benchmarl.algorithms import MappoConfig, QmixConfig, MasacConfig
from benchmarl.benchmark import Benchmark
from benchmarl.environments import VmasTask
from benchmarl.experiment import ExperimentConfig
from benchmarl.models.mlp import MlpConfig

# Load configurations
experiment_config = ExperimentConfig.get_from_yaml()
model_config = MlpConfig.get_from_yaml()
critic_model_config = MlpConfig.get_from_yaml()

benchmark = Benchmark(
    algorithm_configs=[
        MappoConfig.get_from_yaml(),
        QmixConfig.get_from_yaml(), 
        MasacConfig.get_from_yaml(),
    ],
    tasks=[
        VmasTask.BALANCE.get_from_yaml(),
        VmasTask.SAMPLING.get_from_yaml(),
    ],
    seeds={0, 1},
    experiment_config=experiment_config,
    model_config=model_config,
    critic_model_config=critic_model_config,
)
benchmark.run_sequential()
```

### Benchmark Execution Flow

```mermaid
graph TD
    subgraph "Benchmark Configuration"
        BENCH_INIT["Benchmark.__init__()"]
        ALG_CONFIGS["algorithm_configs: List[AlgorithmConfig]"]
        TASKS["tasks: List[Task]"]
        SEEDS["seeds: Set[int]"]
        SHARED_CONFIG["experiment_config: ExperimentConfig"]
    end
    
    subgraph "Experiment Generation"
        CARTESIAN["Cartesian Product"]
        ALG1["MappoConfig"]
        ALG2["QmixConfig"] 
        ALG3["MasacConfig"]
        TASK1["VmasTask.BALANCE"]
        TASK2["VmasTask.SAMPLING"]
        SEED1["seed=0"]
        SEED2["seed=1"]
    end
    
    subgraph "Execution Methods"
        RUN_SEQ["benchmark.run_sequential()"]
        RUN_PAR["benchmark.run_parallel()"]
        EXP_CREATION["Individual Experiment Creation"]
        EXP_EXECUTION["experiment.run()"]
    end
    
    BENCH_INIT --> ALG_CONFIGS
    BENCH_INIT --> TASKS
    BENCH_INIT --> SEEDS
    BENCH_INIT --> SHARED_CONFIG
    
    ALG_CONFIGS --> CARTESIAN
    TASKS --> CARTESIAN
    SEEDS --> CARTESIAN
    
    CARTESIAN --> ALG1
    CARTESIAN --> ALG2
    CARTESIAN --> ALG3
    CARTESIAN --> TASK1
    CARTESIAN --> TASK2
    CARTESIAN --> SEED1
    CARTESIAN --> SEED2
    
    CARTESIAN --> RUN_SEQ
    CARTESIAN --> RUN_PAR
    RUN_SEQ --> EXP_CREATION
    RUN_PAR --> EXP_CREATION
    EXP_CREATION --> EXP_EXECUTION
```

Sources: [README.md:181-199](), [notebooks/run.ipynb:194-231]()

## Basic Configuration Override

BenchMARL uses Hydra for configuration management. Override parameters directly from command line or programmatically:

### Command Line Overrides

```bash
# Override experiment parameters
python benchmarl/run.py algorithm=mappo task=vmas/balance experiment.lr=0.03 experiment.max_n_frames=50000

# Override algorithm parameters  
python benchmarl/run.py algorithm=masac task=vmas/balance algorithm.num_qvalue_nets=3 algorithm.target_entropy=auto

# Override task parameters (not recommended for benchmarking)
python benchmarl/run.py algorithm=mappo task=vmas/balance task.n_agents=4

# Override model parameters
python benchmarl/run.py algorithm=mappo task=vmas/balance model=layers/mlp "model.num_cells=[64,64]"
```

### Programmatic Overrides

```python
# Modify configurations before creating experiment
experiment_config = ExperimentConfig.get_from_yaml()
experiment_config.lr = 0.03
experiment_config.max_n_frames = 50000
experiment_config.loggers = ["wandb"]

algorithm_config = MappoConfig.get_from_yaml()
algorithm_config.clip_epsilon = 0.1
algorithm_config.entropy_coef = 0.01
```

### Configuration Component Mapping

```mermaid
graph LR
    subgraph "Configuration Files"
        EXP_YAML["benchmarl/conf/experiment/base_experiment.yaml"]
        ALG_YAML["benchmarl/conf/algorithm/mappo.yaml"]
        TASK_YAML["benchmarl/conf/task/vmas/balance.yaml"]
        MODEL_YAML["benchmarl/conf/model/layers/mlp.yaml"]
    end
    
    subgraph "Python Classes"
        EXP_CLASS["ExperimentConfig"]
        ALG_CLASS["MappoConfig"]
        TASK_CLASS["VmasTask.BALANCE"]
        MODEL_CLASS["MlpConfig"]
    end
    
    subgraph "CLI Overrides"
        EXP_OVERRIDE["experiment.lr=0.03"]
        ALG_OVERRIDE["algorithm.clip_epsilon=0.1"]
        TASK_OVERRIDE["task.n_agents=4"]
        MODEL_OVERRIDE["model.num_cells=[64,64]"]
    end
    
    EXP_YAML --> EXP_CLASS
    ALG_YAML --> ALG_CLASS  
    TASK_YAML --> TASK_CLASS
    MODEL_YAML --> MODEL_CLASS
    
    EXP_OVERRIDE --> EXP_CLASS
    ALG_OVERRIDE --> ALG_CLASS
    TASK_OVERRIDE --> TASK_CLASS
    MODEL_OVERRIDE --> MODEL_CLASS
```

Sources: [README.md:356-366](), [README.md:374-377](), [README.md:394-396](), [README.md:414-416]()

## Key Classes and Methods Summary

| Component | Class | Key Methods | Configuration |
|-----------|--------|-------------|---------------|
| Single Experiment | `Experiment` | `__init__()`, `run()` | `ExperimentConfig` |
| Multi-Experiment | `Benchmark` | `run_sequential()`, `run_parallel()` | `ExperimentConfig` |
| Algorithms | `MappoConfig`, `QmixConfig`, etc. | `get_from_yaml()` | `benchmarl/conf/algorithm/` |
| Tasks | `VmasTask`, `Smacv2Task`, etc. | `get_from_yaml()` | `benchmarl/conf/task/` |
| Models | `MlpConfig`, `GnnConfig`, etc. | `get_from_yaml()` | `benchmarl/conf/model/layers/` |

The next sections cover detailed configuration management ([Configuration Management](#3.2)), individual component architectures ([Component Architecture](#3.3)), and specific algorithm implementations ([Algorithms](#4)).

Sources: [benchmarl/experiment/experiment.py:1-1](), [benchmarl/benchmark.py:1-1](), [benchmarl/algorithms/__init__.py:1-1](), [benchmarl/environments/__init__.py:1-1](), [benchmarl/models/__init__.py:1-1]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [benchmarl/algorithms/common.py](benchmarl/algorithms/common.py)
- [benchmarl/conf/experiment/base_experiment.yaml](benchmarl/conf/experiment/base_experiment.yaml)
- [benchmarl/experiment/experiment.py](benchmarl/experiment/experiment.py)
- [benchmarl/experiment/logger.py](benchmarl/experiment/logger.py)
- [benchmarl/models/__init__.py](benchmarl/models/__init__.py)
- [docs/source/concepts/components.rst](docs/source/concepts/components.rst)
- [docs/source/usage/notebooks.rst](docs/source/usage/notebooks.rst)

</details>



This page explains the fundamental abstractions and design patterns that form the foundation of BenchMARL. These concepts provide the building blocks for creating reproducible multi-agent reinforcement learning experiments. For detailed information about specific components, see [Experiment System](#3.1), [Configuration Management](#3.2), and [Component Architecture](#3.3).

## Core Abstractions

BenchMARL is built around four primary abstractions that work together to enable modular, configurable experiments:

### Experiment Class

The `Experiment` class serves as the central orchestrator for all training runs. It coordinates the interaction between algorithms, environments, models, and logging systems throughout the experiment lifecycle.

```mermaid
graph TD
    EXP["Experiment<br/>(experiment.py:317)"] --> CONFIG["ExperimentConfig<br/>(experiment.py:55)"]
    EXP --> ALG["Algorithm<br/>(algorithms/common.py:36)"]
    EXP --> TASK["TaskClass<br/>(environments/common.py)"]
    EXP --> MODEL["ModelConfig<br/>(models/common.py)"]
    EXP --> LOGGER["Logger<br/>(logger.py:29)"]
    
    CONFIG --> VALIDATE["validate()<br/>(experiment.py:280)"]
    CONFIG --> METHODS["train_batch_size()<br/>n_optimizer_steps()<br/>collected_frames_per_batch()"]
    
    EXP --> SETUP["_setup()<br/>(experiment.py:384)"]
    EXP --> RUN["run()<br/>(experiment.py:647)"]
    EXP --> EVAL["evaluate()<br/>(experiment.py:662)"]
```

**Experiment Class Responsibilities**

Sources: [benchmarl/experiment/experiment.py:317-394]()

### ExperimentConfig Dataclass

The `ExperimentConfig` dataclass defines the schema for experiment parameters, supporting both on-policy and off-policy algorithms with automatic validation.

```mermaid
graph LR
    EXPCONFIG["ExperimentConfig"] --> ONPOLICY["On-Policy Parameters<br/>on_policy_collected_frames_per_batch<br/>on_policy_n_envs_per_worker<br/>on_policy_n_minibatch_iters"]
    EXPCONFIG --> OFFPOLICY["Off-Policy Parameters<br/>off_policy_train_batch_size<br/>off_policy_memory_size<br/>off_policy_n_optimizer_steps"]
    EXPCONFIG --> SHARED["Shared Parameters<br/>gamma<br/>lr<br/>max_n_frames<br/>evaluation_interval"]
    EXPCONFIG --> DEVICES["Device Configuration<br/>sampling_device<br/>train_device<br/>buffer_device"]
```

Sources: [benchmarl/experiment/experiment.py:54-315](), [benchmarl/conf/experiment/base_experiment.yaml:1-131]()

### Algorithm Abstraction

The `Algorithm` base class and `AlgorithmConfig` dataclass provide a unified interface for different MARL algorithms, handling policy creation, loss computation, and replay buffers.

```mermaid
graph TD
    ALGCONFIG["AlgorithmConfig"] --> ASSOCIATED["associated_class()<br/>(common.py:428)"]
    ALGCONFIG --> PROPERTIES["on_policy()<br/>supports_continuous_actions()<br/>supports_discrete_actions()"]
    
    ALG["Algorithm"] --> LOSS["get_loss_and_updater()<br/>(common.py:110)"]
    ALG --> POLICY["get_policy_for_collection()<br/>(common.py:225)"]
    ALG --> BUFFER["get_replay_buffer()<br/>(common.py:144)"]
    ALG --> PARAMS["get_parameters()<br/>(common.py:248)"]
    
    ALGCONFIG --> ALG
```

Sources: [benchmarl/algorithms/common.py:36-481]()

### Task and Model Systems

Tasks represent environment scenarios while Models define neural network architectures. Both follow the same config-to-implementation pattern.

```mermaid
graph LR
    TASKCLASS["TaskClass"] --> ENV["get_env_fun()"]
    TASKCLASS --> SPECS["observation_spec()<br/>action_spec()<br/>state_spec()"]
    
    MODELCONFIG["ModelConfig"] --> MODEL["Model"]
    MODEL --> FORWARD["forward()"]
    MODEL --> SPECS2["input_spec<br/>output_spec"]
```

Sources: [benchmarl/models/common.py](), [benchmarl/environments/common.py]()

## Configuration-Driven Design

BenchMARL uses a configuration-driven architecture where YAML files define component parameters and Python dataclasses provide type validation and schema enforcement.

### Configuration Flow

```mermaid
graph TD
    YAML["YAML Config Files<br/>(benchmarl/conf/)"] --> HYDRA["Hydra Framework<br/>Config Composition"]
    HYDRA --> DATACLASS["Python Dataclasses<br/>Type Validation"]
    DATACLASS --> OBJECTS["Runtime Objects<br/>Experiment/Algorithm/Model"]
    
    subgraph "Config Types"
        YAML --> EXPYAML["experiment/<br/>base_experiment.yaml"]
        YAML --> ALGYAML["algorithm/<br/>mappo.yaml, qmix.yaml"]
        YAML --> TASKYAML["task/<br/>vmas/balance.yaml"]
        YAML --> MODELYAML["model/layers/<br/>mlp.yaml, gnn.yaml"]
    end
```

Sources: [benchmarl/conf/](), [benchmarl/experiment/experiment.py:256-278](), [benchmarl/algorithms/common.py:394-425]()

### Schema Validation Pattern

All configuration classes follow a consistent pattern:

1. **YAML Definition**: Parameters defined in YAML files with defaults
2. **Dataclass Schema**: Python dataclass with type annotations and validation  
3. **Factory Methods**: `get_from_yaml()` methods load and validate configs
4. **Runtime Objects**: Configs instantiate their associated classes

```mermaid
graph LR
    PATTERN["Configuration Pattern"] --> YAML2["YAML File<br/>defaults + overrides"]
    PATTERN --> DATACLASS2["@dataclass<br/>Type annotations<br/>MISSING fields"]
    PATTERN --> FACTORY["get_from_yaml()<br/>_read_yaml_config()"]
    PATTERN --> VALIDATE["validate()<br/>associated_class()"]
```

Sources: [benchmarl/experiment/experiment.py:54-63](), [benchmarl/algorithms/common.py:367-425]()

## Component Lifecycle

The experiment lifecycle demonstrates how core concepts interact during training:

### Initialization Phase

```mermaid
graph TD
    START["Experiment.__init__"] --> LOADCONFIG["Load Configurations<br/>ExperimentConfig<br/>AlgorithmConfig<br/>ModelConfig"]
    LOADCONFIG --> SETUP["_setup()<br/>(experiment.py:384)"]
    SETUP --> VALIDATE["config.validate()<br/>(experiment.py:385)"]
    VALIDATE --> SEED["seed_everything()<br/>(experiment.py:386)"]
    SEED --> TASK["_setup_task()<br/>(experiment.py:445)"]
    TASK --> ALG["_setup_algorithm()<br/>(experiment.py:503)"]
    ALG --> COLLECTOR["_setup_collector()<br/>(experiment.py:534)"]
    COLLECTOR --> LOG["_setup_logger()<br/>(experiment.py:613)"]
```

Sources: [benchmarl/experiment/experiment.py:335-394]()

### Training Loop Integration

```mermaid
graph TD
    COLLECT["Data Collection<br/>SyncDataCollector"] --> PROCESS["Algorithm.process_batch()<br/>(common.py:338)"]
    PROCESS --> BUFFER["ReplayBuffer.extend()"]
    BUFFER --> SAMPLE["ReplayBuffer.sample()"]
    SAMPLE --> LOSS["Loss.forward()"]
    LOSS --> OPTIM["Optimizer.step()"]
    OPTIM --> UPDATE["TargetNetUpdater.step()"]
    UPDATE --> LOG2["Logger.log_training()"]
```

Sources: [benchmarl/experiment/experiment.py:672-805](), [benchmarl/algorithms/common.py:144-198]()

## Registry and Factory Pattern

BenchMARL uses registries to map configuration names to implementation classes, enabling dynamic component instantiation:

```mermaid
graph LR
    REGISTRY["Component Registries"] --> ALGMAP["algorithm_config_registry<br/>mappo -> MappoConfig"]
    REGISTRY --> MODELMAP["model_config_registry<br/>mlp -> MlpConfig"]
    REGISTRY --> TASKMAP["task_registry<br/>VmasTask.BALANCE"]
    
    FACTORY["Factory Pattern"] --> GETFROM["get_from_yaml()"]
    GETFROM --> ASSOCIATED["associated_class()"]
    ASSOCIATED --> INSTANCE["Class Instantiation"]
```

Sources: [benchmarl/models/__init__.py:36-43](), [benchmarl/algorithms/common.py:379-393]()

This design enables BenchMARL's core principle of configuration-driven experimentation, where users can compose experiments declaratively through YAML files while maintaining type safety and modularity through the Python dataclass schema system.

---

# Page: Experiment System

# Experiment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarl/algorithms/common.py](benchmarl/algorithms/common.py)
- [benchmarl/conf/experiment/base_experiment.yaml](benchmarl/conf/experiment/base_experiment.yaml)
- [benchmarl/experiment/experiment.py](benchmarl/experiment/experiment.py)
- [benchmarl/experiment/logger.py](benchmarl/experiment/logger.py)
- [benchmarl/utils.py](benchmarl/utils.py)
- [docs/source/concepts/features.rst](docs/source/concepts/features.rst)

</details>



## Purpose and Scope

The Experiment System is the central orchestration layer in BenchMARL that coordinates all components of a multi-agent reinforcement learning experiment. It manages the complete lifecycle from initialization through training to evaluation, handling configuration, data collection, training loops, logging, and persistence. 

For information about the broader component architecture that the experiment system orchestrates, see [Component Architecture](#3.3). For details about the configuration management system that experiments use, see [Configuration Management](#3.2).

## Core Components

The experiment system consists of two primary classes that work together to define and execute MARL experiments:

### Experiment Class

The `Experiment` class serves as the main orchestrator and entry point for running experiments. It inherits from `CallbackNotifier` to support experiment lifecycle callbacks.

**Key responsibilities:**
- Coordinate all experiment components (algorithms, environments, models, loggers)
- Manage the training and evaluation loops
- Handle device management and data movement
- Provide checkpointing and restoration capabilities
- Support callback notifications for monitoring and extension

**Core attributes:**
- `config: ExperimentConfig` - experiment configuration parameters
- `task: TaskClass` - the multi-agent environment task
- `algorithm_config: AlgorithmConfig` - algorithm configuration
- `model_config: ModelConfig` - policy model configuration  
- `critic_model_config: ModelConfig` - critic model configuration (optional)
- `seed: int` - random seed for reproducibility

Sources: [benchmarl/experiment/experiment.py:317-378]()

### ExperimentConfig Dataclass

The `ExperimentConfig` class acts as a schema for loading and validating experiment configurations from YAML files. It contains algorithm-agnostic parameters that control training behavior, evaluation, logging, and system settings.

**Key parameter categories:**
- **Device Management**: `sampling_device`, `train_device`, `buffer_device`
- **Training Parameters**: `gamma`, `lr`, `adam_eps`, gradient clipping settings
- **On/Off-Policy Settings**: batch sizes, training frequencies, buffer configurations
- **Evaluation**: intervals, episode counts, deterministic action settings
- **Logging**: logger types, project naming, output formatting
- **Persistence**: checkpointing intervals, save folders, restoration settings

Sources: [benchmarl/experiment/experiment.py:54-315](), [benchmarl/conf/experiment/base_experiment.yaml:1-131]()

## Experiment Architecture

```mermaid
graph TD
    subgraph "Experiment Core"
        EXP["Experiment"] 
        CONFIG["ExperimentConfig"]
        EXP --> CONFIG
    end
    
    subgraph "Component Configuration"
        TASK_CONFIG["TaskClass"]
        ALG_CONFIG["AlgorithmConfig"] 
        MODEL_CONFIG["ModelConfig"]
        CRITIC_CONFIG["ModelConfig (Critic)"]
    end
    
    subgraph "Runtime Components"
        ALGORITHM["Algorithm Instance"]
        POLICY["Policy Networks"]
        COLLECTOR["SyncDataCollector"]
        ENV_FUNC["Environment Factory"]
        TEST_ENV["Test Environment"]
    end
    
    subgraph "Training Infrastructure"
        REPLAY_BUFFERS["Replay Buffers"]
        LOSSES["Loss Modules"]
        OPTIMIZERS["Optimizers"]
        TARGET_UPDATERS["Target Updaters"]
    end
    
    subgraph "Support Systems"
        LOGGER["Logger"]
        CALLBACKS["Callback System"]
    end
    
    EXP --> TASK_CONFIG
    EXP --> ALG_CONFIG
    EXP --> MODEL_CONFIG
    EXP --> CRITIC_CONFIG
    
    EXP --> ALGORITHM
    EXP --> POLICY
    EXP --> COLLECTOR
    EXP --> ENV_FUNC
    EXP --> TEST_ENV
    
    EXP --> REPLAY_BUFFERS
    EXP --> LOSSES
    EXP --> OPTIMIZERS
    EXP --> TARGET_UPDATERS
    
    EXP --> LOGGER
    EXP --> CALLBACKS
    
    ALGORITHM --> POLICY
    ALGORITHM --> REPLAY_BUFFERS
    ALGORITHM --> LOSSES
    ALGORITHM --> TARGET_UPDATERS
```

Sources: [benchmarl/experiment/experiment.py:335-612]()

## Experiment Lifecycle

The experiment follows a well-defined lifecycle with distinct phases for setup, training, evaluation, and cleanup:

### Lifecycle Flow

```mermaid
graph TD
    INIT["__init__()"] --> SETUP["_setup()"]
    
    subgraph "Setup Phase"
        SETUP --> VALIDATE["config.validate()"]
        VALIDATE --> SEED["seed_everything()"]
        SEED --> CHECKS["_perform_checks()"]
        CHECKS --> ACTION_TYPE["_set_action_type()"]
        ACTION_TYPE --> SETUP_NAME["_setup_name()"]
        SETUP_NAME --> SETUP_TASK["_setup_task()"]
        SETUP_TASK --> SETUP_ALG["_setup_algorithm()"]
        SETUP_ALG --> SETUP_COLLECTOR["_setup_collector()"]
        SETUP_COLLECTOR --> SETUP_LOGGER["_setup_logger()"]
        SETUP_LOGGER --> ON_SETUP["_on_setup()"]
    end
    
    ON_SETUP --> RUN["run()"]
    
    subgraph "Training Loop"
        RUN --> COLLECTION_LOOP["_collection_loop()"]
        COLLECTION_LOOP --> COLLECT_BATCH["Collect Batch"]
        COLLECT_BATCH --> TRAIN_GROUPS["Train Each Group"]
        TRAIN_GROUPS --> EVAL_CHECK{"Evaluation Time?"}
        EVAL_CHECK -->|"Yes"| EVALUATION["_evaluation_loop()"]
        EVAL_CHECK -->|"No"| CHECKPOINT_CHECK{"Checkpoint Time?"}
        EVALUATION --> CHECKPOINT_CHECK
        CHECKPOINT_CHECK -->|"Yes"| SAVE["_save_experiment()"]
        CHECKPOINT_CHECK -->|"No"| ITER_CHECK{"Max Iterations?"}
        SAVE --> ITER_CHECK
        ITER_CHECK -->|"No"| COLLECT_BATCH
        ITER_CHECK -->|"Yes"| CLOSE["close()"]
    end
```

Sources: [benchmarl/experiment/experiment.py:384-394](), [benchmarl/experiment/experiment.py:672-805]()

### Setup Phase Details

The setup phase initializes all experiment components in a specific order:

| Setup Step | Method | Purpose |
|------------|--------|---------|
| **Validation** | `config.validate()` | Ensures configuration parameters are compatible |
| **Seeding** | `seed_everything()` | Sets random seeds for reproducibility |
| **Compatibility Checks** | `_perform_checks()` | Validates algorithm/model/environment compatibility |
| **Action Type Selection** | `_set_action_type()` | Determines continuous vs discrete actions |
| **Naming** | `_setup_name()` | Generates experiment names and folder structure |
| **Task Setup** | `_setup_task()` | Initializes environments and specifications |
| **Algorithm Setup** | `_setup_algorithm()` | Creates algorithm, policies, losses, optimizers |
| **Collector Setup** | `_setup_collector()` | Configures data collection mechanism |
| **Logger Setup** | `_setup_logger()` | Initializes logging infrastructure |

Sources: [benchmarl/experiment/experiment.py:384-394](), [benchmarl/experiment/experiment.py:396-645]()

## Configuration System Integration

The experiment system integrates deeply with BenchMARL's Hydra-based configuration system:

### Configuration Loading Pattern

```mermaid
graph LR
    YAML["YAML Config Files"] --> HYDRA["Hydra Composition"]
    HYDRA --> EXP_CONFIG["ExperimentConfig"]
    HYDRA --> ALG_CONFIG["AlgorithmConfig"]
    HYDRA --> TASK_CONFIG["TaskConfig"]
    HYDRA --> MODEL_CONFIG["ModelConfig"]
    
    EXP_CONFIG --> EXP["Experiment.__init__()"]
    ALG_CONFIG --> EXP
    TASK_CONFIG --> EXP
    MODEL_CONFIG --> EXP
    
    subgraph "Runtime Validation"
        EXP --> VALIDATE["config.validate()"]
        VALIDATE --> COMPATIBILITY["Compatibility Checks"]
    end
```

### Configuration Categories

The `ExperimentConfig` provides methods to calculate derived parameters based on algorithm type:

| Configuration Method | Purpose | On-Policy Value | Off-Policy Value |
|---------------------|---------|-----------------|------------------|
| `train_batch_size()` | Training batch size | `collected_frames_per_batch` | `off_policy_train_batch_size` |
| `train_minibatch_size()` | Minibatch size for training | `on_policy_minibatch_size` | Same as batch size |
| `n_optimizer_steps()` | Optimizer steps per iteration | `on_policy_n_minibatch_iters` | `off_policy_n_optimizer_steps` |
| `replay_buffer_memory_size()` | Buffer memory size | `collected_frames_per_batch` | `off_policy_memory_size` |

Sources: [benchmarl/experiment/experiment.py:124-254]()

## Device Management

The experiment system supports flexible device allocation for different components:

### Device Configuration

```mermaid
graph TD
    subgraph "Device Types"
        SAMPLING["sampling_device"] 
        TRAINING["train_device"]
        BUFFER["buffer_device"]
        DISK["disk (for buffers)"]
    end
    
    subgraph "Component Mapping"
        COLLECTOR["Data Collector"] --> SAMPLING
        POLICY["Policy Networks"] --> TRAINING
        LOSSES["Loss Computation"] --> TRAINING
        REPLAY_BUF["Replay Buffers"] --> BUFFER
        REPLAY_BUF --> DISK
    end
    
    subgraph "Data Movement"
        SAMPLING --> TRAINING
        TRAINING --> BUFFER
        BUFFER --> TRAINING
    end
```

**Device allocation strategy:**
- `sampling_device`: Where environment simulation and data collection occurs
- `train_device`: Where policy networks and loss computation run  
- `buffer_device`: Where replay buffers store data (can be "disk" for off-policy)

Sources: [benchmarl/experiment/experiment.py:64-66](), [benchmarl/conf/experiment/base_experiment.yaml:5-11]()

## Training Loop Architecture

The training loop follows a structured pattern that handles both on-policy and off-policy algorithms:

### Training Loop Components

```mermaid
graph TD
    subgraph "Collection Phase"
        COLLECT["Data Collection"]
        COLLECT --> SYNC_COLLECTOR["SyncDataCollector"]
        COLLECT --> ROLLOUT_ENV["Rollout Environment"]
    end
    
    subgraph "Processing Phase"  
        PROCESS["Batch Processing"]
        PROCESS --> EXCLUDE_KEYS["Exclude Other Groups"]
        PROCESS --> ALG_PROCESS["Algorithm.process_batch()"]
        PROCESS --> RESHAPE["Reshape for Training"]
    end
    
    subgraph "Training Phase"
        TRAIN["Training Loop"]
        TRAIN --> BUFFER_EXTEND["Extend Replay Buffer"]
        TRAIN --> OPTIMIZER_LOOP["_optimizer_loop()"]
        OPTIMIZER_LOOP --> SAMPLE["Sample from Buffer"]
        SAMPLE --> LOSS_COMPUTE["Compute Losses"]
        LOSS_COMPUTE --> BACKWARD["Backward Pass"]
        BACKWARD --> OPTIMIZER_STEP["Optimizer Step"]
        OPTIMIZER_STEP --> TARGET_UPDATE["Target Network Update"]
    end
    
    COLLECT --> PROCESS
    PROCESS --> TRAIN
```

### Per-Group Training

The experiment trains each agent group independently:

```mermaid
graph LR
    GROUPS["Agent Groups"] --> GROUP_A["Group A"]
    GROUPS --> GROUP_B["Group B"]
    GROUPS --> GROUP_N["Group N"]
    
    GROUP_A --> BUFFER_A["Replay Buffer A"]
    GROUP_A --> LOSS_A["Loss Module A"] 
    GROUP_A --> OPT_A["Optimizer A"]
    
    GROUP_B --> BUFFER_B["Replay Buffer B"]
    GROUP_B --> LOSS_B["Loss Module B"]
    GROUP_B --> OPT_B["Optimizer B"]
    
    GROUP_N --> BUFFER_N["Replay Buffer N"]
    GROUP_N --> LOSS_N["Loss Module N"]
    GROUP_N --> OPT_N["Optimizer N"]
```

Sources: [benchmarl/experiment/experiment.py:725-764](), [benchmarl/experiment/experiment.py:828-857]()

## Evaluation System

The experiment includes a comprehensive evaluation system that runs periodically during training:

### Evaluation Flow

```mermaid
graph TD
    EVAL_CHECK{"evaluation_interval reached?"} --> EVAL_LOOP["_evaluation_loop()"]
    EVAL_LOOP --> SEED_CHECK{"evaluation_static?"}
    SEED_CHECK -->|"Yes"| SET_SEED["Set Static Seed"]
    SEED_CHECK -->|"No"| EXPLORATION["Set Exploration Type"]
    SET_SEED --> EXPLORATION
    
    EXPLORATION --> RENDER_CHECK{"render enabled?"}
    RENDER_CHECK -->|"Yes"| VIDEO_CAPTURE["Video Frame Capture"]
    RENDER_CHECK -->|"No"| ROLLOUT["Run Evaluation Rollouts"]
    VIDEO_CAPTURE --> ROLLOUT
    
    ROLLOUT --> LOG_EVAL["Log Evaluation Results"]
    LOG_EVAL --> CALLBACK["_on_evaluation_end()"]
```

**Evaluation configuration:**
- `evaluation_interval`: Frequency of evaluation in collected frames
- `evaluation_episodes`: Number of episodes to run per evaluation
- `evaluation_deterministic_actions`: Whether to use deterministic policies
- `evaluation_static`: Whether to use fixed seeds for consistent environments
- `render`: Whether to capture video recordings

Sources: [benchmarl/experiment/experiment.py:883-944](), [benchmarl/conf/experiment/base_experiment.yaml:89-100]()

## Persistence and Checkpointing

The experiment system provides robust checkpointing and restoration capabilities:

### State Management

```mermaid
graph TD
    subgraph "Experiment State"
        STATE["Experiment State"]
        STATE --> TOTAL_TIME["total_time"]
        STATE --> TOTAL_FRAMES["total_frames"] 
        STATE --> N_ITERS["n_iters_performed"]
        STATE --> MEAN_RETURN["mean_return"]
    end
    
    subgraph "Component States"
        LOSS_STATES["Loss Module States"]
        BUFFER_STATES["Replay Buffer States"]
        COLLECTOR_STATE["Collector State"]
    end
    
    subgraph "Persistence Methods"
        SAVE["_save_experiment()"]
        LOAD["_load_experiment()"]
        STATE_DICT["state_dict()"]
        LOAD_STATE_DICT["load_state_dict()"]
    end
    
    STATE --> STATE_DICT
    LOSS_STATES --> STATE_DICT
    BUFFER_STATES --> STATE_DICT
    COLLECTOR_STATE --> STATE_DICT
    
    STATE_DICT --> SAVE
    LOAD --> LOAD_STATE_DICT
```

**Checkpoint management:**
- `checkpoint_interval`: Frequency of checkpoint saving in frames
- `checkpoint_at_end`: Whether to save final checkpoint
- `keep_checkpoints_num`: Maximum number of checkpoints to retain
- `restore_file`: Path to checkpoint file for restoration

Sources: [benchmarl/experiment/experiment.py:947-1008](), [benchmarl/experiment/experiment.py:1010-1071]()

## Logging and Monitoring Integration

The experiment integrates with BenchMARL's comprehensive logging system:

### Logger Integration

The experiment uses the `Logger` class to handle multi-backend logging with support for collection metrics, training metrics, and evaluation results.

**Logged metrics categories:**
- **Collection**: Episode rewards, info metrics, task-specific metrics
- **Training**: Loss values, gradient norms, optimizer statistics  
- **Evaluation**: Episode returns, episode lengths, video recordings
- **Timers**: Collection time, training time, evaluation time

**Supported backends**: CSV, Wandb, TensorBoard, MLflow

Sources: [benchmarl/experiment/experiment.py:613-645](), [benchmarl/experiment/logger.py:29-284]()

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarl/__init__.py](benchmarl/__init__.py)
- [benchmarl/environments/vmas/common.py](benchmarl/environments/vmas/common.py)
- [benchmarl/hydra_config.py](benchmarl/hydra_config.py)
- [examples/extending/task/README.md](examples/extending/task/README.md)
- [examples/extending/task/environments/customenv/common.py](examples/extending/task/environments/customenv/common.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



BenchMARL's configuration system provides a declarative approach to managing experiment parameters through YAML files and Hydra integration. This system enables composable configuration of algorithms, environments, models, and experiment settings through a structured hierarchy of configuration files and automatic type validation.

For information about experiment lifecycle and orchestration, see [Experiment System](#3.1). For details about specific configuration schemas for algorithms, environments, and models, see their respective sections in [Algorithms](#4), [Environments](#5), and [Models](#6).

## Configuration Architecture Overview

BenchMARL uses Facebook's Hydra framework to manage configuration composition and validation. The system automatically registers configuration schemas for all components and enables flexible composition through YAML files.

```mermaid
graph TB
    subgraph "Configuration Sources"
        CLI["Command Line Arguments"]
        YAML["YAML Config Files"]
        CODE["Python Dataclasses"]
    end
    
    subgraph "Hydra Framework"
        CS["ConfigStore.instance()"]
        COMPOSE["hydra.compose()"]
        OVERRIDE["Override System"]
    end
    
    subgraph "Schema Registry"
        EXP_SCHEMA["ExperimentConfig"]
        ALGO_SCHEMA["algorithm_config_registry"]
        TASK_SCHEMA["_task_class_registry"]
        MODEL_SCHEMA["model_config_registry"]
    end
    
    subgraph "Configuration Loading"
        LOAD_EXP["load_experiment_config_from_hydra()"]
        LOAD_ALGO["load_algorithm_config_from_hydra()"]
        LOAD_TASK["load_task_config_from_hydra()"]
        LOAD_MODEL["load_model_config_from_hydra()"]
    end
    
    subgraph "Final Objects"
        EXP_OBJ["Experiment Object"]
        ALGO_OBJ["AlgorithmConfig"]
        TASK_OBJ["TaskClass"]
        MODEL_OBJ["ModelConfig"]
    end
    
    CLI --> COMPOSE
    YAML --> COMPOSE
    CODE --> CS
    
    EXP_SCHEMA --> CS
    ALGO_SCHEMA --> CS
    TASK_SCHEMA --> CS
    MODEL_SCHEMA --> CS
    
    CS --> COMPOSE
    COMPOSE --> LOAD_EXP
    COMPOSE --> LOAD_ALGO
    COMPOSE --> LOAD_TASK
    COMPOSE --> LOAD_MODEL
    
    LOAD_EXP --> EXP_OBJ
    LOAD_ALGO --> ALGO_OBJ
    LOAD_TASK --> TASK_OBJ
    LOAD_MODEL --> MODEL_OBJ
    
    style CS fill:#f9f9f9
    style COMPOSE fill:#f9f9f9
```

**Sources:** [benchmarl/__init__.py:18-40](), [benchmarl/hydra_config.py:33-61]()

## Schema Registration System

BenchMARL automatically registers configuration schemas when Hydra is available. The registration process occurs during module initialization and creates a centralized registry of all available configuration types.

```mermaid
graph LR
    subgraph "Initialization Process"
        INIT["benchmarl.__init__.py"]
        CHECK["_has_hydra check"]
        LOAD["_load_hydra_schemas()"]
    end
    
    subgraph "Registry Sources"
        ALGO_REG["algorithm_config_registry"]
        TASK_REG["_task_class_registry"]
        EXP_CONFIG["ExperimentConfig"]
    end
    
    subgraph "ConfigStore Operations"
        CS["ConfigStore.instance()"]
        STORE_EXP["store experiment_config"]
        STORE_ALGO["store {algo}_config"]
        STORE_TASK["store {task}_config"]
    end
    
    INIT --> CHECK
    CHECK --> LOAD
    
    ALGO_REG --> LOAD
    TASK_REG --> LOAD
    EXP_CONFIG --> LOAD
    
    LOAD --> CS
    CS --> STORE_EXP
    CS --> STORE_ALGO
    CS --> STORE_TASK
```

The registration process creates schema entries for each configuration type:

| Schema Type | Registry Source | Store Name Pattern |
|-------------|----------------|-------------------|
| Experiment | `ExperimentConfig` | `experiment_config` |
| Algorithm | `algorithm_config_registry` | `{algo_name}_config` |
| Task | `_task_class_registry` | `{task_name}_config` |

**Sources:** [benchmarl/__init__.py:22-38]()

## Configuration Loading Functions

The `hydra_config.py` module provides dedicated loading functions for each configuration type. These functions convert Hydra's `DictConfig` objects into strongly-typed Python dataclasses.

```mermaid
graph TB
    subgraph "Main Entry Point"
        MAIN["load_experiment_from_hydra()"]
    end
    
    subgraph "Individual Loaders"
        LOAD_ALGO["load_algorithm_config_from_hydra()"]
        LOAD_EXP["load_experiment_config_from_hydra()"]
        LOAD_TASK["load_task_config_from_hydra()"]
        LOAD_MODEL["load_model_config_from_hydra()"]
        LOAD_CRITIC["load_model_config_from_hydra()"]
    end
    
    subgraph "Configuration Processing"
        OMEGA_CONVERT["OmegaConf.to_object()"]
        TYPE_CHECK["_type_check_task_config()"]
        PARSE_MODEL["parse_model_config()"]
    end
    
    subgraph "Output Objects"
        EXPERIMENT["Experiment"]
        ALGO_CONFIG["AlgorithmConfig"]
        EXP_CONFIG["ExperimentConfig"]
        TASK_CONFIG["TaskClass"]
        MODEL_CONFIG["ModelConfig"]
    end
    
    MAIN --> LOAD_ALGO
    MAIN --> LOAD_EXP
    MAIN --> LOAD_TASK
    MAIN --> LOAD_MODEL
    MAIN --> LOAD_CRITIC
    
    LOAD_ALGO --> OMEGA_CONVERT
    LOAD_EXP --> OMEGA_CONVERT
    LOAD_TASK --> TYPE_CHECK
    LOAD_MODEL --> PARSE_MODEL
    
    OMEGA_CONVERT --> ALGO_CONFIG
    OMEGA_CONVERT --> EXP_CONFIG
    TYPE_CHECK --> TASK_CONFIG
    PARSE_MODEL --> MODEL_CONFIG
    
    ALGO_CONFIG --> EXPERIMENT
    EXP_CONFIG --> EXPERIMENT
    TASK_CONFIG --> EXPERIMENT
    MODEL_CONFIG --> EXPERIMENT
```

**Sources:** [benchmarl/hydra_config.py:33-135]()

## Configuration File Structure

BenchMARL organizes configuration files in a hierarchical structure under the `benchmarl/conf` directory. Each component type has its own subdirectory with YAML files defining specific configurations.

| Directory | Purpose | Example Files |
|-----------|---------|---------------|
| `conf/experiment/` | Experiment settings | Training parameters, evaluation settings |
| `conf/algorithm/` | Algorithm configurations | MAPPO, QMIX, SAC parameters |
| `conf/task/` | Environment configurations | VMAS, PettingZoo, SMACv2 tasks |
| `conf/model/` | Model architectures | MLP, CNN, GNN specifications |

### Task Configuration Example

Task configurations support optional schema validation through Python dataclasses:

```yaml
# conf/task/customenv/task_1.yaml
defaults:
  - customenv_task_1_config  # Optional schema validation

# Task-specific parameters
max_steps: 100
num_agents: 4
```

When schema validation is enabled, BenchMARL creates a corresponding dataclass file:

**Sources:** [examples/extending/task/README.md:27-34](), [examples/extending/task/environments/customenv/common.py:19-29]()

## Configuration Composition and Overrides

Hydra enables flexible configuration composition through the command line and programmatic interfaces. Users can compose configurations by specifying component names and override specific parameters.

```mermaid
graph LR
    subgraph "Composition Sources"
        CLI_CMD["benchmarl/run.py"]
        PYTHON_API["Experiment() constructor"]
        RELOAD["reload_experiment_from_file()"]
    end
    
    subgraph "Hydra Operations"
        INITIALIZE["hydra.initialize()"]
        COMPOSE["hydra.compose()"]
        OVERRIDE["Override Processing"]
    end
    
    subgraph "Composition Result"
        DICT_CONFIG["DictConfig"]
        RESOLVED["Resolved Parameters"]
    end
    
    CLI_CMD --> INITIALIZE
    PYTHON_API --> COMPOSE
    RELOAD --> INITIALIZE
    
    INITIALIZE --> COMPOSE
    COMPOSE --> OVERRIDE
    OVERRIDE --> DICT_CONFIG
    DICT_CONFIG --> RESOLVED
```

### Experiment Reloading

BenchMARL supports reloading experiments from checkpoints with their original configurations. The system searches for Hydra metadata in the `.hydra` folder and reconstructs the configuration:

```mermaid
graph TB
    subgraph "Reload Process"
        RESTORE["restore_file path"]
        FIND["_find_hydra_folder()"]
        SEARCH["Search up to 3 levels"]
    end
    
    subgraph "Hydra Metadata"
        HYDRA_DIR[".hydra folder"]
        CONFIG_YAML["config.yaml"]
        OVERRIDES["overrides.yaml"]
    end
    
    subgraph "Reconstruction"
        LOAD_OVERRIDES["Load override list"]
        COMPOSE_NEW["Compose with overrides"]
        CREATE_EXP["Create new Experiment"]
    end
    
    RESTORE --> FIND
    FIND --> SEARCH
    SEARCH --> HYDRA_DIR
    
    HYDRA_DIR --> CONFIG_YAML
    HYDRA_DIR --> OVERRIDES
    
    OVERRIDES --> LOAD_OVERRIDES
    LOAD_OVERRIDES --> COMPOSE_NEW
    COMPOSE_NEW --> CREATE_EXP
```

**Sources:** [benchmarl/hydra_config.py:137-191]()

## Type Validation and Error Handling

The configuration system provides runtime type checking and validation through dataclass schemas and custom validation functions.

### Schema Validation Flow

```mermaid
graph TB
    subgraph "Validation Pipeline"
        YAML_LOAD["YAML Configuration"]
        DATACLASS_CHECK["is_dataclass() check"]
        TYPE_CHECK["_type_check_task_config()"]
        REGISTRY_LOOKUP["task_config_registry lookup"]
    end
    
    subgraph "Error Handling"
        MISSING_HYDRA["_HydraMissingMetadataError"]
        TYPE_ERROR["Configuration Type Error"]
        FALLBACK["Fallback to direct loading"]
    end
    
    YAML_LOAD --> DATACLASS_CHECK
    DATACLASS_CHECK --> TYPE_CHECK
    TYPE_CHECK --> REGISTRY_LOOKUP
    
    REGISTRY_LOOKUP --> TYPE_ERROR
    TYPE_ERROR --> FALLBACK
    
    MISSING_HYDRA --> FALLBACK
```

The system handles missing Hydra metadata gracefully by falling back to direct experiment loading when `.hydra` folders are not found.

**Sources:** [benchmarl/hydra_config.py:24-31](), [benchmarl/hydra_config.py:158-162]()

---

# Page: Component Architecture

# Component Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [benchmarl/algorithms/common.py](benchmarl/algorithms/common.py)
- [benchmarl/conf/experiment/base_experiment.yaml](benchmarl/conf/experiment/base_experiment.yaml)
- [benchmarl/experiment/experiment.py](benchmarl/experiment/experiment.py)
- [benchmarl/experiment/logger.py](benchmarl/experiment/logger.py)
- [benchmarl/models/__init__.py](benchmarl/models/__init__.py)
- [docs/source/concepts/components.rst](docs/source/concepts/components.rst)
- [docs/source/usage/notebooks.rst](docs/source/usage/notebooks.rst)

</details>



This document provides an overview of how BenchMARL's core components—algorithms, tasks, models, and experiments—work together to form a cohesive multi-agent reinforcement learning training framework. The architecture follows a modular design where each component has clearly defined interfaces and responsibilities.

For detailed information about individual component types, see [Algorithms](#4), [Environments](#5), and [Models](#6). For configuration management specifics, see [Configuration System](#7).

## Core Component Overview

BenchMARL's architecture centers around four primary component types that interact through well-defined interfaces:

### Component Hierarchy

```mermaid
graph TB
    EXP["Experiment<br/>Main orchestrator"] --> ALGO_CONFIG["AlgorithmConfig<br/>Algorithm parameters"]
    EXP --> TASK_CLASS["TaskClass<br/>Environment definition"]
    EXP --> MODEL_CONFIG["ModelConfig<br/>Neural network architecture"]
    EXP --> EXP_CONFIG["ExperimentConfig<br/>Training parameters"]
    
    ALGO_CONFIG --> ALGORITHM["Algorithm<br/>Training implementation"]
    TASK_CLASS --> TASK["Task<br/>Environment instance"]
    MODEL_CONFIG --> MODEL["Model<br/>Neural network instance"]
    
    ALGORITHM --> LOSS["LossModule<br/>Objective function"]
    ALGORITHM --> POLICY["TensorDictModule<br/>Policy networks"]
    ALGORITHM --> BUFFER["ReplayBuffer<br/>Experience storage"]
    
    TASK --> ENV["EnvBase<br/>Environment instance"]
    TASK --> TRANSFORMS["Transform<br/>Data preprocessing"]
    
    MODEL --> NETWORK["torch.nn.Module<br/>Neural network layers"]
```

Sources: [benchmarl/experiment/experiment.py:317-394](), [benchmarl/algorithms/common.py:36-77]()

### Component Responsibilities

| Component | Primary Class | Responsibility | Key Methods |
|-----------|---------------|----------------|-------------|
| **Experiment** | `Experiment` | Orchestrates training loop and component coordination | `run()`, `_setup()`, `_collection_loop()` |
| **Algorithm** | `Algorithm` | Defines training strategy and loss computation | `_get_loss()`, `get_policy_for_collection()` |
| **Task** | `TaskClass` | Provides environment interface and specifications | `get_env_fun()`, `observation_spec()` |
| **Model** | `Model` | Implements neural network architectures | `forward()`, `_get_model()` |

Sources: [benchmarl/experiment/experiment.py:317-333](), [benchmarl/algorithms/common.py:36-48]()

## Component Interaction Architecture

### Experiment-Centric Integration

The `Experiment` class serves as the central coordinator that instantiates and connects all other components:

```mermaid
graph TB
    subgraph "Experiment Setup Phase"
        INIT["Experiment.__init__()"] --> SETUP["_setup()"]
        SETUP --> TASK_SETUP["_setup_task()"]
        SETUP --> ALGO_SETUP["_setup_algorithm()"]
        SETUP --> COLLECTOR_SETUP["_setup_collector()"]
        SETUP --> LOGGER_SETUP["_setup_logger()"]
    end
    
    subgraph "Component Instantiation"
        TASK_SETUP --> ENV_FUNC["task.get_env_fun()"]
        TASK_SETUP --> SPECS["observation_spec<br/>action_spec<br/>state_spec"]
        
        ALGO_SETUP --> ALGORITHM["algorithm_config.get_algorithm()"]
        ALGORITHM --> LOSSES["losses[group]"]
        ALGORITHM --> BUFFERS["replay_buffers[group]"]
        ALGORITHM --> OPTIMIZERS["optimizers[group]"]
        
        COLLECTOR_SETUP --> POLICY["algorithm.get_policy_for_collection()"]
        COLLECTOR_SETUP --> COLLECTOR["SyncDataCollector"]
    end
    
    subgraph "Runtime Coordination"
        LOSSES --> TRAINING["Training Loop"]
        BUFFERS --> TRAINING
        POLICY --> COLLECTION["Data Collection"]
        COLLECTOR --> COLLECTION
        COLLECTION --> TRAINING
    end
```

Sources: [benchmarl/experiment/experiment.py:384-394](), [benchmarl/experiment/experiment.py:445-533]()

### Data Flow Between Components

```mermaid
graph LR
    subgraph "Environment"
        ENV["Environment"] --> OBS["Observations"]
        ENV --> STATE["Global State"]
        ENV --> REWARD["Rewards"]
    end
    
    subgraph "Models"
        OBS --> ACTOR["Actor Model"]
        STATE --> CRITIC["Critic Model"]
        ACTOR --> ACTIONS["Actions"]
    end
    
    subgraph "Algorithm"
        ACTIONS --> LOSS["Loss Computation"]
        REWARD --> LOSS
        LOSS --> GRADIENTS["Gradients"]
        GRADIENTS --> PARAMS["Parameter Updates"]
    end
    
    subgraph "Storage"
        OBS --> BUFFER["Replay Buffer"]
        ACTIONS --> BUFFER
        REWARD --> BUFFER
        BUFFER --> BATCH["Training Batch"]
        BATCH --> LOSS
    end
    
    PARAMS --> ACTOR
    PARAMS --> CRITIC
```

Sources: [benchmarl/experiment/experiment.py:672-805](), [benchmarl/algorithms/common.py:110-142]()

## Multi-Group Component Management

BenchMARL supports multi-agent scenarios where agents are organized into groups, with each group potentially having different policies and training procedures:

### Group-Based Component Organization

```mermaid
graph TB
    subgraph "Group Management"
        GROUP_MAP["group_map<br/>{group: [agent_names]}"] --> GROUPS["Group Iteration"]
    end
    
    subgraph "Per-Group Components"
        GROUPS --> LOSS_GROUP["losses[group]<br/>LossModule per group"]
        GROUPS --> BUFFER_GROUP["replay_buffers[group]<br/>ReplayBuffer per group"]
        GROUPS --> OPT_GROUP["optimizers[group]<br/>Optimizer per group"]
        GROUPS --> POLICY_GROUP["group_policies[group]<br/>Policy per group"]
    end
    
    subgraph "Shared Components"
        SHARED_ALGO["Algorithm Instance<br/>Shared logic"]
        SHARED_ENV["Environment<br/>Shared simulation"]
        SHARED_CONFIG["ExperimentConfig<br/>Shared parameters"]
    end
    
    LOSS_GROUP --> SHARED_ALGO
    BUFFER_GROUP --> SHARED_ALGO
    OPT_GROUP --> SHARED_ALGO
    POLICY_GROUP --> SHARED_ALGO
```

Sources: [benchmarl/experiment/experiment.py:509-532](), [benchmarl/experiment/experiment.py:725-752]()

## Configuration Integration

### Hydra-Based Component Configuration

The configuration system uses Hydra to compose component configurations and instantiate the appropriate classes:

```mermaid
graph TB
    subgraph "Configuration Files"
        ALGO_YAML["algorithm/*.yaml"] --> ALGO_CONFIG["AlgorithmConfig"]
        TASK_YAML["task/*.yaml"] --> TASK_CONFIG["TaskConfig"]
        MODEL_YAML["model/*.yaml"] --> MODEL_CONFIG["ModelConfig"]
        EXP_YAML["experiment/*.yaml"] --> EXP_CONFIG["ExperimentConfig"]
    end
    
    subgraph "Config Processing"
        ALGO_CONFIG --> GET_ALGO["config.get_algorithm()"]
        TASK_CONFIG --> GET_TASK["task.get_task()"]
        MODEL_CONFIG --> GET_MODEL["config.associated_class()"]
        EXP_CONFIG --> EXPERIMENT["Experiment.__init__()"]
    end
    
    subgraph "Component Instantiation"
        GET_ALGO --> ALGO_INSTANCE["Algorithm instance"]
        GET_TASK --> TASK_INSTANCE["TaskClass instance"]
        GET_MODEL --> MODEL_INSTANCE["Model instance"]
        EXPERIMENT --> EXP_INSTANCE["Experiment instance"]
    end
    
    ALGO_INSTANCE --> EXP_INSTANCE
    TASK_INSTANCE --> EXP_INSTANCE
    MODEL_INSTANCE --> EXP_INSTANCE
```

Sources: [benchmarl/algorithms/common.py:394-424](), [benchmarl/experiment/experiment.py:54-315]()

### Component Factory Pattern

Each component type implements a factory pattern where configuration classes create instances:

| Config Class | Factory Method | Creates Instance |
|--------------|----------------|------------------|
| `AlgorithmConfig` | `get_algorithm()` | `Algorithm` |
| `TaskClass` | `get_env_fun()` | Environment function |
| `ModelConfig` | `get_model()` | `torch.nn.Module` |
| `ExperimentConfig` | Direct instantiation | `Experiment` |

Sources: [benchmarl/algorithms/common.py:379-392](), [benchmarl/models/common.py]()

## Component Lifecycle Management

### Experiment Execution Flow

```mermaid
graph TD
    START["Experiment Creation"] --> SETUP["Component Setup"]
    SETUP --> TRAINING["Training Loop"]
    TRAINING --> COLLECT["Data Collection"]
    COLLECT --> PROCESS["Batch Processing"]
    PROCESS --> TRAIN["Algorithm Training"]
    TRAIN --> EVAL{"Evaluation Time?"}
    EVAL -->|Yes| EVALUATE["Run Evaluation"]
    EVAL -->|No| CHECK{"Max Iterations?"}
    EVALUATE --> CHECK
    CHECK -->|No| COLLECT
    CHECK -->|Yes| CLEANUP["Cleanup"]
    CLEANUP --> END["Experiment End"]
    
    subgraph "Component Interactions"
        COLLECT --> POLICY_CALL["policy(observations)"]
        PROCESS --> ALGO_PROCESS["algorithm.process_batch()"]
        TRAIN --> LOSS_COMPUTE["loss(batch)"]
        TRAIN --> OPT_STEP["optimizer.step()"]
        EVALUATE --> POLICY_EVAL["policy evaluation"]
    end
```

Sources: [benchmarl/experiment/experiment.py:647-805](), [benchmarl/experiment/experiment.py:828-857]()

### Resource Management

Components are responsible for managing their own resources and cleanup:

- **Experiment**: Manages collector shutdown and environment cleanup
- **Algorithm**: Handles replay buffer storage cleanup  
- **Environment**: Closes simulation resources
- **Logger**: Finalizes logging and saves artifacts

Sources: [benchmarl/experiment/experiment.py:807-819](), [benchmarl/experiment/logger.py:274-279]()

## Extension Points

The architecture provides clear extension points for adding new components:

### Abstract Interfaces

Each component type defines abstract methods that must be implemented:

```mermaid
graph TB
    subgraph "Algorithm Extension"
        ALGO_BASE["Algorithm (ABC)"] --> IMPL_LOSS["_get_loss()"]
        ALGO_BASE --> IMPL_POLICY["_get_policy_for_loss()"]
        ALGO_BASE --> IMPL_PARAMS["_get_parameters()"]
    end
    
    subgraph "Task Extension"
        TASK_BASE["TaskClass (ABC)"] --> IMPL_ENV["get_env_fun()"]
        TASK_BASE --> IMPL_SPEC["observation_spec()"]
        TASK_BASE --> IMPL_TRANSFORM["get_env_transforms()"]
    end
    
    subgraph "Model Extension"
        MODEL_BASE["Model (ABC)"] --> IMPL_FORWARD["forward()"]
        MODEL_BASE --> IMPL_NET["_get_model()"]
    end
```

Sources: [benchmarl/algorithms/common.py:280-350](), [benchmarl/models/common.py]()

This modular architecture enables users to extend BenchMARL by implementing these abstract interfaces while leveraging the existing infrastructure for configuration, training loops, and component coordination.

---

# Page: Algorithms

# Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [benchmarl/algorithms/ippo.py](benchmarl/algorithms/ippo.py)
- [benchmarl/algorithms/mappo.py](benchmarl/algorithms/mappo.py)
- [benchmarl/models/__init__.py](benchmarl/models/__init__.py)
- [docs/source/concepts/components.rst](docs/source/concepts/components.rst)
- [docs/source/usage/notebooks.rst](docs/source/usage/notebooks.rst)

</details>



This page documents the multi-agent reinforcement learning (MARL) algorithms supported in BenchMARL, their characteristics, implementation patterns, and configuration system. For information about model architectures used by algorithms, see [Models](#6). For environment integration details, see [Environments](#5).

## Algorithm System Overview

BenchMARL provides a unified interface for MARL algorithms through the `Algorithm` base class and configuration system. All algorithms inherit from [benchmarl/algorithms/common.py:Algorithm]() and implement standardized methods for policy creation, loss computation, and training.

### Algorithm Registry and Architecture

```mermaid
graph TB
    subgraph "Algorithm System"
        AlgorithmBase["Algorithm Base Class<br/>benchmarl/algorithms/common.py"]
        AlgorithmConfig["AlgorithmConfig<br/>Configuration Schema"]
        AlgorithmRegistry["Algorithm Registry<br/>Hydra Integration"]
    end
    
    subgraph "On-Policy Algorithms"
        MAPPO["Mappo<br/>benchmarl/algorithms/mappo.py"]
        IPPO["Ippo<br/>benchmarl/algorithms/ippo.py"]
        MappoConfig["MappoConfig"]
        IppoConfig["IppoConfig"]
    end
    
    subgraph "Off-Policy Actor-Critic"
        MADDPG["Maddpg<br/>Multi-Agent DDPG"]
        IDDPG["Iddpg<br/>Independent DDPG"]
        MASAC["Masac<br/>Multi-Agent SAC"]
        ISAC["Isac<br/>Independent SAC"]
    end
    
    subgraph "Value-Based"
        QMIX["Qmix<br/>Value Decomposition"]
        VDN["Vdn<br/>Value Decomposition Networks"]
        IQL["Iql<br/>Independent Q-Learning"]
    end
    
    AlgorithmBase --> MAPPO
    AlgorithmBase --> IPPO
    AlgorithmBase --> MADDPG
    AlgorithmBase --> IDDPG
    AlgorithmBase --> MASAC
    AlgorithmBase --> ISAC
    AlgorithmBase --> QMIX
    AlgorithmBase --> VDN
    AlgorithmBase --> IQL
    
    AlgorithmConfig --> MappoConfig
    AlgorithmConfig --> IppoConfig
    
    AlgorithmRegistry --> MappoConfig
    AlgorithmRegistry --> IppoConfig
    
    MAPPO --> MappoConfig
    IPPO --> IppoConfig
```

**Sources:** [benchmarl/algorithms/common.py](), [benchmarl/algorithms/mappo.py](), [benchmarl/algorithms/ippo.py](), [README.md:235-245]()

### Algorithm Characteristics

| Algorithm | On/Off Policy | Actor-Critic | Centralized Critic | Action Compatibility | Probabilistic Actor |
|-----------|---------------|--------------|-------------------|---------------------|-------------------|
| MAPPO | On | Yes | Yes | Continuous + Discrete | Yes |
| IPPO | On | Yes | No | Continuous + Discrete | Yes |
| MADDPG | Off | Yes | Yes | Continuous | No |
| IDDPG | Off | Yes | No | Continuous | No |
| MASAC | Off | Yes | Yes | Continuous + Discrete | Yes |
| ISAC | Off | Yes | No | Continuous + Discrete | Yes |
| QMIX | Off | No | NA | Discrete | No |
| VDN | Off | No | NA | Discrete | No |
| IQL | Off | No | NA | Discrete | No |

**Sources:** [README.md:235-245](), [docs/source/concepts/components.rst:49-69]()

## On-Policy Algorithms

On-policy algorithms in BenchMARL use the Proximal Policy Optimization (PPO) framework with multi-agent extensions.

### MAPPO (Multi-Agent PPO)

MAPPO implements centralized training with decentralized execution using a centralized critic that observes global state information.

```mermaid
graph TB
    subgraph "MAPPO Architecture"
        Actor["Actor Network<br/>Decentralized Policy"]
        CentralizedCritic["Centralized Critic<br/>Global State Input"]
        PPOLoss["ClipPPOLoss<br/>torchrl.objectives"]
        
        GlobalState["Global State<br/>or Concatenated Observations"]
        LocalObs["Local Observations<br/>Per Agent"]
        
        LocalObs --> Actor
        GlobalState --> CentralizedCritic
        Actor --> PPOLoss
        CentralizedCritic --> PPOLoss
    end
    
    subgraph "Implementation Methods"
        GetPolicyForLoss["_get_policy_for_loss()<br/>mappo.py:112-200"]
        GetCritic["get_critic()<br/>mappo.py:274-319"]
        ProcessBatch["process_batch()<br/>mappo.py:208-259"]
    end
    
    Actor --> GetPolicyForLoss
    CentralizedCritic --> GetCritic
    PPOLoss --> ProcessBatch
```

Key implementation details:
- Uses centralized critic with global state when available [benchmarl/algorithms/mappo.py:288-296]()
- Supports both continuous and discrete action spaces [benchmarl/algorithms/mappo.py:116-199]()
- Implements minibatch advantage computation for memory efficiency [benchmarl/algorithms/mappo.py:236-259]()

**Sources:** [benchmarl/algorithms/mappo.py](), [benchmarl/algorithms/mappo.py:28-47]()

### IPPO (Independent PPO)

IPPO treats each agent independently with separate critics, using only local observations.

```mermaid
graph TB
    subgraph "IPPO Architecture"
        Actor1["Actor 1<br/>Agent 1 Policy"]
        Actor2["Actor 2<br/>Agent 2 Policy"]
        Critic1["Critic 1<br/>Local Observations"]
        Critic2["Critic 2<br/>Local Observations"]
        
        LocalObs1["Local Obs 1"] --> Actor1
        LocalObs1 --> Critic1
        LocalObs2["Local Obs 2"] --> Actor2
        LocalObs2 --> Critic2
    end
    
    subgraph "Independence Characteristics"
        IndependentTraining["Independent Training<br/>No Information Sharing"]
        DecentralizedCritics["Decentralized Critics<br/>ippo.py:270-296"]
        ParameterSharing["Optional Parameter Sharing<br/>Within Group"]
    end
    
    Actor1 --> IndependentTraining
    Actor2 --> IndependentTraining
    Critic1 --> DecentralizedCritics
    Critic2 --> DecentralizedCritics
```

**Sources:** [benchmarl/algorithms/ippo.py](), [benchmarl/algorithms/ippo.py:24-43]()

## Off-Policy Actor-Critic Algorithms

Off-policy actor-critic algorithms support both centralized and independent variants for continuous and discrete action spaces.

### Algorithm Variants

```mermaid
graph TB
    subgraph "Continuous Control"
        MADDPG_ALG["MADDPG<br/>Centralized Critics"]
        IDDPG_ALG["IDDPG<br/>Independent Critics"]
        DDPGLoss["DDPGLoss<br/>Deterministic Policy"]
    end
    
    subgraph "Actor-Critic with Entropy"
        MASAC_ALG["MASAC<br/>Centralized Critics"]
        ISAC_ALG["ISAC<br/>Independent Critics"]
        SACLoss["SACLoss<br/>Entropy Regularization"]
    end
    
    subgraph "Action Space Support"
        ContinuousActions["Continuous Actions<br/>DDPG/SAC families"]
        DiscreteActions["Discrete Actions<br/>SAC family only"]
        BothActions["Both Supported<br/>SAC variants"]
    end
    
    MADDPG_ALG --> DDPGLoss
    IDDPG_ALG --> DDPGLoss
    MASAC_ALG --> SACLoss
    ISAC_ALG --> SACLoss
    
    DDPGLoss --> ContinuousActions
    SACLoss --> BothActions
```

**Sources:** [README.md:239-242]()

### Centralized vs Independent Critics

The key architectural difference between centralized and independent variants:

- **Centralized (MA- prefix)**: Critics observe global state or concatenated observations from all agents
- **Independent (I- prefix)**: Each agent has its own critic observing only local information

**Sources:** [benchmarl/algorithms/mappo.py:288-296](), [benchmarl/algorithms/ippo.py:273-296]()

## Value-Based Algorithms

Value-based algorithms focus on learning action-value functions, particularly for discrete action spaces.

### Value Decomposition Methods

```mermaid
graph TB
    subgraph "Value Decomposition Architecture"
        IndividualQ["Individual Q-Networks<br/>Per Agent Q(s,a)"]
        MixingNetwork["Mixing Network<br/>Combines Q-values"]
        GlobalQ["Global Q-value<br/>Q_tot(s,a)"]
        
        IndividualQ --> MixingNetwork
        MixingNetwork --> GlobalQ
    end
    
    subgraph "Decomposition Types"
        QMIX_METHOD["QMIX<br/>Non-linear Mixing"]
        VDN_METHOD["VDN<br/>Linear Summation"]
        IQL_METHOD["IQL<br/>No Mixing (Independent)"]
    end
    
    subgraph "Training Characteristics"
        OffPolicy["Off-Policy Learning"]
        DiscreteOnly["Discrete Actions Only"]
        ReplayBuffer["Experience Replay"]
    end
    
    MixingNetwork --> QMIX_METHOD
    MixingNetwork --> VDN_METHOD
    IndividualQ --> IQL_METHOD
    
    GlobalQ --> OffPolicy
    GlobalQ --> DiscreteOnly
    OffPolicy --> ReplayBuffer
```

**Sources:** [README.md:243-245]()

## Algorithm Configuration System

Algorithms are configured through dataclasses that extend `AlgorithmConfig` and integrate with Hydra for flexible parameter management.

### Configuration Pattern

```mermaid
graph TB
    subgraph "Configuration Flow"
        YAMLConfig["YAML Config Files<br/>benchmarl/conf/algorithm/"]
        AlgorithmConfig["AlgorithmConfig Base<br/>benchmarl/algorithms/common.py"]
        ConcreteConfig["MappoConfig<br/>benchmarl/algorithms/mappo.py:322-355"]
        Algorithm["Algorithm Instance<br/>mappo.py:28"]
    end
    
    subgraph "Configuration Methods"
        GetFromYAML["get_from_yaml()<br/>Load from File"]
        AssociatedClass["associated_class()<br/>Return Algorithm Class"]
        SupportMethods["supports_continuous_actions()<br/>supports_discrete_actions()<br/>on_policy()"]
    end
    
    YAMLConfig --> AlgorithmConfig
    AlgorithmConfig --> ConcreteConfig
    ConcreteConfig --> Algorithm
    
    ConcreteConfig --> GetFromYAML
    ConcreteConfig --> AssociatedClass
    ConcreteConfig --> SupportMethods
```

### Algorithm Configuration Examples

Each algorithm configuration specifies hyperparameters and capabilities:

```python
@dataclass
class MappoConfig(AlgorithmConfig):
    share_param_critic: bool = MISSING
    clip_epsilon: float = MISSING
    entropy_coef: float = MISSING
    critic_coef: float = MISSING
    # ... other parameters
    
    @staticmethod
    def associated_class() -> Type[Algorithm]:
        return Mappo
```

**Sources:** [benchmarl/algorithms/mappo.py:322-355](), [benchmarl/algorithms/ippo.py:299-332]()

## Integration with Experiment System

Algorithms integrate with the broader BenchMARL system through standardized interfaces:

### Algorithm Lifecycle

```mermaid
graph TB
    subgraph "Experiment Integration"
        ExperimentInit["Experiment.__init__<br/>Load Algorithm Config"]
        AlgorithmFactory["Algorithm Creation<br/>config.associated_class()"]
        PolicyCreation["Policy Creation<br/>_get_policy_for_loss()"]
        LossSetup["Loss Module Setup<br/>_get_loss()"]
        TrainingLoop["Training Loop<br/>process_batch()"]
    end
    
    subgraph "Key Algorithm Methods"
        GetPolicyForLoss["_get_policy_for_loss()<br/>Create Policy Network"]
        GetLoss["_get_loss()<br/>Create Loss Module"]
        GetParameters["_get_parameters()<br/>Optimizer Parameters"]
        ProcessBatch["process_batch()<br/>Batch Processing"]
    end
    
    ExperimentInit --> AlgorithmFactory
    AlgorithmFactory --> PolicyCreation
    PolicyCreation --> LossSetup
    LossSetup --> TrainingLoop
    
    PolicyCreation --> GetPolicyForLoss
    LossSetup --> GetLoss
    LossSetup --> GetParameters
    TrainingLoop --> ProcessBatch
```

**Sources:** [benchmarl/algorithms/common.py](), [benchmarl/algorithms/mappo.py:78-104]()

## Model Integration

Algorithms use the model system to create neural network architectures for actors and critics:

- **Actor Models**: Policy networks that output actions or action distributions
- **Critic Models**: Value function networks for policy evaluation
- **Parameter Sharing**: Configurable parameter sharing within agent groups

Each algorithm calls `model_config.get_model()` to instantiate neural networks with appropriate specifications for input/output dimensions, centralization patterns, and device placement.

**Sources:** [benchmarl/algorithms/mappo.py:137-147](), [benchmarl/algorithms/mappo.py:298-308]()

---

# Page: On-Policy Algorithms

# On-Policy Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarl/algorithms/ippo.py](benchmarl/algorithms/ippo.py)
- [benchmarl/algorithms/mappo.py](benchmarl/algorithms/mappo.py)
- [test/test_pettingzoo.py](test/test_pettingzoo.py)
- [test/test_vmas.py](test/test_vmas.py)

</details>



This document covers the on-policy algorithm implementations in BenchMARL, specifically MAPPO and IPPO. On-policy algorithms learn from data collected using the current policy and update the policy using that same data. For off-policy actor-critic algorithms like MADDPG and MASAC, see [Off-Policy Actor-Critic Algorithms](#4.2). For value-based algorithms like QMIX and VDN, see [Value-Based Algorithms](#4.3).

## Overview

BenchMARL implements two primary on-policy algorithms based on Proximal Policy Optimization (PPO):

| Algorithm | Full Name | Critic Type | Key Characteristic |
|-----------|-----------|-------------|-------------------|
| MAPPO | Multi-Agent PPO | Centralized | Uses global state for value estimation |
| IPPO | Independent PPO | Independent | Each agent has its own value function |

Both algorithms extend the base `Algorithm` class and use `ClipPPOLoss` from TorchRL for training. They support both continuous and discrete action spaces and can be configured with various neural network architectures.

## Algorithm Architecture

```mermaid
graph TB
    subgraph "Base Classes"
        Algorithm["Algorithm<br/>(benchmarl.algorithms.common)"]
        AlgorithmConfig["AlgorithmConfig<br/>(benchmarl.algorithms.common)"]
    end
    
    subgraph "On-Policy Implementations"
        Mappo["Mappo<br/>(benchmarl.algorithms.mappo)"]
        MappoConfig["MappoConfig<br/>(benchmarl.algorithms.mappo)"]
        Ippo["Ippo<br/>(benchmarl.algorithms.ippo)"]
        IppoConfig["IppoConfig<br/>(benchmarl.algorithms.ippo)"]
    end
    
    subgraph "TorchRL Components"
        ClipPPOLoss["ClipPPOLoss<br/>(torchrl.objectives)"]
        ProbabilisticActor["ProbabilisticActor<br/>(torchrl.modules)"]
        ValueEstimators["ValueEstimators.GAE<br/>(torchrl.objectives)"]
    end
    
    Algorithm --> Mappo
    Algorithm --> Ippo
    AlgorithmConfig --> MappoConfig
    AlgorithmConfig --> IppoConfig
    
    Mappo --> ClipPPOLoss
    Ippo --> ClipPPOLoss
    Mappo --> ProbabilisticActor
    Ippo --> ProbabilisticActor
    ClipPPOLoss --> ValueEstimators
    
    MappoConfig -.->|"associated_class()"| Mappo
    IppoConfig -.->|"associated_class()"| Ippo
```

Sources: [benchmarl/algorithms/mappo.py:1-355](), [benchmarl/algorithms/ippo.py:1-332](), [benchmarl/algorithms/common.py]()

## MAPPO (Multi-Agent PPO)

MAPPO implements centralized training with decentralized execution. The key distinguishing feature is its centralized critic that can access global state information during training.

### Centralized Critic Architecture

```mermaid
graph LR
    subgraph "Training Phase"
        GlobalState["Global State<br/>or<br/>Concatenated Observations"]
        CentralizedCritic["Centralized Critic<br/>get_critic()"]
        SharedValue["Shared State Value<br/>or<br/>Per-Agent Values"]
    end
    
    subgraph "Execution Phase"
        Agent1Obs["Agent 1<br/>Local Observation"]
        Agent2Obs["Agent 2<br/>Local Observation"]
        Agent1Policy["Agent 1<br/>Policy Network"]
        Agent2Policy["Agent 2<br/>Policy Network"]
        Agent1Action["Agent 1<br/>Action"]
        Agent2Action["Agent 2<br/>Action"]
    end
    
    GlobalState --> CentralizedCritic
    CentralizedCritic --> SharedValue
    
    Agent1Obs --> Agent1Policy
    Agent2Obs --> Agent2Policy
    Agent1Policy --> Agent1Action
    Agent2Policy --> Agent2Action
```

The centralized critic is implemented in the `get_critic()` method [benchmarl/algorithms/mappo.py:274-319](). Key implementation details:

- **State Input**: Uses `self.state_spec` if available for global state, otherwise concatenates agent observations [benchmarl/algorithms/mappo.py:288-296]()
- **Parameter Sharing**: Controlled by `share_param_critic` parameter [benchmarl/algorithms/mappo.py:276-286]()
- **Centralized Processing**: Sets `centralised=True` when creating the critic model [benchmarl/algorithms/mappo.py:302]()

### MAPPO Configuration

The `MappoConfig` dataclass [benchmarl/algorithms/mappo.py:322-355]() provides the following key parameters:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `share_param_critic` | Whether critics share parameters within agent groups | MISSING |
| `clip_epsilon` | PPO clipping threshold | MISSING |
| `entropy_coef` | Entropy regularization coefficient | MISSING |
| `lmbda` | GAE lambda parameter | MISSING |
| `use_tanh_normal` | Use TanhNormal vs IndependentNormal for continuous actions | MISSING |

Sources: [benchmarl/algorithms/mappo.py:322-355]()

## IPPO (Independent PPO)

IPPO implements independent learning where each agent has its own critic network. This approach is simpler and more scalable but potentially less coordinated than MAPPO.

### Independent Critic Architecture

```mermaid
graph LR
    subgraph "Agent 1"
        Agent1Obs["Local Observation"]
        Agent1Critic["Independent Critic"]
        Agent1Value["State Value"]
        Agent1Policy["Policy Network"]
        Agent1Action["Action"]
    end
    
    subgraph "Agent 2"
        Agent2Obs["Local Observation"]
        Agent2Critic["Independent Critic"]
        Agent2Value["State Value"]
        Agent2Policy["Policy Network"]
        Agent2Action["Action"]
    end
    
    Agent1Obs --> Agent1Critic
    Agent1Obs --> Agent1Policy
    Agent1Critic --> Agent1Value
    Agent1Policy --> Agent1Action
    
    Agent2Obs --> Agent2Critic
    Agent2Obs --> Agent2Policy
    Agent2Critic --> Agent2Value
    Agent2Policy --> Agent2Action
```

The independent critic implementation in `get_critic()` [benchmarl/algorithms/ippo.py:270-296]() differs from MAPPO:

- **Local Input**: Uses agent observations only via `self.observation_spec[group]` [benchmarl/algorithms/ippo.py:273-275]()
- **Decentralized Processing**: Sets `centralised=False` [benchmarl/algorithms/ippo.py:288]()
- **Per-Agent Values**: Output shape is `(n_agents, 1)` [benchmarl/algorithms/ippo.py:279]()

Sources: [benchmarl/algorithms/ippo.py:270-296]()

## Shared Implementation Components

Both MAPPO and IPPO share significant implementation details:

### Policy Architecture

Both algorithms implement identical policy networks in `_get_policy_for_loss()`:

```mermaid
graph TB
    subgraph "Continuous Actions"
        ActorModule_C["Actor Module<br/>model_config.get_model()"]
        NormalExtractor["NormalParamExtractor<br/>scale_mapping"]
        ProbActor_C["ProbabilisticActor<br/>IndependentNormal/TanhNormal"]
        ActorModule_C --> NormalExtractor
        NormalExtractor --> ProbActor_C
    end
    
    subgraph "Discrete Actions"
        ActorModule_D["Actor Module<br/>model_config.get_model()"]
        ProbActor_D["ProbabilisticActor<br/>Categorical/MaskedCategorical"]
        ActorModule_D --> ProbActor_D
    end
    
    subgraph "Action Masking Support"
        ActionMask["action_mask_spec"]
        MaskedCat["MaskedCategorical"]
        ActionMask --> MaskedCat
    end
```

- **Continuous Actions**: Use `NormalParamExtractor` with configurable `scale_mapping` [benchmarl/algorithms/mappo.py:150-173]()
- **Discrete Actions**: Support action masking with `MaskedCategorical` [benchmarl/algorithms/mappo.py:186-198]()
- **Parameter Sharing**: Controlled by `experiment_config.share_policy_params` [benchmarl/algorithms/mappo.py:144]()

### Loss Function and Training

Both use `ClipPPOLoss` with GAE value estimation:

```python
loss_module = ClipPPOLoss(
    actor=policy_for_loss,
    critic=self.get_critic(group),
    clip_epsilon=self.clip_epsilon,
    entropy_coef=self.entropy_coef,
    critic_coef=self.critic_coef,
    loss_critic_type=self.loss_critic_type,
    normalize_advantage=False,
)
```

- **GAE Implementation**: Uses `ValueEstimators.GAE` with configurable `lmbda` [benchmarl/algorithms/mappo.py:101-103]()
- **Minibatch Processing**: Optional minibatch advantage computation controlled by `minibatch_advantage` [benchmarl/algorithms/mappo.py:236-256]()

Sources: [benchmarl/algorithms/mappo.py:78-104](), [benchmarl/algorithms/ippo.py:78-100]()

## Algorithm Selection Guide

| Use Case | Recommended Algorithm | Reason |
|----------|----------------------|---------|
| Cooperative tasks with global state | MAPPO | Centralized critic can coordinate agents effectively |
| Large number of agents | IPPO | More scalable, lower computational overhead |
| Limited global information | IPPO | Works with local observations only |
| Sample efficiency priority | MAPPO | Centralized critic often learns faster |
| Distributed training | IPPO | Easier to parallelize independent critics |

## Integration with Experiment System

Both algorithms integrate with the experiment system through:

### Configuration Loading

```mermaid
graph LR
    YAMLConfig["YAML Config<br/>algorithm/*.yaml"]
    HydraLoader["Hydra Config System"]
    AlgorithmConfig["MappoConfig/IppoConfig<br/>get_from_yaml()"]
    ExperimentInit["Experiment.__init__()"]
    
    YAMLConfig --> HydraLoader
    HydraLoader --> AlgorithmConfig
    AlgorithmConfig --> ExperimentInit
```

### Training Loop Integration

- **Batch Processing**: Both implement `process_batch()` for reward/done key handling [benchmarl/algorithms/mappo.py:208-259]()
- **Loss Processing**: Both implement `process_loss_vals()` to combine objective and entropy losses [benchmarl/algorithms/mappo.py:261-268]()
- **Parameter Management**: Both implement `_get_parameters()` to separate actor and critic parameters [benchmarl/algorithms/mappo.py:106-110]()

Sources: [test/test_pettingzoo.py:10-20](), [test/test_vmas.py:8-17](), [benchmarl/algorithms/mappo.py:208-268](), [benchmarl/algorithms/ippo.py:204-264]()

---

# Page: Off-Policy Actor-Critic Algorithms

# Off-Policy Actor-Critic Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarl/algorithms/iddpg.py](benchmarl/algorithms/iddpg.py)
- [benchmarl/algorithms/isac.py](benchmarl/algorithms/isac.py)
- [benchmarl/algorithms/maddpg.py](benchmarl/algorithms/maddpg.py)
- [benchmarl/algorithms/masac.py](benchmarl/algorithms/masac.py)

</details>



This document covers the off-policy actor-critic algorithms implemented in BenchMARL, including MADDPG, IDDPG, MASAC, and ISAC. These algorithms combine policy-based methods (actors) with value-based methods (critics) and can learn from off-policy data. For on-policy algorithms like MAPPO and IPPO, see [On-Policy Algorithms](#4.1). For value-based methods like QMIX and VDN, see [Value-Based Algorithms](#4.3).

## Algorithm Overview

BenchMARL implements four off-policy actor-critic algorithms that follow different centralization patterns and support different action spaces:

| Algorithm | Full Name | Critic Type | Action Space | Base Method |
|-----------|-----------|-------------|--------------|-------------|
| MADDPG | Multi-Agent DDPG | Centralized | Continuous | DDPG |
| IDDPG | Independent DDPG | Independent | Continuous | DDPG |
| MASAC | Multi-Agent SAC | Centralized | Both | SAC |
| ISAC | Independent SAC | Independent | Both | SAC |

All algorithms share the core actor-critic architecture but differ in their centralization approach and underlying optimization method.

**Sources:** [benchmarl/algorithms/maddpg.py:20-30](), [benchmarl/algorithms/iddpg.py:20-31](), [benchmarl/algorithms/masac.py:29-58](), [benchmarl/algorithms/isac.py:26-51]()

## Algorithm Architecture

### Class Hierarchy

```mermaid
graph TB
    Algorithm["Algorithm<br/>(Base Class)"]
    
    subgraph "DDPG-Based"
        Maddpg["Maddpg<br/>Centralized DDPG"]
        Iddpg["Iddpg<br/>Independent DDPG"]
    end
    
    subgraph "SAC-Based"
        Masac["Masac<br/>Centralized SAC"]
        Isac["Isac<br/>Independent SAC"]
    end
    
    subgraph "Configuration Classes"
        MaddpgConfig["MaddpgConfig"]
        IddpgConfig["IddpgConfig"]
        MasacConfig["MasacConfig"]
        IsacConfig["IsacConfig"]
    end
    
    Algorithm --> Maddpg
    Algorithm --> Iddpg
    Algorithm --> Masac
    Algorithm --> Isac
    
    Maddpg --> MaddpgConfig
    Iddpg --> IddpgConfig
    Masac --> MasacConfig
    Isac --> IsacConfig
```

**Sources:** [benchmarl/algorithms/maddpg.py:20](), [benchmarl/algorithms/iddpg.py:20](), [benchmarl/algorithms/masac.py:29](), [benchmarl/algorithms/isac.py:26]()

### Centralized vs Independent Critics

```mermaid
graph TB
    subgraph "Centralized Critic Architecture"
        direction TB
        GlobalState["Global State<br/>or Concatenated Obs"]
        GlobalActions["All Agent Actions"]
        CentralCritic["Centralized Critic<br/>Q(s_global, a_all)"]
        
        GlobalState --> CentralCritic
        GlobalActions --> CentralCritic
        CentralCritic --> CentralValues["Q-Values for Each Agent"]
    end
    
    subgraph "Independent Critic Architecture"
        direction TB
        LocalObs["Local Observations"]
        LocalActions["Local Actions"]
        IndepCritic["Independent Critic<br/>Q(o_i, a_i)"]
        
        LocalObs --> IndepCritic
        LocalActions --> IndepCritic
        IndepCritic --> LocalValues["Individual Q-Values"]
    end
    
    subgraph "Algorithm Mapping"
        MADDPG_MASAC["MADDPG / MASAC<br/>Use Centralized"]
        IDDPG_ISAC["IDDPG / ISAC<br/>Use Independent"]
    end
    
    CentralCritic -.-> MADDPG_MASAC
    IndepCritic -.-> IDDPG_ISAC
```

**Sources:** [benchmarl/algorithms/maddpg.py:186-257](), [benchmarl/algorithms/iddpg.py:186-220](), [benchmarl/algorithms/masac.py:471-555](), [benchmarl/algorithms/isac.py:282-347]()

## Algorithm Implementations

### MADDPG (Multi-Agent DDPG)

MADDPG implements the Multi-Agent Deep Deterministic Policy Gradient algorithm with centralized critics for continuous action spaces.

#### Key Features

- **Centralized Training, Decentralized Execution**: Critics have access to global state and all agent actions during training
- **Continuous Actions Only**: Supports only continuous action spaces
- **Exploration**: Uses `AdditiveGaussianModule` for action noise
- **Target Networks**: Supports delayed value updates via `delay_value` parameter

#### Core Implementation

The `Maddpg` class implements several key methods:

```mermaid
graph TB
    subgraph "Maddpg Class Methods"
        _get_loss["_get_loss()<br/>Creates DDPGLoss"]
        _get_policy_for_loss["_get_policy_for_loss()<br/>Creates ProbabilisticActor"]
        _get_policy_for_collection["_get_policy_for_collection()<br/>Adds Gaussian Noise"]
        get_value_module["get_value_module()<br/>Centralized Critic"]
        process_batch["process_batch()<br/>Batch Preprocessing"]
    end
    
    DDPGLoss["DDPGLoss<br/>(TorchRL)"]
    ProbabilisticActor["ProbabilisticActor<br/>Delta/TanhDelta"]
    AdditiveGaussianModule["AdditiveGaussianModule<br/>Exploration Noise"]
    
    _get_loss --> DDPGLoss
    _get_policy_for_loss --> ProbabilisticActor
    _get_policy_for_collection --> AdditiveGaussianModule
```

**Sources:** [benchmarl/algorithms/maddpg.py:51-78](), [benchmarl/algorithms/maddpg.py:86-136](), [benchmarl/algorithms/maddpg.py:138-151](), [benchmarl/algorithms/maddpg.py:186-257]()

### IDDPG (Independent DDPG)

IDDPG is similar to MADDPG but uses independent critics that only observe local information.

#### Key Differences from MADDPG

- **Independent Critics**: Each agent's critic only sees local observations and actions
- **Simpler Architecture**: No global state aggregation required
- **Same Policy Structure**: Uses identical actor architecture as MADDPG

**Sources:** [benchmarl/algorithms/iddpg.py:20-21](), [benchmarl/algorithms/iddpg.py:186-220]()

### MASAC (Multi-Agent SAC)

MASAC implements Soft Actor-Critic for multi-agent settings with support for both continuous and discrete actions.

#### Key Features

- **Entropy Regularization**: Incorporates entropy term for exploration
- **Dual Action Space Support**: Handles both continuous and discrete actions
- **Multiple Q-Networks**: Uses `num_qvalue_nets` for improved stability
- **Flexible Discrete Values**: Supports both coupled and decoupled discrete value estimation

#### Value Network Architectures

```mermaid
graph TB
    subgraph "Continuous Actions"
        ContState["State/Observations"]
        ContActions["Continuous Actions"]
        ContCritic["Continuous Critic<br/>get_continuous_value_module()"]
        
        ContState --> ContCritic
        ContActions --> ContCritic
        ContCritic --> ContQValues["Q-Values"]
    end
    
    subgraph "Discrete Actions - Coupled"
        DiscStateC["Global State"]
        DiscCriticC["Coupled Critic<br/>get_discrete_value_module_coupled()"]
        
        DiscStateC --> DiscCriticC
        DiscCriticC --> CoupledValues["n_agents × n_actions values"]
    end
    
    subgraph "Discrete Actions - Decoupled"
        DiscStateD["State + Others' Actions"]
        DiscCriticD["Decoupled Critic<br/>get_discrete_value_module_decoupled()"]
        
        DiscStateD --> DiscCriticD
        DiscCriticD --> DecoupledValues["n_actions per agent"]
    end
```

**Sources:** [benchmarl/algorithms/masac.py:299-339](), [benchmarl/algorithms/masac.py:341-469](), [benchmarl/algorithms/masac.py:471-555]()

### ISAC (Independent SAC)

ISAC implements independent Soft Actor-Critic where each agent has its own critic network.

#### Key Features

- **Independent Learning**: Each agent learns independently using only local information
- **Dual Action Support**: Supports both continuous and discrete actions like MASAC
- **Simplified Architecture**: No centralized components, reducing complexity

**Sources:** [benchmarl/algorithms/isac.py:282-310](), [benchmarl/algorithms/isac.py:312-347]()

## Configuration Parameters

### Common Parameters

All off-policy actor-critic algorithms share several configuration parameters:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `share_param_critic` | bool | Whether to share critic parameters within agent groups |
| `loss_function` | str | Loss function ("l1", "l2", "smooth_l1") |

### DDPG-Specific Parameters

| Parameter | Type | Purpose |
|-----------|------|---------|
| `delay_value` | bool | Use target networks for critics |
| `use_tanh_mapping` | bool | Squash actions with tanh vs clipping |

### SAC-Specific Parameters

| Parameter | Type | Purpose |
|-----------|------|---------|
| `num_qvalue_nets` | int | Number of Q-value networks |
| `target_entropy` | float/str | Target entropy for policy optimization |
| `alpha_init` | float | Initial entropy coefficient |
| `fixed_alpha` | bool | Whether to optimize alpha |
| `scale_mapping` | str | Scaling function for continuous actions |
| `use_tanh_normal` | bool | Use TanhNormal vs IndependentNormal |

**Sources:** [benchmarl/algorithms/maddpg.py:261-281](), [benchmarl/algorithms/masac.py:587-624]()

## Training Pipeline

### Data Flow

```mermaid
graph TD
    subgraph "Collection Phase"
        Env["Environment"]
        Policy["Policy Network<br/>_get_policy_for_collection()"]
        Noise["Exploration<br/>(Gaussian/Entropy)"]
        
        Env --> Policy
        Policy --> Noise
        Noise --> Buffer["Replay Buffer"]
    end
    
    subgraph "Training Phase"
        Buffer --> Batch["process_batch()"]
        Batch --> Loss["Loss Computation<br/>DDPGLoss/SACLoss"]
        Loss --> ActorUpdate["Actor Update"]
        Loss --> CriticUpdate["Critic Update"]
        Loss --> AlphaUpdate["Alpha Update<br/>(SAC only)"]
    end
    
    subgraph "Loss Functions"
        DDPGLoss["DDPGLoss<br/>(MADDPG/IDDPG)"]
        SACLoss["SACLoss<br/>(MASAC/ISAC)"]
        DiscreteSACLoss["DiscreteSACLoss<br/>(MASAC/ISAC discrete)"]
    end
    
    Loss --> DDPGLoss
    Loss --> SACLoss
    Loss --> DiscreteSACLoss
```

**Sources:** [benchmarl/algorithms/maddpg.py:51-78](), [benchmarl/algorithms/masac.py:97-160](), [benchmarl/algorithms/maddpg.py:153-180]()

### Batch Processing

All algorithms implement `process_batch()` to ensure proper tensor shapes for multi-agent learning:

```python
# Common pattern in process_batch methods
nested_done_key = ("next", group, "done")
nested_terminated_key = ("next", group, "terminated") 
nested_reward_key = ("next", group, "reward")
```

This ensures that reward, done, and terminated signals are properly expanded to match agent group dimensions.

**Sources:** [benchmarl/algorithms/maddpg.py:153-180](), [benchmarl/algorithms/masac.py:266-293]()

## Action Space Compatibility

### Continuous Actions

- **MADDPG/IDDPG**: Primary design for continuous control
- **MASAC/ISAC**: Support via `TanhNormal` or `IndependentNormal` distributions

### Discrete Actions

- **MADDPG/IDDPG**: Not supported (raises `NotImplementedError`)
- **MASAC/ISAC**: Full support via `Categorical` or `MaskedCategorical` distributions

**Sources:** [benchmarl/algorithms/maddpg.py:275-280](), [benchmarl/algorithms/masac.py:609-615]()

---

# Page: Value-Based Algorithms

# Value-Based Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarl/algorithms/iql.py](benchmarl/algorithms/iql.py)
- [benchmarl/algorithms/qmix.py](benchmarl/algorithms/qmix.py)
- [benchmarl/algorithms/vdn.py](benchmarl/algorithms/vdn.py)
- [test/test_pettingzoo.py](test/test_pettingzoo.py)
- [test/test_vmas.py](test/test_vmas.py)

</details>



This document covers the value-based multi-agent reinforcement learning algorithms implemented in BenchMARL. These algorithms learn action-value functions (Q-functions) to guide agent decision-making in discrete action spaces. For on-policy algorithms, see [On-Policy Algorithms](#4.1). For continuous action methods, see [Off-Policy Actor-Critic Algorithms](#4.2).

## Overview

BenchMARL implements three primary value-based algorithms that represent different approaches to multi-agent coordination:

| Algorithm | Full Name | Coordination Strategy | Key Feature |
|-----------|-----------|----------------------|-------------|
| `IQL` | Independent Q-Learning | Independent Learning | No coordination between agents |
| `VDN` | Value Decomposition Networks | Linear Mixing | Additive value combination |
| `QMIX` | QMIX | Non-linear Mixing | Learnable mixing network |

All value-based algorithms in BenchMARL:
- Support only discrete action spaces
- Use off-policy learning with experience replay
- Employ ε-greedy exploration strategies
- Build upon TorchRL's Q-learning infrastructure

**Sources:** [benchmarl/algorithms/iql.py:20-28](), [benchmarl/algorithms/vdn.py:20-28](), [benchmarl/algorithms/qmix.py:20-29]()

## Algorithm Architecture

The following diagram shows how value-based algorithms are structured within BenchMARL's component system:

```mermaid
graph TB
    subgraph "Algorithm Inheritance"
        Algorithm["Algorithm<br/>(Base Class)"]
        IQL["Iql"]
        VDN["Vdn"] 
        QMIX["Qmix"]
    end
    
    subgraph "Configuration Classes"
        AlgorithmConfig["AlgorithmConfig<br/>(Base Class)"]
        IQLConfig["IqlConfig"]
        VDNConfig["VdnConfig"]
        QMIXConfig["QmixConfig"]
    end
    
    subgraph "TorchRL Components"
        DQNLoss["DQNLoss<br/>(IQL Only)"]
        QMixerLoss["QMixerLoss<br/>(VDN/QMIX)"]
        VDNMixer["VDNMixer<br/>(VDN)"]
        QMixer["QMixer<br/>(QMIX)"]
        QValueModule["QValueModule<br/>(All Algorithms)"]
        EGreedyModule["EGreedyModule<br/>(All Algorithms)"]
    end
    
    Algorithm --> IQL
    Algorithm --> VDN
    Algorithm --> QMIX
    
    AlgorithmConfig --> IQLConfig
    AlgorithmConfig --> VDNConfig  
    AlgorithmConfig --> QMIXConfig
    
    IQL --> DQNLoss
    VDN --> QMixerLoss
    VDN --> VDNMixer
    QMIX --> QMixerLoss
    QMIX --> QMixer
    
    IQL --> QValueModule
    VDN --> QValueModule
    QMIX --> QValueModule
    
    IQL --> EGreedyModule
    VDN --> EGreedyModule
    QMIX --> EGreedyModule
```

**Sources:** [benchmarl/algorithms/iql.py:20](), [benchmarl/algorithms/vdn.py:20](), [benchmarl/algorithms/qmix.py:20](), [benchmarl/algorithms/common.py]()

## Independent Q-Learning (IQL)

IQL represents the simplest multi-agent value-based approach where each agent learns independently using standard DQN. Agents treat other agents as part of the environment without explicit coordination.

### Key Implementation Details

- **Class:** `Iql` with configuration `IqlConfig`
- **Loss Function:** `DQNLoss` from TorchRL
- **Coordination:** None - fully independent learning
- **Policy Architecture:** Individual Q-networks per agent

```mermaid
graph LR
    subgraph "Agent 1"
        Obs1["observation"] --> QNet1["Q-Network"] --> Action1["action"]
    end
    
    subgraph "Agent 2"  
        Obs2["observation"] --> QNet2["Q-Network"] --> Action2["action"]
    end
    
    subgraph "Agent N"
        ObsN["observation"] --> QNetN["Q-Network"] --> ActionN["action"]
    end
    
    QNet1 --> DQNLoss1["DQNLoss"]
    QNet2 --> DQNLoss2["DQNLoss"] 
    QNetN --> DQNLossN["DQNLoss"]
```

### Configuration Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `delay_value` | `bool` | Enable target network for stable learning |
| `loss_function` | `str` | Loss type: "l1", "l2", or "smooth_l1" |

**Sources:** [benchmarl/algorithms/iql.py:30-34](), [benchmarl/algorithms/iql.py:178-182](), [benchmarl/algorithms/iql.py:47-52]()

## Value Decomposition Networks (VDN)

VDN extends IQL by learning individual Q-values that are linearly combined to estimate the joint action-value. This allows for centralized training while maintaining decentralized execution.

### Value Decomposition Approach

```mermaid
graph TB
    subgraph "Individual Q-Networks"
        Q1["Q₁(o₁, a₁)"] 
        Q2["Q₂(o₂, a₂)"]
        QN["Qₙ(oₙ, aₙ)"]
    end
    
    subgraph "VDN Mixing"
        VDNMixer["VDNMixer<br/>Q_tot = Σ Qᵢ"]
    end
    
    subgraph "Learning Target"
        QMixerLoss["QMixerLoss<br/>TD Error on Q_tot"]
    end
    
    Q1 --> VDNMixer
    Q2 --> VDNMixer
    QN --> VDNMixer
    
    VDNMixer --> QMixerLoss
```

### Key Implementation Details

- **Class:** `Vdn` with configuration `VdnConfig`
- **Loss Function:** `QMixerLoss` with `VDNMixer`
- **Mixing Strategy:** Simple summation: `Q_total = Σ Q_i`
- **Guarantee:** Individual agent optimality leads to team optimality

**Sources:** [benchmarl/algorithms/vdn.py:30-34](), [benchmarl/algorithms/vdn.py:177-188](), [benchmarl/algorithms/vdn.py:47-53]()

## QMIX Algorithm

QMIX uses a learnable mixing network that non-linearly combines individual Q-values while maintaining the constraint that the global action-value is monotonic in each agent's individual Q-value.

### Mixing Network Architecture

```mermaid
graph TB
    subgraph "Individual Q-Networks"
        Q1["Q₁(o₁, a₁)"]
        Q2["Q₂(o₂, a₂)"] 
        QN["Qₙ(oₙ, aₙ)"]
    end
    
    subgraph "Global State"
        GlobalState["Global State<br/>or Concatenated Observations"]
    end
    
    subgraph "QMIX Mixing Network"
        QMixer["QMixer<br/>Hypernetwork<br/>mixing_embed_dim"]
        MixingWeights["Mixing Weights<br/>(always positive)"]
        MixingBias["Mixing Bias"]
    end
    
    subgraph "Output"
        QTotal["Q_total<br/>(Non-linear combination)"]
    end
    
    Q1 --> QMixer
    Q2 --> QMixer
    QN --> QMixer
    GlobalState --> MixingWeights
    GlobalState --> MixingBias
    
    MixingWeights --> QMixer
    MixingBias --> QMixer
    QMixer --> QTotal
```

### Key Implementation Details

- **Class:** `Qmix` with configuration `QmixConfig`
- **Loss Function:** `QMixerLoss` with `QMixer`
- **Mixing Strategy:** Learnable hypernetwork with monotonicity constraint
- **Global State Requirement:** Uses global state or concatenated observations

### Configuration Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `mixing_embed_dim` | `int` | Hidden dimension of mixing network |
| `delay_value` | `bool` | Enable target network |
| `loss_function` | `str` | Loss type: "l1", "l2", or "smooth_l1" |

**Sources:** [benchmarl/algorithms/qmix.py:31-38](), [benchmarl/algorithms/qmix.py:179-208](), [benchmarl/algorithms/qmix.py:212-217]()

## Common Implementation Patterns

All value-based algorithms in BenchMARL share several implementation patterns:

### Policy Construction

```mermaid
graph LR
    subgraph "Policy for Loss"
        ActorModule["Actor Module<br/>(Neural Network)"] --> QValueModule["QValueModule<br/>(Action Selection)"]
    end
    
    subgraph "Policy for Collection"
        PolicyForLoss["Policy for Loss"] --> EGreedyModule["EGreedyModule<br/>(Exploration)"]
    end
    
    subgraph "Model Specifications"
        InputSpec["actor_input_spec<br/>(Observations)"]
        OutputSpec["actor_output_spec<br/>(Action Values)"]
    end
    
    InputSpec --> ActorModule
    OutputSpec --> ActorModule
```

### Exploration Strategy

All algorithms use ε-greedy exploration with annealing:

| Parameter | Source | Description |
|-----------|--------|-------------|
| `eps_init` | `experiment_config.exploration_eps_init` | Initial exploration rate |
| `eps_end` | `experiment_config.exploration_eps_end` | Final exploration rate |
| `annealing_steps` | `experiment_config.get_exploration_anneal_frames()` | Annealing schedule |

**Sources:** [benchmarl/algorithms/iql.py:130-141](), [benchmarl/algorithms/vdn.py:134-145](), [benchmarl/algorithms/qmix.py:136-147]()

### Batch Processing

Value-based algorithms perform batch preprocessing to ensure proper key structure:

```mermaid
graph TB
    subgraph "Batch Processing"
        RawBatch["Raw Batch"] --> ProcessBatch["process_batch()"]
        ProcessBatch --> ProcessedBatch["Processed Batch"]
    end
    
    subgraph "Key Transformations"
        NestedKeys["Agent-specific Keys<br/>(group, 'reward')<br/>(group, 'done')"] 
        GlobalKeys["Global Keys<br/>'reward'<br/>'done'"]
    end
    
    subgraph "Algorithm-Specific"
        IQLPattern["IQL: Expand global to agents"]
        VDNQMIXPattern["VDN/QMIX: Aggregate agents to global"]
    end
    
    ProcessBatch --> NestedKeys
    ProcessBatch --> GlobalKeys
    NestedKeys --> IQLPattern
    GlobalKeys --> VDNQMIXPattern
```

**Sources:** [benchmarl/algorithms/iql.py:143-170](), [benchmarl/algorithms/vdn.py:147-171](), [benchmarl/algorithms/qmix.py:149-173]()

## Configuration and Usage

### YAML Configuration Example

```yaml
# QMIX Configuration
algorithm:
  _target_: benchmarl.algorithms.QmixConfig
  mixing_embed_dim: 64
  delay_value: true
  loss_function: "smooth_l1"

# VDN Configuration  
algorithm:
  _target_: benchmarl.algorithms.VdnConfig
  delay_value: true
  loss_function: "l2"

# IQL Configuration
algorithm:
  _target_: benchmarl.algorithms.IqlConfig
  delay_value: false
  loss_function: "l1"
```

### Action Space Compatibility

All value-based algorithms have the following constraints:

| Method | Returns |
|--------|---------|
| `supports_continuous_actions()` | `False` |
| `supports_discrete_actions()` | `True` |
| `on_policy()` | `False` |

**Sources:** [benchmarl/algorithms/iql.py:188-198](), [benchmarl/algorithms/vdn.py:203-213](), [benchmarl/algorithms/qmix.py:224-234]()

## Testing and Validation

The algorithms are extensively tested across different environments and configurations:

### Test Coverage

| Test Category | Algorithms Tested | Purpose |
|---------------|------------------|---------|
| `test_all_algos` | All value-based | Compatibility with all environments |
| `test_gnn` | IQL, QMIX | Graph neural network support |
| `test_gru` / `test_lstm` | All | Recurrent model support |
| `test_reloading_trainer` | All | Checkpoint/reload functionality |

**Sources:** [test/test_vmas.py:29-55](), [test/test_pettingzoo.py:31-69](), [test/test_vmas.py:94-114](), [test/test_vmas.py:170-186]()

---

# Page: Environments

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [benchmarl/environments/common.py](benchmarl/environments/common.py)
- [benchmarl/models/__init__.py](benchmarl/models/__init__.py)
- [docs/source/concepts/components.rst](docs/source/concepts/components.rst)
- [docs/source/usage/notebooks.rst](docs/source/usage/notebooks.rst)
- [test/test_task.py](test/test_task.py)

</details>



This document covers BenchMARL's environment system, which provides a unified interface for integrating multiple multi-agent reinforcement learning environments. The environment system enables standardized benchmarking across different MARL scenarios through the `TaskClass` and `Task` abstractions. For information about algorithms that train on these environments, see [Algorithms](#4). For model architectures used with environments, see [Models](#6).

## Environment System Architecture

The BenchMARL environment system provides a two-layer abstraction that separates environment definitions from task configurations, enabling reproducible benchmarking across diverse MARL scenarios.

```mermaid
graph TB
    subgraph "Core Abstractions"
        TaskEnum["Task Enum<br/>VMAS.BALANCE, SMAC.3M_VS_3Z"]
        TaskClass["TaskClass<br/>Environment Interface"]
        TaskConfig["TaskConfig<br/>Task Parameters"]
    end
    
    subgraph "Environment Creation"
        get_env_fun["get_env_fun()<br/>TorchRL Environment Factory"]
        EnvBase["torchrl.EnvBase<br/>Vectorized Environment"]
        Transforms["Environment Transforms<br/>RewardSum, etc."]
    end
    
    subgraph "Environment Specifications"
        obs_spec["observation_spec()<br/>Agent Perceptions"]
        action_spec["action_spec()<br/>Action Spaces"]
        state_spec["state_spec()<br/>Global State"]
        group_map["group_map()<br/>Agent Groupings"]
        action_mask["action_mask_spec()<br/>Valid Actions"]
    end
    
    subgraph "Environment Properties"
        supports_cont["supports_continuous_actions()"]
        supports_disc["supports_discrete_actions()"]
        max_steps["max_steps()"]
        has_render["has_render()"]
    end
    
    TaskEnum --> TaskClass
    TaskConfig --> TaskClass
    TaskClass --> get_env_fun
    get_env_fun --> EnvBase
    EnvBase --> Transforms
    
    TaskClass --> obs_spec
    TaskClass --> action_spec
    TaskClass --> state_spec
    TaskClass --> group_map
    TaskClass --> action_mask
    
    TaskClass --> supports_cont
    TaskClass --> supports_disc
    TaskClass --> max_steps
    TaskClass --> has_render
```

The `TaskClass` serves as the primary interface, implementing abstract methods that define how environments are created and configured. Each environment type inherits from `TaskClass` and implements environment-specific logic. The `Task` enum provides a catalog of available scenarios within each environment.

Sources: [benchmarl/environments/common.py:57-328](), [docs/source/concepts/components.rst:71-96]()

## Supported Environment Ecosystems

BenchMARL integrates five major multi-agent environment ecosystems, each providing different types of scenarios and capabilities:

```mermaid
graph TB
    subgraph "VMAS Ecosystem"
        VMAS_ENV["VmasTask<br/>27 Scenarios"]
        VMAS_PROPS["Vectorized: Yes<br/>Global State: No<br/>Actions: Continuous + Discrete<br/>Cooperation: Mixed"]
    end
    
    subgraph "SMACv2 Ecosystem"
        SMAC_ENV["Smacv2Task<br/>15 Combat Scenarios"]
        SMAC_PROPS["Vectorized: No<br/>Global State: Yes<br/>Actions: Discrete<br/>Cooperation: Cooperative"]
    end
    
    subgraph "PettingZoo Ecosystem"
        PETTING_ENV["PettingZooTask<br/>10 Classic Games"]
        PETTING_PROPS["Vectorized: No<br/>Global State: Mixed<br/>Actions: Continuous + Discrete<br/>Cooperation: Mixed"]
    end
    
    subgraph "MeltingPot Ecosystem"
        MELTING_ENV["MeltingPotTask<br/>49 Social Scenarios"]
        MELTING_PROPS["Vectorized: No<br/>Global State: Yes<br/>Actions: Discrete<br/>Cooperation: Mixed"]
    end
    
    subgraph "MAgent2 Ecosystem"
        MAGENT_ENV["MAgentTask<br/>1 Large-Scale Scenario"]
        MAGENT_PROPS["Vectorized: No<br/>Global State: Yes<br/>Actions: Discrete<br/>Cooperation: Group-based"]
    end
    
    VMAS_ENV --> VMAS_PROPS
    SMAC_ENV --> SMAC_PROPS
    PETTING_ENV --> PETTING_PROPS
    MELTING_ENV --> MELTING_PROPS
    MAGENT_ENV --> MAGENT_PROPS
```

### Environment Characteristics Comparison

| Environment | Tasks | Vectorized | Global State | Reward Function | Action Space | Cooperation Type |
|-------------|-------|------------|--------------|-----------------|--------------|------------------|
| **VMAS** | 27 | Yes | No | Shared + Independent + Global | Continuous + Discrete | Cooperative + Competitive |
| **SMACv2** | 15 | No | Yes | Global | Discrete | Cooperative |
| **PettingZoo** | 10 | No | Mixed | Shared + Independent | Continuous + Discrete | Cooperative + Competitive |
| **MeltingPot** | 49 | No | Yes | Independent | Discrete | Cooperative + Competitive |
| **MAgent2** | 1 | No | Yes | Global in groups | Discrete | Cooperative + Competitive |

Sources: [README.md:250-260](), [docs/source/concepts/components.rst:81-95]()

## Task Configuration System

The task configuration system uses a combination of YAML files and Python dataclasses to define environment parameters while maintaining type safety and reproducibility.

```mermaid
graph LR
    subgraph "Configuration Sources"
        YAML["YAML Config Files<br/>benchmarl/conf/task/"]
        Dataclass["TaskConfig Dataclass<br/>Type Validation"]
        Override["Runtime Overrides<br/>Hydra Parameters"]
    end
    
    subgraph "Loading Process"
        get_from_yaml["Task.get_from_yaml()"]
        type_check["_type_check_task_config()"]
        task_instance["TaskClass Instance"]
    end
    
    subgraph "Task Usage"
        get_task["Task.get_task()"]
        experiment["Experiment Integration"]
        env_creation["Environment Creation"]
    end
    
    YAML --> get_from_yaml
    Dataclass --> type_check
    Override --> type_check
    get_from_yaml --> type_check
    type_check --> task_instance
    task_instance --> get_task
    get_task --> experiment
    experiment --> env_creation
```

### Configuration Loading Patterns

Tasks can be loaded and configured in multiple ways:

**From YAML (Recommended for Reproducibility):**
```python
# Load default configuration
task = VmasTask.BALANCE.get_from_yaml()

# Load from custom path
task = VmasTask.BALANCE.get_from_yaml(path="/custom/config.yaml")
```

**With Custom Configuration:**
```python
# Override specific parameters
task = VmasTask.BALANCE.get_task(config={"n_agents": 4, "lidar_range": 0.3})
```

**Via Hydra Overrides:**
```bash
python benchmarl/run.py task=vmas/balance task.n_agents=4
```

Sources: [benchmarl/environments/common.py:368-416](), [README.md:390-406]()

## Environment Integration Patterns

BenchMARL environments follow consistent integration patterns that enable seamless switching between different MARL scenarios while maintaining algorithm compatibility.

```mermaid
graph TB
    subgraph "Environment Factory Pattern"
        task_class["TaskClass.get_env_fun()"]
        factory_func["Callable[[], EnvBase]"]
        torchrl_env["TorchRL Environment"]
    end
    
    subgraph "Specification System"
        obs_composite["Composite Observation Spec<br/>Per-group specifications"]
        action_composite["Composite Action Spec<br/>Per-group specifications"]
        state_optional["Optional State Spec<br/>Global state if available"]
        mask_optional["Optional Action Mask Spec<br/>Valid action constraints"]
    end
    
    subgraph "Transform Pipeline"
        reward_sum["RewardSum Transform<br/>Episodic reward tracking"]
        env_transforms["Environment Transforms<br/>Task-specific modifications"]
        replay_transforms["Replay Buffer Transforms<br/>Group-specific processing"]
    end
    
    subgraph "Integration Points"
        group_mapping["Agent Group Mapping<br/>Team/individual assignments"]
        render_callback["Render Callback<br/>Visualization support"]
        log_info["Logging Information<br/>Task-specific metrics"]
    end
    
    task_class --> factory_func
    factory_func --> torchrl_env
    
    torchrl_env --> obs_composite
    torchrl_env --> action_composite
    torchrl_env --> state_optional
    torchrl_env --> mask_optional
    
    torchrl_env --> reward_sum
    reward_sum --> env_transforms
    env_transforms --> replay_transforms
    
    torchrl_env --> group_mapping
    torchrl_env --> render_callback
    torchrl_env --> log_info
```

### Core Integration Methods

Each `TaskClass` implementation must provide these essential methods:

- **`get_env_fun()`**: Returns a factory function that creates a `torchrl.EnvBase` environment
- **`group_map()`**: Maps agent groups to individual agent names for parameter sharing
- **Specification Methods**: Define observation, action, state, and mask specifications
- **Support Methods**: Indicate compatibility with continuous/discrete actions
- **Utility Methods**: Provide max steps, rendering capability, and logging information

### Transform Integration

Environments can specify custom transforms at multiple levels:

- **Environment Transforms**: Applied to the environment itself via `get_env_transforms()`
- **Replay Buffer Transforms**: Applied per-group via `get_replay_buffer_transforms()`
- **Reward Transforms**: Standard `RewardSum` transform via `get_reward_sum_transform()`

Sources: [benchmarl/environments/common.py:80-315](), [benchmarl/environments/common.py:259-293]()

---

# Page: Environment System

# Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarl/environments/common.py](benchmarl/environments/common.py)
- [benchmarl/environments/pettingzoo/common.py](benchmarl/environments/pettingzoo/common.py)
- [benchmarl/environments/smacv2/common.py](benchmarl/environments/smacv2/common.py)
- [docs/source/modules/environments.rst](docs/source/modules/environments.rst)
- [test/test_task.py](test/test_task.py)

</details>



The Environment System provides a unified abstraction layer for integrating diverse multi-agent reinforcement learning environments into BenchMARL. This system standardizes environment interfaces, handles configuration management, and enables seamless switching between different environment ecosystems while maintaining consistent data specifications and training protocols.

For information about specific environment configurations and task parameters, see [Environment Configuration](#5.3). For details about supported environment ecosystems and their available tasks, see [Supported Environments](#5.2).

## Core Abstractions

The environment system is built around two primary abstractions that work together to provide a flexible and extensible framework:

### TaskClass Architecture

```mermaid
graph TB
    subgraph "TaskClass Abstract Interface"
        TC["TaskClass"]
        TC --> GEF["get_env_fun()"]
        TC --> SCA["supports_continuous_actions()"]
        TC --> SDA["supports_discrete_actions()"]
        TC --> MS["max_steps()"]
        TC --> HR["has_render()"]
        TC --> GM["group_map()"]
    end
    
    subgraph "Specification Methods"
        TC --> OS["observation_spec()"]
        TC --> AS["action_spec()"]
        TC --> SS["state_spec()"]
        TC --> IS["info_spec()"]
        TC --> AMS["action_mask_spec()"]
    end
    
    subgraph "Transform Methods"  
        TC --> GET["get_env_transforms()"]
        TC --> GRBT["get_replay_buffer_transforms()"]
        TC --> GRST["get_reward_sum_transform()"]
    end
    
    subgraph "Concrete Implementations"
        PZC["PettingZooClass"]
        SC["Smacv2Class"] 
        VC["VmasClass"]
        MPC["MeltingPotClass"]
        MAC["MAgentClass"]
    end
    
    TC --> PZC
    TC --> SC
    TC --> VC
    TC --> MPC
    TC --> MAC
```

The `TaskClass` serves as the core abstraction for environment implementations. Each environment ecosystem provides its own concrete `TaskClass` implementation that handles environment-specific logic while conforming to the unified interface.

Sources: [benchmarl/environments/common.py:57-329]()

### Task Enumeration System

```mermaid
graph TB
    subgraph "Task Enum Pattern"
        T["Task (Enum)"]
        T --> AC["associated_class()"]
        T --> GT["get_task()"]
        T --> GFY["get_from_yaml()"]
        T --> EN["env_name()"]
    end
    
    subgraph "Environment-Specific Tasks"
        PZT["PettingZooTask"]
        ST["Smacv2Task"]
        VT["VmasTask"]
        MPT["MeltingPotTask"]
        MT["MAgentTask"]
    end
    
    subgraph "Task Instances"
        PZT --> MW["MULTIWALKER"]
        PZT --> WW["WATERWORLD"]
        PZT --> SS["SIMPLE_SPREAD"]
        
        ST --> P5["PROTOSS_5_VS_5"]
        ST --> T10["TERRAN_10_VS_10"]
        ST --> Z20["ZERG_20_VS_20"]
    end
    
    T --> PZT
    T --> ST
    T --> VT
    T --> MPT
    T --> MT
```

The `Task` enum system provides a catalog of available tasks across all environments. Each task enum member can be converted to a configured `TaskClass` instance through the `get_task()` method.

Sources: [benchmarl/environments/common.py:330-417](), [benchmarl/environments/pettingzoo/common.py:145-162](), [benchmarl/environments/smacv2/common.py:97-119]()

## Environment Integration Pattern

The environment system follows a consistent integration pattern that transforms external environment libraries into the BenchMARL interface:

### Environment Creation Flow

```mermaid
flowchart TD
    subgraph "Configuration Phase"
        YC["YAML Config"] --> TC_INIT["TaskClass.__init__()"]
        TC_INIT --> CONFIG["self.config"]
        TC_INIT --> NAME["self.name"]
    end
    
    subgraph "Environment Factory"
        GEF["get_env_fun()"] --> EF["Environment Factory Function"]
        CONFIG --> GEF
        NAME --> GEF
        
        EF --> PZE["PettingZooEnv()"]
        EF --> SE["SMACv2Env()"]
        EF --> VE["VmasEnv()"]
    end
    
    subgraph "TorchRL Integration"
        PZE --> TORCHRL["TorchRL EnvBase"]
        SE --> TORCHRL
        VE --> TORCHRL
        
        TORCHRL --> SPEC_EXT["Spec Extraction"]
        SPEC_EXT --> OBS_SPEC["observation_spec()"]
        SPEC_EXT --> ACT_SPEC["action_spec()"]
        SPEC_EXT --> STATE_SPEC["state_spec()"]
    end
    
    subgraph "Transform Pipeline"
        GET_TRANSFORMS["get_env_transforms()"] --> TRANSFORM_LIST["List[Transform]"]
        GRST["get_reward_sum_transform()"] --> REWARD_SUM["RewardSum"]
        TRANSFORM_LIST --> FINAL_ENV["Final Environment"]
        REWARD_SUM --> FINAL_ENV
    end
    
    TORCHRL --> GET_TRANSFORMS
    TORCHRL --> GRST
```

The `get_env_fun()` method returns a factory function that creates properly configured TorchRL environments. This design enables lazy environment instantiation and supports vectorized environment creation.

Sources: [benchmarl/environments/common.py:80-104](), [benchmarl/environments/pettingzoo/common.py:19-37](), [benchmarl/environments/smacv2/common.py:20-30]()

## Data Specifications

The environment system provides comprehensive data specifications that define the structure and types of all environment data:

### Specification Types

| Specification Method | Purpose | Required | Data Structure |
|---------------------|---------|----------|----------------|
| `observation_spec()` | Agent perceptions | Yes | `Composite` with group-nested observations |
| `action_spec()` | Agent action spaces | Yes | `Composite` with group-nested actions |
| `state_spec()` | Global state information | Optional | `Composite` with single state entry |
| `info_spec()` | Auxiliary information | Optional | `Composite` with group-nested info |
| `action_mask_spec()` | Valid action indicators | Optional | `Composite` with group-nested masks |

```mermaid
graph TB
    subgraph "Specification Hierarchy"
        ENV["EnvBase"] --> FULL_SPEC["env.observation_spec"]
        
        FULL_SPEC --> OBS_EXTRACT["observation_spec()"]
        FULL_SPEC --> STATE_EXTRACT["state_spec()"]
        FULL_SPEC --> INFO_EXTRACT["info_spec()"]
        FULL_SPEC --> MASK_EXTRACT["action_mask_spec()"]
        
        ENV --> ACTION_FULL["env.full_action_spec"]
        ACTION_FULL --> ACTION_EXTRACT["action_spec()"]
    end
    
    subgraph "Group-Based Structure"
        OBS_EXTRACT --> GROUP_OBS["agents.observation"]
        STATE_EXTRACT --> GLOBAL_STATE["state"]
        INFO_EXTRACT --> GROUP_INFO["agents.info"]
        MASK_EXTRACT --> GROUP_MASK["agents.action_mask"]
        ACTION_EXTRACT --> GROUP_ACTION["agents.action"]
    end
```

The specification methods extract and filter relevant data from the underlying TorchRL environment's comprehensive specification, organizing it according to BenchMARL's group-based agent organization.

Sources: [benchmarl/environments/common.py:158-237](), [benchmarl/environments/pettingzoo/common.py:95-139](), [benchmarl/environments/smacv2/common.py:47-74]()

## Configuration Management

The environment system integrates with BenchMARL's Hydra-based configuration management to provide flexible task configuration:

### Configuration Loading Pipeline

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        YAML_FILE["YAML Config Files"]
        DICT_CONFIG["Dict Configuration"]
        DEFAULT_CONFIG["Default Parameters"]
    end
    
    subgraph "Loading Methods"
        YAML_FILE --> GFY["get_from_yaml()"]
        DICT_CONFIG --> GT["get_task(config=dict)"]
        DEFAULT_CONFIG --> GT_DEFAULT["get_task()"]
    end
    
    subgraph "Type Checking"
        GFY --> TYPE_CHECK["_type_check_task_config()"]
        GT --> TYPE_CHECK
        GT_DEFAULT --> TYPE_CHECK
        
        TYPE_CHECK --> GET_CLASS["_get_task_config_class()"]
        GET_CLASS --> DATACLASS_CHECK["TaskConfig Dataclass"]
        DATACLASS_CHECK --> VALIDATED_CONFIG["Validated Config"]
    end
    
    subgraph "Task Instantiation"
        VALIDATED_CONFIG --> TASK_CLASS_INIT["TaskClass(name, config)"]
        TASK_CLASS_INIT --> CONFIGURED_TASK["Configured TaskClass"]
    end
```

Configuration files are located in `benchmarl/conf/task/{environment}/{task_name}.yaml` and are automatically type-checked against dataclass definitions when available.

Sources: [benchmarl/environments/common.py:28-54](), [benchmarl/environments/common.py:392-416](), [test/test_task.py:15-53]()

## Environment Capabilities

The environment system exposes key capabilities through standardized methods:

### Action Space Support

```mermaid
graph LR
    subgraph "Action Space Query Methods"
        SCA["supports_continuous_actions()"] --> CONT_BOOL["bool"]
        SDA["supports_discrete_actions()"] --> DISC_BOOL["bool"]
    end
    
    subgraph "Environment Categories"
        CONT_ONLY["Continuous Only"]
        DISC_ONLY["Discrete Only"] 
        BOTH["Both Supported"]
        
        CONT_ONLY --> EXAMPLES1["MADDPG/IDDPG environments"]
        DISC_ONLY --> EXAMPLES2["SMACv2, QMIX environments"]
        BOTH --> EXAMPLES3["PettingZoo MPE environments"]
    end
    
    SCA --> CONT_ONLY
    SCA --> BOTH
    SDA --> DISC_ONLY
    SDA --> BOTH
```

Action space support is determined by the underlying environment library and task-specific constraints. The `continuous_actions` parameter in `get_env_fun()` allows algorithms to request their preferred action space when both are supported.

Sources: [benchmarl/environments/common.py:106-120](), [benchmarl/environments/pettingzoo/common.py:39-69](), [benchmarl/environments/smacv2/common.py:32-36]()

### Environment Properties

```mermaid
graph TB
    subgraph "Core Properties"
        MS["max_steps(env)"] --> MAX_STEPS["int: Episode length limit"]
        HR["has_render(env)"] --> RENDER_SUPPORT["bool: Visual rendering capability"]
        GM["group_map(env)"] --> GROUP_MAPPING["Dict[str, List[str]]: Agent grouping"]
    end
    
    subgraph "Utility Methods"
        LOG_INFO["log_info(batch)"] --> METRICS["Dict[str, float]: Custom metrics"]
        RENDER_CB["render_callback()"] --> PIXELS["Tensor: RGB array"]
    end
    
    subgraph "Environment Context"
        ENV_INSTANCE["EnvBase instance"] --> MS
        ENV_INSTANCE --> HR
        ENV_INSTANCE --> GM
        
        BATCH_DATA["TensorDictBase batch"] --> LOG_INFO
        RENDER_DATA["Environment + Data"] --> RENDER_CB
    end
```

These methods provide runtime information about environment capabilities and extract environment-specific metrics during training.

Sources: [benchmarl/environments/common.py:123-155](), [benchmarl/environments/common.py:247-257](), [benchmarl/environments/common.py:295-316]()

## Transform System

The environment system supports customizable transform pipelines for preprocessing environment data:

### Transform Integration Points

```mermaid
graph TB
    subgraph "Environment Transforms"
        GET["get_env_transforms(env)"] --> ENV_TRANSFORMS["List[Transform]"]
        ENV_TRANSFORMS --> TORCHRL_ENV["Applied to TorchRL Environment"]
    end
    
    subgraph "Replay Buffer Transforms"
        GRBT["get_replay_buffer_transforms(env, group)"] --> RB_TRANSFORMS["List[Transform]"]
        RB_TRANSFORMS --> REPLAY_BUFFER["Applied to ReplayBuffer"]
    end
    
    subgraph "Reward Processing"
        GRST["get_reward_sum_transform(env)"] --> REWARD_SUM["RewardSum Transform"]
        REWARD_SUM --> TORCHRL_ENV
    end
    
    subgraph "Default Implementations"
        GET --> EMPTY_LIST1["[] (default)"]
        GRBT --> EMPTY_LIST2["[] (default)"]
        GRST --> DEFAULT_REWARD["RewardSum with reset_keys"]
    end
```

Transform methods allow environment-specific preprocessing while maintaining the standard interface. The default implementations provide sensible baselines that can be overridden for specialized requirements.

Sources: [benchmarl/environments/common.py:259-294]()

---

# Page: Supported Environments

# Supported Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarl/environments/pettingzoo/common.py](benchmarl/environments/pettingzoo/common.py)
- [benchmarl/environments/smacv2/common.py](benchmarl/environments/smacv2/common.py)
- [docs/source/modules/environments.rst](docs/source/modules/environments.rst)
- [docs/source/usage/installation.rst](docs/source/usage/installation.rst)
- [test/test_magent.py](test/test_magent.py)
- [test/utils.py](test/utils.py)

</details>



This page provides an overview of the multi-agent environments supported by BenchMARL and their specific task configurations. For information about the environment system architecture and integration patterns, see [Environment System](#5.1). For details on configuring environments and creating custom tasks, see [Environment Configuration](#5.3).

BenchMARL supports five major multi-agent environment ecosystems, each offering different types of multi-agent scenarios and challenges. Each environment is integrated through a common abstraction layer that provides consistent interfaces for training algorithms across different platforms.

## Environment Overview

BenchMARL currently supports 102 total tasks across five environment ecosystems:

| Environment | Tasks | Action Types | Installation | Key Features |
|-------------|-------|--------------|--------------|--------------|
| VMAS | 27 | Continuous/Discrete | `pip install vmas` | Vectorized simulation, high performance |
| PettingZoo | 10 | Continuous/Discrete | `pip install "pettingzoo[all]"` | Classic multi-agent games |
| MeltingPot | 49 | Discrete | `pip install "dm-meltingpot"` | Social dynamics, large-scale interactions |
| SMACv2 | 15 | Discrete | Custom installation | StarCraft II combat scenarios |
| MAgent2 | 1 | Discrete | `pip install git+https://github.com/Farama-Foundation/MAgent2` | Large-scale competitive scenarios |

Sources: [docs/source/usage/installation.rst:48-98](), [benchmarl/environments/pettingzoo/common.py:39-69](), [benchmarl/environments/smacv2/common.py:32-36]()

## Environment Integration Architecture

```mermaid
graph TB
    subgraph "BenchMARL Environment System"
        TASK["Task Enum<br/>Task Catalog"]
        TASKCLASS["TaskClass<br/>Environment Interface"]
        
        TASK --> TASKCLASS
    end
    
    subgraph "Environment Implementations"
        VMAS_CLASS["VmasClass"]
        PETTING_CLASS["PettingZooClass"]
        SMAC_CLASS["Smacv2Class"]
        MELTING_CLASS["MeltingPotClass"]
        MAGENT_CLASS["MAgentClass"]
        
        VMAS_TASK["VmasTask"]
        PETTING_TASK["PettingZooTask"]
        SMAC_TASK["Smacv2Task"]
        MELTING_TASK["MeltingPotTask"]
        MAGENT_TASK["MAgentTask"]
    end
    
    subgraph "External Environment Libraries"
        VMAS_LIB["VMAS Library<br/>Vectorized Multi-Agent Simulator"]
        PETTING_LIB["PettingZoo Library<br/>Multi-Agent RL Library"]
        SMAC_LIB["SMACv2 Library<br/>StarCraft Multi-Agent Challenge"]
        MELTING_LIB["MeltingPot Library<br/>DeepMind Social Environments"]
        MAGENT_LIB["MAgent2 Library<br/>Large-Scale Multi-Agent"]
    end
    
    TASKCLASS --> VMAS_CLASS
    TASKCLASS --> PETTING_CLASS
    TASKCLASS --> SMAC_CLASS
    TASKCLASS --> MELTING_CLASS
    TASKCLASS --> MAGENT_CLASS
    
    TASK --> VMAS_TASK
    TASK --> PETTING_TASK
    TASK --> SMAC_TASK
    TASK --> MELTING_TASK
    TASK --> MAGENT_TASK
    
    VMAS_CLASS --> VMAS_LIB
    PETTING_CLASS --> PETTING_LIB
    SMAC_CLASS --> SMAC_LIB
    MELTING_CLASS --> MELTING_LIB
    MAGENT_CLASS --> MAGENT_LIB
```

Sources: [benchmarl/environments/common.py](), [benchmarl/environments/pettingzoo/common.py:18-43](), [benchmarl/environments/smacv2/common.py:19-95]()

## VMAS (Vectorized Multi-Agent Simulator)

VMAS provides 27 high-performance vectorized multi-agent scenarios with both continuous and discrete action support. The environments are designed for efficient parallel execution and include both competitive and cooperative scenarios.

### Key Features
- **High Performance**: Vectorized implementation for fast simulation
- **Action Types**: Both continuous and discrete actions supported
- **Rendering**: Full rendering support for visualization
- **Global State**: Centralized state information available

### Installation
```bash
pip install vmas
```

Sources: [docs/source/usage/installation.rst:53-59]()

## PettingZoo

PettingZoo provides 10 classic multi-agent reinforcement learning environments including both competitive and cooperative scenarios from the Multi-Agent Particle Environment (MPE) suite.

### Supported Tasks

```mermaid
graph LR
    subgraph "Cooperative Tasks"
        SIMPLE_SPREAD["SIMPLE_SPREAD<br/>Coordination"]
        SIMPLE_REFERENCE["SIMPLE_REFERENCE<br/>Communication"]
        SIMPLE_SPEAKER_LISTENER["SIMPLE_SPEAKER_LISTENER<br/>Language"]
    end
    
    subgraph "Competitive Tasks"
        SIMPLE_TAG["SIMPLE_TAG<br/>Pursuit-Evasion"]
        SIMPLE_ADVERSARY["SIMPLE_ADVERSARY<br/>Adversarial"]
        SIMPLE_PUSH["SIMPLE_PUSH<br/>Physical"]
    end
    
    subgraph "Mixed Tasks"
        SIMPLE_CRYPTO["SIMPLE_CRYPTO<br/>Cryptography"]
        SIMPLE_WORLD_COMM["SIMPLE_WORLD_COMM<br/>Communication"]
        MULTIWALKER["MULTIWALKER<br/>Locomotion"]
        WATERWORLD["WATERWORLD<br/>Continuous Control"]
    end
```

### Action Type Support

| Task | Continuous Actions | Discrete Actions | Global State |
|------|-------------------|------------------|--------------|
| `MULTIWALKER` | ✓ | ✗ | ✗ |
| `WATERWORLD` | ✓ | ✗ | ✗ |
| `SIMPLE_TAG` | ✓ | ✓ | ✓ |
| `SIMPLE_ADVERSARY` | ✓ | ✓ | ✓ |
| `SIMPLE_CRYPTO` | ✓ | ✓ | ✓ |
| `SIMPLE_PUSH` | ✓ | ✓ | ✓ |
| `SIMPLE_REFERENCE` | ✓ | ✓ | ✓ |
| `SIMPLE_SPEAKER_LISTENER` | ✓ | ✓ | ✓ |
| `SIMPLE_SPREAD` | ✓ | ✓ | ✓ |
| `SIMPLE_WORLD_COMM` | ✓ | ✓ | ✓ |

### Installation
```bash
pip install "pettingzoo[all]"
```

Sources: [benchmarl/environments/pettingzoo/common.py:39-84](), [docs/source/usage/installation.rst:61-68]()

## SMACv2 (StarCraft Multi-Agent Challenge v2)

SMACv2 provides 15 StarCraft II based combat scenarios with varying difficulty levels and unit compositions. All scenarios support only discrete actions and include rich game state information.

### Task Categories

```mermaid
graph TB
    subgraph "Protoss Units"
        PROTOSS_5_VS_5["PROTOSS_5_VS_5<br/>Small Scale"]
        PROTOSS_10_VS_10["PROTOSS_10_VS_10<br/>Medium Scale"]
        PROTOSS_10_VS_11["PROTOSS_10_VS_11<br/>Asymmetric"]
        PROTOSS_20_VS_20["PROTOSS_20_VS_20<br/>Large Scale"]
        PROTOSS_20_VS_23["PROTOSS_20_VS_23<br/>Hard Asymmetric"]
    end
    
    subgraph "Terran Units"
        TERRAN_5_VS_5["TERRAN_5_VS_5<br/>Small Scale"]
        TERRAN_10_VS_10["TERRAN_10_VS_10<br/>Medium Scale"]
        TERRAN_10_VS_11["TERRAN_10_VS_11<br/>Asymmetric"]
        TERRAN_20_VS_20["TERRAN_20_VS_20<br/>Large Scale"]
        TERRAN_20_VS_23["TERRAN_20_VS_23<br/>Hard Asymmetric"]
    end
    
    subgraph "Zerg Units"
        ZERG_5_VS_5["ZERG_5_VS_5<br/>Small Scale"]
        ZERG_10_VS_10["ZERG_10_VS_10<br/>Medium Scale"]
        ZERG_10_VS_11["ZERG_10_VS_11<br/>Asymmetric"]
        ZERG_20_VS_20["ZERG_20_VS_20<br/>Large Scale"]
        ZERG_20_VS_23["ZERG_20_VS_23<br/>Hard Asymmetric"]
    end
```

### Key Features
- **Action Type**: Discrete actions only
- **Global State**: Full battlefield state available
- **Action Masking**: Invalid actions are masked
- **Metrics**: Win rate and episode limit tracking
- **Rendering**: Visual rendering support

### Installation
SMACv2 requires custom installation following the environment repository instructions:

```bash
# Follow instructions at: https://github.com/oxwhirl/smacv2
```

Sources: [benchmarl/environments/smacv2/common.py:97-118](), [docs/source/usage/installation.rst:80-88]()

## MeltingPot

MeltingPot provides 49 environments focused on social dynamics and multi-agent interactions in complex scenarios. These environments emphasize emergent social behaviors and large-scale coordination.

### Key Features
- **Action Type**: Discrete actions only
- **Scale**: Support for large numbers of agents
- **Social Dynamics**: Environments designed for studying social behaviors
- **Complexity**: Rich interaction patterns and emergent behaviors

### Installation
```bash
pip install "dm-meltingpot"
```

Sources: [docs/source/usage/installation.rst:70-77]()

## MAgent2

MAgent2 provides large-scale multi-agent competitive scenarios with support for hundreds of agents in adversarial settings.

### Supported Task

| Task | Description | Action Type | Scale |
|------|-------------|-------------|-------|
| `ADVERSARIAL_PURSUIT` | Large-scale pursuit-evasion game | Discrete | 100+ agents |

### Key Features
- **Large Scale**: Support for hundreds of agents
- **Action Type**: Discrete actions only
- **Competitive**: Adversarial scenarios
- **Performance**: Optimized for large-scale simulation

### Installation
```bash
pip install git+https://github.com/Farama-Foundation/MAgent2
```

Sources: [test/test_magent.py:28](), [docs/source/usage/installation.rst:90-97]()

## Environment Capabilities Comparison

```mermaid
graph TB
    subgraph "Action Space Support"
        CONT["Continuous Actions<br/>VMAS, PettingZoo"]
        DISC["Discrete Actions<br/>All Environments"]
        BOTH["Both Supported<br/>VMAS, PettingZoo"]
    end
    
    subgraph "State Information"
        GLOBAL["Global State<br/>PettingZoo, SMACv2"]
        LOCAL["Local Observations<br/>All Environments"]
        MASK["Action Masking<br/>PettingZoo, SMACv2"]
    end
    
    subgraph "Rendering Support"
        RENDER["Visual Rendering<br/>All Environments"]
        VIDEO["Video Export<br/>All Environments"]
    end
    
    subgraph "Scale Characteristics"
        SMALL["Small Scale<br/>2-10 agents<br/>PettingZoo, VMAS"]
        MEDIUM["Medium Scale<br/>10-20 agents<br/>SMACv2"]
        LARGE["Large Scale<br/>50+ agents<br/>MeltingPot, MAgent2"]
    end
```

## Common Interface Methods

All environment classes implement the `TaskClass` interface with these key methods:

- `get_env_fun()`: Creates environment factory function
- `supports_continuous_actions()`: Returns action space support
- `supports_discrete_actions()`: Returns action space support  
- `has_state()`: Returns global state availability
- `has_render()`: Returns rendering capability
- `max_steps()`: Returns episode length
- `group_map()`: Returns agent grouping
- `observation_spec()`: Returns observation specification
- `action_spec()`: Returns action specification
- `state_spec()`: Returns global state specification

Sources: [benchmarl/environments/pettingzoo/common.py:19-143](), [benchmarl/environments/smacv2/common.py:19-95]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarl/conf/task/vmas/dispersion.yaml](benchmarl/conf/task/vmas/dispersion.yaml)
- [benchmarl/conf/task/vmas/flocking.yaml](benchmarl/conf/task/vmas/flocking.yaml)
- [benchmarl/environments/vmas/dispersion.py](benchmarl/environments/vmas/dispersion.py)
- [benchmarl/environments/vmas/flocking.py](benchmarl/environments/vmas/flocking.py)
- [benchmarl/hydra_config.py](benchmarl/hydra_config.py)
- [examples/extending/task/README.md](examples/extending/task/README.md)
- [examples/extending/task/environments/customenv/common.py](examples/extending/task/environments/customenv/common.py)

</details>



This document explains how to configure tasks and environments in BenchMARL, including YAML configuration files, schema validation, and creating custom task configurations. For information about the general environment system architecture, see [Environment System](#5.1). For details about supported environments and their specific tasks, see [Supported Environments](#5.2).

## Configuration System Overview

BenchMARL uses a hierarchical configuration system built on Hydra that allows flexible task parameter specification through YAML files with optional Python dataclass schema validation. Task configurations define environment-specific parameters that are passed to the underlying environment constructors.

```mermaid
graph TB
    subgraph "Configuration Sources"
        YAML["YAML Config Files<br/>benchmarl/conf/task/env_name/"]
        SCHEMA["Python DataClass Schemas<br/>benchmarl/environments/env_name/"]
        DEFAULTS["Hydra Defaults<br/>Schema References"]
    end
    
    subgraph "Hydra Processing"
        HYDRA_LOAD["hydra.compose()"]
        HYDRA_VALIDATE["Schema Validation"]
        HYDRA_COMPOSE["Config Composition"]
    end
    
    subgraph "BenchMARL Loading"
        LOAD_FUNC["load_task_config_from_hydra()"]
        TYPE_CHECK["_type_check_task_config()"]
        REGISTRY["task_config_registry"]
        TASK_CLASS["TaskClass.get_task()"]
    end
    
    YAML --> HYDRA_LOAD
    SCHEMA --> HYDRA_VALIDATE
    DEFAULTS --> HYDRA_COMPOSE
    
    HYDRA_LOAD --> LOAD_FUNC
    HYDRA_VALIDATE --> LOAD_FUNC
    HYDRA_COMPOSE --> LOAD_FUNC
    
    LOAD_FUNC --> TYPE_CHECK
    TYPE_CHECK --> REGISTRY
    REGISTRY --> TASK_CLASS
```

*Sources: [benchmarl/hydra_config.py:63-82](), [benchmarl/environments/common.py](), [examples/extending/task/README.md:1-51]()*

## YAML Configuration Files

Task configuration files are organized in the `benchmarl/conf/task/` directory structure, with subdirectories for each environment type. Each YAML file defines parameters specific to a particular task variant.

### Configuration File Structure

YAML configuration files follow a standard structure with optional schema references and parameter definitions:

```yaml
defaults:
  - environment_taskname_config  # Optional schema reference
  - _self_

# Task-specific parameters
max_steps: 100
n_agents: 4
parameter_name: value
```

### VMAS Configuration Examples

| Task | Configuration File | Key Parameters |
|------|-------------------|----------------|
| Dispersion | `vmas/dispersion.yaml` | `max_steps`, `n_agents`, `n_food`, `share_reward`, `food_radius` |
| Flocking | `vmas/flocking.yaml` | `max_steps`, `n_agents`, `n_obstacles`, `collision_reward` |

The dispersion task configuration demonstrates typical parameter specification:

*Sources: [benchmarl/conf/task/vmas/dispersion.yaml:1-13](), [benchmarl/conf/task/vmas/flocking.yaml:1-10]()*

## Schema Validation with DataClasses

BenchMARL supports optional Python dataclass schemas that provide type checking and validation for task configurations. These schemas are defined in environment-specific modules and referenced through Hydra defaults.

### DataClass Schema Definition

Task configuration schemas use the `@dataclass` decorator with `MISSING` sentinel values to indicate required parameters:

```python
from dataclasses import dataclass, MISSING

@dataclass
class TaskConfig:
    max_steps: int = MISSING
    n_agents: int = MISSING
    parameter_name: type = MISSING
```

### Schema Integration

Schema validation is integrated through Hydra's defaults system by referencing the schema in the YAML configuration:

```mermaid
graph LR
    subgraph "YAML Config"
        DEFAULTS["defaults:<br/>- vmas_dispersion_config<br/>- _self_"]
        PARAMS["Task Parameters<br/>max_steps: 100<br/>n_agents: 4"]
    end
    
    subgraph "Python Schema"
        DATACLASS["@dataclass<br/>class TaskConfig"]
        FIELDS["max_steps: int = MISSING<br/>n_agents: int = MISSING"]
    end
    
    subgraph "Validation Process"
        HYDRA_CHECK["Hydra Schema Validation"]
        TYPE_CHECK["_type_check_task_config()"]
    end
    
    DEFAULTS --> HYDRA_CHECK
    DATACLASS --> HYDRA_CHECK
    PARAMS --> TYPE_CHECK
    FIELDS --> TYPE_CHECK
```

*Sources: [benchmarl/environments/vmas/dispersion.py:10-18](), [benchmarl/environments/vmas/flocking.py:10-16](), [benchmarl/conf/task/vmas/dispersion.yaml:1-3]()*

## Loading and Composition Process

The configuration loading process involves several stages that transform YAML configurations into TaskClass instances ready for environment creation.

### Configuration Loading Flow

```mermaid
graph TD
    subgraph "Input Processing"
        TASK_NAME["task_name: 'vmas/dispersion'"]
        CFG_DICT["Hydra DictConfig"]
    end
    
    subgraph "Hydra Processing"
        SPLIT["environment_name, inner_task_name = task_name.split('/')"]
        TO_OBJECT["OmegaConf.to_object(cfg)"]
        DATACLASS_CHECK["is_dataclass(cfg_dict_checked)"]
    end
    
    subgraph "Validation"
        TYPE_CHECK["_type_check_task_config(environment_name, inner_task_name, cfg_dict_checked)"]
        WARNING["Configuration Warning System"]
    end
    
    subgraph "Task Creation"
        REGISTRY_LOOKUP["task_config_registry[task_name]"]
        GET_TASK["TaskClass.get_task(cfg_dict_checked)"]
        TASK_INSTANCE["TaskClass Instance"]
    end
    
    TASK_NAME --> SPLIT
    CFG_DICT --> TO_OBJECT
    
    SPLIT --> TYPE_CHECK
    TO_OBJECT --> DATACLASS_CHECK
    DATACLASS_CHECK --> TYPE_CHECK
    
    TYPE_CHECK --> WARNING
    TYPE_CHECK --> REGISTRY_LOOKUP
    
    REGISTRY_LOOKUP --> GET_TASK
    GET_TASK --> TASK_INSTANCE
```

The `load_task_config_from_hydra` function orchestrates this process, handling task name parsing, configuration conversion, and registry lookup.

*Sources: [benchmarl/hydra_config.py:63-82](), [benchmarl/environments/common.py]()*

## Creating Custom Task Configurations

BenchMARL provides a systematic approach for creating custom task configurations, supporting both new environments and additional tasks within existing environments.

### Custom Environment Configuration Steps

1. **Define Task Enumeration and TaskClass**
   - Create `CustomEnvTask` enum with task entries
   - Implement `CustomEnvClass` with required abstract methods

2. **Create Configuration Directory Structure**
   - Create `conf/task/customenv/` directory
   - Add YAML files for each task variant

3. **Optional Schema Definition**
   - Create Python dataclass schemas in `benchmarl/environments/customenv/`
   - Reference schemas in YAML defaults section

4. **Register with BenchMARL**
   - Add `CustomEnvTask` to `benchmarl.environments.tasks` list
   - Place implementation files in appropriate directories

### Custom TaskClass Configuration Interface

The `CustomEnvClass` must implement configuration handling through the constructor parameter system:

```python
def get_env_fun(self, ...):
    return lambda: YourTorchRLEnvConstructor(
        scenario=self.name.lower(),
        **self.config,  # Pass loaded YAML config
    )
```

This pattern allows YAML configuration parameters to be directly passed to the underlying environment constructor.

*Sources: [examples/extending/task/environments/customenv/common.py:31-47](), [examples/extending/task/README.md:9-46]()*

## Advanced Configuration Features

### Configuration Composition

BenchMARL leverages Hydra's configuration composition capabilities to support complex configuration scenarios including overrides, parameter sweeps, and multi-run experiments.

### Environment-Specific Parameter Validation

The `_type_check_task_config` function provides environment-specific validation warnings for configuration parameters, helping users identify potential configuration issues before environment creation.

### Runtime Configuration Access

Task configurations are accessible at runtime through the `TaskClass.config` attribute, enabling dynamic parameter access and environment customization based on loaded configuration values.

*Sources: [benchmarl/hydra_config.py:78-80](), [benchmarl/environments/common.py]()*

---

# Page: Models

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarl/conf/model/layers/gnn.yaml](benchmarl/conf/model/layers/gnn.yaml)
- [benchmarl/conf/model/layers/mlp.yaml](benchmarl/conf/model/layers/mlp.yaml)
- [benchmarl/models/cnn.py](benchmarl/models/cnn.py)
- [benchmarl/models/common.py](benchmarl/models/common.py)
- [benchmarl/models/gnn.py](benchmarl/models/gnn.py)
- [benchmarl/models/mlp.py](benchmarl/models/mlp.py)
- [test/test_models.py](test/test_models.py)

</details>



Models in BenchMARL provide neural network architectures for multi-agent reinforcement learning algorithms. The model system handles the complexities of multi-agent scenarios including parameter sharing, centralized vs decentralized execution, and various input/output configurations. Models are configurable components that can be composed into sequences and support both policy networks and critic networks.

For information about how models integrate with algorithms, see [Algorithms](#4). For environment-specific model requirements, see [Environments](#5).

## Model System Architecture

BenchMARL's model system is built around a core abstraction that separates model configuration from model instantiation, enabling flexible composition and parameter sharing strategies.

```mermaid
graph TB
    subgraph "Core Abstractions"
        Model["Model<br/>(Abstract Base)"]
        ModelConfig["ModelConfig<br/>(Abstract Base)"]
        SequenceModel["SequenceModel<br/>(Composite)"]
        SequenceModelConfig["SequenceModelConfig<br/>(Composite)"]
    end
    
    subgraph "Concrete Models"
        Mlp["Mlp<br/>(benchmarl.models.mlp)"]
        Cnn["Cnn<br/>(benchmarl.models.cnn)"]
        Gnn["Gnn<br/>(benchmarl.models.gnn)"]
        Rnn["Rnn/Lstm/Gru<br/>(benchmarl.models.rnn)"]
        DeepSets["DeepSets<br/>(benchmarl.models.deepsets)"]
    end
    
    subgraph "Configuration Layer"
        MlpConfig["MlpConfig"]
        CnnConfig["CnnConfig"]
        GnnConfig["GnnConfig"]
        RnnConfig["RnnConfig/LstmConfig/GruConfig"]
        DeepSetsConfig["DeepSetsConfig"]
    end
    
    subgraph "Registry System"
        model_config_registry["model_config_registry<br/>(Global Registry)"]
        YAML["YAML Config Files<br/>(/conf/model/layers/)"]
    end
    
    ModelConfig --> Model
    SequenceModelConfig --> SequenceModel
    
    MlpConfig --> Mlp
    CnnConfig --> Cnn
    GnnConfig --> Gnn
    RnnConfig --> Rnn
    DeepSetsConfig --> DeepSets
    
    MlpConfig --> ModelConfig
    CnnConfig --> ModelConfig
    GnnConfig --> ModelConfig
    RnnConfig --> ModelConfig
    DeepSetsConfig --> ModelConfig
    
    model_config_registry --> MlpConfig
    model_config_registry --> CnnConfig
    model_config_registry --> GnnConfig
    model_config_registry --> RnnConfig
    model_config_registry --> DeepSetsConfig
    
    YAML --> model_config_registry
    
    SequenceModel --> Model
    SequenceModel --> Model
    SequenceModel --> Model
```

The `Model` class serves as the foundation for all neural network architectures in BenchMARL. Each model is instantiated per agent group and processes inputs for all agents in that group simultaneously.

**Key Model Properties:**
- `input_spec`: Defines the expected input tensor specifications
- `output_spec`: Defines the expected output tensor specifications  
- `agent_group`: The name of the agent group this model serves
- `n_agents`: Number of agents in the group
- `input_has_agent_dim`: Whether input tensors include an agent dimension
- `centralised`: Whether the model has full observability
- `share_params`: Whether to use shared parameters across agents

Sources: [benchmarl/models/common.py:50-205](), [test/test_models.py:22-81]()

## Multi-Agent Model Execution Patterns

BenchMARL models support different execution patterns based on centralization and parameter sharing strategies:

```mermaid
graph TD
    subgraph "Input Processing Patterns"
        AgentDim["input_has_agent_dim=True<br/>Shape: (batch, n_agents, features)"]
        GlobalDim["input_has_agent_dim=False<br/>Shape: (batch, features)"]
    end
    
    subgraph "Execution Strategies"
        Centralized["centralised=True<br/>Global Processing"]
        Decentralized["centralised=False<br/>Per-Agent Processing"]
    end
    
    subgraph "Parameter Strategies"
        Shared["share_params=True<br/>Single Parameter Set"]
        Independent["share_params=False<br/>Per-Agent Parameters"]
    end
    
    subgraph "Output Patterns"
        AgentOutput["output_has_agent_dim=True<br/>Shape: (batch, n_agents, out_features)"]
        GlobalOutput["output_has_agent_dim=False<br/>Shape: (batch, out_features)"]
    end
    
    AgentDim --> Centralized
    AgentDim --> Decentralized
    GlobalDim --> Centralized
    
    Centralized --> Shared
    Centralized --> Independent
    Decentralized --> Shared
    Decentralized --> Independent
    
    Shared --> AgentOutput
    Shared --> GlobalOutput
    Independent --> AgentOutput
    
    GlobalDim -.-> GlobalOutput
```

The `output_has_agent_dim` property is dynamically computed based on centralization and parameter sharing:

```python
def output_has_agent_dim(share_params: bool, centralised: bool) -> bool:
    if share_params and centralised:
        return False
    else:
        return True
```

Sources: [benchmarl/models/common.py:36-48](), [benchmarl/models/common.py:117-125]()

## Model Types and Composition

### Core Model Types

**Multi-Layer Perceptron (MLP)**
- Feedforward neural networks for vector inputs
- Supports both centralized and decentralized configurations
- Configurable layer sizes, activation functions, and normalization

**Convolutional Neural Network (CNN)**
- Processes image inputs of shape `(*batch, X, Y, C)`
- Combines convolutional layers with MLP layers
- Supports mixed input types (images + arrays)

**Graph Neural Network (GNN)**
- Processes multi-agent data as graphs
- Supports dynamic topology construction based on agent positions
- Configurable message passing architectures (GraphConv, GATv2Conv, etc.)

**Recurrent Neural Networks (RNN)**
- LSTM, GRU, and vanilla RNN variants
- Maintains hidden states across time steps
- Supports both stateful and stateless execution

Sources: [benchmarl/models/mlp.py:20-158](), [benchmarl/models/cnn.py:53-342](), [benchmarl/models/gnn.py:51-484]()

### Sequence Model Composition

The `SequenceModel` enables layered composition of different model types:

```mermaid
graph LR
    subgraph "SequenceModel Example"
        Input["Input<br/>TensorDict"] --> Layer1["CNN<br/>Image Processing"]
        Layer1 --> Intermediate1["Intermediate<br/>Features"]
        Intermediate1 --> Layer2["GNN<br/>Graph Processing"] 
        Layer2 --> Intermediate2["Intermediate<br/>Features"]
        Intermediate2 --> Layer3["MLP<br/>Final Processing"]
        Layer3 --> Output["Output<br/>TensorDict"]
    end
    
    subgraph "Configuration"
        SeqConfig["SequenceModelConfig"]
        ModelConfigs["model_configs: [CnnConfig, GnnConfig, MlpConfig]"]
        IntermediateSizes["intermediate_sizes: [feature_size1, feature_size2]"]
    end
    
    SeqConfig --> ModelConfigs
    SeqConfig --> IntermediateSizes
```

**Key Constraints:**
- GNN models must be first in sequence when using position/velocity keys
- Intermediate tensor specifications are automatically computed
- All models in sequence inherit centralization and parameter sharing settings

Sources: [benchmarl/models/common.py:207-237](), [benchmarl/models/common.py:388-533](), [test/test_models.py:100-121]()

## Model Configuration System

### YAML Configuration

Models are configured through YAML files in the `/conf/model/layers/` directory:

```yaml
# mlp.yaml
name: mlp
num_cells: [256, 256]
layer_class: torch.nn.Linear
activation_class: torch.nn.Tanh
activation_kwargs: null
norm_class: null
norm_kwargs: null
```

```yaml
# gnn.yaml  
name: gnn
topology: full
self_loops: False
gnn_class: torch_geometric.nn.conv.GraphConv
gnn_kwargs:
  aggr: "add"
position_key: null
pos_features: 0
velocity_key: null
vel_features: 0
exclude_pos_from_node_features: False
edge_radius: null
```

### Model Registry and Loading

```mermaid
graph TB
    subgraph "Configuration Flow"
        YAML_Files["YAML Config Files<br/>(/conf/model/layers/)"]
        Hydra["Hydra Framework"]
        Registry["model_config_registry"]
        ModelConfig_Instance["ModelConfig Instance"]
        Model_Instance["Model Instance"]
    end
    
    subgraph "Runtime Creation"
        get_from_yaml["ModelConfig.get_from_yaml()"]
        get_model["config.get_model()"]
        associated_class["config.associated_class()"]
    end
    
    YAML_Files --> Hydra
    Hydra --> Registry
    Registry --> get_from_yaml
    get_from_yaml --> ModelConfig_Instance
    ModelConfig_Instance --> get_model
    get_model --> associated_class
    associated_class --> Model_Instance
```

The model registry enables dynamic model loading and composition:

```python
# Example model creation
config = model_config_registry["mlp"].get_from_yaml()
model = config.get_model(
    input_spec=input_spec,
    output_spec=output_spec,
    agent_group="agents",
    n_agents=3,
    centralised=False,
    share_params=True,
    device="cpu"
)
```

Sources: [benchmarl/models/__init__.py](), [benchmarl/conf/model/layers/mlp.yaml:1-12](), [benchmarl/conf/model/layers/gnn.yaml:1-17](), [test/test_models.py:84-96]()

## Specialized Model Features

### Graph Neural Network Capabilities

GNN models provide advanced multi-agent interaction modeling:

**Topology Options:**
- `"full"`: Fully connected agent graph
- `"empty"`: No connections (self-loops only)  
- `"from_pos"`: Dynamic topology based on agent positions

**Edge Features:**
- Relative positions: `pos_node_1 - pos_node_2`
- Euclidean distances: computed automatically
- Relative velocities: `vel_node_1 - vel_node_2`

**Position-Based Graph Construction:**
```python
# Dynamic graph based on agent proximity
gnn_config = GnnConfig(
    topology="from_pos",
    position_key="pos", 
    edge_radius=2.0,
    pos_features=2
)
```

Sources: [benchmarl/models/gnn.py:48-484](), [test/test_models.py:289-388]()

### CNN Multi-Input Processing

CNN models handle heterogeneous input types:

**Input Categories:**
- **Images**: Tensors of shape `(*batch, X, Y, C)`
- **Arrays**: Tensors of shape `(*batch, F)`

**Processing Pipeline:**
1. Concatenate all image inputs along channel dimension
2. Process images through ConvNet layers
3. Concatenate all array inputs
4. Combine processed images and arrays
5. Feed combined features to MLP layers

Sources: [benchmarl/models/cnn.py:53-315]()

## Model Integration Patterns

### Algorithm Integration

Models are instantiated by algorithms based on their network requirements:

```mermaid
graph TB
    subgraph "Algorithm Model Usage"
        Algorithm["Algorithm<br/>(MAPPO, QMIX, etc.)"]
        PolicyModel["Policy Model<br/>Actor Network"]
        CriticModel["Critic Model<br/>Value Network"]
    end
    
    subgraph "Model Specifications"
        PolicySpec["Policy Spec<br/>action_spec output"]
        CriticSpec["Critic Spec<br/>value output"] 
        InputSpec["Input Spec<br/>observation_spec"]
    end
    
    subgraph "Configuration"
        ModelConfig["model_config"]
        CriticModelConfig["critic_model_config"]
    end
    
    Algorithm --> PolicyModel
    Algorithm --> CriticModel
    
    ModelConfig --> PolicyModel
    CriticModelConfig --> CriticModel
    
    InputSpec --> PolicyModel
    InputSpec --> CriticModel
    PolicySpec --> PolicyModel
    CriticSpec --> CriticModel
```

### Parameter Sharing

Models support parameter sharing through the `share_params_with()` method:

```python
# Create two identical models
model1 = config.get_model(...)
model2 = config.get_model(...)

# Share parameters
model1.share_params_with(model2)

# Now model2 uses model1's parameters
```

Sources: [benchmarl/models/common.py:165-187](), [test/test_models.py:225-287]()

## Testing and Validation

The model system includes comprehensive testing for various configurations:

**Test Coverage:**
- Forward pass shape validation for all model types
- Parameter sharing between identical models
- Multi-agent dimension handling
- Sequence model composition
- GNN edge attribute processing
- CNN multi-input processing

**Test Parameters:**
- `input_has_agent_dim`: [True, False]
- `centralised`: [True, False] 
- `share_params`: [True, False]
- `batch_size`: [(), (2,), (3, 2)]
- All registered model types and compositions

Sources: [test/test_models.py:1-452]()

---

# Page: Model System Architecture

# Model System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarl/environments/magent/common.py](benchmarl/environments/magent/common.py)
- [benchmarl/models/cnn.py](benchmarl/models/cnn.py)
- [benchmarl/models/common.py](benchmarl/models/common.py)
- [benchmarl/models/mlp.py](benchmarl/models/mlp.py)
- [test/conftest.py](test/conftest.py)

</details>



This document explains the core architecture and design patterns of BenchMARL's model system, including the abstract base classes, multi-agent model patterns, and configuration management. For specific model types and their usage, see [Model Types and Composition](#6.2).

## Purpose and Core Abstractions

The BenchMARL model system provides a unified abstraction for neural network architectures in multi-agent reinforcement learning. The system is built around two key abstract base classes: `Model` for runtime neural network modules and `ModelConfig` for configuration management.

### Model Class Hierarchy

```mermaid
classDiagram
    class Model {
        <<abstract>>
        +input_spec: Composite
        +output_spec: Composite
        +agent_group: str
        +input_has_agent_dim: bool
        +centralised: bool
        +share_params: bool
        +n_agents: int
        +forward(tensordict): TensorDictBase
        +_forward(tensordict): TensorDictBase*
        +share_params_with(other_model)
        +output_has_agent_dim: bool
    }
    
    class ModelConfig {
        <<abstract>>
        +get_model(): Model
        +associated_class(): Type[Model]*
        +is_critic: bool
        +is_rnn: bool
        +get_model_state_spec(): Composite
        +get_from_yaml(): ModelConfig
    }
    
    class Mlp {
        +mlp: MultiAgentMLP | ModuleList
        +input_features: int
        +output_features: int
    }
    
    class MlpConfig {
        +num_cells: Sequence[int]
        +layer_class: Type[nn.Module]
        +activation_class: Type[nn.Module]
    }
    
    class Cnn {
        +cnn: MultiAgentConvNet | ModuleList
        +mlp: MultiAgentMLP | ModuleList
        +image_in_keys: List[str]
        +tensor_in_keys: List[str]
    }
    
    class CnnConfig {
        +cnn_num_cells: Sequence[int]
        +cnn_kernel_sizes: Union[Sequence[int], int]
        +mlp_num_cells: Sequence[int]
    }
    
    class SequenceModel {
        +models: TensorDictSequential
    }
    
    class SequenceModelConfig {
        +model_configs: Sequence[ModelConfig]
        +intermediate_sizes: Sequence[int]
    }
    
    class EnsembleModelConfig {
        +model_configs_map: Dict[str, ModelConfig]
    }
    
    Model <|-- Mlp
    Model <|-- Cnn
    Model <|-- SequenceModel
    ModelConfig <|-- MlpConfig
    ModelConfig <|-- CnnConfig
    ModelConfig <|-- SequenceModelConfig
    ModelConfig <|-- EnsembleModelConfig
    
    MlpConfig --> Mlp : creates
    CnnConfig --> Cnn : creates
    SequenceModelConfig --> SequenceModel : creates
```

**Sources:** [benchmarl/models/common.py:50-206](), [benchmarl/models/mlp.py:20-80](), [benchmarl/models/cnn.py:53-201]()

## Multi-Agent Model Patterns

The model system handles multi-agent scenarios through three key architectural parameters that determine how agent data is processed and parameters are shared:

### Agent Dimension and Centralization Patterns

```mermaid
graph TB
    subgraph "Input Processing Patterns"
        A["input_has_agent_dim=True<br/>Individual Agent Inputs"] 
        B["input_has_agent_dim=False<br/>Global/Shared Input"]
    end
    
    subgraph "Centralization Patterns"
        C["centralised=True<br/>Full Observability"]
        D["centralised=False<br/>Decentralized Processing"]
    end
    
    subgraph "Parameter Sharing Patterns"
        E["share_params=True<br/>Single Parameter Set"]
        F["share_params=False<br/>Per-Agent Parameters"]
    end
    
    subgraph "Output Dimension Logic"
        G["output_has_agent_dim<br/>= output_has_agent_dim()<br/>= !(share_params && centralised)"]
    end
    
    A --> C
    A --> D
    B --> C
    C --> E
    C --> F
    D --> E
    D --> F
    
    E --> G
    F --> G
    
    style G fill:#f9f9f9
```

**Sources:** [benchmarl/models/common.py:36-48](), [benchmarl/models/common.py:118-125]()

### TorchRL Module Selection Logic

The model system automatically selects between single-agent and multi-agent TorchRL modules based on the architectural parameters:

| `input_has_agent_dim` | Module Type | Implementation |
|---------------------|-------------|----------------|
| `True` | Multi-Agent | `MultiAgentMLP`, `MultiAgentConvNet` |
| `False` | Single-Agent List | `nn.ModuleList[MLP]`, `nn.ModuleList[ConvNet]` |

**Sources:** [benchmarl/models/mlp.py:58-79](), [benchmarl/models/cnn.py:146-200]()

## Configuration System

### ModelConfig Factory Pattern

The configuration system uses a factory pattern where each `ModelConfig` subclass knows how to instantiate its corresponding `Model`:

```mermaid
sequenceDiagram
    participant Experiment
    participant ModelConfig as "ModelConfig"
    participant Model as "Model"
    participant TorchRLModule as "MultiAgentMLP/MLP"
    
    Experiment->>ModelConfig: get_model(input_spec, output_spec, ...)
    ModelConfig->>ModelConfig: associated_class()
    ModelConfig->>Model: __init__(**config_params, specs...)
    Model->>Model: _perform_checks()
    Model->>TorchRLModule: create underlying modules
    Model-->>ModelConfig: return initialized model
    ModelConfig-->>Experiment: return model
```

**Sources:** [benchmarl/models/common.py:251-304]()

### YAML Configuration Loading

The system supports loading model configurations from YAML files with automatic class resolution:

```mermaid
graph LR
    A["YAML Config File"] --> B["_read_yaml_config()"]
    B --> C["parse_model_config()"]
    C --> D["_class_from_name()"]
    D --> E["ModelConfig.__init__()"]
    
    subgraph "Class Resolution"
        D --> F["activation_class: 'torch.nn.Tanh'"]
        F --> G["torch.nn.Tanh"]
    end
```

**Sources:** [benchmarl/models/common.py:26-33](), [benchmarl/models/common.py:368-385]()

## Model Composition Patterns

### SequenceModel Architecture

The `SequenceModel` enables layered composition of different model types with automatic intermediate specification handling:

```mermaid
graph TD
    subgraph "SequenceModel Composition"
        A["Input Spec"] --> B["Model 1<br/>(e.g., MLP)"]
        B --> C["Intermediate Spec 1<br/>size=intermediate_sizes[0]"]
        C --> D["Model 2<br/>(e.g., GNN)"] 
        D --> E["Intermediate Spec 2<br/>size=intermediate_sizes[1]"]
        E --> F["Model 3<br/>(e.g., MLP)"]
        F --> G["Output Spec"]
    end
    
    subgraph "Specification Generation"
        H["SequenceModelConfig"] --> I["Calculate output_has_agent_dim"]
        I --> J["Generate intermediate_specs[]"]
        J --> K["Create models with proper specs"]
    end
    
    H --> A
    K --> B
    K --> D  
    K --> F
```

**Sources:** [benchmarl/models/common.py:436-503](), [test/conftest.py:54-96]()

### EnsembleModel Pattern

The `EnsembleModelConfig` allows different model architectures per agent group:

```mermaid
graph TB
    subgraph "EnsembleModelConfig"
        A["model_configs_map"] --> B["'group_1': MlpConfig"]
        A --> C["'group_2': CnnConfig"] 
        A --> D["'group_3': GnnConfig"]
    end
    
    subgraph "Runtime Model Selection"
        E["get_model(agent_group='group_1')"] --> F["Returns MLP model"]
        G["get_model(agent_group='group_2')"] --> H["Returns CNN model"]
        I["get_model(agent_group='group_3')"] --> J["Returns GNN model"]
    end
    
    B --> E
    C --> G
    D --> I
```

**Sources:** [benchmarl/models/common.py:540-551]()

## Parameter Sharing and Centralization

### Parameter Sharing Logic

The model system implements parameter sharing through the `share_params_with()` method, which creates shared references between model parameters:

```mermaid
graph LR
    subgraph "Parameter Sharing Process"
        A["Model A<br/>(Source)"] --> B["share_params_with()"]
        B --> C["Model B<br/>(Target)"]
        
        D["Model A Parameters"] --> E["Copy References"]
        E --> F["Model B Parameters"]
        
        G["Compatibility Check:<br/>- share_params match<br/>- centralised match<br/>- input_spec match<br/>- output_spec match"]
    end
    
    B --> G
    G --> E
```

**Sources:** [benchmarl/models/common.py:165-187]()

### Multi-Agent Dimension Handling

The system automatically handles agent dimension transformations based on centralization patterns:

| Input Agent Dim | Output Agent Dim | Transformation |
|------------------|------------------|----------------|
| `True` | `False` | Remove agent dim: `res[..., 0, :]` |
| `False` | `True` | Add agent dim: `torch.stack(..., dim=-2)` |
| `True` | `True` | Direct forward pass |
| `False` | `False` | Direct forward pass |

**Sources:** [benchmarl/models/mlp.py:120-136](), [benchmarl/models/cnn.py:280-311]()

## Integration Points

### TensorDict Integration

Models operate on TensorDict objects with automatic input/output key management:

```mermaid
graph LR
    subgraph "TensorDict Flow"
        A["Input TensorDict"] --> B["Model.forward()"]
        B --> C["Model._forward()"]
        C --> D["Process in_keys"]
        D --> E["Generate out_key"]
        E --> F["Output TensorDict"]
    end
    
    subgraph "Spec Validation"
        G["input_spec"] --> H["_check_spec()"]
        I["output_spec"] --> J["_check_spec()"]
    end
    
    A --> G
    F --> I
```

**Sources:** [benchmarl/models/common.py:159-163](), [benchmarl/models/common.py:109-114]()

### Algorithm Integration

Models integrate with algorithms through standardized interfaces for critics, actors, and value functions, with automatic handling of multi-agent specifications and device placement.

**Sources:** [benchmarl/models/common.py:81-107](), [benchmarl/models/common.py:314-335]()

---

# Page: Model Types and Composition

# Model Types and Composition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarl/conf/model/layers/gnn.yaml](benchmarl/conf/model/layers/gnn.yaml)
- [benchmarl/conf/model/layers/mlp.yaml](benchmarl/conf/model/layers/mlp.yaml)
- [benchmarl/models/cnn.py](benchmarl/models/cnn.py)
- [benchmarl/models/common.py](benchmarl/models/common.py)
- [benchmarl/models/gnn.py](benchmarl/models/gnn.py)
- [benchmarl/models/mlp.py](benchmarl/models/mlp.py)
- [test/test_models.py](test/test_models.py)

</details>



This page documents the neural network architectures available in BenchMARL and how they can be composed together to create complex model pipelines. This covers individual model types (MLP, CNN, GNN, RNN), the SequenceModel composition system, and configuration patterns.

For information about the overall model system architecture and abstractions, see [Model System Architecture](#6.1). For configuration file details, see [Configuration Files](#7.2).

## Overview of Model Types

BenchMARL provides several neural network architectures that can be used individually or composed in sequences. Each model type is designed to handle multi-agent scenarios with configurable parameter sharing and centralization patterns.

```mermaid
graph TB
    subgraph "Individual Model Types"
        MLP["MLP<br/>benchmarl.models.Mlp"]
        CNN["CNN<br/>benchmarl.models.Cnn"] 
        GNN["GNN<br/>benchmarl.models.Gnn"]
        RNN["RNN<br/>GRU/LSTM"]
        DEEPSETS["DeepSets<br/>Set Processing"]
    end
    
    subgraph "Model Composition"
        SEQ["SequenceModel<br/>benchmarl.models.SequenceModel"]
        CONFIG["SequenceModelConfig<br/>Configuration Layer"]
    end
    
    subgraph "Use Cases"
        POLICY["Policy Networks"]
        CRITIC["Critic Networks"] 
        ENCODER["Feature Encoders"]
    end
    
    MLP --> SEQ
    CNN --> SEQ
    GNN --> SEQ
    RNN --> SEQ
    DEEPSETS --> SEQ
    
    CONFIG --> SEQ
    
    SEQ --> POLICY
    SEQ --> CRITIC
    SEQ --> ENCODER
    
    MLP --> POLICY
    CNN --> ENCODER
    GNN --> POLICY
```

Sources: [benchmarl/models/common.py:50-537](), [test/test_models.py:127-141]()

## Multi-Layer Perceptron (MLP)

The `Mlp` class provides standard feedforward networks for processing vector inputs. It supports multi-agent scenarios with configurable parameter sharing and centralization.

| Property | Description |
|----------|-------------|
| **Input Types** | Vector data `(*batch, features)` |
| **Architecture** | Fully connected layers with activation functions |
| **Multi-Agent** | Via `MultiAgentMLP` from TorchRL |
| **Configuration** | `MlpConfig` dataclass |

### Key Features

- **Parameter Sharing**: Single network for all agents or individual networks
- **Centralization**: Can process individual agent data or centralized state
- **Flexible Architecture**: Configurable layer sizes, activation functions, normalization

```mermaid
graph LR
    INPUT["Agent Observations<br/>(*batch, n_agents, features)"]
    MLP1["Linear Layer 1"]
    ACT1["Activation"]
    MLP2["Linear Layer 2"] 
    ACT2["Activation"]
    OUTPUT["Policy/Value Output<br/>(*batch, n_agents, out_features)"]
    
    INPUT --> MLP1
    MLP1 --> ACT1
    ACT1 --> MLP2
    MLP2 --> ACT2
    ACT2 --> OUTPUT
```

Sources: [benchmarl/models/mlp.py:20-158](), [benchmarl/conf/model/layers/mlp.yaml:1-12]()

## Convolutional Neural Network (CNN)

The `Cnn` class processes image inputs and combines them with vector inputs. It handles mixed input types common in multi-agent environments.

| Property | Description |
|----------|-------------|
| **Input Types** | Images `(*batch, X, Y, C)` and vectors `(*batch, F)` |
| **Architecture** | ConvNet + MLP combination |
| **Image Processing** | Automatic format conversion (X,Y,C → C,X,Y) |
| **Multi-Modal** | Combines CNN features with tensor inputs |

### Architecture Flow

```mermaid
graph TB
    subgraph "Input Processing"
        IMG["Image Inputs<br/>(*batch, X, Y, C)"]
        VEC["Vector Inputs<br/>(*batch, F)"]
    end
    
    subgraph "CNN Processing"
        CONV["ConvNet Layers<br/>torchrl.modules.ConvNet"]
        FLATTEN["Flatten<br/>Features × H × W"]
    end
    
    subgraph "Feature Combination"
        CONCAT["Concatenate<br/>CNN + Vector Features"]
        MLP["MLP Processing<br/>Final Output"]
    end
    
    IMG --> CONV
    CONV --> FLATTEN
    FLATTEN --> CONCAT
    VEC --> CONCAT
    CONCAT --> MLP
```

Sources: [benchmarl/models/cnn.py:53-342]()

## Graph Neural Network (GNN)

The `Gnn` class enables relational reasoning between agents using graph neural networks. It supports dynamic graph construction and edge feature computation.

| Property | Description |
|----------|-------------|
| **Input Requirements** | Must have agent dimension in input |
| **Graph Topologies** | `"full"`, `"empty"`, `"from_pos"` |
| **Edge Features** | Position and velocity-based edge attributes |
| **GNN Classes** | Any `torch_geometric.nn.MessagePassing` subclass |

### Graph Construction Options

```mermaid
graph TB
    subgraph "Topology Types"
        FULL["full<br/>All agents connected"]
        EMPTY["empty<br/>No connections (except self-loops)"]
        POS["from_pos<br/>Distance-based connections"]
    end
    
    subgraph "Edge Features"
        REL_POS["Relative Position<br/>pos_i - pos_j"]
        DISTANCE["Distance<br/>||pos_i - pos_j||"]
        REL_VEL["Relative Velocity<br/>vel_i - vel_j"]
    end
    
    subgraph "Node Features"
        OBS["Agent Observations"]
        POS_NODE["Position (optional)"]
        VEL_NODE["Velocity (optional)"]
    end
    
    FULL --> REL_POS
    POS --> REL_POS
    REL_POS --> DISTANCE
    
    OBS --> NODE_FEAT["Node Feature Vector"]
    POS_NODE --> NODE_FEAT
    VEL_NODE --> NODE_FEAT
```

Sources: [benchmarl/models/gnn.py:51-484](), [benchmarl/conf/model/layers/gnn.yaml:1-17]()

## Recurrent Neural Networks (RNN)

RNN models (GRU, LSTM) handle sequential dependencies and memory requirements in multi-agent scenarios. They maintain hidden states across time steps.

| Property | Description |
|----------|-------------|
| **State Management** | Hidden states tracked automatically |
| **Types** | GRU and LSTM variants |
| **Integration** | Works with SequenceModel composition |
| **Memory** | Persistent agent memories across episodes |

Sources: [test/test_models.py:136-138]()

## Model Composition with SequenceModel

The `SequenceModel` enables chaining multiple model types to create complex architectures. This is essential for multi-modal processing and hierarchical feature learning.

### Configuration Pattern

```python
SequenceModelConfig(
    model_configs=[
        CnnConfig(...),  # Process images
        GnnConfig(...),  # Agent interactions  
        MlpConfig(...)   # Final processing
    ],
    intermediate_sizes=[128, 64]  # Between layers
)
```

### Common Composition Patterns

```mermaid
graph LR
    subgraph "Vision + Graph Pattern"
        CNN1["CNN<br/>Image Processing"]
        GNN1["GNN<br/>Agent Interactions"]
        MLP1["MLP<br/>Policy Output"]
        CNN1 --> GNN1
        GNN1 --> MLP1
    end
    
    subgraph "Memory + Processing Pattern"  
        RNN1["RNN<br/>Temporal Memory"]
        MLP2["MLP<br/>Feature Processing"]
        MLP3["MLP<br/>Final Output"]
        RNN1 --> MLP2
        MLP2 --> MLP3
    end
    
    subgraph "Multi-Modal Pattern"
        CNN2["CNN<br/>Visual Features"]
        MLP4["MLP<br/>State Processing"] 
        CONCAT["Concatenate"]
        MLP5["MLP<br/>Combined Output"]
        CNN2 --> CONCAT
        MLP4 --> CONCAT
        CONCAT --> MLP5
    end
```

Sources: [benchmarl/models/common.py:388-537](), [test/test_models.py:100-121]()

## Model Registry and Configuration System

BenchMARL uses a registry system to manage model configurations and enable YAML-based setup.

### Registry Structure

```mermaid
graph TB
    subgraph "Configuration Layer"
        YAML["YAML Config Files<br/>benchmarl/conf/model/layers/"]
        REGISTRY["model_config_registry<br/>benchmarl.models"]
    end
    
    subgraph "Model Configs"
        MLP_CONFIG["MlpConfig"]
        CNN_CONFIG["CnnConfig"] 
        GNN_CONFIG["GnnConfig"]
        SEQ_CONFIG["SequenceModelConfig"]
    end
    
    subgraph "Model Classes"
        MLP_CLASS["Mlp"]
        CNN_CLASS["Cnn"]
        GNN_CLASS["Gnn"] 
        SEQ_CLASS["SequenceModel"]
    end
    
    YAML --> REGISTRY
    REGISTRY --> MLP_CONFIG
    REGISTRY --> CNN_CONFIG
    REGISTRY --> GNN_CONFIG
    
    MLP_CONFIG --> MLP_CLASS
    CNN_CONFIG --> CNN_CLASS
    GNN_CONFIG --> GNN_CLASS
    SEQ_CONFIG --> SEQ_CLASS
```

### Loading from Configuration

The system supports loading models from YAML configurations with dynamic composition:

| Configuration Type | Example Usage |
|-------------------|---------------|
| **Simple Model** | `model=layers/mlp` |
| **Sequence Model** | `model=sequence` with layer specifications |
| **Custom Parameters** | Override via Hydra compose system |

Sources: [benchmarl/models/common.py:357-386](), [test/test_models.py:84-121]()

## Advanced Features

### Parameter Sharing Patterns

```mermaid
graph TB
    subgraph "Parameter Sharing Options"
        SHARED["share_params=True<br/>Single network for all agents"]
        INDIVIDUAL["share_params=False<br/>Individual networks per agent"]
    end
    
    subgraph "Centralization Options"
        CENTRAL["centralised=True<br/>Global state input"]
        DECENTRAL["centralised=False<br/>Local observations"]
    end
    
    subgraph "Output Dimension Behavior"
        AGENT_DIM["output_has_agent_dim<br/>Based on share_params + centralised"]
        NO_AGENT_DIM["No agent dimension<br/>When centralised + shared"]
    end
    
    SHARED --> AGENT_DIM
    INDIVIDUAL --> AGENT_DIM
    CENTRAL --> AGENT_DIM
    DECENTRAL --> AGENT_DIM
    
    SHARED --> NO_AGENT_DIM
    CENTRAL --> NO_AGENT_DIM
```

### Model State Management

For RNN models, the system automatically handles hidden state specifications and initialization:

```python
# Hidden state specs are generated automatically
hidden_spec = config.get_model_state_spec()
# States are properly batched and managed across episodes
```

Sources: [benchmarl/models/common.py:336-355](), [test/test_models.py:187-201]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarl/hydra_config.py](benchmarl/hydra_config.py)
- [examples/extending/task/README.md](examples/extending/task/README.md)
- [examples/extending/task/environments/customenv/common.py](examples/extending/task/environments/customenv/common.py)
- [fine_tuned/smacv2/conf/config.yaml](fine_tuned/smacv2/conf/config.yaml)
- [fine_tuned/vmas/conf/config.yaml](fine_tuned/vmas/conf/config.yaml)

</details>



## Purpose and Scope

The Configuration System is BenchMARL's implementation of declarative experiment configuration using the Hydra framework. It enables users to define experiments, algorithms, tasks, and models through YAML configuration files that are automatically composed and validated. This system provides the bridge between user-defined configurations and the instantiation of Python objects for training and evaluation.

For information about specific experiment configuration parameters, see [Experiment System](#3.1). For details about model configuration schemas, see [Models](#6).

## Configuration Architecture Overview

The configuration system operates through a layered architecture where Hydra manages composition of YAML files and BenchMARL provides specialized loading functions for different component types.

```mermaid
graph TB
    subgraph "Configuration Files Layer"
        CONFIG_YAML["config.yaml<br/>Main Configuration"]
        EXP_YAML["experiment/<br/>base_experiment.yaml"]
        ALGO_YAML["algorithm/<br/>mappo.yaml, qmix.yaml, etc."]
        TASK_YAML["task/<br/>vmas/balance.yaml, etc."]
        MODEL_YAML["model/<br/>layers/mlp.yaml, etc."]
    end
    
    subgraph "Hydra Framework"
        HYDRA_COMPOSE["hydra.compose()<br/>Configuration Composition"]
        HYDRA_INIT["hydra.initialize()<br/>Search Path Setup"]
        OMEGA_CONF["OmegaConf<br/>Config Object Management"]
    end
    
    subgraph "BenchMARL Loading Layer"
        LOAD_EXP["load_experiment_from_hydra()<br/>Main Entry Point"]
        LOAD_ALGO["load_algorithm_config_from_hydra()<br/>Algorithm Configs"]
        LOAD_TASK["load_task_config_from_hydra()<br/>Task Configs"]
        LOAD_MODEL["load_model_config_from_hydra()<br/>Model Configs"]
        LOAD_EXP_CONFIG["load_experiment_config_from_hydra()<br/>Experiment Configs"]
    end
    
    subgraph "Python Objects"
        EXPERIMENT["Experiment<br/>Main Orchestrator"]
        ALGO_CONFIG["AlgorithmConfig<br/>MAPPO/QMIX/etc."]
        TASK_CONFIG["TaskClass<br/>Environment Wrapper"]
        MODEL_CONFIG["ModelConfig<br/>MLP/CNN/etc."]
        EXP_CONFIG["ExperimentConfig<br/>Training Parameters"]
    end
    
    CONFIG_YAML --> HYDRA_COMPOSE
    EXP_YAML --> HYDRA_COMPOSE
    ALGO_YAML --> HYDRA_COMPOSE
    TASK_YAML --> HYDRA_COMPOSE
    MODEL_YAML --> HYDRA_COMPOSE
    
    HYDRA_COMPOSE --> OMEGA_CONF
    HYDRA_INIT --> HYDRA_COMPOSE
    
    OMEGA_CONF --> LOAD_EXP
    LOAD_EXP --> LOAD_ALGO
    LOAD_EXP --> LOAD_TASK
    LOAD_EXP --> LOAD_MODEL
    LOAD_EXP --> LOAD_EXP_CONFIG
    
    LOAD_ALGO --> ALGO_CONFIG
    LOAD_TASK --> TASK_CONFIG
    LOAD_MODEL --> MODEL_CONFIG
    LOAD_EXP_CONFIG --> EXP_CONFIG
    
    ALGO_CONFIG --> EXPERIMENT
    TASK_CONFIG --> EXPERIMENT
    MODEL_CONFIG --> EXPERIMENT
    EXP_CONFIG --> EXPERIMENT
```

**Sources:** [benchmarl/hydra_config.py:33-61](), [fine_tuned/vmas/conf/config.yaml:1-63]()

## Configuration File Structure

BenchMARL uses a hierarchical configuration structure where a main configuration file composes multiple specialized configuration files through Hydra's defaults mechanism.

### Main Configuration File

The main configuration file defines the composition structure and global parameters:

```yaml
defaults:
  - experiment: base_experiment
  - algorithm: ???
  - task: ???
  - model: layers/mlp
  - model@critic_model: layers/mlp
  - _self_

hydra:
  searchpath:
    - pkg://benchmarl/conf

seed: 0
experiment:
  # Experiment-specific overrides
```

| Configuration Section | Purpose | Required |
|----------------------|---------|----------|
| `defaults` | Defines which config files to compose | Yes |
| `hydra.searchpath` | Tells Hydra where to find BenchMARL configs | Yes |
| `seed` | Random seed for reproducibility | Yes |
| `experiment` | Experiment parameter overrides | No |

The `???` syntax indicates required values that must be specified when running experiments.

**Sources:** [fine_tuned/vmas/conf/config.yaml:1-17](), [fine_tuned/smacv2/conf/config.yaml:1-17]()

### Configuration Composition Patterns

BenchMARL employs several Hydra composition patterns:

1. **Standard Composition**: `- algorithm: mappo` loads `algorithm/mappo.yaml`
2. **Package Override**: `- model@critic_model: layers/mlp` loads `model/layers/mlp.yaml` into the `critic_model` section
3. **Required Values**: `- algorithm: ???` requires the algorithm to be specified at runtime
4. **Self Reference**: `- _self_` ensures local configurations override defaults

**Sources:** [fine_tuned/vmas/conf/config.yaml:2-7]()

## Configuration Loading Process

The configuration loading process transforms Hydra `DictConfig` objects into typed Python configuration objects through a series of specialized loading functions.

```mermaid
graph TD
    subgraph "Input Layer"
        HYDRA_CFG["DictConfig from Hydra<br/>cfg.experiment, cfg.algorithm, etc."]
        TASK_NAME["task_name: str<br/>environment/task format"]
    end
    
    subgraph "Loading Functions"
        MAIN_LOADER["load_experiment_from_hydra()<br/>orchestrates loading"]
        
        subgraph "Component Loaders"
            EXP_LOADER["load_experiment_config_from_hydra()<br/>OmegaConf.to_object()"]
            ALGO_LOADER["load_algorithm_config_from_hydra()<br/>OmegaConf.to_object()"]
            TASK_LOADER["load_task_config_from_hydra()<br/>task_config_registry lookup"]
            MODEL_LOADER["load_model_config_from_hydra()<br/>model_config_registry lookup"]
        end
    end
    
    subgraph "Registry System"
        TASK_REGISTRY["task_config_registry<br/>Maps task names to TaskClass"]
        MODEL_REGISTRY["model_config_registry<br/>Maps model names to ModelConfig"]
        TYPE_CHECK["_type_check_task_config()<br/>Validates task parameters"]
    end
    
    subgraph "Output Objects"
        EXP_OBJ["Experiment<br/>Fully configured instance"]
        CONFIGS["AlgorithmConfig<br/>ExperimentConfig<br/>TaskClass<br/>ModelConfig"]
    end
    
    HYDRA_CFG --> MAIN_LOADER
    TASK_NAME --> MAIN_LOADER
    
    MAIN_LOADER --> EXP_LOADER
    MAIN_LOADER --> ALGO_LOADER
    MAIN_LOADER --> TASK_LOADER
    MAIN_LOADER --> MODEL_LOADER
    
    TASK_LOADER --> TASK_REGISTRY
    TASK_LOADER --> TYPE_CHECK
    MODEL_LOADER --> MODEL_REGISTRY
    
    EXP_LOADER --> CONFIGS
    ALGO_LOADER --> CONFIGS
    TASK_LOADER --> CONFIGS
    MODEL_LOADER --> CONFIGS
    
    CONFIGS --> EXP_OBJ
```

**Sources:** [benchmarl/hydra_config.py:33-61](), [benchmarl/hydra_config.py:63-82](), [benchmarl/hydra_config.py:110-134]()

### Loading Function Details

The configuration loading functions handle different aspects of object creation:

| Function | Input | Output | Registry Used |
|----------|-------|--------|---------------|
| `load_experiment_config_from_hydra` | `DictConfig` | `ExperimentConfig` | None (direct conversion) |
| `load_algorithm_config_from_hydra` | `DictConfig` | `AlgorithmConfig` | None (direct conversion) |
| `load_task_config_from_hydra` | `DictConfig`, `task_name` | `TaskClass` | `task_config_registry` |
| `load_model_config_from_hydra` | `DictConfig` | `ModelConfig` | `model_config_registry` |

**Sources:** [benchmarl/hydra_config.py:84-107](), [benchmarl/hydra_config.py:110-134]()

## Model Configuration Composition

The model configuration system supports both simple and composite model architectures through a recursive loading mechanism.

### Simple Model Configuration

For basic models, the loader directly instantiates the appropriate `ModelConfig`:

```python
model_class = model_config_registry[cfg.name]
return model_class(**parse_model_config(config_dict))
```

### Sequence Model Configuration

For layered architectures, the system creates a `SequenceModelConfig`:

```python
if "layers" in cfg.keys():
    model_configs = [
        load_model_config_from_hydra(cfg.layers[f"l{i}"])
        for i in range(1, len(cfg.layers) + 1)
    ]
    return SequenceModelConfig(
        model_configs=model_configs, 
        intermediate_sizes=cfg.intermediate_sizes
    )
```

**Sources:** [benchmarl/hydra_config.py:120-134]()

## Experiment Reloading System

BenchMARL provides functionality to reload experiments from checkpoint files by reconstructing the original Hydra configuration.

```mermaid
graph TD
    subgraph "Checkpoint Analysis"
        RESTORE_FILE["restore_file: str<br/>Path to checkpoint"]
        HYDRA_SEARCH["_find_hydra_folder()<br/>Search for .hydra directory"]
        HYDRA_FOLDER[".hydra directory<br/>config.yaml, overrides.yaml"]
    end
    
    subgraph "Configuration Reconstruction"
        LOAD_OVERRIDES["OmegaConf.load()<br/>overrides.yaml"]
        HYDRA_COMPOSE["hydra.compose()<br/>Reconstruct original config"]
        CONFIG_MERGE["Configuration merging<br/>Apply loaded parameters"]
    end
    
    subgraph "Experiment Recreation"
        LOAD_EXPERIMENT["load_experiment_from_hydra()<br/>Create experiment instance"]
        SET_RESTORE["Set restore_file parameter<br/>Enable checkpoint loading"]
    end
    
    RESTORE_FILE --> HYDRA_SEARCH
    HYDRA_SEARCH --> HYDRA_FOLDER
    HYDRA_FOLDER --> LOAD_OVERRIDES
    LOAD_OVERRIDES --> HYDRA_COMPOSE
    HYDRA_COMPOSE --> CONFIG_MERGE
    CONFIG_MERGE --> LOAD_EXPERIMENT
    CONFIG_MERGE --> SET_RESTORE
```

The reloading process handles cases where experiments were created both with and without Hydra configuration management.

**Sources:** [benchmarl/hydra_config.py:148-191](), [benchmarl/hydra_config.py:137-146]()

## Task Configuration Validation

The task configuration system includes validation mechanisms to ensure configuration parameters match expected schemas for specific environments and tasks.

### Type Checking Process

1. **Task Name Parsing**: Split `task_name` into `environment_name` and `inner_task_name`
2. **Registry Lookup**: Use `task_config_registry[task_name]` to find the appropriate `TaskClass`
3. **Type Validation**: Call `_type_check_task_config()` to validate configuration parameters
4. **Object Creation**: Instantiate the task with validated configuration

```python
environment_name, inner_task_name = task_name.split("/")
cfg_dict_checked = _type_check_task_config(
    environment_name, inner_task_name, cfg_dict_checked
)
return task_config_registry[task_name].get_task(cfg_dict_checked)
```

**Sources:** [benchmarl/hydra_config.py:74-81](), [examples/extending/task/README.md:27-34]()

---

# Page: Hydra Integration

# Hydra Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarl/__init__.py](benchmarl/__init__.py)
- [benchmarl/environments/vmas/common.py](benchmarl/environments/vmas/common.py)
- [benchmarl/hydra_config.py](benchmarl/hydra_config.py)
- [examples/extending/task/README.md](examples/extending/task/README.md)
- [examples/extending/task/environments/customenv/common.py](examples/extending/task/environments/customenv/common.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This document covers how BenchMARL integrates with Hydra for configuration management, including schema registration, configuration composition, and experiment loading. Hydra enables declarative configuration through YAML files and provides structured configuration validation through dataclass schemas.

For information about the structure and content of YAML configuration files, see [Configuration Files](#7.2). For details about the overall configuration system architecture, see [Configuration Management](#3.2).

## Schema Registration System

BenchMARL automatically registers configuration schemas with Hydra's `ConfigStore` to enable type validation and composition. The schema registration occurs during module import and creates Hydra groups for each component type.

```mermaid
graph TB
    subgraph "Schema Registration Flow"
        INIT["benchmarl.__init__.py"] --> CHECK["_has_hydra check"]
        CHECK --> LOAD["_load_hydra_schemas()"]
        LOAD --> CS["ConfigStore.instance()"]
        
        CS --> EXP_SCHEMA["store experiment_config"]
        CS --> ALGO_SCHEMA["store algorithm configs"]
        CS --> TASK_SCHEMA["store task configs"]
        
        EXP_SCHEMA --> EXP_GROUP["group: experiment"]
        ALGO_SCHEMA --> ALGO_GROUP["group: algorithm"]
        TASK_SCHEMA --> TASK_GROUP["group: task"]
        
        subgraph "Registry Sources"
            ALGO_REG["algorithm_config_registry"]
            TASK_REG["_task_class_registry"]
            EXP_CONFIG["ExperimentConfig"]
        end
        
        ALGO_REG --> ALGO_SCHEMA
        TASK_REG --> TASK_SCHEMA
        EXP_CONFIG --> EXP_SCHEMA
    end
```

The schema registration process loads schemas from three main registries:

| Schema Type | Registry Source | Group Name | Purpose |
|-------------|----------------|------------|---------|
| Experiment | `ExperimentConfig` | `experiment` | Training parameters and settings |
| Algorithm | `algorithm_config_registry` | `algorithm` | Algorithm-specific configurations |
| Task | `_task_class_registry` | `task` | Environment and task configurations |

Sources: [benchmarl/__init__.py:18-40]()

## Configuration Loading Functions

BenchMARL provides specialized loading functions that convert Hydra `DictConfig` objects into typed configuration objects. These functions handle the transformation from Hydra's configuration format to BenchMARL's native configuration classes.

```mermaid
graph LR
    subgraph "Hydra Config Loading"
        DICT_CFG["DictConfig"] --> LOAD_EXP["load_experiment_config_from_hydra()"]
        DICT_CFG --> LOAD_ALGO["load_algorithm_config_from_hydra()"]
        DICT_CFG --> LOAD_TASK["load_task_config_from_hydra()"]
        DICT_CFG --> LOAD_MODEL["load_model_config_from_hydra()"]
        
        LOAD_EXP --> EXP_CONFIG["ExperimentConfig"]
        LOAD_ALGO --> ALGO_CONFIG["AlgorithmConfig"]
        LOAD_TASK --> TASK_CONFIG["TaskClass"]
        LOAD_MODEL --> MODEL_CONFIG["ModelConfig"]
        
        subgraph "Special Handling"
            LOAD_MODEL --> SEQ_CHECK["Check for layers key"]
            SEQ_CHECK --> SEQ_MODEL["SequenceModelConfig"]
            SEQ_CHECK --> SINGLE_MODEL["Single ModelConfig"]
        end
    end
```

### Core Loading Functions

The `hydra_config.py` module provides four main loading functions:

- **`load_experiment_config_from_hydra()`** - Converts experiment configuration using `OmegaConf.to_object()`
- **`load_algorithm_config_from_hydra()`** - Converts algorithm configuration using `OmegaConf.to_object()`
- **`load_task_config_from_hydra()`** - Converts task configuration and performs environment-specific validation
- **`load_model_config_from_hydra()`** - Handles both single models and `SequenceModelConfig` compositions

Sources: [benchmarl/hydra_config.py:84-135]()

## Experiment Creation from Hydra

The `load_experiment_from_hydra()` function orchestrates the creation of complete experiments by loading all required configuration components and assembling them into an `Experiment` instance.

```mermaid
graph TD
    subgraph "Experiment Loading Process"
        CFG["Hydra DictConfig"] --> LOAD_MAIN["load_experiment_from_hydra()"]
        TASK_NAME["task_name parameter"] --> LOAD_MAIN
        
        LOAD_MAIN --> LOAD_ALGO["load_algorithm_config_from_hydra()"]
        LOAD_MAIN --> LOAD_EXP["load_experiment_config_from_hydra()"]
        LOAD_MAIN --> LOAD_TASK["load_task_config_from_hydra()"]
        LOAD_MAIN --> LOAD_MODEL_ACTOR["load_model_config_from_hydra() [model]"]
        LOAD_MAIN --> LOAD_MODEL_CRITIC["load_model_config_from_hydra() [critic_model]"]
        
        subgraph "Configuration Assembly"
            ALGO_CFG["algorithm_config"]
            EXP_CFG["experiment_config"]
            TASK_CFG["task_config"]
            MODEL_CFG["model_config"]
            CRITIC_CFG["critic_model_config"]
        end
        
        LOAD_ALGO --> ALGO_CFG
        LOAD_EXP --> EXP_CFG
        LOAD_TASK --> TASK_CFG
        LOAD_MODEL_ACTOR --> MODEL_CFG
        LOAD_MODEL_CRITIC --> CRITIC_CFG
        
        ALGO_CFG --> EXPERIMENT["Experiment()"]
        EXP_CFG --> EXPERIMENT
        TASK_CFG --> EXPERIMENT
        MODEL_CFG --> EXPERIMENT
        CRITIC_CFG --> EXPERIMENT
    end
```

### Configuration Parameters

The experiment loading process requires several configuration components:

| Component | Config Key | Purpose |
|-----------|------------|---------|
| Algorithm | `cfg.algorithm` | Defines the MARL algorithm and its hyperparameters |
| Experiment | `cfg.experiment` | Sets training parameters, logging, and evaluation settings |
| Task | `cfg.task` | Specifies the environment and task-specific configuration |
| Actor Model | `cfg.model` | Defines the neural network architecture for actor networks |
| Critic Model | `cfg.critic_model` | Defines the neural network architecture for critic networks |

Sources: [benchmarl/hydra_config.py:33-61]()

## Experiment Reloading System

BenchMARL provides functionality to reload experiments from checkpoint files by automatically discovering and loading Hydra configuration metadata. This enables seamless experiment continuation and evaluation.

```mermaid
graph TB
    subgraph "Experiment Reloading Flow"
        RESTORE_FILE["restore_file path"] --> FIND_HYDRA["_find_hydra_folder()"]
        FIND_HYDRA --> HYDRA_CHECK{".hydra folder found?"}
        
        HYDRA_CHECK -->|No| FALLBACK["Experiment.reload_from_file()"]
        HYDRA_CHECK -->|Yes| LOAD_META["Load Hydra metadata"]
        
        LOAD_META --> OVERRIDES["Load overrides.yaml"]
        LOAD_META --> CONFIG["Load config.yaml"]
        
        subgraph "Configuration Reconstruction"
            OVERRIDES --> COMPOSE["compose() with overrides"]
            CONFIG --> COMPOSE
            COMPOSE --> TASK_NAME["Extract task_name"]
            COMPOSE --> ALGO_NAME["Extract algorithm_name"]
        end
        
        TASK_NAME --> LOAD_EXP["load_experiment_from_hydra()"]
        ALGO_NAME --> LOAD_EXP
        COMPOSE --> LOAD_EXP
        
        LOAD_EXP --> RELOADED["Reloaded Experiment"]
    end
```

### Metadata Discovery

The reloading system searches for Hydra metadata using `_find_hydra_folder()`, which looks for a `.hydra` directory within three levels above the checkpoint file. The metadata directory must contain:

- `config.yaml` - The composed configuration
- `overrides.yaml` - Command-line overrides used during original execution
- `hydra.yaml` - Hydra runtime configuration

### Configuration Reconstruction

The reloading process reconstructs the original configuration by:

1. Loading overrides from `overrides.yaml`
2. Composing the configuration with the original overrides
3. Extracting task and algorithm names from Hydra runtime choices
4. Updating configuration sections with stored values
5. Setting the restore file path in the experiment configuration

Sources: [benchmarl/hydra_config.py:137-192]()

## Integration with BenchMARL Components

Hydra integration touches multiple BenchMARL subsystems through configuration management and schema validation:

```mermaid
graph TB
    subgraph "Hydra Integration Points"
        HYDRA["Hydra Framework"] --> CLI["Command Line Interface"]
        HYDRA --> SCHEMAS["Configuration Schemas"]
        
        CLI --> RUN_PY["benchmarl/run.py"]
        SCHEMAS --> REGISTRIES["Component Registries"]
        
        REGISTRIES --> ALGO_REG["algorithm_config_registry"]
        REGISTRIES --> TASK_REG["_task_class_registry"]
        REGISTRIES --> MODEL_REG["model_config_registry"]
        
        subgraph "Configuration Flow"
            YAML_FILES["YAML Config Files"] --> COMPOSE["Hydra Composition"]
            COMPOSE --> VALIDATE["Schema Validation"]
            VALIDATE --> LOAD_FUNCS["Loading Functions"]
            LOAD_FUNCS --> COMPONENTS["BenchMARL Components"]
        end
        
        ALGO_REG --> VALIDATE
        TASK_REG --> VALIDATE
        MODEL_REG --> VALIDATE
    end
```

The integration enables:

- **Declarative Configuration**: YAML-based experiment definitions
- **Type Safety**: Dataclass schema validation for all configuration components
- **Composition**: Flexible mixing and matching of algorithms, tasks, and models
- **CLI Support**: Direct execution of experiments via command-line interface
- **Persistence**: Automatic saving and reloading of experiment configurations

Sources: [benchmarl/__init__.py:18-40](), [benchmarl/hydra_config.py:17-21]()

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarl/conf/task/vmas/dispersion.yaml](benchmarl/conf/task/vmas/dispersion.yaml)
- [benchmarl/conf/task/vmas/flocking.yaml](benchmarl/conf/task/vmas/flocking.yaml)
- [benchmarl/environments/vmas/dispersion.py](benchmarl/environments/vmas/dispersion.py)
- [benchmarl/environments/vmas/flocking.py](benchmarl/environments/vmas/flocking.py)
- [fine_tuned/smacv2/conf/config.yaml](fine_tuned/smacv2/conf/config.yaml)
- [fine_tuned/vmas/conf/config.yaml](fine_tuned/vmas/conf/config.yaml)

</details>



This document describes the structure and organization of YAML configuration files in BenchMARL, which define experiment parameters, algorithm settings, task configurations, and model architectures. Configuration files use Hydra's composition system to modularly combine different components.

For information about how Hydra integration works with BenchMARL's configuration system, see [Hydra Integration](#7.1). For details about the core experiment configuration classes and validation, see [Configuration Management](#3.2).

## Configuration File Architecture

BenchMARL's configuration system follows a hierarchical composition pattern where a main configuration file orchestrates the loading of specialized configuration files for different system components.

```mermaid
graph TB
    subgraph "Main Configuration"
        MAIN["config.yaml<br/>Main Orchestrator"]
    end
    
    subgraph "Component Configurations"
        EXP["experiment/<br/>base_experiment.yaml"]
        ALGO["algorithm/<br/>mappo.yaml, qmix.yaml, etc."]
        TASK["task/<br/>vmas/dispersion.yaml, etc."]
        MODEL["model/<br/>layers/mlp.yaml, etc."]
        CRITIC["model@critic_model<br/>Critic-specific model"]
    end
    
    subgraph "Configuration Schema"
        DATACLASS["Python Dataclasses<br/>TaskConfig, AlgorithmConfig"]
        VALIDATION["Type Validation<br/>MISSING field checks"]
    end
    
    MAIN --> EXP
    MAIN --> ALGO  
    MAIN --> TASK
    MAIN --> MODEL
    MAIN --> CRITIC
    
    TASK --> DATACLASS
    ALGO --> DATACLASS
    DATACLASS --> VALIDATION
    
    style MAIN fill:#e1f5fe
```

Sources: [fine_tuned/vmas/conf/config.yaml:1-12](), [fine_tuned/smacv2/conf/config.yaml:1-12]()

## Main Configuration File Structure

The main configuration file serves as the composition root and defines the overall experiment setup through Hydra's defaults system.

### Defaults Section

```yaml
defaults:
  - experiment: base_experiment
  - algorithm: ???
  - task: ???
  - model: layers/mlp
  - model@critic_model: layers/mlp
  - _self_
```

The defaults section specifies which configuration files to compose:

| Component | Purpose | Required |
|-----------|---------|----------|
| `experiment` | Base experiment parameters and training settings | Yes |
| `algorithm` | MARL algorithm configuration (e.g., MAPPO, QMIX) | Yes (marked with `???`) |
| `task` | Environment and task-specific parameters | Yes (marked with `???`) |
| `model` | Actor/policy model architecture | Yes |
| `model@critic_model` | Critic model architecture (can differ from actor) | Yes |
| `_self_` | Include current file's overrides last | Yes |

Sources: [fine_tuned/vmas/conf/config.yaml:1-7](), [fine_tuned/smacv2/conf/config.yaml:1-7]()

### Hydra Configuration

```yaml
hydra:
  searchpath:
    - pkg://benchmarl/conf
```

The Hydra section configures the search path to include BenchMARL's built-in configuration directory, allowing access to predefined algorithm, task, and model configurations.

Sources: [fine_tuned/vmas/conf/config.yaml:9-12](), [fine_tuned/smacv2/conf/config.yaml:9-12]()

## Experiment Configuration Overrides

Main configuration files can override experiment parameters to customize training behavior for specific scenarios.

### Training Parameters

```yaml
experiment:
  sampling_device: "cuda"
  train_device: "cuda" 
  buffer_device: "cuda"
  
  share_policy_params: True
  prefer_continuous_actions: True
  
  gamma: 0.9
  lr: 0.00005
  clip_grad_norm: True
  clip_grad_val: 5
```

| Parameter | Type | Purpose |
|-----------|------|---------|
| `sampling_device` | str | Device for environment sampling |
| `train_device` | str | Device for neural network training |
| `buffer_device` | str | Device for replay buffer storage |
| `share_policy_params` | bool | Whether agents share policy parameters |
| `prefer_continuous_actions` | bool | Use continuous actions when available |
| `gamma` | float | Discount factor for future rewards |
| `lr` | float | Learning rate for optimizers |
| `clip_grad_norm` | bool | Enable gradient norm clipping |
| `clip_grad_val` | float | Maximum gradient norm value |

Sources: [fine_tuned/vmas/conf/config.yaml:16-28](), [fine_tuned/smacv2/conf/config.yaml:16-28]()

### On-Policy vs Off-Policy Settings

The configuration system provides separate parameter sections for on-policy and off-policy algorithms:

```mermaid
graph LR
    subgraph "On-Policy Parameters"
        ON_FRAMES["on_policy_collected_frames_per_batch"]
        ON_ENVS["on_policy_n_envs_per_worker"]  
        ON_MINI["on_policy_n_minibatch_iters"]
        ON_SIZE["on_policy_minibatch_size"]
    end
    
    subgraph "Off-Policy Parameters"
        OFF_FRAMES["off_policy_collected_frames_per_batch"]
        OFF_ENVS["off_policy_n_envs_per_worker"]
        OFF_STEPS["off_policy_n_optimizer_steps"] 
        OFF_BATCH["off_policy_train_batch_size"]
        OFF_MEM["off_policy_memory_size"]
    end
    
    ALG_TYPE["Algorithm Type<br/>Determines Active Set"]
    ALG_TYPE --> ON_FRAMES
    ALG_TYPE --> OFF_FRAMES
```

Sources: [fine_tuned/vmas/conf/config.yaml:41-50](), [fine_tuned/smacv2/conf/config.yaml:40-49]()

## Task Configuration Files

Task configuration files define environment-specific parameters and are organized by environment type.

### VMAS Task Configuration

Task configurations extend base configurations and override specific parameters:

```yaml
# benchmarl/conf/task/vmas/dispersion.yaml
defaults:
  - vmas_dispersion_config
  - _self_

max_steps: 100
n_agents: 4
n_food: 4
share_reward: True
food_radius: 0.02
penalise_by_time: False
```

### Task Configuration Schema

Task configurations are validated against Python dataclasses that define required fields:

```python
# benchmarl/environments/vmas/dispersion.py
@dataclass  
class TaskConfig:
    max_steps: int = MISSING
    n_agents: int = MISSING
    n_food: int = MISSING
    share_reward: bool = MISSING
    food_radius: float = MISSING
    penalise_by_time: bool = MISSING
```

The `MISSING` constant indicates required fields that must be provided in the YAML configuration.

Sources: [benchmarl/conf/task/vmas/dispersion.yaml:1-13](), [benchmarl/environments/vmas/dispersion.py:10-18](), [benchmarl/conf/task/vmas/flocking.yaml:1-10](), [benchmarl/environments/vmas/flocking.py:10-16]()

## Configuration File Composition Flow

```mermaid
flowchart TD
    START["Hydra Loads Main Config"] --> DEFAULTS["Process Defaults Section"]
    DEFAULTS --> SEARCH["Search pkg://benchmarl/conf"]
    SEARCH --> LOAD_EXP["Load Base Experiment Config"]
    SEARCH --> LOAD_ALGO["Load Algorithm Config"]
    SEARCH --> LOAD_TASK["Load Task Config"]  
    SEARCH --> LOAD_MODEL["Load Model Configs"]
    
    LOAD_TASK --> VALIDATE["Validate Against TaskConfig Dataclass"]
    VALIDATE --> MERGE["Merge All Configurations"]
    MERGE --> OVERRIDE["Apply Main Config Overrides"]
    OVERRIDE --> FINAL["Final ExperimentConfig Object"]
    
    LOAD_EXP --> MERGE
    LOAD_ALGO --> MERGE
    LOAD_MODEL --> MERGE
    
    style START fill:#e1f5fe
    style FINAL fill:#e8f5e8
```

Sources: [fine_tuned/vmas/conf/config.yaml:1-63](), [fine_tuned/smacv2/conf/config.yaml:1-62]()

## Environment-Specific Configuration Patterns

Different environments require different configuration structures while maintaining consistency through the dataclass schema pattern.

### Configuration Directory Structure

```
benchmarl/conf/
├── experiment/
│   └── base_experiment.yaml
├── algorithm/  
│   ├── mappo.yaml
│   ├── qmix.yaml
│   └── ...
├── task/
│   ├── vmas/
│   │   ├── dispersion.yaml
│   │   ├── flocking.yaml
│   │   └── ...
│   ├── pettingzoo/
│   ├── smacv2/
│   └── ...
└── model/
    └── layers/
        ├── mlp.yaml
        ├── cnn.yaml
        └── ...
```

Each task configuration follows the pattern of extending a base configuration and providing environment-specific overrides, with validation ensured through corresponding Python dataclasses.

Sources: [benchmarl/conf/task/vmas/dispersion.yaml:1-13](), [benchmarl/environments/vmas/dispersion.py:10-18](), [benchmarl/conf/task/vmas/flocking.yaml:1-10](), [benchmarl/environments/vmas/flocking.py:10-16]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarl/algorithms/common.py](benchmarl/algorithms/common.py)
- [benchmarl/conf/experiment/base_experiment.yaml](benchmarl/conf/experiment/base_experiment.yaml)
- [benchmarl/experiment/experiment.py](benchmarl/experiment/experiment.py)
- [benchmarl/experiment/logger.py](benchmarl/experiment/logger.py)
- [benchmarl/utils.py](benchmarl/utils.py)
- [docs/source/concepts/features.rst](docs/source/concepts/features.rst)

</details>



This document covers the advanced functionality available in BenchMARL for production-level experiment management, including logging systems, checkpointing, evaluation pipelines, device management, and extensibility features. For basic experiment setup and configuration, see [Core Concepts](#3). For extending BenchMARL with custom components, see [Extending BenchMARL](#8.2).

## Logging System

BenchMARL provides a comprehensive logging infrastructure that supports multiple backends and formats through the `Logger` class and integrated reporting systems.

### Multi-Backend Logging Architecture

```mermaid
graph TB
    subgraph "Logger System"
        Logger["Logger"]
        LoggerConfig["ExperimentConfig.loggers"]
        
        Logger --> TensorBoard["TensorboardLogger"]
        Logger --> WandB["WandbLogger"] 
        Logger --> CSV["CSVLogger"]
        Logger --> MLFlow["MLFlowLogger"]
    end
    
    subgraph "Data Collection"
        CollectionMetrics["log_collection()"]
        TrainingMetrics["log_training()"]
        EvaluationMetrics["log_evaluation()"]
        HyperParams["log_hparams()"]
    end
    
    subgraph "Output Formats"
        JsonWriter["JsonWriter"]
        VideoFrames["Video Rendering"]
        Metrics["Scalar Metrics"]
        HParams["Hyperparameters"]
    end
    
    LoggerConfig --> Logger
    CollectionMetrics --> Logger
    TrainingMetrics --> Logger
    EvaluationMetrics --> Logger
    HyperParams --> Logger
    
    Logger --> JsonWriter
    Logger --> VideoFrames
    Logger --> Metrics
    Logger --> HParams
    
    JsonWriter --> MarLEval["MARL-Eval Compatible JSON"]
```

The logging system automatically tracks training metrics, collection statistics, evaluation results, and hyperparameters across all configured backends. The `Logger` class coordinates between different logger implementations and handles format conversion.

**Sources:** [benchmarl/experiment/logger.py:29-84](), [benchmarl/conf/experiment/base_experiment.yaml:102-111]()

### Metrics Collection and Reporting

```mermaid
graph LR
    subgraph "Collection Phase"
        Batch["TensorDictBase batch"]
        GlobalDone["_get_global_done()"]
        GroupRewards["_log_individual_and_group_rewards()"]
    end
    
    subgraph "Training Phase"  
        TrainingTD["training_td"]
        LossValues["Loss Values"]
        GradNorms["Gradient Norms"]
    end
    
    subgraph "Evaluation Phase"
        Rollouts["List[TensorDictBase]"]
        VideoFrames["video_frames"]
        EpisodeRewards["Episode Rewards"]
    end
    
    Batch --> GlobalDone
    GlobalDone --> GroupRewards
    
    TrainingTD --> LossValues
    LossValues --> GradNorms
    
    Rollouts --> EpisodeRewards
    Rollouts --> VideoFrames
    
    GroupRewards --> JsonWriter
    LossValues --> JsonWriter  
    EpisodeRewards --> JsonWriter
```

The system automatically extracts and logs relevant metrics from training batches, loss computations, and evaluation rollouts. Group-level and agent-level statistics are computed and aggregated appropriately.

**Sources:** [benchmarl/experiment/logger.py:113-165](), [benchmarl/experiment/logger.py:176-260]()

## Checkpointing and State Management

BenchMARL implements comprehensive state persistence through the checkpointing system, enabling experiment resumption and model deployment.

### State Dictionary Architecture

```mermaid
graph TB
    subgraph "Experiment State"
        ExperimentState["state_dict()"]
        TotalTime["total_time"]
        TotalFrames["total_frames"] 
        ItersPerfomed["n_iters_performed"]
        MeanReturn["mean_return"]
    end
    
    subgraph "Algorithm State"
        LossModules["loss_{group}"]
        ReplayBuffers["buffer_{group}"]
        Collector["collector"]
    end
    
    subgraph "Persistence Layer"
        CheckpointFile["checkpoint_{frames}.pt"]
        ConfigPickle["config.pkl"]
        KeepCheckpoints["keep_checkpoints_num"]
    end
    
    ExperimentState --> TotalTime
    ExperimentState --> TotalFrames
    ExperimentState --> ItersPerfomed  
    ExperimentState --> MeanReturn
    
    ExperimentState --> LossModules
    ExperimentState --> ReplayBuffers
    ExperimentState --> Collector
    
    LossModules --> CheckpointFile
    ReplayBuffers --> CheckpointFile
    Collector --> CheckpointFile
    
    CheckpointFile --> ConfigPickle
    CheckpointFile --> KeepCheckpoints
```

The checkpointing system captures complete experiment state including training progress, model parameters, optimizer states, and replay buffer contents. Automatic checkpoint rotation prevents disk space issues.

**Sources:** [benchmarl/experiment/experiment.py:947-965](), [benchmarl/experiment/experiment.py:967-1012]()

### Checkpoint Management and Restoration

The system provides flexible checkpoint management with configurable intervals and automatic cleanup:

| Configuration Parameter | Purpose | Default |
|------------------------|---------|---------|
| `checkpoint_interval` | Frames between checkpoints | 0 (disabled) |
| `checkpoint_at_end` | Save final checkpoint | False |
| `keep_checkpoints_num` | Max checkpoints to retain | 3 |
| `restore_file` | Checkpoint file to load | null |
| `restore_map_location` | Device mapping for loading | null |

**Sources:** [benchmarl/conf/experiment/base_experiment.yaml:123-130](), [benchmarl/experiment/experiment.py:376-377]()

## Evaluation and Rendering

The evaluation system provides comprehensive model assessment with optional video rendering and configurable evaluation protocols.

### Evaluation Pipeline Architecture

```mermaid
graph TB
    subgraph "Evaluation Trigger"
        EvaluationInterval["evaluation_interval"]
        EvaluationCheck["total_frames % evaluation_interval == 0"]
    end
    
    subgraph "Evaluation Execution"
        EvaluationLoop["_evaluation_loop()"]
        StaticSeed["evaluation_static"]
        DeterministicActions["evaluation_deterministic_actions"]
        EvaluationEpisodes["evaluation_episodes"]
    end
    
    subgraph "Rollout Collection"
        TestEnv["test_env"]
        Policy["policy"]
        MaxSteps["max_steps"]
        RenderCallback["render_callback"]
    end
    
    subgraph "Output Generation"
        Rollouts["List[TensorDictBase]"]
        VideoFrames["video_frames"]
        EvalMetrics["evaluation metrics"]
    end
    
    EvaluationInterval --> EvaluationCheck
    EvaluationCheck --> EvaluationLoop
    
    EvaluationLoop --> StaticSeed
    EvaluationLoop --> DeterministicActions
    EvaluationLoop --> EvaluationEpisodes
    
    StaticSeed --> TestEnv
    DeterministicActions --> Policy
    EvaluationEpisodes --> MaxSteps
    
    TestEnv --> Rollouts
    RenderCallback --> VideoFrames
    Policy --> EvalMetrics
    
    Rollouts --> EvalMetrics
    VideoFrames --> EvalMetrics
```

The evaluation system runs periodically during training and supports both deterministic and stochastic evaluation modes. Video rendering captures the first evaluation episode when enabled.

**Sources:** [benchmarl/experiment/experiment.py:881-944](), [benchmarl/conf/experiment/base_experiment.yaml:89-101]()

## Device Management

BenchMARL supports heterogeneous device configurations for optimal performance across different hardware setups.

### Multi-Device Architecture

```mermaid
graph TB
    subgraph "Device Configuration"
        SamplingDevice["sampling_device"]
        TrainDevice["train_device"] 
        BufferDevice["buffer_device"]
    end
    
    subgraph "Data Collection"
        EnvSimulation["Environment Simulation"]
        PolicyExecution["Policy Execution"]
        Collector["SyncDataCollector"]
    end
    
    subgraph "Training Pipeline"
        LossComputation["Loss Computation"]
        GradientUpdates["Gradient Updates"]
        ParameterSync["Parameter Synchronization"]
    end
    
    subgraph "Memory Management"
        ReplayBuffer["Replay Buffer Storage"]
        DiskStorage["LazyMemmapStorage"]
        TensorStorage["LazyTensorStorage"]
    end
    
    SamplingDevice --> EnvSimulation
    SamplingDevice --> PolicyExecution
    SamplingDevice --> Collector
    
    TrainDevice --> LossComputation
    TrainDevice --> GradientUpdates
    TrainDevice --> ParameterSync
    
    BufferDevice --> ReplayBuffer
    BufferDevice --> DiskStorage
    BufferDevice --> TensorStorage
```

The device management system allows independent device assignment for collection, training, and storage operations, enabling optimal resource utilization and memory management.

**Sources:** [benchmarl/conf/experiment/base_experiment.yaml:5-11](), [benchmarl/algorithms/common.py:180-191]()

### Storage Backend Selection

| Buffer Device | Storage Type | Use Case |
|---------------|--------------|----------|
| `"cpu"` | `LazyTensorStorage` | CPU-based buffer storage |
| `"cuda"` | `LazyTensorStorage` | GPU-based buffer storage |
| `"disk"` | `LazyMemmapStorage` | Disk-based storage for large buffers |

**Sources:** [benchmarl/algorithms/common.py:180-191]()

## Callback System

BenchMARL provides a flexible callback system for custom experiment monitoring and intervention through the `Callback` interface.

### Callback Hook Points

```mermaid
graph TB
    subgraph "Experiment Lifecycle"
        Setup["_on_setup()"]
        BatchCollected["_on_batch_collected()"]
        TrainStep["_on_train_step()"]
        TrainEnd["_on_train_end()"]
        EvaluationEnd["_on_evaluation_end()"]
    end
    
    subgraph "Callback Interface"
        OnSetup["on_setup()"]
        OnBatchCollected["on_batch_collected()"]
        OnTrainStep["on_train_step()"]
        OnTrainEnd["on_train_end()"]
        OnEvaluationEnd["on_evaluation_end()"]
    end
    
    subgraph "Callback Implementation"
        CustomCallback["Custom Callback"]
        CallbackLogic["User-Defined Logic"]
        CallbackReturn["Optional Return Values"]
    end
    
    Setup --> OnSetup
    BatchCollected --> OnBatchCollected
    TrainStep --> OnTrainStep
    TrainEnd --> OnTrainEnd
    EvaluationEnd --> OnEvaluationEnd
    
    OnSetup --> CustomCallback
    OnBatchCollected --> CustomCallback
    OnTrainStep --> CustomCallback
    OnTrainEnd --> CustomCallback
    OnEvaluationEnd --> CustomCallback
    
    CustomCallback --> CallbackLogic
    CallbackLogic --> CallbackReturn
```

The callback system enables custom monitoring, logging, early stopping, and other intervention strategies without modifying core experiment code.

**Sources:** [benchmarl/experiment/experiment.py:317-347](), [benchmarl/experiment/callback.py]()

## Advanced Configuration

Advanced experiment configuration enables fine-tuning of performance, memory usage, and training dynamics through the `ExperimentConfig` dataclass.

### Performance and Memory Configuration

| Configuration Category | Key Parameters | Purpose |
|------------------------|----------------|---------|
| **Collection** | `parallel_collection`, `collect_with_grad` | Collection strategy optimization |
| **Memory** | `buffer_device`, `off_policy_memory_size` | Memory management |
| **Training** | `clip_grad_norm`, `clip_grad_val` | Gradient clipping |
| **Exploration** | `exploration_eps_init`, `exploration_anneal_frames` | Exploration strategy |

### Batch Size and Training Configuration

```mermaid
graph LR
    subgraph "On-Policy Settings"
        OnPolicyFrames["on_policy_collected_frames_per_batch"]
        OnPolicyEnvs["on_policy_n_envs_per_worker"]
        OnPolicyMinibatch["on_policy_minibatch_size"]
        OnPolicyIters["on_policy_n_minibatch_iters"]
    end
    
    subgraph "Off-Policy Settings"
        OffPolicyFrames["off_policy_collected_frames_per_batch"]
        OffPolicyEnvs["off_policy_n_envs_per_worker"]
        OffPolicyBatch["off_policy_train_batch_size"]
        OffPolicySteps["off_policy_n_optimizer_steps"]
    end
    
    subgraph "Computed Values"
        TrainBatchSize["train_batch_size()"]
        TrainMinibatchSize["train_minibatch_size()"]
        OptimizerSteps["n_optimizer_steps()"]
    end
    
    OnPolicyFrames --> TrainBatchSize
    OnPolicyMinibatch --> TrainMinibatchSize
    OnPolicyIters --> OptimizerSteps
    
    OffPolicyBatch --> TrainBatchSize
    OffPolicyBatch --> TrainMinibatchSize
    OffPolicySteps --> OptimizerSteps
```

The configuration system automatically computes derived training parameters based on whether algorithms are on-policy or off-policy, ensuring optimal batch sizing and training frequency.

**Sources:** [benchmarl/experiment/experiment.py:54-315](), [benchmarl/conf/experiment/base_experiment.yaml:54-86]()

---

# Page: Experiment Management

# Experiment Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarl/algorithms/common.py](benchmarl/algorithms/common.py)
- [benchmarl/conf/experiment/base_experiment.yaml](benchmarl/conf/experiment/base_experiment.yaml)
- [benchmarl/experiment/experiment.py](benchmarl/experiment/experiment.py)
- [benchmarl/experiment/logger.py](benchmarl/experiment/logger.py)
- [benchmarl/utils.py](benchmarl/utils.py)
- [docs/source/concepts/features.rst](docs/source/concepts/features.rst)

</details>



This page covers the advanced experiment management features in BenchMARL, including logging, checkpointing, evaluation, rendering, device management, and callbacks. These features enable robust experiment tracking, reproducibility, and monitoring of training progress.

For core experiment concepts and configuration basics, see [Experiment System](#3.1). For extending BenchMARL with custom components, see [Extending BenchMARL](#8.2).

## Logging System

BenchMARL provides a unified logging interface that supports multiple backend loggers through the `Logger` class. The system integrates with TorchRL's logging ecosystem and supports CSV, WandB, TensorBoard, and MLflow backends.

### Logger Architecture

```mermaid
graph TB
    subgraph "Experiment"
        EXP["Experiment"]
        CONFIG["ExperimentConfig"]
    end
    
    subgraph "Logger System"
        LOGGER["Logger"]
        JSON["JsonWriter"]
    end
    
    subgraph "Backend Loggers"
        WANDB["WandbLogger"]
        CSV["CSVLogger"] 
        TB["TensorboardLogger"]
        MFLOW["MLflowLogger"]
    end
    
    subgraph "Logged Data"
        COLLECTION["Collection Metrics"]
        TRAINING["Training Metrics"]
        EVAL["Evaluation Metrics"]
        VIDEO["Video Recordings"]
        HPARAMS["Hyperparameters"]
    end
    
    EXP --> LOGGER
    CONFIG --> LOGGER
    LOGGER --> JSON
    LOGGER --> WANDB
    LOGGER --> CSV
    LOGGER --> TB
    LOGGER --> MFLOW
    
    COLLECTION --> LOGGER
    TRAINING --> LOGGER
    EVAL --> LOGGER
    VIDEO --> LOGGER
    HPARAMS --> LOGGER
```

The `Logger` class coordinates multiple backend loggers and handles different data types:

- **Collection metrics**: Episode rewards, step rewards, environment info
- **Training metrics**: Loss values, gradient norms, optimizer statistics  
- **Evaluation metrics**: Episode returns, episode lengths, success rates
- **Video recordings**: Rendered evaluation episodes
- **Hyperparameters**: All configuration parameters

Sources: [benchmarl/experiment/logger.py:29-84](), [benchmarl/experiment/experiment.py:613-646]()

### Configuration

Logger backends are specified in the experiment configuration:

| Parameter | Type | Description |
|-----------|------|-------------|
| `loggers` | List[str] | List of logger names: "wandb", "csv", "tensorboard", "mflow" |
| `project_name` | str | Project name for loggers (especially WandB) |
| `wandb_extra_kwargs` | Dict | Additional arguments passed to WandB |
| `create_json` | bool | Whether to create JSON output compatible with marl-eval |

Sources: [benchmarl/conf/experiment/base_experiment.yaml:102-111]()

### Data Collection and Logging

The experiment automatically logs metrics at different phases:

```mermaid
graph LR
    subgraph "Training Loop"
        COLLECT["Data Collection"]
        TRAIN["Training Step"]
        EVAL["Evaluation"]
    end
    
    subgraph "Logging Calls"
        LOG_COLLECT["log_collection()"]
        LOG_TRAIN["log_training()"]
        LOG_EVAL["log_evaluation()"]
    end
    
    COLLECT --> LOG_COLLECT
    TRAIN --> LOG_TRAIN
    EVAL --> LOG_EVAL
    
    LOG_COLLECT --> METRICS1["Episode rewards<br/>Environment info<br/>Collection timing"]
    LOG_TRAIN --> METRICS2["Loss values<br/>Gradient norms<br/>Training timing"]
    LOG_EVAL --> METRICS3["Evaluation returns<br/>Episode lengths<br/>Videos"]
```

Sources: [benchmarl/experiment/experiment.py:713-718](), [benchmarl/experiment/experiment.py:746-748](), [benchmarl/experiment/experiment.py:937-942]()

## Checkpointing and State Management

BenchMARL provides automatic checkpointing functionality to save and restore experiment state, enabling training resumption and reproducible evaluation.

### Checkpoint Configuration

| Parameter | Type | Description |
|-----------|------|-------------|
| `checkpoint_interval` | int | Frames between checkpoints (0 disables) |
| `checkpoint_at_end` | bool | Whether to save checkpoint when training completes |
| `keep_checkpoints_num` | int | Number of checkpoints to retain (null keeps all) |
| `save_folder` | str | Directory for experiment outputs |
| `restore_file` | str | Path to checkpoint file for restoration |

Sources: [benchmarl/conf/experiment/base_experiment.yaml:113-130]()

### State Dictionary Components

The experiment state includes all components necessary for exact restoration:

```mermaid
graph TB
    subgraph "Experiment State"
        STATE["Experiment Stats"]
        LOSSES["Loss Modules"]
        BUFFERS["Replay Buffers"]
        COLLECTOR["Data Collector"]
    end
    
    subgraph "Experiment Stats"
        TOTAL_TIME["total_time"]
        TOTAL_FRAMES["total_frames"] 
        N_ITERS["n_iters_performed"]
        MEAN_RET["mean_return"]
    end
    
    subgraph "Per-Group Components"
        LOSS_GROUP["loss_{group}"]
        BUFFER_GROUP["buffer_{group}"]
    end
    
    STATE --> TOTAL_TIME
    STATE --> TOTAL_FRAMES
    STATE --> N_ITERS
    STATE --> MEAN_RET
    
    LOSSES --> LOSS_GROUP
    BUFFERS --> BUFFER_GROUP
```

Sources: [benchmarl/experiment/experiment.py:947-965]()

### Checkpoint Lifecycle

```mermaid
graph TD
    START["Experiment Start"]
    CHECK_RESTORE{"restore_file<br/>specified?"}
    LOAD["Load Checkpoint"]
    SETUP["Setup Components"]
    TRAIN_LOOP["Training Loop"]
    CHECK_INTERVAL{"checkpoint_interval<br/>reached?"}
    SAVE["Save Checkpoint"]
    CHECK_END{"Training<br/>Complete?"}
    END_SAVE["Final Checkpoint"]
    FINISH["Experiment End"]
    
    START --> CHECK_RESTORE
    CHECK_RESTORE -->|Yes| LOAD
    CHECK_RESTORE -->|No| SETUP
    LOAD --> SETUP
    SETUP --> TRAIN_LOOP
    TRAIN_LOOP --> CHECK_INTERVAL
    CHECK_INTERVAL -->|Yes| SAVE
    CHECK_INTERVAL -->|No| CHECK_END
    SAVE --> CHECK_END
    CHECK_END -->|No| TRAIN_LOOP
    CHECK_END -->|Yes| END_SAVE
    END_SAVE --> FINISH
```

Sources: [benchmarl/experiment/experiment.py:376-378](), [benchmarl/experiment/experiment.py:796-804]()

## Evaluation System

BenchMARL includes a comprehensive evaluation system that runs periodically during training and can be executed standalone for trained models.

### Evaluation Configuration

| Parameter | Type | Description |
|-----------|------|-------------|
| `evaluation` | bool | Whether to run evaluation during training |
| `evaluation_interval` | int | Frames between evaluation runs |
| `evaluation_episodes` | int | Number of episodes per evaluation |
| `evaluation_deterministic_actions` | bool | Use deterministic policy during evaluation |
| `evaluation_static` | bool | Use static seed for reproducible evaluation |

Sources: [benchmarl/conf/experiment/base_experiment.yaml:89-100]()

### Evaluation Process

```mermaid
graph TB
    subgraph "Evaluation Loop"
        START["Start Evaluation"]
        SEED{"evaluation_static?"}
        SET_SEED["Set Static Seed"]
        CONFIG_POLICY["Configure Policy"]
        RUN_EPISODES["Run Episodes"]
        PROCESS["Process Results"]
        LOG["Log Metrics"]
    end
    
    subgraph "Policy Configuration"
        DETERM{"deterministic_actions?"}
        SET_DETERM["Deterministic Mode"]
        SET_RANDOM["Random Mode"]
    end
    
    subgraph "Episode Execution"
        SINGLE{"Vectorized Env?"}
        BATCH_ROLLOUT["Batch Rollout"]
        SEQUENTIAL["Sequential Episodes"]
    end
    
    START --> SEED
    SEED -->|Yes| SET_SEED
    SEED -->|No| CONFIG_POLICY
    SET_SEED --> CONFIG_POLICY
    CONFIG_POLICY --> DETERM
    DETERM -->|Yes| SET_DETERM
    DETERM -->|No| SET_RANDOM
    SET_DETERM --> RUN_EPISODES
    SET_RANDOM --> RUN_EPISODES
    RUN_EPISODES --> SINGLE
    SINGLE -->|Yes| BATCH_ROLLOUT
    SINGLE -->|No| SEQUENTIAL
    BATCH_ROLLOUT --> PROCESS
    SEQUENTIAL --> PROCESS
    PROCESS --> LOG
```

Sources: [benchmarl/experiment/experiment.py:881-945]()

## Rendering and Video Recording

BenchMARL supports automatic video recording during evaluation for supported environments, providing visual monitoring of agent behavior.

### Rendering Configuration

Video recording is controlled by the `render` parameter in the experiment configuration. When enabled, videos are recorded for the first evaluation episode and logged to the specified backends.

### Video Processing Pipeline

```mermaid
graph LR
    subgraph "Rendering Pipeline"
        ENV["Environment"]
        CALLBACK["Render Callback"]
        FRAMES["Video Frames"]
        PROCESS["Frame Processing"]
        BACKENDS["Logger Backends"]
    end
    
    subgraph "Backend Handling"
        WANDB_VID["WandB Video"]
        OTHER_VID["Other Loggers"]
        SIZE_CHECK["Size Adjustment"]
    end
    
    ENV --> CALLBACK
    CALLBACK --> FRAMES
    FRAMES --> PROCESS
    PROCESS --> BACKENDS
    BACKENDS --> WANDB_VID
    BACKENDS --> SIZE_CHECK
    SIZE_CHECK --> OTHER_VID
```

The system handles different logger requirements:
- **WandB**: Supports arbitrary video dimensions
- **Other loggers**: Require even dimensions for compatibility

Sources: [benchmarl/experiment/logger.py:241-259](), [benchmarl/experiment/experiment.py:899-910]()

## Device Management

BenchMARL supports heterogeneous device configurations, allowing different components to run on different devices for optimal performance.

### Device Configuration

| Parameter | Type | Description |
|-----------|------|-------------|
| `sampling_device` | str | Device for environment simulation and data collection |
| `train_device` | str | Device for training computations |
| `buffer_device` | str | Device for replay buffer storage ("disk" for disk storage) |

### Device Usage Patterns

```mermaid
graph TB
    subgraph "Device Allocation"
        SAMPLE_DEV["sampling_device"]
        TRAIN_DEV["train_device"] 
        BUFFER_DEV["buffer_device"]
    end
    
    subgraph "Components"
        ENV["Environments"]
        COLLECTOR["Data Collector"]
        POLICY["Policies"]
        LOSSES["Loss Modules"]
        BUFFERS["Replay Buffers"]
    end
    
    subgraph "Optimizations"
        GPU_SIM["GPU Simulation"]
        GPU_TRAIN["GPU Training"]
        DISK_BUFFER["Disk Storage"]
    end
    
    SAMPLE_DEV --> ENV
    SAMPLE_DEV --> COLLECTOR
    TRAIN_DEV --> POLICY
    TRAIN_DEV --> LOSSES
    BUFFER_DEV --> BUFFERS
    
    ENV --> GPU_SIM
    POLICY --> GPU_TRAIN
    BUFFERS --> DISK_BUFFER
```

For vectorized environments like VMAS, using `sampling_device="cuda"` and `train_device="cuda"` provides significant performance improvements by keeping all computations on GPU.

Sources: [benchmarl/conf/experiment/base_experiment.yaml:5-11](), [benchmarl/algorithms/common.py:180-190]()

## Callback System

BenchMARL provides a callback system for custom monitoring and intervention during training. Callbacks can observe and modify experiment behavior at key lifecycle points.

### Callback Interface

The `Callback` base class defines hooks for different experiment phases:

| Method | Description | When Called |
|--------|-------------|-------------|
| `on_setup()` | Called after experiment setup | Once at experiment start |
| `on_batch_collected()` | Called after data collection | Every training iteration |
| `on_train_step()` | Called during training step | Every optimizer step |
| `on_train_end()` | Called after training step | Every training iteration |
| `on_evaluation_end()` | Called after evaluation | Every evaluation interval |

### Callback Integration

```mermaid
graph TB
    subgraph "Experiment Lifecycle"
        SETUP["Experiment Setup"]
        COLLECT["Data Collection"]
        TRAIN["Training Step"]
        EVAL["Evaluation"]
    end
    
    subgraph "Callback Hooks"
        ON_SETUP["on_setup()"]
        ON_BATCH["on_batch_collected()"]
        ON_TRAIN_STEP["on_train_step()"]
        ON_TRAIN_END["on_train_end()"]
        ON_EVAL["on_evaluation_end()"]
    end
    
    SETUP --> ON_SETUP
    COLLECT --> ON_BATCH
    TRAIN --> ON_TRAIN_STEP
    TRAIN --> ON_TRAIN_END
    EVAL --> ON_EVAL
```

Callbacks receive relevant data at each hook point, enabling custom logging, analysis, or training modifications. The `on_train_step()` callback can return additional loss values to be logged.

Sources: [benchmarl/experiment/callback.py](), [benchmarl/experiment/experiment.py:722](), [benchmarl/experiment/experiment.py:751](), [benchmarl/experiment/experiment.py:853-855](), [benchmarl/experiment/experiment.py:944]()

---

# Page: Extending BenchMARL

# Extending BenchMARL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [benchmarl/hydra_config.py](benchmarl/hydra_config.py)
- [benchmarl/models/__init__.py](benchmarl/models/__init__.py)
- [docs/source/concepts/components.rst](docs/source/concepts/components.rst)
- [docs/source/usage/notebooks.rst](docs/source/usage/notebooks.rst)
- [examples/extending/task/README.md](examples/extending/task/README.md)
- [examples/extending/task/environments/customenv/common.py](examples/extending/task/environments/customenv/common.py)

</details>



This document covers how to extend BenchMARL with custom algorithms, environments, tasks, and models. BenchMARL's core design principle is to provide standardized interfaces that allow researchers to integrate new solutions while leveraging existing implementations for fair benchmarking. For general configuration management, see [Configuration System](#7). For specific algorithm or model implementations, see [Algorithms](#4) and [Models](#6).

## Extension Architecture Overview

BenchMARL uses a component-based architecture where algorithms, environments, tasks, and models are pluggable components registered through centralized registry systems. Each component type implements abstract base classes with standardized interfaces.

```mermaid
graph TB
    subgraph "Extension Points"
        ALGO_EXT["Custom Algorithm<br/>extends AlgorithmConfig"]
        ENV_EXT["Custom Environment<br/>extends TaskClass"] 
        TASK_EXT["Custom Task<br/>extends Task"]
        MODEL_EXT["Custom Model<br/>extends ModelConfig"]
    end
    
    subgraph "Registry Systems"
        ALGO_REG["algorithm_config_registry<br/>hydra_config.py"]
        TASK_REG["task_config_registry<br/>environments/__init__.py"]
        MODEL_REG["model_config_registry<br/>models/__init__.py"]
    end
    
    subgraph "Base Abstractions"
        ALGO_BASE["AlgorithmConfig<br/>algorithms/common.py"]
        TASK_BASE["Task + TaskClass<br/>environments/common.py"]
        MODEL_BASE["ModelConfig<br/>models/common.py"]
    end
    
    subgraph "Configuration System"
        HYDRA["Hydra Composition<br/>hydra_config.py"]
        YAML["YAML Config Files<br/>conf/ directory"]
        EXPERIMENT["Experiment<br/>experiment/experiment.py"]
    end
    
    ALGO_EXT --> ALGO_BASE
    ENV_EXT --> TASK_BASE
    TASK_EXT --> TASK_BASE
    MODEL_EXT --> MODEL_BASE
    
    ALGO_EXT --> ALGO_REG
    TASK_EXT --> TASK_REG
    MODEL_EXT --> MODEL_REG
    
    ALGO_REG --> HYDRA
    TASK_REG --> HYDRA
    MODEL_REG --> HYDRA
    
    HYDRA --> YAML
    HYDRA --> EXPERIMENT
```

Sources: [benchmarl/algorithms/common.py](), [benchmarl/environments/common.py](), [benchmarl/models/common.py](), [benchmarl/hydra_config.py](), [README.md:321-335]()

## Algorithm Extension Interface

Custom algorithms must implement the `AlgorithmConfig` abstract base class and provide TorchRL-compatible components for training.

### Algorithm Implementation Pattern

```mermaid
graph TD
    subgraph "Algorithm Implementation"
        CONFIG["AlgorithmConfig<br/>dataclass definition"]
        LOSS["get_loss_modules()<br/>returns TorchRL losses"]
        REPLAY["get_replay_buffer()<br/>returns replay buffer"]
        POLICY["get_policy()<br/>returns policy modules"]
        CRITIC["get_critic()<br/>returns critic modules"]
    end
    
    subgraph "Configuration System"
        YAML_ALGO["conf/algorithm/custom.yaml<br/>algorithm parameters"]
        HYDRA_LOAD["load_algorithm_config_from_hydra()<br/>hydra_config.py:97"]
    end
    
    subgraph "Training Integration"
        EXPERIMENT["Experiment.__init__()<br/>experiment/experiment.py"]
        COLLECTOR["DataCollector<br/>TorchRL component"]
        TRAINER["Algorithm.train()<br/>TorchRL integration"]
    end
    
    CONFIG --> LOSS
    CONFIG --> REPLAY  
    CONFIG --> POLICY
    CONFIG --> CRITIC
    
    YAML_ALGO --> HYDRA_LOAD
    HYDRA_LOAD --> CONFIG
    
    CONFIG --> EXPERIMENT
    EXPERIMENT --> COLLECTOR
    EXPERIMENT --> TRAINER
```

### Required Algorithm Methods

| Method | Return Type | Purpose |
|--------|------------|---------|
| `get_loss_modules()` | `List[TensorDictModule]` | Training loss functions |
| `get_replay_buffer()` | `ReplayBuffer` | Experience storage |
| `get_policy()` | `TensorDictModule` | Policy network |
| `get_critic()` | `TensorDictModule` | Value/critic network |
| `supports_continuous_actions()` | `bool` | Action space compatibility |
| `supports_discrete_actions()` | `bool` | Action space compatibility |
| `on_policy()` | `bool` | Training paradigm |

Sources: [benchmarl/algorithms/common.py](), [README.md:330]()

## Environment and Task Extension

Creating custom environments involves implementing both `Task` enumeration entries and `TaskClass` environment interfaces.

### Environment Extension Workflow

```mermaid
graph TB
    subgraph "Task Definition"
        TASK_ENUM["CustomEnvTask(Task)<br/>enum with task entries"]
        TASK_CLASS["CustomEnvClass(TaskClass)<br/>environment interface"]
        TASK_CONFIG["TaskConfig<br/>optional dataclass schema"]
    end
    
    subgraph "Configuration Files"
        TASK_YAML["conf/task/customenv/<br/>task_name.yaml"]
        DEFAULTS["defaults section<br/>optional schema reference"]
    end
    
    subgraph "Core Interface Methods"
        GET_ENV["get_env_fun()<br/>returns env constructor"]
        SPECS["observation_spec()<br/>action_spec()<br/>state_spec()"]
        SUPPORT["supports_continuous_actions()<br/>supports_discrete_actions()"]
        RENDER["has_render()<br/>max_steps()"]
        GROUP_MAP["group_map()<br/>agent grouping"]
    end
    
    subgraph "Registration"
        TASK_REG["task_config_registry<br/>environments/__init__.py"]
        HYDRA_LOAD["load_task_config_from_hydra()<br/>hydra_config.py:63"]
    end
    
    TASK_ENUM --> TASK_CLASS
    TASK_CLASS --> GET_ENV
    TASK_CLASS --> SPECS
    TASK_CLASS --> SUPPORT
    TASK_CLASS --> RENDER
    TASK_CLASS --> GROUP_MAP
    
    TASK_YAML --> DEFAULTS
    TASK_CONFIG --> DEFAULTS
    
    TASK_ENUM --> TASK_REG
    TASK_REG --> HYDRA_LOAD
```

### Task Implementation Requirements

The `TaskClass` abstract interface requires implementation of these core methods:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `get_env_fun()` | Environment constructor | `Callable[[], EnvBase]` |
| `observation_spec()` | Agent observation format | `CompositeSpec` |
| `action_spec()` | Agent action format | `CompositeSpec` |
| `group_map()` | Agent grouping structure | `Dict[str, List[str]]` |
| `supports_continuous_actions()` | Action space compatibility | `bool` |
| `supports_discrete_actions()` | Action space compatibility | `bool` |
| `max_steps()` | Episode length limit | `int` |

### Creating Tasks from New Environment

1. **Define Task Enumeration**: Create `CustomEnvTask(Task)` with task entries
2. **Implement TaskClass**: Create `CustomEnvClass(TaskClass)` with required methods  
3. **Create YAML Configs**: Add `conf/task/customenv/task_name.yaml` for each task
4. **Register Task**: Add `CustomEnvTask` to `benchmarl.environments.tasks` list
5. **Optional Schema**: Create `TaskConfig` dataclass for validation

### Creating Tasks from Existing Environment

1. **Add Task Entry**: Add `TASK_NAME = None` to existing `CustomEnvTask` enum
2. **Create YAML Config**: Add `conf/task/customenv/task_name.yaml`  
3. **Optional Schema**: Add `task_name.py` with `TaskConfig` dataclass

Sources: [examples/extending/task/README.md:1-51](), [examples/extending/task/environments/customenv/common.py:19-104]()

## Model Extension System

Custom models extend the `ModelConfig` base class and integrate with BenchMARL's parameter sharing and centralization patterns.

### Model Architecture Integration

```mermaid
graph TB
    subgraph "Model Configuration"
        MODEL_CONFIG["ModelConfig<br/>base configuration class"]
        CUSTOM_CONFIG["CustomModelConfig<br/>custom model parameters"]
        MODEL_REGISTRY["model_config_registry<br/>models/__init__.py:36"]
    end
    
    subgraph "Model Implementation"
        MODEL_CLASS["Model<br/>base model class"]
        CUSTOM_MODEL["CustomModel<br/>nn.Module implementation"]
        FORWARD["forward()<br/>tensor processing"]
    end
    
    subgraph "Composition Support"
        SEQUENCE["SequenceModel<br/>layer composition"]
        LAYER_CONFIG["layer configs<br/>individual components"]
        INTERMEDIATE["intermediate_sizes<br/>connection parameters"]
    end
    
    subgraph "Integration Patterns"
        ACTOR["Actor Network<br/>policy implementation"]
        CRITIC["Critic Network<br/>value estimation"]
        PARAM_SHARE["Parameter Sharing<br/>within agent groups"]
        CENTRAL["Centralization<br/>global state access"]
    end
    
    CUSTOM_CONFIG --> MODEL_CONFIG
    CUSTOM_CONFIG --> MODEL_REGISTRY
    CUSTOM_MODEL --> MODEL_CLASS
    CUSTOM_MODEL --> FORWARD
    
    MODEL_REGISTRY --> SEQUENCE
    SEQUENCE --> LAYER_CONFIG
    SEQUENCE --> INTERMEDIATE
    
    CUSTOM_MODEL --> ACTOR
    CUSTOM_MODEL --> CRITIC
    CUSTOM_MODEL --> PARAM_SHARE
    CUSTOM_MODEL --> CENTRAL
```

### Model Configuration Patterns

| Pattern | Description | Usage |
|---------|-------------|-------|
| **Decentralized** | Local observations only | `centralized=False` |
| **Centralized Local** | Local inputs, shared parameters | `centralized=True, share_params=True` |
| **Centralized Global** | Global state access | `centralized=True, input_has_state=True` |
| **Parameter Sharing** | Shared weights within group | `share_params=True` |
| **Sequence Composition** | Multiple layer combination | `SequenceModel` with layer configs |

### Model Registry Integration

Models are registered in `model_config_registry` dictionary mapping names to config classes:

```python
model_config_registry = {
    "mlp": MlpConfig,
    "gnn": GnnConfig, 
    "cnn": CnnConfig,
    "custom": CustomModelConfig,  # Your addition
}
```

Sources: [benchmarl/models/__init__.py:36-43](), [benchmarl/models/common.py](), [docs/source/concepts/components.rst:99-127]()

## Configuration and Registration Systems

BenchMARL uses Hydra for configuration composition and component loading through centralized registries.

### Hydra Integration Flow

```mermaid
graph TB
    subgraph "Configuration Loading"
        YAML_FILES["YAML Config Files<br/>conf/ directory"]
        HYDRA_COMPOSE["hydra.compose()<br/>configuration assembly"]
        OMEGACONF["OmegaConf.to_object()<br/>dataclass conversion"]
    end
    
    subgraph "Component Loading"
        LOAD_ALGO["load_algorithm_config_from_hydra()<br/>hydra_config.py:97"]
        LOAD_TASK["load_task_config_from_hydra()<br/>hydra_config.py:63"]
        LOAD_MODEL["load_model_config_from_hydra()<br/>hydra_config.py:110"]
        LOAD_EXP["load_experiment_config_from_hydra()<br/>hydra_config.py:84"]
    end
    
    subgraph "Registry Resolution"
        TASK_REGISTRY["task_config_registry<br/>environment lookup"]
        MODEL_REGISTRY["model_config_registry<br/>model class lookup"]
        CONFIG_CLASSES["AlgorithmConfig<br/>dataclass schemas"]
    end
    
    subgraph "Experiment Assembly"
        EXPERIMENT_INIT["Experiment.__init__()<br/>component integration"]
        LOAD_EXPERIMENT["load_experiment_from_hydra()<br/>hydra_config.py:33"]
    end
    
    YAML_FILES --> HYDRA_COMPOSE
    HYDRA_COMPOSE --> OMEGACONF
    
    OMEGACONF --> LOAD_ALGO
    OMEGACONF --> LOAD_TASK  
    OMEGACONF --> LOAD_MODEL
    OMEGACONF --> LOAD_EXP
    
    LOAD_TASK --> TASK_REGISTRY
    LOAD_MODEL --> MODEL_REGISTRY
    LOAD_ALGO --> CONFIG_CLASSES
    
    LOAD_ALGO --> LOAD_EXPERIMENT
    LOAD_TASK --> LOAD_EXPERIMENT
    LOAD_MODEL --> LOAD_EXPERIMENT
    LOAD_EXP --> LOAD_EXPERIMENT
    
    LOAD_EXPERIMENT --> EXPERIMENT_INIT
```

### Configuration Schema Validation

BenchMARL enforces type safety through dataclass schemas that validate configuration parameters:

| Component | Schema Location | Validation Function |
|-----------|----------------|-------------------|
| **Algorithms** | `AlgorithmConfig` classes | `OmegaConf.to_object()` |
| **Tasks** | `TaskConfig` dataclasses | `_type_check_task_config()` |
| **Models** | `ModelConfig` classes | `parse_model_config()` |
| **Experiments** | `ExperimentConfig` | Direct dataclass conversion |

### Experiment Reloading System

The system supports experiment restoration from checkpoints with full configuration reconstruction:

```mermaid
graph LR
    CHECKPOINT["Checkpoint File<br/>experiment state"]
    HYDRA_FOLDER["/.hydra/<br/>config metadata"]
    RELOAD_FUNC["reload_experiment_from_file()<br/>hydra_config.py:148"]
    EXPERIMENT_OBJ["Experiment Object<br/>fully restored"]
    
    CHECKPOINT --> RELOAD_FUNC
    HYDRA_FOLDER --> RELOAD_FUNC
    RELOAD_FUNC --> EXPERIMENT_OBJ
```

Sources: [benchmarl/hydra_config.py:33-192](), [benchmarl/environments/common.py](), [benchmarl/models/common.py]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/unittest/install_pettingzoo.sh](.github/unittest/install_pettingzoo.sh)
- [.github/workflows/torchrl_stable_tests.yml](.github/workflows/torchrl_stable_tests.yml)
- [benchmarl/environments/magent/common.py](benchmarl/environments/magent/common.py)
- [test/conftest.py](test/conftest.py)
- [test/test_meltingpot.py](test/test_meltingpot.py)

</details>



This document provides an overview of BenchMARL's development infrastructure, testing framework, and continuous integration setup. It covers the testing architecture, CI/CD pipelines, and development workflows for contributors.

For detailed information about the testing framework structure and fixtures, see [Testing Framework](#9.1). For specifics about continuous integration setup and dependency management, see [CI/CD and Dependencies](#9.2).

## Overview

BenchMARL employs a comprehensive testing strategy that validates algorithm implementations across multiple multi-agent environments. The testing framework is built on pytest and includes automated CI/CD pipelines that ensure code quality and compatibility across different environment dependencies.

The development infrastructure supports:
- **Environment-specific testing** for VMAS, PettingZoo, MeltingPot, SMACv2, and MAgent2
- **Algorithm validation** across all supported MARL algorithms
- **Model architecture testing** for various neural network configurations
- **Experiment lifecycle testing** including checkpointing and reloading
- **Automated dependency management** for optional environment packages

## Testing Architecture

### Test Framework Structure

```mermaid
graph TB
    subgraph "Test Configuration"
        conftest["conftest.py<br/>Pytest Fixtures"]
        exp_fixture["experiment_config<br/>ExperimentConfig Fixture"]
        model_fixtures["Model Config Fixtures<br/>mlp_sequence_config<br/>cnn_sequence_config<br/>gnn_sequence_config"]
    end
    
    subgraph "Test Categories"
        algo_tests["test_algorithm.py<br/>Algorithm Tests"]
        model_tests["test_models.py<br/>Model Tests"]
        task_tests["test_task.py<br/>Task Tests"]
        env_tests["Environment Tests<br/>test_vmas.py<br/>test_pettingzoo.py<br/>test_meltingpot.py"]
    end
    
    subgraph "Test Execution"
        pytest_runner["pytest<br/>Test Runner"]
        xvfb["xvfb-run<br/>Virtual Display"]
        coverage["Coverage Reports<br/>XML/HTML Output"]
    end
    
    conftest --> exp_fixture
    conftest --> model_fixtures
    
    exp_fixture --> algo_tests
    exp_fixture --> env_tests
    model_fixtures --> model_tests
    model_fixtures --> env_tests
    
    pytest_runner --> algo_tests
    pytest_runner --> model_tests
    pytest_runner --> task_tests
    pytest_runner --> env_tests
    
    xvfb --> pytest_runner
    pytest_runner --> coverage
```

The testing framework centers around the `conftest.py` file which provides reusable pytest fixtures. The `experiment_config` fixture creates a minimal `ExperimentConfig` with reduced iteration counts and batch sizes for fast testing, while model configuration fixtures provide various neural network architectures for testing different model types.

**Sources:** [test/conftest.py:1-193]()

### Test Execution Patterns

BenchMARL tests follow several key patterns:

| Test Pattern | Purpose | Example Usage |
|--------------|---------|---------------|
| **Parametrized Algorithm Tests** | Validate all algorithms work with specific environments | `@pytest.mark.parametrize("algo_config", algorithm_config_registry.values())` |
| **Environment-Specific Tests** | Test algorithm-environment compatibility | `test_all_algos()` methods in environment test files |
| **Model Architecture Tests** | Validate neural network configurations | Tests with different `SequenceModelConfig` combinations |
| **Experiment Lifecycle Tests** | Test checkpointing and reloading | `test_reloading_trainer()` methods |
| **Parameter Sharing Tests** | Validate shared vs independent parameters | `test_share_policy_params()` methods |

**Sources:** [test/test_meltingpot.py:38-60](), [test/test_meltingpot.py:109-129]()

## CI/CD Pipeline

### Workflow Architecture

```mermaid
graph TD
    subgraph "Trigger Events"
        push_main["Push to main"]
        pr_main["Pull Request to main"]
    end
    
    subgraph "Setup Phase"
        setup_python["Setup Python 3.11<br/>actions/setup-python@v3"]
        install_deps["Install Dependencies<br/>install_dependencies.sh"]
    end
    
    subgraph "Environment Installation"
        install_vmas["Install VMAS<br/>install_vmas.sh"]
        install_pettingzoo["Install PettingZoo<br/>install_pettingzoo.sh"]
        install_meltingpot["Install MeltingPot<br/>install_meltingpot.sh"]
    end
    
    subgraph "Test Execution"
        xvfb_run["xvfb-run Virtual Display<br/>-s '-screen 0 1024x768x24'"]
        pytest_cmd["pytest Command<br/>test_algorithm.py<br/>test_models.py<br/>test_task.py<br/>test_pettingzoo.py<br/>test_vmas.py<br/>test_meltingpot.py"]
        coverage_report["Coverage Reports<br/>JUnit XML<br/>Coverage XML/HTML"]
    end
    
    push_main --> setup_python
    pr_main --> setup_python
    
    setup_python --> install_deps
    install_deps --> install_vmas
    install_vmas --> install_pettingzoo
    install_pettingzoo --> install_meltingpot
    
    install_meltingpot --> xvfb_run
    xvfb_run --> pytest_cmd
    pytest_cmd --> coverage_report
```

The CI/CD pipeline runs on Ubuntu and executes a comprehensive test suite covering multiple environments. The workflow uses virtual displays (`xvfb-run`) to handle rendering requirements for environment visualization.

**Sources:** [.github/workflows/torchrl_stable_tests.yml:1-45]()

### Environment-Specific Testing

The CI/CD system installs and tests multiple environment dependencies:

- **PettingZoo**: Multi-agent environments with MPE and SISL support
- **VMAS**: Vectorized multi-agent simulation environments  
- **MeltingPot**: Social interaction scenarios
- **Additional dependencies**: OpenGL support and virtual display drivers

Each environment has dedicated installation scripts that handle specific version requirements and system dependencies.

**Sources:** [.github/unittest/install_pettingzoo.sh:1-5]()

## Test Organization

### Environment Test Structure

Environment-specific tests follow a consistent pattern:

1. **Algorithm Compatibility Tests**: Verify all algorithms work with representative tasks
2. **Task Coverage Tests**: Test algorithm implementations across multiple environment tasks
3. **Model Architecture Tests**: Validate different neural network configurations
4. **Experiment Persistence Tests**: Ensure checkpointing and reloading functionality
5. **Parameter Sharing Tests**: Validate both shared and independent parameter configurations

**Sources:** [test/test_meltingpot.py:25-34](), [test/test_meltingpot.py:131-152]()

### Fixture Configuration

The `conftest.py` file provides several key fixtures:

| Fixture | Purpose | Configuration |
|---------|---------|---------------|
| `experiment_config` | Base experiment configuration | 3 iterations, 100 frames per batch, CSV logging |
| `mlp_sequence_config` | Multi-layer perceptron models | Sequential MLP layers with Tanh activation |
| `cnn_sequence_config` | Convolutional neural networks | CNN followed by MLP layers |
| `gnn_sequence_config` | Graph neural networks | GNN layers with full topology |
| `rnn_sequence_config` | Recurrent neural networks | GRU/LSTM with MLP combinations |

**Sources:** [test/conftest.py:20-50](), [test/conftest.py:53-163]()

## Development Workflow

### Running Tests Locally

Tests can be executed locally using pytest with environment-specific filtering:

```bash
# Run all tests
pytest test/

# Run specific environment tests
pytest test/test_vmas.py
pytest test/test_pettingzoo.py
pytest test/test_meltingpot.py

# Run with coverage
pytest --cov=benchmarl test/
```

### Adding New Tests

When contributing new algorithms or environments:

1. **Add algorithm tests** to `test_algorithm.py`
2. **Create environment-specific test files** following the pattern in existing files
3. **Update CI/CD scripts** if new dependencies are required
4. **Ensure parametrized tests** cover all relevant algorithm-environment combinations

### Environment Conditional Testing

Tests use conditional execution based on environment availability:

```python
@pytest.mark.skipif(not _has_meltingpot, reason="Meltingpot not found")
```

This allows the test suite to run partially when optional dependencies are missing.

**Sources:** [test/test_meltingpot.py:36-37]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarl/environments/magent/common.py](benchmarl/environments/magent/common.py)
- [test/conftest.py](test/conftest.py)
- [test/test_pettingzoo.py](test/test_pettingzoo.py)
- [test/test_vmas.py](test/test_vmas.py)

</details>



This document covers the testing infrastructure used to validate BenchMARL's functionality across different algorithms, environments, models, and configurations. The testing framework ensures compatibility between all supported components and validates the correctness of experiment execution.

For information about CI/CD and dependency management, see [CI/CD and Dependencies](#9.2). For extending BenchMARL with custom components, see [Extending BenchMARL](#8.2).

## Test Architecture Overview

The BenchMARL testing framework is built on pytest and follows a modular architecture that systematically validates algorithm-environment-model combinations through parametrized integration tests.

```mermaid
graph TB
    subgraph "Test Organization"
        CONFTEST["conftest.py<br/>Shared Fixtures"]
        ENV_TESTS["Environment Test Modules<br/>test_vmas.py, test_pettingzoo.py"]
        UTILS["utils.py, utils_experiment.py<br/>Test Utilities"]
    end
    
    subgraph "Fixture System"
        EXP_FIXTURE["experiment_config<br/>Base Experiment Setup"]
        MODEL_FIXTURES["Model Config Fixtures<br/>mlp_sequence_config, cnn_sequence_config"]
        SPECIALIZED["Specialized Fixtures<br/>mlp_gnn_sequence_config, lstm_mlp_sequence_config"]
    end
    
    subgraph "Test Categories"
        ALGO_TESTS["Algorithm Coverage Tests<br/>All algorithms × environments"]
        TASK_TESTS["Task Coverage Tests<br/>Selected algorithms × all tasks"]
        MODEL_TESTS["Model Architecture Tests<br/>GNN, RNN, CNN combinations"]
        FEATURE_TESTS["Feature Tests<br/>Parameter sharing, reloading, parallel collection"]
    end
    
    subgraph "Validation Layers"
        COMPAT["Compatibility Validation<br/>Algorithm-Task-Model matching"]
        INTEGRATION["Integration Testing<br/>Full experiment execution"]
        PERSISTENCE["Persistence Testing<br/>Checkpoint loading/saving"]
    end
    
    CONFTEST --> EXP_FIXTURE
    CONFTEST --> MODEL_FIXTURES
    CONFTEST --> SPECIALIZED
    
    ENV_TESTS --> ALGO_TESTS
    ENV_TESTS --> TASK_TESTS
    ENV_TESTS --> MODEL_TESTS
    ENV_TESTS --> FEATURE_TESTS
    
    EXP_FIXTURE --> ALGO_TESTS
    MODEL_FIXTURES --> ALGO_TESTS
    
    ALGO_TESTS --> COMPAT
    TASK_TESTS --> INTEGRATION
    MODEL_TESTS --> INTEGRATION
    FEATURE_TESTS --> PERSISTENCE
```

Sources: [test/conftest.py:1-193](), [test/test_pettingzoo.py:1-218](), [test/test_vmas.py:1-215]()

## Fixture System

The testing framework uses a comprehensive fixture system defined in `conftest.py` to provide consistent test configurations across all test modules.

### Core Fixtures

| Fixture Name | Purpose | Key Configuration |
|--------------|---------|-------------------|
| `experiment_config` | Base experiment setup | 3 iterations, minimal batch sizes, temporary save directory |
| `mlp_sequence_config` | Basic MLP model | 8→4 hidden units, Tanh activation |
| `cnn_sequence_config` | Convolutional model | 4→3 channels, 3×2 kernels |
| `mlp_gnn_sequence_config` | Graph neural network | MLP→GNN→MLP with GATv2Conv |
| `gru_mlp_sequence_config` | Recurrent model | GRU(hidden_size=13)→MLP |
| `lstm_mlp_sequence_config` | LSTM model | LSTM(hidden_size=13)→MLP |
| `cnn_gnn_sequence_config` | CNN+GNN combination | CNN→GNN→MLP pipeline |
| `cnn_lstm_sequence_config` | CNN+LSTM combination | CNN→LSTM pipeline |

### Experiment Configuration Details

The `experiment_config` fixture creates a minimal but complete configuration for fast test execution:

```mermaid
graph LR
    subgraph "Training Parameters"
        ITERS["max_n_iters: 3"]
        BATCH["collected_frames_per_batch: 100"]
        ENVS["n_envs_per_worker: 2"]
    end
    
    subgraph "Evaluation Setup"
        EVAL["evaluation: True"]
        EPISODES["evaluation_episodes: 2"]
        INTERVAL["evaluation_interval: 500"]
        RENDER["render: True"]
    end
    
    subgraph "Persistence"
        LOGGER["loggers: ['csv']"]
        JSON["create_json: True"]
        CHECKPOINT["checkpoint_interval: 100"]
        TMPDIR["save_folder: temporary"]
    end
    
    ITERS --> EVAL
    BATCH --> EPISODES
    ENVS --> INTERVAL
    EVAL --> LOGGER
    EPISODES --> JSON
    INTERVAL --> CHECKPOINT
    RENDER --> TMPDIR
```

Sources: [test/conftest.py:20-50]()

## Test Patterns and Methodologies

### Parametrized Testing Strategy

BenchMARL uses extensive parametrization to validate all supported algorithm-environment-model combinations systematically.

```mermaid
graph TB
    subgraph "Algorithm Coverage"
        ALL_ALGOS["@pytest.mark.parametrize<br/>algorithm_config_registry.values()"]
        SELECTED["Selected Algorithm Subsets<br/>IppoConfig, MasacConfig, etc."]
    end
    
    subgraph "Environment Coverage"
        ENV_TASKS["Task Enumerations<br/>list(VmasTask), list(PettingZooTask)"]
        SPECIFIC["Specific Tasks<br/>BALANCE, SIMPLE_TAG, NAVIGATION"]
    end
    
    subgraph "Configuration Variants"
        CONTINUOUS["prefer_continuous: [True, False]"]
        PARALLEL["parallel_collection: [True, False]"]
        SHARING["share_params: [True, False]"]
    end
    
    ALL_ALGOS --> CONTINUOUS
    ENV_TASKS --> PARALLEL
    SELECTED --> SHARING
    SPECIFIC --> CONTINUOUS
```

### Compatibility Validation

Tests implement sophisticated compatibility checking to skip invalid algorithm-task combinations:

```python
# From test files - compatibility validation pattern
if (prefer_continuous and not algo_config.supports_continuous_actions()) or (
    not prefer_continuous and not algo_config.supports_discrete_actions()
):
    pytest.skip()

if (not task.supports_continuous_actions() and not algo_config.supports_discrete_actions()) or (
    not task.supports_discrete_actions() and not algo_config.supports_continuous_actions()
):
    pytest.skip()
```

Sources: [test/test_pettingzoo.py:45-59](), [test/test_vmas.py:41-44]()

## Environment-Specific Test Modules

### VMAS Test Coverage

The `TestVmas` class provides comprehensive testing for the VMAS environment ecosystem:

| Test Method | Coverage | Key Parameters |
|-------------|----------|----------------|
| `test_all_algos` | All algorithms × BALANCE task | Algorithm compatibility, action space preferences |
| `test_all_tasks` | IPPO/MASAC × all VMAS tasks | Task coverage validation |
| `test_gnn` | Graph networks × NAVIGATION | GNN model architectures |
| `test_gru` | Recurrent models × NAVIGATION | GRU-based architectures |
| `test_lstm` | LSTM models × NAVIGATION | LSTM-based architectures |
| `test_reloading_trainer` | Checkpoint persistence | Experiment loading/saving |
| `test_share_policy_params` | Parameter sharing | Shared vs independent parameters |
| `test_collect_with_grad` | Gradient collection | Advanced collection modes |

### PettingZoo Test Coverage

The `TestPettingzoo` class mirrors the VMAS structure with environment-specific adaptations:

| Test Method | Scope | Validation Focus |
|-------------|-------|------------------|
| `test_all_algos` | All algorithms × MULTIWALKER/SIMPLE_TAG | Cross-algorithm compatibility |
| `test_all_tasks` | IPPO/MASAC × all PettingZoo tasks | Environment coverage |
| `test_gnn` | Graph networks | GNN compatibility with PettingZoo |
| `test_gru` | Recurrent models | GRU integration |
| `test_lstm` | LSTM models | LSTM compatibility |
| `test_reloading_trainer` | Persistence | Checkpoint functionality |
| `test_share_policy_params` | Parameter sharing | Sharing mechanisms |

Sources: [test/test_vmas.py:28-215](), [test/test_pettingzoo.py:30-218]()

## Advanced Testing Features

### Model Architecture Testing

The framework validates complex model compositions through specialized fixtures:

```mermaid
graph LR
    subgraph "Sequential Model Testing"
        MLP_SEQ["MLP → MLP<br/>mlp_sequence_config"]
        CNN_SEQ["CNN → MLP<br/>cnn_sequence_config"]
        GNN_SEQ["MLP → GNN → MLP<br/>mlp_gnn_sequence_config"]
        RNN_SEQ["GRU/LSTM → MLP<br/>rnn_mlp_sequence_config"]
    end
    
    subgraph "Complex Compositions"
        CNN_GNN["CNN → GNN → MLP<br/>cnn_gnn_sequence_config"]
        CNN_RNN["CNN → LSTM<br/>cnn_lstm_sequence_config"]
    end
    
    MLP_SEQ --> CNN_SEQ
    CNN_SEQ --> GNN_SEQ
    GNN_SEQ --> RNN_SEQ
    RNN_SEQ --> CNN_GNN
    CNN_GNN --> CNN_RNN
```

### Parameter Sharing Validation

Tests verify both policy and critic parameter sharing across different algorithm types:

```python
# Parameter sharing test pattern
experiment_config.share_policy_params = share_params
if algo_config.has_critic():
    algo_config.share_param_critic = share_params
```

### Experiment Persistence Testing

The `ExperimentUtils.check_experiment_loading` function validates checkpoint saving and loading:

```mermaid
graph TB
    CREATE["Create Experiment<br/>Run Initial Training"]
    SAVE["Save Checkpoint<br/>Store State"]
    RELOAD["Reload Experiment<br/>From Checkpoint"]
    VALIDATE["Validate State<br/>Consistency Check"]
    
    CREATE --> SAVE
    SAVE --> RELOAD
    RELOAD --> VALIDATE
```

Sources: [test/test_pettingzoo.py:188-193](), [test/test_vmas.py:181-186]()

## Running Tests

### Environment Detection

Tests automatically detect available environments and skip unsupported combinations:

```python
@pytest.mark.skipif(not _has_vmas, reason="VMAS not found")
@pytest.mark.skipif(not _has_pettingzoo, reason="PettingZoo not found")
```

### Test Execution Patterns

| Command Pattern | Coverage | Use Case |
|-----------------|----------|----------|
| `pytest test/test_vmas.py` | Full VMAS testing | Validate VMAS integration |
| `pytest test/test_pettingzoo.py::TestPettingzoo::test_all_algos` | Algorithm coverage | Algorithm compatibility |
| `pytest -k "gnn"` | GNN-related tests | Graph network validation |
| `pytest -k "reloading"` | Persistence tests | Checkpoint functionality |

### Test Configuration

Tests use minimal configurations for speed while maintaining validation coverage:

- **Training iterations**: 3 (vs. production 1000+)
- **Batch size**: 100 frames (vs. production 1000+)
- **Environment workers**: 2 (vs. production 8+)
- **Evaluation episodes**: 2 (vs. production 10+)

Sources: [test/conftest.py:26-49]()

---

# Page: CI/CD and Dependencies

# CI/CD and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/unittest/install_dependencies.sh](.github/unittest/install_dependencies.sh)
- [.github/unittest/install_dependencies_nightly.sh](.github/unittest/install_dependencies_nightly.sh)
- [.github/unittest/install_pettingzoo.sh](.github/unittest/install_pettingzoo.sh)
- [.github/workflows/torchrl_stable_tests.yml](.github/workflows/torchrl_stable_tests.yml)
- [test/test_meltingpot.py](test/test_meltingpot.py)

</details>



This document covers the continuous integration and dependency management systems in BenchMARL. It explains how automated testing ensures code quality across different environment configurations and how dependencies are managed for various multi-agent environment libraries. For information about the testing framework structure and test organization, see [Testing Framework](#9.1).

## CI/CD Pipeline Architecture

BenchMARL uses GitHub Actions for continuous integration, with environment-specific dependency management and conditional testing based on available packages.

### GitHub Actions Workflow Structure

```mermaid
graph TD
    subgraph "GitHub Actions Trigger"
        A["Push/PR to main"] --> B["torchrl_stable_tests.yml"]
    end
    
    subgraph "Environment Setup"
        B --> C["Ubuntu Latest"]
        C --> D["Python 3.11"]
        D --> E["Checkout Code"]
    end
    
    subgraph "Dependency Installation"
        E --> F["install_dependencies.sh"]
        F --> G["install_vmas.sh"]
        G --> H["install_pettingzoo.sh"] 
        H --> I["install_meltingpot.sh"]
    end
    
    subgraph "Test Execution"
        I --> J["xvfb-run Display"]
        J --> K["pytest Suite"]
        K --> L["test_algorithm.py"]
        K --> M["test_models.py"]
        K --> N["test_task.py"]
        K --> O["test_pettingzoo.py"]
        K --> P["test_vmas.py"]
        K --> Q["test_meltingpot.py"]
    end
    
    subgraph "Test Output"
        L --> R["Coverage Reports"]
        M --> R
        N --> R
        O --> R
        P --> R
        Q --> R
        R --> S["XML/HTML Results"]
    end
```

The main workflow is defined in [.github/workflows/torchrl_stable_tests.yml:1-45]() and orchestrates the entire testing pipeline using a matrix strategy for Python version 3.11.

*Sources: .github/workflows/torchrl_stable_tests.yml*

### Dependency Installation Strategy

BenchMARL uses a layered dependency installation approach with separate scripts for different components:

```mermaid
graph TD
    subgraph "Core Dependencies"
        A["install_dependencies.sh"] --> B["pip upgrade"]
        B --> C["flake8, pytest, pytest-cov"]
        C --> D["hydra-core, tqdm"]
        D --> E["torchrl"]
        E --> F["torch_geometric, torchvision"]
        F --> G["av<14"]
        G --> H["requirements.txt"]
        H --> I["pip install -e ."]
    end
    
    subgraph "Environment-Specific"
        J["install_vmas.sh"] --> K["VMAS Package"]
        L["install_pettingzoo.sh"] --> M["PettingZoo[mpe,sisl]==1.24.3"]
        M --> N["python3-opengl, xvfb"]
        O["install_meltingpot.sh"] --> P["MeltingPot Package"]
    end
    
    subgraph "Nightly Build Support"
        Q["install_dependencies_nightly.sh"] --> R["Core Dependencies"]
        R --> S["Uninstall torchrl, tensordict"]
        S --> T["Install cmake, pybind11"]
        T --> U["Git Install tensordict"]
        U --> V["Git Install torchrl"]
    end
    
    I --> J
    I --> L  
    I --> O
```

The core dependency script [.github/unittest/install_dependencies.sh:3-11]() installs fundamental packages including PyTorch ecosystem components and testing tools.

*Sources: .github/unittest/install_dependencies.sh, .github/unittest/install_dependencies_nightly.sh, .github/unittest/install_pettingzoo.sh*

## Environment-Specific Testing

BenchMARL implements conditional testing based on environment availability using pytest markers and utility functions:

### Conditional Test Execution

| Environment | Test File | Condition Check | Package Dependencies |
|-------------|-----------|-----------------|---------------------|
| MeltingPot | `test_meltingpot.py` | `_has_meltingpot` | MeltingPot library |
| PettingZoo | `test_pettingzoo.py` | Environment availability | `pettingzoo[mpe,sisl]==1.24.3` |
| VMAS | `test_vmas.py` | Environment availability | VMAS package |
| SMACv2 | `test_smac.py` | Environment availability | SMACv2 package |

The test structure uses pytest markers for conditional execution:

```mermaid
graph TD
    subgraph "Test Discovery"
        A["pytest Runner"] --> B["Discover Test Files"]
        B --> C["Check Environment Markers"]
    end
    
    subgraph "Environment Checks"
        C --> D["@pytest.mark.skipif"]
        D --> E["_has_meltingpot Check"]
        E --> F["Skip if False"]
        E --> G["Run if True"]
    end
    
    subgraph "Test Execution Flow"
        G --> H["test_all_algos"]
        G --> I["test_all_tasks"]  
        G --> J["test_lstm"]
        G --> K["test_reloading_trainer"]
        G --> L["test_share_policy_params"]
    end
    
    subgraph "Algorithm Coverage"
        H --> M["algorithm_config_registry.values()"]
        I --> N["MasacConfig"]
        J --> O["MappoConfig"]
        K --> M
        L --> P["QmixConfig, IppoConfig, MasacConfig"]
    end
```

The MeltingPot test file demonstrates this pattern with [test/test_meltingpot.py:36]() using `@pytest.mark.skipif(not _has_meltingpot, reason="Meltingpot not found")`.

*Sources: test/test_meltingpot.py*

## Dependency Management Patterns

### Core PyTorch Ecosystem

BenchMARL manages PyTorch-related dependencies with version constraints and compatibility considerations:

```mermaid
graph LR
    subgraph "PyTorch Stack"
        A["torch"] --> B["torchvision"]
        A --> C["torchrl"] 
        A --> D["tensordict"]
        A --> E["torch_geometric"]
    end
    
    subgraph "Version Strategies"
        F["Stable Build"] --> G["Package Manager Install"]
        H["Nightly Build"] --> I["Git Repository Install"]
        I --> J["Uninstall Stable First"]
        J --> K["Build from Source"]
    end
    
    subgraph "Additional Constraints"
        L["av<14"] --> M["Video Processing"]
        N["cmake"] --> O["Build Dependencies"]
        P["pybind11[global]"] --> O
    end
    
    C --> F
    C --> H
    D --> F  
    D --> H
```

The nightly build process in [.github/unittest/install_dependencies_nightly.sh:15-24]() uninstalls stable versions and installs from git repositories to test against latest development versions.

*Sources: .github/unittest/install_dependencies.sh, .github/unittest/install_dependencies_nightly.sh*

### Environment Package Management

Each multi-agent environment has specific installation requirements:

```mermaid
graph TD
    subgraph "PettingZoo Setup"
        A["pettingzoo[mpe,sisl]==1.24.3"] --> B["Specific Version Pin"]
        C["python3-opengl"] --> D["Rendering Support"]
        E["xvfb"] --> F["Headless Display"]
    end
    
    subgraph "System Dependencies"
        G["sudo apt-get update"] --> H["Package Manager Update"]
        H --> C
        H --> E
    end
    
    subgraph "Display Configuration"
        F --> I["xvfb-run -s '-screen 0 1024x768x24'"]
        I --> J["Virtual Display for Tests"]
    end
```

The PettingZoo installation script [.github/unittest/install_pettingzoo.sh:1-5]() demonstrates environment-specific system dependency management including OpenGL and virtual display setup.

*Sources: .github/unittest/install_pettingzoo.sh*

## Test Coverage and Quality Assurance

### Test Execution Parameters

The CI pipeline runs comprehensive tests with coverage reporting:

```mermaid
graph LR
    subgraph "Test Command Structure"
        A["xvfb-run"] --> B["Virtual Display"]
        B --> C["pytest"]
        C --> D["Test Files"]
        C --> E["Coverage Options"]
        C --> F["Output Formats"]
    end
    
    subgraph "Test Files"
        D --> G["test_algorithm.py"]
        D --> H["test_models.py"] 
        D --> I["test_task.py"]
        D --> J["test_pettingzoo.py"]
        D --> K["test_vmas.py"]
        D --> L["test_meltingpot.py"]
    end
    
    subgraph "Coverage Reporting"
        E --> M["--cov=."]
        E --> N["--cov-report=xml"]
        E --> O["--cov-report=html"]
        F --> P["--junitxml=junit/test-results.xml"]
    end
```

The test execution command in [.github/workflows/torchrl_stable_tests.yml:44]() runs with `xvfb-run` for headless rendering and comprehensive coverage reporting.

### Algorithm-Environment Compatibility Testing

The test suite validates algorithm compatibility across environments:

```mermaid
graph TD
    subgraph "Test Parameterization"
        A["algorithm_config_registry.values()"] --> B["All Algorithms"]
        C["Environment Tasks"] --> D["Specific Tasks"]
        E["@pytest.mark.parametrize"] --> F["Cartesian Product"]
    end
    
    subgraph "Compatibility Checks" 
        B --> G["supports_discrete_actions()"]
        G --> H["Skip if Incompatible"]
        G --> I["Run if Compatible"]
    end
    
    subgraph "Test Scenarios"
        I --> J["Basic Algorithm Test"]
        I --> K["Parameter Sharing Test"]
        I --> L["LSTM Model Test"]
        I --> M["Trainer Reloading Test"]
    end
```

The MeltingPot tests use [test/test_meltingpot.py:38-49]() to parametrize across all algorithms and check action space compatibility before execution.

*Sources: .github/workflows/torchrl_stable_tests.yml, test/test_meltingpot.py*

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [benchmarl/algorithms/common.py](benchmarl/algorithms/common.py)
- [benchmarl/conf/experiment/base_experiment.yaml](benchmarl/conf/experiment/base_experiment.yaml)
- [benchmarl/experiment/experiment.py](benchmarl/experiment/experiment.py)
- [benchmarl/experiment/logger.py](benchmarl/experiment/logger.py)
- [docs/source/_static/js/version_alert.js](docs/source/_static/js/version_alert.js)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/usage/citing.rst](docs/source/usage/citing.rst)

</details>



This page provides comprehensive documentation of BenchMARL's programmatic interface, covering the main classes, methods, and configuration objects that developers use to create experiments, implement algorithms, and extend the framework. 

For conceptual information about how these components work together, see [Core Concepts](#3). For guidance on extending BenchMARL with custom implementations, see [Extending BenchMARL](#8.2). For configuration file structure and Hydra integration, see [Configuration System](#7).

## Core API Classes

The BenchMARL API is organized around several key classes that form the foundation of the framework's component architecture.

### Experiment System

The `Experiment` class is the central orchestrator for training runs, while `ExperimentConfig` manages experiment-wide parameters.

```mermaid
classDiagram
    class Experiment {
        +task: TaskClass
        +algorithm_config: AlgorithmConfig
        +model_config: ModelConfig
        +config: ExperimentConfig
        +seed: int
        +on_policy: bool
        +total_frames: int
        +mean_return: float
        +run() void
        +evaluate() void
        +close() void
        +state_dict() OrderedDict
        +load_state_dict(dict) void
    }
    
    class ExperimentConfig {
        +sampling_device: str
        +train_device: str
        +buffer_device: str
        +max_n_frames: int
        +evaluation_interval: int
        +loggers: List[str]
        +get_from_yaml(path) ExperimentConfig
        +validate(on_policy) void
        +train_batch_size(on_policy) int
        +collected_frames_per_batch(on_policy) int
    }
    
    Experiment --> ExperimentConfig : config
    Experiment --> AlgorithmConfig : algorithm_config
    Experiment --> ModelConfig : model_config
    Experiment --> TaskClass : task
```

**Sources:** [benchmarl/experiment/experiment.py:317-481](), [benchmarl/experiment/experiment.py:54-315]()

#### Experiment Class

The `Experiment` class coordinates all components of a training run and manages the training loop.

**Constructor Parameters:**
- `task: Union[Task, TaskClass]` - The environment task to train on
- `algorithm_config: AlgorithmConfig` - Algorithm configuration
- `model_config: ModelConfig` - Neural network model configuration  
- `seed: int` - Random seed for reproducibility
- `config: ExperimentConfig` - Experiment-wide configuration
- `critic_model_config: Optional[ModelConfig]` - Separate critic model config
- `callbacks: Optional[List[Callback]]` - Custom callbacks for training events

**Key Methods:**
- `run()` - Execute the complete training loop until termination conditions are met
- `evaluate()` - Run a single evaluation episode without training
- `close()` - Clean up resources and finalize logging
- `state_dict() -> OrderedDict` - Get serializable experiment state for checkpointing
- `load_state_dict(state_dict: Dict)` - Restore experiment from checkpoint

**Key Properties:**
- `on_policy: bool` - Whether the algorithm requires on-policy data collection
- `total_frames: int` - Total environment frames collected so far
- `mean_return: float` - Average return from the most recent collection batch

**Sources:** [benchmarl/experiment/experiment.py:317-379](), [benchmarl/experiment/experiment.py:647-671](), [benchmarl/experiment/experiment.py:947-987]()

#### ExperimentConfig Class

The `ExperimentConfig` dataclass defines experiment-wide hyperparameters and settings.

**Device Configuration:**
- `sampling_device: str` - Device for environment interaction
- `train_device: str` - Device for neural network training
- `buffer_device: str` - Device for replay buffer storage

**Training Parameters:**
- `max_n_frames: Optional[int]` - Maximum environment frames before termination
- `max_n_iters: Optional[int]` - Maximum training iterations before termination
- `lr: float` - Learning rate for optimizers
- `gamma: float` - Discount factor for reward computation

**Evaluation Settings:**
- `evaluation: bool` - Whether to run periodic evaluation
- `evaluation_interval: int` - Frames between evaluation runs
- `evaluation_episodes: int` - Number of episodes per evaluation
- `evaluation_deterministic_actions: bool` - Use deterministic policy during evaluation

**Key Methods:**
- `get_from_yaml(path: Optional[str]) -> ExperimentConfig` - Load configuration from YAML file
- `validate(on_policy: bool)` - Validate configuration parameters for consistency
- `train_batch_size(on_policy: bool) -> int` - Get training batch size based on algorithm type
- `collected_frames_per_batch(on_policy: bool) -> int` - Get collection batch size

**Sources:** [benchmarl/experiment/experiment.py:54-315](), [benchmarl/conf/experiment/base_experiment.yaml:1-131]()

### Algorithm System

The algorithm system provides abstractions for implementing and configuring MARL algorithms.

```mermaid
classDiagram
    class Algorithm {
        <<abstract>>
        +experiment: Experiment
        +device: str
        +group_map: Dict
        +observation_spec: TensorSpec
        +action_spec: TensorSpec
        +get_loss_and_updater(group) Tuple
        +get_replay_buffer(group) ReplayBuffer
        +get_policy_for_loss(group) TensorDictModule
        +get_policy_for_collection() TensorDictSequential
        +get_parameters(group) Dict
        +process_batch(group, batch) TensorDictBase*
        +_get_loss(group, policy, continuous) Tuple*
        +_get_policy_for_loss(group, config, continuous) TensorDictModule*
    }
    
    class AlgorithmConfig {
        <<abstract>>
        +get_algorithm(experiment) Algorithm
        +get_from_yaml(path) AlgorithmConfig
        +associated_class() Type[Algorithm]*
        +on_policy() bool*
        +supports_continuous_actions() bool*
        +supports_discrete_actions() bool*
        +has_centralized_critic() bool
        +has_independent_critic() bool
    }
    
    Algorithm --> AlgorithmConfig : created_from
    Algorithm --> Experiment : experiment
```

**Sources:** [benchmarl/algorithms/common.py:36-481]()

#### Algorithm Class

The abstract `Algorithm` class defines the interface for implementing MARL algorithms.

**Key Properties:**
- `experiment: Experiment` - Reference to the parent experiment
- `device: DEVICE_TYPING` - Training device for the algorithm
- `group_map: Dict[str, List[str]]` - Mapping of agent groups to agent names
- `observation_spec: TensorSpec` - Specification of agent observations
- `action_spec: TensorSpec` - Specification of agent actions

**Public Methods:**
- `get_loss_and_updater(group: str) -> Tuple[LossModule, TargetNetUpdater]` - Get loss function and target network updater for a group
- `get_replay_buffer(group: str) -> ReplayBuffer` - Get replay buffer configured for a group
- `get_policy_for_loss(group: str) -> TensorDictModule` - Get non-explorative policy for training
- `get_policy_for_collection() -> TensorDictSequential` - Get explorative policies for data collection
- `get_parameters(group: str) -> Dict[str, Iterable]` - Get trainable parameters organized by loss name

**Abstract Methods (must be implemented):**
- `_get_loss(group: str, policy_for_loss: TensorDictModule, continuous: bool) -> Tuple[LossModule, bool]`
- `_get_policy_for_loss(group: str, model_config: ModelConfig, continuous: bool) -> TensorDictModule`
- `_get_policy_for_collection(policy_for_loss: TensorDictModule, group: str, continuous: bool) -> TensorDictModule`
- `process_batch(group: str, batch: TensorDictBase) -> TensorDictBase`
- `_get_parameters(group: str, loss: LossModule) -> Dict[str, Iterable]`

**Sources:** [benchmarl/algorithms/common.py:36-365]()

#### AlgorithmConfig Class

The abstract `AlgorithmConfig` dataclass provides configuration for algorithm implementations.

**Key Methods:**
- `get_algorithm(experiment: Experiment) -> Algorithm` - Instantiate the algorithm with this configuration
- `get_from_yaml(path: Optional[str]) -> AlgorithmConfig` - Load configuration from YAML file

**Abstract Static Methods (must be implemented):**
- `associated_class() -> Type[Algorithm]` - Return the Algorithm class this config creates
- `on_policy() -> bool` - Whether the algorithm requires on-policy data collection
- `supports_continuous_actions() -> bool` - Whether the algorithm handles continuous action spaces
- `supports_discrete_actions() -> bool` - Whether the algorithm handles discrete action spaces

**Optional Static Methods:**
- `has_centralized_critic() -> bool` - Whether the algorithm uses centralized critics (default: False)
- `has_independent_critic() -> bool` - Whether the algorithm uses independent critics (default: False)

**Sources:** [benchmarl/algorithms/common.py:367-481]()

### Environment System

The environment system abstracts different multi-agent environments through the `Task` and `TaskClass` interfaces.

```mermaid
classDiagram
    class TaskClass {
        +config: Dict
        +name: str
        +get_env_fun(num_envs, continuous_actions, seed, device) Callable
        +observation_spec(env) TensorSpec
        +action_spec(env) TensorSpec  
        +state_spec(env) TensorSpec
        +group_map(env) Dict
        +max_steps(env) int
        +get_env_transforms(env) List[Transform]
        +supports_continuous_actions() bool
        +supports_discrete_actions() bool
        +has_render(env) bool
        +env_name() str
    }
    
    class Task {
        <<enum>>
        +get_task() TaskClass
        +get_from_yaml(path) TaskClass
    }
    
    Task --> TaskClass : creates
    TaskClass --> Experiment : used_by
```

**Sources:** Based on environment system usage in [benchmarl/experiment/experiment.py:445-502]()

## Configuration Loading API

BenchMARL provides standardized methods for loading configurations from YAML files across all component types.

```mermaid
flowchart TD
    A["YAML Config Files"] --> B["Hydra Framework"]
    B --> C["Config Dataclasses"]
    
    C --> D["ExperimentConfig.get_from_yaml()"]
    C --> E["AlgorithmConfig.get_from_yaml()"]
    C --> F["ModelConfig.get_from_yaml()"]
    C --> G["TaskClass.get_from_yaml()"]
    
    D --> H["Experiment Constructor"]
    E --> H
    F --> H
    G --> H
    
    H --> I["Experiment.run()"]
```

**Configuration Loading Pattern:**

All major components follow a consistent pattern for configuration loading:

```python
# Load from default YAML location
config = ExperimentConfig.get_from_yaml()

# Load from custom path  
config = ExperimentConfig.get_from_yaml("/path/to/config.yaml")

# Same pattern for all config types
algorithm_config = AlgorithmConfig.get_from_yaml()
model_config = ModelConfig.get_from_yaml()
task = Task.VMAS.Navigation.get_from_yaml()
```

**Sources:** [benchmarl/experiment/experiment.py:256-278](), [benchmarl/algorithms/common.py:404-424]()

## Logging and Monitoring API

The `Logger` class handles experiment monitoring, metrics collection, and integration with external logging services.

```mermaid
classDiagram
    class Logger {
        +experiment_config: ExperimentConfig
        +loggers: List[TorchRLLogger]
        +json_writer: JsonWriter
        +log_collection(batch, task, total_frames, step) float
        +log_training(group, training_td, step) void
        +log_evaluation(rollouts, total_frames, step, video_frames) void
        +log_hparams(**kwargs) void
        +log(dict_to_log, step) void
        +commit() void
        +finish() void
    }
    
    class JsonWriter {
        +path: Path
        +run_data: Dict
        +data: Dict
        +write(total_frames, metrics, evaluation_step) void
    }
    
    Logger --> JsonWriter : json_writer
    Logger --> Experiment : used_by
```

**Sources:** [benchmarl/experiment/logger.py:29-458]()

### Logger Class

The `Logger` class coordinates multiple logging backends and handles metric aggregation.

**Constructor Parameters:**
- `experiment_name: str` - Name identifier for the experiment
- `folder_name: str` - Directory path for log files
- `experiment_config: ExperimentConfig` - Configuration object with logging settings
- `group_map: Dict[str, List[str]]` - Agent group organization
- `seed: int` - Experiment random seed

**Key Methods:**
- `log_collection(batch: TensorDictBase, task: Task, total_frames: int, step: int) -> float` - Log training data collection metrics
- `log_training(group: str, training_td: TensorDictBase, step: int)` - Log algorithm training metrics  
- `log_evaluation(rollouts: List[TensorDictBase], total_frames: int, step: int, video_frames: Optional[List])` - Log evaluation results
- `log_hparams(**kwargs)` - Log hyperparameters and configuration
- `commit()` - Commit pending log entries to backends
- `finish()` - Finalize logging and clean up resources

**Supported Logging Backends:**
- CSV files for tabular data
- TensorBoard for scalar metrics and videos
- Weights & Biases (wandb) for cloud-based tracking
- MLflow for experiment management

**Sources:** [benchmarl/experiment/logger.py:29-280]()

## Callback System API

The callback system enables custom logic injection at key points during experiment execution.

```mermaid
classDiagram
    class CallbackNotifier {
        +callbacks: List[Callback]
        +_on_setup() void
        +_on_batch_collected(batch) void
        +_on_train_step(batch, group) Optional[TensorDictBase]
        +_on_train_end(training_td, group) void
        +_on_evaluation_end(rollouts) void
    }
    
    class Callback {
        <<abstract>>
        +on_setup(experiment) void
        +on_batch_collected(batch) void  
        +on_train_step(batch, group) Optional[TensorDictBase]
        +on_train_end(training_td, group) void
        +on_evaluation_end(rollouts) void
    }
    
    Experiment --|> CallbackNotifier
    CallbackNotifier --> Callback : manages
```

**Callback Hook Points:**
- `on_setup(experiment: Experiment)` - Called after experiment initialization
- `on_batch_collected(batch: TensorDictBase)` - Called after each data collection batch
- `on_train_step(batch: TensorDictBase, group: str) -> Optional[TensorDictBase]` - Called during each training step
- `on_train_end(training_td: TensorDictBase, group: str)` - Called after training iteration completes
- `on_evaluation_end(rollouts: List[TensorDictBase])` - Called after evaluation episodes

**Sources:** [benchmarl/experiment/experiment.py:317-347](), callback usage in [benchmarl/experiment/experiment.py:721-751]()

## Benchmark API

The `Benchmark` class orchestrates multiple experiments for systematic evaluation across algorithm and environment combinations.

```mermaid
flowchart TD
    A["Benchmark"] --> B["Experiment 1<br/>(Alg1 + Env1)"]
    A --> C["Experiment 2<br/>(Alg1 + Env2)"]  
    A --> D["Experiment 3<br/>(Alg2 + Env1)"]
    A --> E["Experiment 4<br/>(Alg2 + Env2)"]
    
    B --> F["Results Aggregation"]
    C --> F
    D --> F  
    E --> F
    
    F --> G["Statistical Analysis"]
    F --> H["Comparative Reporting"]
```

**Key Benchmark Methods:**
- `run()` - Execute all configured experiment combinations
- `run_sequential()` - Run experiments one after another
- `run_parallel()` - Run experiments concurrently when possible

**Sources:** Based on benchmark system architecture shown in diagrams

## API Usage Patterns

### Basic Experiment Setup

```python
# Load configurations
experiment_config = ExperimentConfig.get_from_yaml()
algorithm_config = MappoConfig.get_from_yaml()
model_config = MlpConfig.get_from_yaml()
task = VmasTask.NAVIGATION.get_from_yaml()

# Create and run experiment
experiment = Experiment(
    task=task,
    algorithm_config=algorithm_config,
    model_config=model_config,
    seed=42,
    config=experiment_config
)
experiment.run()
```

### Custom Algorithm Implementation

```python
class CustomAlgorithm(Algorithm):
    def _get_loss(self, group, policy_for_loss, continuous):
        # Implement loss function
        pass
        
    def _get_policy_for_loss(self, group, model_config, continuous):
        # Implement policy network
        pass
        
    def process_batch(self, group, batch):
        # Process collected data
        return batch

@dataclass        
class CustomAlgorithmConfig(AlgorithmConfig):
    @staticmethod
    def associated_class():
        return CustomAlgorithm
        
    @staticmethod  
    def on_policy():
        return True
```

**Sources:** [benchmarl/algorithms/common.py:280-364](), [benchmarl/algorithms/common.py:404-481]()