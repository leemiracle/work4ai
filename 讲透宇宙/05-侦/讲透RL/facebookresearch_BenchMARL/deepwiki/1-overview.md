<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/BenchMARL · page 1 Overview · fetched 2026-11-13 -->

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

