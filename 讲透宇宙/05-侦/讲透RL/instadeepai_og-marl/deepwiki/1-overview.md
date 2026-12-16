<!-- source: DeepWiki mcp.deepwiki.com · repo instadeepai/og-marl · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/datasets.md](docs/datasets.md)
- [docs/html_from_dict.py](docs/html_from_dict.py)
- [docs/updates.md](docs/updates.md)
- [examples/download_dataset.py](examples/download_dataset.py)
- [mkdocs.yml](mkdocs.yml)

</details>



## Purpose and Scope

This page provides a high-level introduction to OG-MARL (Off-the-Grid Multi-Agent Reinforcement Learning), its architecture, and core components. It explains the library's purpose as an offline MARL research tool and describes how its major systems work together.

For detailed installation instructions, see [Installation and Setup](#1.1). For step-by-step usage examples, see [Quick Start Guide](#1.2). For information about specific subsystems, refer to the sections on [Datasets](#2), [Environments](#3), [Training Systems](#4), and [Core Components](#5).

## What is OG-MARL?

OG-MARL is a comprehensive library for offline multi-agent reinforcement learning research. It addresses the lack of standardized benchmarking in offline MARL by providing:

- **Diverse Datasets**: Pre-collected experience datasets from multiple sources (OG-MARL, CFCQL, OMIGA, OMAR, AlberDICE) spanning various quality levels (Good, Medium, Poor, Expert, Replay)
- **Unified Environment Interface**: Wrappers for 10+ popular MARL environments including SMAC v1/v2, MAMuJoCo, PettingZoo, Flatland, and RWARE
- **Multiple Training Frameworks**: Baseline implementations in TensorFlow 2, JAX, and PyTorch for algorithm comparison
- **Dataset Management Tools**: Comprehensive utilities for downloading, analyzing, manipulating, and documenting datasets
- **Standardized Evaluation**: Integration with MARL-eval for reproducible experimental reporting

The library enables researchers to train decentralized multi-agent controllers from static datasets without requiring environment interaction, which is critical for real-world applications where online data collection is expensive or dangerous.

**Sources:** [README.md:37-43](), [README.md:119-121]()

## System Architecture

The following diagram shows the main architectural layers and how they interact:

```mermaid
graph TB
    subgraph CLI["Command Line Interface"]
        HydraCLI["Hydra Configuration Manager"]
        DownloadScript["examples/download_dataset.py"]
    end
    
    subgraph DataLayer["Data Management Layer"]
        VaultUtils["og_marl/vault_utils/"]
        DownloadFn["download_and_unzip_vault()"]
        AnalyzeFn["analyse_vault()"]
        SubsampleFn["subsample_vault()"]
        HuggingFace["HuggingFace Hub<br/>InstaDeepAI/og-marl"]
        LocalVaults["Local Storage<br/>./vaults/"]
    end
    
    subgraph EnvLayer["Environment Layer"]
        EnvFactory["og_marl/environments/get_environment()"]
        SMAC["og_marl/environments/smacv1.py<br/>og_marl/environments/smacv2.py"]
        MuJoCo["og_marl/environments/mamujoco.py<br/>og_marl/environments/gymnasium_mamujoco.py"]
        PZ["og_marl/environments/pursuit.py<br/>og_marl/environments/coop_pong.py"]
        Other["og_marl/environments/flatland.py<br/>og_marl/environments/rware.py"]
    end
    
    subgraph TrainLayer["Training Systems Layer"]
        TF2["og_marl/tf2_systems/<br/>BaseOnlineSystem<br/>IDDPG, IQL, MADDPG, QMIX"]
        JAX["og_marl/jax_systems/<br/>Oryx, BC, MAICQ"]
        Torch["og_marl/torch_systems/<br/>IDDPG-BC, MADDPG-CQL"]
    end
    
    subgraph CoreInfra["Core Infrastructure"]
        ReplayBuffer["og_marl/replay_buffers/<br/>FlashbaxReplayBuffer"]
        Loggers["og_marl/loggers/<br/>BaseLogger, WandbLogger"]
        Networks["og_marl/networks/<br/>Recurrent policies/critics"]
    end
    
    subgraph Docs["Documentation System"]
        MkDocs["mkdocs.yml"]
        DatasetCards["docs/dataset_cards/"]
        Notebooks["examples/*.ipynb"]
    end
    
    HydraCLI --> TF2
    HydraCLI --> JAX
    HydraCLI --> Torch
    DownloadScript --> DownloadFn
    
    DownloadFn --> HuggingFace
    HuggingFace --> LocalVaults
    VaultUtils --> LocalVaults
    AnalyzeFn --> LocalVaults
    SubsampleFn --> LocalVaults
    
    EnvFactory --> SMAC
    EnvFactory --> MuJoCo
    EnvFactory --> PZ
    EnvFactory --> Other
    
    TF2 --> EnvFactory
    JAX --> EnvFactory
    Torch --> EnvFactory
    
    TF2 --> ReplayBuffer
    JAX --> ReplayBuffer
    Torch --> ReplayBuffer
    
    ReplayBuffer --> LocalVaults
    
    TF2 --> Networks
    JAX --> Networks
    Torch --> Networks
    
    TF2 --> Loggers
    JAX --> Loggers
    Torch --> Loggers
    
    AnalyzeFn --> DatasetCards
    DatasetCards --> MkDocs
    Notebooks --> MkDocs
```

**OG-MARL Architecture Layers**

This diagram illustrates the layered architecture. The **Data Management Layer** handles dataset download from HuggingFace using `download_and_unzip_vault()`, stores them locally in Flashbax Vault format, and provides analysis/manipulation utilities. The **Environment Layer** provides unified access through `get_environment()` to diverse MARL environments. The **Training Systems Layer** implements algorithms in three frameworks (TF2, JAX, PyTorch), all sharing the **Core Infrastructure** (replay buffers, loggers, networks). The **Documentation System** uses MkDocs to generate the website from Markdown files and Jupyter notebooks.

**Sources:** [README.md:49-70](), [mkdocs.yml:39-61](), [examples/download_dataset.py:1-33]()

## Core Components

### Dataset Management

The dataset management system is the most critical infrastructure component. All datasets are stored in **Flashbax Vault** format (`.vlt` directories) with hierarchical organization:

```
vaults/
├── og_marl/
│   ├── smac_v1/
│   │   └── 3m.vlt/
│   │       ├── Good/
│   │       ├── Medium/
│   │       └── Poor/
│   └── mamujoco/
│       └── 2halfcheetah.vlt/
├── cfcql/
│   └── smac_v1/
│       └── 5m_vs_6m.vlt/
└── omiga/
    └── mamujoco/
        └── 6halfcheetah.vlt/
```

The `og_marl/vault_utils/` module provides the primary API:

| Function | Purpose |
|----------|---------|
| `download_and_unzip_vault()` | Downloads dataset from HuggingFace and extracts locally |
| `get_available_uids()` | Lists quality levels available for a dataset |
| `describe_structure()` | Reports shapes, episode counts, transition counts |
| `describe_episode_returns()` | Computes statistics (mean, std, quartiles, skewness) |
| `describe_coverage()` | Calculates Joint SACo and Average OACo metrics |
| `subsample_smaller_vault()` | Reduces dataset size while preserving episodes |
| `subsample_similar()` | Matches return distributions between datasets |
| `combine_vaults()` | Merges multiple datasets |

Datasets are hosted on HuggingFace at `InstaDeepAI/og-marl` and automatically downloaded when needed during training.

**Sources:** [README.md:94-127](), [examples/download_dataset.py:16-26]()

### Environment Support

OG-MARL supports diverse multi-agent environments through a unified interface:

| Environment | Scenarios | Action Space | Observation | File Path |
|-------------|-----------|--------------|-------------|-----------|
| SMAC v1 | 3m, 8m, 2s3z, 5m_vs_6m, etc. | Discrete | Vector | `og_marl/environments/smacv1.py` |
| SMAC v2 | terran_5_vs_5, zerg_5_vs_5, etc. | Discrete | Vector | `og_marl/environments/smacv2.py` |
| MAMuJoCo | 2halfcheetah, 2ant, 4ant, etc. | Continuous | Vector | `og_marl/environments/mamujoco.py` |
| PettingZoo | Pursuit, Co-op Pong | Discrete | Pixels/Vector | `og_marl/environments/pursuit.py` |
| Flatland | 3_trains, 5_trains | Discrete | Vector | `og_marl/environments/flatland.py` |
| RWARE | small-2ag, tiny-4ag | Discrete | Vector | `og_marl/environments/rware.py` |

All environments are accessed through the factory function `get_environment(source, env_name, scenario)` located in `og_marl/environments/`.

**Sources:** [README.md:129-137]()

### Training Systems

OG-MARL provides baseline implementations in three frameworks:

**TensorFlow 2 Systems** (`og_marl/tf2_systems/`):
- `BaseOnlineSystem` - Abstract base class for all TF2 systems
- `iql_cql.py` - Independent Q-Learning with Conservative Q-Learning
- `iddpg_bc.py` - Independent DDPG with Behavior Cloning
- `maddpg_cql.py` - Multi-Agent DDPG with Conservative Q-Learning
- `qmix_cql.py` - QMIX with Conservative Q-Learning

**JAX Systems** (`og_marl/jax_systems/`):
- `discrete_oryx.py` - Oryx for discrete action spaces
- `cont_oryx.py` - Oryx for continuous action spaces
- `bc.py` - Behavior Cloning
- `maicq.py` - Multi-Agent ICQ

**PyTorch Systems** (`og_marl/torch_systems/`):
- `iddpg_bc.py` - IDDPG with Behavior Cloning
- `maddpg_cql.py` - MADDPG with Conservative Q-Learning

All systems use **Hydra** for configuration management, with config files located in each system's `configs/` subdirectory.

**Sources:** [README.md:66-70](), [README.md:72-92](), [README.md:172-174]()

## Training Workflow

The following diagram shows how components interact during a typical training run:

```mermaid
sequenceDiagram
    participant User
    participant Hydra as "Hydra Config<br/>og_marl/tf2_systems/offline/configs/"
    participant System as "Training System<br/>(e.g., iql_cql.py)"
    participant Vault as "vault_utils/<br/>download_and_unzip_vault()"
    participant HF as "HuggingFace Hub"
    participant Env as "get_environment()"
    participant Buffer as "FlashbaxReplayBuffer"
    participant Logger as "Logger<br/>(WandB/Terminal/JSON)"
    
    User->>System: python iql_cql.py task.env=smac_v1 task.scenario=3m
    System->>Hydra: Load configuration
    Hydra-->>System: Config object
    
    System->>Vault: Check if dataset exists locally
    alt Dataset not found
        Vault->>HF: Download dataset
        HF-->>Vault: ZIP file
        Vault->>Vault: Unzip to ./vaults/
    end
    
    System->>Env: get_environment(source, env, scenario)
    Env-->>System: Environment wrapper
    
    System->>Buffer: Initialize FlashbaxReplayBuffer
    System->>Buffer: populate_from_vault(vault_path, vault_uid)
    Buffer->>Vault: Read experience data
    Vault-->>Buffer: Transitions, episodes, metadata
    
    loop Training Loop
        System->>Buffer: sample(batch_size)
        Buffer-->>System: Batch of experiences
        System->>System: Update networks
        
        alt Evaluation step
            System->>Env: reset(), step()
            Env-->>System: Episode returns
            System->>Logger: log_episode_info()
        end
    end
    
    System->>Logger: Save final results
    Logger-->>User: Training complete
```

**Typical Training Workflow**

This sequence diagram illustrates the execution flow when training a system. The user invokes a training script with Hydra parameters. The system loads configuration, checks for the dataset locally (downloading from HuggingFace if needed), initializes the environment wrapper via `get_environment()`, populates a `FlashbaxReplayBuffer` from the vault, then enters the training loop where it samples batches, updates networks, periodically evaluates in the environment, and logs metrics.

**Sources:** [README.md:66-70](), [examples/download_dataset.py:24-26]()

## Key Features

### Framework-Agnostic Dataset API

Datasets use **Flashbax Vault** format, which is JAX-native but accessible from any framework:

```python
from flashbax.vault import Vault
import jax
import numpy as np

vault = Vault("og_marl/smac_v1/2s3z.vlt", vault_uid="Good")
experience = vault.read().experience
numpy_experience = jax.tree.map(lambda x: np.array(x), experience)
```

This design allows TensorFlow 2 and PyTorch systems to use the same datasets as JAX systems without conversion overhead.

**Sources:** [README.md:94-117]()

### Multiple Dataset Sources

OG-MARL aggregates datasets from 5 research initiatives:

| Source | Paper | Environments | Year |
|--------|-------|--------------|------|
| `og_marl` | Formanek et al. | SMAC v1/v2, MAMuJoCo, PettingZoo, Flatland | 2023 |
| `cfcql` | Shao et al. | SMAC v1 | 2023 |
| `omiga` | Wang et al. | SMAC v1, MAMuJoCo | 2023 |
| `omar` | Pan et al. | MAMuJoCo, MPE | 2022 |
| `alberdice` | - | Various | - |

Each source provides datasets at different quality levels (Good/Medium/Poor or Expert/Replay/Mixed) to benchmark algorithm robustness.

**Sources:** [README.md:139-148]()

### Automated Documentation Generation

The documentation system automatically generates dataset cards from metadata:

- Jupyter notebooks in `examples/` analyze vaults and export statistics
- Scripts generate visualizations (histograms, violin plots, Q-Q plots)
- MkDocs compiles Markdown files into the website
- GitHub Actions deploys to GitHub Pages on commits

This ensures documentation stays synchronized with datasets.

**Sources:** [mkdocs.yml:1-99](), [README.md:20-22]()

### Standardized Evaluation

All systems integrate with **MARL-eval** for consistent result reporting. Metrics are logged in standardized JSON format, enabling:

- Performance profile comparisons across algorithms
- Sample efficiency curves with confidence intervals
- Statistical significance testing
- Reproducible benchmarking

**Sources:** [README.md:183-185]()

## Repository Structure

```
og-marl/
├── og_marl/
│   ├── environments/          # Environment wrappers
│   ├── tf2_systems/           # TensorFlow 2 baselines
│   ├── jax_systems/           # JAX baselines
│   ├── torch_systems/         # PyTorch baselines
│   ├── replay_buffers/        # FlashbaxReplayBuffer
│   ├── loggers/               # Logging infrastructure
│   ├── networks/              # Neural network architectures
│   └── vault_utils/           # Dataset management utilities
├── examples/
│   ├── download_dataset.py    # CLI dataset downloader
│   └── *.ipynb                # Tutorial notebooks
├── docs/
│   ├── dataset_cards/         # Dataset documentation
│   └── baselines/             # Baseline results
├── install_environments/      # Environment setup scripts
│   └── requirements/          # Per-environment dependencies
├── mkdocs.yml                 # Documentation configuration
└── README.md                  # Main documentation
```

**Sources:** [README.md:1-231](), [mkdocs.yml:39-61]()

## Design Philosophy

OG-MARL is designed around several core principles:

1. **Standardization**: Unified APIs across environments, datasets, and frameworks
2. **Reproducibility**: Version-controlled datasets, deterministic evaluation, standardized metrics
3. **Accessibility**: Simple installation, clear documentation, example notebooks
4. **Extensibility**: Modular architecture allows easy addition of new algorithms, environments, or datasets
5. **Performance**: JAX systems with JIT compilation and optimized replay buffers for fast training

The library prioritizes research utility over production deployment, providing tools for rigorous algorithm comparison rather than scalable deployment infrastructure.

**Sources:** [README.md:37-43]()

## Getting Started

To begin using OG-MARL:

1. **Installation**: See [Installation and Setup](#1.1) for environment setup
2. **Quick Start**: Follow [Quick Start Guide](#1.2) for your first training run
3. **Datasets**: Explore available datasets in [Datasets](#2)
4. **Environments**: Review supported environments in [Environments](#3)
5. **Training**: Learn about training systems in [Training Systems](#4)

The recommended entry point is the Quick Start Guide, which walks through downloading a dataset and training a simple baseline.

**Sources:** [README.md:49-70]()

---

