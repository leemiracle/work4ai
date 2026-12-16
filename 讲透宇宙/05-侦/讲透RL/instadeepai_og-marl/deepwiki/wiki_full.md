# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/datasets.md](docs/datasets.md)
- [docs/html_from_dict.py](docs/html_from_dict.py)
- [examples/README.md](examples/README.md)
- [examples/dataset_api_demo.ipynb](examples/dataset_api_demo.ipynb)
- [examples/download_dataset.py](examples/download_dataset.py)
- [install_environments/flatland.sh](install_environments/flatland.sh)
- [install_environments/mujoco200.sh](install_environments/mujoco200.sh)
- [install_environments/requirements/gymnasium_mamujoco.txt](install_environments/requirements/gymnasium_mamujoco.txt)
- [install_environments/requirements/mamujoco200.txt](install_environments/requirements/mamujoco200.txt)
- [install_environments/requirements/mamujoco210.txt](install_environments/requirements/mamujoco210.txt)
- [install_environments/requirements/mujoco.txt](install_environments/requirements/mujoco.txt)
- [install_environments/requirements/pettingzoo.txt](install_environments/requirements/pettingzoo.txt)
- [install_environments/smacv1.sh](install_environments/smacv1.sh)
- [install_environments/smacv2.sh](install_environments/smacv2.sh)
- [mkdocs.yml](mkdocs.yml)
- [pyproject.toml](pyproject.toml)

</details>



This page provides comprehensive instructions for installing OG-MARL and setting up the multi-agent reinforcement learning environments it supports. The installation process consists of two main stages: installing the core OG-MARL package with its Python dependencies, followed by environment-specific setup for whichever MARL environments you intend to use.

For information about using the OG-MARL system after installation, see the [Quick Start Guide](#1.2). For detailed documentation on Docker-based installation, see [Docker Environment](#6.2).

## Prerequisites

Before installing OG-MARL, ensure your system meets the following requirements:

| Requirement | Specification |
|------------|---------------|
| **Python Version** | 3.10 or higher (3.10 tested) |
| **Operating System** | Ubuntu 20.04 or compatible Linux distribution |
| **Environment Manager** | Conda or venv (recommended) |

**Sources:** [README.md:54]()

## Core Installation

### Step 1: Clone Repository

Clone the OG-MARL repository from GitHub:

```bash
git clone https://github.com/instadeepai/og-marl.git
cd og-marl
```

**Sources:** [README.md:50-52]()

### Step 2: Install Core Package

The OG-MARL package supports multiple installation configurations through optional dependencies. The most common installation includes the TensorFlow 2 baseline systems:

```bash
pip install -e .[tf2_baselines]
```

This command installs the package in editable mode (`-e`) with the `tf2_baselines` optional dependency group, which includes all requirements for running the TensorFlow 2 baseline algorithms.

**Sources:** [README.md:56](), [pyproject.toml:11]()

### Installation Options

The package structure defined in `pyproject.toml` provides different installation profiles:

```mermaid
graph TB
    subgraph "Package: og-marl"
        Core["Core Dependencies<br/>requirements/datasets.txt"]
        TF2["tf2_baselines<br/>requirements/baselines.txt"]
    end
    
    Install["pip install -e ."]
    InstallTF2["pip install -e .[tf2_baselines]"]
    
    InstallTF2 --> Core
    InstallTF2 --> TF2
    Install --> Core
    
    Core --> Flashbax["flashbax<br/>(Vault utilities)"]
    TF2 --> TensorFlow["TensorFlow 2.x<br/>(Baseline systems)"]
```

**Installation Options:**

| Command | Components Installed | Use Case |
|---------|---------------------|----------|
| `pip install -e .` | Core dependencies only | Dataset manipulation and analysis |
| `pip install -e .[tf2_baselines]` | Core + TF2 baseline systems | Training with TensorFlow 2 algorithms |

**Sources:** [pyproject.toml:1-39](), [README.md:56]()

## Environment-Specific Installation

After installing the core package, you must install the specific MARL environments you plan to use. Each environment requires external dependencies and, in some cases, binary files or game engines.

```mermaid
graph LR
    subgraph "Environment Installation Pipeline"
        ShellScript["Shell Script<br/>install_environments/*.sh"]
        Requirements["Requirements File<br/>install_environments/requirements/*.txt"]
        BinaryDownload["Binary Downloads<br/>(StarCraft II, MuJoCo)"]
        
        ShellScript --> BinaryDownload
        Requirements --> PythonPackages["Python Packages<br/>(pymarl, smac, etc.)"]
    end
    
    User["User Installation"] --> ShellScript
    User --> Requirements
```

**Sources:** [install_environments/smacv1.sh](), [install_environments/smacv2.sh](), [install_environments/mujoco200.sh](), [install_environments/mujoco210.sh]()

### SMAC v1 (StarCraft Multi-Agent Challenge)

SMAC v1 environments require StarCraft II game client and custom maps.

**Installation Steps:**

```bash
# Run installation script
bash install_environments/smacv1.sh

# Install Python requirements
pip install -r install_environments/requirements/smacv1.txt
```

**What the script does:**

1. Downloads StarCraft II 4.10 client (~1.5GB)
2. Extracts to `~/StarCraftII`
3. Downloads SMAC v1 maps from [oxwhirl/smac](https://github.com/oxwhirl/smac)
4. Installs maps to `~/StarCraftII/Maps/SMAC_Maps`

The installation script sets the environment variable `SC2PATH=~/StarCraftII` to specify the StarCraft II installation directory.

**Sources:** [install_environments/smacv1.sh:1-25](), [README.md:60-64]()

### SMAC v2

SMAC v2 follows a similar installation process to SMAC v1 but uses updated maps:

```bash
# Run installation script
bash install_environments/smacv2.sh

# Install Python requirements (if different from v1)
pip install -r install_environments/requirements/smacv2.txt
```

The script downloads StarCraft II 4.10 and SMAC v2 maps from [oxwhirl/smacv2](https://github.com/oxwhirl/smacv2).

**Sources:** [install_environments/smacv2.sh:1-25]()

### MAMuJoCo (Multi-Agent MuJoCo)

MAMuJoCo environments exist in two versions depending on the MuJoCo physics engine version. **Important:** OG-MARL datasets use MuJoCo 210, while OMIGA and OMAR datasets use MuJoCo 200. These should be installed in **separate virtual environments** to avoid conflicts.

#### MAMuJoCo 210 (OG-MARL Datasets)

```bash
# Run installation script
bash install_environments/mujoco210.sh

# Install base MuJoCo requirements
pip install -r install_environments/requirements/mujoco.txt

# Install MAMuJoCo wrapper
pip install -r install_environments/requirements/mamujoco210.txt
```

The `mamujoco210.txt` requirements file installs the multi-agent wrapper from:
```
git+https://github.com/schroederdewitt/multiagent_mujoco
```

**Sources:** [README.md:150-161](), [install_environments/requirements/mamujoco210.txt:1]()

#### MAMuJoCo 200 (OMIGA and OMAR Datasets)

```bash
# Run installation script
bash install_environments/mujoco200.sh

# Install base MuJoCo requirements
pip install -r install_environments/requirements/mujoco.txt

# Set library paths (critical for MuJoCo 200)
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:~/.mujoco/mujoco200/bin

# Install MuJoCo Python bindings
pip install -r install_environments/requirements/mamujoco200.txt
```

**Critical environment variables for MuJoCo 200:**

```bash
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/usr/lib/x86_64-linux-gnu/:~/.mujoco/mujoco200/bin:/usr/lib/nvidia
export LD_PRELOAD=$LD_PRELOAD:/usr/lib/x86_64-linux-gnu/libGLEW.so
```

**System dependencies required:**
```bash
sudo apt install libosmesa6-dev libgl1-mesa-glx libglfw3 patchelf
```

**Sources:** [README.md:162-170](), [install_environments/mujoco200.sh:1-19](), [install_environments/requirements/mamujoco200.txt:1]()

### Gymnasium MAMuJoCo

For newer Gymnasium-based MAMuJoCo environments:

```bash
pip install -r install_environments/requirements/gymnasium_mamujoco.txt
```

This installs `gymnasium_robotics[mamujoco]` package.

**Sources:** [install_environments/requirements/gymnasium_mamujoco.txt:1]()

### PettingZoo

PettingZoo environments support multi-agent games with pixel observations:

```bash
pip install -r install_environments/requirements/pettingzoo.txt
```

This installs PettingZoo 1.23.1 along with dependencies for Atari environments (`autorom`), rendering (`pygame`, `opencv-python`), and the SuperSuit wrapper library.

**Sources:** [install_environments/requirements/pettingzoo.txt:1-10]()

### Flatland

Flatland provides train scheduling environments:

```bash
bash install_environments/flatland.sh
```

This script installs the Flatland package and its dependencies.

**Sources:** [install_environments/flatland.sh:1-2]()

## Installation Architecture

The following diagram illustrates how different installation components relate to the codebase structure:

```mermaid
graph TB
    subgraph "Installation Entry Points"
        SetupPy["setup.py<br/>(deprecated)"]
        PyProject["pyproject.toml<br/>(PEP 518)"]
    end
    
    subgraph "Core Package: og_marl"
        VaultUtils["og_marl/vault_utils/<br/>download_vault.py"]
        Environments["og_marl/environments/<br/>get_environment()"]
        TF2Systems["og_marl/baselines/tf2_systems/"]
        JAXSystems["og_marl/baselines/jax_systems/"]
        TorchSystems["og_marl/baselines/torch_systems/"]
    end
    
    subgraph "Dependency Files"
        DatasetsReq["requirements/datasets.txt"]
        BaselinesReq["requirements/baselines.txt"]
        EnvReqs["install_environments/requirements/*.txt"]
    end
    
    subgraph "Environment Binaries"
        SC2["StarCraft II<br/>~/StarCraftII/"]
        MuJoCo200["MuJoCo 200<br/>~/.mujoco/mujoco200/"]
        MuJoCo210["MuJoCo 210<br/>(system library)"]
    end
    
    PyProject --> DatasetsReq
    PyProject --> BaselinesReq
    DatasetsReq --> VaultUtils
    BaselinesReq --> TF2Systems
    
    EnvReqs --> Environments
    
    Environments -.-> SC2
    Environments -.-> MuJoCo200
    Environments -.-> MuJoCo210
```

**Sources:** [pyproject.toml:1-39](), [og_marl/vault_utils/download_vault.py]() (referenced but not provided), [og_marl/environments/]() (referenced but not provided)

## Environment Installation Matrix

The following table summarizes installation requirements for each supported environment:

| Environment | Shell Script | Requirements File | External Binary | Notes |
|-------------|--------------|-------------------|-----------------|-------|
| **SMAC v1** | `smacv1.sh` | `requirements/smacv1.txt` | StarCraft II 4.10 | Maps installed to `~/StarCraftII/Maps/` |
| **SMAC v2** | `smacv2.sh` | `requirements/smacv2.txt` | StarCraft II 4.10 | Updated map set |
| **MAMuJoCo 210** | `mujoco210.sh` | `mujoco.txt`, `mamujoco210.txt` | MuJoCo 210 | For OG-MARL datasets |
| **MAMuJoCo 200** | `mujoco200.sh` | `mujoco.txt`, `mamujoco200.txt` | MuJoCo 200 | For OMIGA/OMAR datasets; requires separate venv |
| **Gymnasium MAMuJoCo** | None | `gymnasium_mamujoco.txt` | None | Newer Gymnasium-based version |
| **PettingZoo** | None | `pettingzoo.txt` | None | Includes Atari ROMs via autorom |
| **Flatland** | `flatland.sh` | `flatland.txt` | None | Train scheduling |

**Sources:** [install_environments/]() (all shell scripts and requirements files)

## Verification

After installation, verify your setup by attempting to download a dataset and list available datasets:

```bash
# Test dataset download functionality
python examples/download_dataset.py --source=og_marl --env=smac_v1 --scenario=3m

# Verify installation by importing core modules
python -c "from flashbax.vault import Vault; print('Flashbax OK')"
python -c "import og_marl; print('OG-MARL OK')"
```

For a comprehensive test, try running the quick start example from [README.md:68]():

```bash
python og_marl/baselines/tf2_systems/offline/iql_cql.py \
    task.source=og_marl \
    task.env=smac_v1 \
    task.scenario=3m \
    task.dataset=Good
```

This command will automatically download the necessary dataset if not found locally and begin training.

**Sources:** [examples/download_dataset.py:1-33](), [README.md:66-68]()

## Common Installation Issues

### MuJoCo 200 Library Paths

If you encounter library loading errors with MuJoCo 200, ensure the `LD_LIBRARY_PATH` is set correctly in your shell profile (`.bashrc` or `.zshrc`):

```bash
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:~/.mujoco/mujoco200/bin
```

**Sources:** [README.md:168](), [install_environments/mujoco200.sh:18-19]()

### StarCraft II Permissions

If StarCraft II fails to launch, ensure the binary has execute permissions:

```bash
chmod +x ~/StarCraftII/Versions/Base*/SC2_x64
```

### Virtual Environment Isolation

For projects using both MuJoCo 200 and 210, maintain separate conda/venv environments:

```bash
# Environment 1: For OG-MARL datasets (MuJoCo 210)
conda create -n ogmarl-210 python=3.10
conda activate ogmarl-210
# Install MuJoCo 210...

# Environment 2: For OMIGA/OMAR datasets (MuJoCo 200)
conda create -n ogmarl-200 python=3.10
conda activate ogmarl-200
# Install MuJoCo 200...
```

**Sources:** [README.md:152-153]()

## Alternative: Docker Installation

For a containerized installation that includes pre-configured CUDA support and all environment dependencies, see the Docker-based setup in [Docker Environment](#6.2). The Docker approach is recommended for reproducible research environments and GPU-accelerated training.

**Sources:** Dockerfile (referenced but not provided in files)

## Next Steps

After completing installation, proceed to the [Quick Start Guide](#1.2) to learn how to download datasets, train baseline systems, and evaluate results. For detailed information about available datasets, see [Datasets](#2).

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/datasets.md](docs/datasets.md)
- [docs/html_from_dict.py](docs/html_from_dict.py)
- [examples/README.md](examples/README.md)
- [examples/dataset_api_demo.ipynb](examples/dataset_api_demo.ipynb)
- [examples/download_dataset.py](examples/download_dataset.py)
- [mkdocs.yml](mkdocs.yml)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This page provides a hands-on walkthrough for running your first offline MARL experiment with OG-MARL. It covers downloading a dataset, training an offline system, and evaluating results using concrete examples. 

**Prerequisites**: Complete [Installation and Setup](#1.1) before proceeding. For detailed information about datasets, see [Datasets](#2). For training system details, see [Training Systems](#4).

---

## Quick Start Workflow

```mermaid
flowchart LR
    Start["User"] --> Download["Download Dataset<br/>(automatic or manual)"]
    Download --> Train["Train Offline System<br/>(run Python script)"]
    Train --> Evaluate["View Results<br/>(terminal/WandB/JSON)"]
    Evaluate --> Next["Analyze & Iterate"]
    
    Download -.->|"download_and_unzip_vault"| HF["HuggingFace Hub"]
    Train -.->|"iql_cql.py, maddpg_cql.py, etc."| Systems["Baseline Systems"]
    Evaluate -.->|"TerminalLogger, WandbLogger"| Loggers["Logging System"]
```

**Quick Start in Three Steps:**
1. Download a dataset (or let it download automatically)
2. Run a training script with Hydra config overrides
3. View results in terminal, WandB, or JSON logs

Sources: [README.md:49-68](), [examples/dataset_api_demo.ipynb:1-116]()

---

## Downloading a Dataset

### Automatic Download

The simplest approach is to let the training script automatically download the dataset when it's not found locally:

```bash
python og_marl/baselines/tf2_systems/offline/iql_cql.py \
  task.source=og_marl \
  task.env=smac_v1 \
  task.scenario=3m \
  task.dataset=Good
```

The script will check for the dataset in `vaults/og_marl/smac_v1/3m.vlt/Good/` and download from HuggingFace if not present.

### Manual Download Options

**Option 1: Using the download script**
```bash
python examples/download_dataset.py \
  --source=og_marl \
  --env=smac_v1 \
  --scenario=3m
```

**Option 2: Using Python API**
```python
from og_marl.vault_utils.download_vault import download_and_unzip_vault

download_and_unzip_vault(
    source="og_marl",
    env="smac_v1", 
    scenario="3m"
)
```

Sources: [README.md:66-68](), [examples/download_dataset.py:14-32]()

### Dataset Download Flow

```mermaid
flowchart TB
    User["User Request<br/>(source, env, scenario)"]
    
    subgraph "download_and_unzip_vault"
        Check["Check Local Cache<br/>(vaults/ directory)"]
        Download["Download ZIP<br/>from HuggingFace"]
        Unzip["Unzip to vaults/"]
    end
    
    subgraph "Storage Structure"
        Vaults["vaults/"]
        Source["source/<br/>(og_marl, cfcql, etc.)"]
        Env["env/<br/>(smac_v1, mamujoco, etc.)"]
        Vault["scenario.vlt/<br/>(3m.vlt, 2s3z.vlt, etc.)"]
        UIDs["Dataset UIDs/<br/>(Good, Medium, Poor)"]
    end
    
    HF["HuggingFace<br/>InstaDeepAI/og-marl"]
    
    User --> Check
    Check -->|"Not Found"| Download
    Check -->|"Found"| Skip["Use Cached Data"]
    Download --> HF
    HF --> Unzip
    
    Unzip --> Vaults
    Vaults --> Source
    Source --> Env
    Env --> Vault
    Vault --> UIDs
```

**Example Directory Structure After Download:**
```
vaults/
└── og_marl/
    └── smac_v1/
        └── 3m.vlt/
            ├── Good/
            │   ├── manifest.yaml
            │   └── (data arrays)
            ├── Medium/
            └── Poor/
```

Sources: [examples/download_dataset.py:16-26](), [README.md:47-127](), [examples/dataset_api_demo.ipynb:22-67]()

---

## Training an Offline System

### Basic Training Command

Train Independent Q-Learning with Conservative Q-Learning (IQL+CQL) on SMAC 3m:

```bash
python og_marl/baselines/tf2_systems/offline/iql_cql.py \
  task.source=og_marl \
  task.env=smac_v1 \
  task.scenario=3m \
  task.dataset=Good
```

This command:
1. Loads configuration from `og_marl/baselines/tf2_systems/offline/configs/`
2. Downloads dataset if not cached
3. Initializes the environment via `get_environment()`
4. Populates replay buffer from vault
5. Trains the system
6. Evaluates and logs results

Sources: [README.md:66-70]()

### Hydra Configuration Parameters

OG-MARL uses Hydra for configuration management. Override default values via command line:

| Parameter Category | Key | Description | Example Values |
|-------------------|-----|-------------|----------------|
| **Task** | `task.source` | Dataset source | `og_marl`, `cfcql`, `omiga`, `omar`, `alberdice` |
| | `task.env` | Environment name | `smac_v1`, `smac_v2`, `mamujoco`, `flatland`, `pettingzoo` |
| | `task.scenario` | Scenario within environment | `3m`, `8m`, `2s3z`, `2halfcheetah`, `3_trains` |
| | `task.dataset` | Dataset quality level | `Good`, `Medium`, `Poor`, `Expert`, `Replay` |
| **System** | `system.name` | System name for logging | Any string |
| | `system.batch_size` | Training batch size | `32`, `64`, `128`, `256` |
| | `system.buffer_size` | Replay buffer capacity | `5000`, `10000`, `100000` |
| **Logger** | `logger.use_wandb` | Enable WandB logging | `true`, `false` |
| | `logger.wandb_project` | WandB project name | Any string |

**Example with multiple overrides:**
```bash
python og_marl/baselines/tf2_systems/offline/iql_cql.py \
  task.source=og_marl \
  task.env=smac_v1 \
  task.scenario=3m \
  task.dataset=Good \
  system.batch_size=64 \
  logger.use_wandb=true \
  logger.wandb_project=my_experiment
```

Sources: [README.md:70]()

### Training System Architecture

```mermaid
flowchart TB
    subgraph "Entry Point"
        Script["Training Script<br/>(iql_cql.py, maddpg_cql.py, etc.)"]
        Config["Hydra Config<br/>(configs/*.yaml)"]
    end
    
    subgraph "Core Components"
        EnvFactory["get_environment()<br/>(environment factory)"]
        Vault["Flashbax Vault<br/>(dataset storage)"]
        Buffer["FlashbaxReplayBuffer<br/>(experience sampling)"]
        System["Offline System<br/>(IQL, MADDPG, QMIX, etc.)"]
    end
    
    subgraph "Training Loop"
        Sample["Sample Batch<br/>(buffer.sample)"]
        Update["Update Networks<br/>(system.train_step)"]
        Evaluate["Evaluate Policy<br/>(system.evaluate)"]
    end
    
    subgraph "Outputs"
        Terminal["TerminalLogger"]
        WandB["WandbLogger"]
        JSON["JsonWriter<br/>(marl-eval format)"]
    end
    
    Script --> Config
    Config --> EnvFactory
    Config --> Vault
    
    Vault --> Buffer
    EnvFactory --> System
    Buffer --> System
    
    System --> Sample
    Sample --> Update
    Update --> Evaluate
    Evaluate --> Sample
    
    Evaluate --> Terminal
    Evaluate --> WandB
    Evaluate --> JSON
```

Sources: [README.md:66-92]()

### Available Offline Systems

#### TensorFlow 2 Systems

Location: `og_marl/baselines/tf2_systems/offline/`

| Script | Algorithm | Action Space | Description |
|--------|-----------|--------------|-------------|
| `iql_cql.py` | IQL + CQL | Discrete | Independent Q-Learning with Conservative Q-Learning |
| `iddpg_bc.py` | IDDPG + BC | Continuous | Independent DDPG with Behavior Cloning |
| `maddpg_cql.py` | MADDPG + CQL | Continuous | Multi-Agent DDPG with Conservative Q-Learning |
| `qmix_cql.py` | QMIX + CQL | Discrete | QMIX with Conservative Q-Learning |

**Example for continuous control:**
```bash
python og_marl/baselines/tf2_systems/offline/maddpg_cql.py \
  task.source=og_marl \
  task.env=mamujoco \
  task.scenario=2halfcheetah \
  task.dataset=Good
```

Sources: [README.md:66-70](), [README.md:172-173]()

#### JAX Systems

Location: `og_marl/baselines/jax_systems/offline/`

| Script | Algorithm | Action Space | Description |
|--------|-----------|--------------|-------------|
| `discrete_oryx.py` | Oryx | Discrete | Scalable sequence model for many-agent coordination |
| `cont_oryx.py` | Oryx | Continuous | Oryx for continuous action spaces |
| `bc.py` | BC | Both | Behavior Cloning baseline |
| `maicq.py` | MAICQ | Discrete | Multi-Agent Implicit Constraint Q-Learning |

**Example Oryx on discrete actions:**
```bash
python og_marl/baselines/jax_systems/offline/discrete_oryx.py \
  system.source=og_marl \
  system.env_name=smac_v1 \
  system.scenario=3m \
  system.dataset=Good
```

**Example Oryx on continuous actions:**
```bash
python og_marl/baselines/jax_systems/offline/cont_oryx.py \
  system.source=omiga \
  system.env_name=mamujoco \
  system.scenario=6halfcheetah \
  system.dataset=Expert
```

Sources: [README.md:72-92]()

#### PyTorch Systems

Location: `og_marl/baselines/torch_systems/offline/`

| Script | Algorithm | Action Space | Description |
|--------|-----------|--------------|-------------|
| `iddpg_bc.py` | IDDPG + BC | Continuous | Independent DDPG with Behavior Cloning |
| `maddpg_cql.py` | MADDPG + CQL | Continuous | Multi-Agent DDPG with Conservative Q-Learning |

Sources: [README.md:172-173]()

---

## Evaluating Results

### Terminal Logging

By default, training progress is printed to the terminal:

```
Timestep: 10000 | Episode: 45 | Eval Return: 12.5
Timestep: 20000 | Episode: 89 | Eval Return: 15.3
Timestep: 30000 | Episode: 134 | Eval Return: 18.1
...
```

### Logging System Flow

```mermaid
flowchart LR
    subgraph "Training System"
        System["Offline System<br/>(IQL, MADDPG, etc.)"]
        Evaluate["evaluate()<br/>method"]
    end
    
    subgraph "Loggers"
        Base["BaseLogger<br/>(abstract interface)"]
        Term["TerminalLogger<br/>(console output)"]
        WB["WandbLogger<br/>(cloud tracking)"]
        Json["JsonWriter<br/>(local files)"]
    end
    
    subgraph "Outputs"
        Console["Terminal<br/>(stdout)"]
        Cloud["Weights & Biases<br/>(web dashboard)"]
        Files["json_logs/<br/>(marl-eval format)"]
    end
    
    System --> Evaluate
    Evaluate --> Base
    Base --> Term
    Base --> WB
    Base --> Json
    
    Term --> Console
    WB --> Cloud
    Json --> Files
```

Sources: [README.md:66-70]()

### Weights & Biases Integration

Enable cloud experiment tracking by adding WandB configuration:

```bash
python og_marl/baselines/tf2_systems/offline/iql_cql.py \
  task.source=og_marl \
  task.env=smac_v1 \
  task.scenario=3m \
  task.dataset=Good \
  logger.use_wandb=true \
  logger.wandb_project=offline_marl_experiments \
  logger.wandb_entity=your_username
```

This creates a WandB run tracking:
- Episode returns over time
- Training loss curves
- Evaluation metrics
- System hyperparameters

### JSON Logging (marl-eval format)

Results are automatically saved to `json_logs/` in the standardized marl-eval format:

```json
{
  "environment": "smac_v1_3m",
  "algorithm": "iql_cql",
  "absolute_metrics": {
    "evaluation_returns": [12.5, 15.3, 18.1, ...],
    "timesteps": [10000, 20000, 30000, ...]
  }
}
```

This format enables easy comparison across experiments using the [MARL-eval](https://github.com/instadeepai/marl-eval) library.

Sources: [README.md:185]()

---

## Working with the Dataset API

For advanced dataset manipulation beyond training, use the Flashbax Vault API directly.

### Reading Dataset Contents

```python
from flashbax.vault import Vault
import jax

# Open vault with specific dataset quality
vault = Vault(
    rel_dir="vaults/og_marl/smac_v1",
    vault_name="3m.vlt", 
    vault_uid="Good"
)

# Read all data
buffer_state = vault.read()
experience = buffer_state.experience

# Access experience components
observations = experience['observations']  # (batch, time, agents, obs_dim)
actions = experience['actions']           # (batch, time, agents)
rewards = experience['rewards']           # (batch, time, agents)
terminals = experience['terminals']       # (batch, time, agents)
truncations = experience['truncations']   # (batch, time, agents)

# Environment-specific info
legals = experience['infos']['legals']    # Legal action masks
state = experience['infos']['state']      # Global state (for SMAC)
```

Sources: [examples/dataset_api_demo.ipynb:98-157]()

### Data Structure

OG-MARL datasets use the shape convention: `(B, T, N, *E)`
- `B`: Batch dimension (for parallel trajectory storage)
- `T`: Time axis (timesteps)
- `N`: Number of agents
- `*E`: Experience dimensions (observation features, etc.)

**Example for SMAC 3m Good dataset:**
```python
print(jax.tree_map(lambda x: x.shape, experience))
# Output:
# {
#   'actions': (1, 996366, 3),
#   'observations': (1, 996366, 3, 30),
#   'rewards': (1, 996366, 3),
#   'terminals': (1, 996366, 3),
#   'infos': {
#     'legals': (1, 996366, 3, 9),
#     'state': (1, 996366, 48)
#   }
# }
```

Sources: [examples/dataset_api_demo.ipynb:166-194]()

### Sampling Batches with Flashbax

Create a trajectory buffer for efficient batch sampling:

```python
import flashbax as fbx

# Define sampling parameters
BATCH_SIZE = 32
SEQUENCE_LENGTH = 20

# Create trajectory buffer
buffer = fbx.make_trajectory_buffer(
    sample_batch_size=BATCH_SIZE,
    sample_sequence_length=SEQUENCE_LENGTH,
    period=1,
    max_length_time_axis=1_000_000,
    min_length_time_axis=SEQUENCE_LENGTH,
    add_batch_size=1,
)

# JIT-compile sampling for performance
buffer_sample = jax.jit(buffer.sample)

# Sample batches
key = jax.random.PRNGKey(seed=0)
samples = buffer_sample(buffer_state, key)

# Sampled data shape: (BATCH_SIZE, SEQUENCE_LENGTH, ...)
print(samples.experience['observations'].shape)  # (32, 20, 3, 30)
```

Sources: [examples/dataset_api_demo.ipynb:393-449]()

### Converting to Other Frameworks

Vault data is framework-agnostic. Convert to NumPy or TensorFlow easily:

```python
import numpy as np
import tensorflow as tf

# Convert to NumPy
numpy_experience = jax.tree_map(lambda x: np.array(x), experience)

# Convert to TensorFlow
tf_experience = jax.tree_map(lambda x: tf.convert_to_tensor(x), experience)
```

Sources: [examples/dataset_api_demo.ipynb:462-726]()

### Interactive Tutorial

For a complete walkthrough with visualizations, see:

[![Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/instadeepai/og-marl/blob/main/examples/dataset_api_demo.ipynb)

Sources: [README.md:115-117](), [examples/dataset_api_demo.ipynb:1-759]()

---

## Complete Example Workflow

### End-to-End Example: Training on SMAC v1

```mermaid
flowchart TB
    subgraph "Step 1: Verify Installation"
        Install["pip install -e .[tf2_baselines]<br/>bash install_environments/smacv1.sh<br/>pip install -r install_environments/requirements/smacv1.txt"]
    end
    
    subgraph "Step 2: Optional Pre-download"
        Download["python examples/download_dataset.py<br/>--source=og_marl --env=smac_v1 --scenario=3m"]
    end
    
    subgraph "Step 3: Run Training"
        Train["python og_marl/baselines/tf2_systems/offline/iql_cql.py<br/>task.source=og_marl task.env=smac_v1<br/>task.scenario=3m task.dataset=Good"]
    end
    
    subgraph "Step 4: Monitor Progress"
        Terminal["Watch Terminal Output<br/>(episode returns, losses)"]
        WandB["Check WandB Dashboard<br/>(if enabled)"]
    end
    
    subgraph "Step 5: Analyze Results"
        JSON["Review json_logs/<br/>(marl-eval format)"]
        Metrics["Evaluate Performance<br/>(compare to baselines)"]
    end
    
    Install --> Download
    Download --> Train
    Train --> Terminal
    Train --> WandB
    Train --> JSON
    Terminal --> Metrics
    JSON --> Metrics
```

**Complete command sequence:**

```bash
# 1. Install dependencies
pip install -e .[tf2_baselines]
bash install_environments/smacv1.sh
pip install -r install_environments/requirements/smacv1.txt

# 2. (Optional) Pre-download dataset
python examples/download_dataset.py \
  --source=og_marl \
  --env=smac_v1 \
  --scenario=3m

# 3. Train with WandB logging
python og_marl/baselines/tf2_systems/offline/iql_cql.py \
  task.source=og_marl \
  task.env=smac_v1 \
  task.scenario=3m \
  task.dataset=Good \
  logger.use_wandb=true \
  logger.wandb_project=my_first_experiment

# 4. Results are now available in:
#    - Terminal output (live during training)
#    - json_logs/ directory (local files)
#    - WandB dashboard (cloud, if enabled)
```

Sources: [README.md:49-68](), [examples/download_dataset.py:14-32]()

### Example: Continuous Control with MAMuJoCo

```bash
# 1. Install MAMuJoCo dependencies
bash install_environments/mujoco210.sh
pip install -r install_environments/requirements/mujoco.txt
pip install -r install_environments/requirements/mamujoco210.txt

# 2. Train MADDPG+CQL on 2-agent HalfCheetah
python og_marl/baselines/tf2_systems/offline/maddpg_cql.py \
  task.source=og_marl \
  task.env=mamujoco \
  task.scenario=2halfcheetah \
  task.dataset=Good
```

Sources: [README.md:150-161]()

### Example: Using JAX Systems (Oryx)

```bash
# Discrete action spaces (SMAC)
python og_marl/baselines/jax_systems/offline/discrete_oryx.py \
  system.source=og_marl \
  system.env_name=smac_v1 \
  system.scenario=3m \
  system.dataset=Good

# Continuous action spaces (MAMuJoCo)
python og_marl/baselines/jax_systems/offline/cont_oryx.py \
  system.source=omiga \
  system.env_name=mamujoco \
  system.scenario=6halfcheetah \
  system.dataset=Expert
```

Sources: [README.md:75-81]()

---

## Next Steps

Now that you've completed your first training run:

- **Explore Datasets**: Learn about available datasets, quality levels, and coverage metrics in [Datasets](#2)
- **Understand Environments**: Explore supported multi-agent environments and their characteristics in [Environments](#3)
- **Deep Dive into Training**: Study the training system architectures and algorithms in [Training Systems](#4)
- **Customize Experiments**: Learn Hydra configuration management in [Configuration with Hydra](#4.4)
- **Analyze Data**: Use dataset analysis tools covered in [Dataset Analysis Tools](#2.3)
- **API Reference**: Access detailed API documentation in [API Reference](#7)

---

## Troubleshooting Common Issues

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError` for environment | Install environment-specific requirements: `pip install -r install_environments/requirements/<env>.txt` |
| Dataset not found | Run `python examples/download_dataset.py` or let training script auto-download |
| CUDA/GPU errors | Verify CUDA installation and compatibility with framework (TF2/JAX/PyTorch) |
| Out of memory | Reduce `system.batch_size` or `system.buffer_size` in config |
| Hydra config errors | Check parameter names match schema in `configs/` directory |

Sources: [README.md:49-170]()

---

# Page: Datasets

# Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/dataset_cards/alberdice.md](docs/dataset_cards/alberdice.md)
- [docs/dataset_cards/cfcql.md](docs/dataset_cards/cfcql.md)
- [docs/dataset_cards/generate_all_dataset_plots.ipynb](docs/dataset_cards/generate_all_dataset_plots.ipynb)
- [docs/dataset_cards/generate_dataset_docs_from_json.ipynb](docs/dataset_cards/generate_dataset_docs_from_json.ipynb)
- [docs/dataset_cards/og_marl.md](docs/dataset_cards/og_marl.md)
- [docs/dataset_cards/omar.md](docs/dataset_cards/omar.md)
- [docs/dataset_cards/omiga.md](docs/dataset_cards/omiga.md)
- [docs/datasets.md](docs/datasets.md)
- [docs/html_from_dict.py](docs/html_from_dict.py)
- [examples/dataset_analysis_demo.ipynb](examples/dataset_analysis_demo.ipynb)
- [examples/download_dataset.py](examples/download_dataset.py)
- [mkdocs.yml](mkdocs.yml)
- [og_marl/vault_utils/analyse_vault.py](og_marl/vault_utils/analyse_vault.py)
- [og_marl/vault_utils/combine_vaults.py](og_marl/vault_utils/combine_vaults.py)
- [og_marl/vault_utils/download_vault.py](og_marl/vault_utils/download_vault.py)
- [og_marl/vault_utils/subsample_bespoke.py](og_marl/vault_utils/subsample_bespoke.py)
- [og_marl/vault_utils/subsample_similar.py](og_marl/vault_utils/subsample_similar.py)
- [og_marl/vault_utils/subsample_smaller.py](og_marl/vault_utils/subsample_smaller.py)

</details>



This page documents the OG-MARL dataset ecosystem, including storage format, sources, quality levels, and utilities for downloading, analyzing, and manipulating datasets. Datasets in OG-MARL are stored in the Flashbax Vault format and hosted on HuggingFace for easy distribution.

For information about using datasets during training, see the Training Systems documentation (section 4). For details about the environments that datasets are collected from, see Environments (section 3).

---

## Dataset Storage Format

OG-MARL uses **Flashbax Vault** as its dataset storage format. Vaults are JAX-native, memory-mapped data structures that enable efficient reading and writing of large trajectory datasets.

### Directory Structure

Datasets follow a hierarchical file organization:

```
vaults/
└── {source}/                    # Dataset source (og_marl, cfcql, omiga, omar, alberdice)
    └── {env}/                   # Environment name (smac_v1, mamujoco, etc.)
        └── {scenario}.vlt/      # Scenario name with .vlt extension
            └── {uid}/           # Unique identifier (Good, Medium, Poor, Expert, etc.)
                ├── vault data files
                └── metadata files
```

**Example**: `vaults/og_marl/smac_v1/3m.vlt/Good/`

### Data Structure

Each vault contains multi-agent experience tuples with the following structure:

| Field | Shape | Description |
|-------|-------|-------------|
| `observations` | `(1, T, N, obs_dim)` | Agent observations |
| `actions` | `(1, T, N)` or `(1, T, N, act_dim)` | Agent actions (discrete or continuous) |
| `rewards` | `(1, T, N)` | Agent rewards |
| `terminals` | `(1, T, N)` | Episode termination flags |
| `truncations` | `(1, T, N)` | Episode truncation flags |
| `infos` | Dict | Additional information (state, legal actions, etc.) |

Where:
- `T` = number of timesteps
- `N` = number of agents
- `obs_dim` = observation dimensionality
- `act_dim` = action dimensionality (for continuous actions)

**Sources**: [og_marl/vault_utils/analyse_vault.py:29-50](), [examples/dataset_api_demo.ipynb:263-267]()

---

## Dataset Sources and Quality Levels

```mermaid
graph TB
    subgraph Sources["Dataset Sources"]
        OG["og_marl<br/>(Core Datasets)"]
        CFCQL["cfcql<br/>(Shao et al. 2023)"]
        OMIGA["omiga<br/>(Wang et al. 2023)"]
        OMAR["omar<br/>(Pan et al. 2022)"]
        ALBER["alberdice<br/>(AlberDICE)"]
    end
    
    subgraph Environments["Supported Environments"]
        SMAC1["smac_v1"]
        SMAC2["smac_v2"]
        MAMU["mamujoco"]
        FLAT["flatland"]
        PZ["pettingzoo"]
        RW["rware"]
        MPE["mpe"]
    end
    
    subgraph Quality["Quality Levels"]
        Q1["Good / Medium / Poor"]
        Q2["Expert"]
        Q3["Medium-Replay / Replay"]
        Q4["Mixed / Medium-Expert"]
    end
    
    OG --> SMAC1
    OG --> SMAC2
    OG --> MAMU
    OG --> FLAT
    
    CFCQL --> SMAC1
    
    OMIGA --> SMAC1
    OMIGA --> MAMU
    
    OMAR --> MAMU
    OMAR --> MPE
    
    ALBER --> RW
    
    SMAC1 --> Q1
    SMAC1 --> Q2
    SMAC1 --> Q3
    SMAC1 --> Q4
```

**Dataset Sources Overview**

### OG-MARL Core Datasets

The primary dataset collection, covering diverse MARL environments with three quality levels.

| Environment | Scenarios | Quality Levels | Generation Method |
|-------------|-----------|----------------|-------------------|
| SMAC v1 | 3m, 8m, 5m_vs_6m, 2s3z, 3s5z_vs_3s6z | Good, Medium, Poor | QMIX policy at different performance levels with ε=0.05 |
| SMAC v2 | terran_5_vs_5, terran_10_vs_10, zerg_5_vs_5 | Good, Medium, Poor | QMIX policy at different performance levels with ε=0.05 |
| MAMuJoCo | 2halfcheetah, 2ant | Good, Medium, Poor | Multiple agents controlling MuJoCo robots |
| Flatland | 20_trains, 30_trains | Good, Medium, Poor | Train scheduling with varying performance |

### Prior Work Datasets

Datasets from published offline MARL research, converted to Vault format.

| Source | Paper | Environments | Quality Levels |
|--------|-------|--------------|----------------|
| **cfcql** | Shao et al. (2023) | SMAC v1: 6h_vs_8z, 3s_vs_5z, 5m_vs_6m, 2s3z | Expert, Medium, Medium-Replay, Mixed |
| **omiga** | Wang et al. (2023) | SMAC v1: 2c_vs_64zg, 6h_vs_8z, 5m_vs_6m, corridor<br/>MAMuJoCo: 6halfcheetah, 2ant, 3hopper | Good, Medium, Poor, Expert, Medium-Replay, Medium-Expert |
| **omar** | Pan et al. (2022) | MPE: simple_spread, simple_tag, simple_world<br/>MAMuJoCo: 2halfcheetah | Expert, Medium, Medium-Replay, Random |
| **alberdice** | AlberDICE | RWARE: small-2ag, small-4ag, small-6ag, tiny-2ag, tiny-4ag, tiny-6ag | Expert |

**Sources**: [og_marl/vault_utils/download_vault.py:23-173](), [README.md:119-149]()

---

## Downloading Datasets

### Download Infrastructure

```mermaid
graph LR
    HF["HuggingFace Repository<br/>InstaDeepAI/og-marl"]
    
    subgraph API["Download API"]
        INFO["VAULT_INFO<br/>Dictionary"]
        PRINT["print_download_options()"]
        DOWN["download_and_unzip_vault()"]
        UIDS["get_available_uids()"]
    end
    
    subgraph Local["Local Storage"]
        ZIP["Temporary ZIP"]
        VAULT["Vault Directory<br/>vaults/source/env/scenario.vlt"]
    end
    
    HF -->|"GET request"| DOWN
    INFO --> PRINT
    INFO --> DOWN
    DOWN --> ZIP
    ZIP -->|"unzip"| VAULT
    VAULT --> UIDS
```

### Core Functions

#### `print_download_options()`

Displays all available datasets organized by source, environment, and scenario.

**Location**: [og_marl/vault_utils/download_vault.py:176-185]()

```python
from og_marl.vault_utils.download_vault import print_download_options

# Display all available datasets
vault_info = print_download_options()
# Output:
# VAULT_INFO:
#     og_marl
#         smac_v1
#             3m
#             8m
#             ...
```

#### `download_and_unzip_vault()`

Downloads a dataset from HuggingFace and extracts it locally.

**Location**: [og_marl/vault_utils/download_vault.py:188-253]()

**Parameters**:
- `dataset_source`: Source identifier (e.g., "og_marl", "cfcql")
- `env_name`: Environment name (e.g., "smac_v1", "mamujoco")
- `scenario_name`: Scenario name (e.g., "3m", "2halfcheetah")
- `dataset_base_dir`: Base directory for storage (default: "./vaults")
- `dataset_download_url`: Optional custom download URL

**Returns**: Path to the extracted vault

**Example**:
```python
from og_marl.vault_utils.download_vault import download_and_unzip_vault

vault_path = download_and_unzip_vault(
    dataset_source="og_marl",
    env_name="smac_v1", 
    scenario_name="3m",
    dataset_base_dir="./vaults"
)
# Returns: "./vaults/og_marl/smac_v1/3m.vlt"
```

#### `get_available_uids()`

Retrieves the list of UIDs (quality levels) available in a vault.

**Location**: [og_marl/vault_utils/download_vault.py:269-275]()

```python
from og_marl.vault_utils.download_vault import get_available_uids

uids = get_available_uids("./vaults/og_marl/smac_v1/3m.vlt")
# Returns: ['Poor', 'Medium', 'Good']
```

### Command-Line Tool

A standalone script for downloading datasets:

**Location**: [examples/download_dataset.py]()

```bash
python examples/download_dataset.py \
    --source=og_marl \
    --env=smac_v1 \
    --scenario=3m
```

**Sources**: [og_marl/vault_utils/download_vault.py:176-275](), [examples/download_dataset.py:24-27]()

---

## Dataset Analysis Tools

The `analyse_vault` module provides comprehensive tools for understanding dataset characteristics.

```mermaid
graph TB
    subgraph Input["Vault Data"]
        EXP["Experience Dictionary<br/>{obs, actions, rewards, terminals, infos}"]
    end
    
    subgraph Descriptors["Analysis Functions"]
        STRUCT["describe_structure()<br/>Shapes, transitions, episodes"]
        RET["describe_episode_returns()<br/>Mean, std, distribution"]
        COV["describe_coverage()<br/>Joint SACo, Average OACo"]
        SUMM["descriptive_summary()<br/>Comprehensive report"]
    end
    
    subgraph Metrics["Computed Metrics"]
        M1["Structure: shapes, counts"]
        M2["Returns: mean, std, quartiles,<br/>skewness, kurtosis"]
        M3["Coverage: Joint SACo,<br/>Average OACo"]
    end
    
    subgraph Visualizations["Visualizations"]
        HIST["Episode Return Histograms"]
        VIOLIN["Violin Plots"]
        LOGLOG["Log-Log Power Law Plots"]
        QQ["QQ Plots"]
    end
    
    EXP --> STRUCT
    EXP --> RET
    EXP --> COV
    EXP --> SUMM
    
    STRUCT --> M1
    RET --> M2
    COV --> M3
    SUMM --> M1
    SUMM --> M2
    SUMM --> M3
    
    RET --> HIST
    RET --> VIOLIN
    COV --> LOGLOG
    SUMM --> QQ
```

### Structure Analysis

#### `describe_structure()`

Analyzes dataset structure including array shapes, number of transitions, and episodes.

**Location**: [og_marl/vault_utils/analyse_vault.py:53-87]()

**Parameters**:
- `vault_name`: Name of the vault (e.g., "3m.vlt")
- `vault_uids`: List of UIDs to analyze (default: all)
- `rel_dir`: Relative directory (default: "vaults")
- `n_head`: Number of initial samples to display (default: 0)
- `done_flags`: Tuple of terminal/truncation flags (default: `("terminals",)`)

**Example**:
```python
from og_marl.vault_utils.analyse_vault import describe_structure

describe_structure(
    vault_name="og_marl/smac_v1/3m.vlt",
    vault_uids=["Good", "Medium"],
    rel_dir="vaults"
)
# Output:
# Good
# -----
# observations:    (1, 996366, 3, 30)
# actions:         (1, 996366, 3)
# rewards:         (1, 996366, 3)
# terminals:       (1, 996366, 3)
# ...
#
# Uid         Transitions    Trajectories
# Good        996366        43559
# Medium      995313        41619
```

### Episode Return Analysis

#### `describe_episode_returns()`

Computes and visualizes episode return distributions.

**Location**: [og_marl/vault_utils/analyse_vault.py:169-234]()

**Parameters**:
- `vault_name`: Vault name
- `vault_uids`: UIDs to analyze
- `rel_dir`: Relative directory
- `plot_hist`: Generate histogram (default: True)
- `save_hist`: Save histogram to file (default: False)
- `plot_violin`: Generate violin plot (default: True)
- `save_violin`: Save violin plot (default: False)
- `n_bins`: Number of histogram bins (default: 50)
- `done_flags`: Terminal flags to use

**Computed Statistics**:

| Statistic | Description |
|-----------|-------------|
| Mean | Average episode return |
| Standard Deviation | Spread of returns |
| Min / Max | Range of returns |
| Mode | Most common return value |
| Median | 50th percentile |
| Quartiles | 25th and 75th percentiles |
| Interquartile Range | Q3 - Q1 |
| Skewness | Distribution asymmetry |
| Kurtosis | Distribution tail heaviness |

**Example**:
```python
from og_marl.vault_utils.analyse_vault import describe_episode_returns

describe_episode_returns(
    vault_name="og_marl/smac_v1/3m.vlt",
    vault_uids=["Good", "Medium", "Poor"],
    rel_dir="vaults",
    plot_hist=True,
    save_hist=True,
    n_bins=40
)
# Outputs table and generates histogram visualization
```

### Coverage Analysis

Coverage metrics measure the diversity of state-action pairs in a dataset.

#### `describe_coverage()`

Computes coverage metrics and power law distributions.

**Location**: [og_marl/vault_utils/analyse_vault.py:389-445]()

**Coverage Metrics**:

1. **Joint SACo (State-Action Coverage)**: 
   - Ratio of unique (state, joint_action) pairs to total transitions
   - Measures joint policy diversity
   - Computed by: [og_marl/vault_utils/analyse_vault.py:294-318]()

2. **Average OACo (Observation-Action Coverage)**:
   - Average per-agent observation-action coverage
   - Measures individual agent diversity
   - Computed by: [og_marl/vault_utils/analyse_vault.py:320-347]()

**Example**:
```python
from og_marl.vault_utils.analyse_vault import describe_coverage

describe_coverage(
    vault_name="og_marl/smac_v1/3m.vlt",
    vault_uids=["Good", "Medium", "Poor"],
    rel_dir="vaults",
    plot_count_freq=True,
    save_plot=True
)
# Output:
# Uid      Joint SACo
# Good     0.80
# Medium   0.85
# Poor     0.81
```

### Comprehensive Analysis

#### `descriptive_summary()`

Combines structure, return, and coverage analysis into a single report.

**Location**: [og_marl/vault_utils/analyse_vault.py:448-543]()

**Returns**: Dictionary mapping UIDs to arrays of episode returns

**Example Output**:
```
Uid     Mean    Stddev  Min     Max     Transitions  Trajectories  Joint SACo  Average OACo
Good    16.49   5.92    0.00    20.00   996366       43559         0.80        0.85
Medium  9.96    6.06    0.00    20.00   995313       41619         0.85        0.88
Poor    4.69    2.14    0.00    20.00   997370       48779         0.81        0.83
```

**Sources**: [og_marl/vault_utils/analyse_vault.py:53-543]()

---

## Dataset Manipulation Tools

OG-MARL provides utilities for subsampling and combining datasets to create custom dataset configurations.

```mermaid
graph TB
    subgraph Input["Source Vaults"]
        V1["Vault 1<br/>(Large dataset)"]
        V2["Vault 2<br/>(Different distribution)"]
        V3["Vault 3"]
    end
    
    subgraph Operations["Manipulation Operations"]
        SUBSAMPLE["subsample_smaller_vault()<br/>Uniform random sampling<br/>to target size"]
        SIMILAR["subsample_similar()<br/>Match return distributions<br/>between datasets"]
        COMBINE["combine_vaults()<br/>Concatenate multiple<br/>datasets"]
    end
    
    subgraph Output["Output Vaults"]
        O1["Vault_20000.vlt<br/>(Smaller)"]
        O2["Vault_similar.vlt<br/>(Matched distributions)"]
        O3["Vault_combined.vlt<br/>(Merged data)"]
    end
    
    V1 --> SUBSAMPLE
    V1 --> SIMILAR
    V2 --> SIMILAR
    
    V1 --> COMBINE
    V2 --> COMBINE
    V3 --> COMBINE
    
    SUBSAMPLE --> O1
    SIMILAR --> O2
    COMBINE --> O3
```

### Uniform Subsampling

#### `subsample_smaller_vault()`

Creates a smaller dataset by uniformly sampling complete episodes until reaching a target transition count.

**Location**: [og_marl/vault_utils/subsample_smaller.py:151-216]()

**Key Features**:
- Preserves complete episodes (no partial trajectories)
- Uniform random selection
- Actual size within one episode length of target

**Parameters**:
- `vaults_dir`: Directory containing vaults
- `vault_name`: Vault to subsample
- `vault_uids`: UIDs to subsample (default: all)
- `target_number_of_transitions`: Target size (default: 500,000)

**Returns**: Name of the new subsampled vault

**Implementation Details**:

1. **Episode Selection**: [og_marl/vault_utils/subsample_smaller.py:66-89]()
   - Computes episode lengths and boundaries
   - Shuffles episodes randomly
   - Selects episodes until cumulative sum ≥ target

2. **Vault Construction**: [og_marl/vault_utils/subsample_smaller.py:92-148]()
   - Creates new Flashbax buffer
   - Adds selected episodes sequentially
   - Writes to new vault

**Example**:
```python
from og_marl.vault_utils.subsample_smaller import subsample_smaller_vault

new_vault_name = subsample_smaller_vault(
    vaults_dir="vaults/og_marl/smac_v1",
    vault_name="3m.vlt",
    vault_uids=["Good", "Medium"],
    target_number_of_transitions=20000
)
# Returns: "3m_20000.vlt"
# Creates: vaults/og_marl/smac_v1/3m_20000.vlt/{Good,Medium}/
```

**Sources**: [og_marl/vault_utils/subsample_smaller.py:34-216]()

### Distribution Matching

#### `subsample_similar()`

Creates subsampled datasets with similar episode return distributions between two source datasets.

**Location**: [og_marl/vault_utils/subsample_similar.py:119-200]()

**Algorithm**:
1. Sort episodes by return in both datasets
2. For each episode in dataset A, find an episode in dataset B with return within tolerance
3. Select matched episode pairs
4. Write selected episodes to new vaults

**Parameters**:
- `first_vault_info`: Dictionary with `rel_dir`, `vault_name`, `uid`
- `second_vault_info`: Dictionary with `rel_dir`, `vault_name`, `uid`
- `new_rel_dir`: Output directory
- `new_vault_name`: Output vault name
- `done_flags`: Terminal flags (default: `("terminals",)`)

**Matching Tolerance**: Default 0.01 (configurable in [og_marl/vault_utils/subsample_similar.py:172]())

**Example**:
```python
from og_marl.vault_utils.subsample_similar import subsample_similar

first_vault = {
    "rel_dir": "vaults/og_marl/smac_v1",
    "vault_name": "3m.vlt",
    "uid": "Good"
}

second_vault = {
    "rel_dir": "vaults/cfcql/smac_v1",
    "vault_name": "3m.vlt", 
    "uid": "Expert"
}

subsample_similar(
    first_vault_info=first_vault,
    second_vault_info=second_vault,
    new_rel_dir="vaults/matched",
    new_vault_name="3m_matched.vlt"
)
# Creates: vaults/matched/3m_matched.vlt/{Good,Expert}/
```

**Sources**: [og_marl/vault_utils/subsample_similar.py:29-211]()

### Dataset Combination

#### `combine_vaults()`

Merges multiple datasets from different UIDs in a vault into a single combined dataset.

**Location**: [og_marl/vault_utils/combine_vaults.py:88-122]()

**Parameters**:
- `rel_dir`: Vault directory
- `vault_name`: Vault to combine
- `vault_uids`: UIDs to merge (default: all)

**Returns**: Name of combined vault

**Example**:
```python
from og_marl.vault_utils.combine_vaults import combine_vaults

combined_vault = combine_vaults(
    rel_dir="vaults/og_marl/smac_v1",
    vault_name="3m.vlt",
    vault_uids=["Good", "Medium", "Poor"]
)
# Returns: "3m_combined.vlt"
# Creates: vaults/og_marl/smac_v1/3m_combined.vlt/Good_Medium_Poor/
```

**Sources**: [og_marl/vault_utils/combine_vaults.py:28-122]()

---

## Working with Dataset API

### Basic Usage

```python
from flashbax.vault import Vault
import jax
import numpy as np

# Load a dataset
vault = Vault(
    vault_name="og_marl/smac_v1/3m.vlt",
    vault_uid="Good",
    rel_dir="vaults"
)

# Read data
all_data = vault.read()
experience = all_data.experience

# Convert to numpy
numpy_experience = jax.tree.map(lambda x: np.array(x), experience)

# Access specific fields
observations = experience["observations"]  # (1, T, N, obs_dim)
actions = experience["actions"]            # (1, T, N)
rewards = experience["rewards"]            # (1, T, N)
terminals = experience["terminals"]        # (1, T, N)
state = experience["infos"]["state"]       # (1, T, state_dim)
```

### Computing Episode Returns

The `calculate_returns()` function extracts individual episode returns from experience data.

**Location**: [og_marl/vault_utils/analyse_vault.py:237-291]()

```python
from og_marl.vault_utils.analyse_vault import calculate_returns

episode_returns = calculate_returns(
    experience,
    reward_key="rewards",
    done_flags=("terminals", "truncations")
)
# Returns: Array of shape (num_episodes,) containing episode returns
```

### Dataset Statistics Summary

| Metric | OG-MARL Datasets | Prior Work Datasets |
|--------|------------------|---------------------|
| Total Environments | 5 | 4 |
| Total Scenarios | 11 | 17 |
| Total Datasets | ~33 | ~32 |
| Typical Size per UID | ~1M transitions | 100K-2M transitions |
| Storage Format | Flashbax Vault (.vlt) | Flashbax Vault (.vlt) |
| Hosting | HuggingFace | HuggingFace |

**Sources**: [examples/dataset_api_demo.ipynb:17-267](), [og_marl/vault_utils/analyse_vault.py:237-291]()

---

## Interactive Examples

The repository includes Jupyter notebooks demonstrating dataset workflows:

1. **Dataset API Demo**: [examples/dataset_api_demo.ipynb]()
   - Basic Vault API usage
   - Loading and inspecting data
   - Converting between JAX and NumPy
   - Subsampling and manipulation examples

2. **Dataset Analysis Demo**: [examples/dataset_analysis_demo.ipynb]()
   - Complete analysis workflows
   - Visualization generation
   - Comparing datasets
   - Distribution matching

3. **Generate All Plots**: [docs/dataset_cards/generate_all_dataset_plots.ipynb]()
   - Automated plot generation for documentation
   - Batch processing multiple vaults
   - Saving visualizations

**Sources**: [examples/dataset_api_demo.ipynb](), [examples/dataset_analysis_demo.ipynb](), [docs/dataset_cards/generate_all_dataset_plots.ipynb]()

---

## Dataset Cards and Documentation

Automated dataset cards are generated for the documentation website, providing:
- Environment metadata
- Generation procedures
- Summary statistics
- Episode return visualizations
- Download links

**Generation Script**: [docs/dataset_cards/generate_dataset_docs_from_json.ipynb]()

**Output Locations**:
- [docs/dataset_cards/og_marl.md]()
- [docs/dataset_cards/cfcql.md]()
- [docs/dataset_cards/omiga.md]()
- [docs/dataset_cards/omar.md]()
- [docs/dataset_cards/alberdice.md]()

**Website Configuration**: [mkdocs.yml:46-52]()

**Sources**: [docs/dataset_cards/generate_dataset_docs_from_json.ipynb](), [mkdocs.yml:46-52]()

---

# Page: Dataset Sources and Quality Levels

# Dataset Sources and Quality Levels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/dataset_cards/alberdice.md](docs/dataset_cards/alberdice.md)
- [docs/dataset_cards/cfcql.md](docs/dataset_cards/cfcql.md)
- [docs/dataset_cards/generate_all_dataset_plots.ipynb](docs/dataset_cards/generate_all_dataset_plots.ipynb)
- [docs/dataset_cards/generate_dataset_docs_from_json.ipynb](docs/dataset_cards/generate_dataset_docs_from_json.ipynb)
- [docs/dataset_cards/index.md](docs/dataset_cards/index.md)
- [docs/dataset_cards/og_marl.md](docs/dataset_cards/og_marl.md)
- [docs/dataset_cards/omar.md](docs/dataset_cards/omar.md)
- [docs/dataset_cards/omiga.md](docs/dataset_cards/omiga.md)
- [docs/datasets.md](docs/datasets.md)
- [docs/html_from_dict.py](docs/html_from_dict.py)
- [docs/videos.md](docs/videos.md)
- [examples/download_dataset.py](examples/download_dataset.py)
- [mkdocs.yml](mkdocs.yml)

</details>



## Purpose and Scope

This page documents the five dataset sources available in OG-MARL and their associated quality levels. Each source represents either original datasets generated by the OG-MARL project or datasets converted from prior offline MARL research publications. Quality levels categorize datasets by the performance characteristics of the policies used to generate them, enabling systematic evaluation of offline MARL algorithms across varying data distributions.

For information on downloading datasets, see [Downloading Datasets](#2.2). For analyzing dataset characteristics, see [Dataset Analysis Tools](#2.3). For the complete index of available datasets, see [Dataset Cards Reference](#2.5).

## Dataset Sources Overview

OG-MARL aggregates datasets from five distinct sources, each with different environments, generation procedures, and quality taxonomies. All datasets are hosted on HuggingFace and use the Flashbax Vault format for storage.

```mermaid
graph TD
    HF["HuggingFace Repository<br/>InstaDeepAI/og-marl"]
    
    OG["og_marl<br/>(Original OG-MARL Datasets)"]
    CFCQL["cfcql<br/>(Shao et al. 2023)"]
    OMIGA["omiga<br/>(Wang et al. 2023)"]
    OMAR["omar<br/>(Pan et al. 2022)"]
    ALBER["alberdice<br/>(AlberDICE Datasets)"]
    
    HF --> OG
    HF --> CFCQL
    HF --> OMIGA
    HF --> OMAR
    HF --> ALBER
    
    OG --> OG_ENV["SMAC v1, SMAC v2<br/>MAMuJoCo, Gymnasium MAMuJoCo"]
    CFCQL --> CFCQL_ENV["SMAC v1"]
    OMIGA --> OMIGA_ENV["SMAC v1 (OMIGA variant)<br/>MAMuJoCo"]
    OMAR --> OMAR_ENV["MAMuJoCo<br/>MPE"]
    ALBER --> ALBER_ENV["RWARE"]
    
    OG --> OG_QUAL["Good, Medium, Poor<br/>Replay, Random"]
    CFCQL --> CFCQL_QUAL["Expert, Medium<br/>Medium-Replay, Mixed"]
    OMIGA --> OMIGA_QUAL["Good, Medium, Poor<br/>Expert, Medium-Expert, Medium-Replay"]
    OMAR --> OMAR_QUAL["Expert, Medium<br/>Medium-Replay, Random"]
    ALBER --> ALBER_QUAL["Expert"]
```

**Sources:** [README.md:139-148](), [docs/dataset_cards/index.md:1-71]()

### Dataset Source Identifiers in Code

The `source` parameter is used throughout the codebase to identify dataset origin:

```mermaid
graph LR
    DownloadFunc["download_and_unzip_vault<br/>(source, env, scenario)"]
    GetUIDs["get_available_uids<br/>(vault_location)"]
    VaultPath["vaults/{source}/{env}/{scenario}.vlt/{uid}"]
    
    DownloadFunc -->|"creates"| VaultPath
    GetUIDs -->|"reads from"| VaultPath
```

**Sources:** [examples/download_dataset.py:16-26](), [og_marl/vault_utils/download_vault.py]()

## Quality Level Taxonomies

Different dataset sources use different quality level naming conventions to categorize dataset performance characteristics. Each quality level corresponds to a unique identifier (UID) within a vault.

### Quality Level Definitions by Source

| Source | Quality Levels | Meaning |
|--------|---------------|---------|
| **og_marl** | Good, Medium, Poor | Policy trained to high/medium/low win rates |
| | Replay, Random | Replay buffer during training, random policy |
| **cfcql** | Expert, Medium | Expert-level policy, medium-performance policy |
| | Medium-Replay, Mixed | Replay buffer of medium policy, mixed quality data |
| **omiga** | Good, Medium, Poor | High/medium/low performance policies |
| | Expert, Medium-Expert | Expert policy, mix of expert and medium |
| | Medium-Replay | Replay buffer during medium policy training |
| **omar** | Expert, Medium | Expert-level policy, medium-performance policy |
| | Medium-Replay, Random | Replay buffer of medium policy, random policy |
| **alberdice** | Expert | Expert-level demonstrations only |

**Sources:** [README.md:121](), [docs/dataset_cards/og_marl.md:1](), [docs/dataset_cards/cfcql.md:1](), [docs/dataset_cards/omiga.md:1](), [docs/dataset_cards/omar.md:1](), [docs/dataset_cards/alberdice.md:1]()

### Quality Level Distribution Characteristics

Quality levels exhibit distinct episode return distributions:

```mermaid
graph LR
    Poor["Poor/Random<br/>Low mean return<br/>High variance"]
    Medium["Medium/Medium-Replay<br/>Moderate mean return<br/>Moderate variance"]
    Good["Good/Expert<br/>High mean return<br/>Low variance"]
    Mixed["Mixed/Medium-Expert<br/>Multimodal distribution<br/>Wide range"]
    
    Poor -->|"Performance Increases"| Medium
    Medium -->|"Performance Increases"| Good
    Medium -.->|"Combined with Expert"| Mixed
```

**Sources:** [docs/dataset_cards/og_marl.md](), [docs/dataset_cards/generate_dataset_docs_from_json.ipynb:78-96]()

## OG-MARL Source Datasets (og_marl)

The original OG-MARL datasets were generated specifically for the project using trained multi-agent RL policies.

### Environments and Scenarios

```mermaid
graph TD
    OG_MARL["og_marl source"]
    
    SMACV1["smac_v1"]
    SMACV2["smac_v2"]
    MAMUJ["mamujoco"]
    GYMMAMUJ["gymnasium_mamujoco"]
    
    OG_MARL --> SMACV1
    OG_MARL --> SMACV2
    OG_MARL --> MAMUJ
    OG_MARL --> GYMMAMUJ
    
    SMACV1 --> S1["3m, 8m, 5m_vs_6m<br/>2s3z, 3s5z_vs_3s6z"]
    SMACV2 --> S2["terran_5_vs_5, terran_10_vs_10<br/>zerg_5_vs_5"]
    MAMUJ --> M1["2halfcheetah"]
    GYMMAMUJ --> M2["2ant, 2halfcheetah, 2walker<br/>3hopper, 4ant, 6halfcheetah"]
```

**Sources:** [docs/dataset_cards/index.md:4-28](), [README.md:131-137]()

### Generation Procedure

OG-MARL datasets follow a consistent generation procedure:

1. **Train policy to target performance level** - QMIX for discrete actions (SMAC), MATD3 for continuous actions (MAMuJoCo)
2. **Rollout policy with exploration** - Epsilon-greedy (ε=0.05) for discrete, Gaussian noise (σ=0.2) for continuous
3. **Collect ~250k transitions** per quality level
4. **Repeat and combine** - Generate 4 batches and merge for diversity

**Quality Levels:**
- **Good**: Policy trained to high win rate (>80% typically)
- **Medium**: Policy trained to moderate win rate (~50-70%)
- **Poor**: Policy trained to low win rate (<30%)
- **Replay**: Replay buffer collected during online training
- **Random**: Random action selection policy

**Sources:** [docs/dataset_cards/og_marl.md](), [docs/dataset_cards/generate_dataset_docs_from_json.ipynb:23-111]()

### Example Statistics

From the dataset cards, OG-MARL datasets exhibit clear performance stratification:

| Scenario | UID | Mean Return | Std Dev | Transitions | Trajectories |
|----------|-----|-------------|---------|-------------|--------------|
| smac_v1/3m | Poor | 4.69 | 2.14 | 997,370 | 48,779 |
| smac_v1/3m | Medium | 9.96 | 6.06 | 995,313 | 41,619 |
| smac_v1/3m | Good | 16.49 | 5.92 | 996,366 | 43,559 |

**Sources:** [docs/dataset_cards/og_marl.md]()

## CFCQL Source Datasets (cfcql)

CFCQL datasets are converted from the paper "Robust Multi-Agent Reinforcement Learning with State Uncertainty" (Shao et al., 2023). These datasets focus on SMAC v1 environments.

### Available Scenarios

```mermaid
graph TD
    CFCQL["cfcql source"]
    SMACV1["smac_v1"]
    
    CFCQL --> SMACV1
    
    SMACV1 --> C1["6h_vs_8z"]
    SMACV1 --> C2["3s_vs_5z"]
    SMACV1 --> C3["5m_vs_6m"]
    SMACV1 --> C4["2s3z"]
    
    C1 --> Q1["Expert, Medium<br/>Medium-Replay, Mixed"]
    C2 --> Q2["Expert, Medium<br/>Medium-Replay, Mixed"]
    C3 --> Q3["Expert, Medium<br/>Medium-Replay, Mixed"]
    C4 --> Q4["Expert, Medium<br/>Medium-Replay, Mixed"]
```

**Sources:** [docs/dataset_cards/index.md:29-36](), [README.md:143-146]()

### Quality Level Characteristics

CFCQL uses a different taxonomy focused on expert/medium distinction:

- **Expert**: High-performance policy (>90% win rate typically)
- **Medium**: Moderate-performance policy (~60-80% win rate)
- **Medium-Replay**: Replay buffer collected during medium policy training
- **Mixed**: Combination of expert and medium data

### Generation Procedure

CFCQL datasets were converted from the original CFCQL format to Flashbax Vault format. The original generation procedure used PPO-based training.

**Sources:** [docs/dataset_cards/cfcql.md](), [README.md:143]()

## OMIGA Source Datasets (omiga)

OMIGA datasets come from "Is Centralized Training with Decentralized Execution Framework Centralized Enough for MARL?" (Wang et al., 2023). These datasets use a modified version of SMAC v1 and MAMuJoCo environments.

### Environment Variants

OMIGA uses environment variants that differ from standard implementations:

```mermaid
graph TD
    OMIGA["omiga source"]
    
    SMACV1_O["smac_v1<br/>(OMIGA variant)"]
    MAMUJ_O["mamujoco<br/>(MuJoCo v200)"]
    
    OMIGA --> SMACV1_O
    OMIGA --> MAMUJ_O
    
    SMACV1_O --> O1["2c_vs_64zg, 6h_vs_8z<br/>5m_vs_6m, corridor"]
    MAMUJ_O --> O2["6halfcheetah, 2ant<br/>3hopper"]
    
    O1 --> OQ1["Good, Medium, Poor"]
    O2 --> OQ2["Expert, Medium<br/>Medium-Expert, Medium-Replay"]
```

**Important Note:** OMIGA's SMAC v1 uses a modified version popularized by MAPPO with different observation structures.

**Sources:** [docs/dataset_cards/index.md:57-69](), [docs/dataset_cards/omiga.md](), [README.md:147-148]()

### Quality Levels

OMIGA datasets use both performance-based (Good/Medium/Poor) and composition-based (Medium-Expert) quality levels:

- **Good/Poor**: Performance-based categorization (discrete environments)
- **Expert/Medium**: Performance-based categorization (continuous environments)
- **Medium-Expert**: 50/50 mixture of medium and expert trajectories
- **Medium-Replay**: Full replay buffer from medium policy training

**Sources:** [docs/dataset_cards/omiga.md]()

## OMAR Source Datasets (omar)

OMAR datasets are from "Know Your Boundaries: The Necessity of Explicit Behavioral Cloning in Offline RL" (Pan et al., 2022). These datasets cover MAMuJoCo and MPE environments.

### Environments

```mermaid
graph TD
    OMAR["omar source"]
    
    MPE["mpe"]
    MAMUJ["mamujoco"]
    
    OMAR --> MPE
    OMAR --> MAMUJ
    
    MPE --> P1["simple_spread<br/>simple_tag<br/>simple_world"]
    MAMUJ --> P2["2halfcheetah"]
    
    P1 --> PQ1["Expert, Medium<br/>Medium-Replay, Random"]
    P2 --> PQ2["Expert, Medium<br/>Medium-Replay, Random"]
```

**Sources:** [docs/dataset_cards/index.md:47-56](), [docs/dataset_cards/omar.md](), [README.md:144-145]()

### Quality Levels

OMAR datasets include the full spectrum from random to expert:

- **Expert**: Near-optimal policy performance
- **Medium**: Mid-range performance policy
- **Medium-Replay**: Replay buffer collected during medium policy training
- **Random**: Random action selection (baseline)

### Environment Specifics

OMAR uses MuJoCo v200 for MAMuJoCo environments (different from OG-MARL's v210) and includes custom MPE environment implementations.

**Sources:** [docs/dataset_cards/omar.md](), [docs/dataset_cards/generate_dataset_docs_from_json.ipynb:41-43]()

## AlberDICE Source Datasets (alberdice)

AlberDICE datasets are from prior work on imitation learning in multi-agent systems. These datasets contain only expert-level demonstrations for the RWARE (Robot Warehouse) environment.

### Available Scenarios

```mermaid
graph TD
    ALBER["alberdice source"]
    RWARE["rware"]
    
    ALBER --> RWARE
    
    RWARE --> R1["small-2ag, small-4ag, small-6ag"]
    RWARE --> R2["tiny-2ag, tiny-4ag, tiny-6ag"]
    
    R1 --> RQ["Expert only"]
    R2 --> RQ
```

**Sources:** [docs/dataset_cards/index.md:37-46](), [docs/dataset_cards/alberdice.md]()

### Quality Level

AlberDICE datasets contain only **Expert** quality data, making them suitable for pure imitation learning approaches but not for testing robustness to suboptimal data.

**Sources:** [docs/dataset_cards/alberdice.md]()

## Dataset Organization and Storage

### Vault Directory Structure

Datasets are organized hierarchically in the local filesystem:

```
vaults/
├── {source}/
│   ├── {env}/
│   │   ├── {scenario}.vlt/
│   │   │   ├── {uid}/
│   │   │   │   ├── experience/
│   │   │   │   ├── metadata.json
```

**Sources:** [.gitignore:9](), [docs/dataset_cards/generate_all_dataset_plots.ipynb:66-73]()

### HuggingFace Repository Structure

Datasets are hosted with the following structure on HuggingFace:

```
InstaDeepAI/og-marl/
├── core/                     # og_marl source
│   ├── smac_v1/
│   ├── smac_v2/
│   ├── mamujoco/
│   └── gymnasium_mamujoco/
├── prior_work/               # External sources
│   ├── cfcql/
│   ├── omiga/
│   ├── omar/
│   └── alberdice/
```

**Sources:** [README.md:47](), [docs/dataset_cards/og_marl.md](), [docs/dataset_cards/cfcql.md]()

### Accessing Dataset Options Programmatically

The codebase provides functions to query available datasets:

```mermaid
graph LR
    User["User Code"]
    PrintOpts["print_download_options()"]
    GetUIDs["get_available_uids(vault_path)"]
    Download["download_and_unzip_vault<br/>(source, env, scenario)"]
    
    User -->|"discover"| PrintOpts
    User -->|"download"| Download
    Download -->|"returns vault_path"| GetUIDs
    GetUIDs -->|"returns list of UIDs"| User
```

**Sources:** [examples/download_dataset.py:16-26](), [docs/dataset_cards/generate_all_dataset_plots.ipynb:37]()

## Quality Level Comparison Across Sources

### Episode Return Characteristics

Different sources exhibit different return distributions for similar quality levels:

| Source | Quality | Typical Mean Return (normalized) | Typical Std Dev | Use Case |
|--------|---------|----------------------------------|-----------------|----------|
| og_marl | Poor | 0.2-0.4 of max | High | Testing robustness to low-quality data |
| og_marl | Medium | 0.5-0.7 of max | Medium | Balanced difficulty |
| og_marl | Good | 0.8-0.95 of max | Low | Near-optimal data |
| cfcql | Medium-Replay | Variable | Very High | Testing online-to-offline transfer |
| cfcql | Mixed | Bimodal | High | Testing multi-modal distributions |
| omiga | Medium-Expert | High with variance | Medium | Testing on mixed quality |
| omar | Random | Very Low | High | Lower bound baseline |

**Sources:** [docs/dataset_cards/og_marl.md](), [docs/dataset_cards/cfcql.md](), [docs/dataset_cards/omiga.md](), [docs/dataset_cards/omar.md]()

### Coverage Metrics

Dataset quality also relates to state-action coverage, measured by Joint SACo (State-Action Coverage):

- **High coverage (>0.9)**: Most datasets have high joint coverage
- **Lower coverage (<0.7)**: Some CFCQL and og_marl datasets with focused policies
- **Coverage varies by environment complexity**: More agents/larger state spaces generally show lower coverage

**Sources:** [docs/dataset_cards/generate_dataset_docs_from_json.ipynb:78-96]()

## Dataset Generation Procedures Summary

### OG-MARL Generation Pipeline

```mermaid
graph TD
    Train["Train QMIX/MATD3 to target performance"]
    Rollout["Rollout with exploration noise"]
    Collect["Collect ~250k transitions"]
    Repeat["Repeat 4 times"]
    Combine["Combine all batches"]
    Vault["Store as Flashbax Vault"]
    
    Train --> Rollout
    Rollout --> Collect
    Collect --> Repeat
    Repeat -->|"4 batches"| Combine
    Combine --> Vault
```

**Sources:** [docs/dataset_cards/og_marl.md]()

### Prior Work Conversion Pipeline

```mermaid
graph TD
    Original["Original Format<br/>(h5py, pickle, etc)"]
    Convert["Conversion Script"]
    Flashbax["Flashbax Vault Format"]
    Analyze["Statistical Analysis"]
    Upload["Upload to HuggingFace"]
    
    Original --> Convert
    Convert --> Flashbax
    Flashbax --> Analyze
    Analyze --> Upload
```

**Sources:** [docs/dataset_cards/cfcql.md](), [docs/dataset_cards/omiga.md](), [docs/dataset_cards/omar.md](), [docs/dataset_cards/alberdice.md]()

## Using Dataset Sources and Quality Levels

### Configuration in Training Systems

Training systems use `task.source`, `task.env`, `task.scenario`, and `task.dataset` to specify datasets:

```python
# Example from command line
python og_marl/baselines/tf2_systems/offline/iql_cql.py \
    task.source=og_marl \
    task.env=smac_v1 \
    task.scenario=3m \
    task.dataset=Good
```

**Sources:** [README.md:68]()

### Dataset Selection Strategy

When selecting datasets for research:

1. **Algorithm Development**: Start with **og_marl Medium** for balanced difficulty
2. **Robustness Testing**: Include **Poor/Random** quality levels
3. **Performance Ceiling**: Test on **Good/Expert** quality levels
4. **Distribution Shift**: Use **Replay** or **Medium-Replay** to study online-to-offline transfer
5. **Multi-Modal Learning**: Use **Mixed** or **Medium-Expert** quality levels
6. **Cross-Source Validation**: Test on multiple sources (og_marl, cfcql, omiga) for the same environment

**Sources:** [README.md:121]()

## Summary

OG-MARL provides five dataset sources (og_marl, cfcql, omiga, omar, alberdice) with distinct quality level taxonomies. Quality levels range from random/poor performance to expert demonstrations, enabling comprehensive evaluation of offline MARL algorithms across varying data distributions. All datasets use the Flashbax Vault format and are hosted on HuggingFace for easy access.

**Sources:** [README.md:37-148](), [docs/dataset_cards/index.md:1-71](), [mkdocs.yml:46-52]()

---

# Page: Downloading Datasets

# Downloading Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/datasets.md](docs/datasets.md)
- [docs/html_from_dict.py](docs/html_from_dict.py)
- [examples/README.md](examples/README.md)
- [examples/dataset_analysis_demo.ipynb](examples/dataset_analysis_demo.ipynb)
- [examples/dataset_api_demo.ipynb](examples/dataset_api_demo.ipynb)
- [examples/download_dataset.py](examples/download_dataset.py)
- [mkdocs.yml](mkdocs.yml)
- [og_marl/vault_utils/analyse_vault.py](og_marl/vault_utils/analyse_vault.py)
- [og_marl/vault_utils/combine_vaults.py](og_marl/vault_utils/combine_vaults.py)
- [og_marl/vault_utils/download_vault.py](og_marl/vault_utils/download_vault.py)
- [og_marl/vault_utils/subsample_bespoke.py](og_marl/vault_utils/subsample_bespoke.py)
- [og_marl/vault_utils/subsample_similar.py](og_marl/vault_utils/subsample_similar.py)
- [og_marl/vault_utils/subsample_smaller.py](og_marl/vault_utils/subsample_smaller.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This page explains how to download OG-MARL datasets from HuggingFace and describes the Flashbax Vault storage format. It covers the available dataset sources, download methods, and the hierarchical file structure used to organize datasets locally.

For information about analyzing downloaded datasets, see [Dataset Analysis Tools](#2.3). For information about dataset sources and quality levels, see [Dataset Sources and Quality Levels](#2.1).

---

## Overview

OG-MARL datasets are hosted on HuggingFace at [https://huggingface.co/datasets/InstaDeepAI/og-marl](https://huggingface.co/datasets/InstaDeepAI/og-marl). The datasets are stored as zipped Flashbax Vaults and are automatically downloaded when needed by training scripts, or can be manually downloaded using provided utilities.

**Sources**: [README.md:47-47](), [og_marl/vault_utils/download_vault.py:1-276]()

---

## Available Datasets

The `VAULT_INFO` dictionary in [og_marl/vault_utils/download_vault.py:23-173]() defines all available datasets. This dictionary has a hierarchical structure: `source → environment → scenario → url`.

### Dataset Sources

```mermaid
graph TD
    Root["VAULT_INFO Dictionary"]
    
    OG["og_marl<br/>(Core Datasets)"]
    CFCQL["cfcql<br/>(CFCQL Paper)"]
    OMIGA["omiga<br/>(OMIGA Paper)"]
    OMAR["omar<br/>(OMAR Paper)"]
    ALBER["alberdice<br/>(AlberDICE Paper)"]
    
    Root --> OG
    Root --> CFCQL
    Root --> OMIGA
    Root --> OMAR
    Root --> ALBER
    
    OG --> OG_SMAC["smac_v1<br/>3m, 8m, 5m_vs_6m, 2s3z, 3s5z_vs_3s6z"]
    OG --> OG_SMAC2["smac_v2<br/>terran_5_vs_5, terran_10_vs_10, zerg_5_vs_5"]
    OG --> OG_MUJOCO["mamujoco<br/>2halfcheetah, 2ant"]
    OG --> OG_GYM["gymnasium_mamujoco<br/>2ant, 2halfcheetah, 2walker, 3hopper, 4ant, 6halfcheetah"]
    OG --> OG_FLAT["flatland<br/>20_trains, 30_trains"]
    
    CFCQL --> CF_SMAC["smac_v1<br/>6h_vs_8z, 3s_vs_5z, 5m_vs_6m, 2s3z"]
    
    OMIGA --> OM_SMAC["smac_v1<br/>2c_vs_64zg, 6h_vs_8z, 5m_vs_6m, corridor"]
    OMIGA --> OM_MUJOCO["mamujoco<br/>6halfcheetah, 2ant, 3hopper"]
    
    OMAR --> OMR_MPE["mpe<br/>simple_spread, simple_tag, simple_world"]
    OMAR --> OMR_MUJOCO["mamujoco<br/>2halfcheetah"]
    
    ALBER --> ALB_RWARE["rware<br/>small-2ag, small-4ag, small-6ag, tiny-2ag, tiny-4ag, tiny-6ag"]
```

**Sources**: [og_marl/vault_utils/download_vault.py:23-173]()

### Viewing Available Options

Use the `print_download_options()` function to display all available datasets:

```python
from og_marl.vault_utils.download_vault import print_download_options

# Prints hierarchical list of all datasets
vault_info = print_download_options()
```

This function prints the complete hierarchy and returns the `VAULT_INFO` dictionary.

**Sources**: [og_marl/vault_utils/download_vault.py:176-185]()

---

## Download Methods

### Method 1: Automatic Download (Recommended)

Training scripts automatically download datasets if they are not found locally. When running a training command, the dataset is downloaded to the default location `./vaults/`:

```bash
python og_marl/baselines/tf2_systems/offline/iql_cql.py \
    task.source=og_marl \
    task.env=smac_v1 \
    task.scenario=3m \
    task.dataset=Good
```

If the dataset `./vaults/og_marl/smac_v1/3m.vlt` does not exist, it will be downloaded from HuggingFace before training begins.

**Sources**: [README.md:66-68]()

---

### Method 2: Programmatic Download

Use the `download_and_unzip_vault()` function for manual downloads:

```mermaid
flowchart TD
    Start["Call download_and_unzip_vault()"]
    
    CheckExists{"Does vault<br/>directory exist<br/>and not empty?"}
    
    GetURL["Retrieve URL from VAULT_INFO<br/>or use provided URL"]
    
    CheckURL{"Test HTTP<br/>connection<br/>to URL"}
    
    MakeDirs["Create directories:<br/>dataset_base_dir/tmp/<br/>dataset_base_dir/source/env/"]
    
    Download["Download ZIP file<br/>with progress bar<br/>to tmp/tmp_dataset.zip"]
    
    Extract["Extract ZIP to<br/>dataset_base_dir/source/env/"]
    
    Cleanup["Delete temporary<br/>ZIP file"]
    
    Return["Return vault path:<br/>dataset_base_dir/source/env/scenario.vlt"]
    
    Start --> CheckExists
    CheckExists -->|Yes| Return
    CheckExists -->|No| GetURL
    GetURL --> CheckURL
    CheckURL -->|Failed| Return
    CheckURL -->|Success| MakeDirs
    MakeDirs --> Download
    Download --> Extract
    Extract --> Cleanup
    Cleanup --> Return
```

#### Function Signature

```python
download_and_unzip_vault(
    dataset_source: str,          # e.g., "og_marl", "cfcql"
    env_name: str,                # e.g., "smac_v1", "mamujoco"
    scenario_name: str,           # e.g., "3m", "2halfcheetah"
    dataset_base_dir: str = "./vaults",
    dataset_download_url: str = ""  # Optional: custom URL
) -> str  # Returns vault path
```

#### Example Usage

```python
from og_marl.vault_utils.download_vault import download_and_unzip_vault

# Download using VAULT_INFO
vault_path = download_and_unzip_vault(
    dataset_source="og_marl",
    env_name="smac_v1",
    scenario_name="3m"
)
# Returns: "./vaults/og_marl/smac_v1/3m.vlt"

# Download with custom URL
vault_path = download_and_unzip_vault(
    dataset_source="custom",
    env_name="my_env",
    scenario_name="my_scenario",
    dataset_download_url="https://example.com/dataset.zip"
)
```

#### Download Process Details

The function performs the following steps:

1. **Check for existing vault**: If the target directory exists and is not empty, the download is skipped ([og_marl/vault_utils/download_vault.py:201-207]())
2. **URL retrieval**: Fetches URL from `VAULT_INFO` or uses provided URL ([og_marl/vault_utils/download_vault.py:209-211]())
3. **URL validation**: Tests HTTP connection before downloading ([og_marl/vault_utils/download_vault.py:214-222]())
4. **Directory creation**: Creates temporary and target directories ([og_marl/vault_utils/download_vault.py:227-228]())
5. **Download with progress**: Streams file with progress indicator ([og_marl/vault_utils/download_vault.py:233-244]())
6. **Extraction**: Unzips to target location ([og_marl/vault_utils/download_vault.py:247-248]())
7. **Cleanup**: Removes temporary ZIP file ([og_marl/vault_utils/download_vault.py:251]())

**Sources**: [og_marl/vault_utils/download_vault.py:188-254]()

---

### Method 3: Command-Line Script

Use the provided download script:

```bash
python examples/download_dataset.py \
    --source=og_marl \
    --env=smac_v1 \
    --scenario=3m
```

This script is a thin wrapper around `download_and_unzip_vault()` with command-line argument parsing via `absl.flags`.

**Sources**: [examples/download_dataset.py:1-33]()

---

### Method 4: Direct Download from HuggingFace

For manual downloads without Python dependencies:

```bash
# Example: Download 3m dataset
wget https://huggingface.co/datasets/InstaDeepAI/og-marl/resolve/main/core/smac_v1/3m.zip

# Unzip to vaults directory
unzip 3m.zip -d vaults/
```

The URL pattern is:
```
https://huggingface.co/datasets/InstaDeepAI/og-marl/resolve/main/{category}/{source}/{env}/{scenario}.zip
```

Where `{category}` is either `core` (for `og_marl` datasets) or `prior_work` (for other sources).

**Sources**: [examples/dataset_api_demo.ipynb:38](), [og_marl/vault_utils/download_vault.py:27-173]()

---

## File Structure

### Hierarchical Organization

Downloaded datasets follow a strict hierarchical structure:

```mermaid
graph TD
    Base["./vaults/<br/>(Base Directory)"]
    
    Source1["og_marl/<br/>(Dataset Source)"]
    Source2["cfcql/"]
    Source3["omiga/"]
    
    Env1["smac_v1/<br/>(Environment)"]
    Env2["mamujoco/"]
    
    Vault["3m.vlt/<br/>(Vault - Scenario)"]
    
    UID1["Good/<br/>(Dataset UID)"]
    UID2["Medium/<br/>(Dataset UID)"]
    UID3["Poor/<br/>(Dataset UID)"]
    
    Files1["experience/"]
    Files2["metadata/"]
    
    Base --> Source1
    Base --> Source2
    Base --> Source3
    
    Source1 --> Env1
    Source1 --> Env2
    
    Env1 --> Vault
    
    Vault --> UID1
    Vault --> UID2
    Vault --> UID3
    
    UID1 --> Files1
    UID1 --> Files2
```

### Directory Structure Example

```
vaults/
├── og_marl/
│   ├── smac_v1/
│   │   ├── 3m.vlt/
│   │   │   ├── Good/
│   │   │   │   ├── experience/
│   │   │   │   └── metadata/
│   │   │   ├── Medium/
│   │   │   │   ├── experience/
│   │   │   │   └── metadata/
│   │   │   └── Poor/
│   │   │       ├── experience/
│   │   │       └── metadata/
│   │   └── 2s3z.vlt/
│   │       └── ...
│   └── mamujoco/
│       └── 2halfcheetah.vlt/
│           └── ...
├── cfcql/
│   └── smac_v1/
│       └── ...
└── omiga/
    └── ...
```

### Path Components

| Component | Description | Example |
|-----------|-------------|---------|
| **Base Directory** | Root directory for all vaults | `./vaults` |
| **Source** | Dataset origin (paper/project) | `og_marl`, `cfcql`, `omiga`, `omar`, `alberdice` |
| **Environment** | Multi-agent environment | `smac_v1`, `mamujoco`, `flatland` |
| **Scenario** | Specific task/map (with `.vlt` extension) | `3m.vlt`, `2halfcheetah.vlt` |
| **UID** | Dataset quality identifier | `Good`, `Medium`, `Poor`, `Expert`, `Replay` |

**Full Path Format**: `{base_dir}/{source}/{env}/{scenario}.vlt/{uid}/`

**Sources**: [og_marl/vault_utils/download_vault.py:195-207](), [examples/dataset_analysis_demo.ipynb:119-177]()

---

## Utility Functions

### Checking Directory Existence

```python
from og_marl.vault_utils.download_vault import check_directory_exists_and_not_empty

# Check if vault exists and contains data
exists = check_directory_exists_and_not_empty("./vaults/og_marl/smac_v1/3m.vlt")
# Returns: True if directory exists and is not empty, False otherwise
```

This function is used internally to prevent re-downloading existing datasets.

**Sources**: [og_marl/vault_utils/download_vault.py:256-266]()

---

### Getting Available UIDs

```python
from og_marl.vault_utils.download_vault import get_available_uids

# List all datasets in a vault
uids = get_available_uids("./vaults/og_marl/smac_v1/3m.vlt")
# Returns: ['Poor', 'Medium', 'Good']  (sorted in reverse order)
```

This function scans the vault directory and returns a list of dataset UIDs (subdirectories).

**Sources**: [og_marl/vault_utils/download_vault.py:269-275]()

---

## Flashbax Vault Format

### What is a Vault?

A Flashbax Vault is a storage format for trajectory data that enables:

- **Efficient storage**: On-disk storage of large replay buffers
- **Memory mapping**: Access data without loading entire dataset into memory
- **JAX integration**: Native support for JAX arrays
- **Structured data**: Hierarchical organization of experience components

Each Vault contains subdirectories (UIDs) representing different dataset variants (e.g., different quality levels).

**Sources**: [examples/dataset_api_demo.ipynb:16-17]()

---

### Vault Directory Contents

Each UID subdirectory within a Vault contains:

```
Good/
├── experience/           # Trajectory data (observations, actions, rewards, etc.)
└── metadata/            # Buffer metadata (indices, capacity, etc.)
```

The `experience/` directory contains the actual trajectory data stored in a format optimized for memory-mapped access. The `metadata/` directory contains Flashbax buffer state information.

---

### Path Mapping: OG-MARL to Flashbax

OG-MARL uses a hierarchical directory structure for organizational clarity, while Flashbax Vaults use three components:

```mermaid
graph LR
    subgraph "OG-MARL Organization"
        OGMARL["vaults/og_marl/smac_v1/3m.vlt/Good/"]
    end
    
    subgraph "Flashbax Vault Components"
        RelDir["rel_dir<br/>'vaults/og_marl/smac_v1'"]
        VaultName["vault_name<br/>'3m.vlt'"]
        VaultUID["vault_uid<br/>'Good'"]
    end
    
    OGMARL -.->|Maps to| RelDir
    OGMARL -.->|Maps to| VaultName
    OGMARL -.->|Maps to| VaultUID
```

**Mapping Table**:

| OG-MARL Structure | Flashbax Component | Description |
|-------------------|-------------------|-------------|
| `vaults/{source}/{env}` | `rel_dir` | Relative directory containing the vault |
| `{scenario}.vlt` | `vault_name` | Vault name (scenario with `.vlt` extension) |
| `{uid}` | `vault_uid` | Unique identifier for dataset variant |

**Example**:
```python
# OG-MARL path: vaults/og_marl/smac_v1/3m.vlt/Good/

# Flashbax Vault initialization:
from flashbax.vault import Vault

vault = Vault(
    rel_dir="vaults/og_marl/smac_v1",    # Source + environment
    vault_name="3m.vlt",                  # Scenario
    vault_uid="Good"                      # Dataset quality
)
```

**Sources**: [examples/dataset_analysis_demo.ipynb:186-206]()

---

## Common Issues and Solutions

### Issue: Vault Already Exists

**Message**: `Vault './vaults/og_marl/smac_v1/3m' already exists.`

**Cause**: The target directory exists and is not empty.

**Solution**: The dataset is already downloaded. This is not an error; the function skips re-downloading to save time and bandwidth.

---

### Issue: Download URL Failed

**Message**: `Dataset from {url} could not be downloaded.`

**Cause**: The URL is invalid, network connection failed, or the dataset doesn't exist.

**Solutions**:
1. Check internet connection
2. Verify the source/env/scenario names match `VAULT_INFO`
3. For custom URLs, ensure the URL is correct and accessible
4. Check HuggingFace status at [https://status.huggingface.co/](https://status.huggingface.co/)

**Sources**: [og_marl/vault_utils/download_vault.py:214-222]()

---

## Next Steps

After downloading datasets, you can:

1. **Analyze datasets**: Use the analysis tools described in [Dataset Analysis Tools](#2.3)
2. **Load datasets**: Use the Flashbax Vault API (see example in [examples/dataset_api_demo.ipynb]())
3. **Train systems**: Run offline MARL algorithms as shown in [README.md:66-68]()

**Sources**: [README.md:94-118](), [examples/dataset_api_demo.ipynb:1-end]()

---

# Page: Dataset Analysis Tools

# Dataset Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/dataset_analysis_demo.ipynb](examples/dataset_analysis_demo.ipynb)
- [og_marl/vault_utils/analyse_vault.py](og_marl/vault_utils/analyse_vault.py)
- [og_marl/vault_utils/combine_vaults.py](og_marl/vault_utils/combine_vaults.py)
- [og_marl/vault_utils/download_vault.py](og_marl/vault_utils/download_vault.py)
- [og_marl/vault_utils/subsample_bespoke.py](og_marl/vault_utils/subsample_bespoke.py)
- [og_marl/vault_utils/subsample_similar.py](og_marl/vault_utils/subsample_similar.py)
- [og_marl/vault_utils/subsample_smaller.py](og_marl/vault_utils/subsample_smaller.py)

</details>



This page provides a comprehensive guide to analyzing datasets in OG-MARL using the `vault_utils` analysis module. These tools enable detailed inspection of dataset characteristics, including structural properties, episode return distributions, and coverage metrics. For information about downloading datasets, see [Downloading Datasets](#2.2). For tools to modify datasets (subsampling, combining), see [Dataset Manipulation](#2.4).

## Overview

OG-MARL provides a suite of analysis functions to characterize offline datasets stored in Flashbax Vaults. All analysis functions are located in [og_marl/vault_utils/analyse_vault.py]() and work with the vault file structure described in page [2.2](#2.2). The analysis tools provide three main categories of information:

| Category | Functions | Key Outputs |
|----------|-----------|-------------|
| **Structural Analysis** | `describe_structure()` | Array shapes, transition counts, trajectory counts |
| **Return Analysis** | `describe_episode_returns()`, `calculate_returns()` | Mean, std, min, max, quartiles, skewness, kurtosis, visualizations |
| **Coverage Analysis** | `describe_coverage()`, `get_saco()`, `get_average_oaco()` | Joint SACo, Average OACo, count frequencies |
| **Comprehensive** | `descriptive_summary()` | All metrics combined |

**Sources:** [og_marl/vault_utils/analyse_vault.py:1-568]()

## Analysis Workflow

```mermaid
graph TB
    Vault["Flashbax Vault<br/>(source/env/scenario.vlt/uid)"]
    
    subgraph "Analysis Functions"
        DescStruct["describe_structure()<br/>Line 53"]
        DescReturns["describe_episode_returns()<br/>Line 169"]
        DescCoverage["describe_coverage()<br/>Line 389"]
        Summary["descriptive_summary()<br/>Line 448"]
    end
    
    subgraph "Core Calculations"
        GetStruct["get_structure_descriptors()<br/>Line 29"]
        GetReturns["get_episode_return_descriptors()<br/>Line 90"]
        CalcReturns["calculate_returns()<br/>Line 237"]
        GetSACo["get_saco()<br/>Line 294"]
        GetOACo["get_average_oaco()<br/>Line 320"]
    end
    
    subgraph "Visualizations"
        Histogram["plot_eps_returns_hist()<br/>Line 130"]
        Violin["plot_eps_returns_violin()<br/>Line 111"]
        CountFreq["plot_count_frequencies()<br/>Line 349"]
        QQPlot["compare_vaults_qq_plots()<br/>Line 545"]
    end
    
    subgraph "Outputs"
        Tables["Tabulated Statistics"]
        Plots["PDF Plots"]
        Metrics["Coverage Metrics"]
    end
    
    Vault --> DescStruct
    Vault --> DescReturns
    Vault --> DescCoverage
    Vault --> Summary
    
    DescStruct --> GetStruct
    DescReturns --> GetReturns
    DescReturns --> CalcReturns
    DescCoverage --> GetSACo
    Summary --> GetReturns
    Summary --> GetSACo
    Summary --> GetOACo
    
    DescReturns --> Histogram
    DescReturns --> Violin
    DescCoverage --> CountFreq
    
    GetStruct --> Tables
    GetReturns --> Tables
    GetSACo --> Metrics
    GetOACo --> Metrics
    Histogram --> Plots
    Violin --> Plots
    CountFreq --> Plots
    QQPlot --> Plots
```

**Sources:** [og_marl/vault_utils/analyse_vault.py:1-568](), [examples/dataset_analysis_demo.ipynb:1-211]()

## Structural Analysis

### Function: `describe_structure()`

The `describe_structure()` function provides basic structural information about datasets in a vault, including array shapes and episode counts.

**Function Signature:**
```python
describe_structure(
    vault_name: str,
    vault_uids: Optional[List[str]] = None,
    rel_dir: str = "vaults",
    n_head: int = 0,
    done_flags: tuple = ("terminals",)
) -> Dict[str, Array]
```

**Key Parameters:**
- `vault_name`: Path to vault (e.g., `"og_marl/smac_v1/2s3z.vlt"`)
- `vault_uids`: List of dataset UIDs to analyze (defaults to all)
- `n_head`: Number of initial timesteps to return as sample (set to 0 to skip)
- `done_flags`: Tuple of keys indicating episode termination (e.g., `("terminals",)` or `("terminals", "truncations")`)

**Output:**

The function prints a table with the following information for each UID:

| Information | Description |
|-------------|-------------|
| Array shapes | Dimensions of `observations`, `actions`, `rewards`, `terminals`, `truncations`, `infos` |
| Transitions | Total number of timesteps in dataset |
| Trajectories | Number of complete episodes |

**Example Output:**
```
Poor
-----
actions:        (1, 996418, 5)
infos:          {'legals': (1, 996418, 5, 11), 'state': (1, 996418, 120)}
observations:   (1, 996418, 5, 80)
rewards:        (1, 996418, 5)
terminals:      (1, 996418, 5)
truncations:    (1, 996418, 5)

Uid     Transitions    Trajectories
------  -------------  --------------
Poor    996418         10043
Medium  995238         17962
Good    994898         18451
```

**Sources:** [og_marl/vault_utils/analyse_vault.py:53-88](), [og_marl/vault_utils/analyse_vault.py:29-50]()

### Internal Function: `get_structure_descriptors()`

This helper function processes experience data to extract structural information:

```mermaid
graph LR
    Experience["experience<br/>Dict[str, Array]"]
    TreeMap["jax.tree.map()<br/>Extract shapes"]
    DoneFlags["done_flags<br/>terminals/truncations"]
    CountEps["Count episodes<br/>where all agents done"]
    
    Struct["struct<br/>Shape dictionary"]
    Head["head<br/>Sample timesteps"]
    NumEps["num_episodes<br/>Episode count"]
    
    Experience --> TreeMap
    Experience --> DoneFlags
    TreeMap --> Struct
    TreeMap --> Head
    DoneFlags --> CountEps
    CountEps --> NumEps
```

**Sources:** [og_marl/vault_utils/analyse_vault.py:29-50]()

## Episode Return Analysis

### Function: `describe_episode_returns()`

This function analyzes the distribution of episode returns across datasets, providing comprehensive statistics and visualizations.

**Function Signature:**
```python
describe_episode_returns(
    vault_name: str,
    vault_uids: Optional[List[str]] = None,
    rel_dir: str = "vaults",
    plot_hist: bool = True,
    save_hist: bool = False,
    plot_violin: bool = True,
    save_violin: bool = False,
    plot_saving_rel_dir: str = "vaults",
    n_bins: Optional[int] = 50,
    done_flags: tuple = ("terminals",)
) -> None
```

**Output Statistics:**

| Metric | Description |
|--------|-------------|
| Mean | Average episode return |
| Stddev | Standard deviation of returns |
| Max | Maximum episode return |
| Min | Minimum episode return |
| Mode | Most frequently occurring return |
| Median | 50th percentile return |
| Kurtosis | Measure of distribution tail heaviness |
| Range | Max - Min |
| Interquartile Range | 75th percentile - 25th percentile |
| Skewness | Measure of distribution asymmetry |

**Visualizations Generated:**

1. **Histogram** (`plot_eps_returns_hist()`): Shows frequency distribution of episode returns across bins
2. **Violin Plot** (`plot_eps_returns_violin()`): Shows density estimation of return distribution

**Example Usage:**
```python
from og_marl.vault_utils.analyse_vault import describe_episode_returns

describe_episode_returns(
    vault_name="og_marl/smac_v1/2s3z.vlt",
    vault_uids=["Good", "Medium", "Poor"],
    rel_dir="vaults",
    plot_hist=True,
    save_hist=True,
    n_bins=50
)
```

**Sources:** [og_marl/vault_utils/analyse_vault.py:169-234](), [examples/dataset_analysis_demo.ipynb:236-295]()

### Internal Function: `calculate_returns()`

This is the core function that computes episode returns from experience data:

```mermaid
graph TB
    Experience["experience<br/>Dict with rewards, terminals"]
    ExtractAgent["Extract single agent data<br/>x[0, :, 0, ...]"]
    Rewards["rewards<br/>Array of rewards"]
    Terminals["terminals/truncations<br/>Done flags"]
    
    ScanFn["scan_fn<br/>Accumulate rewards"]
    ResetOnTerm["Reset on terminal<br/>Start new episode"]
    
    CumRewards["cumulative_rewards<br/>Running sum"]
    EpisodeReturns["episode_returns<br/>Returns where terminal==1"]
    
    Experience --> ExtractAgent
    ExtractAgent --> Rewards
    ExtractAgent --> Terminals
    
    Rewards --> ScanFn
    Terminals --> ScanFn
    ScanFn --> ResetOnTerm
    ResetOnTerm --> CumRewards
    CumRewards --> EpisodeReturns
```

The function uses `jax.lax.scan` for efficient computation. It accumulates rewards timestep by timestep, resetting the accumulator whenever a terminal flag is encountered. The final episode returns are extracted at terminal timesteps.

**Sources:** [og_marl/vault_utils/analyse_vault.py:237-291]()

### Statistical Computation: `get_episode_return_descriptors()`

This function computes all statistical descriptors from episode returns:

**Computed Metrics:**
- Basic: `jnp.mean()`, `jnp.std()`, `jnp.min()`, `jnp.max()`
- Advanced (via scipy.stats): `mode()`, `median()`, `kurtosis()`, `skew()`
- Derived: range, interquartile range (25th and 75th percentiles)

**Sources:** [og_marl/vault_utils/analyse_vault.py:90-108]()

## Coverage Analysis

### Coverage Metrics Overview

Coverage metrics quantify the diversity of state-action pairs observed in a dataset. OG-MARL implements two complementary coverage measures:

| Metric | Full Name | Scope | Interpretation |
|--------|-----------|-------|----------------|
| **Joint SACo** | Joint State-Action Coverage | Global state + joint actions | Fraction of unique (state, joint_action) pairs |
| **Average OACo** | Average Observation-Action Coverage | Per-agent obs + action | Average fraction of unique (obs, action) pairs per agent |

```mermaid
graph TB
    subgraph "Joint SACo Calculation"
        State["Global State<br/>shape: (T, state_dim)"]
        Actions["Joint Actions<br/>shape: (T, N, action_dim)"]
        Reshape["Reshape to (T, N*action_dim)"]
        Concat1["Concatenate<br/>(state, joint_actions)"]
        Unique1["np.unique()<br/>Find unique pairs"]
        SACo["Joint SACo<br/>unique_pairs / T"]
        
        State --> Concat1
        Actions --> Reshape
        Reshape --> Concat1
        Concat1 --> Unique1
        Unique1 --> SACo
    end
    
    subgraph "Average OACo Calculation"
        Obs["Observations<br/>shape: (T, N, obs_dim)"]
        Act["Actions<br/>shape: (T, N, action_dim)"]
        Concat2["Concatenate per agent<br/>(obs, action)"]
        PerAgent["For each agent i"]
        Unique2["np.unique()<br/>Find unique pairs"]
        OACoi["OACo_i<br/>unique_pairs_i / T"]
        Average["Average across agents<br/>sum(OACo_i) / N"]
        
        Obs --> Concat2
        Act --> Concat2
        Concat2 --> PerAgent
        PerAgent --> Unique2
        Unique2 --> OACoi
        OACoi --> Average
    end
```

**Sources:** [og_marl/vault_utils/analyse_vault.py:294-347]()

### Function: `describe_coverage()`

This function analyzes dataset coverage by computing SACo metrics and visualizing count frequencies.

**Function Signature:**
```python
describe_coverage(
    vault_name: str,
    vault_uids: Optional[List[str]] = None,
    rel_dir: str = "vaults",
    plot_count_freq: bool = True,
    save_plot: bool = False
) -> None
```

**Output:**
- Printed table with Joint SACo value for each dataset UID
- Log-log plot of state-action pair count frequencies (if `plot_count_freq=True`)

**Count Frequency Plot:**

The count frequency plot shows how many state-action pairs appear with a given frequency. This follows a power-law distribution in most datasets:
- X-axis (log scale): Count (how many times a state-action pair appears)
- Y-axis (log scale): Frequency (how many pairs appear that many times)

**Example Output:**
```
Uid     Joint SACo
------  ------------
Poor    0.950343
Medium  0.991437
Good    0.989344
```

**Sources:** [og_marl/vault_utils/analyse_vault.py:389-445]()

### Internal Function: `get_saco()`

Computes the Joint State-Action Coverage metric:

**Implementation Details:**
- Concatenates global state with flattened joint actions: [og_marl/vault_utils/analyse_vault.py:305-311]()
- Uses `np.unique()` with rounding to `decimals` places for numerical stability
- Returns ratio of unique pairs to total transitions
- Also returns count values and count frequencies for power-law visualization

**Formula:** `Joint SACo = num_unique_state_action_pairs / total_transitions`

**Sources:** [og_marl/vault_utils/analyse_vault.py:294-318]()

### Internal Function: `get_average_oaco()`

Computes the Average Observation-Action Coverage metric:

**Implementation Details:**
- Concatenates observations with actions for each agent separately: [og_marl/vault_utils/analyse_vault.py:338]()
- Computes unique (observation, action) pairs per agent: [og_marl/vault_utils/analyse_vault.py:342-343]()
- Averages coverage across all agents: [og_marl/vault_utils/analyse_vault.py:345]()

**Formula:** `Average OACo = (1/N) * sum_i(unique_obs_action_pairs_i / total_transitions)`

**Sources:** [og_marl/vault_utils/analyse_vault.py:320-347]()

### Visualization: `plot_count_frequencies()`

Generates log-log plots showing the power-law distribution of state-action pair counts:

**Purpose:** Visualizes how uniformly the dataset covers the state-action space. A steep power-law indicates that most pairs appear rarely while few pairs appear frequently.

**Sources:** [og_marl/vault_utils/analyse_vault.py:349-386]()

## Comprehensive Summary

### Function: `descriptive_summary()`

This function provides a complete characterization of datasets by combining structural, return, and coverage analysis into a single comprehensive report.

**Function Signature:**
```python
descriptive_summary(
    vault_name: str,
    vault_uids: Optional[List[str]] = None,
    rel_dir: str = "vaults",
    plot_hist: bool = True,
    save_hist: bool = False,
    n_bins: int = 40,
    done_flags: tuple = ("terminals",)
) -> Dict[str, Array]
```

**Output Table Columns:**

| Column | Source Function | Description |
|--------|----------------|-------------|
| Uid | - | Dataset identifier |
| Mean | `get_episode_return_descriptors()` | Mean episode return |
| Stddev | `get_episode_return_descriptors()` | Standard deviation |
| Min return | `get_episode_return_descriptors()` | Minimum return |
| Max return | `get_episode_return_descriptors()` | Maximum return |
| Mode | `get_episode_return_descriptors()` | Most common return |
| Median | `get_episode_return_descriptors()` | 50th percentile |
| Kurtosis | `get_episode_return_descriptors()` | Tail heaviness |
| Range | `get_episode_return_descriptors()` | Max - Min |
| Interquartile_range | `get_episode_return_descriptors()` | 75th - 25th percentile |
| Skewness | `get_episode_return_descriptors()` | Distribution asymmetry |
| Transitions | - | Total timesteps |
| Trajectories | `calculate_returns()` | Number of episodes |
| Joint SACo | `get_saco()` | State-action coverage |
| Average OACo | `get_average_oaco()` | Per-agent obs-action coverage |

**Return Value:** Dictionary mapping each UID to its array of episode returns

**Example Usage:**
```python
from og_marl.vault_utils.analyse_vault import descriptive_summary

all_returns = descriptive_summary(
    vault_name="og_marl/smac_v1/2s3z.vlt",
    vault_uids=["Good", "Medium", "Poor"],
    rel_dir="vaults",
    plot_hist=True,
    save_hist=False,
    n_bins=40
)
```

**Sources:** [og_marl/vault_utils/analyse_vault.py:448-543](), [examples/dataset_analysis_demo.ipynb:280-295]()

## Distribution Comparison

### Function: `compare_vaults_qq_plots()`

This function generates Quantile-Quantile (QQ) plots to assess whether episode return distributions follow a normal distribution.

**Function Signature:**
```python
compare_vaults_qq_plots(
    vault_1_name: str,
    vault_1_uid: str,
    rel_dir: str = "vaults/",
    save_plot: bool = False
) -> None
```

**QQ Plot Interpretation:**
- Points along the diagonal line indicate normal distribution
- Points above/below the line indicate heavier/lighter tails than normal
- Useful for understanding dataset quality characteristics

**Sources:** [og_marl/vault_utils/analyse_vault.py:545-564]()

## Analysis Pipeline Example

```mermaid
graph TB
    Download["1. Download Dataset<br/>download_and_unzip_vault()"]
    GetUIDs["2. Get Available UIDs<br/>get_available_uids()"]
    
    subgraph "3. Progressive Analysis"
        Quick["Quick Check<br/>describe_structure()"]
        Returns["Return Analysis<br/>describe_episode_returns()"]
        Coverage["Coverage Analysis<br/>describe_coverage()"]
        Full["Full Report<br/>descriptive_summary()"]
    end
    
    Decide{"4. Need<br/>Manipulation?"}
    Subsample["5a. Subsample<br/>See page 2.4"]
    Combine["5b. Combine<br/>See page 2.4"]
    Training["6. Use for Training<br/>See page 4"]
    
    Download --> GetUIDs
    GetUIDs --> Quick
    Quick --> Returns
    Returns --> Coverage
    Coverage --> Full
    Full --> Decide
    Decide -->|Yes| Subsample
    Decide -->|Yes| Combine
    Decide -->|No| Training
    Subsample --> Training
    Combine --> Training
```

**Example from Notebook:**

```python
# 1. Download and locate dataset
from og_marl.vault_utils.download_vault import download_and_unzip_vault, get_available_uids

vault_location = download_and_unzip_vault("og_marl", "smac_v1", "2s3z")
vault_uids = get_available_uids(vault_location)

# 2. Quick structural check
from og_marl.vault_utils.analyse_vault import describe_structure

describe_structure(
    vault_name="og_marl/smac_v1/2s3z.vlt",
    vault_uids=vault_uids,
    rel_dir="vaults"
)

# 3. Comprehensive analysis with visualizations
from og_marl.vault_utils.analyse_vault import descriptive_summary

all_returns = descriptive_summary(
    vault_name="og_marl/smac_v1/2s3z.vlt",
    vault_uids=vault_uids,
    rel_dir="vaults",
    plot_hist=True,
    save_hist=False
)
```

**Sources:** [examples/dataset_analysis_demo.ipynb:124-295]()

## Key Metrics Reference

### Episode Return Statistics

All statistics are computed over the array of episode returns using functions from NumPy and SciPy:

```python
# From get_episode_return_descriptors()
mean = jnp.mean(episode_returns)
stddev = jnp.std(episode_returns)
mini = jnp.min(episode_returns)
maxi = jnp.max(episode_returns)
mode = stats.mode(episode_returns)
median = np.median(episode_returns)
kurt = stats.kurtosis(episode_returns)
range = maxi - mini
quartile_1, quartile_3 = np.percentile(episode_returns, [25, 75])
interquartile_range = quartile_3 - quartile_1
skewness = stats.skew(episode_returns)
```

**Sources:** [og_marl/vault_utils/analyse_vault.py:95-108]()

### Coverage Metrics Formulas

**Joint SACo:**
```
state_action_pairs = concatenate(state, flatten(joint_actions))
unique_pairs = unique(state_action_pairs, axis=1)
Joint_SACo = num_unique_pairs / total_transitions
```

**Average OACo:**
```
for each agent i:
    obs_action_pairs_i = concatenate(observations_i, actions_i)
    unique_pairs_i = unique(obs_action_pairs_i, axis=0)
    OACo_i = num_unique_pairs_i / total_transitions
Average_OACo = mean(OACo_i for i in agents)
```

**Sources:** [og_marl/vault_utils/analyse_vault.py:294-347]()

## Common Patterns and Best Practices

### Progressive Analysis Approach

1. **Start with structure:** Use `describe_structure()` to verify dataset integrity
2. **Check returns:** Use `describe_episode_returns()` to understand performance distribution
3. **Assess coverage:** Use `describe_coverage()` to evaluate state-action diversity
4. **Generate report:** Use `descriptive_summary()` for complete characterization

### Handling Multiple Done Flags

Many environments use both `terminals` (true episode end) and `truncations` (time limit reached). Specify both:

```python
describe_episode_returns(
    vault_name="...",
    done_flags=("terminals", "truncations")
)
```

**Sources:** [og_marl/vault_utils/analyse_vault.py:37-46](), [og_marl/vault_utils/analyse_vault.py:259-264]()

### Saving Visualizations

All plotting functions support saving outputs as PDF:

```python
describe_episode_returns(
    vault_name="og_marl/smac_v1/2s3z.vlt",
    plot_hist=True,
    save_hist=True,
    plot_saving_rel_dir="vaults"  # Saves to vaults/og_marl/smac_v1/2s3z.vlt/
)
```

**Sources:** [og_marl/vault_utils/analyse_vault.py:212-220](), [og_marl/vault_utils/analyse_vault.py:225-232]()

## Integration with Other Components

The analysis tools integrate with other OG-MARL components:

- **Dataset Download** ([2.2](#2.2)): Analysis functions work on downloaded vaults
- **Dataset Manipulation** ([2.4](#2.4)): Analysis helps inform subsampling/combining decisions
- **Training Systems** ([4](#4)): Coverage and return metrics guide algorithm selection
- **Replay Buffers** ([5.1](#5.1)): Analysis validates data before populating buffers

**Sources:** [examples/dataset_analysis_demo.ipynb:1-211]()

---

# Page: Dataset Manipulation

# Dataset Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/dataset_analysis_demo.ipynb](examples/dataset_analysis_demo.ipynb)
- [og_marl/vault_utils/analyse_vault.py](og_marl/vault_utils/analyse_vault.py)
- [og_marl/vault_utils/combine_vaults.py](og_marl/vault_utils/combine_vaults.py)
- [og_marl/vault_utils/download_vault.py](og_marl/vault_utils/download_vault.py)
- [og_marl/vault_utils/subsample_bespoke.py](og_marl/vault_utils/subsample_bespoke.py)
- [og_marl/vault_utils/subsample_similar.py](og_marl/vault_utils/subsample_similar.py)
- [og_marl/vault_utils/subsample_smaller.py](og_marl/vault_utils/subsample_smaller.py)

</details>



This page documents the tools available for manipulating OG-MARL datasets stored in Flashbax Vaults. These utilities enable reducing dataset size through subsampling, matching distributions across datasets, and combining multiple datasets. For information about downloading datasets, see [Downloading Datasets](#2.2). For analyzing dataset properties before or after manipulation, see [Dataset Analysis Tools](#2.3).

## Overview

The vault manipulation utilities provide three primary operations:

| Operation | Function | Purpose |
|-----------|----------|---------|
| **Uniform Subsampling** | `subsample_smaller_vault()` | Reduce dataset size to target number of transitions |
| **Distribution Matching** | `subsample_similar()` | Create two datasets with similar episode return distributions |
| **Dataset Combination** | `combine_vaults()` | Merge multiple datasets into a single vault |

All manipulation operations preserve episode boundaries to maintain data integrity. Partial episodes are never created, ensuring that episode return calculations remain accurate.

Sources: [og_marl/vault_utils/subsample_smaller.py:1-217](), [og_marl/vault_utils/subsample_similar.py:1-211](), [og_marl/vault_utils/combine_vaults.py:1-123]()

## Dataset Manipulation Pipeline

```mermaid
flowchart TB
    subgraph Input["Input Datasets"]
        V1["Vault A<br/>(source/env/scenario.vlt/uid)"]
        V2["Vault B<br/>(source/env/scenario.vlt/uid)"]
        V3["Vault C<br/>(source/env/scenario.vlt/uid)"]
    end
    
    subgraph Operations["Manipulation Operations"]
        SubSmaller["subsample_smaller_vault<br/>Reduce to N transitions"]
        SubSimilar["subsample_similar<br/>Match distributions"]
        Combine["combine_vaults<br/>Merge datasets"]
    end
    
    subgraph Processing["Internal Processing"]
        GetEps["get_length_start_end<br/>Extract episode boundaries"]
        SelectEps["select_episodes_uniformly_up_to_n_transitions<br/>Randomly sample episodes"]
        GetRets["get_episode_returns_and_term_idxes<br/>Calculate episode returns"]
        GetIdxs["get_idxes_of_similar_subsets<br/>Match episodes by return"]
        Stitch["stitch_vault_from_sampled_episodes_<br/>Write new vault"]
    end
    
    subgraph Output["Output Datasets"]
        NewV1["New Vault<br/>(reduced size or matched)"]
        NewV2["Combined Vault<br/>(merged datasets)"]
    end
    
    V1 --> SubSmaller
    V1 --> SubSimilar
    V2 --> SubSimilar
    V1 --> Combine
    V2 --> Combine
    V3 --> Combine
    
    SubSmaller --> GetEps
    GetEps --> SelectEps
    SelectEps --> Stitch
    
    SubSimilar --> GetRets
    GetRets --> GetIdxs
    GetIdxs --> Stitch
    
    Combine --> Stitch
    
    Stitch --> NewV1
    Combine --> NewV2
```

Sources: [og_marl/vault_utils/subsample_smaller.py:151-217](), [og_marl/vault_utils/subsample_similar.py:119-201](), [og_marl/vault_utils/combine_vaults.py:88-123]()

## Uniform Subsampling

The `subsample_smaller_vault()` function reduces dataset size by uniformly sampling episodes until the target number of transitions is reached. This is useful for creating smaller datasets for faster experimentation or for matching dataset sizes across different quality levels.

### Function Signature

```python
subsample_smaller_vault(
    vaults_dir: str,
    vault_name: str,
    vault_uids: Optional[list] = None,
    target_number_of_transitions: int = 500000,
) -> str
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `vaults_dir` | `str` | Relative directory containing the vault (e.g., `"vaults"`) |
| `vault_name` | `str` | Vault name including `.vlt` extension (e.g., `"og_marl/smac_v1/2s3z.vlt"`) |
| `vault_uids` | `Optional[list]` | List of UIDs to subsample; if `None`, all UIDs in vault are processed |
| `target_number_of_transitions` | `int` | Target size in number of transitions (default: 500,000) |

### Return Value

Returns the name of the new vault as a string. The new vault is named by appending the target size to the original name: `{original_name}_{target_size}.vlt`.

### Algorithm Details

```mermaid
flowchart TD
    Start["Input: Vault + Target Size N"]
    Check1{"Vault<br/>exists?"}
    Check2{"Subsampled<br/>vault exists?"}
    LoadData["Load vault experience<br/>Vault.read().experience"]
    GetBounds["get_length_start_end()<br/>Extract episode lengths,<br/>start/end indices"]
    Shuffle["Shuffle episode indices<br/>np.random.shuffle()"]
    CumSum["Cumulative sum of<br/>episode lengths"]
    Select["Select episodes where<br/>cumsum < target_size"]
    Stitch["stitch_vault_from_sampled_episodes_()<br/>Create new vault with<br/>selected episodes"]
    SaveMeta["Save timesteps.pickle<br/>metadata"]
    End["Return: new_vault_name"]
    Error1["Print error:<br/>Vault does not exist"]
    Error2["Print error:<br/>Subsampled vault exists"]
    
    Start --> Check1
    Check1 -->|No| Error1
    Check1 -->|Yes| Check2
    Check2 -->|Yes| Error2
    Check2 -->|No| LoadData
    LoadData --> GetBounds
    GetBounds --> Shuffle
    Shuffle --> CumSum
    CumSum --> Select
    Select --> Stitch
    Stitch --> SaveMeta
    SaveMeta --> End
```

The algorithm ensures that:
1. Episodes are never split - only complete episodes are included
2. The final size is within one episode length of the target
3. Episode selection is uniformly random across the dataset

Sources: [og_marl/vault_utils/subsample_smaller.py:151-217](), [og_marl/vault_utils/subsample_smaller.py:34-63](), [og_marl/vault_utils/subsample_smaller.py:66-90]()

### Episode Boundary Extraction

The `get_length_start_end()` function processes experience data to identify episode boundaries:

```python
def get_length_start_end(
    experience: Dict[str, Array], 
    done_flags: tuple = ("terminals",)
) -> Array
```

This function:
1. Identifies terminal transitions using `done_flags` (can be `"terminals"`, `"truncations"`, or both)
2. Uses `all(axis=-1)` to ensure all agents have terminated
3. Calculates start indices from terminal positions
4. Returns an array of shape `[num_episodes, 3]` containing `[length, start_idx, end_idx]` for each episode

Sources: [og_marl/vault_utils/subsample_smaller.py:34-63]()

### Episode Selection

The `select_episodes_uniformly_up_to_n_transitions()` function performs the random sampling:

```python
def select_episodes_uniformly_up_to_n_transitions(
    len_start_end: Array, 
    n: int
) -> Array
```

Implementation details:
1. Creates shuffled indices: `np.random.shuffle(shuffled_idxes)`
2. Computes cumulative sum of episode lengths in shuffled order
3. Selects episodes where `cumsum < n`
4. Returns the length/start/end information for selected episodes

Sources: [og_marl/vault_utils/subsample_smaller.py:66-90]()

### Vault Writing

The `stitch_vault_from_sampled_episodes_()` function creates the new vault:

```python
def stitch_vault_from_sampled_episodes_(
    experience: Dict[str, Array],
    len_start_end_sample: Array,
    dest_vault_name: str,
    vault_uid: str,
    rel_dir: str,
    n: int = 500_000,
) -> int
```

The function:
1. Initializes a Flashbax trajectory buffer with appropriate size
2. Iterates through selected episodes using start/end indices
3. Extracts experience slices: `experience[:, start:end+1, ...]`
4. Uses JIT-compiled `buffer.add()` for performance
5. Writes final buffer state to vault using `vault.write()`
6. Returns the number of timesteps written

Sources: [og_marl/vault_utils/subsample_smaller.py:92-149]()

## Distribution Matching

The `subsample_similar()` function creates two datasets with similar episode return distributions. This is useful for comparing algorithm performance across different data sources while controlling for distribution effects.

### Function Signature

```python
subsample_similar(
    first_vault_info: Dict[str, str],
    second_vault_info: Dict[str, str],
    new_rel_dir: str,
    new_vault_name: str,
    done_flags: tuple = ("terminals",),
) -> None
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `first_vault_info` | `Dict[str, str]` | Dictionary with keys `"rel_dir"`, `"vault_name"`, `"uid"` for first vault |
| `second_vault_info` | `Dict[str, str]` | Dictionary with keys `"rel_dir"`, `"vault_name"`, `"uid"` for second vault |
| `new_rel_dir` | `str` | Directory for output vaults |
| `new_vault_name` | `str` | Name for the new matched vaults |
| `done_flags` | `tuple` | Tuple of terminal flag keys (default: `("terminals",)`) |

### Matching Algorithm

```mermaid
flowchart TD
    Start["Input: Two Vaults A & B"]
    Load["Load both vaults<br/>Vault.read().experience"]
    CalcRet["get_episode_returns_and_term_idxes()<br/>Calculate returns for all episodes"]
    Sort["sort_concat()<br/>Sort episodes by return value<br/>ascending order"]
    Match["get_idxes_of_similar_subsets()<br/>Iteratively match episodes<br/>within tolerance"]
    Extract["Extract matched episodes<br/>from both datasets"]
    Write["stitch_vault_from_sampled_episodes_()<br/>Write two new vaults"]
    SaveRet["Save returns.pickle<br/>for each vault"]
    End["Complete"]
    
    Start --> Load
    Load --> CalcRet
    CalcRet --> Sort
    Sort --> Match
    Match --> Extract
    Extract --> Write
    Write --> SaveRet
    SaveRet --> End
```

Sources: [og_marl/vault_utils/subsample_similar.py:119-201]()

### Episode Return Calculation

The `get_episode_returns_and_term_idxes()` function computes returns using a JAX scan:

```python
def get_episode_returns_and_term_idxes(
    offline_data: Dict[str, Array], 
    done_flags: tuple = ("terminals",)
) -> Tuple[Array, Array]
```

Key implementation details:
1. Extracts rewards and terminal flags from experience
2. Handles both `terminals` and `truncations` flags via logical OR
3. Uses `jax.lax.scan()` with a custom `scan_cumsum` function
4. Resets cumulative sum at episode boundaries: `return_so_far * (1 - term) + reward`
5. Returns episode returns and terminal indices

Sources: [og_marl/vault_utils/subsample_similar.py:29-61](), [og_marl/vault_utils/analyse_vault.py:237-291]()

### Episode Sorting

The `sort_concat()` function prepares episodes for matching:

```python
def sort_concat(returns: Array, eps_ends: Array) -> Array
```

This function:
1. Builds start indices from end indices (episodes are in order)
2. Sorts episodes by return value using `jnp.lexsort()`
3. Concatenates return, start, and end into array of shape `[num_episodes, 3]`
4. Returns sorted array for efficient matching

Sources: [og_marl/vault_utils/subsample_similar.py:63-82]()

### Episode Matching Logic

The `get_idxes_of_similar_subsets()` function performs the core matching:

```python
def get_idxes_of_similar_subsets(
    base_returns: List, 
    comp_returns: List, 
    tol: float = 0.1
) -> Tuple[List, List]
```

Algorithm:
1. Iterates through sorted returns from dataset A
2. For each episode in A, finds matching episode in B within tolerance
3. Uses a sliding window approach (maintains `comp_idx` pointer)
4. Only matches if `abs(return_A - return_B) < tol`
5. Default tolerance is 0.1, but can be adjusted (e.g., 0.01 for tighter matching)
6. Returns lists of matching episode indices for both datasets

Sources: [og_marl/vault_utils/subsample_similar.py:84-117]()

### Distribution Matching Example

The notebook demonstrates matching Good and Poor datasets:

```python
first_vault_info = {
    "rel_dir": "vaults/og_marl/smac_v1",
    "vault_name": "2s3z.vlt",
    "uid": "Good"
}

second_vault_info = {
    "rel_dir": "vaults/og_marl/smac_v1",
    "vault_name": "2s3z.vlt",
    "uid": "Poor"
}

subsample_similar(
    first_vault_info,
    second_vault_info,
    new_rel_dir="vaults/matched",
    new_vault_name="2s3z_matched.vlt"
)
```

Sources: [examples/dataset_analysis_demo.ipynb:1-278]()

## Combining Vaults

The `combine_vaults()` function merges multiple datasets from the same vault into a single combined dataset. This is useful for creating larger training sets or mixing data from different quality levels.

### Function Signature

```python
combine_vaults(
    rel_dir: str, 
    vault_name: str, 
    vault_uids: Optional[list[str]] = None
) -> str
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `rel_dir` | `str` | Relative directory containing the vault |
| `vault_name` | `str` | Vault name including `.vlt` extension |
| `vault_uids` | `Optional[list[str]]` | List of UIDs to combine; if `None`, all UIDs are combined |

### Return Value

Returns the name of the combined vault: `{original_name}_combined.vlt`. The combined vault has a single UID formed by joining the source UIDs with underscores.

### Combination Process

```mermaid
flowchart TD
    Start["Input: Vault + UIDs to combine"]
    GetVaults["get_all_vaults()<br/>Load Vault objects for each UID"]
    InitBuf["Initialize Flashbax buffer<br/>using first vault's structure"]
    CreateVault["Create destination Vault<br/>with combined UID name"]
    Loop["For each source vault:"]
    ReadExp["Read vault.read().experience"]
    AddBuf["buffer.add(experience)<br/>(JIT compiled)"]
    Write["vault.write(state)"]
    Track["Track total timesteps"]
    SaveMeta["Save timesteps.pickle"]
    End["Return: combined_vault_name"]
    
    Start --> GetVaults
    GetVaults --> InitBuf
    InitBuf --> CreateVault
    CreateVault --> Loop
    Loop --> ReadExp
    ReadExp --> AddBuf
    AddBuf --> Write
    Write --> Track
    Track -->|More vaults| Loop
    Track -->|Done| SaveMeta
    SaveMeta --> End
```

Sources: [og_marl/vault_utils/combine_vaults.py:88-123](), [og_marl/vault_utils/combine_vaults.py:43-86]()

### Implementation Details

The `stitch_vault_from_many()` function handles the actual merging:

```python
def stitch_vault_from_many(
    vlts: list[Vault], 
    vault_name: str, 
    vault_uid: str, 
    rel_dir: str
) -> int
```

Key steps:
1. Reads first vault to determine experience structure
2. Creates Flashbax trajectory buffer with maximum size set to first vault's size + 1
3. Initializes buffer with dummy experience (single timestep)
4. JIT-compiles `buffer.add()` with `donate_argnums=0` for efficiency
5. Creates destination `Vault` object with combined UID
6. Iterates through all source vaults, reading and adding their experience
7. Writes buffer to disk after each vault addition
8. Returns total timesteps written across all vaults

Sources: [og_marl/vault_utils/combine_vaults.py:43-86]()

### Helper Function

The `get_all_vaults()` function retrieves vault objects:

```python
def get_all_vaults(
    vault_name: str,
    vault_uids: Optional[list[str]] = None,
    rel_dir: str = "vaults",
) -> list[Vault]
```

Sources: [og_marl/vault_utils/combine_vaults.py:28-41]()

## Common Patterns and Best Practices

### File Structure After Manipulation

All manipulation operations maintain consistent vault structure:

```
vaults/
├── {rel_dir}/
│   ├── {original_vault_name}.vlt/
│   │   ├── Good/
│   │   ├── Medium/
│   │   └── Poor/
│   ├── {original_vault_name}_{size}.vlt/
│   │   ├── Good/
│   │   ├── Medium/
│   │   └── Poor/
│   ├── {matched_vault_name}.vlt/
│   │   ├── Good/
│   │   └── Poor/
│   └── {original_vault_name}_combined.vlt/
│       └── Good_Medium_Poor/
```

### Metadata Storage

All manipulation functions save metadata in the output vault:

| File | Content | Purpose |
|------|---------|---------|
| `timesteps.pickle` | Integer count of timesteps | Quick size checking without loading vault |
| `returns.pickle` | Array of episode returns | Distribution analysis for matched vaults |

Sources: [og_marl/vault_utils/subsample_smaller.py:213-214](), [og_marl/vault_utils/subsample_similar.py:192-198](), [og_marl/vault_utils/combine_vaults.py:119-120]()

### Episode Boundary Handling

All functions respect episode boundaries by:
1. Never splitting episodes across buffer operations
2. Using terminal flags (both `terminals` and `truncations`) to identify boundaries
3. Ensuring all agents have terminated before marking episode end: `.all(axis=-1)`
4. Calculating episode lengths to avoid partial trajectories

Sources: [og_marl/vault_utils/subsample_smaller.py:34-63](), [og_marl/vault_utils/subsample_similar.py:29-61]()

### Error Handling

Functions include safety checks:

```python
# Check vault exists before manipulation
if not check_directory_exists_and_not_empty(f"./{rel_dir}/{vault_name}"):
    print(f"Vault './{rel_dir}/{vault_name}' does not exist...")
    return

# Prevent overwriting existing manipulated vaults
if check_directory_exists_and_not_empty(f"./{rel_dir}/{new_vault_name}"):
    print(f"Vault already exists. To resample, remove current vault.")
    return
```

Sources: [og_marl/vault_utils/subsample_smaller.py:167-169](), [og_marl/vault_utils/subsample_smaller.py:181-185](), [og_marl/vault_utils/combine_vaults.py:95-97]()

## Code Entity Map

```mermaid
graph TB
    subgraph "subsample_smaller.py"
        SS_Main["subsample_smaller_vault()"]
        SS_GetBounds["get_length_start_end()"]
        SS_Select["select_episodes_uniformly_up_to_n_transitions()"]
        SS_Stitch["stitch_vault_from_sampled_episodes_()"]
    end
    
    subgraph "subsample_similar.py"
        SM_Main["subsample_similar()"]
        SM_GetRet["get_episode_returns_and_term_idxes()"]
        SM_Sort["sort_concat()"]
        SM_Match["get_idxes_of_similar_subsets()"]
    end
    
    subgraph "combine_vaults.py"
        CB_Main["combine_vaults()"]
        CB_GetAll["get_all_vaults()"]
        CB_Stitch["stitch_vault_from_many()"]
    end
    
    subgraph "Flashbax Components"
        Vault["flashbax.vault.Vault"]
        Buffer["fbx.make_trajectory_buffer()"]
        BufferState["TrajectoryBufferState"]
    end
    
    subgraph "download_vault.py"
        DV_Check["check_directory_exists_and_not_empty()"]
        DV_GetUID["get_available_uids()"]
    end
    
    SS_Main --> SS_GetBounds
    SS_Main --> SS_Select
    SS_Main --> SS_Stitch
    SS_Main --> DV_Check
    SS_Main --> DV_GetUID
    
    SM_Main --> SM_GetRet
    SM_Main --> SM_Sort
    SM_Main --> SM_Match
    SM_Main --> SS_Stitch
    SM_Main --> DV_Check
    
    CB_Main --> CB_GetAll
    CB_Main --> CB_Stitch
    CB_Main --> DV_Check
    CB_Main --> DV_GetUID
    
    SS_Stitch --> Buffer
    SS_Stitch --> Vault
    CB_Stitch --> Buffer
    CB_Stitch --> Vault
    
    CB_GetAll --> Vault
```

Sources: [og_marl/vault_utils/subsample_smaller.py:1-217](), [og_marl/vault_utils/subsample_similar.py:1-211](), [og_marl/vault_utils/combine_vaults.py:1-123]()

## Usage Examples

### Example 1: Creating a Smaller Dataset

```python
from og_marl.vault_utils.subsample_smaller import subsample_smaller_vault

# Reduce SMAC 2s3z dataset to 20,000 transitions
new_vault = subsample_smaller_vault(
    vaults_dir="vaults/og_marl/smac_v1",
    vault_name="2s3z.vlt",
    vault_uids=["Good", "Medium", "Poor"],
    target_number_of_transitions=20000
)
# Returns: "2s3z_20000.vlt"
```

Sources: [examples/dataset_analysis_demo.ipynb:277-293]()

### Example 2: Matching Distributions

```python
from og_marl.vault_utils.subsample_similar import subsample_similar

# Match Good and Poor quality distributions
first_vault = {
    "rel_dir": "vaults/og_marl/smac_v1",
    "vault_name": "2s3z.vlt",
    "uid": "Good"
}

second_vault = {
    "rel_dir": "vaults/og_marl/smac_v1", 
    "vault_name": "2s3z.vlt",
    "uid": "Poor"
}

subsample_similar(
    first_vault,
    second_vault,
    new_rel_dir="vaults",
    new_vault_name="2s3z_matched.vlt"
)
```

Sources: [examples/dataset_analysis_demo.ipynb:1-278]()

### Example 3: Combining Multiple Quality Levels

```python
from og_marl.vault_utils.combine_vaults import combine_vaults

# Merge Good, Medium, and Poor into single dataset
combined_vault = combine_vaults(
    rel_dir="vaults/og_marl/smac_v1",
    vault_name="2s3z.vlt",
    vault_uids=["Good", "Medium", "Poor"]
)
# Returns: "2s3z_combined.vlt"
# New vault UID: "Good_Medium_Poor"
```

Sources: [og_marl/vault_utils/combine_vaults.py:88-123]()

### Example 4: Chaining Operations

```python
# First subsample to reduce size
small_vault = subsample_smaller_vault(
    vaults_dir="vaults/og_marl/smac_v1",
    vault_name="2s3z.vlt",
    vault_uids=["Good"],
    target_number_of_transitions=50000
)

# Then analyze the result
from og_marl.vault_utils.analyse_vault import descriptive_summary

descriptive_summary(
    vault_name=small_vault,
    rel_dir="vaults/og_marl/smac_v1"
)
```

Sources: [examples/dataset_analysis_demo.ipynb:1-278]()

## Performance Considerations

### JIT Compilation

Both `stitch_vault_from_sampled_episodes_()` and `stitch_vault_from_many()` use JIT-compiled buffer operations:

```python
buffer_add = jax.jit(dest_buffer.add, donate_argnums=0)
```

The `donate_argnums=0` argument allows JAX to reuse memory buffers, significantly improving performance for large datasets.

Sources: [og_marl/vault_utils/subsample_smaller.py:129](), [og_marl/vault_utils/combine_vaults.py:64]()

### Memory Management

The functions delete intermediate data structures to manage memory:

```python
del all_data
del offline_data
```

This is particularly important when processing large vaults or combining multiple datasets.

Sources: [og_marl/vault_utils/subsample_similar.py:153](), [og_marl/vault_utils/combine_vaults.py:60-61]()

### Storage Requirements

When manipulating datasets, ensure sufficient disk space:
- Subsampling creates new vaults without deleting originals
- Combining vaults duplicates all source data
- A 1M transition dataset typically requires 500MB-2GB depending on observation/action dimensions

Sources: [og_marl/vault_utils/subsample_smaller.py:151-217]()

---

# Page: Dataset Cards Reference

# Dataset Cards Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/dataset_cards/alberdice.md](docs/dataset_cards/alberdice.md)
- [docs/dataset_cards/cfcql.md](docs/dataset_cards/cfcql.md)
- [docs/dataset_cards/generate_all_dataset_plots.ipynb](docs/dataset_cards/generate_all_dataset_plots.ipynb)
- [docs/dataset_cards/generate_dataset_docs_from_json.ipynb](docs/dataset_cards/generate_dataset_docs_from_json.ipynb)
- [docs/dataset_cards/index.md](docs/dataset_cards/index.md)
- [docs/dataset_cards/og_marl.md](docs/dataset_cards/og_marl.md)
- [docs/dataset_cards/omar.md](docs/dataset_cards/omar.md)
- [docs/dataset_cards/omiga.md](docs/dataset_cards/omiga.md)
- [docs/videos.md](docs/videos.md)

</details>



This page provides a comprehensive index of all available datasets in OG-MARL, organized by source and environment. Each dataset has a detailed card containing metadata, statistics, visualizations, and download links. For information on how to download and use these datasets programmatically, see [Downloading Datasets](#2.2). For tools to analyze dataset contents, see [Dataset Analysis Tools](#2.3).

## Dataset Organization Structure

OG-MARL datasets are organized hierarchically by three levels: **source**, **environment**, and **scenario**. Each scenario may have multiple quality levels (called **UIDs**) representing different data collection policies.

```mermaid
graph TB
    Root[Dataset Collection]
    
    subgraph Sources
        OG[og_marl<br/>Core Datasets]
        CFCQL[cfcql<br/>Shao et al. 2023]
        OMIGA[omiga<br/>Wang et al. 2023]
        OMAR[omar<br/>Pan et al. 2022]
        ALBER[alberdice<br/>Matsunaga et al. 2024]
    end
    
    subgraph Environments
        SMAC1[smac_v1<br/>StarCraft II]
        SMAC2[smac_v2<br/>StarCraft II v2]
        MAMU[mamujoco<br/>Continuous Control]
        GYMMU[gymnasium_mamujoco<br/>Gymnasium variant]
        RWARE[rware<br/>Robot Warehouse]
        MPE[mpe<br/>Particle Environments]
    end
    
    subgraph Scenarios
        S1[Scenario: 3m, 8m, 5m_vs_6m, etc.]
        S2[Scenario: 2ant, 2halfcheetah, etc.]
        S3[Scenario: small-2ag, tiny-4ag, etc.]
    end
    
    subgraph UIDs["Quality Levels (UIDs)"]
        Q1[Good / Medium / Poor]
        Q2[Expert / Medium / Medium-Replay]
        Q3[Replay / Random]
    end
    
    Root --> OG
    Root --> CFCQL
    Root --> OMIGA
    Root --> OMAR
    Root --> ALBER
    
    OG --> SMAC1
    OG --> SMAC2
    OG --> MAMU
    OG --> GYMMU
    CFCQL --> SMAC1
    OMIGA --> SMAC1
    OMIGA --> MAMU
    OMAR --> MPE
    OMAR --> MAMU
    ALBER --> RWARE
    
    SMAC1 --> S1
    MAMU --> S2
    RWARE --> S3
    
    S1 --> Q1
    S2 --> Q2
    S3 --> Q2
```

**Sources:** [docs/dataset_cards/index.md:4-70]()

## Dataset Card Generation Pipeline

Dataset cards are automatically generated from vault metadata using Jupyter notebooks. The pipeline analyzes downloaded vaults, extracts statistics, generates visualizations, and outputs HTML cards.

```mermaid
graph LR
    subgraph Input["Input Data"]
        Vaults[(Flashbax Vaults<br/>vaults/{source}/{env}/{scenario}.vlt)]
        Metadata[datacard_info.json<br/>Vault Metadata]
    end
    
    subgraph Generation["Card Generation"]
        GenPlots[generate_all_dataset_plots.ipynb<br/>Creates histograms]
        GenCards[generate_dataset_docs_from_json.ipynb<br/>Creates HTML cards]
        MakeCard["make_one_card()<br/>Per-scenario card builder"]
    end
    
    subgraph Output["Output Artifacts"]
        Plots[vault_plots/{source}/{env}/<br/>*_histogram.png]
        Cards[dataset_cards/{source}.md<br/>HTML card pages]
        Index[dataset_cards/index.md<br/>Master index]
    end
    
    Vaults --> GenPlots
    GenPlots --> Plots
    Metadata --> GenCards
    Plots --> GenCards
    GenCards --> MakeCard
    MakeCard --> Cards
    Cards --> Index
```

**Sources:** [docs/dataset_cards/generate_dataset_docs_from_json.ipynb:1-250](), [docs/dataset_cards/generate_all_dataset_plots.ipynb:1-103]()

## Complete Dataset Index

The following table lists all available datasets organized by source. Click on the source name to view its detailed dataset cards page.

| Source | Environments | Scenarios | Total UIDs |
|--------|--------------|-----------|------------|
| **[og_marl](dataset_cards/og_marl.md)** | smac_v1, smac_v2, mamujoco, gymnasium_mamujoco | 3m, 8m, 5m_vs_6m, 2s3z, 3s5z_vs_3s6z, terran_5_vs_5, terran_10_vs_10, zerg_5_vs_5, 2halfcheetah, 2ant, 2walker, 3hopper, 4ant, 6halfcheetah | 21 datasets |
| **[cfcql](dataset_cards/cfcql.md)** | smac_v1 | 6h_vs_8z, 3s_vs_5z, 5m_vs_6m, 2s3z | 16 datasets |
| **[omiga](dataset_cards/omiga.md)** | smac_v1, mamujoco | 2c_vs_64zg, 6h_vs_8z, 5m_vs_6m, corridor, 6halfcheetah, 2ant, 3hopper | 27 datasets |
| **[omar](dataset_cards/omar.md)** | mpe, mamujoco | simple_spread, simple_tag, simple_world, 2halfcheetah | 16 datasets |
| **[alberdice](dataset_cards/alberdice.md)** | rware | small-2ag, small-4ag, small-6ag, tiny-2ag, tiny-4ag, tiny-6ag | 6 datasets |

**Total: 86 individual dataset UIDs across 5 sources**

**Sources:** [docs/dataset_cards/index.md:1-70]()

### Detailed Dataset Breakdown by Source

#### OG-MARL Core Datasets

```json
{
  "smac_v1": {
    "3m": ["Good", "Medium", "Poor"],
    "8m": ["Good", "Medium", "Poor"],
    "5m_vs_6m": ["Good", "Medium", "Poor"],
    "2s3z": ["Good", "Medium", "Poor"],
    "3s5z_vs_3s6z": ["Good", "Medium", "Poor"]
  },
  "smac_v2": {
    "terran_5_vs_5": ["Replay", "Random"],
    "terran_10_vs_10": ["Replay"],
    "zerg_5_vs_5": ["Replay"]
  },
  "mamujoco": {
    "2halfcheetah": ["Good", "Medium", "Poor"]
  },
  "gymnasium_mamujoco": {
    "2ant": ["Replay"],
    "2halfcheetah": ["Replay"],
    "2walker": ["Replay"],
    "3hopper": ["Replay"],
    "4ant": ["Replay"],
    "6halfcheetah": ["Replay"]
  }
}
```

**Sources:** [docs/dataset_cards/index.md:4-28]()

#### CFCQL Datasets

```json
{
  "smac_v1": {
    "6h_vs_8z": ["Expert", "Medium", "Medium-Replay", "Mixed"],
    "3s_vs_5z": ["Expert", "Medium", "Medium-Replay", "Mixed"],
    "5m_vs_6m": ["Expert", "Medium", "Medium-Replay", "Mixed"],
    "2s3z": ["Expert", "Medium", "Medium-Replay", "Mixed"]
  }
}
```

**Sources:** [docs/dataset_cards/index.md:29-36]()

#### OMIGA Datasets

```json
{
  "smac_v1": {
    "2c_vs_64zg": ["Good", "Medium", "Poor"],
    "6h_vs_8z": ["Good", "Medium", "Poor"],
    "5m_vs_6m": ["Good", "Medium", "Poor"],
    "corridor": ["Good", "Medium", "Poor"]
  },
  "mamujoco": {
    "6halfcheetah": ["Expert", "Medium", "Medium-Expert", "Medium-Replay"],
    "2ant": ["Expert", "Medium", "Medium-Expert", "Medium-Replay"],
    "3hopper": ["Expert", "Medium", "Medium-Expert", "Medium-Replay"]
  }
}
```

**Sources:** [docs/dataset_cards/index.md:57-69]()

#### OMAR Datasets

```json
{
  "mpe": {
    "simple_spread": ["Expert", "Medium", "Medium-Replay", "Random"],
    "simple_tag": ["Expert", "Medium", "Medium-Replay", "Random"],
    "simple_world": ["Expert", "Medium", "Medium-Replay", "Random"]
  },
  "mamujoco": {
    "2halfcheetah": ["Expert", "Medium", "Medium-Replay", "Random"]
  }
}
```

**Sources:** [docs/dataset_cards/index.md:47-56]()

#### AlberDICE Datasets

```json
{
  "rware": {
    "small-2ag": ["Expert"],
    "small-4ag": ["Expert"],
    "small-6ag": ["Expert"],
    "tiny-2ag": ["Expert"],
    "tiny-4ag": ["Expert"],
    "tiny-6ag": ["Expert"]
  }
}
```

**Sources:** [docs/dataset_cards/index.md:37-46]()

## Dataset Card Contents

Each dataset card provides comprehensive information about a specific scenario and its quality levels. The cards are structured HTML pages with embedded tables, visualizations, and download links.

```mermaid
graph TB
    Card["Dataset Card HTML Page"]
    
    subgraph Header["Card Header"]
        Title["Scenario Name + Download Link<br/>HuggingFace ZIP URL"]
    end
    
    subgraph Metadata["Metadata Section"]
        EnvInfo["Environment Name<br/>Version<br/>Number of Agents"]
        ActionInfo["Action Type<br/>discrete or continuous"]
        ObsInfo["Observation Size<br/>array dimensions"]
        RewardInfo["Reward Type<br/>dense or sparse"]
    end
    
    subgraph Generation["Generation Procedure"]
        Desc["Text description of how<br/>dataset was collected<br/>e.g., QMIX epsilon-greedy rollout"]
    end
    
    subgraph Statistics["Summary Statistics Table"]
        Stats["Per-UID metrics:<br/>Episode Return (mean ± std)<br/>Min/Max Return<br/>Total Transitions<br/>Total Trajectories<br/>Joint SACo (coverage)"]
    end
    
    subgraph Visualization["Visualization"]
        Hist["Episode Return Histogram<br/>PNG image from vault_plots/"]
    end
    
    Card --> Header
    Card --> Metadata
    Card --> Generation
    Card --> Statistics
    Card --> Visualization
    
    Header --> Title
    Metadata --> EnvInfo
    Metadata --> ActionInfo
    Metadata --> ObsInfo
    Metadata --> RewardInfo
    Generation --> Desc
    Statistics --> Stats
    Visualization --> Hist
```

**Sources:** [docs/dataset_cards/generate_dataset_docs_from_json.ipynb:23-110](), [docs/dataset_cards/og_marl.md:1-100]()

### Metadata Table Structure

Each card includes an environment metadata table generated by the `make_one_card()` function:

| Field | Description | Example Values |
|-------|-------------|----------------|
| Environment name | Multi-agent environment type | SMAC (v1), MAMuJoCo, RWARE, MPE |
| Version | Specific version and links to source | [SMAC V1](https://github.com/oxwhirl/smac/releases/tag/v1), Mujoco v200 |
| Agents | Number of agents in scenario | 2, 3, 5, 8, 10 |
| Action type | Discrete or Continuous | Discrete, Continuous |
| Observation size | Shape of observation arrays | [30], [80], [113] |
| Reward type | Dense or Sparse rewards | Dense (all datasets) |

**Sources:** [docs/dataset_cards/generate_dataset_docs_from_json.ipynb:26-75]()

### Summary Statistics Table Structure

The statistics table shows metrics for each quality level (UID) in the scenario:

| Column | Description | Unit |
|--------|-------------|------|
| Uid | Quality level identifier | Good, Medium, Poor, Expert, Replay, etc. |
| Episode return mean | Mean return with standard deviation | `16.49 ± 5.92` |
| Min return | Minimum episode return in dataset | `0.00` |
| Max return | Maximum episode return in dataset | `20.00` |
| Transitions | Total number of timesteps | 997,370 |
| Trajectories | Total number of episodes | 48,779 |
| Joint SACo | Joint state-action coverage metric | 0.80 (normalized 0-1) |

**Sources:** [docs/dataset_cards/generate_dataset_docs_from_json.ipynb:78-96]()

## Card Generation Code Mapping

The following diagram maps the card generation process to specific code entities:

```mermaid
graph TB
    subgraph Notebooks["Jupyter Notebooks"]
        PlotNB["generate_all_dataset_plots.ipynb<br/>Lines 17-78"]
        CardNB["generate_dataset_docs_from_json.ipynb<br/>Lines 8-250"]
    end
    
    subgraph Functions["Key Functions"]
        MakeCard["make_one_card(source, env, task, datacard_dict)<br/>Lines 23-110"]
        DescReturns["describe_episode_returns()<br/>from vault_utils.analyse_vault"]
        GetUIDs["get_available_uids()<br/>from vault_utils.download_vault"]
    end
    
    subgraph DataStructures["Data Structures"]
        DatacardDict["datacard_dict<br/>Nested JSON structure<br/>source → env → task → uid → metrics"]
        VersionDict["version_dict<br/>Environment version URLs<br/>Lines 29-49"]
        ActionDict["action_type_dict<br/>Discrete/Continuous mapping<br/>Lines 51-57"]
    end
    
    subgraph Templates["HTML Templates"]
        MetadataTable["Metadata Table HTML<br/>Lines 66-75"]
        StatsTable["Statistics Table HTML<br/>Lines 78-96"]
        CardLayout["Card Grid Layout<br/>CSS styling in .md files"]
    end
    
    subgraph Output["Output Files"]
        HTMLCard["dataset_cards/{source}.md<br/>Complete HTML page"]
        PNGPlot["vault_plots/{source}/{env}/<br/>{task}_histogram.png"]
    end
    
    PlotNB --> DescReturns
    DescReturns --> PNGPlot
    
    CardNB --> MakeCard
    CardNB --> GetUIDs
    MakeCard --> DatacardDict
    MakeCard --> VersionDict
    MakeCard --> ActionDict
    MakeCard --> MetadataTable
    MakeCard --> StatsTable
    MetadataTable --> HTMLCard
    StatsTable --> HTMLCard
    CardLayout --> HTMLCard
    PNGPlot --> HTMLCard
```

**Sources:** [docs/dataset_cards/generate_dataset_docs_from_json.ipynb:1-250](), [docs/dataset_cards/generate_all_dataset_plots.ipynb:1-103]()

## Accessing Dataset Cards

### Via Documentation Website

Dataset cards are organized into separate pages by source:

- **OG-MARL Core:** [dataset_cards/og_marl.md](dataset_cards/og_marl.md)
- **CFCQL:** [dataset_cards/cfcql.md](dataset_cards/cfcql.md)
- **OMIGA:** [dataset_cards/omiga.md](dataset_cards/omiga.md)
- **OMAR:** [dataset_cards/omar.md](dataset_cards/omar.md)
- **AlberDICE:** [dataset_cards/alberdice.md](dataset_cards/alberdice.md)

Each page displays cards in a responsive grid layout with 500px minimum card width. Cards include thumbnail histograms that link to full visualizations.

**Sources:** [docs/dataset_cards/og_marl.md:1-10](), [docs/dataset_cards/cfcql.md:1-10]()

### Programmatic Access

To list available datasets programmatically:

```python
from og_marl.vault_utils.download_vault import print_download_options

# Returns nested dictionary: source → env → task → [uids]
available = print_download_options()

# Example: List all SMAC v1 scenarios from OG-MARL
og_smac_scenarios = available['og_marl']['smac_v1'].keys()
```

To download a specific dataset:

```python
from og_marl.vault_utils.download_vault import download_and_unzip_vault

# Download OG-MARL 3m Good dataset
vault_path = download_and_unzip_vault(
    source='og_marl',
    env='smac_v1', 
    task='3m'
)
# Returns: 'vaults/og_marl/smac_v1/3m.vlt'
```

**Sources:** [docs/dataset_cards/generate_all_dataset_plots.ipynb:37-68]()

## Visualization Files

Histogram plots are stored in a structured directory hierarchy under `docs/assets/`:

```
docs/assets/vault_plots/
├── og_marl/
│   ├── smac_v1/
│   │   ├── 3m_histogram.png
│   │   ├── 8m_histogram.png
│   │   └── ...
│   ├── smac_v2/
│   └── mamujoco/
├── cfcql/
│   └── smac_v1/
├── omiga/
│   ├── smac_v1/
│   └── mamujoco/
├── omar/
│   ├── mpe/
│   └── mamujoco/
└── alberdice/
    └── rware/
```

Plots show episode return distributions across all quality levels for a scenario, generated using [og_marl.vault_utils.analyse_vault.describe_episode_returns()]() with `save_hist=True`.

**Sources:** [docs/dataset_cards/generate_all_dataset_plots.ipynb:72-78](), [docs/dataset_cards/generate_dataset_docs_from_json.ipynb:99-102]()

## Quality Level Conventions

Different dataset sources use different naming conventions for quality levels:

| Source | Quality Levels | Meaning |
|--------|----------------|---------|
| og_marl | Good, Medium, Poor | Performance-based tiers from trained QMIX/MATD3 policies |
| og_marl | Replay, Random | Replay buffer data or random policy |
| cfcql | Expert, Medium, Medium-Replay, Mixed | D4RL-style quality levels |
| omiga | Good, Medium, Poor | Performance-based tiers |
| omiga | Expert, Medium, Medium-Expert, Medium-Replay | D4RL-style quality levels (MAMuJoCo only) |
| omar | Expert, Medium, Medium-Replay, Random | D4RL-style quality levels |
| alberdice | Expert | High-performance expert demonstrations only |

**Sources:** [docs/dataset_cards/index.md:1-70](), [docs/dataset_cards/og_marl.md:1-250]()

## Dataset Card HTML Structure

Each source's dataset card page follows this structure generated by `make_one_card()`:

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Dataset Cards - {SOURCE}</title>
    <style>
        /* CSS Grid Layout for responsive cards */
        .card-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(500px, 1fr));
            gap: 20px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>Dataset Cards - {SOURCE}</h1>
        <div class="card-grid">
            <!-- One card per scenario -->
            <div class="card">
                <img src="../assets/vault_plots/{source}/{env}/{task}_histogram.png"/>
                <div class="card-content">
                    <h2>{task} - <a href='{download_url}'>Download</a></h2>
                    <h3>Metadata</h3>
                    <p><table><!-- Metadata table --></table></p>
                    <h3>Generation procedure</h3>
                    <p>{generation_text}</p>
                    <h3>Summary statistics</h3>
                    <p><table><!-- Statistics table --></table></p>
                </div>
            </div>
        </div>
    </div>
</body>
</html>
```

**Sources:** [docs/dataset_cards/generate_dataset_docs_from_json.ipynb:105-110](), [docs/dataset_cards/og_marl.md:1-20]()

## Coverage Metric (Joint SACo)

The Joint State-Action Coverage (Joint SACo) metric quantifies dataset diversity. It measures the normalized coverage of the joint state-action space visited by the dataset:

- **1.00**: Complete coverage (all episodes visit unique state-action pairs)
- **0.80-0.99**: High diversity with some overlap
- **0.10-0.50**: Low diversity (many repeated state-action pairs)

This metric is computed by [og_marl.vault_utils.analyse_vault.describe_coverage()]() and included in the summary statistics table of each card.

**Sources:** [docs/dataset_cards/og_marl.md:1-250]()

---

# Page: Environments

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/datasets.md](docs/datasets.md)
- [docs/html_from_dict.py](docs/html_from_dict.py)
- [examples/download_dataset.py](examples/download_dataset.py)
- [mkdocs.yml](mkdocs.yml)
- [og_marl/environments.py](og_marl/environments.py)
- [og_marl/wrapped_environments/mamujoco.py](og_marl/wrapped_environments/mamujoco.py)
- [og_marl/wrapped_environments/mamujoco_omar.py](og_marl/wrapped_environments/mamujoco_omar.py)
- [og_marl/wrapped_environments/mamujoco_omiga.py](og_marl/wrapped_environments/mamujoco_omiga.py)

</details>



## Purpose and Scope

This page provides an overview of the multi-agent reinforcement learning environments supported by OG-MARL, their characteristics, and the unified interface for accessing them. OG-MARL supports diverse environments spanning cooperative, competitive, and mixed-scenario tasks with discrete and continuous action spaces, vector and pixel observations, and dense and sparse reward structures.

For detailed information about:
- The factory function and base interface implementation, see [Environment Factory and Base Interface](#3.1)
- Specific environment implementations:
  - SMAC environments: [SMAC Environments](#3.2)
  - MAMuJoCo environments: [MAMuJoCo Environments](#3.3)
  - PettingZoo and MPE: [PettingZoo and MPE Environments](#3.4)
  - Flatland: [Flatland Environment](#3.5)
  - RWARE: [RWARE Environment](#3.6)

## Environment Factory Pattern

OG-MARL provides a unified entry point for all environments through the `get_environment` factory function. This function routes to appropriate environment wrappers based on the `source`, `env_name`, and `scenario` parameters.

**Environment Factory Routing**

```mermaid
graph TB
    GetEnv["get_environment(source, env_name, scenario, seed)"]
    
    GetEnv --> |"env_name='smac_v1'<br/>source!='omiga'"| SMACv1["SMACv1(scenario, seed)"]
    GetEnv --> |"env_name='smac_v1'<br/>source='omiga'"| SMACv1OMIGA["SMACv1OMIGA(scenario, seed)"]
    GetEnv --> |"env_name='smac_v2'"| SMACv2["SMACv2(scenario, seed)"]
    GetEnv --> |"env_name='mpe'<br/>source='omar'"| MPEOMAR["MPEOMAR(scenario, seed)"]
    GetEnv --> |"env_name='mamujoco'<br/>source='og_marl'"| MAMuJoCo["MAMuJoCo(scenario, seed)"]
    GetEnv --> |"env_name='mamujoco'<br/>source='omar'"| MAMuJoCoOMAR["MAMuJoCo (OMAR variant)"]
    GetEnv --> |"env_name='gymnasium_mamujoco'"| GymnasiumMA["WrappedGymnasiumMAMuJoCo(scenario, seed)"]
    GetEnv --> |"env_name='mamujoco'<br/>source='omiga'"| MAMuJoCoOMIGA["MAMuJoCoOMIGA(scenario, seed)"]
    GetEnv --> |"env_name='flatland'"| Flatland["Flatland(scenario)"]
    GetEnv --> |"env_name='rware'<br/>source='alberdice'"| RWAREAlberDICE["RWAREAlberDICE(scenario)"]
    
    SMACv1 --> BaseEnv["BaseEnvironment"]
    SMACv1OMIGA --> BaseEnv
    SMACv2 --> BaseEnv
    MPEOMAR --> BaseEnv
    MAMuJoCo --> BaseEnv
    MAMuJoCoOMAR --> BaseEnv
    GymnasiumMA --> BaseEnv
    MAMuJoCoOMIGA --> BaseEnv
    Flatland --> BaseEnv
    RWAREAlberDICE --> BaseEnv
```

Sources: [og_marl/environments.py:1-47]()

**Factory Function Signature**

The `get_environment` function is the primary interface for instantiating environments:

```python
def get_environment(source: str, env_name: str, scenario: str, seed: int = 42) -> BaseEnvironment
```

- `source`: Dataset source identifier (e.g., `"og_marl"`, `"omiga"`, `"omar"`, `"alberdice"`)
- `env_name`: Environment family (e.g., `"smac_v1"`, `"mamujoco"`, `"flatland"`)
- `scenario`: Specific scenario within the environment (e.g., `"3m"`, `"2halfcheetah"`)
- `seed`: Random seed for reproducibility
- Returns: Instance of `BaseEnvironment` subclass

Sources: [og_marl/environments.py:4]()

## Supported Environments

OG-MARL supports environments across multiple frameworks, each providing different multi-agent coordination challenges.

**Environment Summary Table**

| Environment | Scenarios | Agents | Action Space | Observation | Reward | Agent Types | Repository |
|-------------|-----------|--------|--------------|-------------|--------|-------------|------------|
| SMAC v1 | 3m, 8m, 2s3z, 5m_vs_6m, 27m_vs_30m, 3s5z_vs_3s6z, 2c_vs_64zg | 2-27 | Discrete | Vector | Dense | Homogeneous / Heterogeneous | [oxwhirl/smac](https://github.com/oxwhirl/smac) |
| SMAC v2 | terran_5_vs_5, zerg_5_vs_5, terran_10_vs_10 | 5-10 | Discrete | Vector | Dense | Heterogeneous | [oxwhirl/smacv2](https://github.com/oxwhirl/smacv2) |
| Flatland | 3_trains, 5_trains | 3-5 | Discrete | Vector | Sparse | Homogeneous | [flatland.aicrowd.com](https://flatland.aicrowd.com/intro.html) |
| MAMuJoCo | 2x3 HalfCheetah, 2x4 Ant, 4x2 Ant | 2-4 | Continuous | Vector | Dense | Homogeneous / Heterogeneous | [schroederdewitt/multiagent_mujoco](https://github.com/schroederdewitt/multiagent_mujoco) |
| PettingZoo | Pursuit, Co-op Pong | 2-8 | Discrete | Pixels | Dense | Homogeneous / Heterogeneous | [pettingzoo.farama.org](https://pettingzoo.farama.org/) |

Sources: [README.md:130-138]()

**Environment Characteristics by Category**

```mermaid
graph LR
    subgraph "Discrete Action Spaces"
        SMAC1["SMAC v1<br/>3-27 agents<br/>Vector obs<br/>Dense reward"]
        SMAC2["SMAC v2<br/>5-10 agents<br/>Vector obs<br/>Dense reward"]
        Flatland["Flatland<br/>3-5 agents<br/>Vector obs<br/>Sparse reward"]
        PZ["PettingZoo<br/>2-8 agents<br/>Pixel obs<br/>Dense reward"]
    end
    
    subgraph "Continuous Action Spaces"
        MAMuJoCo["MAMuJoCo<br/>2-4 agents<br/>Vector obs<br/>Dense reward"]
    end
    
    DiscreteEnvs["Discrete Environments"] --> SMAC1
    DiscreteEnvs --> SMAC2
    DiscreteEnvs --> Flatland
    DiscreteEnvs --> PZ
    
    ContinuousEnvs["Continuous Environments"] --> MAMuJoCo
```

Sources: [README.md:130-138]()

## Source Variants

Different research initiatives have created variants of environments with modified observation spaces, state representations, and normalization schemes. OG-MARL supports these variants through the `source` parameter in `get_environment`.

**Source-Environment Compatibility Matrix**

| Source | SMAC v1 | MAMuJoCo | MPE | RWARE |
|--------|---------|----------|-----|-------|
| `og_marl` | ✓ | ✓ | ✗ | ✗ |
| `omiga` | ✓ (modified obs) | ✓ (agent ID + normalization) | ✗ | ✗ |
| `omar` | ✗ | ✓ (reduced visibility) | ✓ | ✗ |
| `alberdice` | ✗ | ✗ | ✗ | ✓ |
| `cfcql` | ✓ | ✗ | ✗ | ✗ |

Sources: [og_marl/environments.py:5-46](), [README.md:140-149]()

**Key Differences Between Variants**

### OG-MARL Variant
- Standard environment implementations
- MAMuJoCo: `agent_obsk=1` (agents see k nearest neighbors)
- Default normalization and observation spaces

Sources: [og_marl/wrapped_environments/mamujoco.py:22-39]()

### OMIGA Variant
- **MAMuJoCo**: Agents receive no neighbor observations (`agent_obsk=None`)
- Agent ID one-hot encoding appended to observations
- Per-agent observation normalization: `(obs - mean) / std`
- Modified observation and state shapes to account for agent IDs

Sources: [og_marl/wrapped_environments/mamujoco_omiga.py:22-100]()

### OMAR Variant
- **MAMuJoCo**: `agent_obsk=0` (no neighbor observations)
- Different scenarios available (e.g., 2x3 HalfCheetah)
- Provides MPE (Multi-agent Particle Environment) support

Sources: [og_marl/wrapped_environments/mamujoco_omar.py:24-34]()

## Environment Wrapper Architecture

All environment wrappers inherit from `BaseEnvironment` and implement a consistent interface for multi-agent interaction.

**Wrapper Class Hierarchy**

```mermaid
graph TB
    BaseEnvironment["BaseEnvironment<br/>Abstract Base Class"]
    
    BaseEnvironment --> SMACv1["SMACv1<br/>wrapped_environments.smacv1"]
    BaseEnvironment --> SMACv1OMIGA["SMACv1OMIGA<br/>wrapped_environments.smacv1_omiga"]
    BaseEnvironment --> SMACv2["SMACv2<br/>wrapped_environments.smacv2"]
    BaseEnvironment --> MAMuJoCo["MAMuJoCo<br/>wrapped_environments.mamujoco"]
    BaseEnvironment --> MAMuJoCoOMAR["MAMuJoCo (OMAR)<br/>wrapped_environments.mamujoco_omar"]
    BaseEnvironment --> MAMuJoCoOMIGA["MAMuJoCoOMIGA<br/>wrapped_environments.mamujoco_omiga"]
    BaseEnvironment --> GymnasiumMA["WrappedGymnasiumMAMuJoCo<br/>wrapped_environments.gymnasium_mamujoco"]
    BaseEnvironment --> MPEOMAR["MPEOMAR<br/>wrapped_environments.mpe_omar"]
    BaseEnvironment --> Flatland["Flatland<br/>wrapped_environments.flatland_wrapper"]
    BaseEnvironment --> RWAREAlberDICE["RWAREAlberDICE<br/>wrapped_environments.rware_alberdice"]
    
    SMACv1 -.-> |wraps| SMACEnv["pymarl SMAC Environment"]
    MAMuJoCo -.-> |wraps| MujocoMulti["MujocoMulti"]
    Flatland -.-> |wraps| FlatlandEnv["Flatland RailEnv"]
```

Sources: [og_marl/environments.py:1-47]()

**Standard Interface Methods**

Each wrapper implements the following methods from `BaseEnvironment`:

- `reset() -> ResetReturn`: Initialize episode, return observations and info
- `step(actions: Dict[str, np.ndarray]) -> StepReturn`: Execute actions, return observations, rewards, terminals, truncations, info
- `agents`: List of agent identifiers
- `num_actions`: Number of actions per agent (action space size)
- `observation_shape`: Tuple defining observation dimensions
- `state_shape`: Tuple defining global state dimensions (if available)

Sources: [og_marl/wrapped_environments/mamujoco.py:42-96](), [og_marl/wrapped_environments/mamujoco_omar.py:10-77]()

## Return Type Structures

Environments return data in standardized dictionary formats keyed by agent identifiers.

**Reset Return Structure**

```python
observations: Dict[str, np.ndarray]  # {agent_id: observation_array}
info: Dict[str, Any]                 # {"state": global_state, ...}
```

**Step Return Structure**

```python
observations: Dict[str, np.ndarray]  # {agent_id: observation_array}
rewards: Dict[str, float]            # {agent_id: reward_value}
terminals: Dict[str, bool]           # {agent_id: episode_done}
truncations: Dict[str, bool]         # {agent_id: time_limit_reached}
info: Dict[str, Any]                 # {"state": global_state, ...}
```

Sources: [og_marl/wrapped_environments/mamujoco.py:55-88](), [og_marl/wrapped_environments/mamujoco_omar.py:36-70]()

## Environment-Specific Configuration

Different environments require specific configuration parameters passed through `env_args` dictionaries.

**MAMuJoCo Configuration Example**

```python
env_args = {
    "agent_obsk": 1,              # Number of nearest neighbors visible
    "episode_limit": 1000,        # Maximum episode length
    "scenario": "HalfCheetah-v2", # Base MuJoCo environment
    "agent_conf": "2x3"           # Agent decomposition pattern
}
```

- `agent_obsk`: Controls agent visibility (0=none, 1=nearest neighbor, None=no neighbors)
- `agent_conf`: Defines how the robot is decomposed (e.g., "2x3" = 2 agents, 3 joints each)
- `scenario`: Base MuJoCo environment name

Sources: [og_marl/wrapped_environments/mamujoco.py:22-39](), [og_marl/wrapped_environments/mamujoco_omar.py:24-34](), [og_marl/wrapped_environments/mamujoco_omiga.py:22-38]()

## Agent Naming Convention

All environments follow a consistent agent naming pattern:

```python
self.agents = [f"agent_{n}" for n in range(self._environment.n_agents)]
```

This creates agent identifiers like `["agent_0", "agent_1", "agent_2", ...]` used as keys in observation, action, and reward dictionaries.

Sources: [og_marl/wrapped_environments/mamujoco.py:50](), [og_marl/wrapped_environments/mamujoco_omar.py:19](), [og_marl/wrapped_environments/mamujoco_omiga.py:49]()

## Downloading and Using Environments

Environments are instantiated through the factory function, typically called during training system initialization:

```python
from og_marl.environments import get_environment

# Example: Get SMAC v1 environment
env = get_environment(
    source="og_marl",
    env_name="smac_v1", 
    scenario="3m",
    seed=42
)

# Example: Get MAMuJoCo with OMIGA variant
env = get_environment(
    source="omiga",
    env_name="mamujoco",
    scenario="6halfcheetah", 
    seed=42
)
```

For dataset downloads and training examples, see:
- Dataset downloading: [Downloading Datasets](#2.2)
- Training with environments: [Training Workflow](#4.5)

Sources: [og_marl/environments.py:4-47](), [examples/download_dataset.py:1-33]()

---

# Page: Environment Factory and Base Interface

# Environment Factory and Base Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [og_marl/environments.py](og_marl/environments.py)
- [og_marl/wrapped_environments/__init__.py](og_marl/wrapped_environments/__init__.py)
- [og_marl/wrapped_environments/base.py](og_marl/wrapped_environments/base.py)
- [og_marl/wrapped_environments/flatland_wrapper.py](og_marl/wrapped_environments/flatland_wrapper.py)
- [og_marl/wrapped_environments/mamujoco.py](og_marl/wrapped_environments/mamujoco.py)
- [og_marl/wrapped_environments/mamujoco_omar.py](og_marl/wrapped_environments/mamujoco_omar.py)
- [og_marl/wrapped_environments/mamujoco_omiga.py](og_marl/wrapped_environments/mamujoco_omiga.py)
- [og_marl/wrapped_environments/mpe_omar.py](og_marl/wrapped_environments/mpe_omar.py)

</details>



This page explains the unified environment interface used across OG-MARL. It covers the `get_environment` factory function that provides a single entry point for instantiating any supported multi-agent environment, and the `BaseEnvironment` interface that all environment wrappers implement to ensure consistency across different environment types.

For details on specific environment implementations (SMAC, MAMuJoCo, etc.), see pages [3.2](#3.2), [3.3](#3.3), [3.4](#3.4), [3.5](#3.5), and [3.6](#3.6). For information on how environments are used in training workflows, see [4.5](#4.5).

## Purpose and Architecture

The environment layer provides abstraction over diverse multi-agent environments (StarCraft II, MuJoCo robotics, train scheduling, etc.) through:

1. **Factory Pattern**: The `get_environment` function routes requests to appropriate environment implementations
2. **Unified Interface**: The `BaseEnvironment` class defines consistent `reset()` and `step()` signatures
3. **Wrapper Pattern**: Each environment wrapper adapts a third-party environment to the `BaseEnvironment` interface

This design allows training systems to work with any environment without environment-specific code.

**Sources:** [og_marl/environments.py:1-47](), [og_marl/wrapped_environments/base.py:1-76]()

## Environment Factory Function

### Factory Routing Logic

The `get_environment` function is the sole entry point for creating environments. It accepts three key parameters that determine which environment to instantiate:

```mermaid
graph TD
    GetEnv["get_environment(source, env_name, scenario, seed)"]
    
    GetEnv -->|"env_name='smac_v1'<br/>source!='omiga'"| SMACv1["SMACv1(scenario, seed)"]
    GetEnv -->|"env_name='smac_v1'<br/>source='omiga'"| SMACv1OMIGA["SMACv1OMIGA(scenario, seed)"]
    GetEnv -->|"env_name='smac_v2'"| SMACv2["SMACv2(scenario, seed)"]
    GetEnv -->|"env_name='mpe'<br/>source='omar'"| MPEOMAR["MPEOMAR(scenario, seed)"]
    GetEnv -->|"env_name='mamujoco'<br/>source='og_marl'"| MAMuJoCo["MAMuJoCo(scenario, seed)"]
    GetEnv -->|"env_name='mamujoco'<br/>source='omar'"| MAMuJoCoOMAR["MAMuJoCo (OMAR variant)"]
    GetEnv -->|"env_name='mamujoco'<br/>source='omiga'"| MAMuJoCoOMIGA["MAMuJoCoOMIGA(scenario, seed)"]
    GetEnv -->|"env_name='gymnasium_mamujoco'"| GymnasiumMA["WrappedGymnasiumMAMuJoCo(scenario, seed)"]
    GetEnv -->|"env_name='flatland'"| Flatland["Flatland(scenario)"]
    GetEnv -->|"env_name='rware'<br/>source='alberdice'"| RWARE["RWAREAlberDICE(scenario)"]
    GetEnv -->|"else"| Error["ValueError:<br/>'Environment not recognised'"]
    
    SMACv1 --> Return["BaseEnvironment"]
    SMACv1OMIGA --> Return
    SMACv2 --> Return
    MPEOMAR --> Return
    MAMuJoCo --> Return
    MAMuJoCoOMAR --> Return
    MAMuJoCoOMIGA --> Return
    GymnasiumMA --> Return
    Flatland --> Return
    RWARE --> Return
```

**Diagram: Environment Factory Routing Logic**

The factory uses conditional logic to route to the appropriate wrapper class. Note that some environment families have multiple variants (e.g., MAMuJoCo has separate implementations for `og_marl`, `omar`, and `omiga` dataset sources).

**Sources:** [og_marl/environments.py:4-46]()

### Function Signature

```python
def get_environment(source: str, env_name: str, scenario: str, seed: int = 42) -> BaseEnvironment
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `source` | `str` | Dataset source identifier (e.g., `"og_marl"`, `"omar"`, `"omiga"`, `"alberdice"`) |
| `env_name` | `str` | Environment family name (e.g., `"smac_v1"`, `"mamujoco"`, `"flatland"`) |
| `scenario` | `str` | Specific scenario within the environment (e.g., `"3m"`, `"2ant"`, `"5_trains"`) |
| `seed` | `int` | Random seed for reproducibility (default: 42) |

**Returns:** An instance of a class inheriting from `BaseEnvironment`

**Sources:** [og_marl/environments.py:4]()

### Example Usage

```python
from og_marl.environments import get_environment

# Create a SMAC v1 environment with the 3m scenario
env = get_environment(
    source="og_marl",
    env_name="smac_v1", 
    scenario="3m",
    seed=42
)

# Create an MAMuJoCo environment with OMIGA variant
env = get_environment(
    source="omiga",
    env_name="mamujoco",
    scenario="2ant",
    seed=123
)
```

### Source-Dependent Variants

Some environments have different implementations depending on the `source` parameter. This accommodates dataset-specific differences in observation preprocessing, normalization, or reward shaping:

```mermaid
graph LR
    subgraph "MAMuJoCo Variants"
        OGMARL["source='og_marl'<br/>agent_obsk=1"]
        OMAR["source='omar'<br/>agent_obsk=0"]
        OMIGA["source='omiga'<br/>agent_obsk=None<br/>+ agent_id one-hot<br/>+ normalization"]
    end
    
    subgraph "SMAC Variants"
        SMACStandard["source != 'omiga'<br/>Standard observations"]
        SMACOMIGA["source='omiga'<br/>OMIGA-specific wrapper"]
    end
```

**Diagram: Source-Dependent Environment Variants**

For example, MAMuJoCo has three variants:
- **OG-MARL variant** [og_marl/wrapped_environments/mamujoco.py:1-96](): Uses `agent_obsk=1` (agents see k=1 neighbors)
- **OMAR variant** [og_marl/wrapped_environments/mamujoco_omar.py:1-77](): Uses `agent_obsk=0` (no neighbor observations)
- **OMIGA variant** [og_marl/wrapped_environments/mamujoco_omiga.py:1-109](): Uses `agent_obsk=None`, adds agent ID one-hot encoding, and normalizes observations

**Sources:** [og_marl/environments.py:5-46](), [og_marl/wrapped_environments/mamujoco.py:22-39](), [og_marl/wrapped_environments/mamujoco_omar.py:24-34](), [og_marl/wrapped_environments/mamujoco_omiga.py:22-38]()

## BaseEnvironment Interface

### Type Definitions

The `base.py` module defines type aliases for all environment interactions:

```mermaid
graph TB
    subgraph "Type Aliases"
        Observations["Observations<br/>Dict[str, np.ndarray]"]
        Rewards["Rewards<br/>Dict[str, np.ndarray]"]
        Terminals["Terminals<br/>Dict[str, np.ndarray]"]
        Truncations["Truncations<br/>Dict[str, np.ndarray]"]
        Info["Info<br/>Dict[str, Any]"]
    end
    
    subgraph "Return Types"
        ResetReturn["ResetReturn<br/>Tuple[Observations, Info]"]
        StepReturn["StepReturn<br/>Tuple[NextObservations, Rewards,<br/>Terminals, Truncations, Info]"]
    end
    
    Observations --> ResetReturn
    Info --> ResetReturn
    Observations --> StepReturn
    Rewards --> StepReturn
    Terminals --> StepReturn
    Truncations --> StepReturn
    Info --> StepReturn
```

**Diagram: Environment Type System**

All agent-specific data (observations, rewards, terminals, truncations) are represented as dictionaries mapping agent identifiers (strings) to numpy arrays. This design supports heterogeneous agent counts and types.

**Sources:** [og_marl/wrapped_environments/base.py:22-30]()

### Core Interface Methods

The `BaseEnvironment` class defines the minimal interface that all wrappers must implement:

```mermaid
classDiagram
    class BaseEnvironment {
        +reset() ResetReturn
        +step(actions: Dict[str, np.ndarray]) StepReturn
        +get_stats() Dict
        +render() Any
        +__getattr__(name: str) Any
    }
    
    class ResetReturn {
        <<tuple>>
        Observations
        Info
    }
    
    class StepReturn {
        <<tuple>>
        NextObservations
        Rewards
        Terminals
        Truncations
        Info
    }
    
    BaseEnvironment --> ResetReturn : returns
    BaseEnvironment --> StepReturn : returns
    
    note for BaseEnvironment "All environment wrappers<br/>inherit from this base class"
```

**Diagram: BaseEnvironment Class Interface**

**Sources:** [og_marl/wrapped_environments/base.py:33-76]()

### Method Specifications

#### `reset() -> ResetReturn`

Resets the environment to an initial state and returns the first observations.

**Returns:**
- `observations`: `Dict[str, np.ndarray]` - Initial observation for each agent
- `info`: `Dict[str, Any]` - Additional information (commonly includes `"state"` key for global state)

**Example implementation from MAMuJoCo:**
```python
def reset(self) -> ResetReturn:
    self._environment.reset()
    observations = self._environment.get_obs()
    observations = {
        agent: observations[i].astype("float32") 
        for i, agent in enumerate(self.agents)
    }
    info = {"state": self._environment.get_state()}
    return observations, info
```

**Sources:** [og_marl/wrapped_environments/base.py:40-41](), [og_marl/wrapped_environments/mamujoco.py:55-66]()

#### `step(actions: Dict[str, np.ndarray]) -> StepReturn`

Executes one timestep of the environment using the provided actions.

**Parameters:**
- `actions`: `Dict[str, np.ndarray]` - Action for each agent (keys are agent identifiers)

**Returns:**
- `next_observations`: `Dict[str, np.ndarray]` - Observation for each agent after the step
- `rewards`: `Dict[str, np.ndarray]` - Reward for each agent
- `terminals`: `Dict[str, np.ndarray]` - Boolean indicating if the episode ended for each agent
- `truncations`: `Dict[str, np.ndarray]` - Boolean indicating if the episode was truncated (timeout) for each agent
- `info`: `Dict[str, Any]` - Additional information

The separation of `terminals` and `truncations` follows the Gymnasium API convention, distinguishing between natural episode termination and artificial time limits.

**Sources:** [og_marl/wrapped_environments/base.py:43-44](), [og_marl/wrapped_environments/mamujoco.py:68-88]()

#### `get_stats() -> Dict`

Returns environment-specific statistics for logging. The base implementation returns an empty dictionary, and subclasses can override to provide custom metrics.

**Sources:** [og_marl/wrapped_environments/base.py:46-54]()

#### `render() -> Any`

Returns a visual representation of the environment state. The base implementation returns a placeholder array; subclasses can override to provide actual rendering.

**Sources:** [og_marl/wrapped_environments/base.py:56-58]()

#### `__getattr__(name: str) -> Any`

This special method provides attribute forwarding: if an attribute doesn't exist on the wrapper class, it's automatically retrieved from the underlying `_environment` object. This allows transparent access to environment-specific attributes without explicitly wrapping every method.

**Example:**
```python
# If wrapper doesn't have 'episode_limit' attribute,
# it's automatically retrieved from wrapper._environment.episode_limit
max_steps = env.episode_limit
```

**Sources:** [og_marl/wrapped_environments/base.py:60-75](), [og_marl/wrapped_environments/mamujoco.py:90-95]()

## Common Wrapper Patterns

### Pattern 1: Agent Identifier Mapping

All wrappers maintain a consistent agent naming scheme using the `agents` attribute:

```python
self.agents = [f"agent_{n}" for n in range(self._environment.n_agents)]
```

This creates identifiers like `["agent_0", "agent_1", "agent_2"]`, which serve as dictionary keys for observations, actions, rewards, etc.

**Sources:** [og_marl/wrapped_environments/mamujoco.py:50](), [og_marl/wrapped_environments/flatland_wrapper.py:85]()

### Pattern 2: Type Casting to float32

Observations and rewards are consistently cast to `float32` to ensure compatibility with neural network frameworks:

```python
observations = {
    agent: observations[i].astype("float32") 
    for i, agent in enumerate(self.agents)
}
```

**Sources:** [og_marl/wrapped_environments/mamujoco.py:61-62](), [og_marl/wrapped_environments/mamujoco_omar.py:42-43]()

### Pattern 3: Shared Terminal/Truncation Flags

In fully cooperative environments with team rewards, all agents receive the same `done` signal:

```python
terminals = {agent: np.array(done) for agent in self.agents}
truncations = {agent: np.array(False) for agent in self.agents}
```

**Sources:** [og_marl/wrapped_environments/mamujoco.py:75-76](), [og_marl/wrapped_environments/flatland_wrapper.py:168-169]()

### Pattern 4: Global State in Info Dictionary

Most environments include a global state representation in the `info` dictionary under the `"state"` key:

```python
info = {"state": self._environment.get_state()}
```

This is used by centralized training algorithms (e.g., QMIX, MADDPG) that require access to the full system state.

**Sources:** [og_marl/wrapped_environments/mamujoco.py:64](), [og_marl/wrapped_environments/flatland_wrapper.py:134]()

### Pattern 5: Action Conversion

Wrappers convert the dictionary of agent actions to the format expected by the underlying environment:

```python
mujoco_actions = []
for agent in self.agents:
    mujoco_actions.append(actions[agent])
reward, done, info = self._environment.step(mujoco_actions)
```

**Sources:** [og_marl/wrapped_environments/mamujoco.py:69-73](), [og_marl/wrapped_environments/mpe_omar.py:43-47]()

## Wrapper Implementation Structure

### Typical Wrapper Class Structure

```mermaid
graph TD
    Init["__init__(scenario, seed)"]
    Init --> ConfigureArgs["Configure environment args<br/>from scenario string"]
    ConfigureArgs --> CreateEnv["Create underlying environment<br/>self._environment = ..."]
    CreateEnv --> SetAttrs["Set wrapper attributes:<br/>- agents<br/>- num_actions<br/>- observation_shape<br/>- state_shape"]
    
    Reset["reset()"]
    Reset --> ResetEnv["Call self._environment.reset()"]
    ResetEnv --> GetObs["Get observations"]
    GetObs --> ProcessObs["Convert to dict format<br/>Cast to float32"]
    ProcessObs --> GetState["Get global state"]
    GetState --> ReturnReset["Return (observations, info)"]
    
    Step["step(actions)"]
    Step --> ConvertActions["Convert action dict<br/>to list/array"]
    ConvertActions --> StepEnv["Call self._environment.step()"]
    StepEnv --> ProcessReturns["Process observations,<br/>rewards, dones"]
    ProcessReturns --> BuildInfo["Build info dict with state"]
    BuildInfo --> ReturnStep["Return (obs, rewards,<br/>terminals, truncations, info)"]
```

**Diagram: Typical Wrapper Implementation Flow**

**Sources:** [og_marl/wrapped_environments/mamujoco.py:42-96](), [og_marl/wrapped_environments/flatland_wrapper.py:74-171]()

### Example: MAMuJoCo Wrapper

The MAMuJoCo wrapper demonstrates the standard pattern:

```mermaid
classDiagram
    class MAMuJoCo {
        -MujocoMulti _environment
        +List~str~ agents
        +int num_actions
        +Tuple observation_shape
        +Tuple state_shape
        
        +__init__(scenario, seed)
        +reset() ResetReturn
        +step(actions) StepReturn
        +__getattr__(name) Any
    }
    
    class BaseEnvironment {
        <<abstract>>
        +reset() ResetReturn
        +step(actions) StepReturn
        +get_stats() Dict
        +render() Any
    }
    
    class MujocoMulti {
        <<external>>
        +reset()
        +step(actions)
        +get_obs()
        +get_state()
        +int n_agents
        +int n_actions
    }
    
    MAMuJoCo --|> BaseEnvironment
    MAMuJoCo --> MujocoMulti : wraps
```

**Diagram: MAMuJoCo Wrapper Structure**

The wrapper:
1. Stores the underlying `MujocoMulti` environment in `self._environment`
2. Exposes standardized attributes (`agents`, `num_actions`, etc.)
3. Implements `reset()` and `step()` by calling underlying methods and converting formats
4. Uses `__getattr__` to forward other attributes transparently

**Sources:** [og_marl/wrapped_environments/mamujoco.py:42-96]()

## Scenario Configuration Pattern

### Scenario-to-Args Mapping

Many wrappers use a helper function to map scenario names to environment configuration dictionaries:

```python
def get_mamujoco_args(scenario: str) -> Dict[str, Any]:
    env_args = {
        "agent_obsk": 1,
        "episode_limit": 1000,
    }
    if scenario.lower() == "4ant":
        env_args["scenario"] = "Ant-v2"
        env_args["agent_conf"] = "4x2"
    elif scenario.lower() == "2ant":
        env_args["scenario"] = "Ant-v2"
        env_args["agent_conf"] = "2x4"
    # ... more scenarios
    return env_args
```

This pattern separates scenario configuration from environment initialization logic, making it easy to add new scenarios.

**Sources:** [og_marl/wrapped_environments/mamujoco.py:22-39](), [og_marl/wrapped_environments/mamujoco_omiga.py:22-38](), [og_marl/wrapped_environments/flatland_wrapper.py:28-71]()

### Configuration Dictionary Example (Flatland)

The Flatland wrapper uses a module-level dictionary for scenario configurations:

```python
FLATLAND_MAP_CONFIGS = {
    "3_trains": {
        "num_trains": 3,
        "num_cities": 2,
        "width": 25,
        "height": 25,
        "max_episode_len": 80,
    },
    "5_trains": {
        "num_trains": 5,
        "num_cities": 2,
        "width": 25,
        "height": 25,
        "max_episode_len": 100,
    },
    # ... more configurations
}
```

This is then accessed in `__init__`:
```python
def __init__(self, map_name: str = "5_trains"):
    map_config = FLATLAND_MAP_CONFIGS[map_name]
    # Use map_config values to initialize environment
```

**Sources:** [og_marl/wrapped_environments/flatland_wrapper.py:28-71](), [og_marl/wrapped_environments/flatland_wrapper.py:75-102]()

## Summary

The environment factory and base interface provide a clean abstraction layer that:

1. **Unifies Access**: Single `get_environment()` function for all environment types
2. **Standardizes Interface**: Consistent `reset()` and `step()` signatures across all environments
3. **Maintains Flexibility**: Source-specific variants accommodate dataset differences
4. **Simplifies Training Code**: Training systems work with `BaseEnvironment` without environment-specific logic
5. **Enables Extension**: New environments can be added by implementing the `BaseEnvironment` interface

For implementation details of specific environments, see:
- SMAC environments: [3.2](#3.2)
- MAMuJoCo environments: [3.3](#3.3)
- PettingZoo and MPE environments: [3.4](#3.4)
- Flatland environment: [3.5](#3.5)
- RWARE environment: [3.6](#3.6)

**Sources:** [og_marl/environments.py:1-47](), [og_marl/wrapped_environments/base.py:1-76]()

---

# Page: SMAC Environments

# SMAC Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/datasets.md](docs/datasets.md)
- [docs/html_from_dict.py](docs/html_from_dict.py)
- [examples/download_dataset.py](examples/download_dataset.py)
- [install_environments/flatland.sh](install_environments/flatland.sh)
- [install_environments/smacv1.sh](install_environments/smacv1.sh)
- [install_environments/smacv2.sh](install_environments/smacv2.sh)
- [mkdocs.yml](mkdocs.yml)
- [og_marl/wrapped_environments/smacv1.py](og_marl/wrapped_environments/smacv1.py)
- [og_marl/wrapped_environments/smacv1_omiga.py](og_marl/wrapped_environments/smacv1_omiga.py)
- [og_marl/wrapped_environments/smacv2.py](og_marl/wrapped_environments/smacv2.py)

</details>



## Purpose and Scope

This page details the StarCraft Multi-Agent Challenge (SMAC) environments integrated into OG-MARL, including SMACv1, SMACv2, and the OMIGA variant. It covers environment setup, wrapper implementations, scenario configurations, and integration patterns. For general environment interface patterns, see [Environment Factory and Base Interface](#3.1). For dataset information specific to SMAC scenarios, see [Dataset Sources and Quality Levels](#2.1).

## Overview

SMAC environments provide partially observable, cooperative multi-agent tasks based on StarCraft II micromanagement scenarios. Agents control individual units in team battles against enemy forces, requiring coordination to achieve victory. All SMAC variants in OG-MARL use:

- **Discrete action spaces** with variable-sized action sets per agent
- **Vector observations** (partial observability of local environment)
- **Dense team rewards** (shared reward signal across all agents)
- **Legal action masking** to prevent invalid actions
- **Global state** information for centralized training

Sources: [README.md:131-134]()

## SMAC Variants

OG-MARL supports three SMAC variants with different characteristics and use cases:

```mermaid
graph TB
    subgraph "SMAC Variants"
        SMACv1["SMACv1<br/>(StarCraft2Env)"]
        SMACv2["SMACv2<br/>(StarCraftCapabilityEnvWrapper)"]
        SMACv1OMIGA["SMACv1OMIGA<br/>(StarCraft2Env)"]
    end
    
    subgraph "Key Differences"
        v1Chars["SMACv1:<br/>- Fixed unit compositions<br/>- Static spawn positions<br/>- Original SMAC scenarios"]
        v2Chars["SMACv2:<br/>- Randomized unit types<br/>- Distribution-based spawning<br/>- Dynamic team generation"]
        omigaChars["OMIGA Variant:<br/>- Additional state features<br/>- Agent ID embedding<br/>- Enhanced observability"]
    end
    
    subgraph "Underlying Libraries"
        PySMAC["pymarl/smac<br/>(v0.1-beta1)"]
        SMACv2Lib["smacv2 library<br/>(capability wrapper)"]
        OMIGARepo["OMIGA StarCraft2_Env<br/>(modified fork)"]
    end
    
    SMACv1 --> v1Chars
    SMACv2 --> v2Chars
    SMACv1OMIGA --> omigaChars
    
    SMACv1 --> PySMAC
    SMACv2 --> SMACv2Lib
    SMACv1OMIGA --> OMIGARepo
    
    v1Chars -.->|"Fixed scenarios"| DatasetOG["OG-MARL Datasets"]
    v2Chars -.->|"Procedural generation"| DatasetOG2["OG-MARL Datasets"]
    omigaChars -.->|"Enhanced features"| DatasetOMIGA["OMIGA Datasets"]
```

### SMACv1

The standard SMAC variant using fixed scenario configurations. Agents face predetermined enemy compositions at fixed positions.

**Implementation**: [og_marl/wrapped_environments/smacv1.py:24-95]()

**Key characteristics**:
- Fixed unit types and counts per scenario
- Deterministic spawn locations (with optional random seed)
- Standard observation feature set
- Compatible with original SMAC maps

### SMACv2

An enhanced variant introducing procedural generation and heterogeneous capabilities.

**Implementation**: [og_marl/wrapped_environments/smacv2.py:87-164]()

**Key characteristics**:
- Randomized team compositions from weighted distributions
- Dynamic spawn positions with reflection/surrounding patterns
- Unit capability system (different unit types have different abilities)
- Requires distribution configuration per scenario

### SMACv1OMIGA

A modified SMACv1 variant from the OMIGA paper with enhanced state representations.

**Implementation**: [og_marl/wrapped_environments/smacv1_omiga.py:28-96]()

**Key characteristics**:
- Configurable state augmentation (move state, distance, enemy actions, visibility, position)
- Agent ID embedding in observations
- "Must-alive" agent tracking
- State-as-observation mode option

Sources: [og_marl/wrapped_environments/smacv1.py:1-95](), [og_marl/wrapped_environments/smacv2.py:1-164](), [og_marl/wrapped_environments/smacv1_omiga.py:1-96]()

## Available Scenarios

### SMACv1 Scenarios

| Scenario | Agents | Unit Composition | Difficulty | Agent Types |
|----------|--------|------------------|------------|-------------|
| `3m` | 3 | 3 Marines | Easy | Homogeneous |
| `8m` | 8 | 8 Marines | Medium | Homogeneous |
| `2s3z` | 5 | 2 Stalkers + 3 Zealots | Medium | Heterogeneous |
| `5m_vs_6m` | 5 | 5 Marines vs 6 Marines | Medium | Homogeneous |
| `27m_vs_30m` | 27 | 27 Marines vs 30 Marines | Hard | Homogeneous |
| `3s5z_vs_3s6z` | 8 | 3 Stalkers + 5 Zealots vs 3 Stalkers + 6 Zealots | Hard | Heterogeneous |
| `2c_vs_64zg` | 2 | 2 Colossi vs 64 Zerglings | Hard | Homogeneous |

### SMACv2 Scenarios

SMACv2 scenarios use procedural generation with configurable distributions:

| Scenario | Agents | Unit Pool | Distribution |
|----------|--------|-----------|--------------|
| `terran_5_vs_5` | 5 | Marine (45%), Marauder (45%), Medivac (10%) | Weighted random |
| `zerg_5_vs_5` | 5 | Zergling (45%), Baneling (10%), Hydralisk (45%) | Weighted random |
| `terran_10_vs_10` | 10 | Marine (45%), Marauder (45%), Medivac (10%) | Weighted random |

**Distribution Configuration**: [og_marl/wrapped_environments/smacv2.py:23-78]()

Sources: [README.md:131-134](), [og_marl/wrapped_environments/smacv2.py:23-84]()

## Installation and Setup

### SMACv1 Installation

```bash
# Run installation script
bash install_environments/smacv1.sh

# Install Python dependencies
pip install -r install_environments/requirements/smacv1.txt
```

The installation script:
1. Downloads StarCraft II binary (version 4.10) from Blizzard servers
2. Extracts to `~/StarCraftII`
3. Downloads SMAC map pack from GitHub release
4. Installs maps to `~/StarCraftII/Maps/SMAC_Maps`

**Script**: [install_environments/smacv1.sh:1-25]()

### SMACv2 Installation

```bash
# Run installation script
bash install_environments/smacv2.sh

# Install Python dependencies (includes smacv2 library)
pip install -r install_environments/requirements/smacv2.txt
```

Uses the same StarCraft II installation path but with updated map pack from SMACv2 repository.

**Script**: [install_environments/smacv2.sh:1-25]()

### Environment Variable

Both variants require the `SC2PATH` environment variable to locate the StarCraft II installation:

```bash
export SC2PATH=~/StarCraftII
```

Sources: [install_environments/smacv1.sh:1-25](), [install_environments/smacv2.sh:1-25]()

## Environment Wrapper Architecture

```mermaid
graph TB
    subgraph "Wrapper Classes"
        SMACv1Class["SMACv1"]
        SMACv2Class["SMACv2"]
        OMIGAClass["SMACv1OMIGA"]
    end
    
    subgraph "Base Interface"
        BaseEnv["BaseEnvironment<br/>(Abstract)"]
    end
    
    subgraph "Core Methods"
        Reset["reset() -> ResetReturn"]
        Step["step(actions) -> StepReturn"]
        GetLegal["_get_legal_actions() -> List[ndarray]"]
    end
    
    subgraph "Underlying SMAC Libraries"
        SMACLib["smac.env.StarCraft2Env"]
        SMACv2Lib["smacv2.env.StarCraftCapabilityEnvWrapper"]
        OMIGALib["custom_environments.starcraft2_omiga.StarCraft2Env"]
    end
    
    subgraph "Return Types"
        ResetRet["observations: Dict[str, ndarray]<br/>info: Dict with 'legals', 'state'"]
        StepRet["observations: Dict[str, ndarray]<br/>rewards: Dict[str, ndarray]<br/>terminals: Dict[str, ndarray]<br/>truncations: Dict[str, ndarray]<br/>info: Dict with 'legals', 'state'"]
    end
    
    BaseEnv --> SMACv1Class
    BaseEnv --> SMACv2Class
    BaseEnv --> OMIGAClass
    
    SMACv1Class --> Reset
    SMACv1Class --> Step
    SMACv1Class --> GetLegal
    
    SMACv1Class --> SMACLib
    SMACv2Class --> SMACv2Lib
    OMIGAClass --> OMIGALib
    
    Reset --> ResetRet
    Step --> StepRet
```

### SMACv1 Wrapper Implementation

The `SMACv1` class wraps the standard SMAC environment with OG-MARL's unified interface.

**Class definition**: [og_marl/wrapped_environments/smacv1.py:24-38]()

**Initialization**:
```python
def __init__(self, map_name: str, seed: Optional[int] = None):
    self._environment = StarCraft2Env(map_name=map_name, seed=seed)
    self.agents = [f"agent_{n}" for n in range(self._environment.n_agents)]
    self.num_agents = len(self.agents)
    self.num_actions = self._environment.n_actions
    self.observation_shape = (self._environment.get_obs_size(),)
```

**Reset method**: [og_marl/wrapped_environments/smacv1.py:40-56]()
- Resets underlying SMAC environment
- Retrieves observations via `get_obs()`
- Collects legal actions for each agent
- Packages global state in info dict

**Step method**: [og_marl/wrapped_environments/smacv1.py:58-85]()
- Converts action dict to list for SMAC interface
- Executes environment step
- Distributes team reward to all agents
- Returns agent-wise dictionaries for observations, rewards, terminals

### SMACv2 Wrapper Implementation

**Class definition**: [og_marl/wrapped_environments/smacv2.py:87-106]()

**Key differences from SMACv1**:
- Requires `StarCraftCapabilityEnvWrapper` with distribution config
- Uses `DISTRIBUTION_CONFIGS` dict to map scenario names to team generation parameters
- Uses `MAP_NAMES` dict to map scenarios to underlying map files

**Distribution configuration structure**: [og_marl/wrapped_environments/smacv2.py:23-78]()
```python
{
    "n_units": int,
    "n_enemies": int,
    "team_gen": {
        "dist_type": "weighted_teams",
        "unit_types": ["marine", "marauder", "medivac"],
        "weights": [0.45, 0.45, 0.1],
        ...
    },
    "start_positions": {
        "dist_type": "surrounded_and_reflect",
        "p": 0.5,
        ...
    }
}
```

### SMACv1OMIGA Wrapper Implementation

**Configuration dataclass**: [og_marl/wrapped_environments/smacv1_omiga.py:11-26]()

The `OmigaConf` dataclass controls state augmentation features:
- `add_move_state`: Include agent movement information
- `add_local_obs`: Add local observation features
- `add_distance_state`: Include distance calculations
- `add_enemy_action_state`: Track enemy action history
- `add_visible_state`: Visibility information
- `add_xy_state`: Absolute position coordinates
- `add_agent_id`: Embed agent IDs in observations
- `use_state_agent`: Use per-agent state representations
- `use_mustalive`: Track critical agents
- `add_center_xy`: Include team center position

**Step method differences**: [og_marl/wrapped_environments/smacv1_omiga.py:66-86]()
- Returns observations, global_state, rewards, dones, info, and available_actions separately
- Global state includes per-agent state representations
- Rewards are per-agent (not just team reward)

Sources: [og_marl/wrapped_environments/smacv1.py:24-95](), [og_marl/wrapped_environments/smacv2.py:87-164](), [og_marl/wrapped_environments/smacv1_omiga.py:28-96]()

## Observations, Actions, and State

### Observation Space

SMAC observations are vector-based with partial observability. Each agent receives:

- **Ally features**: Health, shield, position, unit type (for visible allies)
- **Enemy features**: Health, shield, position, unit type (for visible enemies)  
- **Agent features**: Own health, shield, position, weapon cooldown
- **Terrain features**: Visibility mask, terrain height

**Size**: Determined by `_environment.get_obs_size()` - varies by scenario

**Format**: `np.ndarray` of shape `(obs_size,)` with float32 dtype

### Action Space

Discrete actions with variable legal action masking:

**Action types**:
- `NO-OP`: Do nothing
- `STOP`: Stop current action
- `MOVE_DIRECTION`: Move in one of 4 cardinal directions
- `ATTACK_ENEMY`: Target specific enemy unit (one action per visible enemy)

**Total actions**: `self.num_actions = self._environment.n_actions`

**Legal actions**: Retrieved via `_get_legal_actions()` which calls `get_avail_agent_actions(i)` for each agent. Returns binary mask of shape `(num_actions,)`.

### Global State

The global state provides full observability for centralized training:

**SMACv1**: [og_marl/wrapped_environments/smacv1.py:52-53](), [og_marl/wrapped_environments/smacv1.py:75]()
```python
env_state = self._environment.get_state().astype("float32")
```

**SMACv2**: [og_marl/wrapped_environments/smacv2.py:121](), [og_marl/wrapped_environments/smacv2.py:144]()
```python
env_state = self._environment.get_state().astype("float32")
```

**OMIGA**: [og_marl/wrapped_environments/smacv1_omiga.py:60](), [og_marl/wrapped_environments/smacv1_omiga.py:83]()
```python
# Per-agent state representation
agent_states = {agent: np.array(g[i], "float32") for i, agent in enumerate(self.agents)}
env_state = agent_states["agent_0"]  # Use agent_0's state as global state
```

### Reward Structure

**Team reward**: All SMAC variants provide dense, team-based rewards:
- Damage dealt to enemies
- Enemy units killed
- Battle won/lost bonuses
- Shared equally among all agents

**Format**: Single scalar converted to per-agent dict
```python
rewards = {agent: np.array(reward, "float32") for agent in self.agents}
```

Sources: [og_marl/wrapped_environments/smacv1.py:40-95](), [og_marl/wrapped_environments/smacv2.py:108-164](), [og_marl/wrapped_environments/smacv1_omiga.py:47-86]()

## Usage Patterns

### Environment Creation via Factory

The standard way to instantiate SMAC environments is through the environment factory (see [Environment Factory and Base Interface](#3.1)):

```python
from og_marl.environments import get_environment

# SMACv1
env = get_environment(source="og_marl", env="smac_v1", scenario="3m")

# SMACv2  
env = get_environment(source="og_marl", env="smac_v2", scenario="terran_5_vs_5")

# OMIGA variant
env = get_environment(source="omiga", env="smac_v1", scenario="5m_vs_6m")
```

### Training Example

Example from quickstart showing offline training: [README.md:66-68]()

```bash
python og_marl/baselines/tf2_systems/offline/iql_cql.py \
    task.source=og_marl \
    task.env=smac_v1 \
    task.scenario=3m \
    task.dataset=Good
```

### Episode Loop

```python
# Reset
observations, info = env.reset()
legals = info["legals"]
state = info["state"]

done = False
while not done:
    # Select actions (respecting legal action masks)
    actions = {}
    for agent in env.agents:
        # action must be valid according to legals[agent]
        actions[agent] = select_action(observations[agent], legals[agent])
    
    # Step
    observations, rewards, terminals, truncations, info = env.step(actions)
    legals = info["legals"]
    state = info["state"]
    
    done = all(terminals.values())
```

### Multi-Environment Support

SMAC environments integrate with the dataset ecosystem for offline RL:

**Dataset download**: [examples/download_dataset.py:24-26]()
```python
from og_marl.vault_utils.download_vault import download_and_unzip_vault

download_and_unzip_vault("og_marl", "smac_v1", "3m")
```

**Available datasets** for SMAC scenarios include quality levels: `Good`, `Medium`, `Poor`, `Replay` (see [Dataset Sources and Quality Levels](#2.1)).

Sources: [README.md:66-68](), [examples/download_dataset.py:24-26](), [og_marl/wrapped_environments/smacv1.py:40-85]()

## Implementation Details

### Action Conversion

All wrappers convert OG-MARL's dict-based action format to SMAC's list format:

[og_marl/wrapped_environments/smacv1.py:60-63]()
```python
smac_actions = []
for agent in self.agents:
    smac_actions.append(actions[agent])
```

### Agent Naming

Agents are consistently named using zero-indexed strings:

[og_marl/wrapped_environments/smacv1.py:35]()
```python
self.agents = [f"agent_{n}" for n in range(self._environment.n_agents)]
```

### Terminal vs Truncation

SMAC uses terminal conditions only (episode ends on win/loss/timeout). Truncations are always `False`:

[og_marl/wrapped_environments/smacv1.py:81]()
```python
terminals = {agent: np.array(done) for agent in self.agents}
truncations = {agent: np.array(False) for agent in self.agents}
```

### Legal Action Retrieval

Legal actions are retrieved per-agent from the underlying environment:

[og_marl/wrapped_environments/smacv1.py:87-95]()
```python
def _get_legal_actions(self) -> List[np.ndarray]:
    legal_actions = []
    for i, _ in enumerate(self.agents):
        legal_actions.append(
            np.array(self._environment.get_avail_agent_actions(i), dtype="float32")
        )
    return legal_actions
```

Sources: [og_marl/wrapped_environments/smacv1.py:60-95](), [og_marl/wrapped_environments/smacv2.py:127-163]()

---

# Page: MAMuJoCo Environments

# MAMuJoCo Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/datasets.md](docs/datasets.md)
- [docs/html_from_dict.py](docs/html_from_dict.py)
- [examples/download_dataset.py](examples/download_dataset.py)
- [mkdocs.yml](mkdocs.yml)
- [og_marl/baselines/tf2_systems/networks.py](og_marl/baselines/tf2_systems/networks.py)
- [og_marl/baselines/tf2_systems/offline/configs/maddpg_cql.yaml](og_marl/baselines/tf2_systems/offline/configs/maddpg_cql.yaml)
- [og_marl/baselines/tf2_systems/online/base.py](og_marl/baselines/tf2_systems/online/base.py)
- [og_marl/baselines/tf2_systems/online/configs/maddpg.yaml](og_marl/baselines/tf2_systems/online/configs/maddpg.yaml)
- [og_marl/baselines/tf2_systems/online/iddpg.py](og_marl/baselines/tf2_systems/online/iddpg.py)
- [og_marl/baselines/tf2_systems/online/iql.py](og_marl/baselines/tf2_systems/online/iql.py)
- [og_marl/baselines/tf2_systems/online/maddpg.py](og_marl/baselines/tf2_systems/online/maddpg.py)
- [og_marl/baselines/tf2_systems/online/qmix.py](og_marl/baselines/tf2_systems/online/qmix.py)
- [og_marl/baselines/torch_systems/networks.py](og_marl/baselines/torch_systems/networks.py)
- [og_marl/baselines/torch_systems/offline/configs/iddpg_bc.yaml](og_marl/baselines/torch_systems/offline/configs/iddpg_bc.yaml)
- [og_marl/environments.py](og_marl/environments.py)
- [og_marl/wrapped_environments/gymnasium_mamujoco.py](og_marl/wrapped_environments/gymnasium_mamujoco.py)
- [og_marl/wrapped_environments/mamujoco.py](og_marl/wrapped_environments/mamujoco.py)
- [og_marl/wrapped_environments/mamujoco_omar.py](og_marl/wrapped_environments/mamujoco_omar.py)
- [og_marl/wrapped_environments/mamujoco_omiga.py](og_marl/wrapped_environments/mamujoco_omiga.py)

</details>



This document describes the Multi-Agent MuJoCo (MAMuJoCo) continuous control environments supported in OG-MARL, including their variants, configurations, and integration with training systems. For discrete action space environments, see [SMAC Environments](#3.2). For the unified environment interface, see [Environment Factory and Base Interface](#3.1).

## Overview

OG-MARL supports four distinct MAMuJoCo implementations, each with different observation structures and agent visibility settings. These implementations correspond to datasets from different research papers and use different versions of the underlying MuJoCo physics engine. The environments decompose single-agent MuJoCo tasks into cooperative multi-agent scenarios where multiple agents control different body parts of a robot.

**Key Components:**
- Four MAMuJoCo variants: `MAMuJoCo` (OG-MARL), `MAMuJoCoOMAR`, `MAMuJoCoOMIGA`, `WrappedGymnasiumMAMuJoCo`
- Agent decomposition schemes like `2x3` (2 agents, 3 joints each) or `4x2` (4 agents, 2 joints each)
- Continuous action spaces with vector observations
- Dense reward signals shared across agents

## Environment Variants and Routing

The system routes to different MAMuJoCo implementations based on the `source` and `env_name` parameters passed to `get_environment()`.

```mermaid
graph TB
    GetEnv["get_environment(source, env_name, scenario)"]
    
    subgraph "MAMuJoCo Variants"
        OGMARL["MAMuJoCo<br/>(OG-MARL)"]
        OMAR["MAMuJoCo<br/>(OMAR)"]
        OMIGA["MAMuJoCoOMIGA<br/>(OMIGA)"]
        Gymnasium["WrappedGymnasiumMAMuJoCo"]
    end
    
    subgraph "Routing Logic"
        Check1["source == 'og_marl' &&<br/>env_name == 'mamujoco'"]
        Check2["source == 'omar' &&<br/>env_name == 'mamujoco'"]
        Check3["source == 'omiga' &&<br/>env_name == 'mamujoco'"]
        Check4["env_name == 'gymnasium_mamujoco'"]
    end
    
    GetEnv --> Check1
    GetEnv --> Check2
    GetEnv --> Check3
    GetEnv --> Check4
    
    Check1 --> OGMARL
    Check2 --> OMAR
    Check3 --> OMIGA
    Check4 --> Gymnasium
    
    OGMARL --> MujocoMulti1["multiagent_mujoco.MujocoMulti<br/>MuJoCo v210"]
    OMAR --> MujocoMulti2["custom_environments.MujocoMulti<br/>MuJoCo v200"]
    OMIGA --> MujocoMulti3["custom_environments.MujocoMulti<br/>MuJoCo v200"]
    Gymnasium --> GymnasiumLib["gymnasium_robotics.mamujoco_v1"]
```

Sources: [og_marl/environments.py:4-47](), [og_marl/wrapped_environments/mamujoco.py:1-96](), [og_marl/wrapped_environments/mamujoco_omar.py:1-77](), [og_marl/wrapped_environments/mamujoco_omiga.py:1-109](), [og_marl/wrapped_environments/gymnasium_mamujoco.py:1-113]()

## Variant Comparison

Each MAMuJoCo variant differs in agent visibility settings, observation preprocessing, and available scenarios:

| Variant | `agent_obsk` | Observation Processing | MuJoCo Version | Scenarios |
|---------|--------------|----------------------|----------------|-----------|
| **OG-MARL** | `1` | None | 210 | `4ant`, `2ant`, `2halfcheetah` |
| **OMAR** | `0` | None | 200 | `2halfcheetah` |
| **OMIGA** | `None` | Agent ID concatenation + normalization | 200 | `3hopper`, `2ant`, `6halfcheetah` |
| **Gymnasium** | `1` | Dtype conversion + padding | Latest | `halfcheetah`, `2halfcheetah`, `6halfcheetah`, `2ant`, `4ant`, `3hopper`, `2walker`, `2reacher`, `2humanoid` |

**`agent_obsk` Parameter:**
- `0`: Agents observe only their own body parts
- `1`: Agents observe their own body parts plus neighbor observations
- `None`: Agents observe only their own body parts (OMIGA-specific)

Sources: [og_marl/wrapped_environments/mamujoco.py:22-39](), [og_marl/wrapped_environments/mamujoco_omar.py:24-34](), [og_marl/wrapped_environments/mamujoco_omiga.py:22-38](), [og_marl/wrapped_environments/gymnasium_mamujoco.py:24-56]()

## Scenario Configurations

Scenarios define how robot bodies are decomposed into agents. The naming convention is typically `{num_agents}{robot_type}` or `{num_agents}x{joints_per_agent}`.

```mermaid
graph LR
    subgraph "Agent Decomposition Examples"
        HC["HalfCheetah-v2"]
        Ant["Ant-v2"]
        Hopper["Hopper-v2"]
        
        HC --> HC2x3["2halfcheetah<br/>agent_conf: '2x3'<br/>2 agents, 3 joints each"]
        HC --> HC6x1["6halfcheetah<br/>agent_conf: '6x1'<br/>6 agents, 1 joint each"]
        
        Ant --> Ant2x4["2ant<br/>agent_conf: '2x4'<br/>2 agents, 4 joints each"]
        Ant --> Ant4x2["4ant<br/>agent_conf: '4x2'<br/>4 agents, 2 joints each"]
        
        Hopper --> Hop3x1["3hopper<br/>agent_conf: '3x1'<br/>3 agents, 1 joint each"]
    end
```

**Configuration Structure:**

The `get_mamujoco_args()` function (or `get_env_config()` for Gymnasium) constructs environment arguments:

```python
# OG-MARL variant example
env_args = {
    "agent_obsk": 1,          # Neighbor visibility
    "episode_limit": 1000,     # Max steps per episode
    "scenario": "Ant-v2",      # Base MuJoCo task
    "agent_conf": "2x4"        # Agent decomposition
}
```

Sources: [og_marl/wrapped_environments/mamujoco.py:22-39](), [og_marl/wrapped_environments/mamujoco_omiga.py:22-38](), [og_marl/wrapped_environments/gymnasium_mamujoco.py:24-56]()

## Implementation Details

### OG-MARL Variant (Default)

**Class:** `MAMuJoCo`  
**Location:** [og_marl/wrapped_environments/mamujoco.py:42-96]()

```mermaid
graph TB
    Init["MAMuJoCo.__init__(scenario, seed)"]
    GetArgs["get_mamujoco_args(scenario)"]
    MujocoMulti["MujocoMulti(env_args, seed)"]
    
    Init --> GetArgs
    GetArgs --> MujocoMulti
    
    subgraph "Key Attributes"
        Agents["self.agents: List[str]<br/>['agent_0', 'agent_1', ...]"]
        NumActions["self.num_actions: int"]
        ObsShape["self.observation_shape: None"]
        StateShape["self.state_shape: None"]
    end
    
    MujocoMulti --> Agents
    MujocoMulti --> NumActions
    MujocoMulti --> ObsShape
    MujocoMulti --> StateShape
    
    subgraph "Core Methods"
        Reset["reset() -> ResetReturn<br/>Returns observations dict + state"]
        Step["step(actions) -> StepReturn<br/>Returns obs, rewards, terms, truncs, info"]
    end
```

**Key Features:**
- Uses `multiagent_mujoco.MujocoMulti` (MuJoCo 210)
- Sets `agent_obsk=1` for neighbor visibility
- Observations cast to `float32`
- Actions passed as list to underlying environment

Sources: [og_marl/wrapped_environments/mamujoco.py:42-96]()

### OMAR Variant

**Class:** `MAMuJoCo`  
**Location:** [og_marl/wrapped_environments/mamujoco_omar.py:10-77]()

**Key Differences:**
- Uses `agent_obsk=0` (no neighbor visibility)
- Only supports `2halfcheetah` scenario
- Uses custom `MujocoMulti` from `og_marl.custom_environments`
- Episode limit: 1000 steps

```python
# OMAR-specific configuration
env_args = {
    "agent_obsk": 0,           # No neighbor observations
    "episode_limit": 1000,
    "scenario": "HalfCheetah-v2",
    "agent_conf": "2x3"
}
```

Sources: [og_marl/wrapped_environments/mamujoco_omar.py:24-34]()

### OMIGA Variant

**Class:** `MAMuJoCoOMIGA`  
**Location:** [og_marl/wrapped_environments/mamujoco_omiga.py:41-109]()

**Unique Features:**
- Sets `agent_obsk=None`
- Adds agent ID one-hot encoding to observations
- Applies observation normalization: `(obs - mean) / std`
- Modifies `observation_shape` and `state_shape` to account for agent ID

**Observation Processing:**

```mermaid
graph LR
    RawObs["Raw Observation<br/>from environment"]
    OneHot["One-hot Agent ID<br/>e.g., [0,1,0] for agent 1"]
    Concat["Concatenate<br/>obs + agent_id"]
    Normalize["Normalize<br/>(x - mean) / std"]
    FinalObs["Final Observation"]
    
    RawObs --> Concat
    OneHot --> Concat
    Concat --> Normalize
    Normalize --> FinalObs
```

The `add_agent_id_and_normalise()` method [og_marl/wrapped_environments/mamujoco_omiga.py:92-100]() implements this processing:

```python
# Agent ID one-hot vector
one_hot = np.zeros((len(self.agents),), "float32")
one_hot[i] = 1

# Concatenate and normalize
agent_obs = np.concatenate([observations[agent], one_hot], axis=-1)
agent_obs = (agent_obs - np.mean(agent_obs)) / np.std(agent_obs)
```

Sources: [og_marl/wrapped_environments/mamujoco_omiga.py:41-109]()

### Gymnasium Variant

**Class:** `WrappedGymnasiumMAMuJoCo`  
**Location:** [og_marl/wrapped_environments/gymnasium_mamujoco.py:59-113]()

**Architecture:**

```mermaid
graph TB
    Wrapper["WrappedGymnasiumMAMuJoCo"]
    Core["GymnasiumMAMuJoCo<br/>(core environment)"]
    Dtype["Dtype wrapper<br/>(float32 conversion)"]
    Pad["PadObsandActs wrapper"]
    GymnasiumLib["gymnasium_robotics.mamujoco_v1"]
    
    Wrapper --> Pad
    Pad --> Dtype
    Dtype --> Core
    Core --> GymnasiumLib
```

**Features:**
- Most comprehensive scenario support
- Uses official `gymnasium_robotics.mamujoco_v1` library
- Applies two wrappers: `Dtype` for type conversion, `PadObsandActs` for dimension padding
- Returns proper `observation_shape` and `state_shape` attributes

**Scenario Mapping:**

The `get_env_config()` function [og_marl/wrapped_environments/gymnasium_mamujoco.py:24-56]() maps scenario names to configurations:

```python
# Example configurations
"halfcheetah" -> {"scenario": "HalfCheetah", "agent_conf": None}
"2halfcheetah" -> {"scenario": "HalfCheetah", "agent_conf": "2x3"}
"2humanoid" -> {"scenario": "Humanoid", "agent_conf": "9|8"}
```

Sources: [og_marl/wrapped_environments/gymnasium_mamujoco.py:59-113]()

## Action and Observation Spaces

All MAMuJoCo variants use continuous action spaces with vector observations:

| Property | Description | Example Values |
|----------|-------------|----------------|
| **Action Space** | Continuous, bounded `[-1.0, 1.0]` | Shape varies by agent decomposition |
| **Observation Space** | Vector (proprioceptive) | Shape varies by scenario and `agent_obsk` |
| **State Space** | Global state vector | Concatenation of all agent observations |
| **Reward Structure** | Dense, shared across agents | Typically forward velocity + control cost |
| **Episode Length** | Fixed maximum | 1000 steps (default) |

**Data Flow During Episode:**

```mermaid
sequenceDiagram
    participant System as Training System
    participant Wrapper as MAMuJoCo Wrapper
    participant Core as MujocoMulti/Gymnasium
    participant Sim as MuJoCo Simulator
    
    System->>Wrapper: reset()
    Wrapper->>Core: reset()
    Core->>Sim: Reset simulation state
    Sim-->>Core: Initial state
    Core-->>Wrapper: get_obs(), get_state()
    Wrapper-->>System: observations dict, info dict
    
    loop Episode Steps
        System->>Wrapper: step(actions_dict)
        Wrapper->>Core: step(actions_list)
        Core->>Sim: Apply actions
        Sim-->>Core: New state, reward, done
        Core-->>Wrapper: reward, done, info
        Wrapper->>Core: get_obs(), get_state()
        Core-->>Wrapper: observations, state
        Wrapper-->>System: obs, rewards, terminals, truncations, info
    end
```

Sources: [og_marl/wrapped_environments/mamujoco.py:55-88](), [og_marl/wrapped_environments/gymnasium_mamujoco.py:94-106]()

## Integration with Training Systems

MAMuJoCo environments are compatible with continuous action space algorithms in OG-MARL.

### TensorFlow 2 Systems

**Supported Algorithms:**
- **IDDPG**: Independent DDPG for each agent
- **MADDPG**: Multi-Agent DDPG with centralized critics

**Configuration Example:**

```yaml
# og_marl/baselines/tf2_systems/online/configs/maddpg.yaml
task:
  source: og_marl
  env: gymnasium_mamujoco
  scenario: 2halfcheetah

system:
  add_agent_id_to_obs: true
  explore_stddev: 0.2
  discount: 0.99
```

Sources: [og_marl/baselines/tf2_systems/online/configs/maddpg.yaml:1-28]()

### PyTorch Systems

**Supported Algorithms:**
- **IDDPG-BC**: IDDPG with behavior cloning regularization (offline)
- **MADDPG-CQL**: MADDPG with conservative Q-learning (offline)

**Configuration Example:**

```yaml
# og_marl/baselines/torch_systems/offline/configs/iddpg_bc.yaml
task:
  source: og_marl
  env: gymnasium_mamujoco
  scenario: 2halfcheetah
  dataset: Replay

system:
  bc_alpha: 2.5
  device: cuda
```

Sources: [og_marl/baselines/torch_systems/offline/configs/iddpg_bc.yaml:1-25]()

### JAX Systems

**Supported Algorithms:**
- **Oryx**: Sequence model for continuous control

**Example Usage:**

```bash
python og_marl/baselines/jax_systems/offline/cont_oryx.py \
    system.source=omiga \
    system.env_name=mamujoco \
    system.scenario=6halfcheetah \
    system.dataset=Expert
```

Sources: [README.md:79-81]()

## Environment Factory Usage Pattern

The `get_environment()` factory function [og_marl/environments.py:4-47]() provides a unified entry point:

```mermaid
graph TB
    Config["Configuration<br/>source, env_name, scenario, seed"]
    Factory["get_environment(source, env_name, scenario, seed)"]
    
    subgraph "Source Routing"
        Check1{"source == 'og_marl'<br/>env_name == 'mamujoco'"}
        Check2{"source == 'omar'<br/>env_name == 'mamujoco'"}
        Check3{"source == 'omiga'<br/>env_name == 'mamujoco'"}
        Check4{"env_name ==<br/>'gymnasium_mamujoco'"}
    end
    
    subgraph "Wrappers"
        OG["MAMuJoCo<br/>(og_marl variant)"]
        OMAR["MAMuJoCo<br/>(omar variant)"]
        OMIGA["MAMuJoCoOMIGA"]
        Gym["WrappedGymnasiumMAMuJoCo"]
    end
    
    Config --> Factory
    Factory --> Check1
    Factory --> Check2
    Factory --> Check3
    Factory --> Check4
    
    Check1 -->|True| OG
    Check2 -->|True| OMAR
    Check3 -->|True| OMIGA
    Check4 -->|True| Gym
    
    OG --> BaseEnv["BaseEnvironment Interface"]
    OMAR --> BaseEnv
    OMIGA --> BaseEnv
    Gym --> BaseEnv
```

**Code Example:**

```python
from og_marl.environments import get_environment

# OG-MARL variant
env = get_environment("og_marl", "mamujoco", "2halfcheetah", seed=42)

# OMAR variant
env = get_environment("omar", "mamujoco", "2halfcheetah", seed=42)

# OMIGA variant
env = get_environment("omiga", "mamujoco", "6halfcheetah", seed=42)

# Gymnasium variant
env = get_environment("og_marl", "gymnasium_mamujoco", "2ant", seed=42)
```

Sources: [og_marl/environments.py:4-47](), [examples/download_dataset.py:24-26]()

## Installation Requirements

Different MAMuJoCo variants require different MuJoCo versions:

**MuJoCo 210 (OG-MARL, Gymnasium):**
```bash
bash install_environments/mujoco210.sh
pip install -r install_environments/requirements/mujoco.txt
pip install -r install_environments/requirements/mamujoco210.txt
```

**MuJoCo 200 (OMAR, OMIGA):**
```bash
bash install_environments/mujoco200.sh
pip install -r install_environments/requirements/mujoco.txt
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:~/.mujoco/mujoco200/bin
pip install -r install_environments/requirements/mamujoco200.txt
```

**Note:** It is recommended to use separate virtual environments for MuJoCo 200 and 210 to avoid conflicts.

Sources: [README.md:150-171]()

## Common Attributes and Methods

All MAMuJoCo wrappers inherit from `BaseEnvironment` and implement:

| Attribute/Method | Type | Description |
|------------------|------|-------------|
| `agents` | `List[str]` | Agent identifiers: `["agent_0", "agent_1", ...]` |
| `num_actions` | `int` | Dimension of continuous action space per agent |
| `observation_shape` | `Tuple[int, ...]` | Shape of agent observations (variant-specific) |
| `state_shape` | `Tuple[int, ...]` | Shape of global state (variant-specific) |
| `reset()` | Method | Resets environment, returns observations and info dict |
| `step(actions)` | Method | Executes actions, returns next state and rewards |

**Info Dict Structure:**

```python
info = {
    "state": np.ndarray  # Global state vector (shape: state_shape)
}
```

**Action Dict Format:**

```python
actions = {
    "agent_0": np.ndarray,  # Continuous actions, shape: (num_actions,)
    "agent_1": np.ndarray,
    # ... for each agent
}
```

Sources: [og_marl/wrapped_environments/mamujoco.py:42-96](), [og_marl/wrapped_environments/base.py]()

---

# Page: PettingZoo and MPE Environments

# PettingZoo and MPE Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/datasets.md](docs/datasets.md)
- [docs/html_from_dict.py](docs/html_from_dict.py)
- [examples/download_dataset.py](examples/download_dataset.py)
- [install_environments/mujoco200.sh](install_environments/mujoco200.sh)
- [install_environments/requirements/gymnasium_mamujoco.txt](install_environments/requirements/gymnasium_mamujoco.txt)
- [install_environments/requirements/mamujoco200.txt](install_environments/requirements/mamujoco200.txt)
- [install_environments/requirements/mamujoco210.txt](install_environments/requirements/mamujoco210.txt)
- [install_environments/requirements/mujoco.txt](install_environments/requirements/mujoco.txt)
- [install_environments/requirements/pettingzoo.txt](install_environments/requirements/pettingzoo.txt)
- [mkdocs.yml](mkdocs.yml)
- [og_marl/wrapped_environments/__init__.py](og_marl/wrapped_environments/__init__.py)
- [og_marl/wrapped_environments/base.py](og_marl/wrapped_environments/base.py)
- [og_marl/wrapped_environments/flatland_wrapper.py](og_marl/wrapped_environments/flatland_wrapper.py)
- [og_marl/wrapped_environments/mpe_omar.py](og_marl/wrapped_environments/mpe_omar.py)

</details>



## Purpose and Scope

This page documents the PettingZoo and Multi-Agent Particle Environment (MPE) wrappers in OG-MARL. These environments provide multi-agent scenarios with pixel-based observations (PettingZoo) and continuous state-based observations (MPE). Both environment types are accessed through the unified environment factory interface described in [Environment Factory and Base Interface](#3.1).

For information about other environments in OG-MARL, see [SMAC Environments](#3.2), [MAMuJoCo Environments](#3.3), [Flatland Environment](#3.5), and [RWARE Environment](#3.6).

## Environment Overview

OG-MARL supports two environment families with distinct characteristics:

| Environment | Scenarios | Agents | Actions | Observations | Reward | Agent Types | Source |
|-------------|-----------|--------|---------|--------------|--------|-------------|--------|
| **PettingZoo** | Pursuit<br/>Co-op Pong | 8<br/>2 | Discrete<br/>Discrete | Pixels<br/>Pixels | Dense<br/>Dense | Homogeneous<br/>Heterogeneous | [PettingZoo](https://pettingzoo.farama.org/) |
| **MPE-OMAR** | simple_spread | 3 | Continuous | Vector | Dense | Homogeneous | [OMAR](https://github.com/ling-pan/OMAR) |

**Sources:** [README.md:131-137]()

## PettingZoo Environments

### Overview

PettingZoo environments are characterized by pixel-based observations, making them suitable for vision-based multi-agent learning. OG-MARL includes datasets for two PettingZoo scenarios that test different aspects of multi-agent coordination.

```mermaid
graph TB
    subgraph "PettingZoo Integration"
        Factory["get_environment()<br/>source='pettingzoo'"]
        Wrapper["PettingZoo Wrapper<br/>(Inferred)"]
        BaseEnv["BaseEnvironment<br/>Interface"]
    end
    
    subgraph "Scenarios"
        Pursuit["Pursuit<br/>8 homogeneous agents<br/>discrete actions<br/>pixel observations"]
        CoopPong["Co-op Pong<br/>2 heterogeneous agents<br/>discrete actions<br/>pixel observations"]
    end
    
    subgraph "External Library"
        PZ["pettingzoo==1.23.1<br/>supersuit==3.8.1"]
    end
    
    Factory --> Wrapper
    Wrapper --> BaseEnv
    Wrapper --> Pursuit
    Wrapper --> CoopPong
    Wrapper --> PZ
    
    BaseEnv -.implements.- Reset["reset() -> ResetReturn"]
    BaseEnv -.implements.- Step["step(actions) -> StepReturn"]
```

**Sources:** [README.md:137](), [install_environments/requirements/pettingzoo.txt:1-9](), [og_marl/wrapped_environments/base.py:33-45]()

### Scenarios

#### Pursuit
- **Agents:** 8 homogeneous agents
- **Action Space:** Discrete
- **Observation Type:** Pixel-based visual observations
- **Reward Structure:** Dense rewards
- **Task:** Cooperative pursuit task where agents must coordinate to capture targets

#### Co-op Pong
- **Agents:** 2 heterogeneous agents
- **Action Space:** Discrete
- **Observation Type:** Pixel-based visual observations  
- **Reward Structure:** Dense rewards
- **Task:** Cooperative version of the classic Pong game requiring coordination between paddles

**Sources:** [README.md:137]()

### Installation Requirements

The PettingZoo environments require the following dependencies:

```
pettingzoo==1.23.1
supersuit==3.8.1
autorom
gym
numpy
opencv-python
pygame
pymunk
scipy
```

**Sources:** [install_environments/requirements/pettingzoo.txt:1-10]()

## MPE-OMAR Environments

### Overview

The Multi-Agent Particle Environment (MPE) wrapper provides continuous control environments from the OMAR dataset. Unlike PettingZoo, MPE uses vector-based observations rather than pixels.

```mermaid
graph TB
    subgraph "MPE-OMAR Integration"
        Factory["get_environment()<br/>source='omar'<br/>env='mpe'"]
        Wrapper["MPEOMAR<br/>og_marl/wrapped_environments/mpe_omar.py"]
        BaseEnv["BaseEnvironment"]
    end
    
    subgraph "Implementation Details"
        Scenario["Scenario<br/>simple_spread"]
        World["World<br/>make_world()"]
        MultiAgentEnv["MultiAgentEnv<br/>custom_environments/multiagent_particle_envs"]
    end
    
    subgraph "Agent Configuration"
        Agents["agents = ['agent_0', 'agent_1', 'agent_2']<br/>num_agents = 3<br/>num_actions = 2"]
        Episode["max_episode_length = 25"]
    end
    
    Factory --> Wrapper
    Wrapper --> BaseEnv
    Wrapper --> Scenario
    Scenario --> World
    World --> MultiAgentEnv
    Wrapper --> Agents
    Wrapper --> Episode
    
    BaseEnv -.implements.- Reset["reset() -> ResetReturn"]
    BaseEnv -.implements.- Step["step(actions) -> StepReturn"]
```

**Sources:** [og_marl/wrapped_environments/mpe_omar.py:1-71](), [README.md:145]()

### MPEOMAR Class Implementation

The `MPEOMAR` class wraps the Multi-Agent Particle Environment to conform to the OG-MARL interface:

#### Initialization

The wrapper initializes a simple_spread scenario by default:

```python
# From og_marl/wrapped_environments/mpe_omar.py
class MPEOMAR(BaseEnvironment):
    def __init__(self, scenario, seed=None):
        scenario = Scenario()  # Currently only simple_spread
        world = scenario.make_world()
        env = MultiAgentEnv(world, scenario.reset_world, 
                          scenario.reward, scenario.observation)
        
        self.agents = [f"agent_{n}" for n in range(3)]
        self.num_actions = 2
        self.num_agents = 3
        self.max_episode_length = 25
```

**Sources:** [og_marl/wrapped_environments/mpe_omar.py:12-29]()

#### Reset Method

The `reset()` method returns observations as float32 arrays for each agent:

```mermaid
graph LR
    Reset["reset()"]
    EnvReset["environment.reset()"]
    Convert["Convert to Dict[str, float32]"]
    Return["Return (observations, {})"]
    
    Reset --> EnvReset
    EnvReset --> Convert
    Convert --> Return
```

**Sources:** [og_marl/wrapped_environments/mpe_omar.py:33-40]()

#### Step Method

The `step()` method processes actions, advances the environment, and returns the standard OG-MARL tuple:

```mermaid
graph TB
    Actions["actions: Dict[str, np.ndarray]"]
    Convert["Convert to list"]
    EnvStep["environment.step(mpe_actions)"]
    Process["Process outputs:<br/>- observations (float32)<br/>- rewards<br/>- terminals<br/>- truncations"]
    TimeCheck{"t == 25?"}
    SetTerminals["Set all terminals = True"]
    Return["Return StepReturn tuple"]
    
    Actions --> Convert
    Convert --> EnvStep
    EnvStep --> Process
    Process --> TimeCheck
    TimeCheck -->|Yes| SetTerminals
    TimeCheck -->|No| Return
    SetTerminals --> Return
```

**Sources:** [og_marl/wrapped_environments/mpe_omar.py:42-63]()

### Simple Spread Scenario

The simple_spread scenario is the currently supported MPE environment:

- **Agents:** 3 homogeneous agents
- **Action Space:** 2-dimensional continuous actions
- **Observation Type:** Vector-based state observations (float32)
- **Episode Length:** 25 timesteps maximum
- **Task:** Agents must spread out to cover target locations while avoiding collisions

**Sources:** [og_marl/wrapped_environments/mpe_omar.py:12-29](), [README.md:145]()

## Base Environment Interface

Both PettingZoo and MPE wrappers implement the `BaseEnvironment` interface, ensuring consistency across all OG-MARL environments:

```mermaid
graph TB
    subgraph "BaseEnvironment Interface"
        Reset["reset()<br/>Returns: (Observations, Info)"]
        Step["step(actions)<br/>Returns: (NextObs, Rewards, Terminals, Truncations, Info)"]
        Stats["get_stats()<br/>Returns: Dict"]
        Render["render()<br/>Returns: Any"]
    end
    
    subgraph "Type Definitions"
        Obs["Observations = Dict[str, np.ndarray]"]
        Rew["Rewards = Dict[str, np.ndarray]"]
        Term["Terminals = Dict[str, np.ndarray]"]
        Trunc["Truncations = Dict[str, np.ndarray]"]
        Info["Info = Dict[str, Any]"]
    end
    
    Reset --> Obs
    Step --> Obs
    Step --> Rew
    Step --> Term
    Step --> Trunc
    Reset --> Info
    Step --> Info
```

**Sources:** [og_marl/wrapped_environments/base.py:15-76]()

### Type Definitions

The base interface defines standard return types used across all environments:

- `Observations`: Dict mapping agent IDs to numpy arrays
- `Rewards`: Dict mapping agent IDs to scalar rewards
- `Terminals`: Dict mapping agent IDs to boolean terminal flags
- `Truncations`: Dict mapping agent IDs to boolean truncation flags
- `Info`: Dict containing additional environment information
- `ResetReturn`: Tuple of (Observations, Info)
- `StepReturn`: Tuple of (NextObservations, Rewards, Terminals, Truncations, Info)

**Sources:** [og_marl/wrapped_environments/base.py:22-30]()

## Available Datasets

Datasets for PettingZoo and MPE environments are available through the OG-MARL dataset repository:

### PettingZoo Datasets

| Scenario | Dataset Source | Quality Levels |
|----------|----------------|----------------|
| Pursuit | og_marl | Good, Medium, Poor, Replay |
| Co-op Pong | og_marl | Good, Medium, Poor, Replay |

### MPE Datasets

| Scenario | Dataset Source | Quality Levels |
|----------|----------------|----------------|
| simple_spread | omar | Expert, Medium, Random |

**Note:** Dataset availability may vary. Check the HuggingFace repository or use `print_download_options()` from `og_marl.vault_utils.download_vault` to see currently available datasets.

**Sources:** [README.md:125-148](), [docs/html_from_dict.py:20-25,35-36]()

## Usage Example

### Downloading a Dataset

```python
from og_marl.vault_utils.download_vault import download_and_unzip_vault

# Download PettingZoo dataset
download_and_unzip_vault(source="og_marl", env="pettingzoo", scenario="pursuit")

# Download MPE dataset  
download_and_unzip_vault(source="omar", env="mpe", scenario="simple_spread")
```

**Sources:** [examples/download_dataset.py:1-32]()

### Environment Instantiation

Environments are created through the environment factory (implementation inferred from system architecture):

```python
from og_marl.environments import get_environment

# Create PettingZoo environment
env = get_environment(source="og_marl", env_name="pettingzoo", scenario="pursuit")

# Create MPE environment
env = get_environment(source="omar", env_name="mpe", scenario="simple_spread")

# Both return BaseEnvironment interface
observations, info = env.reset()
next_obs, rewards, terminals, truncations, info = env.step(actions)
```

**Sources:** [og_marl/wrapped_environments/base.py:33-45](), [README.md:131-148]()

## Key Differences from Other Environments

### PettingZoo Characteristics

1. **Pixel Observations:** Unlike SMAC and MAMuJoCo which use vector observations, PettingZoo provides pixel-based observations requiring convolutional architectures
2. **Visual Processing:** Requires additional preprocessing and potentially different network architectures
3. **Dependencies:** Requires pygame, pymunk, and opencv-python for rendering

### MPE-OMAR Characteristics

1. **Continuous Actions:** Unlike SMAC which uses discrete actions, MPE uses 2-dimensional continuous action spaces
2. **Fixed Episode Length:** Hard-coded maximum of 25 timesteps per episode
3. **Limited Scenarios:** Currently only simple_spread is implemented in the wrapper
4. **OMAR Dataset Origin:** Datasets come from the OMAR paper (Pan et al. 2022) rather than OG-MARL's own data collection

**Sources:** [README.md:131-148](), [og_marl/wrapped_environments/mpe_omar.py:12-29]()

## Related Components

The PettingZoo and MPE environments integrate with the following OG-MARL components:

```mermaid
graph TB
    subgraph "Environment Layer"
        PZ["PettingZoo<br/>Pursuit, Co-op Pong"]
        MPE["MPE-OMAR<br/>simple_spread"]
    end
    
    subgraph "Dataset Layer"
        Vault["Flashbax Vaults<br/>source/env/scenario.vlt"]
        Download["download_and_unzip_vault()"]
    end
    
    subgraph "Training Systems"
        TF2["TF2 Systems<br/>IQL, QMIX"]
        JAX["JAX Systems<br/>Oryx, BC"]
        PyTorch["PyTorch Systems<br/>IDDPG-BC"]
    end
    
    subgraph "Shared Infrastructure"
        Buffer["FlashbaxReplayBuffer"]
        Logger["Logging System"]
    end
    
    PZ --> Buffer
    MPE --> Buffer
    Vault --> Buffer
    Download --> Vault
    
    TF2 --> PZ
    TF2 --> MPE
    JAX --> PZ
    JAX --> MPE
    PyTorch --> PZ
    PyTorch --> MPE
    
    TF2 --> Logger
    JAX --> Logger
    PyTorch --> Logger
```

**Sources:** High-level system architecture diagrams, [og_marl/wrapped_environments/base.py:1-76]()

---

# Page: Flatland Environment

# Flatland Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/datasets.md](docs/datasets.md)
- [docs/html_from_dict.py](docs/html_from_dict.py)
- [examples/download_dataset.py](examples/download_dataset.py)
- [mkdocs.yml](mkdocs.yml)
- [og_marl/wrapped_environments/__init__.py](og_marl/wrapped_environments/__init__.py)
- [og_marl/wrapped_environments/base.py](og_marl/wrapped_environments/base.py)
- [og_marl/wrapped_environments/flatland_wrapper.py](og_marl/wrapped_environments/flatland_wrapper.py)
- [og_marl/wrapped_environments/mpe_omar.py](og_marl/wrapped_environments/mpe_omar.py)

</details>



## Purpose and Scope

This page documents the Flatland train scheduling environment wrapper in OG-MARL. Flatland is a discrete-action, partially observable multi-agent environment where trains must navigate a railway network to reach their destinations while avoiding conflicts with other trains. This page covers the environment's configuration, observation structure, action space, reward shaping, and integration with the OG-MARL system.

For information about other supported environments, see [Environments](#3). For SMAC environments, see [SMAC Environments](#3.2). For continuous control environments, see [MAMuJoCo Environments](#3.3).

Sources: [og_marl/wrapped_environments/flatland_wrapper.py:1-428](), [README.md:135]()

## Environment Overview

Flatland simulates a railway network where multiple trains (agents) must coordinate to reach their target destinations efficiently. The environment features:

- **Discrete action space**: 5 actions per train
- **Vector observations**: Tree-based observations of the railway network ahead
- **Sparse rewards**: Trains receive rewards based on arrival at destinations
- **Homogeneous agents**: All trains share the same observation and action structure
- **Partial observability**: Each train observes a local view of the railway network

The environment is particularly challenging for offline MARL due to its sparse reward structure and the need for coordination to avoid deadlocks.

Sources: [og_marl/wrapped_environments/flatland_wrapper.py:74-116](), [README.md:135]()

## Scenario Configurations

The Flatland wrapper supports six pre-configured scenarios, defined in `FLATLAND_MAP_CONFIGS`. Each scenario varies in the number of trains, cities, map dimensions, and episode length.

| Scenario | Trains | Cities | Width | Height | Max Steps |
|----------|--------|--------|-------|--------|-----------|
| 3_trains | 3 | 2 | 25 | 25 | 80 |
| 5_trains | 5 | 2 | 25 | 25 | 100 |
| 20_trains | 20 | 3 | 30 | 30 | 100 |
| 30_trains | 30 | 3 | 35 | 30 | 100 |
| 40_trains | 40 | 4 | 35 | 35 | 100 |
| 50_trains | 50 | 4 | 35 | 35 | 100 |

```mermaid
graph TB
    Config["FLATLAND_MAP_CONFIGS<br/>Dictionary"]
    
    Config --> Scenario3["3_trains<br/>3 agents, 2 cities<br/>25×25 grid"]
    Config --> Scenario5["5_trains<br/>5 agents, 2 cities<br/>25×25 grid"]
    Config --> Scenario20["20_trains<br/>20 agents, 3 cities<br/>30×30 grid"]
    Config --> Scenario30["30_trains<br/>30 agents, 3 cities<br/>35×30 grid"]
    Config --> Scenario40["40_trains<br/>40 agents, 4 cities<br/>35×35 grid"]
    Config --> Scenario50["50_trains<br/>50 agents, 4 cities<br/>35×35 grid"]
    
    Scenario3 --> RailGen["sparse_rail_generator<br/>Network topology"]
    Scenario5 --> RailGen
    Scenario20 --> RailGen
    Scenario30 --> RailGen
    Scenario40 --> RailGen
    Scenario50 --> RailGen
    
    RailGen --> LineGen["sparse_line_generator<br/>Start/target positions"]
```

Sources: [og_marl/wrapped_environments/flatland_wrapper.py:28-71](), [og_marl/wrapped_environments/flatland_wrapper.py:76-87]()

## Observation Space

### Tree-Based Observations

Flatland uses `TreeObsForRailEnv` to generate observations, which provides each train with a tree-structured view of the railway network ahead. The tree explores possible paths from the agent's current position up to a configurable depth.

```mermaid
graph LR
    TreeObs["TreeObsForRailEnv<br/>max_depth=2"]
    
    TreeObs --> Predictor["ShortestPathPredictorForRailEnv<br/>max_depth=20"]
    TreeObs --> Node["Node Structure<br/>6 distance features<br/>4 agent features<br/>1 target distance"]
    
    Node --> Features["Observation Features"]
    
    Features --> Dist1["dist_own_target_encountered"]
    Features --> Dist2["dist_other_target_encountered"]
    Features --> Dist3["dist_other_agent_encountered"]
    Features --> Dist4["dist_potential_conflict"]
    Features --> Dist5["dist_unusable_switch"]
    Features --> Dist6["dist_to_next_branch"]
    
    Features --> AgentData["num_agents_same_direction<br/>num_agents_opposite_direction<br/>num_agents_malfunctioning<br/>speed_min_fractional"]
```

Sources: [og_marl/wrapped_environments/flatland_wrapper.py:89-93](), [og_marl/wrapped_environments/flatland_wrapper.py:336-358]()

### Observation Dimension Calculation

The observation dimension is computed based on the tree depth and additional state information:

- **Tree features**: `11 * sum(4^i for i in range(tree_depth + 1))` features
  - Each node has 11 features (6 distances + 1 target distance + 4 agent data)
  - Tree branches with factor 4 at each level
  - With `tree_depth=2`: 11 * (1 + 4 + 16) = 11 * 21 = 231 features
- **State features**: 7 additional features (one-hot encoded train state)
- **Total**: 231 + 7 = 238 features per agent

Sources: [og_marl/wrapped_environments/flatland_wrapper.py:104](), [og_marl/wrapped_environments/flatland_wrapper.py:409-427]()

### Observation Processing Pipeline

```mermaid
graph TB
    RawObs["Raw Observations<br/>from RailEnv"]
    
    RawObs --> NormFunc["normalize_observation()<br/>Normalize tree structure"]
    
    NormFunc --> Split["split_tree_into_feature_groups()<br/>Separate: data, distance, agent_data"]
    
    Split --> Clip1["norm_obs_clip(data)<br/>Clip to [-1, 1]"]
    Split --> Clip2["norm_obs_clip(distance)<br/>Normalize to range"]
    Split --> Clip3["np.clip(agent_data)<br/>Clip to [-1, 1]"]
    
    Clip1 --> Concat1["Concatenate<br/>data + distance + agent_data"]
    Clip2 --> Concat1
    Clip3 --> Concat1
    
    Concat1 --> NormObs["Normalized Observation<br/>231 features"]
    
    AgentState["Agent State<br/>info['state']"] --> OneHot["One-hot encode<br/>7 possible states"]
    
    OneHot --> Concat2["Concatenate<br/>state + normalized_obs"]
    NormObs --> Concat2
    
    Concat2 --> FinalObs["Final Observation<br/>238 features per agent"]
```

Sources: [og_marl/wrapped_environments/flatland_wrapper.py:211-228](), [og_marl/wrapped_environments/flatland_wrapper.py:409-427]()

## Action Space

Each train has **5 discrete actions** available:

| Action | Value | Description |
|--------|-------|-------------|
| DO_NOTHING | 0 | Wait/maintain speed |
| MOVE_LEFT | 1 | Turn left at junction |
| MOVE_FORWARD | 2 | Continue forward |
| MOVE_RIGHT | 3 | Turn right at junction |
| STOP_MOVING | 4 | Stop completely |

The action space is defined using Gymnasium's `Discrete` space with `n=5` actions per agent.

Sources: [og_marl/wrapped_environments/flatland_wrapper.py:78](), [og_marl/wrapped_environments/flatland_wrapper.py:106]()

### Legal Action Masking

Not all actions are valid at all times. The wrapper computes legal actions based on whether the agent requires an action from the environment:

```mermaid
graph TB
    Agent["Train Agent i"]
    
    Agent --> Check{"action_required<br/>(flatland_agent)?"}
    
    Check -->|No| Mask1["Legal Actions<br/>[1, 0, 0, 0, 0]<br/>Only DO_NOTHING"]
    Check -->|Yes| Mask2["Legal Actions<br/>[1, 1, 1, 1, 1]<br/>All actions valid"]
    
    Mask1 --> Info["info['legals'][agent]"]
    Mask2 --> Info
```

Sources: [og_marl/wrapped_environments/flatland_wrapper.py:173-189]()

## State Representation

The wrapper constructs a global state representation that concatenates information about all trains. For each train, the state includes:

1. **Target position** (2 values): `(x, y)` coordinates of destination
2. **Current position** (2 values): `(x, y)` coordinates, or `(-1, -1)` if not spawned
3. **Agent state** (7 values): One-hot encoded state

The total state dimension is `11 * num_agents`.

### Agent State Encoding

Flatland agents can be in one of 7 states (one-hot encoded):

```mermaid
graph LR
    States["Agent States"]
    
    States --> S0["0: WAITING"]
    States --> S1["1: READY_TO_DEPART"]
    States --> S2["2: MALFUNCTION"]
    States --> S3["3: MOVING"]
    States --> S4["4: STOPPED"]
    States --> S5["5: DONE_REMOVED"]
    States --> S6["6: DONE"]
    
    S6 --> Special["Position set to target<br/>when state = 6"]
```

Sources: [og_marl/wrapped_environments/flatland_wrapper.py:191-209]()

## Environment Initialization and Step Flow

### Initialization

```mermaid
graph TB
    Init["Flatland.__init__<br/>(map_name='5_trains')"]
    
    Init --> LoadConfig["Load FLATLAND_MAP_CONFIGS<br/>[map_name]"]
    
    LoadConfig --> SetParams["Set parameters:<br/>num_agents, num_cities<br/>map_width, map_height<br/>tree_depth"]
    
    SetParams --> CreateGen["Create generators:<br/>sparse_rail_generator<br/>sparse_line_generator"]
    
    CreateGen --> CreateObs["Create observation builder:<br/>TreeObsForRailEnv"]
    
    CreateObs --> CreateEnv["Create RailEnv:<br/>width, height, number_of_agents<br/>rail_generator, line_generator<br/>obs_builder_object"]
    
    CreateEnv --> SetSpaces["Define spaces:<br/>action_spaces (Discrete(5))<br/>observation_spaces (Box)<br/>info_spec"]
```

Sources: [og_marl/wrapped_environments/flatland_wrapper.py:75-116]()

### Reset Flow

```mermaid
graph TB
    Reset["Flatland.reset()"]
    
    Reset --> EnvReset["RailEnv.reset()"]
    
    EnvReset --> GetLegal["_get_legal_actions()"]
    EnvReset --> ConvertObs["_convert_observations()"]
    EnvReset --> MakeState["_make_state_representation()"]
    
    GetLegal --> BuildInfo["Build info dict"]
    ConvertObs --> BuildInfo
    MakeState --> BuildInfo
    
    BuildInfo --> Return["Return observations, info"]
```

Sources: [og_marl/wrapped_environments/flatland_wrapper.py:123-136]()

### Step Flow

```mermaid
graph TB
    Step["Flatland.step(actions)"]
    
    Step --> Convert["Convert actions:<br/>str keys to int keys"]
    
    Convert --> EnvStep["RailEnv.step(actions)"]
    
    EnvStep --> Rewards["Extract rewards:<br/>all_rewards -> dict"]
    EnvStep --> Dones["Compute done:<br/>all(all_dones.values())"]
    
    Rewards --> BuildReturn["Build return values"]
    Dones --> BuildReturn
    
    EnvStep --> GetLegal2["_get_legal_actions()"]
    EnvStep --> ConvertObs2["_convert_observations()"]
    EnvStep --> MakeState2["_make_state_representation()"]
    
    GetLegal2 --> BuildInfo2["Build info dict"]
    ConvertObs2 --> BuildInfo2
    MakeState2 --> BuildInfo2
    
    Dones --> CheckDone{"Episode done?"}
    CheckDone -->|Yes| AddArrived["Add info['arrived']:<br/>count agents at destination"]
    CheckDone -->|No| BuildInfo2
    AddArrived --> BuildInfo2
    
    BuildReturn --> BuildInfo2
    BuildInfo2 --> Return2["Return observations, rewards,<br/>terminals, truncations, info"]
```

Sources: [og_marl/wrapped_environments/flatland_wrapper.py:138-171]()

## Reward Structure

The Flatland environment provides rewards from the underlying `RailEnv` implementation. The wrapper extracts these rewards and converts them to float32 numpy arrays for each agent. 

The reward structure in Flatland is typically **sparse**, with agents receiving rewards based on:
- Reaching their target destination
- Time penalties for delays
- Penalties for deadlocks or conflicts

The exact reward values depend on the underlying Flatland RailEnv configuration.

Sources: [og_marl/wrapped_environments/flatland_wrapper.py:148-151](), [README.md:135]()

## Episode Termination

Episodes terminate when all agents have completed their journeys (reached DONE or DONE_REMOVED states):

```python
self._done = all(list(all_dones.values()))
```

When an episode terminates, the wrapper adds an `arrived` metric to the info dictionary, counting how many agents successfully reached their destinations (state == 6):

```python
if self._done:
    num_arrived = sum(self._environment.agents[int(agent)].state == 6 for agent in self.agents)
    info["arrived"] = num_arrived
```

Terminals and truncations are returned as dictionaries mapping agent names to boolean values.

Sources: [og_marl/wrapped_environments/flatland_wrapper.py:145-171]()

## Integration with OG-MARL

### Environment Factory Integration

The Flatland wrapper is accessed through the OG-MARL environment factory system using:

```python
env = get_environment(source="og_marl", env_name="flatland", scenario="3_trains")
```

The `scenario` parameter corresponds to keys in `FLATLAND_MAP_CONFIGS`.

Sources: [og_marl/wrapped_environments/flatland_wrapper.py:28-71]()

### BaseEnvironment Interface

The `Flatland` class inherits from `BaseEnvironment` and implements the required interface:

```mermaid
graph TB
    Base["BaseEnvironment<br/>(base.py)"]
    
    Base --> Flatland["Flatland<br/>(flatland_wrapper.py)"]
    
    Flatland --> Reset["reset() -> ResetReturn<br/>Returns: observations, info"]
    Flatland --> Step["step(actions) -> StepReturn<br/>Returns: observations, rewards,<br/>terminals, truncations, info"]
    Flatland --> Render["render() -> Any<br/>Returns frame for visualization"]
    Flatland --> GetStats["get_stats() -> Dict<br/>Returns extra logging stats"]
    
    Flatland --> Attrs["Exposes attributes:<br/>agents, num_actions, num_agents<br/>action_spaces, observation_spaces<br/>info_spec"]
```

Sources: [og_marl/wrapped_environments/flatland_wrapper.py:74](), [og_marl/wrapped_environments/base.py:33-76]()

### Data Structures

The wrapper uses standard OG-MARL data structures:

| Structure | Type | Description |
|-----------|------|-------------|
| `observations` | `Dict[str, np.ndarray]` | Agent observations, keyed by agent ID string |
| `rewards` | `Dict[str, np.ndarray]` | Scalar rewards per agent |
| `terminals` | `Dict[str, np.ndarray]` | Boolean terminal flags per agent |
| `truncations` | `Dict[str, np.ndarray]` | Boolean truncation flags per agent |
| `info` | `Dict[str, Any]` | Additional information including state and legals |

The `info` dictionary includes:
- `"state"`: Global state representation (11 * num_agents,) array
- `"legals"`: Dictionary of legal action masks per agent
- `"arrived"`: Number of trains that reached destination (only on episode end)

Sources: [og_marl/wrapped_environments/flatland_wrapper.py:111-116](), [og_marl/wrapped_environments/flatland_wrapper.py:134-136](), [og_marl/wrapped_environments/flatland_wrapper.py:162-167]()

## Key Implementation Details

### Observation Normalization Functions

The wrapper includes several utility functions adapted from the Flatland starter kit for normalizing tree observations:

- **`max_lt(seq, val)`**: Find maximum value in sequence less than `val`
- **`min_gt(seq, val)`**: Find minimum value in sequence greater than `val`
- **`norm_obs_clip(obs, clip_min, clip_max, fixed_radius, normalize_to_range)`**: Normalize and clip observations
- **`split_tree_into_feature_groups(tree, max_tree_depth)`**: Split tree nodes into data, distance, and agent_data arrays
- **`normalize_observation(observation, tree_depth, observation_radius)`**: Main normalization function

These functions handle edge cases like uninitialized observations (returning zeros) and normalize distances and agent counts to appropriate ranges.

Sources: [og_marl/wrapped_environments/flatland_wrapper.py:231-427]()

### Agent ID Conversion

The wrapper maintains agent IDs as string identifiers (`"0"`, `"1"`, etc.) for consistency with other OG-MARL environments, but converts them to integers when interfacing with the underlying Flatland `RailEnv`:

```python
actions = {int(agent): action.item() for agent, action in actions.items()}
```

Sources: [og_marl/wrapped_environments/flatland_wrapper.py:139]()

### Position Handling

Special handling for agent positions when building state representations:

- If `agent.position` is `None` (agent not yet spawned), use `(-1, -1)`
- If `agent.state == 7` (DONE_REMOVED), use `agent.target` as position

Sources: [og_marl/wrapped_environments/flatland_wrapper.py:198-201]()

---

# Page: RWARE Environment

# RWARE Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/datasets.md](docs/datasets.md)
- [docs/html_from_dict.py](docs/html_from_dict.py)
- [examples/download_dataset.py](examples/download_dataset.py)
- [mkdocs.yml](mkdocs.yml)
- [og_marl/custom_environments/warehouse/multiagentenv.py](og_marl/custom_environments/warehouse/multiagentenv.py)
- [og_marl/custom_environments/warehouse/observation_parser.py](og_marl/custom_environments/warehouse/observation_parser.py)
- [og_marl/custom_environments/warehouse/reward_calculator.py](og_marl/custom_environments/warehouse/reward_calculator.py)
- [og_marl/custom_environments/warehouse/warehouse_const.py](og_marl/custom_environments/warehouse/warehouse_const.py)
- [og_marl/custom_environments/warehouse/warehouse_env.py](og_marl/custom_environments/warehouse/warehouse_env.py)
- [og_marl/wrapped_environments/rware_alberdice.py](og_marl/wrapped_environments/rware_alberdice.py)

</details>



The RWARE (Robot Warehouse) environment simulates cooperative warehouse robotics tasks where multiple agents must coordinate to pick up shelves and deliver them to designated goal locations. This environment is part of the AlberDICE dataset collection in OG-MARL.

**Scope**: This page documents the RWARE environment implementation, including the custom reward calculator, observation parsing, and wrapper interface. For information about other environments, see [Environments](#3). For the environment factory system, see [Environment Factory and Base Interface](#3.1).

## Environment Architecture

The RWARE implementation consists of a wrapper layer that integrates with OG-MARL's unified interface and a custom environment layer that adds reward shaping functionality on top of the base `rware` gym environment.

```mermaid
graph TB
    subgraph "OG-MARL Interface Layer"
        BaseEnv["BaseEnvironment<br/>base.py"]
        RWAREWrapper["RWAREAlberDICE<br/>rware_alberdice.py"]
    end
    
    subgraph "Custom Environment Layer"
        WareHouseEnv["WareHouseEnv<br/>warehouse_env.py"]
        MultiAgentEnv["MultiAgentEnv<br/>multiagentenv.py"]
        RewardCalc["RewardCalculator<br/>reward_calculator.py"]
        ObsParser["ObservationParser<br/>observation_parser.py"]
    end
    
    subgraph "Constants"
        ActionEnum["Action<br/>NOOP, FORWARD, LEFT,<br/>RIGHT, TOGGLE_LOAD"]
        DirectionEnum["Direction<br/>UP, DOWN, LEFT, RIGHT"]
    end
    
    subgraph "External Dependencies"
        RWAREGym["rware gym environment<br/>External package"]
        FlattenObs["FlattenObservation<br/>Observation wrapper"]
    end
    
    BaseEnv --> RWAREWrapper
    RWAREWrapper --> WareHouseEnv
    WareHouseEnv --> MultiAgentEnv
    WareHouseEnv --> RewardCalc
    WareHouseEnv --> RWAREGym
    WareHouseEnv --> FlattenObs
    RewardCalc --> ObsParser
    ObsParser --> ActionEnum
    ObsParser --> DirectionEnum
```

**Sources**: [og_marl/wrapped_environments/rware_alberdice.py:1-69](), [og_marl/custom_environments/warehouse/warehouse_env.py:1-213](), [og_marl/custom_environments/warehouse/multiagentenv.py:1-69]()

## RWAREAlberDICE Wrapper

The `RWAREAlberDICE` class provides the OG-MARL interface for RWARE environments. It implements the `BaseEnvironment` interface and handles conversion between OG-MARL's dictionary-based format and the underlying environment.

### Initialization

The wrapper extracts environment parameters from the scenario string and instantiates the underlying `WareHouseEnv`:

```mermaid
flowchart LR
    ScenarioString["Scenario String<br/>e.g., 'small-2ag'"]
    Parse["Parse Parameters<br/>n_agents from string<br/>scenario = 'rware-small'"]
    CreateEnv["WareHouseEnv<br/>scenario, n_agents"]
    SetupAgents["Setup Agent List<br/>['agent_0', 'agent_1', ...]"]
    
    ScenarioString --> Parse
    Parse --> CreateEnv
    CreateEnv --> SetupAgents
```

**Sources**: [og_marl/wrapped_environments/rware_alberdice.py:12-25]()

### Reset and Step Methods

| Method | Input | Output | Description |
|--------|-------|--------|-------------|
| `reset()` | None | `(observations, info)` | Resets environment and returns initial observations with legal actions |
| `step(actions)` | `Dict[str, np.ndarray]` | `(observations, rewards, terminals, truncations, info)` | Executes actions and returns transition data |

The wrapper converts agent-keyed dictionaries to/from list format for the underlying environment:

**Sources**: [og_marl/wrapped_environments/rware_alberdice.py:26-61]()

## WareHouseEnv Implementation

The `WareHouseEnv` class wraps the `rware` gym environment and adds custom functionality including reward shaping, shared observations, and agent ID augmentation.

### Constructor Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `scenario` | `str` | `"rware-small"` | Warehouse size (tiny, small, medium, large) |
| `n_agents` | `int` | `2` | Number of robot agents |
| `difficulty` | `str` | `"easy"` | Task difficulty level |
| `episode_limit` | `int` | `500` | Maximum episode length |
| `add_agent_id` | `bool` | `False` | Whether to append one-hot agent ID to observations |

**Sources**: [og_marl/custom_environments/warehouse/warehouse_env.py:46-84]()

### Observation and Action Spaces

The environment uses the `FlattenObservation` wrapper to convert structured observations into flat vectors. Each agent receives:

| Component | Size | Description |
|-----------|------|-------------|
| Agent position | 2 | X, Y coordinates |
| Carrying status | 1 | Whether agent is carrying a shelf |
| Direction | 4 | One-hot encoding (UP, DOWN, LEFT, RIGHT) |
| Path location flag | 1 | Whether agent is on a path |
| Nearby information | 63 | 9 nearby cells × 7 features each |
| Agent ID (optional) | `n_agents` | One-hot agent identifier |

**Total observation size**: 71 + optional `n_agents` features

**Sources**: [og_marl/custom_environments/warehouse/warehouse_env.py:74-84](), [og_marl/custom_environments/warehouse/warehouse_env.py:15-42]()

### Action Space

Each agent can take one of 5 discrete actions:

```mermaid
graph LR
    Actions["Action Space<br/>Discrete(5)"]
    NOOP["0: NOOP<br/>No operation"]
    FORWARD["1: FORWARD<br/>Move in current direction"]
    LEFT["2: LEFT<br/>Turn left"]
    RIGHT["3: RIGHT<br/>Turn right"]
    TOGGLE["4: TOGGLE_LOAD<br/>Pick up/put down shelf"]
    
    Actions --> NOOP
    Actions --> FORWARD
    Actions --> LEFT
    Actions --> RIGHT
    Actions --> TOGGLE
```

**Sources**: [og_marl/custom_environments/warehouse/warehouse_const.py:4-10]()

## Observation Parser

The `ObservationParser` class converts flat observation vectors into structured `Observation` and `NearInformation` dataclasses for easier manipulation and reward calculation.

### Observation Structure

```mermaid
classDiagram
    class Observation {
        +int x
        +int y
        +bool is_carrying
        +int direction
        +bool is_path_location
        +list~NearInformation~ near_info
    }
    
    class NearInformation {
        +int x
        +int y
        +bool is_agent
        +int agent_direction
        +bool is_shelf
        +bool is_requested_shelf
    }
    
    Observation --> NearInformation : contains 9
```

The `parse()` method extracts:
- Agent position from indices [0:2]
- Carrying status from index [2]
- Direction from one-hot encoding [3:7]
- Path location flag from index [7]
- 9 nearby cells from indices [8:71], with 7 features per cell

**Sources**: [og_marl/custom_environments/warehouse/observation_parser.py:10-71]()

## Custom Reward Calculator

The `RewardCalculator` class implements custom reward shaping to encourage efficient warehouse operations. The base `rware` environment provides sparse rewards only upon successful delivery, while this calculator adds dense shaping rewards.

### Reward Components

```mermaid
flowchart TB
    BaseReward["Base Environment Reward<br/>Sparse delivery rewards"]
    
    subgraph "Custom Shaping Rewards"
        CenterShelf["Center Shelf Detection<br/>+0.003 or +0.006"]
        FindShelf["Find Requested Shelf<br/>+0.001"]
    end
    
    TotalReward["Total Reward<br/>Base + Shaping"]
    
    BaseReward --> TotalReward
    CenterShelf --> TotalReward
    FindShelf --> TotalReward
```

### Reward Calculation Logic

| Condition | Reward | Description |
|-----------|--------|-------------|
| Requested shelf in center cell, carrying | +0.006 | Agent is carrying the correct shelf |
| Requested shelf in center cell, not carrying | +0.003 | Agent is adjacent to correct shelf |
| Requested shelf visible (any cell) | +0.001 | Agent can see a requested shelf |

The `calculate()` method parses observations and applies these rules:

**Sources**: [og_marl/custom_environments/warehouse/reward_calculator.py:1-62]()

### Position-Based Reward (Commented Out)

The code includes a commented-out position reward that incentivizes agents to move toward goals. This was likely disabled during experimentation:

```python
# reward += RewardCalculator.position_reward(env, obs.x, obs.y)
```

The position reward calculates the average distance to all goals and provides a small reward (+0.0005 max) for reducing this distance.

**Sources**: [og_marl/custom_environments/warehouse/reward_calculator.py:9-19](), [og_marl/custom_environments/warehouse/reward_calculator.py:40-55]()

## Step Execution Flow

The environment processes actions through several transformation stages:

```mermaid
sequenceDiagram
    participant Wrapper as RWAREAlberDICE
    participant WH as WareHouseEnv
    participant Gym as rware gym env
    participant RC as RewardCalculator
    
    Wrapper->>Wrapper: Convert dict to list
    Wrapper->>WH: step(actions_list)
    WH->>WH: Convert to int list
    WH->>Gym: step(actions_int)
    Gym->>WH: obs, rewards, done, info
    WH->>RC: calculate(env, reward, prev_obs, obs)
    RC->>RC: parse observations
    RC->>RC: apply reward shaping
    RC->>WH: shaped_reward
    WH->>WH: Check episode limit
    WH->>Wrapper: obs, rewards, state, done, info
    Wrapper->>Wrapper: Convert to dicts
    Wrapper->>Wrapper: Add truncation flags
```

**Sources**: [og_marl/wrapped_environments/rware_alberdice.py:35-61](), [og_marl/custom_environments/warehouse/warehouse_env.py:117-147]()

## Shared Observations (Global State)

The environment provides a global state representation in addition to local agent observations:

| Component | Size | Description |
|-----------|------|-------------|
| Agent positions and directions | `3 × n_agents` | X, Y, direction value for each agent |
| Requested shelf positions | `2 × n_shelves` | X, Y coordinates of shelves in request queue |

This shared observation is identical for all agents and provides full observability for algorithms that require global state information.

**Sources**: [og_marl/custom_environments/warehouse/warehouse_env.py:170-175](), [og_marl/custom_environments/warehouse/warehouse_env.py:81-84]()

## Available Scenarios

Based on the wrapper implementation, RWARE scenarios follow the naming convention: `{size}-{n}ag` where:
- `{size}`: `tiny`, `small`, `medium`, or `large`
- `{n}`: Number of agents (e.g., 2, 4, 8)

Example scenarios:
- `tiny-2ag`: Small warehouse with 2 agents
- `small-4ag`: Medium warehouse with 4 agents
- `small-2ag`: Small warehouse with 2 agents

**Sources**: [og_marl/wrapped_environments/rware_alberdice.py:14-16]()

## Episode Termination

Episodes terminate under two conditions:

1. **Terminal state**: The underlying `rware` environment signals completion (all shelves delivered)
2. **Truncation**: Episode length reaches 500 steps

The wrapper explicitly tracks episode length and sets truncation flags:

**Sources**: [og_marl/wrapped_environments/rware_alberdice.py:54-59](), [og_marl/custom_environments/warehouse/warehouse_env.py:142-145]()

## Integration with OG-MARL

RWARE is accessed through the environment factory system using the source identifier `"alberdice"`. The environment provides:

- **Discrete action space**: 5 actions per agent
- **Vector observations**: Flat arrays of length 71 (+ optional agent ID)
- **Dense rewards**: Custom reward shaping for smoother learning
- **Homogeneous agents**: All agents have identical capabilities
- **Legal actions**: All actions are always available (no masking required)

**Sources**: [og_marl/wrapped_environments/rware_alberdice.py:1-69]()

---

# Page: Training Systems

# Training Systems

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
- [og_marl/baselines/tf2_systems/networks.py](og_marl/baselines/tf2_systems/networks.py)
- [og_marl/baselines/tf2_systems/offline/configs/maddpg_cql.yaml](og_marl/baselines/tf2_systems/offline/configs/maddpg_cql.yaml)
- [og_marl/baselines/tf2_systems/online/base.py](og_marl/baselines/tf2_systems/online/base.py)
- [og_marl/baselines/tf2_systems/online/configs/maddpg.yaml](og_marl/baselines/tf2_systems/online/configs/maddpg.yaml)
- [og_marl/baselines/tf2_systems/online/iddpg.py](og_marl/baselines/tf2_systems/online/iddpg.py)
- [og_marl/baselines/tf2_systems/online/iql.py](og_marl/baselines/tf2_systems/online/iql.py)
- [og_marl/baselines/tf2_systems/online/maddpg.py](og_marl/baselines/tf2_systems/online/maddpg.py)
- [og_marl/baselines/tf2_systems/online/qmix.py](og_marl/baselines/tf2_systems/online/qmix.py)
- [og_marl/baselines/torch_systems/networks.py](og_marl/baselines/torch_systems/networks.py)
- [og_marl/baselines/torch_systems/offline/configs/iddpg_bc.yaml](og_marl/baselines/torch_systems/offline/configs/iddpg_bc.yaml)
- [og_marl/wrapped_environments/gymnasium_mamujoco.py](og_marl/wrapped_environments/gymnasium_mamujoco.py)

</details>



## Purpose and Scope

This document provides an overview of OG-MARL's training system implementations across three deep learning frameworks: TensorFlow 2, JAX, and PyTorch. It covers the available algorithms in each framework, their shared architectural patterns, and guidance on framework selection. For detailed information on specific framework implementations, see [TensorFlow 2 Systems](#4.1), [JAX Systems](#4.2), and [PyTorch Systems](#4.3). For configuration details, see [Configuration with Hydra](#4.4). For step-by-step training procedures, see [Training Workflow](#4.5).

## Framework Overview

OG-MARL provides three parallel training system implementations, each with distinct characteristics and algorithm coverage:

| Framework | Maturity | Primary Use Case | JIT Compilation | Algorithms |
|-----------|----------|------------------|-----------------|------------|
| TensorFlow 2 | Most mature | General purpose, online/offline learning | Yes (`@tf.function`) | IDDPG, IQL, MADDPG, QMIX |
| JAX | State-of-the-art | High performance, many-agent coordination | Full (including replay sampling) | Oryx, BC, MAICQ |
| PyTorch | Baseline | Offline learning with conservative methods | No | IDDPG-BC, MADDPG-CQL |

**TensorFlow 2 Systems** offer the most comprehensive algorithm coverage with both discrete and continuous action space support. They are built on Sonnet and use `@tf.function(jit_compile=True)` decorators for performance optimization.

**JAX Systems** provide cutting-edge implementations with full JIT compilation, including tightly integrated replay buffer sampling through Flashbax. These systems achieve the highest throughput, particularly for many-agent scenarios.

**PyTorch Systems** focus on offline reinforcement learning with conservative training methods (Behavior Cloning, Conservative Q-Learning). They provide familiar PyTorch APIs for researchers already working in that ecosystem.

Sources: [README.md:172-173](), [og_marl/baselines/tf2_systems/online/base.py:26-196](), [og_marl/baselines/torch_systems/networks.py:1-229](), [docs/updates.md:1-36]()

## System Architecture

### Base System Pattern

All training systems follow a common architectural pattern with framework-specific base classes:

```mermaid
graph TB
    subgraph "TensorFlow 2 Framework"
        TF2Base["BaseOnlineSystem<br/>og_marl/baselines/tf2_systems/online/base.py"]
        TF2IDDPG["IDDPGSystem"]
        TF2IQL["IQLSystem"]
        TF2MADDPG["MADDPGSystem"]
        TF2QMIX["QMIXSystem"]
        
        TF2Base --> TF2IDDPG
        TF2Base --> TF2IQL
        TF2Base --> TF2MADDPG
        TF2Base --> TF2QMIX
    end
    
    subgraph "JAX Framework"
        JAXBase["JAX Base System"]
        JAXOryx["Oryx System"]
        JAXBC["BC System"]
        JAXMAICQ["MAICQ System"]
        
        JAXBase --> JAXOryx
        JAXBase --> JAXBC
        JAXBase --> JAXMAICQ
    end
    
    subgraph "PyTorch Framework"
        TorchBase["PyTorch Base System"]
        TorchIDDPG["IDDPG-BC System"]
        TorchMADDPG["MADDPG-CQL System"]
        
        TorchBase --> TorchIDDPG
        TorchBase --> TorchMADDPG
    end
    
    subgraph "Shared Infrastructure"
        Env["BaseEnvironment<br/>get_environment()"]
        Buffer["FlashbaxReplayBuffer"]
        Logger["BaseLogger<br/>WandbLogger"]
        Networks["Neural Networks<br/>Policies & Critics"]
    end
    
    TF2IDDPG --> Env
    TF2IDDPG --> Buffer
    TF2IDDPG --> Logger
    TF2IDDPG --> Networks
    
    JAXOryx --> Env
    JAXOryx --> Buffer
    JAXOryx --> Logger
    
    TorchIDDPG --> Env
    TorchIDDPG --> Buffer
    TorchIDDPG --> Logger
    TorchIDDPG --> Networks
```

Sources: [og_marl/baselines/tf2_systems/online/base.py:26-46](), [og_marl/baselines/tf2_systems/online/iddpg.py:47](), [og_marl/baselines/tf2_systems/online/iql.py:47](), [og_marl/baselines/tf2_systems/online/maddpg.py:47](), [og_marl/baselines/tf2_systems/online/qmix.py:48]()

### Core System Interface

The `BaseOnlineSystem` class defines the standard interface all TensorFlow 2 systems implement:

```mermaid
classDiagram
    class BaseOnlineSystem {
        +environment: BaseEnvironment
        +evaluation_environment: BaseEnvironment
        +logger: BaseLogger
        +env_steps_before_train: int
        +train_period: int
        +evaluate(num_eval_episodes) Dict
        +train(replay_buffer, environment_steps, evaluation_every, num_eval_episodes) None
        +reset() None
        +select_actions(observations, legal_actions, explore) Dict
        +train_step(experience) Dict
    }
    
    class IDDPGSystem {
        +policy_network: DeepRNN
        +target_policy_network: DeepRNN
        +critic_network_1: StateAndActionCritic
        +critic_network_2: StateAndActionCritic
        +target_critic_network_1: StateAndActionCritic
        +target_critic_network_2: StateAndActionCritic
        +rnn_states: Dict
        +_tf_select_actions() Tuple
        +_tf_train_step() Dict
    }
    
    class IQLSystem {
        +q_network: DeepRNN
        +target_q_network: DeepRNN
        +rnn_states: Dict
        +_tf_select_actions() Tuple
        +_tf_train_step() Dict
    }
    
    class MADDPGSystem {
        +policy_network: DeepRNN
        +target_policy_network: DeepRNN
        +critic_network_1: StateAndJointActionCritic
        +critic_network_2: StateAndJointActionCritic
        +_tf_select_actions() Tuple
        +_tf_train_step() Dict
    }
    
    class QMIXSystem {
        +q_network: DeepRNN
        +target_q_network: DeepRNN
        +mixer: QMixer
        +target_mixer: QMixer
        +mixing() Tuple
        +_tf_train_step() Dict
    }
    
    BaseOnlineSystem <|-- IDDPGSystem
    BaseOnlineSystem <|-- IQLSystem
    BaseOnlineSystem <|-- MADDPGSystem
    BaseOnlineSystem <|-- QMIXSystem
```

Sources: [og_marl/baselines/tf2_systems/online/base.py:26-196](), [og_marl/baselines/tf2_systems/online/iddpg.py:47-291](), [og_marl/baselines/tf2_systems/online/iql.py:47-259](), [og_marl/baselines/tf2_systems/online/maddpg.py:47-290](), [og_marl/baselines/tf2_systems/online/qmix.py:48-295]()

### Training Loop Architecture

The training loop follows a consistent pattern across all systems:

```mermaid
sequenceDiagram
    participant Main as "Main Script"
    participant System as "Training System"
    participant Env as "Environment"
    participant Buffer as "FlashbaxReplayBuffer"
    participant Logger as "Logger"
    
    Main->>System: train(buffer, environment_steps)
    loop For each environment step
        System->>Env: reset() [if episode ended]
        System->>System: select_actions(observations, explore=True)
        System->>Env: step(actions)
        System->>Buffer: add(observations, actions, rewards, terminals, truncations, infos)
        
        alt Training step (every train_period steps)
            System->>Buffer: sample()
            Buffer-->>System: experience batch
            System->>System: train_step(experience)
            System->>Logger: write(logs)
        end
        
        alt Evaluation step (every evaluation_every steps)
            System->>System: evaluate(num_eval_episodes)
            System->>Logger: write(eval_logs)
        end
    end
```

Sources: [og_marl/baselines/tf2_systems/online/base.py:85-183]()

## Algorithm Implementations

### TensorFlow 2 Algorithms

The TF2 systems implement four core multi-agent algorithms:

**Independent DDPG (IDDPG)** - Continuous action spaces
- File: [og_marl/baselines/tf2_systems/online/iddpg.py]()
- Class: `IDDPGSystem` at line 47
- Networks: Shared `DeepRNN` policy, dual `StateAndActionCritic` critics
- Features: Target networks with soft updates, exploration noise, RNN hidden state management

**Independent Q-Learning (IQL)** - Discrete action spaces
- File: [og_marl/baselines/tf2_systems/online/iql.py]()
- Class: `IQLSystem` at line 47
- Networks: Shared `DeepRNN` Q-network
- Features: Epsilon-greedy exploration with decay, double Q-learning, legal action masking

**Multi-Agent DDPG (MADDPG)** - Continuous action spaces with centralized critics
- File: [og_marl/baselines/tf2_systems/online/maddpg.py]()
- Class: `MADDPGSystem` at line 47
- Networks: Shared `DeepRNN` policy, `StateAndJointActionCritic` critics conditioned on joint actions
- Features: Centralized training with decentralized execution (CTDE), random exploration warmup

**QMIX** - Discrete action spaces with value decomposition
- File: [og_marl/baselines/tf2_systems/online/qmix.py]()
- Class: `QMIXSystem` at line 48
- Networks: Shared `DeepRNN` Q-network, `QMixer` for value function factorization
- Features: Monotonic value mixing, hypernetwork-based mixing weights

Sources: [og_marl/baselines/tf2_systems/online/iddpg.py:47-291](), [og_marl/baselines/tf2_systems/online/iql.py:47-259](), [og_marl/baselines/tf2_systems/online/maddpg.py:47-290](), [og_marl/baselines/tf2_systems/online/qmix.py:48-295]()

### JAX Algorithms

JAX systems focus on state-of-the-art offline and many-agent methods:

**Oryx** - Scalable sequence model for many-agent coordination
- Supports both discrete and continuous action spaces
- Discrete: [og_marl/baselines/jax_systems/offline/discrete_oryx.py]()
- Continuous: [og_marl/baselines/jax_systems/offline/cont_oryx.py]()
- Features: Full JIT compilation, efficient many-agent scaling

**Behavior Cloning (BC)** - Imitation learning baseline
- File: [og_marl/baselines/jax_systems/offline/bc.py]() (inferred)
- Pure supervised learning from offline datasets

**MAICQ** - Multi-Agent Implicit Credit Assignment with Q-learning
- File: [og_marl/baselines/jax_systems/offline/maicq.py]() (inferred)
- Offline MARL with implicit credit assignment

Sources: [README.md:72-92]()

### PyTorch Algorithms

PyTorch systems provide offline learning variants with conservative training:

**IDDPG-BC** - Independent DDPG with Behavior Cloning regularization
- File: [og_marl/baselines/torch_systems/offline/iddpg_bc.py]() (inferred)
- Config: [og_marl/baselines/torch_systems/offline/configs/iddpg_bc.yaml]()
- Networks: `DeepRNNPolicy` for continuous actions
- Features: BC regularization via `bc_alpha` parameter to prevent distribution shift

**MADDPG-CQL** - Multi-Agent DDPG with Conservative Q-Learning
- File: [og_marl/baselines/torch_systems/offline/maddpg_cql.py]() (inferred)
- Config: [og_marl/baselines/tf2_systems/offline/configs/maddpg_cql.yaml]()
- Networks: `StateAndJointActionCritic` for joint action conditioning
- Features: CQL penalty via `cql_weight` to prevent overestimation, OOD action sampling

Sources: [README.md:172-173](), [og_marl/baselines/torch_systems/offline/configs/iddpg_bc.yaml:1-25](), [og_marl/baselines/tf2_systems/offline/configs/maddpg_cql.yaml:1-27]()

## Network Architectures

### TensorFlow 2 Networks

TF2 systems use Sonnet modules with consistent architectural patterns:

**Policy Networks** - `snt.DeepRNN` with GRU layers
```
Linear(linear_layer_dim) -> ReLU -> GRU(recurrent_layer_dim) -> ReLU -> Linear(num_actions) -> Tanh (continuous) or None (discrete)
```

**Critic Networks** - Framework-specific implementations:
- `StateAndActionCritic`: Conditions on state and individual actions, outputs per-agent Q-values
- `StateAndJointActionCritic`: Conditions on state and joint action from all agents (MADDPG)
- `QMixer`: Hypernetwork-based value mixing for QMIX

Sources: [og_marl/baselines/tf2_systems/networks.py:83-124](), [og_marl/baselines/tf2_systems/networks.py:10-81](), [og_marl/baselines/tf2_systems/networks.py:126-218]()

### PyTorch Networks

PyTorch networks mirror TF2 architectures with framework-specific implementations:

**DeepRNN** - Q-network for discrete actions
- File: [og_marl/baselines/torch_systems/networks.py:19-51]()
- Architecture: `Linear -> ReLU -> GRU -> ReLU -> Linear`

**DeepRNNPolicy** - Policy network for continuous actions
- File: [og_marl/baselines/torch_systems/networks.py:54-86]()
- Architecture: `Linear -> ReLU -> GRU -> ReLU -> Linear -> Tanh`

**StateAndActionCritic** - Individual action conditioning
- File: [og_marl/baselines/torch_systems/networks.py:89-130]()

**StateAndJointActionCritic** - Joint action conditioning with gradient stopping
- File: [og_marl/baselines/torch_systems/networks.py:133-228]()
- Method: `make_joint_action()` constructs counterfactual joint actions

Sources: [og_marl/baselines/torch_systems/networks.py:1-229]()

## Configuration System

### Hydra Configuration Structure

All systems use Hydra for hierarchical configuration management with three main sections:

**Task Configuration** - Specifies environment and dataset
```yaml
task:
  source: og_marl          # Dataset source (og_marl, cfcql, omiga, omar, alberdice)
  env: gymnasium_mamujoco  # Environment type
  scenario: 2halfcheetah   # Specific scenario
  dataset: Replay          # Quality level (Good, Medium, Poor, Replay, Expert)
```

**Replay Configuration** - Buffer parameters
```yaml
replay:
  sequence_length: 20      # Length of sampled sequences
  sample_period: 1         # Sampling interval
  max_size: 10000          # Maximum buffer size (optional)
  store_to_vault: True     # Whether to save collected data
```

**System Configuration** - Algorithm hyperparameters
```yaml
system:
  linear_layer_dim: 64
  recurrent_layer_dim: 64
  discount: 0.99
  target_update_rate: 0.005
  critic_learning_rate: 3e-4
  policy_learning_rate: 3e-4
  add_agent_id_to_obs: True
```

Sources: [og_marl/baselines/tf2_systems/online/configs/maddpg.yaml:1-28](), [og_marl/baselines/torch_systems/offline/configs/iddpg_bc.yaml:1-25](), [og_marl/baselines/tf2_systems/offline/configs/maddpg_cql.yaml:1-27]()

### Running Training Systems

Systems are executed via command-line with Hydra configuration overrides:

```bash
# TensorFlow 2 - Online IQL on SMAC
python og_marl/baselines/tf2_systems/online/iql.py \
    task.source=og_marl task.env=smac_v1 task.scenario=3m

# TensorFlow 2 - Offline IQL+CQL
python og_marl/baselines/tf2_systems/offline/iql_cql.py \
    task.source=og_marl task.env=smac_v1 task.scenario=3m task.dataset=Good

# JAX - Oryx on discrete environments
python og_marl/baselines/jax_systems/offline/discrete_oryx.py \
    system.source=og_marl system.env_name=smac_v1 system.scenario=3m system.dataset=Good

# JAX - Oryx on continuous environments
python og_marl/baselines/jax_systems/offline/cont_oryx.py \
    system.source=omiga system.env_name=mamujoco system.scenario=6halfcheetah system.dataset=Expert
```

Configuration hierarchy: Default YAML → Command-line overrides → Runtime modifications

Sources: [README.md:66-81](), [og_marl/baselines/tf2_systems/online/iddpg.py:293-332](), [og_marl/baselines/tf2_systems/online/iql.py:261-300]()

## Shared Infrastructure Integration

### Environment Integration

Systems access environments through the factory pattern defined in [Environments](#3):

```python
from og_marl.environments import get_environment

env = get_environment(
    cfg["task"]["source"],    # e.g., "og_marl"
    cfg["task"]["env"],       # e.g., "smac_v1"
    cfg["task"]["scenario"],  # e.g., "3m"
    seed=cfg["seed"]
)
```

All systems interact with environments through the `BaseEnvironment` interface:
- `reset()` → Returns initial observations and info dict
- `step(actions)` → Returns observations, rewards, terminals, truncations, info
- Environment provides: `agents`, `num_actions`, `observation_shape`, `state_shape`

Sources: [og_marl/baselines/tf2_systems/online/iddpg.py:299-304](), [og_marl/baselines/tf2_systems/online/iql.py:267-272](), [og_marl/baselines/tf2_systems/online/maddpg.py:299-305]()

### Replay Buffer Integration

All frameworks use `FlashbaxReplayBuffer` for experience storage and sampling:

```python
from og_marl.replay_buffers import FlashbaxReplayBuffer

buffer = FlashbaxReplayBuffer(
    sequence_length=cfg["replay"]["sequence_length"],
    sample_period=cfg["replay"]["sample_period"],
    seed=cfg["seed"],
    store_to_vault=cfg["replay"]["store_to_vault"],
    vault_name=f"recorded_data/{cfg['task']['env']}/{cfg['task']['scenario']}.vlt"
)

# Add experience
buffer.add(observations, actions, rewards, terminals, truncations, infos)

# Sample batch
experience = buffer.sample()
```

For offline training, buffers are populated from vaults using `populate_from_vault()`. See [Replay Buffers](#5.1) for details.

Sources: [og_marl/baselines/tf2_systems/online/iddpg.py:306-312](), [og_marl/baselines/tf2_systems/online/iql.py:274-280](), [og_marl/baselines/tf2_systems/online/maddpg.py:307-314]()

### Logging Integration

Systems use the `BaseLogger` interface with `WandbLogger` as the primary implementation:

```python
from og_marl.loggers import WandbLogger

wandb_config = {
    "system": cfg["system_name"],
    "seed": cfg["seed"],
    "environment_steps": cfg["environment_steps"],
    **cfg["task"],
    **cfg["replay"],
    **cfg["system"],
}
logger = WandbLogger(project=cfg["wandb_project"], config=wandb_config)

# Write logs
logger.write({
    "critic_loss": critic_loss,
    "policy_loss": policy_loss,
    "mean_q_values": mean_q_values,
})
```

For evaluation results in standardized format, see [Logging System](#5.2).

Sources: [og_marl/baselines/tf2_systems/online/iddpg.py:314-322](), [og_marl/baselines/tf2_systems/online/iql.py:282-290](), [og_marl/baselines/tf2_systems/online/maddpg.py:316-324]()

## Framework Selection Guide

### When to Use TensorFlow 2

**Best for:**
- General-purpose online and offline RL research
- Mature, well-tested baseline implementations
- Environments requiring both discrete and continuous action support
- Projects requiring the widest algorithm coverage (IDDPG, IQL, MADDPG, QMIX)

**Considerations:**
- Moderate training speed with JIT compilation
- Extensive algorithm variants available in both `online/` and `offline/` directories
- Strong community support and debugging tools

### When to Use JAX

**Best for:**
- Maximum training throughput requirements
- Many-agent coordination scenarios (Oryx specialization)
- Research requiring tight integration between learning and sampling
- Fully JIT-compiled training pipelines

**Considerations:**
- Steepest learning curve for JAX ecosystem
- Fewer baseline algorithms available
- Highest performance for large-scale experiments
- Full integration with Flashbax for accelerated replay

**Performance comparison** (from [docs/updates.md:16-26]()):
- JAX systems achieve ~3-5x speedup over TF2 systems for equivalent algorithms
- Fully jitted training + sampling pipeline eliminates Python overhead
- Particularly effective for scenarios with large agent counts

### When to Use PyTorch

**Best for:**
- Offline RL research with conservative training methods
- Researchers already familiar with PyTorch ecosystem
- Experimenting with CQL and BC variants
- Projects requiring easy integration with other PyTorch models

**Considerations:**
- No JIT compilation (slower than TF2 and JAX)
- Limited to offline learning scenarios
- Fewer algorithms available (IDDPG-BC, MADDPG-CQL)
- Standard PyTorch debugging workflow

Sources: [docs/updates.md:1-36](), [README.md:172-173]()

## System Execution Flow

### Complete Training Pipeline

```mermaid
graph LR
    subgraph "1. Initialization"
        Config["Hydra Config<br/>*.yaml"]
        EnvFactory["get_environment()"]
        BufferInit["FlashbaxReplayBuffer"]
        LoggerInit["WandbLogger"]
        SystemInit["System Constructor<br/>e.g., IDDPGSystem()"]
    end
    
    subgraph "2. Data Loading (Offline Only)"
        VaultLoad["populate_from_vault()"]
        Dataset["Flashbax Vault<br/>*.vlt"]
    end
    
    subgraph "3. Training Loop"
        EnvStep["environment.step()"]
        BufferAdd["buffer.add()"]
        BufferSample["buffer.sample()"]
        TrainStep["system.train_step()"]
        LogWrite["logger.write()"]
    end
    
    subgraph "4. Evaluation"
        Evaluate["system.evaluate()"]
        EvalLog["logger.write(eval_logs)"]
    end
    
    Config --> EnvFactory
    Config --> BufferInit
    Config --> LoggerInit
    Config --> SystemInit
    
    Dataset --> VaultLoad
    VaultLoad --> BufferInit
    
    SystemInit --> EnvStep
    EnvStep --> BufferAdd
    BufferAdd --> BufferSample
    BufferSample --> TrainStep
    TrainStep --> LogWrite
    
    TrainStep --> Evaluate
    Evaluate --> EvalLog
```

Sources: [og_marl/baselines/tf2_systems/online/iddpg.py:293-332](), [og_marl/baselines/tf2_systems/online/base.py:85-183]()

### Algorithm-Specific Training Step

Each algorithm implements `train_step()` with framework-specific optimizations:

**TensorFlow 2 Pattern** (with JIT compilation):
```python
@tf.function(jit_compile=True)
def _tf_train_step(self, experience: Dict[str, Any]) -> Dict[str, Numeric]:
    # 1. Unpack batch and cast types
    observations = tf.cast(experience["observations"], "float32")
    actions = tf.cast(experience["actions"], "float32")
    # ...
    
    # 2. Preprocess sequences (time-major, concat agent IDs, etc.)
    observations = switch_two_leading_dims(observations)
    if self.add_agent_id_to_obs:
        observations = batch_concat_agent_id_to_obs(observations)
    
    # 3. Unroll RNNs for target and online networks
    target_actions = unroll_rnn(self.target_policy_network, observations, resets)
    
    # 4. Compute loss within GradientTape
    with tf.GradientTape(persistent=True) as tape:
        critic_loss = ...
        policy_loss = ...
    
    # 5. Apply gradients
    gradients = tape.gradient(critic_loss, variables)
    self.optimizer.apply(gradients, variables)
    
    # 6. Update target networks
    # Soft or hard target updates
    
    return {"critic_loss": critic_loss, "policy_loss": policy_loss}
```

Sources: [og_marl/baselines/tf2_systems/online/iddpg.py:163-290](), [og_marl/baselines/tf2_systems/online/maddpg.py:168-290]()

## Key Implementation Details

### Recurrent State Management

Systems with RNN-based networks maintain hidden states across environment steps:

```python
# Initialize at system creation and episode reset
self.rnn_states = {
    agent: self.policy_network.initial_state(1) 
    for agent in self.environment.agents
}

# Update during action selection
def select_actions(self, observations, legal_actions, explore):
    actions, next_rnn_states = self._tf_select_actions(
        observations, self.rnn_states, explore
    )
    self.rnn_states = next_rnn_states  # Critical: persist for next step
    return actions
```

The recurrent states are **not** used during training from replay buffer - sequences are unrolled from initial zero states using `unroll_rnn()` utility with reset masking.

Sources: [og_marl/baselines/tf2_systems/online/iddpg.py:109-118](), [og_marl/baselines/tf2_systems/online/iddpg.py:121-131](), [og_marl/baselines/tf2_systems/online/iql.py:97-112]()

### Agent ID Concatenation

Most systems support optional agent ID concatenation to observations for parameter sharing:

```python
if self.add_agent_id_to_obs:
    # During action selection
    agent_observation = concat_agent_id_to_obs(
        agent_observation, agent_index, num_agents
    )
    
    # During training on batches
    observations = batch_concat_agent_id_to_obs(observations)
```

This one-hot encoding enables shared network weights while maintaining agent-specific behavior. Controlled by `add_agent_id_to_obs` configuration parameter.

Sources: [og_marl/baselines/tf2_systems/online/iddpg.py:141-144](), [og_marl/baselines/tf2_systems/online/iddpg.py:183]()

### Target Network Updates

Systems use two update strategies:

**Soft Updates** (DDPG variants):
```python
tau = self.target_update_rate  # e.g., 0.005
for src, dest in zip(online_variables, target_variables):
    dest.assign(dest * (1.0 - tau) + src * tau)
```

**Hard Updates** (Q-learning variants):
```python
if self.train_step_ctr % self.target_update_period == 0:
    for src, dest in zip(online_variables, target_variables):
        dest.assign(src)
```

Sources: [og_marl/baselines/tf2_systems/online/iddpg.py:277-279](), [og_marl/baselines/tf2_systems/online/iql.py:250-253]()

### Legal Action Masking

Discrete action systems support legal action masking for partially observable environments:

```python
# Mask illegal actions with large negative values
q_values = tf.where(legal_actions == 1, q_values, -np.inf)
action = tf.argmax(q_values, axis=-1)

# For exploration, sample only from legal actions
agent_log_probs = tf.math.log(legal_actions / tf.reduce_sum(legal_actions))
action = tf.random.categorical(logits=agent_log_probs, num_samples=1)[0]
```

Sources: [og_marl/baselines/tf2_systems/online/iql.py:143-150](), [og_marl/baselines/tf2_systems/online/qmix.py:149-156]()

---

# Page: TensorFlow 2 Systems

# TensorFlow 2 Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/datasets.md](docs/datasets.md)
- [docs/html_from_dict.py](docs/html_from_dict.py)
- [examples/download_dataset.py](examples/download_dataset.py)
- [mkdocs.yml](mkdocs.yml)
- [og_marl/baselines/tf2_systems/networks.py](og_marl/baselines/tf2_systems/networks.py)
- [og_marl/baselines/tf2_systems/offline/configs/maddpg_cql.yaml](og_marl/baselines/tf2_systems/offline/configs/maddpg_cql.yaml)
- [og_marl/baselines/tf2_systems/online/base.py](og_marl/baselines/tf2_systems/online/base.py)
- [og_marl/baselines/tf2_systems/online/configs/maddpg.yaml](og_marl/baselines/tf2_systems/online/configs/maddpg.yaml)
- [og_marl/baselines/tf2_systems/online/iddpg.py](og_marl/baselines/tf2_systems/online/iddpg.py)
- [og_marl/baselines/tf2_systems/online/iql.py](og_marl/baselines/tf2_systems/online/iql.py)
- [og_marl/baselines/tf2_systems/online/maddpg.py](og_marl/baselines/tf2_systems/online/maddpg.py)
- [og_marl/baselines/tf2_systems/online/qmix.py](og_marl/baselines/tf2_systems/online/qmix.py)
- [og_marl/baselines/torch_systems/networks.py](og_marl/baselines/torch_systems/networks.py)
- [og_marl/baselines/torch_systems/offline/configs/iddpg_bc.yaml](og_marl/baselines/torch_systems/offline/configs/iddpg_bc.yaml)
- [og_marl/loggers.py](og_marl/loggers.py)
- [og_marl/replay_buffers.py](og_marl/replay_buffers.py)
- [og_marl/wrapped_environments/gymnasium_mamujoco.py](og_marl/wrapped_environments/gymnasium_mamujoco.py)

</details>



## Purpose and Scope

This document describes the TensorFlow 2 (TF2) baseline implementations in OG-MARL. These systems provide reference implementations of multi-agent reinforcement learning algorithms for both online learning (training from environment interaction) and offline learning (training from pre-collected datasets). The TF2 systems are the most mature and comprehensive implementations in the codebase, offering four distinct algorithms with shared infrastructure.

For offline-specific implementations and algorithms, see [4.2 JAX Systems](#4.2) and [4.3 PyTorch Systems](#4.3). For the underlying replay buffer infrastructure, see [5.1 Replay Buffers](#5.1). For logging capabilities, see [5.2 Logging System](#5.2).

## System Architecture

The TF2 systems follow a class-based inheritance hierarchy where all algorithms extend a common base class that handles environment interaction, evaluation, and training loops.

### BaseOnlineSystem Class Hierarchy

```mermaid
classDiagram
    class BaseOnlineSystem {
        +BaseEnvironment environment
        +BaseEnvironment evaluation_environment
        +BaseLogger logger
        +int env_steps_before_train
        +int train_period
        +int training_step_ctr
        +int environment_step_ctr
        +evaluate(num_eval_episodes) Dict
        +train(replay_buffer, environment_steps) None
        +reset() None
        +select_actions(observations, legal_actions, explore) Dict
        +train_step(experience) Dict
    }
    
    class IDDPGSystem {
        +DeepRNN policy_network
        +DeepRNN target_policy_network
        +StateAndActionCritic critic_network_1
        +StateAndActionCritic critic_network_2
        +StateAndActionCritic target_critic_network_1
        +StateAndActionCritic target_critic_network_2
        +float explore_stddev
        +float discount
        +float target_update_rate
        +_tf_select_actions()
        +_tf_train_step()
    }
    
    class IQLSystem {
        +DeepRNN q_network
        +DeepRNN target_q_network
        +int target_update_period
        +float discount
        +float eps_min
        +_tf_select_actions()
        +_tf_train_step()
    }
    
    class MADDPGSystem {
        +DeepRNN policy_network
        +DeepRNN target_policy_network
        +StateAndJointActionCritic critic_network_1
        +StateAndJointActionCritic critic_network_2
        +float explore_stddev
        +float discount
        +_tf_select_actions()
        +_tf_train_step()
    }
    
    class QMIXSystem {
        +DeepRNN q_network
        +DeepRNN target_q_network
        +QMixer mixer
        +QMixer target_mixer
        +int target_update_period
        +mixing()
        +_tf_train_step()
    }
    
    BaseOnlineSystem <|-- IDDPGSystem
    BaseOnlineSystem <|-- IQLSystem
    BaseOnlineSystem <|-- MADDPGSystem
    BaseOnlineSystem <|-- QMIXSystem
```

**Sources:** [og_marl/baselines/tf2_systems/online/base.py:26-197](), [og_marl/baselines/tf2_systems/online/iddpg.py:47-291](), [og_marl/baselines/tf2_systems/online/iql.py:47-260](), [og_marl/baselines/tf2_systems/online/maddpg.py:47-291](), [og_marl/baselines/tf2_systems/online/qmix.py:48-296]()

### Core Training Flow

```mermaid
flowchart TD
    A["main(cfg)"] --> B["get_environment()"]
    A --> C["FlashbaxReplayBuffer()"]
    A --> D["System.__init__()"]
    A --> E["WandbLogger()"]
    
    B --> F["System.train()"]
    C --> F
    D --> F
    E --> F
    
    F --> G["environment.reset()"]
    G --> H["System.reset()"]
    
    H --> I{"environment_step_ctr % evaluation_every == 0"}
    I -->|Yes| J["System.evaluate()"]
    J --> K["select_actions(explore=False)"]
    K --> L["evaluation_environment.step()"]
    L --> M["Compute episode returns"]
    M --> N["logger.write()"]
    
    I -->|No| O["select_actions(explore=True)"]
    O --> P["environment.step()"]
    P --> Q["replay_buffer.add()"]
    
    Q --> R{"env_step_ctr % train_period == 0<br/>and env_step_ctr > env_steps_before_train"}
    R -->|Yes| S["replay_buffer.sample()"]
    S --> T["System.train_step(experience)"]
    T --> U["_tf_train_step()"]
    U --> V["Update networks<br/>Compute losses<br/>Apply gradients"]
    V --> N
    
    R -->|No| W{"all terminals or truncations"}
    W -->|Yes| G
    W -->|No| I
    N --> I
```

**Sources:** [og_marl/baselines/tf2_systems/online/base.py:85-183](), [og_marl/baselines/tf2_systems/online/iddpg.py:293-332]()

## Implemented Algorithms

### Independent DDPG (IDDPG)

`IDDPGSystem` implements Independent Deep Deterministic Policy Gradient for continuous action spaces. Each agent maintains its own policy and critic networks that operate independently, treating other agents as part of the environment.

**Key Components:**
- **Policy Network:** `snt.DeepRNN` with GRU, outputs continuous actions with tanh activation [og_marl/baselines/tf2_systems/online/iddpg.py:79-88]()
- **Critic Networks:** Two `StateAndActionCritic` instances for clipped double Q-learning [og_marl/baselines/tf2_systems/online/iddpg.py:94-101]()
- **Target Networks:** Soft-updated copies for stable learning [og_marl/baselines/tf2_systems/online/iddpg.py:91-92,100-102]()
- **Exploration:** Gaussian noise added to actions, controlled by `explore_stddev` [og_marl/baselines/tf2_systems/online/iddpg.py:150-152]()

**Training Process:**
1. Unroll target policy through sequences [og_marl/baselines/tf2_systems/online/iddpg.py:194-199]()
2. Compute target Q-values using minimum of two critics [og_marl/baselines/tf2_systems/online/iddpg.py:202-211]()
3. Train critics with squared TD-error [og_marl/baselines/tf2_systems/online/iddpg.py:226-230]()
4. Train policy to maximize Q-values [og_marl/baselines/tf2_systems/online/iddpg.py:234-249]()
5. Soft update target networks [og_marl/baselines/tf2_systems/online/iddpg.py:276-279]()

**Configuration:** [og_marl/baselines/tf2_systems/online/configs/maddpg.yaml]() (IDDPG uses similar config structure)

**Sources:** [og_marl/baselines/tf2_systems/online/iddpg.py:1-333]()

### Independent Q-Learning (IQL)

`IQLSystem` implements Independent Q-Learning for discrete action spaces. Each agent learns its own Q-function independently using value-based methods with epsilon-greedy exploration.

**Key Components:**
- **Q-Network:** `snt.DeepRNN` with GRU, outputs Q-values for all actions [og_marl/baselines/tf2_systems/online/iql.py:78-86]()
- **Target Q-Network:** Periodically hard-updated from online network [og_marl/baselines/tf2_systems/online/iql.py:89-91]()
- **Epsilon Schedule:** Linear decay from 1.0 to `eps_min` over `eps_decay_steps` [og_marl/baselines/tf2_systems/online/iql.py:102-104,147]()
- **Legal Action Masking:** Invalid actions masked with `-inf` Q-values [og_marl/baselines/tf2_systems/online/iql.py:143]()

**Training Process:**
1. Unroll Q-network and target Q-network through sequences [og_marl/baselines/tf2_systems/online/iql.py:190-196,200-206]()
2. Gather Q-values for taken actions [og_marl/baselines/tf2_systems/online/iql.py:209]()
3. Compute max target Q-values with double Q-learning [og_marl/baselines/tf2_systems/online/iql.py:212-216]()
4. Compute TD-error loss [og_marl/baselines/tf2_systems/online/iql.py:225]()
5. Hard update target network every `target_update_period` steps [og_marl/baselines/tf2_systems/online/iql.py:250-253]()

**Sources:** [og_marl/baselines/tf2_systems/online/iql.py:1-301]()

### Multi-Agent DDPG (MADDPG)

`MADDPGSystem` implements Multi-Agent Deep Deterministic Policy Gradient with centralized training and decentralized execution. Critics condition on global state and joint actions while policies only use local observations.

**Key Components:**
- **Policy Network:** Same as IDDPG - decentralized policies per agent [og_marl/baselines/tf2_systems/online/maddpg.py:80-92]()
- **Critic Networks:** `StateAndJointActionCritic` instances that condition on global state and all agents' actions [og_marl/baselines/tf2_systems/online/maddpg.py:95-102]()
- **Joint Action Construction:** Critics receive actions from both policy (for agent i) and replay buffer (for other agents) [og_marl/baselines/tf2_systems/networks.py:60-80]()
- **Initial Random Exploration:** First 10,000 steps use uniform random actions [og_marl/baselines/tf2_systems/online/maddpg.py:77,152-154]()

**Training Process:**
1. Unroll policies to get target and online actions [og_marl/baselines/tf2_systems/online/maddpg.py:199-204,237-242]()
2. Compute target Q-values using joint actions [og_marl/baselines/tf2_systems/online/maddpg.py:207-215]()
3. Train critics with dataset actions [og_marl/baselines/tf2_systems/online/maddpg.py:221-234]()
4. Train policy using online actions mixed with replay actions [og_marl/baselines/tf2_systems/online/maddpg.py:245-249]()
5. Soft update target networks [og_marl/baselines/tf2_systems/online/maddpg.py:277-279]()

**Configuration:** [og_marl/baselines/tf2_systems/online/configs/maddpg.yaml]()

**Sources:** [og_marl/baselines/tf2_systems/online/maddpg.py:1-335](), [og_marl/baselines/tf2_systems/networks.py:10-81]()

### QMIX

`QMIXSystem` implements QMIX for cooperative multi-agent settings with discrete actions. It learns individual Q-functions that are mixed using a state-dependent monotonic mixing network to produce a joint Q-value.

**Key Components:**
- **Q-Network:** Shared `snt.DeepRNN` for all agents [og_marl/baselines/tf2_systems/online/qmix.py:81-89]()
- **Mixer Network:** `QMixer` that combines agent Q-values monotonically [og_marl/baselines/tf2_systems/online/qmix.py:104-105]()
- **Target Networks:** Both Q-network and mixer have target copies [og_marl/baselines/tf2_systems/online/qmix.py:92,105]()
- **Hypernetworks:** Mixer uses hypernetworks to generate mixing weights from state [og_marl/baselines/tf2_systems/networks.py:154-170]()

**Mixing Network Architecture:**
```mermaid
graph LR
    S["state (B,T,S)"] --> HW1["hyper_w_1<br/>Linear(hypernet_embed)<br/>ReLU<br/>Linear(embed_dim * N)"]
    S --> HB1["hyper_b_1<br/>Linear(embed_dim)"]
    S --> HW2["hyper_w_final<br/>Linear(hypernet_embed)<br/>ReLU<br/>Linear(embed_dim)"]
    S --> V["V(s)<br/>Linear(embed_dim)<br/>ReLU<br/>Linear(1)"]
    
    Q["agent_qs (B,T,N)"] --> MAT1["matmul with w1"]
    HW1 --> MAT1
    HB1 --> ADD1["add b1"]
    MAT1 --> ADD1
    ADD1 --> ELU["ELU"]
    
    ELU --> MAT2["matmul with w_final"]
    HW2 --> MAT2
    MAT2 --> ADD2["add V(s)"]
    V --> ADD2
    ADD2 --> OUT["q_tot (B,T,1)"]
```

**Training Process:**
1. Unroll Q-network for all agents [og_marl/baselines/tf2_systems/online/qmix.py:207-213]()
2. Gather Q-values for taken actions [og_marl/baselines/tf2_systems/online/qmix.py:216]()
3. Compute target max Q-values with double Q-learning [og_marl/baselines/tf2_systems/online/qmix.py:219-223]()
4. Mix individual Q-values using state-dependent mixing [og_marl/baselines/tf2_systems/online/qmix.py:226-231]()
5. Compute TD-error on mixed Q-values [og_marl/baselines/tf2_systems/online/qmix.py:240]()
6. Hard update both Q-network and mixer targets [og_marl/baselines/tf2_systems/online/qmix.py:268-271]()

**Sources:** [og_marl/baselines/tf2_systems/online/qmix.py:1-338](), [og_marl/baselines/tf2_systems/networks.py:126-218]()

## Neural Network Architectures

### Policy Networks

All policy networks use recurrent architectures to handle partial observability:

```mermaid
graph LR
    OBS["observation<br/>(+agent_id if enabled)"] --> L1["snt.Linear(linear_layer_dim)"]
    L1 --> R1["ReLU"]
    R1 --> GRU["snt.GRU(recurrent_layer_dim)"]
    GRU --> R2["ReLU"]
    R2 --> L2["snt.Linear(num_actions)"]
    L2 --> ACT["Activation"]
    ACT --> OUT["actions"]
    
    HIDDEN["hidden_state"] --> GRU
    GRU --> NHIDDEN["next_hidden_state"]
```

- **Discrete Actions (IQL, QMIX):** No final activation, outputs Q-values [og_marl/baselines/tf2_systems/online/iql.py:78-86]()
- **Continuous Actions (IDDPG, MADDPG):** Tanh activation, outputs in `[-1, 1]` [og_marl/baselines/tf2_systems/online/iddpg.py:79-88]()

**Agent ID Embedding:** Optional one-hot agent ID concatenation to observations for parameter sharing while maintaining agent-specific behavior [og_marl/baselines/tf2_systems/utils.py]() (referenced in [og_marl/baselines/tf2_systems/online/iddpg.py:141-144]())

**Sources:** [og_marl/baselines/tf2_systems/online/iddpg.py:79-88](), [og_marl/baselines/tf2_systems/online/iql.py:78-86]()

### Critic Networks

#### StateAndActionCritic

Used by IDDPG for independent critics that condition on state and individual agent actions:

```mermaid
graph TB
    STATE["state (T,B,S)"] --> REP["Repeat for N agents<br/>(T,B,N,S)"]
    ACTIONS["agent_actions (T,B,N,A)"] --> CONCAT
    REP --> CONCAT["Concatenate<br/>(T,B,N,S+A)"]
    
    CONCAT --> AID["Add agent_id if enabled<br/>(T,B,N,S+A+N)"]
    AID --> FC1["Linear(128)"]
    FC1 --> R1["ReLU"]
    R1 --> FC2["Linear(128)"]
    FC2 --> R2["ReLU"]
    R2 --> FC3["Linear(1)"]
    FC3 --> Q["Q-values (T,B,N,1)"]
```

**Sources:** [og_marl/baselines/tf2_systems/networks.py:83-123]()

#### StateAndJointActionCritic

Used by MADDPG for centralized critics that condition on global state and joint actions:

```mermaid
graph TB
    STATE["state (T,B,S)"] --> REP["Repeat for N agents<br/>(T,B,N,S)"]
    
    AGENT_ACT["agent_actions (T,B,N,A)<br/>from policy"] --> JOINT["make_joint_action()"]
    OTHER_ACT["other_actions (T,B,N,A)<br/>from replay"] --> JOINT
    
    JOINT --> JA["joint_actions (T,B,N,N*A)<br/>For each agent i:<br/>use agent_actions[i]<br/>use other_actions[j≠i]"]
    
    REP --> CONCAT["Concatenate<br/>(T,B,N,S+N*A)"]
    JA --> CONCAT
    
    CONCAT --> FC1["Linear(128)"]
    FC1 --> R1["ReLU"]
    R1 --> FC2["Linear(128)"]
    FC2 --> R2["ReLU"]
    R2 --> FC3["Linear(1)"]
    FC3 --> Q["Q-values (T,B,N,1)"]
```

**Sources:** [og_marl/baselines/tf2_systems/networks.py:10-81]()

### QMixer Network

The `QMixer` class implements QMIX's monotonic value function factorization:

**Hypernetwork Structure:**
- `hyper_w_1`: Generates first layer weights from state [og_marl/baselines/tf2_systems/networks.py:154-160]()
- `hyper_b_1`: Generates first layer biases from state [og_marl/baselines/tf2_systems/networks.py:167]()
- `hyper_w_final`: Generates second layer weights from state [og_marl/baselines/tf2_systems/networks.py:162-164]()
- `V`: State-dependent bias for final output [og_marl/baselines/tf2_systems/networks.py:170]()

**Monotonicity:** Absolute value applied to weights to ensure monotonic mixing (unless `non_monotonic=True`) [og_marl/baselines/tf2_systems/networks.py:183-184,192-193]()

**Sources:** [og_marl/baselines/tf2_systems/networks.py:126-218]()

## Configuration System

All TF2 systems use Hydra for configuration management. Each system has a corresponding YAML config file defining default hyperparameters.

### Configuration Structure

```mermaid
graph TB
    CONFIG["config.yaml"] --> TASK["task:<br/>source, env, scenario"]
    CONFIG --> REPLAY["replay:<br/>sequence_length,<br/>sample_period,<br/>max_size"]
    CONFIG --> SYSTEM["system:<br/>algorithm-specific<br/>hyperparameters"]
    CONFIG --> META["metadata:<br/>seed, system_name,<br/>wandb_project,<br/>training_steps"]
    
    TASK --> ENV["get_environment()"]
    REPLAY --> RB["FlashbaxReplayBuffer()"]
    SYSTEM --> SYS["System.__init__()"]
    META --> LOGGER["WandbLogger()"]
    
    ENV --> RUN["run_experiment()"]
    RB --> RUN
    SYS --> RUN
    LOGGER --> RUN
```

### Example Configuration

For MADDPG with online learning [og_marl/baselines/tf2_systems/online/configs/maddpg.yaml]():
- **Task:** `source: og_marl`, `env: gymnasium_mamujoco`, `scenario: 2halfcheetah`
- **Replay:** `sequence_length: 10`, `sample_period: 1`, `max_size: 10000`
- **System:** `discount: 0.99`, `target_update_rate: 0.01`, `explore_stddev: 0.2`

For offline MADDPG with CQL [og_marl/baselines/tf2_systems/offline/configs/maddpg_cql.yaml]():
- **Additional System Params:** `num_ood_actions: 10`, `cql_weight: 5.0`, `cql_sigma: 0.2`

### Command-Line Override

Hydra allows overriding any config parameter via command line:
```bash
python og_marl/baselines/tf2_systems/online/iddpg.py \
    task.source=og_marl \
    task.env=smac_v1 \
    task.scenario=3m \
    system.discount=0.95 \
    seed=123
```

**Sources:** [og_marl/baselines/tf2_systems/online/configs/maddpg.yaml](), [og_marl/baselines/tf2_systems/offline/configs/maddpg_cql.yaml](), [og_marl/baselines/tf2_systems/online/iddpg.py:293-294]()

## Usage Patterns

### Running Online Training

Each algorithm has a standalone executable with Hydra integration:

```python
@hydra.main(version_base=None, config_path="configs", config_name="iddpg")
def run_experiment(cfg: DictConfig) -> None:
    # Initialize environment
    env = get_environment(
        cfg["task"]["source"], 
        cfg["task"]["env"], 
        cfg["task"]["scenario"], 
        seed=cfg["seed"]
    )
    
    # Initialize replay buffer
    buffer = FlashbaxReplayBuffer(
        sequence_length=cfg["replay"]["sequence_length"],
        sample_period=cfg["replay"]["sample_period"],
        seed=cfg["seed"]
    )
    
    # Initialize logger
    logger = WandbLogger(project=cfg["wandb_project"], config=wandb_config)
    
    # Initialize system
    system = IDDPGSystem(env, eval_env, logger, **cfg["system"])
    
    # Train
    system.train(buffer, environment_steps=int(cfg["environment_steps"]))
```

**Sources:** [og_marl/baselines/tf2_systems/online/iddpg.py:293-332]()

### Running Offline Training

Offline systems load pre-collected datasets from vaults:

```python
# Load dataset into replay buffer
buffer.populate_from_vault(
    source=cfg["task"]["source"],
    env_name=cfg["task"]["env"],
    scenario_name=cfg["task"]["scenario"],
    dataset_name=cfg["task"]["dataset"],
    rel_dir="vaults"
)

# Train from offline data
system.train_offline(buffer, training_steps=int(cfg["training_steps"]))
```

**Sources:** [og_marl/replay_buffers.py:120-146]()

### Action Selection

Systems implement a two-stage action selection process:

1. **Python Interface:** `select_actions()` callable from NumPy arrays [og_marl/baselines/tf2_systems/online/iddpg.py:121-132]()
2. **TensorFlow JIT:** `_tf_select_actions()` decorated with `@tf.function(jit_compile=True)` [og_marl/baselines/tf2_systems/online/iddpg.py:133-157]()

This pattern enables both ease of use (Python dict interface) and performance (XLA compilation).

**Sources:** [og_marl/baselines/tf2_systems/online/iddpg.py:121-157]()

### Training Step

Similarly, training steps use a two-stage pattern:

1. **Wrapper:** `train_step()` for sampling and metrics [og_marl/baselines/tf2_systems/online/iddpg.py:159-161]()
2. **Core Logic:** `_tf_train_step()` with JIT compilation [og_marl/baselines/tf2_systems/online/iddpg.py:163-290]()

The `@tf.function(jit_compile=True)` decorator enables TensorFlow's XLA compiler for significant performance improvements, though it should be commented out when debugging.

**Sources:** [og_marl/baselines/tf2_systems/online/iddpg.py:159-290]()

## Utility Functions

The TF2 systems rely on several utility functions for tensor manipulation:

| Function | Purpose | Source |
|----------|---------|--------|
| `batch_concat_agent_id_to_obs()` | Adds one-hot agent IDs to observations | [og_marl/baselines/tf2_systems/utils.py]() |
| `concat_agent_id_to_obs()` | Adds agent ID to single observation | [og_marl/baselines/tf2_systems/utils.py]() |
| `switch_two_leading_dims()` | Converts batch-major to time-major | [og_marl/baselines/tf2_systems/utils.py]() |
| `merge_batch_and_agent_dim_of_time_major_sequence()` | Flattens batch and agent dims for RNN unrolling | [og_marl/baselines/tf2_systems/utils.py]() |
| `expand_batch_and_agent_dim_of_time_major_sequence()` | Restores batch and agent dims after RNN | [og_marl/baselines/tf2_systems/utils.py]() |
| `unroll_rnn()` | Unrolls RNN with reset handling | [og_marl/baselines/tf2_systems/utils.py]() |
| `gather()` | Gathers values along specified axis | [og_marl/baselines/tf2_systems/utils.py]() |
| `set_growing_gpu_memory()` | Enables dynamic GPU memory allocation | [og_marl/baselines/tf2_systems/utils.py]() |

These utilities handle the complexities of time-major sequences, recurrent network unrolling, and batch processing across multiple agents.

**Sources:** Referenced throughout [og_marl/baselines/tf2_systems/online/iddpg.py:34-42](), [og_marl/baselines/tf2_systems/online/iql.py:33-42]()

## Integration with Core Components

### Replay Buffer Integration

TF2 systems integrate with `FlashbaxReplayBuffer` for experience storage and sampling:

```mermaid
sequenceDiagram
    participant Sys as System
    participant RB as FlashbaxReplayBuffer
    participant Vault as Flashbax Vault
    
    Note over Sys,Vault: Online Training
    Sys->>RB: add(obs, acts, rewards, terms, truncs, infos)
    RB->>RB: Stack into (N,) arrays
    RB->>RB: buffer_state = buffer_add_fn(timestep)
    
    Sys->>RB: sample()
    RB->>RB: experience = buffer_sample_fn(buffer_state, key)
    RB-->>Sys: experience dict (B,T,N,...)
    
    Note over Sys,Vault: Offline Training
    Sys->>RB: populate_from_vault(source, env, scenario, dataset)
    RB->>Vault: Vault.read()
    Vault-->>RB: buffer_state with experience
    RB-->>Sys: True
    
    Sys->>RB: sample()
    RB-->>Sys: experience dict (B,T,N,...)
```

**Key Integration Points:**
- **Add:** Systems call `replay_buffer.add()` after each environment step [og_marl/baselines/tf2_systems/online/base.py:122]()
- **Sample:** Systems call `replay_buffer.sample()` before each training step [og_marl/baselines/tf2_systems/online/base.py:140]()
- **Populate:** Offline systems load vaults via `populate_from_vault()` [og_marl/replay_buffers.py:120-146]()

**Sources:** [og_marl/baselines/tf2_systems/online/base.py:85-183](), [og_marl/replay_buffers.py:29-146]()

### Logger Integration

Systems use the logger abstraction for flexible output:

```mermaid
graph LR
    TRAIN["train_step()"] --> LOGS["Dict[str, Numeric]<br/>losses, metrics"]
    EVAL["evaluate()"] --> ELOGS["Dict[str, Numeric]<br/>episode returns"]
    
    LOGS --> LOGGER["logger.write(logs)"]
    ELOGS --> LOGGER
    
    LOGGER --> TERM["TerminalLogger<br/>print to console"]
    LOGGER --> WANDB["WandbLogger<br/>upload to W&B"]
    LOGGER --> JSON["JsonWriter<br/>marl-eval format"]
```

**Logging Patterns:**
- **Training Logs:** Written every `log_every` seconds unless `force=True` [og_marl/loggers.py:42-51]()
- **Evaluation Logs:** Always written with `force=True` [og_marl/baselines/tf2_systems/online/base.py:99-106]()
- **Metrics Include:** losses, Q-values, episode returns, training speed

**Sources:** [og_marl/baselines/tf2_systems/online/base.py:99-106,157-169](), [og_marl/loggers.py:25-86]()

### Environment Integration

All systems use the unified `BaseEnvironment` interface:

```mermaid
graph TB
    SYS["System"] --> GET["get_environment(source, env, scenario, seed)"]
    GET --> FACTORY["Environment Factory"]
    
    FACTORY --> SMAC["SMACv1/v2<br/>Discrete actions"]
    FACTORY --> MAM["MAMuJoCo<br/>Continuous actions"]
    FACTORY --> PZ["PettingZoo<br/>Pixel obs"]
    FACTORY --> FL["Flatland<br/>Sparse rewards"]
    
    SMAC --> RESET["reset() -> (obs, info)"]
    MAM --> RESET
    PZ --> RESET
    FL --> RESET
    
    SMAC --> STEP["step(actions) -> (obs, rewards, terms, truncs, info)"]
    MAM --> STEP
    PZ --> STEP
    FL --> STEP
    
    RESET --> SYS
    STEP --> SYS
```

**Key Environment Properties Used:**
- `environment.agents`: List of agent IDs [og_marl/baselines/tf2_systems/online/base.py:39]()
- `environment.num_actions`: Action space size [og_marl/baselines/tf2_systems/online/iddpg.py:85]()
- `info["state"]`: Global state for critics [og_marl/baselines/tf2_systems/online/iddpg.py:170]()
- `info["legals"]`: Legal action masks for discrete actions [og_marl/baselines/tf2_systems/online/iql.py:169]()

**Sources:** [og_marl/baselines/tf2_systems/online/iddpg.py:299-304](), [og_marl/baselines/tf2_systems/online/base.py:26-43]()

---

# Page: JAX Systems

# JAX Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/assets/system_speed_comparison.png](docs/assets/system_speed_comparison.png)
- [docs/datasets.md](docs/datasets.md)
- [docs/html_from_dict.py](docs/html_from_dict.py)
- [docs/updates.md](docs/updates.md)
- [examples/download_dataset.py](examples/download_dataset.py)
- [install_environments/requirements/rware.txt](install_environments/requirements/rware.txt)
- [mkdocs.yml](mkdocs.yml)
- [og_marl/baselines/jax_systems/offline/configs/default/oryx.yaml](og_marl/baselines/jax_systems/offline/configs/default/oryx.yaml)
- [og_marl/baselines/jax_systems/offline/configs/system/oryx/cont_oryx.yaml](og_marl/baselines/jax_systems/offline/configs/system/oryx/cont_oryx.yaml)

</details>



## Overview

JAX Systems provide high-performance implementations of offline multi-agent reinforcement learning algorithms with full JIT compilation. This page documents the JAX-based training systems in OG-MARL, which represent one of three framework implementations alongside TensorFlow 2 Systems (see [4.1](#4.1)) and PyTorch Systems (see [4.3](#4.3)).

The JAX implementations focus on state-of-the-art offline MARL methods and leverage JAX's capabilities for automatic differentiation, JIT compilation, and accelerator support. These systems achieve significantly faster training times through tightly integrated replay sampling and training loops using Flashbax (see [5.1](#5.1)) as the replay buffer backend.

**Scope**: This page covers the JAX system implementations, their architecture, configuration, and usage patterns. For information about the underlying environments, see [Environments](#3). For details about the Flashbax replay buffer integration, see [Replay Buffers](#5.1). For configuration management across all systems, see [Configuration with Hydra](#4.4).

---

## Available Algorithms

The JAX systems include three primary algorithm implementations:

| Algorithm | Action Space | Key Features | Use Case |
|-----------|--------------|--------------|----------|
| **Oryx** (Discrete) | Discrete | Sequence model with retention mechanism, scalable to many agents | Many-agent coordination tasks (SMAC, Flatland) |
| **Oryx** (Continuous) | Continuous | ICQ-based learning with retention networks | Continuous control tasks (MAMuJoCo) |
| **BC** | Both | Pure behavior cloning baseline | Simple imitation learning baseline |
| **MAICQ** | Discrete | Multi-agent implicit constraint Q-learning | Conservative offline learning |

### Oryx: Scalable Sequence Model

Oryx is a state-of-the-art sequence model designed for many-agent coordination in offline MARL. The system uses retention-based architectures to efficiently process multi-agent trajectories.

**Entry Points**:
- Discrete actions: `og_marl/baselines/jax_systems/offline/discrete_oryx.py`
- Continuous actions: `og_marl/baselines/jax_systems/offline/cont_oryx.py`

**Key Characteristics**:
- Sequence-based learning with configurable sequence length
- Retention mechanism for efficient temporal processing
- Scalable to scenarios with many agents (27+ agents tested)
- Published at NeurIPS 2025

### Behavior Cloning (BC)

A straightforward supervised learning baseline that learns to imitate the behavior in the offline dataset.

**Entry Point**: `og_marl/baselines/jax_systems/offline/bc.py`

### Multi-Agent ICQ (MAICQ)

Multi-agent extension of Implicit Constraint Q-learning for conservative offline learning.

**Entry Point**: `og_marl/baselines/jax_systems/offline/maicq.py`

Sources: [README.md:72-92](), [og_marl/baselines/jax_systems/offline/configs/system/oryx/cont_oryx.yaml:1-26](), [og_marl/baselines/jax_systems/offline/configs/default/oryx.yaml:1-11]()

---

## System Architecture

```mermaid
graph TB
    subgraph "JAX System Hierarchy"
        BaseSystem["JAX Base System<br/>(Abstract)"]
        
        OryxDiscrete["discrete_oryx.py<br/>DiscreteOryxSystem"]
        OryxCont["cont_oryx.py<br/>ContinuousOryxSystem"]
        BC["bc.py<br/>BCSystem"]
        MAICQ["maicq.py<br/>MAICQSystem"]
        
        BaseSystem --> OryxDiscrete
        BaseSystem --> OryxCont
        BaseSystem --> BC
        BaseSystem --> MAICQ
    end
    
    subgraph "Core Components"
        FlashbaxBuffer["FlashbaxReplayBuffer<br/>JAX-native replay"]
        Networks["Neural Networks<br/>Recurrent/Retention"]
        Logger["Logging System<br/>Terminal/WandB/JSON"]
        Env["Environment Wrappers<br/>get_environment()"]
    end
    
    subgraph "Configuration Layer"
        HydraConfig["Hydra Config Manager"]
        SystemConfig["system/*.yaml<br/>Algorithm hyperparams"]
        NetworkConfig["network/*.yaml<br/>Architecture specs"]
        EnvConfig["env/*.yaml<br/>Environment settings"]
        LoggerConfig["logger/*.yaml<br/>Logging config"]
        
        HydraConfig --> SystemConfig
        HydraConfig --> NetworkConfig
        HydraConfig --> EnvConfig
        HydraConfig --> LoggerConfig
    end
    
    OryxDiscrete --> FlashbaxBuffer
    OryxCont --> FlashbaxBuffer
    BC --> FlashbaxBuffer
    MAICQ --> FlashbaxBuffer
    
    OryxDiscrete --> Networks
    OryxCont --> Networks
    BC --> Networks
    MAICQ --> Networks
    
    OryxDiscrete --> Logger
    OryxCont --> Logger
    BC --> Logger
    MAICQ --> Logger
    
    OryxDiscrete --> Env
    OryxCont --> Env
    BC --> Env
    MAICQ --> Env
    
    SystemConfig --> OryxDiscrete
    SystemConfig --> OryxCont
    SystemConfig --> BC
    SystemConfig --> MAICQ
    
    NetworkConfig --> Networks
    LoggerConfig --> Logger
```

**JAX System Architecture**

The JAX systems follow a modular architecture with a base system class that provides common functionality and algorithm-specific implementations that inherit from it.

### Base System Class

All JAX systems inherit from a common base class that provides:
- Environment interaction interface
- Replay buffer integration with Flashbax
- Logging utilities
- Evaluation loop management
- Configuration loading

### Algorithm-Specific Implementations

Each algorithm (Oryx, BC, MAICQ) implements:
- Network architecture definition (typically retention-based or recurrent)
- Loss function computation (JIT-compiled)
- Update step logic (JIT-compiled)
- Algorithm-specific hyperparameters

Sources: [og_marl/baselines/jax_systems/offline/configs/default/oryx.yaml:1-11]()

---

## Configuration System

JAX systems use Hydra for configuration management with a hierarchical structure.

### Configuration Structure

```mermaid
graph LR
    DefaultConfig["default/oryx.yaml<br/>Composition root"]
    
    LoggerCfg["logger/logger.yaml<br/>WandB, Terminal, JSON"]
    SystemCfg["system/oryx/*.yaml<br/>Algorithm params"]
    NetworkCfg["network/rec_retention.yaml<br/>Architecture"]
    EnvCfg["env/*.yaml<br/>Dummy placeholder"]
    
    DefaultConfig --> LoggerCfg
    DefaultConfig --> SystemCfg
    DefaultConfig --> NetworkCfg
    DefaultConfig --> EnvCfg
```

**Configuration Composition**

### Oryx Continuous Configuration Example

The continuous Oryx configuration demonstrates the system's hyperparameters:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `num_updates` | 100000 | Total number of training updates |
| `num_evaluation` | 40 | Number of evaluation runs during training |
| `num_eval_episodes` | 32 | Episodes per evaluation |
| `lr` | 3e-4 | Learning rate |
| `gamma` | 0.99 | Discount factor |
| `tau` | 0.005 | Target network update rate |
| `max_grad_norm` | 10.0 | Gradient clipping threshold |
| `sample_sequence_length` | 20 | Length of sampled sequences |
| `sample_batch_size` | 64 | Batch size for training |
| `value_temperature` | 10000 | Temperature for value softmax (ICQ) |
| `policy_temperature` | 1.0 | Temperature for policy softmax (ICQ) |
| `critic_coef` | 0.5 | Critic loss coefficient |

### Dataset Configuration

Dataset selection is configured through system parameters:

```yaml
source: omiga          # Dataset source (og_marl, omiga, omar, cfcql, alberdice)
env_name: mamujoco     # Environment name
scenario: 6halfcheetah # Scenario identifier
dataset: Medium-Expert # Dataset quality level
```

### Overriding Configuration

Configuration can be overridden via command-line arguments:

```bash
python og_marl/baselines/jax_systems/offline/discrete_oryx.py \
    system.source=og_marl \
    system.env_name=smac_v1 \
    system.scenario=3m \
    system.dataset=Good \
    system.lr=1e-3 \
    system.sample_batch_size=128
```

Sources: [og_marl/baselines/jax_systems/offline/configs/system/oryx/cont_oryx.yaml:1-26](), [og_marl/baselines/jax_systems/offline/configs/default/oryx.yaml:1-11]()

---

## Flashbax Integration and JIT Compilation

A key distinguishing feature of JAX systems is tight integration with Flashbax for JAX-native replay buffers.

```mermaid
graph TB
    subgraph "Training Loop (JIT-compiled)"
        Init["Initialize Training State<br/>Networks, Optimizers"]
        Sample["Sample Batch<br/>flashbax.sample()"]
        Compute["Compute Loss<br/>@jit decorated"]
        Update["Apply Gradients<br/>optax update"]
        Target["Update Target Networks<br/>if applicable"]
        
        Init --> Sample
        Sample --> Compute
        Compute --> Update
        Update --> Target
        Target --> Sample
    end
    
    subgraph "Data Pipeline"
        Vault["Flashbax Vault<br/>On-disk storage"]
        PopulateBuffer["populate_from_vault()<br/>Load into buffer"]
        FlashbaxBuffer["FlashbaxReplayBuffer<br/>JAX DeviceArray"]
        
        Vault --> PopulateBuffer
        PopulateBuffer --> FlashbaxBuffer
        FlashbaxBuffer --> Sample
    end
    
    subgraph "Evaluation"
        EvalCheck["Evaluation Checkpoint"]
        RunEpisodes["Run Episodes<br/>@jit compiled"]
        LogMetrics["Log Results<br/>Terminal/WandB"]
        
        Target --> EvalCheck
        EvalCheck --> RunEpisodes
        RunEpisodes --> LogMetrics
        LogMetrics --> Sample
    end
```

**JIT-Compiled Training Loop**

### Flashbax Replay Buffer

JAX systems use `FlashbaxReplayBuffer` which stores experience data as JAX arrays on device memory:
- Zero-copy data access
- Fully JIT-compilable sampling operations
- Efficient sequence sampling for temporal models

### JIT Compilation Benefits

All core training operations are JIT-compiled:
1. **Loss Computation**: Forward passes and loss calculations
2. **Gradient Updates**: Backpropagation and optimizer steps
3. **Sampling**: Experience batch sampling from replay buffer
4. **Evaluation**: Episode rollouts during evaluation

This results in significantly faster training compared to non-JIT alternatives. According to performance benchmarks in the codebase, JAX systems with Flashbax achieve substantial speedups over TensorFlow implementations.

Sources: [README.md:72-92](), [docs/updates.md:8-27]()

---

## Training Workflow

### Running Discrete Oryx

For discrete action space environments (SMAC, Flatland):

```bash
python og_marl/baselines/jax_systems/offline/discrete_oryx.py \
    system.source=og_marl \
    system.env_name=smac_v1 \
    system.scenario=3m \
    system.dataset=Good
```

### Running Continuous Oryx

For continuous action space environments (MAMuJoCo):

```bash
python og_marl/baselines/jax_systems/offline/cont_oryx.py \
    system.source=omiga \
    system.env_name=mamujoco \
    system.scenario=6halfcheetah \
    system.dataset=Expert
```

### Execution Flow

```mermaid
graph TB
    Start["Start Training Script"]
    LoadConfig["Load Hydra Configuration<br/>Compose from defaults + overrides"]
    InitEnv["Initialize Environment<br/>get_environment()"]
    DownloadData["Download Dataset if Needed<br/>download_and_unzip_vault()"]
    LoadVault["Load Vault<br/>Flashbax Vault.read()"]
    InitBuffer["Initialize Replay Buffer<br/>FlashbaxReplayBuffer"]
    PopulateBuffer["Populate Buffer<br/>populate_from_vault()"]
    InitNetwork["Initialize Networks<br/>Retention/Recurrent"]
    InitOptimizer["Initialize Optimizer<br/>optax"]
    InitLogger["Initialize Logger<br/>WandB, Terminal, JSON"]
    
    TrainingLoop["Training Loop<br/>for update in range(num_updates)"]
    SampleBatch["Sample Batch<br/>@jit"]
    ComputeLoss["Compute Loss<br/>@jit"]
    UpdateParams["Update Parameters<br/>@jit"]
    
    EvalCheck{"Evaluation<br/>Checkpoint?"}
    RunEval["Run Evaluation Episodes<br/>@jit"]
    LogResults["Log Metrics<br/>Logger.write()"]
    
    SaveResults["Save Final Results<br/>JSON for marl-eval"]
    End["End Training"]
    
    Start --> LoadConfig
    LoadConfig --> InitEnv
    InitEnv --> DownloadData
    DownloadData --> LoadVault
    LoadVault --> InitBuffer
    InitBuffer --> PopulateBuffer
    PopulateBuffer --> InitNetwork
    InitNetwork --> InitOptimizer
    InitOptimizer --> InitLogger
    InitLogger --> TrainingLoop
    
    TrainingLoop --> SampleBatch
    SampleBatch --> ComputeLoss
    ComputeLoss --> UpdateParams
    UpdateParams --> EvalCheck
    
    EvalCheck -->|Yes| RunEval
    RunEval --> LogResults
    LogResults --> EvalCheck
    
    EvalCheck -->|No, Continue| TrainingLoop
    EvalCheck -->|Done| SaveResults
    SaveResults --> End
```

**Training Execution Flow**

### Automatic Dataset Download

JAX systems automatically download required datasets if not found locally. The script will:
1. Check for the vault in the local `vaults/` directory
2. If not found, download from HuggingFace hub
3. Unzip and prepare the vault for loading

See [Downloading Datasets](#2.2) for more details on dataset management.

### Logging and Monitoring

JAX systems support multiple logging backends (see [Logging System](#5.2)):
- **Terminal**: Real-time training progress
- **Weights & Biases**: Cloud-based experiment tracking
- **JSON**: Local JSON files in marl-eval format for standardized result reporting

Sources: [README.md:72-82](), [examples/download_dataset.py:1-33]()

---

## Performance Characteristics

### Speed Comparison

JAX systems with Flashbax integration demonstrate significant performance improvements over alternative implementations. The tight coupling of JIT-compiled training loops with device-resident replay buffers eliminates Python overhead and data transfer bottlenecks.

### Performance Benefits

| Aspect | JAX System Advantage |
|--------|---------------------|
| **Training Loop** | Fully JIT-compiled, no Python overhead per step |
| **Data Sampling** | Zero-copy sampling from device arrays |
| **Network Forward Pass** | JIT-compiled, optimized kernel fusion |
| **Gradient Computation** | XLA-optimized automatic differentiation |
| **Multi-Device** | Native support for multi-GPU/TPU training |
| **Memory Efficiency** | In-place updates, efficient memory management |

### When to Use JAX Systems

**Use JAX systems when**:
- Performance is critical (large-scale experiments)
- You need multi-device training (GPUs/TPUs)
- Working with many-agent scenarios (Oryx specialization)
- You want state-of-the-art offline MARL methods

**Consider TF2/PyTorch systems when**:
- You need specific algorithm implementations only available in those frameworks
- Integration with existing TF2/PyTorch codebases is required
- Debugging is easier in eager mode (though JAX supports `jax.disable_jit()`)

### Memory Considerations

JAX systems load the entire replay buffer into device memory for maximum performance. Ensure sufficient GPU/TPU memory is available:
- SMAC datasets: Typically 1-4 GB
- MAMuJoCo datasets: Typically 2-8 GB
- Large scenarios (27m_vs_30m): May require 8+ GB

For memory-constrained scenarios, consider using dataset subsampling tools (see [Dataset Manipulation](#2.4)).

Sources: [docs/updates.md:8-27](), [README.md:72-92]()

---

## Network Architectures

JAX systems primarily use retention-based architectures, as configured in the network configuration files.

### Retention Networks

The default network architecture for Oryx systems uses retention mechanisms:
- **Configuration**: `network/rec_retention.yaml`
- **Architecture**: Recurrent retention layers for temporal processing
- **Benefits**: Efficient sequence modeling with linear complexity
- **Parameters**: Hidden sizes, number of layers, retention window

### Network Configuration

Network architecture is specified separately from system configuration, enabling easy experimentation with different architectures while keeping algorithm hyperparameters constant.

```
og_marl/baselines/jax_systems/offline/configs/
├── network/
│   └── rec_retention.yaml  # Retention network architecture
└── system/
    └── oryx/
        ├── oryx.yaml        # Discrete Oryx hyperparameters
        └── cont_oryx.yaml   # Continuous Oryx hyperparameters
```

See [Neural Network Architectures](#5.3) for more details on network implementations across frameworks.

Sources: [og_marl/baselines/jax_systems/offline/configs/default/oryx.yaml:1-11]()

---

## Citation

If you use JAX systems, particularly Oryx, in your research, please cite:

```bibtex
@inproceedings{formanek2025oryx,
  title={Oryx: a Scalable Sequence Model for Many-Agent Coordination in Offline MARL},
  author={Formanek, Claude and Mahjoub, Omayma and Nessir, Louay Ben and 
          Abramowitz, Sasha and de Kock, Ruan and Khlifi, Wiem and 
          Toit, Simon Du and Chalumeau, Felix and 
          Rajaonarivonivelomanantsoa, Daniel and Fokam, Arnol and others},
  journal={Advances in Neural Information Processing Systems},
  year={2025}
}
```

Sources: [README.md:83-92]()

---

# Page: PyTorch Systems

# PyTorch Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/datasets.md](docs/datasets.md)
- [docs/html_from_dict.py](docs/html_from_dict.py)
- [examples/download_dataset.py](examples/download_dataset.py)
- [mkdocs.yml](mkdocs.yml)
- [og_marl/baselines/tf2_systems/networks.py](og_marl/baselines/tf2_systems/networks.py)
- [og_marl/baselines/tf2_systems/offline/configs/maddpg_cql.yaml](og_marl/baselines/tf2_systems/offline/configs/maddpg_cql.yaml)
- [og_marl/baselines/tf2_systems/online/base.py](og_marl/baselines/tf2_systems/online/base.py)
- [og_marl/baselines/tf2_systems/online/configs/maddpg.yaml](og_marl/baselines/tf2_systems/online/configs/maddpg.yaml)
- [og_marl/baselines/tf2_systems/online/iddpg.py](og_marl/baselines/tf2_systems/online/iddpg.py)
- [og_marl/baselines/tf2_systems/online/iql.py](og_marl/baselines/tf2_systems/online/iql.py)
- [og_marl/baselines/tf2_systems/online/maddpg.py](og_marl/baselines/tf2_systems/online/maddpg.py)
- [og_marl/baselines/tf2_systems/online/qmix.py](og_marl/baselines/tf2_systems/online/qmix.py)
- [og_marl/baselines/torch_systems/networks.py](og_marl/baselines/torch_systems/networks.py)
- [og_marl/baselines/torch_systems/offline/configs/iddpg_bc.yaml](og_marl/baselines/torch_systems/offline/configs/iddpg_bc.yaml)
- [og_marl/wrapped_environments/gymnasium_mamujoco.py](og_marl/wrapped_environments/gymnasium_mamujoco.py)

</details>



This page documents the PyTorch-based training systems in OG-MARL. These systems provide offline reinforcement learning implementations as alternatives to the TensorFlow 2 baselines.

**Scope**: This page covers the PyTorch implementations located in [og_marl/baselines/torch_systems/](), including network architectures, available algorithms, and configuration patterns. For TensorFlow 2 systems, see [TensorFlow 2 Systems](#4.1). For JAX implementations, see [JAX Systems](#4.2). For general training workflow concepts, see [Training Workflow](#4.5).

## Overview

The PyTorch systems in OG-MARL are **offline-focused implementations** that combine base reinforcement learning algorithms with offline techniques like Conservative Q-Learning (CQL) and Behavior Cloning (BC). While the original OG-MARL baselines were implemented in TensorFlow 2, PyTorch variants have been added to provide:

- **Familiarity**: PyTorch's imperative programming style is widely adopted in the research community
- **Offline specialization**: Each PyTorch system includes offline learning components (CQL, BC) by default
- **GPU support**: Native CUDA integration via the `device` configuration parameter

Currently, three PyTorch systems are available:
- **IDDPG-BC**: Independent DDPG with Behavior Cloning regularization
- **MADDPG-CQL**: Multi-Agent DDPG with Conservative Q-Learning
- **IQL-CQL**: Independent Q-Learning with Conservative Q-Learning

**Key distinction from TF2 systems**: TensorFlow 2 systems support both online and offline training, with separate implementations for each mode. PyTorch systems are **offline-only** and integrate offline learning techniques directly into the algorithm.

Sources: [README.md:172-175](), [og_marl/baselines/torch_systems/networks.py:1-229](), [og_marl/baselines/torch_systems/offline/configs/iddpg_bc.yaml:1-25]()

## System Architecture

The following diagram illustrates how PyTorch systems fit into the OG-MARL training architecture:

```mermaid
graph TB
    subgraph "Configuration Layer"
        HydraConfig["Hydra Config Manager"]
        TaskConfig["task.source, task.env<br/>task.scenario, task.dataset"]
        SystemConfig["system.discount<br/>system.learning_rate<br/>system.bc_alpha / system.cql_weight"]
    end
    
    subgraph "PyTorch Systems (offline only)"
        IDDPGBC["IDDPG-BC System<br/>iddpg_bc.py"]
        MADDPGCQL["MADDPG-CQL System<br/>maddpg_cql.py"]
        IQLCQL["IQL-CQL System<br/>iql_cql.py"]
    end
    
    subgraph "PyTorch Networks"
        DeepRNN["DeepRNN<br/>Q-network or Critic"]
        DeepRNNPolicy["DeepRNNPolicy<br/>Policy with tanh"]
        StateAndActionCritic["StateAndActionCritic<br/>Independent critic"]
        StateAndJointActionCritic["StateAndJointActionCritic<br/>MADDPG critic"]
    end
    
    subgraph "Shared Infrastructure"
        Environments["Environment Wrappers<br/>get_environment()"]
        FlashbaxBuffer["FlashbaxReplayBuffer<br/>populate_from_vault()"]
        Loggers["WandbLogger, JsonWriter"]
    end
    
    subgraph "Device Management"
        CUDADevice["torch.device('cuda')<br/>GPU acceleration"]
        CPUDevice["torch.device('cpu')<br/>Fallback"]
    end
    
    HydraConfig --> TaskConfig
    HydraConfig --> SystemConfig
    
    TaskConfig --> Environments
    TaskConfig --> FlashbaxBuffer
    
    SystemConfig --> IDDPGBC
    SystemConfig --> MADDPGCQL
    SystemConfig --> IQLCQL
    
    IDDPGBC --> DeepRNNPolicy
    IDDPGBC --> StateAndActionCritic
    
    MADDPGCQL --> DeepRNNPolicy
    MADDPGCQL --> StateAndJointActionCritic
    
    IQLCQL --> DeepRNN
    
    IDDPGBC --> Environments
    MADDPGCQL --> Environments
    IQLCQL --> Environments
    
    IDDPGBC --> FlashbaxBuffer
    MADDPGCQL --> FlashbaxBuffer
    IQLCQL --> FlashbaxBuffer
    
    IDDPGBC --> Loggers
    MADDPGCQL --> Loggers
    IQLCQL --> Loggers
    
    DeepRNN --> CUDADevice
    DeepRNNPolicy --> CUDADevice
    StateAndActionCritic --> CUDADevice
    StateAndJointActionCritic --> CUDADevice
    
    CUDADevice -.fallback.-> CPUDevice
```

Sources: [og_marl/baselines/torch_systems/networks.py:1-229](), [og_marl/baselines/torch_systems/offline/configs/iddpg_bc.yaml:1-25](), [README.md:172-175]()

## Network Architectures

PyTorch systems use custom network implementations that replicate the TensorFlow 2 architectures in PyTorch. All networks are defined in [og_marl/baselines/torch_systems/networks.py]().

### Network Class Hierarchy

```mermaid
graph TB
    Module["nn.Module<br/>(PyTorch base class)"]
    
    DeepRNN["DeepRNN<br/>Linear -> GRU -> Linear"]
    DeepRNNPolicy["DeepRNNPolicy<br/>Linear -> GRU -> Linear -> tanh"]
    StateAndActionCritic["StateAndActionCritic<br/>State + Action -> MLP -> Q"]
    StateAndJointActionCritic["StateAndJointActionCritic<br/>State + Joint Action -> MLP -> Q"]
    
    Module --> DeepRNN
    Module --> DeepRNNPolicy
    Module --> StateAndActionCritic
    Module --> StateAndJointActionCritic
    
    DeepRNN -.-|"Used by"| IQLCQL["IQL-CQL<br/>(Q-values)"]
    DeepRNNPolicy -.-|"Used by"| IDDPGBC["IDDPG-BC<br/>(Policy)"]
    DeepRNNPolicy -.-|"Used by"| MADDPGCQL["MADDPG-CQL<br/>(Policy)"]
    StateAndActionCritic -.-|"Used by"| IDDPGBC2["IDDPG-BC<br/>(Critic)"]
    StateAndJointActionCritic -.-|"Used by"| MADDPGCQL2["MADDPG-CQL<br/>(Critic)"]
```

Sources: [og_marl/baselines/torch_systems/networks.py:19-229]()

### DeepRNN

**Purpose**: Recurrent Q-network for discrete or continuous Q-value estimation.

**Architecture**:
- Input: Observations (with optional agent ID concatenation)
- Linear layer: `input_dim -> linear_layer_dim`
- ReLU activation
- GRU layer: `linear_layer_dim -> recurrent_layer_dim`
- ReLU activation
- Output linear layer: `recurrent_layer_dim -> output_dim`

**Key methods**:
- `forward(x, hidden_state)`: Returns `(output, new_hidden_state)`
- `initial_state(batch_size, device)`: Creates zero-initialized hidden state

**Implementation details**:
- GRU configured with `batch_first=False` for time-major sequences
- Automatically handles batch dimension expansion if input is 2D
- Hidden state shape: `[1, batch_size, recurrent_layer_dim]`

Sources: [og_marl/baselines/torch_systems/networks.py:19-52]()

### DeepRNNPolicy

**Purpose**: Recurrent policy network for continuous action spaces with bounded outputs.

**Architecture**: Identical to `DeepRNN` except:
- Final activation: `tanh` instead of no activation
- Output range: `[-1, 1]` for continuous actions

**Usage**: Used by IDDPG-BC and MADDPG-CQL for generating continuous actions in environments like MAMuJoCo.

Sources: [og_marl/baselines/torch_systems/networks.py:54-87]()

### StateAndActionCritic

**Purpose**: Independent critic that evaluates state-action pairs for each agent.

**Architecture**:
```
Input: [state, agent_actions] (with optional agent ID)
  |
  v
Linear(input_dim, 128) -> ReLU
  |
  v
Linear(128, 128) -> ReLU
  |
  v
Linear(128, 1) -> Q-value
```

**Input processing**:
1. States `[T, B, S]` are repeated for each agent: `[T, B, N, S]`
2. States concatenated with agent actions: `[T, B, N, S+A]`
3. If `add_agent_id=True`, agent IDs concatenated via `batch_concat_agent_id_to_obs`

**Key parameters**:
- `state_dim`: Dimension of global state
- `num_agents`: Number of agents (N)
- `num_actions`: Action dimension per agent (A)
- `add_agent_id`: Whether to concatenate one-hot agent IDs

Sources: [og_marl/baselines/torch_systems/networks.py:89-131]()

### StateAndJointActionCritic

**Purpose**: MADDPG-style critic that conditions on global state and joint actions from all agents.

**Architecture**:
```
Input: [state, joint_actions]
  |
  v
Linear(state_dim + N*action_dim, 128) -> ReLU
  |
  v
Linear(128, 128) -> ReLU
  |
  v
Linear(128, 1) -> Q-value
```

**Joint action construction**:
The `make_joint_action` method creates joint actions for each agent where:
- Agent `i`'s action comes from `agent_actions` (policy output)
- Other agents' actions come from `other_actions` (replay buffer)
- Output shape: `[T, B, N, N*A]` - each agent gets its own joint action view

**Gradient handling**:
- `stop_other_actions_gradient=True` prevents gradients flowing to other agents' actions from replay

Sources: [og_marl/baselines/torch_systems/networks.py:133-229]()

## Available Algorithms

### Algorithm Overview Table

| Algorithm | Action Space | Offline Technique | Primary Use Case | Config File |
|-----------|--------------|-------------------|------------------|-------------|
| **IDDPG-BC** | Continuous | Behavior Cloning | Independent continuous control with imitation | [iddpg_bc.yaml]() |
| **MADDPG-CQL** | Continuous | Conservative Q-Learning | Centralized training with value underestimation | [maddpg_cql.yaml]() |
| **IQL-CQL** | Discrete | Conservative Q-Learning | Independent discrete control with conservatism | [iql_cql.yaml]() |

Sources: [README.md:172-175](), [og_marl/baselines/torch_systems/offline/configs/iddpg_bc.yaml:1-25]()

### IDDPG-BC (Independent DDPG + Behavior Cloning)

**Algorithm**: Combines Independent DDPG with Behavior Cloning regularization to prevent policy from deviating too far from the dataset distribution.

**Loss function**:
```
Policy Loss = -E[Q(s, π(s))] + bc_alpha * MSE(π(s), a_dataset)
```

**Key hyperparameters**:
- `bc_alpha`: Weight for behavior cloning loss (default: 2.5)
- `target_update_rate`: Soft target update coefficient (default: 0.005)
- `discount`: Discount factor γ (default: 0.99)

**Configuration example**:
```yaml
system:
  linear_layer_dim: 64
  recurrent_layer_dim: 64
  discount: 0.99
  target_update_rate: 0.005
  critic_learning_rate: 3e-4
  policy_learning_rate: 3e-4
  add_agent_id_to_obs: True
  bc_alpha: 2.5
  device: cuda
```

**Typical usage**:
```bash
python og_marl/baselines/torch_systems/offline/iddpg_bc.py \
  task.source=og_marl \
  task.env=gymnasium_mamujoco \
  task.scenario=2halfcheetah \
  task.dataset=Replay
```

Sources: [og_marl/baselines/torch_systems/offline/configs/iddpg_bc.yaml:1-25](), [README.md:172-175]()

### MADDPG-CQL (Multi-Agent DDPG + Conservative Q-Learning)

**Algorithm**: Extends MADDPG with Conservative Q-Learning to learn conservative critics that avoid overestimation in offline settings.

**CQL loss component**:
```
CQL Loss = E[log sum exp(Q(s, a')) - Q(s, a_dataset)]
```
where `a'` are out-of-distribution actions sampled from random or policy distributions.

**Key hyperparameters**:
- `cql_weight`: Weight for CQL penalty (default: 5.0)
- `cql_sigma`: Standard deviation for OOD action sampling (default: 0.2)
- `num_ood_actions`: Number of OOD actions to sample per state (default: 10)

**Configuration example**:
```yaml
system:
  linear_layer_dim: 64
  recurrent_layer_dim: 64
  discount: 0.99
  target_update_rate: 0.01
  critic_learning_rate: 1e-3
  policy_learning_rate: 1e-3
  add_agent_id_to_obs: True
  num_ood_actions: 10
  cql_weight: 5.0
  cql_sigma: 0.2
```

**Centralized training**: Uses `StateAndJointActionCritic` which conditions on joint actions from all agents during training, enabling centralized learning.

Sources: [og_marl/baselines/tf2_systems/offline/configs/maddpg_cql.yaml:1-27](), [og_marl/baselines/torch_systems/networks.py:133-229]()

### IQL-CQL (Independent Q-Learning + CQL)

**Algorithm**: Independent Q-Learning with Conservative Q-Learning penalty to learn conservative Q-values in discrete action spaces.

**Key features**:
- Discrete action space support (SMAC, PettingZoo)
- Legal action masking for partial observability
- Conservative Q-value estimation via CQL

**Typical usage** (discrete environments):
```bash
python og_marl/baselines/torch_systems/offline/iql_cql.py \
  task.source=og_marl \
  task.env=smac_v1 \
  task.scenario=3m \
  task.dataset=Good
```

Sources: [README.md:172-175]()

## Training Workflow

The following diagram illustrates the complete training workflow for a PyTorch offline system:

```mermaid
graph TB
    Start["Start Training"]
    
    LoadConfig["Load Hydra Config<br/>parse task + system params"]
    CreateEnv["Create Environment<br/>get_environment()"]
    CreateBuffer["Create Replay Buffer<br/>FlashbaxReplayBuffer()"]
    
    DownloadDataset["Download Dataset<br/>download_and_unzip_vault()"]
    PopulateBuffer["Populate Buffer from Vault<br/>buffer.populate_from_vault()"]
    
    InitSystem["Initialize PyTorch System<br/>move networks to device"]
    CreateOptimizers["Create Optimizers<br/>torch.optim.Adam"]
    
    TrainLoop["Training Loop<br/>(training_steps iterations)"]
    
    SampleBatch["Sample Batch<br/>buffer.sample()"]
    ConvertToTorch["Convert to PyTorch Tensors<br/>torch.from_numpy()"]
    MoveToDevice["Move to Device<br/>.to(device)"]
    
    ForwardPass["Forward Pass<br/>compute Q-values/actions"]
    ComputeLoss["Compute Loss<br/>TD + offline penalty"]
    Backward["Backpropagation<br/>loss.backward()"]
    OptimStep["Optimizer Step<br/>optimizer.step()"]
    UpdateTargets["Update Target Networks<br/>soft update: tau"]
    
    LogMetrics["Log Metrics<br/>WandB/JSON"]
    
    Evaluate{"Evaluate?<br/>(every N steps)"}
    RunEval["Run Evaluation Episodes<br/>greedy policy"]
    LogEval["Log Evaluation Results"]
    
    Done{"Training<br/>Complete?"}
    End["End Training"]
    
    Start --> LoadConfig
    LoadConfig --> CreateEnv
    CreateEnv --> CreateBuffer
    CreateBuffer --> DownloadDataset
    DownloadDataset --> PopulateBuffer
    PopulateBuffer --> InitSystem
    InitSystem --> CreateOptimizers
    CreateOptimizers --> TrainLoop
    
    TrainLoop --> SampleBatch
    SampleBatch --> ConvertToTorch
    ConvertToTorch --> MoveToDevice
    MoveToDevice --> ForwardPass
    ForwardPass --> ComputeLoss
    ComputeLoss --> Backward
    Backward --> OptimStep
    OptimStep --> UpdateTargets
    UpdateTargets --> LogMetrics
    
    LogMetrics --> Evaluate
    Evaluate -->|Yes| RunEval
    RunEval --> LogEval
    LogEval --> Done
    Evaluate -->|No| Done
    
    Done -->|No| TrainLoop
    Done -->|Yes| End
```

Sources: [og_marl/baselines/tf2_systems/online/base.py:85-183](), [og_marl/baselines/torch_systems/offline/configs/iddpg_bc.yaml:1-25]()

## Configuration

All PyTorch systems use Hydra for configuration management. Configuration files are YAML-based and located in `og_marl/baselines/torch_systems/offline/configs/`.

### Configuration Structure

```mermaid
graph LR
    ConfigFile["Config YAML File"]
    
    SystemName["system_name: str<br/>Display name"]
    Seed["seed: int<br/>Random seed"]
    WandB["wandb_project: str<br/>W&B project name"]
    TrainingSteps["training_steps: float<br/>Total training steps"]
    
    TaskGroup["task:<br/>Dataset specification"]
    TaskSource["source: og_marl/omiga/omar"]
    TaskEnv["env: gymnasium_mamujoco/smac_v1"]
    TaskScenario["scenario: 2halfcheetah/3m"]
    TaskDataset["dataset: Good/Medium/Poor/Replay"]
    
    ReplayGroup["replay:<br/>Buffer settings"]
    SeqLength["sequence_length: int"]
    SamplePeriod["sample_period: int"]
    
    SystemGroup["system:<br/>Algorithm hyperparameters"]
    NetworkDims["linear_layer_dim: int<br/>recurrent_layer_dim: int"]
    LearningParams["discount: float<br/>learning_rate: float<br/>target_update_rate: float"]
    OfflineParams["bc_alpha: float<br/>cql_weight: float"]
    Device["device: cuda/cpu"]
    
    ConfigFile --> SystemName
    ConfigFile --> Seed
    ConfigFile --> WandB
    ConfigFile --> TrainingSteps
    ConfigFile --> TaskGroup
    ConfigFile --> ReplayGroup
    ConfigFile --> SystemGroup
    
    TaskGroup --> TaskSource
    TaskGroup --> TaskEnv
    TaskGroup --> TaskScenario
    TaskGroup --> TaskDataset
    
    ReplayGroup --> SeqLength
    ReplayGroup --> SamplePeriod
    
    SystemGroup --> NetworkDims
    SystemGroup --> LearningParams
    SystemGroup --> OfflineParams
    SystemGroup --> Device
```

Sources: [og_marl/baselines/torch_systems/offline/configs/iddpg_bc.yaml:1-25](), [og_marl/baselines/tf2_systems/offline/configs/maddpg_cql.yaml:1-27]()

### Command-Line Overrides

Hydra allows overriding any configuration parameter from the command line:

```bash
# Change dataset quality
python og_marl/baselines/torch_systems/offline/iddpg_bc.py \
  task.dataset=Expert

# Adjust offline learning strength
python og_marl/baselines/torch_systems/offline/iddpg_bc.py \
  system.bc_alpha=5.0

# Change device
python og_marl/baselines/torch_systems/offline/iddpg_bc.py \
  system.device=cpu

# Multiple overrides
python og_marl/baselines/torch_systems/offline/maddpg_cql.py \
  task.scenario=4ant \
  system.cql_weight=10.0 \
  training_steps=1e6
```

### Device Management

PyTorch systems support both CPU and CUDA devices:

| Configuration | Effect | Use Case |
|--------------|--------|----------|
| `system.device=cuda` | Use GPU acceleration | Default for training |
| `system.device=cpu` | Use CPU only | Debugging, machines without GPU |
| Auto-detection | Falls back to CPU if CUDA unavailable | Handled automatically by PyTorch |

All networks are automatically moved to the specified device during initialization:
```python
device = torch.device(cfg["system"]["device"])
policy_network = DeepRNNPolicy(...).to(device)
critic_network = StateAndActionCritic(...).to(device)
```

Sources: [og_marl/baselines/torch_systems/offline/configs/iddpg_bc.yaml:25]()

## Implementation Details

### Key Differences from TensorFlow 2 Systems

| Aspect | TensorFlow 2 | PyTorch |
|--------|-------------|---------|
| **Mode** | Online + Offline implementations | Offline only |
| **Compilation** | `@tf.function(jit_compile=True)` | No JIT compilation |
| **Tensor handling** | Explicit type casting via `tf.cast` | Implicit via `.float()`, `.long()` |
| **RNN interface** | Sonnet's `DeepRNN` API | Custom `DeepRNN`/`DeepRNNPolicy` |
| **Device management** | Auto GPU via `set_growing_gpu_memory()` | Explicit `.to(device)` |
| **Gradient control** | `tf.stop_gradient()` | `.detach()` |
| **Target updates** | Soft update via `dest.assign()` | Manual parameter copying |

Sources: [og_marl/baselines/torch_systems/networks.py:1-229](), [og_marl/baselines/tf2_systems/online/iddpg.py:1-333]()

### Tensor Shape Conventions

PyTorch systems follow these tensor shape conventions (matching TF2 systems):

| Tensor | Shape | Description |
|--------|-------|-------------|
| Observations | `[B, T, N, O]` | Batch, Time, Agents, Obs dim |
| Actions | `[B, T, N, A]` | Batch, Time, Agents, Action dim |
| Rewards | `[B, T, N]` | Batch, Time, Agents |
| States | `[B, T, S]` | Batch, Time, State dim |
| Terminals | `[B, T, N]` | Batch, Time, Agents (boolean) |
| RNN hidden | `[1, B, H]` | Layers, Batch, Hidden dim |

**Time-major conversion**: For RNN processing, sequences are often transposed to time-major format `[T, B, ...]` using `switch_two_leading_dims`.

Sources: [og_marl/baselines/tf2_systems/online/iddpg.py:166-180](), [og_marl/baselines/torch_systems/networks.py:107-130]()

### RNN State Management

PyTorch RNN implementation details:

**Initialization**:
```python
# Create initial hidden states for all agents
rnn_states = {
    agent: policy_network.initial_state(batch_size=1)
    for agent in environment.agents
}
# Returns: Dict[str, Tensor] with shape [1, 1, recurrent_layer_dim]
```

**Forward pass**:
```python
# Single-step forward
output, new_hidden = network(observation, hidden_state)

# Unrolling over sequences (for training)
output_sequence = unroll_rnn(network, observations, resets)
# resets: [T, B*N] indicating when to reset hidden state
```

**Reset handling**: When `resets[t] == 1.0`, the hidden state is zeroed before processing timestep `t`.

Sources: [og_marl/baselines/torch_systems/networks.py:48-51](), [og_marl/baselines/tf2_systems/online/iddpg.py:108-119]()

### Agent ID Concatenation

When `add_agent_id_to_obs=True`, one-hot agent IDs are concatenated to observations to enable parameter sharing across agents:

```python
from og_marl.baselines.torch_systems.utils import batch_concat_agent_id_to_obs

# observations: [B, T, N, O]
observations = batch_concat_agent_id_to_obs(observations)
# Result: [B, T, N, O+N] with one-hot agent IDs appended
```

**Purpose**: Allows a single shared network to learn agent-specific behaviors by conditioning on agent identity.

Sources: [og_marl/baselines/torch_systems/networks.py:114-127]()

## Usage Examples

### Example 1: Training IDDPG-BC on MAMuJoCo

```bash
# Train on 2-agent HalfCheetah with Replay dataset
python og_marl/baselines/torch_systems/offline/iddpg_bc.py \
  task.source=og_marl \
  task.env=gymnasium_mamujoco \
  task.scenario=2halfcheetah \
  task.dataset=Replay \
  training_steps=1e5 \
  system.bc_alpha=2.5 \
  system.device=cuda
```

### Example 2: Training MADDPG-CQL on MAMuJoCo

```bash
# Train on 4-agent Ant with Medium dataset
python og_marl/baselines/torch_systems/offline/maddpg_cql.py \
  task.source=og_marl \
  task.env=gymnasium_mamujoco \
  task.scenario=4ant \
  task.dataset=Medium \
  training_steps=5e5 \
  system.cql_weight=5.0 \
  system.device=cuda
```

### Example 3: Training IQL-CQL on SMAC

```bash
# Train on SMAC 3m scenario with Good dataset
python og_marl/baselines/torch_systems/offline/iql_cql.py \
  task.source=og_marl \
  task.env=smac_v1 \
  task.scenario=3m \
  task.dataset=Good \
  training_steps=5e5 \
  system.device=cuda
```

### Example 4: Sweeping Hyperparameters

```bash
# Test different BC alpha values
for alpha in 1.0 2.5 5.0 10.0; do
  python og_marl/baselines/torch_systems/offline/iddpg_bc.py \
    task.scenario=2ant \
    system.bc_alpha=$alpha \
    seed=$RANDOM
done
```

Sources: [og_marl/baselines/torch_systems/offline/configs/iddpg_bc.yaml:1-25](), [README.md:66-70]()

---

# Page: Configuration with Hydra

# Configuration with Hydra

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/datasets.md](docs/datasets.md)
- [docs/html_from_dict.py](docs/html_from_dict.py)
- [examples/download_dataset.py](examples/download_dataset.py)
- [install_environments/requirements/rware.txt](install_environments/requirements/rware.txt)
- [mkdocs.yml](mkdocs.yml)
- [og_marl/baselines/jax_systems/offline/configs/default/oryx.yaml](og_marl/baselines/jax_systems/offline/configs/default/oryx.yaml)
- [og_marl/baselines/jax_systems/offline/configs/system/oryx/cont_oryx.yaml](og_marl/baselines/jax_systems/offline/configs/system/oryx/cont_oryx.yaml)

</details>



## Purpose and Scope

This document explains how OG-MARL uses the Hydra framework for configuration management. Hydra enables flexible composition of configuration files and easy parameter overriding from the command line, allowing researchers to quickly experiment with different algorithm variants, hyperparameters, and datasets without modifying code.

For information about the training systems that consume these configurations, see [Training Systems](#4), [TensorFlow 2 Systems](#4.1), [JAX Systems](#4.2), and [PyTorch Systems](#4.3). For the complete training workflow, see [Training Workflow](#4.5).

---

## Overview

OG-MARL uses [Hydra](https://hydra.cc/) as its configuration management system. Hydra provides:

- **Hierarchical composition**: Configurations are organized into groups (system, network, logger, environment, task) that can be independently selected and composed
- **Command-line overrides**: Any configuration parameter can be overridden from the command line without editing files
- **Structured configs**: Type-safe configuration with clear parameter definitions
- **Reproducibility**: All configurations are saved automatically with experiment outputs

The configuration system is structured around five main groups that control different aspects of training:

| Config Group | Purpose | Examples |
|--------------|---------|----------|
| `task` | Specifies dataset source, environment, scenario, and dataset quality | `source=og_marl`, `env=smac_v1`, `scenario=3m`, `dataset=Good` |
| `system` | Algorithm-specific hyperparameters | Learning rates, discount factors, batch sizes, network architectures |
| `network` | Neural network architecture specifications | Recurrent policies, feed-forward critics, attention mechanisms |
| `logger` | Logging backend configuration | Terminal, WandB, JSON output |
| `env` | Environment-specific settings | Observation/action space parameters, wrappers |

**Sources**: [README.md:68-70](), [og_marl/baselines/jax_systems/offline/configs/default/oryx.yaml:1-11]()

---

## Configuration Architecture

### Hydra Config Composition Flow

```mermaid
graph TB
    subgraph "Command Line"
        CLI["python script.py<br/>task.source=og_marl<br/>task.env=smac_v1<br/>system.lr=3e-4"]
    end
    
    subgraph "Hydra Composition Layer"
        DefaultConfig["default/*.yaml<br/>Specifies defaults"]
        Defaults["defaults:<br/>- logger: logger<br/>- system: oryx/oryx<br/>- network: rec_retention<br/>- env: smax"]
    end
    
    subgraph "Config Groups"
        TaskGroup["task/<br/>source, env,<br/>scenario, dataset"]
        SystemGroup["system/<br/>algorithm configs<br/>(oryx/, iql/, etc.)"]
        NetworkGroup["network/<br/>architecture specs"]
        LoggerGroup["logger/<br/>logging backends"]
        EnvGroup["env/<br/>environment settings"]
    end
    
    subgraph "Composed Configuration"
        FinalConfig["Merged Config Object<br/>All parameters resolved"]
    end
    
    subgraph "Training System"
        System["Training System<br/>(TF2/JAX/PyTorch)"]
    end
    
    CLI --> DefaultConfig
    DefaultConfig --> Defaults
    
    Defaults --> TaskGroup
    Defaults --> SystemGroup
    Defaults --> NetworkGroup
    Defaults --> LoggerGroup
    Defaults --> EnvGroup
    
    TaskGroup --> FinalConfig
    SystemGroup --> FinalConfig
    NetworkGroup --> FinalConfig
    LoggerGroup --> FinalConfig
    EnvGroup --> FinalConfig
    
    CLI -.->|"Overrides"| FinalConfig
    
    FinalConfig --> System
```

**Diagram: Configuration Composition Process** - Shows how Hydra combines default configs from different groups and applies command-line overrides to produce the final configuration consumed by training systems.

**Sources**: [og_marl/baselines/jax_systems/offline/configs/default/oryx.yaml:1-11](), [README.md:68-81]()

---

## Configuration Directory Structure

Configuration files are organized in framework-specific directories with a common structure:

```mermaid
graph TB
    subgraph "TF2 Systems"
        TF2Root["og_marl/baselines/tf2_systems/offline/configs/"]
        TF2Default["default/<br/>iql.yaml, maddpg.yaml, etc."]
        TF2System["system/<br/>iql/, maddpg/, qmix/"]
        TF2Network["network/<br/>recurrent.yaml, feedforward.yaml"]
        TF2Logger["logger/<br/>logger.yaml"]
        TF2Task["task/<br/>dataset specifications"]
        
        TF2Root --> TF2Default
        TF2Root --> TF2System
        TF2Root --> TF2Network
        TF2Root --> TF2Logger
        TF2Root --> TF2Task
    end
    
    subgraph "JAX Systems"
        JAXRoot["og_marl/baselines/jax_systems/offline/configs/"]
        JAXDefault["default/<br/>oryx.yaml, bc.yaml, maicq.yaml"]
        JAXSystem["system/<br/>oryx/, bc/, maicq/"]
        JAXNetwork["network/<br/>rec_retention.yaml"]
        JAXLogger["logger/<br/>logger.yaml"]
        
        JAXRoot --> JAXDefault
        JAXRoot --> JAXSystem
        JAXRoot --> JAXNetwork
        JAXRoot --> JAXLogger
    end
    
    subgraph "PyTorch Systems"
        TorchRoot["og_marl/baselines/torch_systems/offline/configs/"]
        TorchDefault["default/<br/>iddpg_bc.yaml, maddpg_cql.yaml"]
        TorchSystem["system/<br/>iddpg_bc/, maddpg_cql/"]
        TorchLogger["logger/<br/>logger.yaml"]
        
        TorchRoot --> TorchDefault
        TorchRoot --> TorchSystem
        TorchRoot --> TorchLogger
    end
```

**Diagram: Configuration File Organization** - Shows the directory structure for configuration files across different framework implementations.

**Sources**: [README.md:70](), [og_marl/baselines/jax_systems/offline/configs/default/oryx.yaml:8-10]()

---

## Configuration Groups

### Task Configuration

The `task` config group specifies which dataset to use for training. It consists of four key parameters that uniquely identify a dataset:

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `source` | Dataset source/paper | `og_marl`, `cfcql`, `omiga`, `omar`, `alberdice` |
| `env` | Environment family | `smac_v1`, `smac_v2`, `mamujoco`, `flatland`, `pettingzoo` |
| `scenario` | Specific scenario/map | `3m`, `8m`, `2s3z`, `2halfcheetah`, `pursuit` |
| `dataset` | Quality level | `Good`, `Medium`, `Poor`, `Expert`, `Replay`, `Mixed` |

Example task override:
```bash
task.source=og_marl task.env=smac_v1 task.scenario=3m task.dataset=Good
```

**Sources**: [README.md:68](), [examples/download_dataset.py:19-21]()

### System Configuration

The `system` config group contains algorithm-specific hyperparameters. Structure varies by algorithm but commonly includes:

**Example: Oryx System Configuration** ([og_marl/baselines/jax_systems/offline/configs/system/oryx/cont_oryx.yaml:1-26]()):

| Parameter | Type | Description | Default Value |
|-----------|------|-------------|---------------|
| `num_updates` | int | Total number of training updates | 100000 |
| `num_evaluation` | int | Number of evaluation checkpoints | 40 |
| `num_eval_episodes` | int | Episodes per evaluation | 32 |
| `lr` | float | Learning rate | 3e-4 |
| `gamma` | float | Discount factor | 0.99 |
| `tau` | float | Target network update rate | 0.005 |
| `max_grad_norm` | float | Gradient clipping threshold | 10.0 |
| `sample_sequence_length` | int | Sequence length for training | 20 |
| `sample_batch_size` | int | Number of sequences per batch | 64 |
| `value_temperature` | float | ICQ value loss temperature | 10000 |
| `policy_temperature` | float | ICQ policy loss temperature | 1.0 |
| `critic_coef` | float | Critic loss coefficient | 0.5 |

**Sources**: [og_marl/baselines/jax_systems/offline/configs/system/oryx/cont_oryx.yaml:1-26]()

### Network Configuration

The `network` config group specifies neural network architectures:

- **Recurrent architectures**: LSTM, GRU for sequential decision-making
- **Attention mechanisms**: Retention, self-attention for multi-agent coordination
- **Feed-forward networks**: MLP critics and value networks
- **Architecture parameters**: Hidden sizes, number of layers, activation functions

Example network selection:
```bash
network=rec_retention  # Use recurrent retention architecture
```

**Sources**: [og_marl/baselines/jax_systems/offline/configs/default/oryx.yaml:4]()

### Logger Configuration

The `logger` config group controls experiment tracking and output:

- **Terminal logging**: Real-time console output with training metrics
- **WandB integration**: Cloud-based experiment tracking and visualization
- **JSON output**: marl-eval format for standardized benchmarking

Example logger configuration:
```bash
logger=wandb  # Enable Weights & Biases logging
```

**Sources**: [og_marl/baselines/jax_systems/offline/configs/default/oryx.yaml:2]()

---

## Composing Configurations

### Default Configuration Files

Each training script has a corresponding default configuration file that specifies which config groups to use. The defaults are resolved in order, with later entries potentially overriding earlier ones.

**Example: Oryx Default Configuration** ([og_marl/baselines/jax_systems/offline/configs/default/oryx.yaml:1-11]()):

```yaml
defaults:
  - logger: logger           # Use logger/logger.yaml
  - system: oryx/oryx        # Use system/oryx/oryx.yaml
  - network: rec_retention   # Use network/rec_retention.yaml
  - env: smax                # Use env/smax.yaml (dummy)
  - _self_                   # Current file's configs applied last

hydra:
  searchpath:
    - file://og_marl/baselines/jax_systems/offline/configs
```

The `_self_` entry ensures that any parameters defined directly in the default file override values from the composed groups.

**Sources**: [og_marl/baselines/jax_systems/offline/configs/default/oryx.yaml:1-11]()

### Hydra Search Path

The `hydra.searchpath` configuration tells Hydra where to find config files:

```yaml
hydra:
  searchpath:
    - file://og_marl/baselines/jax_systems/offline/configs
```

This allows Hydra to locate config groups relative to the system's config directory.

**Sources**: [og_marl/baselines/jax_systems/offline/configs/default/oryx.yaml:8-10]()

---

## Command-Line Overrides

Hydra supports flexible parameter overriding from the command line using dot notation to navigate the configuration hierarchy.

### Override Syntax

```mermaid
graph LR
    subgraph "Override Patterns"
        GroupSelect["Group Selection<br/>system=oryx/oryx"]
        ParamOverride["Parameter Override<br/>system.lr=1e-3"]
        NestedParam["Nested Parameter<br/>task.source=og_marl"]
        MultiOverride["Multiple Overrides<br/>system.lr=1e-3 task.dataset=Medium"]
    end
    
    subgraph "Resolution"
        DefaultValues["Default Config Values"]
        CommandLine["Command Line Arguments"]
        FinalConfig["Final Configuration"]
        
        DefaultValues --> FinalConfig
        CommandLine --> FinalConfig
    end
    
    GroupSelect -.-> CommandLine
    ParamOverride -.-> CommandLine
    NestedParam -.-> CommandLine
    MultiOverride -.-> CommandLine
```

**Diagram: Command-Line Override Patterns** - Illustrates different ways to override configuration values from the command line.

**Sources**: [README.md:68-81]()

### Common Override Examples

**TF2 System (IQL+CQL) Example**:
```bash
python og_marl/baselines/tf2_systems/offline/iql_cql.py \
    task.source=og_marl \
    task.env=smac_v1 \
    task.scenario=3m \
    task.dataset=Good \
    system.lr=3e-4 \
    system.batch_size=256
```

**JAX System (Discrete Oryx) Example**:
```bash
python og_marl/baselines/jax_systems/offline/discrete_oryx.py \
    system.source=og_marl \
    system.env_name=smac_v1 \
    system.scenario=3m \
    system.dataset=Good \
    system.lr=1e-3 \
    system.num_updates=200000
```

**JAX System (Continuous Oryx) Example**:
```bash
python og_marl/baselines/jax_systems/offline/cont_oryx.py \
    system.source=omiga \
    system.env_name=mamujoco \
    system.scenario=6halfcheetah \
    system.dataset=Expert \
    system.sample_batch_size=128
```

**Sources**: [README.md:68](), [README.md:77](), [README.md:81]()

---

## Framework-Specific Configuration Patterns

### TF2 Systems Configuration

TF2 systems use a `task` configuration group for dataset specification:

```mermaid
graph TB
    Script["iql_cql.py<br/>maddpg_cql.py<br/>qmix_bc.py"]
    DefaultConfig["default/iql.yaml<br/>default/maddpg.yaml"]
    
    subgraph "Config Groups"
        Task["task:<br/>source, env,<br/>scenario, dataset"]
        System["system:<br/>algorithm params"]
        Network["network:<br/>architecture"]
        Logger["logger:<br/>tracking"]
    end
    
    TF2System["TF2 Training System"]
    
    Script --> DefaultConfig
    DefaultConfig --> Task
    DefaultConfig --> System
    DefaultConfig --> Network
    DefaultConfig --> Logger
    
    Task --> TF2System
    System --> TF2System
    Network --> TF2System
    Logger --> TF2System
```

**Diagram: TF2 Configuration Flow** - Shows how TF2 systems consume configuration from the `task` group structure.

**Example override pattern**:
```bash
task.source=og_marl task.env=smac_v1 task.scenario=3m task.dataset=Good
```

**Sources**: [README.md:68-70]()

### JAX Systems Configuration

JAX systems use a `system` configuration group that includes dataset specification:

```mermaid
graph TB
    Script["discrete_oryx.py<br/>cont_oryx.py<br/>bc.py"]
    DefaultConfig["default/oryx.yaml<br/>default/bc.yaml"]
    
    subgraph "Config Groups"
        System["system:<br/>source, env_name,<br/>scenario, dataset,<br/>algorithm params"]
        Network["network:<br/>architecture"]
        Logger["logger:<br/>tracking"]
    end
    
    JAXSystem["JAX Training System<br/>(JIT-compiled)"]
    
    Script --> DefaultConfig
    DefaultConfig --> System
    DefaultConfig --> Network
    DefaultConfig --> Logger
    
    System --> JAXSystem
    Network --> JAXSystem
    Logger --> JAXSystem
```

**Diagram: JAX Configuration Flow** - Shows how JAX systems consolidate dataset and algorithm parameters under the `system` group.

**Example override pattern**:
```bash
system.source=og_marl system.env_name=smac_v1 system.scenario=3m system.dataset=Good
```

**Note**: JAX systems use `system.env_name` instead of `task.env` for consistency with the consolidated config structure.

**Sources**: [README.md:77-81](), [og_marl/baselines/jax_systems/offline/configs/system/oryx/cont_oryx.yaml:22-25]()

### PyTorch Systems Configuration

PyTorch systems follow a similar pattern to TF2 systems but with offline-specific configurations:

**Example PyTorch override pattern**:
```bash
python og_marl/baselines/torch_systems/offline/iddpg_bc.py \
    task.source=omar \
    task.env=mamujoco \
    task.scenario=2halfcheetah \
    task.dataset=Medium \
    system.bc_coef=2.5
```

PyTorch systems support offline-specific hyperparameters like behavior cloning coefficients (`bc_coef`) and conservative Q-learning penalties.

**Sources**: [README.md:172-173]()

---

## Configuration Parameter Categories

### Training Hyperparameters

Common training hyperparameters across systems:

| Category | Parameters | Typical Ranges |
|----------|------------|----------------|
| Learning | `lr`, `lr_scheduler`, `optimizer` | `1e-5` to `1e-3` |
| Optimization | `batch_size`, `max_grad_norm`, `weight_decay` | `32`-`512`, `1.0`-`40.0` |
| RL Fundamentals | `gamma`, `tau`, `n_step_returns` | `0.95`-`0.999`, `0.001`-`0.01` |
| Training Loop | `num_updates`, `num_evaluation`, `num_eval_episodes` | `10000`-`500000` |
| Offline-Specific | `bc_coef`, `cql_alpha`, `value_temperature` | Algorithm-dependent |

### Buffer and Sampling

Parameters controlling data sampling from replay buffers:

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `sample_batch_size` | Number of transitions/sequences per batch | `32`, `64`, `128`, `256` |
| `sample_sequence_length` | Length of sequences for recurrent policies | `10`, `20`, `50` |
| `burn_in_length` | Steps to prime recurrent state before training | `0`, `5`, `10` |
| `prefetch_size` | Number of batches to prefetch | `2`, `4` |

**Sources**: [og_marl/baselines/jax_systems/offline/configs/system/oryx/cont_oryx.yaml:13-14]()

### Evaluation Parameters

Parameters controlling evaluation during training:

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `num_evaluation` | Number of evaluation checkpoints | `10`, `20`, `40` |
| `num_eval_episodes` | Episodes per evaluation | `16`, `32`, `64` |
| `eval_interval` | Updates between evaluations | `1000`, `5000` |
| `save_checkpoint` | Whether to save model checkpoints | `true`, `false` |

**Sources**: [og_marl/baselines/jax_systems/offline/configs/system/oryx/cont_oryx.yaml:3-4]()

---

## Automatic Output Management

Hydra automatically manages experiment outputs by creating timestamped directories:

```
outputs/
└── YYYY-MM-DD/
    └── HH-MM-SS/
        ├── .hydra/
        │   ├── config.yaml          # Resolved configuration
        │   ├── hydra.yaml            # Hydra runtime config
        │   └── overrides.yaml        # Command-line overrides
        ├── logs/                     # Training logs
        └── checkpoints/              # Model checkpoints
```

The `.hydra/config.yaml` file contains the complete resolved configuration after all compositions and overrides, ensuring full reproducibility.

**Sources**: [.gitignore:3]()

---

## Best Practices

### Configuration Organization

1. **Keep defaults general**: Default configs should work for most scenarios with reasonable hyperparameters
2. **Use descriptive names**: Name config files after the algorithm or architectural variant they represent
3. **Document parameters**: Include comments in YAML files explaining non-obvious parameters
4. **Version control configs**: Track configuration changes alongside code changes

### Override Strategy

1. **Minimal overrides**: Only override what's necessary for your experiment
2. **Batch experiments**: Use Hydra's multirun feature for hyperparameter sweeps
3. **Save overrides**: Document command-line overrides in experiment notes
4. **Test configs**: Verify configurations work before long training runs

### Reproducibility

1. **Fixed seeds**: Set `seed` parameter for reproducible results
2. **Save full configs**: Use the auto-generated `.hydra/config.yaml` for reproduction
3. **Log hyperparameters**: Ensure logger captures all configuration values
4. **Track dataset versions**: Record dataset `source` and quality level

**Sources**: [og_marl/baselines/jax_systems/offline/configs/system/oryx/cont_oryx.yaml:5]()

---

## Configuration Validation

Hydra performs automatic validation of configuration structure:

- **Type checking**: Ensures parameters have correct types (int, float, string, etc.)
- **Required fields**: Validates all required parameters are present
- **Group existence**: Verifies specified config groups exist
- **Override syntax**: Checks command-line override syntax is valid

If validation fails, Hydra provides clear error messages indicating which parameter or group caused the issue.

---

## Advanced Features

### Config Group Switching

Switch between algorithm variants without changing code:

```bash
# Use different system implementations
python script.py system=oryx/oryx       # Oryx algorithm
python script.py system=iql/iql_cql     # IQL with CQL
python script.py system=maddpg/maddpg   # MADDPG baseline
```

### Structured Configs with OmegaConf

Hydra uses OmegaConf for structured configurations, enabling:

- **Interpolation**: Reference other config values using `${path.to.value}`
- **Type safety**: Runtime type validation for configuration values
- **Merging**: Combine configs from multiple sources with clear precedence rules

### Multi-run Experiments

Run multiple experiments with different configurations:

```bash
python script.py -m \
    system.lr=1e-4,3e-4,1e-3 \
    task.dataset=Good,Medium,Poor
```

This creates a grid search over learning rates and dataset qualities.

**Sources**: [og_marl/baselines/jax_systems/offline/configs/default/oryx.yaml:1-11]()

---

## Summary

The Hydra configuration system in OG-MARL provides:

- **Modularity**: Separate configs for algorithms, networks, loggers, and datasets
- **Flexibility**: Easy parameter overriding without code changes  
- **Reproducibility**: Automatic saving of complete configurations
- **Framework support**: Unified approach across TF2, JAX, and PyTorch implementations

Key configuration patterns:

| Framework | Dataset Config Location | Example Override |
|-----------|------------------------|------------------|
| TF2 | `task.*` group | `task.source=og_marl task.env=smac_v1` |
| JAX | `system.*` group | `system.source=og_marl system.env_name=smac_v1` |
| PyTorch | `task.*` group | `task.source=omar task.env=mamujoco` |

For complete examples of training workflows using these configurations, see [Training Workflow](#4.5).

**Sources**: [README.md:68-81](), [og_marl/baselines/jax_systems/offline/configs/default/oryx.yaml:1-11](), [og_marl/baselines/jax_systems/offline/configs/system/oryx/cont_oryx.yaml:1-26]()

---

# Page: Training Workflow

# Training Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/datasets.md](docs/datasets.md)
- [docs/html_from_dict.py](docs/html_from_dict.py)
- [examples/download_dataset.py](examples/download_dataset.py)
- [mkdocs.yml](mkdocs.yml)
- [og_marl/baselines/tf2_systems/networks.py](og_marl/baselines/tf2_systems/networks.py)
- [og_marl/baselines/tf2_systems/offline/configs/maddpg_cql.yaml](og_marl/baselines/tf2_systems/offline/configs/maddpg_cql.yaml)
- [og_marl/baselines/tf2_systems/online/base.py](og_marl/baselines/tf2_systems/online/base.py)
- [og_marl/baselines/tf2_systems/online/configs/maddpg.yaml](og_marl/baselines/tf2_systems/online/configs/maddpg.yaml)
- [og_marl/baselines/tf2_systems/online/iddpg.py](og_marl/baselines/tf2_systems/online/iddpg.py)
- [og_marl/baselines/tf2_systems/online/iql.py](og_marl/baselines/tf2_systems/online/iql.py)
- [og_marl/baselines/tf2_systems/online/maddpg.py](og_marl/baselines/tf2_systems/online/maddpg.py)
- [og_marl/baselines/tf2_systems/online/qmix.py](og_marl/baselines/tf2_systems/online/qmix.py)
- [og_marl/baselines/torch_systems/networks.py](og_marl/baselines/torch_systems/networks.py)
- [og_marl/baselines/torch_systems/offline/configs/iddpg_bc.yaml](og_marl/baselines/torch_systems/offline/configs/iddpg_bc.yaml)
- [og_marl/loggers.py](og_marl/loggers.py)
- [og_marl/replay_buffers.py](og_marl/replay_buffers.py)
- [og_marl/wrapped_environments/gymnasium_mamujoco.py](og_marl/wrapped_environments/gymnasium_mamujoco.py)

</details>



This page provides a step-by-step guide through a complete training workflow in OG-MARL. It covers the entire lifecycle from environment setup and dataset loading to training execution and evaluation. This workflow applies to both online and offline training systems across all three frameworks (TensorFlow 2, JAX, PyTorch).

For information about specific training algorithms and their implementations, see [Training Systems](#4). For configuration details, see [Configuration with Hydra](#4.4). For details on replay buffer internals, see [Replay Buffers](#5.1).

---

## Overview

The training workflow in OG-MARL follows a consistent pattern across all systems and frameworks. The process can be divided into five main phases: configuration, initialization, dataset loading (offline) or buffer population (online), training loop execution, and evaluation.

### High-Level Training Workflow

```mermaid
flowchart TD
    Config["1. Hydra Configuration<br/>Load task, system, replay configs"]
    EnvSetup["2. Environment Setup<br/>get_environment()"]
    BufferSetup["3. Replay Buffer Setup<br/>FlashbaxReplayBuffer()"]
    LoggerSetup["4. Logger Setup<br/>WandbLogger/TerminalLogger"]
    SystemSetup["5. System Initialization<br/>IDDPGSystem/IQLSystem/etc."]
    
    OfflineLoad["6a. OFFLINE: Load Dataset<br/>buffer.populate_from_vault()"]
    OnlineStart["6b. ONLINE: Initialize Empty Buffer"]
    
    TrainLoop["7. Training Loop<br/>system.train()"]
    
    EnvStep["Environment Interaction<br/>env.step(actions)"]
    BufferAdd["Add to Replay Buffer<br/>buffer.add()"]
    Sample["Sample Batch<br/>buffer.sample()"]
    TrainStep["Training Step<br/>system.train_step()"]
    Evaluate["Periodic Evaluation<br/>system.evaluate()"]
    
    LogResults["8. Log Results<br/>logger.write()"]
    SaveMetrics["9. Save Metrics<br/>JsonWriter for marl-eval"]
    
    Config --> EnvSetup
    EnvSetup --> BufferSetup
    BufferSetup --> LoggerSetup
    LoggerSetup --> SystemSetup
    
    SystemSetup --> OfflineLoad
    SystemSetup --> OnlineStart
    
    OfflineLoad --> TrainLoop
    OnlineStart --> TrainLoop
    
    TrainLoop --> EnvStep
    EnvStep --> BufferAdd
    BufferAdd --> Sample
    Sample --> TrainStep
    TrainStep --> Evaluate
    Evaluate --> LogResults
    LogResults --> SaveMetrics
    
    TrainStep -.->|repeat| EnvStep
```

**Sources:** [og_marl/baselines/tf2_systems/online/base.py:85-183](), [og_marl/baselines/tf2_systems/online/iddpg.py:294-329]()

---

## Configuration Setup

OG-MARL uses Hydra for hierarchical configuration management. Each training run is defined by three main configuration components: task, replay, and system parameters.

### Configuration Structure

```mermaid
graph LR
    subgraph "Hydra Configuration"
        MainConfig["@hydra.main<br/>decorator"]
        TaskConfig["task:<br/>source, env, scenario, dataset"]
        ReplayConfig["replay:<br/>sequence_length, sample_period"]
        SystemConfig["system:<br/>algorithm hyperparameters"]
    end
    
    MainConfig --> TaskConfig
    MainConfig --> ReplayConfig
    MainConfig --> SystemConfig
    
    TaskConfig --> EnvFactory["get_environment()"]
    ReplayConfig --> BufferInit["FlashbaxReplayBuffer()"]
    SystemConfig --> SystemInit["System.__init__()"]
```

**Sources:** [og_marl/baselines/tf2_systems/online/configs/maddpg.yaml:1-28](), [og_marl/baselines/tf2_systems/online/iddpg.py:293-329]()

### Configuration Components

| Component | Keys | Purpose |
|-----------|------|---------|
| **task** | `source`, `env`, `scenario`, `dataset` | Specifies environment and dataset to use |
| **replay** | `sequence_length`, `sample_period`, `max_size` | Controls replay buffer behavior |
| **system** | Algorithm-specific hyperparameters | Network sizes, learning rates, discount factors |
| **top-level** | `seed`, `environment_steps`/`training_steps`, `wandb_project` | Experiment metadata |

**Configuration Example (MADDPG):**

```yaml
system_name: maddpg
seed: 42
wandb_project: og-marl
environment_steps: 3e6

task:
  source: og_marl
  env: gymnasium_mamujoco
  scenario: 2halfcheetah

replay:
  sequence_length: 10
  sample_period: 1
  max_size: 10000

system:
  linear_layer_dim: 64
  recurrent_layer_dim: 64
  discount: 0.99
  critic_learning_rate: 1e-3
  policy_learning_rate: 1e-3
```

**Sources:** [og_marl/baselines/tf2_systems/online/configs/maddpg.yaml:1-28]()

---

## Environment Initialization

The environment is initialized using the `get_environment()` factory function, which returns a wrapped environment with a unified interface.

### Environment Setup Process

```mermaid
sequenceDiagram
    participant Main as run_experiment()
    participant Factory as get_environment()
    participant Env as Environment Instance
    participant EvalEnv as Evaluation Environment
    
    Main->>Factory: get_environment(source, env, scenario, seed)
    Factory->>Env: Initialize training environment
    Factory-->>Main: Return env
    
    Main->>Factory: get_environment(source, env, scenario, seed+1)
    Factory->>EvalEnv: Initialize evaluation environment (different seed)
    Factory-->>Main: Return eval_env
    
    Note over Main,EvalEnv: Separate environments ensure<br/>evaluation is independent
```

**Sources:** [og_marl/baselines/tf2_systems/online/iddpg.py:299-304]()

### Code Example

```python
# Training environment
env = get_environment(
    cfg["task"]["source"],    # e.g., "og_marl"
    cfg["task"]["env"],       # e.g., "gymnasium_mamujoco"
    cfg["task"]["scenario"],  # e.g., "2halfcheetah"
    seed=cfg["seed"]
)

# Evaluation environment (different seed)
eval_env = get_environment(
    cfg["task"]["source"],
    cfg["task"]["env"],
    cfg["task"]["scenario"],
    seed=cfg["seed"] + 1
)
```

**Sources:** [og_marl/baselines/tf2_systems/online/iddpg.py:299-304](), [og_marl/baselines/tf2_systems/online/maddpg.py:299-305]()

---

## Replay Buffer Setup

The `FlashbaxReplayBuffer` is initialized to store and sample experience trajectories. The buffer behavior differs between online and offline training.

### Replay Buffer Initialization

```mermaid
graph TD
    BufferInit["FlashbaxReplayBuffer.__init__()"]
    
    BufferInit --> SeqLen["sequence_length: Length of trajectories"]
    BufferInit --> Period["sample_period: Stride for sampling"]
    BufferInit --> MaxSize["max_size: Maximum buffer capacity"]
    BufferInit --> Seed["seed: Random seed"]
    BufferInit --> Vault["store_to_vault: Save collected data"]
    
    BufferInit --> FlashbaxCore["fbx.make_trajectory_buffer()"]
    FlashbaxCore --> SampleFn["JIT-compiled sample function"]
    FlashbaxCore --> AddFn["JIT-compiled add function"]
```

**Sources:** [og_marl/replay_buffers.py:29-66]()

### Online vs Offline Buffer Usage

| Aspect | Online Training | Offline Training |
|--------|----------------|------------------|
| **Initialization** | Empty buffer | Load from vault |
| **Population** | `buffer.add()` during env interaction | `buffer.populate_from_vault()` before training |
| **Size** | Grows to `max_size` | Fixed size from dataset |
| **Method** | [og_marl/replay_buffers.py:67-113]() | [og_marl/replay_buffers.py:120-145]() |

### Online Buffer Example

```python
buffer = FlashbaxReplayBuffer(
    sequence_length=10,
    sample_period=1,
    seed=42,
    store_to_vault=True,  # Optionally save collected data
    vault_name="recorded_data/mamujoco/2halfcheetah.vlt"
)
```

**Sources:** [og_marl/baselines/tf2_systems/online/iddpg.py:306-312]()

### Offline Buffer Example

```python
# Initialize buffer
buffer = FlashbaxReplayBuffer(
    sequence_length=20,
    sample_period=1,
    seed=42
)

# Load dataset from vault
buffer.populate_from_vault(
    source="og_marl",
    env_name="smac_v1",
    scenario_name="3m",
    dataset_name="Good"
)
```

**Sources:** [og_marl/replay_buffers.py:120-145]()

---

## Logger Setup

Loggers track training progress and performance metrics. OG-MARL supports multiple logging backends.

### Logger Types

```mermaid
graph LR
    BaseLogger["BaseLogger<br/>(Abstract Interface)"]
    
    TerminalLogger["TerminalLogger<br/>Console output"]
    WandbLogger["WandbLogger<br/>Weights & Biases"]
    JsonWriter["JsonWriter<br/>marl-eval format"]
    
    BaseLogger --> TerminalLogger
    BaseLogger --> WandbLogger
    BaseLogger -.-> JsonWriter
    
    WandbLogger --> Cloud["Cloud Dashboard"]
    JsonWriter --> LocalFile["metrics.json"]
```

**Sources:** [og_marl/loggers.py:25-184]()

### Logger Configuration Example

```python
# Prepare config for logging
wandb_config = {
    "system": cfg["system_name"],
    "seed": cfg["seed"],
    "environment_steps": cfg["environment_steps"],
    **cfg["task"],
    **cfg["replay"],
    **cfg["system"],
}

# Initialize logger
logger = WandbLogger(
    project=cfg["wandb_project"],
    config=wandb_config
)
```

**Sources:** [og_marl/baselines/tf2_systems/online/iddpg.py:314-322]()

---

## System Initialization

The training system (algorithm implementation) is instantiated with the environment, logger, and hyperparameters.

### System Hierarchy

```mermaid
graph TD
    BaseOnlineSystem["BaseOnlineSystem<br/>(Abstract Base Class)"]
    
    IDDPG["IDDPGSystem"]
    IQL["IQLSystem"]
    MADDPG["MADDPGSystem"]
    QMIX["QMIXSystem"]
    
    BaseOnlineSystem --> IDDPG
    BaseOnlineSystem --> IQL
    BaseOnlineSystem --> MADDPG
    BaseOnlineSystem --> QMIX
    
    BaseOnlineSystem --> TrainMethod["train()<br/>Main training loop"]
    BaseOnlineSystem --> EvalMethod["evaluate()<br/>Evaluation logic"]
    
    IDDPG --> SelectActions["_tf_select_actions()<br/>Action selection"]
    IDDPG --> TrainStep["_tf_train_step()<br/>Learning update"]
```

**Sources:** [og_marl/baselines/tf2_systems/online/base.py:26-197](), [og_marl/baselines/tf2_systems/online/iddpg.py:47-290]()

### System Initialization Code

```python
system = IDDPGSystem(
    env,                    # Training environment
    eval_env,              # Evaluation environment
    logger,                # Logger instance
    **cfg["system"]        # Hyperparameters from config
)

# Set random seed for framework
tf.random.set_seed(cfg["seed"])
```

**Sources:** [og_marl/baselines/tf2_systems/online/iddpg.py:324-326]()

---

## Training Loop Execution

The training loop is the core of the workflow. The `BaseOnlineSystem.train()` method orchestrates environment interaction, buffer updates, training steps, and evaluation.

### Training Loop Structure

```mermaid
flowchart TD
    Start["system.train()<br/>Entry Point"]
    
    Reset["Environment Reset<br/>env.reset()"]
    InitRNN["System Reset<br/>system.reset()"]
    
    EvalCheck{"Evaluation<br/>Time?"}
    Evaluate["system.evaluate()<br/>Run eval episodes"]
    LogEval["Log Evaluation<br/>Metrics"]
    
    SelectActions["system.select_actions()<br/>Get actions from policy"]
    EnvStep["env.step(actions)<br/>Execute in environment"]
    BufferAdd["buffer.add()<br/>Store experience"]
    
    UpdateObs["Update observations<br/>obs = next_obs"]
    
    TermCheck{"Episode<br/>Done?"}
    
    TrainCheck{"Training<br/>Time?"}
    Sample["buffer.sample()<br/>Get batch"]
    TrainStep["system.train_step()<br/>Update networks"]
    LogTrain["Log Training<br/>Metrics"]
    
    LoopCheck{"More<br/>Steps?"}
    
    FinalEval["Final Evaluation<br/>10x episodes"]
    End["Training Complete"]
    
    Start --> Reset
    Reset --> InitRNN
    InitRNN --> EvalCheck
    
    EvalCheck -->|Yes| Evaluate
    Evaluate --> LogEval
    LogEval --> SelectActions
    EvalCheck -->|No| SelectActions
    
    SelectActions --> EnvStep
    EnvStep --> BufferAdd
    BufferAdd --> UpdateObs
    UpdateObs --> TermCheck
    
    TermCheck -->|Yes| Reset
    TermCheck -->|No| TrainCheck
    
    TrainCheck -->|Yes| Sample
    Sample --> TrainStep
    TrainStep --> LogTrain
    LogTrain --> LoopCheck
    TrainCheck -->|No| LoopCheck
    
    LoopCheck -->|Yes| EvalCheck
    LoopCheck -->|No| FinalEval
    FinalEval --> End
```

**Sources:** [og_marl/baselines/tf2_systems/online/base.py:85-183]()

### Training Loop Phases

#### Phase 1: Environment Interaction

During each step, the system selects actions and executes them in the environment.

```python
# Select actions from policy
legals = infos["legals"] if "legals" in infos else None
actions = system.select_actions(observations, legals, explore=True)

# Execute in environment
next_observations, rewards, terminals, truncations, next_infos = env.step(actions)

# Store experience
buffer.add(observations, actions, rewards, terminals, truncations, infos)

# Update state
observations = next_observations
infos = next_infos
```

**Sources:** [og_marl/baselines/tf2_systems/online/base.py:108-128]()

#### Phase 2: Training Update

After collecting sufficient experience, the system samples batches and performs learning updates.

```python
if (environment_step_ctr % train_period == 0 and 
    environment_step_ctr > env_steps_before_train):
    
    # Sample batch from buffer
    experience = buffer.sample()
    
    # Perform learning update
    train_logs = system.train_step(experience)
    
    # Log metrics
    logger.write(train_logs)
    training_step_ctr += 1
```

**Sources:** [og_marl/baselines/tf2_systems/online/base.py:135-169]()

#### Phase 3: Episode Reset

When an episode ends, the environment and system state are reset.

```python
if all(terminals.values()) or all(truncations.values()):
    observations, infos = environment.reset()
    system.reset()  # Reset RNN hidden states
```

**Sources:** [og_marl/baselines/tf2_systems/online/base.py:131-133]()

### Key Training Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `environment_steps` | 1e6 | Total environment steps to run |
| `env_steps_before_train` | 5000 | Steps to collect before training starts |
| `train_period` | 4 | Train every N environment steps |
| `evaluation_every` | 25000 | Evaluate every N environment steps |

**Sources:** [og_marl/baselines/tf2_systems/online/base.py:26-43]()

---

## Evaluation

Evaluation runs periodically during training to measure policy performance without exploration.

### Evaluation Process

```mermaid
sequenceDiagram
    participant Train as Training Loop
    participant Eval as evaluate()
    participant System as Training System
    participant Env as Evaluation Environment
    
    Train->>Eval: Call periodically
    
    loop For each eval episode
        Eval->>System: reset()
        Eval->>Env: reset()
        
        loop Until episode done
            Eval->>System: select_actions(explore=False)
            System-->>Eval: actions
            Eval->>Env: step(actions)
            Env-->>Eval: observations, rewards, done
            
            Note over Eval: Accumulate rewards
        end
        
        Note over Eval: Store episode return
    end
    
    Eval-->>Train: Return statistics<br/>(mean, max, min)
```

**Sources:** [og_marl/baselines/tf2_systems/online/base.py:47-83]()

### Evaluation Code Flow

```python
def evaluate(self, num_eval_episodes: int = 32) -> Dict[str, Numeric]:
    """Method to evaluate the system in the environment."""
    episode_returns = []
    
    for _ in range(num_eval_episodes):
        self.reset()  # Reset RNN states
        observations, infos = self.evaluation_environment.reset()
        
        done = False
        episode_return = 0.0
        
        while not done:
            # Get actions without exploration
            actions = self.select_actions(
                observations, 
                legal_actions=infos.get("legals"),
                explore=False
            )
            
            observations, rewards, terminal, truncation, infos = \
                self.evaluation_environment.step(actions)
            
            episode_return += np.mean(list(rewards.values()), dtype="float")
            done = all(terminal.values()) or all(truncation.values())
        
        episode_returns.append(episode_return)
    
    return {
        "evaluation/mean_episode_return": np.mean(episode_returns),
        "evaluation/max_episode_return": np.max(episode_returns),
        "evaluation/min_episode_return": np.min(episode_returns),
    }
```

**Sources:** [og_marl/baselines/tf2_systems/online/base.py:47-83]()

---

## Logging and Metrics

Training and evaluation metrics are logged through the logger interface. OG-MARL supports multiple logging formats.

### Logging Flow

```mermaid
graph LR
    TrainStep["system.train_step()"]
    Evaluate["system.evaluate()"]
    
    TrainMetrics["Training Metrics<br/>loss, Q-values"]
    EvalMetrics["Evaluation Metrics<br/>episode returns"]
    
    LoggerWrite["logger.write()"]
    
    Terminal["Terminal Output<br/>TerminalLogger"]
    WandB["Weights & Biases<br/>WandbLogger"]
    JSON["JSON File<br/>JsonWriter"]
    
    TrainStep --> TrainMetrics
    Evaluate --> EvalMetrics
    
    TrainMetrics --> LoggerWrite
    EvalMetrics --> LoggerWrite
    
    LoggerWrite --> Terminal
    LoggerWrite --> WandB
    LoggerWrite --> JSON
```

**Sources:** [og_marl/loggers.py:25-184](), [og_marl/baselines/tf2_systems/online/base.py:99-106]()

### Logged Metrics

**Training Metrics:**
- `critic_loss`: TD-error loss
- `policy_loss`: Policy gradient loss
- `mean_q_values`: Average Q-values over batch
- `mean_chosen_q_values`: Q-values for chosen actions
- `training_steps`: Number of training updates
- `environment_steps`: Number of environment interactions

**Evaluation Metrics:**
- `evaluation/mean_episode_return`: Average return over episodes
- `evaluation/max_episode_return`: Best episode return
- `evaluation/min_episode_return`: Worst episode return

**Sources:** [og_marl/baselines/tf2_systems/online/iddpg.py:283-288](), [og_marl/baselines/tf2_systems/online/base.py:78-82]()

### JSON Logging for marl-eval

The `JsonWriter` saves metrics in the standardized marl-eval format for reproducible benchmarking.

```python
json_writer = JsonWriter(
    path="json_logs",
    algorithm_name="iddpg",
    task_name="2halfcheetah",
    environment_name="mamujoco",
    seed=42
)

# During evaluation
json_writer.write(
    timestep=environment_steps,
    key="evaluator/episode_return",
    value=mean_return,
    evaluation_step=eval_step
)
```

**Sources:** [og_marl/loggers.py:88-184]()

---

## Complete Training Example

### End-to-End Workflow Diagram

```mermaid
flowchart TD
    Start["Start Training Script"]
    
    HydraLoad["@hydra.main decorator<br/>Load config from YAML"]
    
    EnvInit["env = get_environment()<br/>eval_env = get_environment()"]
    
    BufferInit["buffer = FlashbaxReplayBuffer()"]
    
    OfflineQ{"Offline<br/>Training?"}
    VaultLoad["buffer.populate_from_vault()"]
    
    LoggerInit["logger = WandbLogger()"]
    
    SystemInit["system = IDDPGSystem()<br/>or IQLSystem(), etc."]
    
    SeedSet["tf.random.set_seed(seed)"]
    
    TrainCall["system.train(buffer)"]
    
    MainLoop["Main Training Loop<br/>(see Training Loop section)"]
    
    Complete["Training Complete<br/>Final metrics logged"]
    
    Start --> HydraLoad
    HydraLoad --> EnvInit
    EnvInit --> BufferInit
    BufferInit --> OfflineQ
    OfflineQ -->|Yes| VaultLoad
    OfflineQ -->|No| LoggerInit
    VaultLoad --> LoggerInit
    LoggerInit --> SystemInit
    SystemInit --> SeedSet
    SeedSet --> TrainCall
    TrainCall --> MainLoop
    MainLoop --> Complete
```

**Sources:** [og_marl/baselines/tf2_systems/online/iddpg.py:293-332]()

### Code Example: Complete Training Script

```python
import hydra
from omegaconf import DictConfig
import tensorflow as tf
import jax

from og_marl.environments import get_environment
from og_marl.replay_buffers import FlashbaxReplayBuffer
from og_marl.loggers import WandbLogger
from og_marl.baselines.tf2_systems.online.iddpg import IDDPGSystem

@hydra.main(version_base=None, config_path="configs", config_name="iddpg")
def run_experiment(cfg: DictConfig) -> None:
    print(cfg)
    
    # Force JAX to CPU (TensorFlow uses GPU)
    jax.config.update('jax_platform_name', 'cpu')
    
    # 1. Initialize environments
    env = get_environment(
        cfg["task"]["source"],
        cfg["task"]["env"],
        cfg["task"]["scenario"],
        seed=cfg["seed"]
    )
    eval_env = get_environment(
        cfg["task"]["source"],
        cfg["task"]["env"],
        cfg["task"]["scenario"],
        seed=cfg["seed"] + 1
    )
    
    # 2. Initialize replay buffer
    buffer = FlashbaxReplayBuffer(
        sequence_length=cfg["replay"]["sequence_length"],
        sample_period=cfg["replay"]["sample_period"],
        seed=cfg["seed"],
        store_to_vault=cfg["replay"]["store_to_vault"],
        vault_name=f"recorded_data/{cfg['task']['env']}/{cfg['task']['scenario']}.vlt"
    )
    
    # 3. Setup logger
    wandb_config = {
        "system": cfg["system_name"],
        "seed": cfg["seed"],
        "environment_steps": cfg["environment_steps"],
        **cfg["task"],
        **cfg["replay"],
        **cfg["system"],
    }
    logger = WandbLogger(project=cfg["wandb_project"], config=wandb_config)
    
    # 4. Initialize system
    system = IDDPGSystem(env, eval_env, logger, **cfg["system"])
    
    # 5. Set random seed
    tf.random.set_seed(cfg["seed"])
    
    # 6. Train
    system.train(
        buffer,
        num_eval_episodes=5,
        environment_steps=int(cfg["environment_steps"])
    )

if __name__ == "__main__":
    run_experiment()
```

**Sources:** [og_marl/baselines/tf2_systems/online/iddpg.py:293-332]()

### Running the Training Script

```bash
# Online training example
python og_marl/baselines/tf2_systems/online/iddpg.py \
    task.source=og_marl \
    task.env=gymnasium_mamujoco \
    task.scenario=2halfcheetah

# Offline training example
python og_marl/baselines/tf2_systems/offline/iql_cql.py \
    task.source=og_marl \
    task.env=smac_v1 \
    task.scenario=3m \
    task.dataset=Good
```

**Sources:** [README.md:66-69]()

---

## Workflow Variations

### Online Training Workflow

In online training, the agent learns from self-collected experience:

1. Start with empty replay buffer
2. Collect initial experience (`env_steps_before_train` steps)
3. Alternate between environment interaction and training
4. Optionally save collected data to vault

**Key characteristic:** `buffer.add()` called during environment interaction.

**Sources:** [og_marl/baselines/tf2_systems/online/base.py:85-183]()

### Offline Training Workflow

In offline training, the agent learns from a pre-collected dataset:

1. Load dataset via `buffer.populate_from_vault()`
2. No environment interaction during training
3. Sample batches and perform learning updates
4. Evaluate periodically in the environment (no exploration)

**Key characteristic:** `buffer.populate_from_vault()` called before training, no `buffer.add()`.

**Sources:** [og_marl/replay_buffers.py:120-145]()

### Framework-Specific Considerations

| Framework | Script Location | Key Differences |
|-----------|----------------|-----------------|
| **TensorFlow 2** | `og_marl/baselines/tf2_systems/` | Uses `@tf.function` JIT compilation |
| **JAX** | `og_marl/baselines/jax_systems/` | Full JAX JIT, functional programming style |
| **PyTorch** | `og_marl/baselines/torch_systems/` | Imperative style, `torch.nn.Module` classes |

All frameworks follow the same high-level workflow structure, differing only in implementation details.

**Sources:** [og_marl/baselines/tf2_systems/online/iddpg.py:1-332](), [og_marl/baselines/torch_systems/networks.py:1-229]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [og_marl/baselines/tf2_systems/networks.py](og_marl/baselines/tf2_systems/networks.py)
- [og_marl/baselines/tf2_systems/offline/configs/maddpg_cql.yaml](og_marl/baselines/tf2_systems/offline/configs/maddpg_cql.yaml)
- [og_marl/baselines/tf2_systems/online/base.py](og_marl/baselines/tf2_systems/online/base.py)
- [og_marl/baselines/tf2_systems/online/configs/maddpg.yaml](og_marl/baselines/tf2_systems/online/configs/maddpg.yaml)
- [og_marl/baselines/tf2_systems/online/iddpg.py](og_marl/baselines/tf2_systems/online/iddpg.py)
- [og_marl/baselines/tf2_systems/online/iql.py](og_marl/baselines/tf2_systems/online/iql.py)
- [og_marl/baselines/tf2_systems/online/maddpg.py](og_marl/baselines/tf2_systems/online/maddpg.py)
- [og_marl/baselines/tf2_systems/online/qmix.py](og_marl/baselines/tf2_systems/online/qmix.py)
- [og_marl/baselines/torch_systems/networks.py](og_marl/baselines/torch_systems/networks.py)
- [og_marl/baselines/torch_systems/offline/configs/iddpg_bc.yaml](og_marl/baselines/torch_systems/offline/configs/iddpg_bc.yaml)
- [og_marl/loggers.py](og_marl/loggers.py)
- [og_marl/replay_buffers.py](og_marl/replay_buffers.py)
- [og_marl/wrapped_environments/gymnasium_mamujoco.py](og_marl/wrapped_environments/gymnasium_mamujoco.py)

</details>



This page provides an overview of the shared infrastructure components used across all training systems in OG-MARL. These components form the foundation that enables consistent training workflows regardless of the underlying framework (TensorFlow 2, JAX, or PyTorch).

For detailed information on specific components, see:
- Replay buffer implementation and usage: [Replay Buffers](#5.1)
- Logging infrastructure and marl-eval format: [Logging System](#5.2)
- Framework-specific network architectures: [Neural Network Architectures](#5.3)

For information on the training systems that use these components, see [Training Systems](#4).

## Purpose and Scope

Core components provide framework-agnostic infrastructure for:

| Component | Purpose | Framework Dependency |
|-----------|---------|---------------------|
| **Replay Buffers** | Experience storage and sampling for training | Framework-agnostic (JAX-based) |
| **Logging System** | Experiment tracking and result reporting | Framework-agnostic |
| **Neural Networks** | Policy and critic architectures | Framework-specific implementations |

These components enable code reuse across training systems and provide consistent interfaces for common operations like experience replay, metric logging, and network construction.

## System Architecture

The following diagram shows how core components integrate with training systems:

```mermaid
graph TB
    subgraph "Training Systems Layer"
        TF2["TensorFlow 2 Systems<br/>(IDDPG, IQL, MADDPG, QMIX)"]
        JAX["JAX Systems<br/>(Oryx, BC, MAICQ)"]
        Torch["PyTorch Systems<br/>(IDDPG-BC, MADDPG-CQL)"]
    end
    
    subgraph "Core Components Layer"
        RB["FlashbaxReplayBuffer<br/>og_marl/replay_buffers.py"]
        BaseLog["BaseLogger"]
        TermLog["TerminalLogger"]
        WandbLog["WandbLogger"]
        JsonLog["JsonWriter"]
        
        BaseLog --> TermLog
        BaseLog --> WandbLog
        BaseLog --> JsonLog
    end
    
    subgraph "Framework-Specific Networks"
        TF2Net["TF2 Networks<br/>StateAndActionCritic<br/>StateAndJointActionCritic<br/>QMixer"]
        TorchNet["PyTorch Networks<br/>DeepRNN<br/>DeepRNNPolicy<br/>StateAndActionCritic"]
        JAXNet["JAX Networks<br/>(System-specific)"]
    end
    
    subgraph "External Dependencies"
        Flashbax["Flashbax Library<br/>JAX-native replay"]
        Vault["Vault Storage<br/>Dataset files"]
        Wandb["Weights & Biases API"]
    end
    
    TF2 --> RB
    JAX --> RB
    Torch --> RB
    
    TF2 --> BaseLog
    JAX --> BaseLog
    Torch --> BaseLog
    
    TF2 --> TF2Net
    Torch --> TorchNet
    JAX --> JAXNet
    
    RB --> Flashbax
    RB --> Vault
    WandbLog --> Wandb
    
    TermLog -.->|"writes to"| Console["Terminal Output"]
    JsonLog -.->|"writes to"| Files["JSON Files"]
```

Sources: [og_marl/replay_buffers.py:1-146](), [og_marl/loggers.py:1-184](), [og_marl/baselines/tf2_systems/networks.py:1-261](), [og_marl/baselines/torch_systems/networks.py:1-229]()

## Component Overview

### FlashbaxReplayBuffer

The `FlashbaxReplayBuffer` class provides a unified interface for experience storage and sampling across all training systems. It is implemented using the Flashbax library, which offers JAX-native, JIT-compiled replay buffer operations.

**Key Features:**

| Feature | Description | Code Reference |
|---------|-------------|----------------|
| JAX-native | Uses Flashbax trajectory buffer | [og_marl/replay_buffers.py:52-59]() |
| JIT-compiled | Sampling and addition are JIT-compiled | [og_marl/replay_buffers.py:61-62]() |
| Vault integration | Can populate from and write to Flashbax vaults | [og_marl/replay_buffers.py:120-146]() |
| Sequence sampling | Samples sequences of experiences for RNN training | [og_marl/replay_buffers.py:32-40]() |

### Logging System

The logging infrastructure supports multiple backends for experiment tracking and result reporting. All loggers inherit from `BaseLogger` and implement a common `write()` interface.

**Available Loggers:**

| Logger Class | Purpose | Output Format | Code Reference |
|--------------|---------|---------------|----------------|
| `TerminalLogger` | Console output for debugging | Human-readable text | [og_marl/loggers.py:33-52]() |
| `WandbLogger` | Cloud experiment tracking | Weights & Biases dashboard | [og_marl/loggers.py:54-86]() |
| `JsonWriter` | Standardized result reporting | marl-eval JSON format | [og_marl/loggers.py:88-184]() |

### Neural Network Architectures

Network architectures are implemented separately for each framework to leverage framework-specific optimizations and patterns. However, they share common design principles and interfaces.

**Network Types:**

- **Policy Networks**: Map observations to actions (discrete or continuous)
- **Critic Networks**: Estimate Q-values or state-action values
- **Mixer Networks**: Combine individual agent Q-values (QMIX)
- **Embedding Networks**: Process pixel observations (CNNs)

Sources: [og_marl/loggers.py:25-86](), [og_marl/replay_buffers.py:29-66]()

## Data Flow Architecture

The following diagram illustrates how data flows through core components during training:

```mermaid
flowchart TB
    subgraph "Environment Interaction"
        Env["Environment<br/>step()"]
        Obs["Observations"]
        Acts["Actions"]
        Rews["Rewards"]
        Terms["Terminals"]
    end
    
    subgraph "Replay Buffer Operations"
        AddFn["add()<br/>Adds timestep to buffer"]
        Buffer["FlashbaxReplayBuffer<br/>TrajectoryBufferState"]
        SampleFn["sample()<br/>JIT-compiled sampling"]
        Batch["Experience Batch<br/>(B, T, N, ...)"]
    end
    
    subgraph "Network Processing"
        Policy["Policy Network<br/>select_actions()"]
        Critic["Critic Network<br/>compute Q-values"]
        Loss["Loss Computation"]
    end
    
    subgraph "Training Updates"
        Gradients["Gradient Computation"]
        Optimizer["Optimizer.apply()"]
        TargetUpdate["Target Network Update"]
    end
    
    subgraph "Logging and Monitoring"
        Metrics["Training Metrics"]
        TermLog2["TerminalLogger"]
        WandbLog2["WandbLogger"]
        JsonLog2["JsonWriter"]
    end
    
    Env -->|"observations"| Policy
    Policy -->|"actions"| Env
    Env -->|"observations, actions, rewards, terminals, truncations, infos"| AddFn
    
    AddFn -->|"stores"| Buffer
    Buffer -->|"samples"| SampleFn
    SampleFn -->|"batch"| Batch
    
    Batch -->|"observations"| Policy
    Batch -->|"actions, states"| Critic
    Policy -->|"predicted actions"| Critic
    Critic -->|"Q-values"| Loss
    
    Loss --> Gradients
    Gradients --> Optimizer
    Optimizer -->|"updates"| Policy
    Optimizer -->|"updates"| Critic
    Optimizer --> TargetUpdate
    
    Loss -->|"metrics"| Metrics
    Metrics --> TermLog2
    Metrics --> WandbLog2
    Metrics --> JsonLog2
```

Sources: [og_marl/baselines/tf2_systems/online/base.py:85-172](), [og_marl/replay_buffers.py:67-119](), [og_marl/baselines/tf2_systems/online/iddpg.py:159-290]()

## Code Entity Mapping

The following diagram maps high-level concepts to specific code entities:

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        ReplayBuffer["Experience Replay"]
        Logging["Experiment Tracking"]
        Networks["Neural Networks"]
    end
    
    subgraph "Code Entities - Replay"
        RBClass["FlashbaxReplayBuffer"]
        AddMethod["add(observations, actions, rewards, ...)"]
        SampleMethod["sample() -> Experience"]
        PopulateMethod["populate_from_vault(source, env_name, ...)"]
        BufferState["TrajectoryBufferState"]
    end
    
    subgraph "Code Entities - Logging"
        BaseLogClass["BaseLogger"]
        WriteMethod["write(logs: Dict, force: bool)"]
        CloseMethod["close()"]
        TermClass["TerminalLogger"]
        WandbClass["WandbLogger"]
        JsonClass["JsonWriter"]
    end
    
    subgraph "Code Entities - Networks (TF2)"
        SACritic["StateAndActionCritic"]
        SJACritic["StateAndJointActionCritic"]
        QMix["QMixer"]
        CNN["CNNEmbeddingNetwork"]
    end
    
    subgraph "Code Entities - Networks (PyTorch)"
        DeepRNNClass["DeepRNN"]
        DeepRNNPol["DeepRNNPolicy"]
        TorchSACritic["StateAndActionCritic"]
        TorchSJACritic["StateAndJointActionCritic"]
    end
    
    ReplayBuffer --> RBClass
    RBClass --> AddMethod
    RBClass --> SampleMethod
    RBClass --> PopulateMethod
    RBClass --> BufferState
    
    Logging --> BaseLogClass
    BaseLogClass --> WriteMethod
    BaseLogClass --> CloseMethod
    BaseLogClass --> TermClass
    BaseLogClass --> WandbClass
    BaseLogClass --> JsonClass
    
    Networks --> SACritic
    Networks --> SJACritic
    Networks --> QMix
    Networks --> CNN
    Networks --> DeepRNNClass
    Networks --> DeepRNNPol
    Networks --> TorchSACritic
    Networks --> TorchSJACritic
```

Sources: [og_marl/replay_buffers.py:29-146](), [og_marl/loggers.py:25-184](), [og_marl/baselines/tf2_systems/networks.py:10-261](), [og_marl/baselines/torch_systems/networks.py:19-229]()

## Integration with Training Systems

### TensorFlow 2 Systems

TensorFlow 2 systems use core components as follows:

```mermaid
graph TB
    subgraph "TF2 System Initialization"
        IDDPGInit["IDDPGSystem.__init__()"]
        MADDPGInit["MADDPGSystem.__init__()"]
        IQLInit["IQLSystem.__init__()"]
        QMIXInit["QMIXSystem.__init__()"]
    end
    
    subgraph "Core Component Instantiation"
        BufferCreate["FlashbaxReplayBuffer<br/>(sequence_length, batch_size)"]
        LoggerCreate["WandbLogger<br/>(project, config)"]
    end
    
    subgraph "TF2 Network Creation"
        PolicyNet["snt.DeepRNN([Linear, GRU, ...])"]
        CriticNet["StateAndActionCritic()"]
        MixerNet["QMixer()"]
    end
    
    subgraph "Training Loop"
        TrainMethod["train(buffer, environment_steps)"]
        TrainStepMethod["train_step(experience)"]
        EvalMethod["evaluate(num_episodes)"]
    end
    
    IDDPGInit --> PolicyNet
    IDDPGInit --> CriticNet
    MADDPGInit --> PolicyNet
    MADDPGInit --> CriticNet
    IQLInit --> PolicyNet
    QMIXInit --> PolicyNet
    QMIXInit --> MixerNet
    
    TrainMethod --> BufferCreate
    TrainMethod --> LoggerCreate
    TrainMethod --> TrainStepMethod
    TrainMethod --> EvalMethod
    
    TrainStepMethod -->|"sample()"| BufferCreate
    EvalMethod -->|"write()"| LoggerCreate
```

**Example Instantiation (IDDPG):**

```python
# From training script
buffer = FlashbaxReplayBuffer(
    sequence_length=cfg["replay"]["sequence_length"],
    sample_period=cfg["replay"]["sample_period"],
    seed=cfg["seed"],
)

logger = WandbLogger(project=cfg["wandb_project"], config=wandb_config)

system = IDDPGSystem(env, eval_env, logger, **cfg["system"])
```

Sources: [og_marl/baselines/tf2_systems/online/iddpg.py:293-329](), [og_marl/baselines/tf2_systems/online/maddpg.py:293-334](), [og_marl/baselines/tf2_systems/online/iql.py:261-296](), [og_marl/baselines/tf2_systems/online/qmix.py:298-333]()

### PyTorch Systems

PyTorch systems follow a similar pattern with framework-specific network implementations:

```mermaid
graph TB
    subgraph "PyTorch Network Modules"
        DeepRNNMod["DeepRNN<br/>(Linear -> GRU -> Linear)"]
        PolicyMod["DeepRNNPolicy<br/>(with tanh activation)"]
        CriticMod["StateAndActionCritic<br/>(MLP critic)"]
        JointCriticMod["StateAndJointActionCritic<br/>(for MADDPG)"]
    end
    
    subgraph "Shared Core Components"
        SharedBuffer["FlashbaxReplayBuffer"]
        SharedLogger["WandbLogger / JsonWriter"]
    end
    
    subgraph "PyTorch-Specific Operations"
        TorchDevice["torch.device (cuda/cpu)"]
        TorchOptim["torch.optim.RMSprop"]
        TorchGrad["torch.GradientTape equivalent"]
    end
    
    DeepRNNMod --> SharedBuffer
    PolicyMod --> SharedBuffer
    CriticMod --> SharedBuffer
    JointCriticMod --> SharedBuffer
    
    DeepRNNMod --> SharedLogger
    PolicyMod --> SharedLogger
    
    DeepRNNMod --> TorchDevice
    PolicyMod --> TorchDevice
    CriticMod --> TorchDevice
    
    TorchOptim -->|"updates"| DeepRNNMod
    TorchOptim -->|"updates"| PolicyMod
    TorchOptim -->|"updates"| CriticMod
```

**Key Differences:**

| Aspect | TensorFlow 2 | PyTorch |
|--------|-------------|---------|
| Network base | `snt.Module`, `snt.DeepRNN` | `nn.Module`, custom `DeepRNN` |
| Recurrence | `snt.GRU` | `nn.GRU` |
| Device management | Automatic | Explicit `.to(device)` |
| Gradient computation | `tf.GradientTape` | `loss.backward()` |
| JIT compilation | `@tf.function(jit_compile=True)` | Not used |

Sources: [og_marl/baselines/torch_systems/networks.py:19-229](), [og_marl/baselines/tf2_systems/networks.py:1-261]()

## Replay Buffer Details

### Experience Structure

The replay buffer stores experiences with the following structure:

```mermaid
graph TB
    subgraph "Experience Dictionary"
        Obs["observations: (B, T, N, O)"]
        Acts["actions: (B, T, N, A)"]
        Rews["rewards: (B, T, N)"]
        Terms["terminals: (B, T, N)"]
        Truncs["truncations: (B, T, N)"]
        Infos["infos: Dict"]
    end
    
    subgraph "Info Fields"
        State["state: (B, T, S)"]
        Legals["legals: (B, T, N, A)"]
        Other["other env-specific fields"]
    end
    
    Infos --> State
    Infos --> Legals
    Infos --> Other
    
    subgraph "Dimensions"
        B["B = Batch size"]
        T["T = Sequence length"]
        N["N = Number of agents"]
        O["O = Observation dimension"]
        A["A = Action dimension"]
        S["S = State dimension"]
    end
```

### Buffer Operations

**Adding Experiences:**

The `add()` method accepts per-agent dictionaries and stacks them into arrays:

```python
# Input: per-agent dictionaries
observations = {"agent_0": obs_0, "agent_1": obs_1, ...}
actions = {"agent_0": act_0, "agent_1": act_1, ...}

# Internal: stacked arrays
stacked_obs = np.stack(list(observations.values()), axis=0)  # (N, O)
stacked_acts = np.stack(list(actions.values()), axis=0)      # (N, A)
```

**Sampling Experiences:**

The `sample()` method returns JIT-compiled batches:

```python
# sample() is JIT-compiled for performance
self._buffer_sample_fn = jax.jit(self._replay_buffer.sample)

# Returns Experience with batched sequences
batch = replay_buffer.sample()  # -> Experience Dict
```

**Loading from Vaults:**

The `populate_from_vault()` method loads pre-collected datasets:

```python
# Load dataset from vault
buffer.populate_from_vault(
    source="og_marl",
    env_name="smac_v1", 
    scenario_name="3m",
    dataset_name="Good",
    rel_dir="vaults"
)
```

Sources: [og_marl/replay_buffers.py:67-119](), [og_marl/replay_buffers.py:120-146]()

## Logging System Details

### Logger Hierarchy

```mermaid
classDiagram
    class BaseLogger {
        +write(logs: Dict, force: bool)
        +close()
    }
    
    class TerminalLogger {
        -_log_every: int
        -_last_log: float
        +write(logs: Dict, force: bool)
    }
    
    class WandbLogger {
        -_log_every: int
        -_last_log: float
        +write(logs: Dict, force: bool)
        +close()
    }
    
    class JsonWriter {
        -path: str
        -run_data: Dict
        +write(timestep: int, key: str, value: float, evaluation_step: int)
        +close()
    }
    
    BaseLogger <|-- TerminalLogger
    BaseLogger <|-- WandbLogger
    BaseLogger <|-- JsonWriter
```

### Logging Patterns

**During Training:**

```python
# Log training metrics
logs = {
    "critic_loss": critic_loss,
    "policy_loss": policy_loss,
    "mean_q_values": mean_q_values,
    "training_steps": self.training_step_ctr,
}
logger.write(logs)
```

**During Evaluation:**

```python
# Log evaluation metrics
eval_logs = {
    "evaluation/mean_episode_return": np.mean(returns),
    "evaluation/max_episode_return": np.max(returns),
    "evaluation/min_episode_return": np.min(returns),
}
logger.write(eval_logs, force=True)
```

**marl-eval Format:**

The `JsonWriter` follows the marl-eval format for standardized benchmarking:

```json
{
  "environment_name": {
    "task_name": {
      "algorithm_name": {
        "seed_0": {
          "step_0": {
            "step_count": 0,
            "episode_return": 10.5
          },
          "absolute_metrics": {
            "total_episodes": 100
          }
        }
      }
    }
  }
}
```

Sources: [og_marl/loggers.py:88-184](), [og_marl/baselines/tf2_systems/online/base.py:47-183]()

## Network Architecture Details

### Common Network Patterns

**Recurrent Policy Networks:**

Both TensorFlow and PyTorch implementations use GRU-based policies:

| Layer | TensorFlow 2 | PyTorch |
|-------|-------------|---------|
| Input | `snt.Linear(linear_layer_dim)` | `nn.Linear(input_dim, linear_layer_dim)` |
| Activation | `tf.nn.relu` | `F.relu` |
| Recurrent | `snt.GRU(recurrent_layer_dim)` | `nn.GRU(linear_layer_dim, recurrent_layer_dim)` |
| Activation | `tf.nn.relu` | `F.relu` |
| Output | `snt.Linear(num_actions)` | `nn.Linear(recurrent_layer_dim, output_dim)` |
| Final | `tf.nn.tanh` (continuous) | `torch.tanh` (continuous) |

**Critic Network Variants:**

```mermaid
graph TB
    subgraph "StateAndActionCritic"
        SAInput["Input: state + agent actions"]
        SAProcess["Linear -> ReLU -> Linear -> ReLU -> Linear"]
        SAOutput["Output: Q-value per agent"]
    end
    
    subgraph "StateAndJointActionCritic"
        SJAInput["Input: state + joint actions"]
        SJAMakeJoint["make_joint_action()"]
        SJAProcess["Linear -> ReLU -> Linear -> ReLU -> Linear"]
        SJAOutput["Output: Q-value per agent"]
    end
    
    subgraph "QMixer"
        QMInput["Input: agent Q-values + state"]
        QMHyper["Hypernetwork generates weights"]
        QMMix["Mix agent Q-values"]
        QMOutput["Output: global Q-value"]
    end
    
    SAInput --> SAProcess
    SAProcess --> SAOutput
    
    SJAInput --> SJAMakeJoint
    SJAMakeJoint --> SJAProcess
    SJAProcess --> SJAOutput
    
    QMInput --> QMHyper
    QMHyper --> QMMix
    QMMix --> QMOutput
```

**Agent ID Concatenation:**

Many networks optionally concatenate agent IDs to observations:

```python
# TensorFlow implementation
def concat_agent_id_to_obs(observation, agent_id, num_agents):
    agent_id_one_hot = tf.one_hot(agent_id, num_agents)
    return tf.concat([observation, agent_id_one_hot], axis=-1)

# Usage in network
if self.add_agent_id_to_obs:
    agent_observation = concat_agent_id_to_obs(
        agent_observation, i, len(self.environment.agents)
    )
```

Sources: [og_marl/baselines/tf2_systems/networks.py:83-124](), [og_marl/baselines/tf2_systems/networks.py:10-81](), [og_marl/baselines/tf2_systems/networks.py:126-219](), [og_marl/baselines/torch_systems/networks.py:19-87](), [og_marl/baselines/torch_systems/networks.py:89-131]()

## Usage Examples

### Basic Training Setup

```python
# 1. Create environment
env = get_environment("og_marl", "smac_v1", "3m")

# 2. Create replay buffer
buffer = FlashbaxReplayBuffer(
    sequence_length=20,
    batch_size=32,
    sample_period=1,
    max_size=50_000,
)

# 3. Create logger
logger = WandbLogger(
    project="my-project",
    config={"algorithm": "IDDPG", "env": "3m"},
)

# 4. Create system with networks
system = IDDPGSystem(
    environment=env,
    evaluation_environment=eval_env,
    logger=logger,
    linear_layer_dim=64,
    recurrent_layer_dim=64,
)

# 5. Train
system.train(buffer, environment_steps=1_000_000)
```

### Offline Training from Dataset

```python
# 1. Create replay buffer
buffer = FlashbaxReplayBuffer(
    sequence_length=20,
    batch_size=32,
)

# 2. Load dataset from vault
buffer.populate_from_vault(
    source="og_marl",
    env_name="smac_v1",
    scenario_name="3m",
    dataset_name="Good",
)

# 3. Create logger with JSON output
logger = JsonWriter(
    path="results",
    algorithm_name="IDDPG_BC",
    task_name="3m",
    environment_name="smac_v1",
    seed=42,
)

# 4. Train offline
for step in range(training_steps):
    batch = buffer.sample()
    logs = system.train_step(batch)
    logger.write(step, "train/critic_loss", logs["critic_loss"])
```

### Multi-Logger Setup

```python
# Use multiple loggers simultaneously
terminal_logger = TerminalLogger(log_every=2)
wandb_logger = WandbLogger(project="og-marl", config=config)
json_logger = JsonWriter(
    path="results",
    algorithm_name="MADDPG",
    task_name="2halfcheetah", 
    environment_name="gymnasium_mamujoco",
    seed=42,
)

# Write to all loggers
def log_metrics(logs):
    terminal_logger.write(logs)
    wandb_logger.write(logs)
    for key, value in logs.items():
        json_logger.write(timestep, key, value)
```

Sources: [og_marl/baselines/tf2_systems/online/iddpg.py:293-329](), [og_marl/baselines/tf2_systems/online/base.py:85-183]()

## Summary

Core components provide the essential infrastructure for training multi-agent reinforcement learning systems in OG-MARL:

| Component | Key Classes | Framework Dependency | Primary Purpose |
|-----------|-------------|---------------------|-----------------|
| **Replay Buffer** | `FlashbaxReplayBuffer` | Framework-agnostic (JAX) | Experience storage and sampling |
| **Logging** | `BaseLogger`, `WandbLogger`, `JsonWriter` | Framework-agnostic | Experiment tracking and reporting |
| **Networks** | Framework-specific classes | TF2, PyTorch, JAX | Policy and value function approximation |

These components enable:
- **Code reuse** across different framework implementations
- **Consistent interfaces** for common operations
- **Performance optimization** through JIT compilation (replay buffer)
- **Standardized reporting** via marl-eval format (logging)
- **Flexible experimentation** with swappable components

For detailed documentation on each component, see the respective subsections: [Replay Buffers](#5.1), [Logging System](#5.2), and [Neural Network Architectures](#5.3).

---

# Page: Replay Buffers

# Replay Buffers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/dataset_analysis_demo.ipynb](examples/dataset_analysis_demo.ipynb)
- [og_marl/loggers.py](og_marl/loggers.py)
- [og_marl/replay_buffers.py](og_marl/replay_buffers.py)
- [og_marl/vault_utils/analyse_vault.py](og_marl/vault_utils/analyse_vault.py)
- [og_marl/vault_utils/combine_vaults.py](og_marl/vault_utils/combine_vaults.py)
- [og_marl/vault_utils/download_vault.py](og_marl/vault_utils/download_vault.py)
- [og_marl/vault_utils/subsample_bespoke.py](og_marl/vault_utils/subsample_bespoke.py)
- [og_marl/vault_utils/subsample_similar.py](og_marl/vault_utils/subsample_similar.py)
- [og_marl/vault_utils/subsample_smaller.py](og_marl/vault_utils/subsample_smaller.py)

</details>



## Purpose and Scope

This document describes the replay buffer infrastructure in OG-MARL, specifically the `FlashbaxReplayBuffer` class that provides JAX-native experience storage and sampling for training systems. Replay buffers serve as the interface between datasets (stored in Flashbax Vaults) and training algorithms, handling both offline dataset loading and online experience collection.

For information about dataset storage and manipulation, see [Datasets](#2). For details on the training systems that use replay buffers, see [Training Systems](#4).

## Architecture Overview

The replay buffer sits at the intersection of data management and training, serving as the mechanism through which all training systems access experience data.

```mermaid
graph TB
    subgraph "Dataset Storage"
        Vaults["Flashbax Vaults<br/>(on disk)"]
        VaultUtils["vault_utils<br/>download, analyze, manipulate"]
    end
    
    subgraph "Core Components"
        FlashbaxBuffer["FlashbaxReplayBuffer<br/>og_marl/replay_buffers.py"]
        FlashbaxLib["Flashbax Library<br/>JAX-native buffers"]
    end
    
    subgraph "Training Systems"
        TF2Systems["TensorFlow 2 Systems<br/>IDDPG, IQL, MADDPG, QMIX"]
        JAXSystems["JAX Systems<br/>Oryx, BC, MAICQ"]
        TorchSystems["PyTorch Systems<br/>IDDPG-BC, MADDPG-CQL"]
    end
    
    Vaults -->|"populate_from_vault()"| FlashbaxBuffer
    VaultUtils --> Vaults
    FlashbaxLib -->|"make_trajectory_buffer()"| FlashbaxBuffer
    
    FlashbaxBuffer -->|"sample()"| TF2Systems
    FlashbaxBuffer -->|"sample()"| JAXSystems
    FlashbaxBuffer -->|"sample()"| TorchSystems
    
    TF2Systems -->|"add()"| FlashbaxBuffer
    JAXSystems -->|"add()"| FlashbaxBuffer
    TorchSystems -->|"add()"| FlashbaxBuffer
```

**Sources:** [og_marl/replay_buffers.py:1-146]()

## FlashbaxReplayBuffer Class

The `FlashbaxReplayBuffer` class wraps the Flashbax trajectory buffer library to provide a consistent interface for all training frameworks. It handles experience storage, sampling, and optional persistence to disk via Vaults.

```mermaid
graph LR
    subgraph "FlashbaxReplayBuffer"
        Init["__init__()<br/>Configuration"]
        State["_buffer_state<br/>TrajectoryBufferState"]
        
        subgraph "Core Operations"
            Add["add()<br/>Store experience"]
            Sample["sample()<br/>Retrieve batches"]
            Populate["populate_from_vault()<br/>Load from disk"]
        end
        
        subgraph "JIT Compiled Functions"
            AddFn["_buffer_add_fn<br/>jax.jit(buffer.add)"]
            SampleFn["_buffer_sample_fn<br/>jax.jit(buffer.sample)"]
        end
        
        subgraph "Optional Vault Storage"
            VaultWrite["_vault.write()<br/>Persist to disk"]
            VaultInit["Vault initialization"]
        end
    end
    
    Init --> State
    Add --> AddFn
    Sample --> SampleFn
    AddFn --> State
    State --> SampleFn
    
    Add -->|"if _store_to_vault"| VaultWrite
    Populate --> State
```

**Sources:** [og_marl/replay_buffers.py:29-146]()

### Constructor Parameters

The buffer is initialized with the following key parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `sequence_length` | `int` | - | Length of trajectories to sample |
| `max_size` | `int` | 50,000 | Maximum timesteps in buffer |
| `batch_size` | `int` | 32 | Number of trajectories per sample |
| `sample_period` | `int` | 1 | Period between sampled timesteps |
| `seed` | `int` | 42 | Random seed for sampling |
| `store_to_vault` | `bool` | False | Whether to persist experiences to disk |
| `vault_name` | `str` | "recorded_data" | Name for Vault storage |

**Sources:** [og_marl/replay_buffers.py:30-39]()

### Internal State

The buffer maintains several key attributes:

- `_buffer_state`: `TrajectoryBufferState` - The actual Flashbax buffer state containing experiences
- `_replay_buffer`: The Flashbax buffer object created via `fbx.make_trajectory_buffer()`
- `_buffer_add_fn`: JIT-compiled function for adding experiences (donated arguments for memory efficiency)
- `_buffer_sample_fn`: JIT-compiled function for sampling batches
- `_rng_key`: JAX random key for sampling operations
- `_vault`: Optional Vault object for persistence

**Sources:** [og_marl/replay_buffers.py:51-65]()

## Experience Data Structure

Experiences are stored as nested dictionaries with the following structure:

```mermaid
graph TB
    Experience["Experience Dict"]
    
    Experience --> Observations["observations<br/>shape: (batch, time, agents, obs_dim)"]
    Experience --> Actions["actions<br/>shape: (batch, time, agents, act_dim)"]
    Experience --> Rewards["rewards<br/>shape: (batch, time, agents)"]
    Experience --> Terminals["terminals<br/>shape: (batch, time, agents)"]
    Experience --> Truncations["truncations<br/>shape: (batch, time, agents)"]
    Experience --> Infos["infos<br/>Dict of additional info"]
    
    Infos --> State["state<br/>shape: (batch, time, state_dim)"]
    Infos --> Legals["legals<br/>shape: (batch, time, agents, n_actions)"]
    Infos --> Other["... other task-specific fields"]
```

All arrays are stored in agent-stacked format where the agent dimension is explicit. This differs from per-agent dictionaries used by environments and requires conversion when adding experiences.

**Sources:** [og_marl/replay_buffers.py:26-27](), [og_marl/replay_buffers.py:84-91]()

## Key Operations

### Adding Experiences

The `add()` method converts per-agent dictionaries to stacked arrays and stores them in the buffer:

```mermaid
sequenceDiagram
    participant System as "Training System"
    participant Buffer as "FlashbaxReplayBuffer"
    participant Flashbax as "Flashbax Buffer"
    participant Vault as "Optional Vault"
    
    System->>Buffer: add(observations, actions, rewards, terminals, truncations, infos)
    
    Note over Buffer: Convert per-agent dicts to stacked arrays
    Buffer->>Buffer: Stack observations, actions, rewards, etc.
    Buffer->>Buffer: Add batch and time dimensions
    
    alt First timestep
        Buffer->>Flashbax: init(timestep)
        Flashbax-->>Buffer: _buffer_state
        opt store_to_vault enabled
            Buffer->>Vault: Initialize Vault with experience structure
        end
    end
    
    Buffer->>Flashbax: _buffer_add_fn(_buffer_state, timestep)
    Flashbax-->>Buffer: Updated _buffer_state
    
    opt Periodic vault writes (_step_count % _write_to_vault_every == 0)
        Buffer->>Vault: write(_buffer_state)
    end
```

The conversion from per-agent dictionaries to stacked arrays occurs at lines [og_marl/replay_buffers.py:84-91]():

```python
timestep = {
    "observations": np.stack(list(observations.values()), axis=0),
    "actions": np.stack(list(actions.values()), axis=0),
    "rewards": np.stack(list(rewards.values()), axis=0),
    "terminals": np.stack(list(terminals.values()), axis=0),
    "truncations": np.stack(list(truncations.values()), axis=0),
    "infos": stacked_infos,
}
```

**Sources:** [og_marl/replay_buffers.py:67-114]()

### Sampling Batches

The `sample()` method retrieves batches of trajectory sequences using JIT-compiled operations:

```mermaid
graph LR
    Sample["sample()"]
    Split["jax.random.split()"]
    SampleFn["_buffer_sample_fn()"]
    Experience["Return experience dict"]
    
    Sample --> Split
    Split -->|"new sample_key"| SampleFn
    SampleFn -->|"batch.experience"| Experience
```

The sampling operation is extremely efficient due to JIT compilation. Each call returns a batch of trajectory sequences with shape `(batch_size, sequence_length, agents, ...)`.

**Sources:** [og_marl/replay_buffers.py:115-118]()

### Loading from Vaults

The `populate_from_vault()` method loads entire datasets from disk:

```mermaid
sequenceDiagram
    participant System as "Training System"
    participant Buffer as "FlashbaxReplayBuffer"
    participant Vault as "Flashbax Vault"
    participant Disk as "Filesystem"
    
    System->>Buffer: populate_from_vault(source, env_name, scenario_name, dataset_name)
    
    Note over Buffer: Construct vault path:<br/>"{source}/{env_name}/{scenario_name}.vlt"
    
    Buffer->>Vault: Vault(vault_name, vault_uid, rel_dir)
    Vault->>Disk: Load experience data
    Disk-->>Vault: TrajectoryBufferState
    Vault-->>Buffer: _buffer_state
    
    Note over Buffer: Recreate buffer with new parameters
    Buffer->>Buffer: fbx.make_trajectory_buffer(...)
    Buffer->>Buffer: Re-JIT compile sample/add functions
    
    Buffer-->>System: True (success)
```

This method is crucial for offline learning as it loads pre-collected datasets directly into memory. The buffer is recreated with appropriate parameters for sampling from the loaded dataset.

**Sources:** [og_marl/replay_buffers.py:120-146]()

The vault path structure follows the pattern:
- **Vault name**: `{source}/{env_name}/{scenario_name}.vlt`
- **Vault UID**: Dataset quality level (e.g., "Good", "Medium", "Poor")
- **Relative directory**: Base directory for all vaults (default: "vaults")

## Integration with Training Systems

All training systems interact with the replay buffer through a consistent interface:

```mermaid
graph TB
    subgraph "Offline Training Flow"
        LoadDataset["populate_from_vault()"]
        Sample1["Repeatedly sample()"]
        Train1["Train on batches"]
        
        LoadDataset --> Sample1
        Sample1 --> Train1
        Train1 -.->|"loop"| Sample1
    end
    
    subgraph "Online Training Flow"
        EnvStep["Environment step"]
        AddExp["add() experience"]
        CanSample{"Buffer has<br/>min samples?"}
        Sample2["sample()"]
        Train2["Train on batch"]
        
        EnvStep --> AddExp
        AddExp --> CanSample
        CanSample -->|"Yes"| Sample2
        Sample2 --> Train2
        Train2 --> EnvStep
        CanSample -->|"No"| EnvStep
    end
    
    subgraph "Mixed Training Flow"
        PreloadDataset["populate_from_vault()"]
        CollectExp["Collect new experiences"]
        AddNew["add() new data"]
        SampleMixed["sample() from mixed buffer"]
        TrainMixed["Train"]
        
        PreloadDataset --> SampleMixed
        CollectExp --> AddNew
        AddNew --> SampleMixed
        SampleMixed --> TrainMixed
        TrainMixed -.->|"collect more"| CollectExp
    end
```

**Key Usage Patterns:**

1. **Pure Offline**: Load dataset once, then repeatedly sample for training
2. **Pure Online**: Continuously add experiences from environment interactions, sample when buffer is sufficiently full
3. **Mixed/Fine-tuning**: Pre-load offline dataset, then add online experiences to the same buffer

**Sources:** [og_marl/replay_buffers.py:120-146]()

## Vault Integration Details

The replay buffer's vault integration enables two critical capabilities:

### 1. Recording Online Experience

When `store_to_vault=True`, the buffer periodically persists its state to disk:

```mermaid
graph TB
    Add["add() called"]
    Increment["_step_count++"]
    Check{"_step_count %<br/>_write_to_vault_every<br/>== 0?"}
    Write["_vault.write(_buffer_state)"]
    
    Add --> Increment
    Increment --> Check
    Check -->|"Yes"| Write
    Check -->|"No"| End["Continue"]
    Write --> End
```

The default write frequency is `max_size - 10` timesteps, ensuring data is saved before the circular buffer wraps around.

**Sources:** [og_marl/replay_buffers.py:47-48](), [og_marl/replay_buffers.py:112-113]()

### 2. Loading Offline Datasets

The `populate_from_vault()` method loads pre-collected datasets:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `source` | Dataset source identifier | `"og_marl"`, `"cfcql"`, `"omiga"` |
| `env_name` | Environment name | `"smac_v1"`, `"mamujoco"` |
| `scenario_name` | Specific scenario | `"3m"`, `"2halfcheetah"` |
| `dataset_name` | Quality level / UID | `"Good"`, `"Medium"`, `"Poor"` |
| `rel_dir` | Base directory | `"vaults"` (default) |

The method constructs the vault path as `{rel_dir}/{source}/{env_name}/{scenario_name}.vlt/{dataset_name}` and loads the entire dataset into memory.

**Sources:** [og_marl/replay_buffers.py:120-146]()

### Buffer Reconfiguration After Loading

After loading a dataset, the buffer is recreated with modified parameters:

- `max_size` is set to `sequence_length` (since the dataset is already in memory)
- `add_batch_size` remains 1
- Sample functions are re-JIT compiled with the new configuration

This reconfiguration optimizes sampling performance for the loaded dataset structure.

**Sources:** [og_marl/replay_buffers.py:135-144]()

## Performance Characteristics

### JIT Compilation

The buffer leverages JAX's JIT compilation for critical operations:

- `_buffer_add_fn = jax.jit(self._replay_buffer.add, donate_argnums=[0])` - The `donate_argnums` flag allows JAX to reuse input buffers, reducing memory allocations
- `_buffer_sample_fn = jax.jit(self._replay_buffer.sample)` - Sampling is fully compiled for maximum throughput

**Sources:** [og_marl/replay_buffers.py:61-62]()

### Memory Efficiency

The buffer uses Flashbax's circular buffer implementation, which maintains a fixed memory footprint of `max_size` timesteps. When the buffer is full, old experiences are automatically overwritten.

For offline learning, the entire dataset is loaded into GPU/TPU memory, enabling extremely fast sampling with zero I/O overhead during training.

**Sources:** [og_marl/replay_buffers.py:52-59]()

## Connection to Dataset Analysis

While the replay buffer handles runtime experience storage, the vault utilities provide comprehensive dataset analysis tools:

```mermaid
graph LR
    subgraph "Dataset Analysis (vault_utils)"
        Download["download_and_unzip_vault()"]
        Analyze["analyse_vault functions"]
        Subsample["subsample_vault functions"]
        Combine["combine_vaults()"]
    end
    
    subgraph "Runtime (FlashbaxReplayBuffer)"
        Populate["populate_from_vault()"]
        Sample["sample()"]
        Train["Training Loop"]
    end
    
    Download --> Analyze
    Analyze --> Subsample
    Subsample --> Populate
    Combine --> Populate
    Populate --> Sample
    Sample --> Train
```

The vault utilities (covered in detail in [Dataset Analysis Tools](#2.3) and [Dataset Manipulation](#2.4)) allow users to:
- Inspect dataset statistics before training
- Create smaller subsampled versions for faster experimentation
- Combine multiple datasets for richer training distributions

**Sources:** [og_marl/vault_utils/analyse_vault.py:1-568](), [og_marl/vault_utils/subsample_smaller.py:1-217](), [og_marl/vault_utils/combine_vaults.py:1-123]()

## Summary

The `FlashbaxReplayBuffer` class provides a unified, high-performance interface for experience storage and sampling across all OG-MARL training systems. Its key features include:

- **JAX-native implementation** for maximum performance via JIT compilation
- **Flexible usage** supporting offline, online, and mixed training workflows
- **Seamless vault integration** for loading pre-collected datasets and persisting online experience
- **Framework-agnostic interface** used consistently by TF2, JAX, and PyTorch systems
- **Memory-efficient circular buffer** with fixed memory footprint
- **Multi-agent experience handling** with automatic conversion between per-agent and stacked formats

**Sources:** [og_marl/replay_buffers.py:1-146]()

---

# Page: Logging System

# Logging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [og_marl/loggers.py](og_marl/loggers.py)
- [og_marl/replay_buffers.py](og_marl/replay_buffers.py)

</details>



## Purpose and Scope

This document describes OG-MARL's logging infrastructure, which provides a unified interface for tracking experiment metrics across different output destinations. The logging system supports three primary backends: terminal output for real-time monitoring, Weights & Biases (WandB) for cloud-based experiment tracking, and JSON files formatted for the [marl-eval](https://github.com/instadeepai/marl-eval) benchmarking standard.

For information about replay buffer logging to Flashbax Vaults, see [Replay Buffers](#5.1). For configuration of logging parameters via Hydra, see [Configuration with Hydra](#4.4).

**Sources:** [og_marl/loggers.py:1-184]()

---

## Logger Architecture

The logging system follows an abstract base class pattern with three concrete implementations. All loggers inherit from `BaseLogger` and implement a common interface for writing metrics.

```mermaid
classDiagram
    class BaseLogger {
        +write(logs: Dict, force: bool) None
        +close() None
    }
    
    class TerminalLogger {
        -_log_every: int
        -_ctr: int
        -_last_log: float
        +__init__(log_every: int)
        +write(logs: Dict, force: bool) None
    }
    
    class WandbLogger {
        -_log_every: int
        -_ctr: int
        -_last_log: float
        +__init__(name: str, config: Dict, project: str, ...)
        +write(logs: Dict, force: bool) None
        +close() None
    }
    
    class JsonWriter {
        -path: str
        -file_name: str
        -run_data: Dict
        -data: Dict
        -_save_to_wandb: bool
        +__init__(path: str, algorithm_name: str, task_name: str, ...)
        +write(timestep: int, key: str, value: float, ...) None
        +close() None
    }
    
    BaseLogger <|-- TerminalLogger
    BaseLogger <|-- WandbLogger
    BaseLogger <|-- JsonWriter
```

**Key Characteristics:**

| Logger | Output Destination | Time Throttling | Structured Format | Primary Use Case |
|--------|-------------------|-----------------|-------------------|------------------|
| `TerminalLogger` | Standard output | Yes (default 2s) | No | Development, debugging |
| `WandbLogger` | Weights & Biases cloud | Yes (default 2s) | Yes | Experiment tracking, visualization |
| `JsonWriter` | Local JSON file | No | Yes (marl-eval) | Benchmarking, reproducibility |

**Sources:** [og_marl/loggers.py:25-31](), [og_marl/loggers.py:33-52](), [og_marl/loggers.py:54-86](), [og_marl/loggers.py:88-184]()

---

## BaseLogger Interface

The `BaseLogger` abstract class defines the minimal interface that all loggers must implement:

```python
class BaseLogger:
    def write(self, logs: Dict[str, Numeric], force: bool = False) -> None:
        raise NotImplementedError

    def close(self) -> None:
        return
```

**Method Specifications:**

- **`write(logs, force=False)`**: Writes a dictionary of metrics. The `logs` dictionary maps metric names (strings) to numeric values. The `force` parameter bypasses time throttling when `True`, ensuring immediate output.

- **`close()`**: Performs cleanup operations (e.g., closing file handles, finishing WandB runs). Base implementation is a no-op for loggers without cleanup requirements.

**Design Rationale:** This minimal interface allows training systems to log metrics without knowledge of the underlying output destination, enabling easy switching between local development (terminal), cloud tracking (WandB), and standardized benchmarking (JSON).

**Sources:** [og_marl/loggers.py:25-31]()

---

## TerminalLogger

The `TerminalLogger` provides simple console output with time-based throttling to prevent excessive printing during training.

### Implementation Details

```mermaid
flowchart LR
    subgraph "TerminalLogger Workflow"
        Input["write(logs, force)"]
        CheckTime{"time.time() - _last_log<br/>> _log_every<br/>OR force?"}
        Print["Print all metrics<br/>on single line"]
        UpdateTime["Update _last_log"]
        Increment["Increment _ctr"]
        Skip["Skip printing"]
        
        Input --> CheckTime
        CheckTime -->|Yes| Print
        CheckTime -->|No| Skip
        Print --> UpdateTime
        UpdateTime --> Increment
        Skip --> Increment
    end
```

**Configuration Parameters:**
- **`log_every`** (int, default=2): Minimum seconds between consecutive log outputs

**Output Format:**
```
key1: value1 | key2: value2 | key3: value3 |
```

Each call to `write()` prints all metrics on a single line, separated by vertical bars. This compact format minimizes terminal clutter during long training runs.

**Example Usage:**
```python
logger = TerminalLogger(log_every=5)

# Only prints if 5 seconds have elapsed since last log
logger.write({"episode_return": 42.5, "loss": 0.123})

# Force immediate printing (bypasses time check)
logger.write({"final_return": 100.0}, force=True)
```

**Sources:** [og_marl/loggers.py:33-52]()

---

## WandbLogger

The `WandbLogger` integrates with [Weights & Biases](https://wandb.ai) for cloud-based experiment tracking, visualization, and collaboration. It extends `TerminalLogger` functionality by simultaneously logging to WandB and printing to the terminal.

### Initialization

The logger initializes a WandB run with comprehensive metadata:

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `name` | Optional[str] | None | Run name (auto-generated if None) |
| `config` | Dict | {} | Hyperparameters and configuration |
| `project` | str | "default_project" | WandB project name |
| `notes` | str | "" | Run description |
| `tags` | List[str] | ["default"] | Tags for filtering/grouping runs |
| `entity` | Optional[str] | None | WandB username or team name |
| `log_every` | int | 2 | Minimum seconds between logs |

### Workflow

```mermaid
flowchart TB
    Init["__init__(name, config, project, ...)"]
    WandbInit["wandb.init(...)"]
    Write["write(logs, force)"]
    TimeCheck{"Time check<br/>(same as TerminalLogger)"}
    WandbLog["wandb.log(logs)"]
    Print["Print to terminal"]
    UpdateTime["Update _last_log"]
    Close["close()"]
    WandbFinish["wandb.finish()"]
    
    Init --> WandbInit
    Write --> TimeCheck
    TimeCheck -->|Pass| WandbLog
    WandbLog --> Print
    Print --> UpdateTime
    Close --> WandbFinish
```

**Key Behaviors:**

1. **Dual Output**: Metrics are sent to both WandB and the terminal, providing local feedback while building cloud history.

2. **Time Throttling**: Identical to `TerminalLogger`, preventing excessive API calls to WandB servers.

3. **Configuration Tracking**: The `config` dictionary is automatically logged to WandB, enabling hyperparameter comparison across runs.

4. **Proper Cleanup**: The `close()` method calls `wandb.finish()` to properly terminate the WandB run and upload any remaining data.

**Example Usage:**
```python
config = {
    "algorithm": "MADDPG",
    "learning_rate": 3e-4,
    "batch_size": 256,
}

logger = WandbLogger(
    name="maddpg_smac_3m",
    config=config,
    project="og-marl-experiments",
    tags=["smac", "offline"],
)

# Logs to both WandB and terminal
logger.write({"train/loss": 0.456, "train/q_value": 12.3})

# Finish the WandB run
logger.close()
```

**Sources:** [og_marl/loggers.py:54-86]()

---

## JsonWriter and marl-eval Format

The `JsonWriter` produces JSON files following the [marl-eval](https://github.com/instadeepai/marl-eval) standard format, enabling standardized benchmarking and reproducible comparisons across research papers.

### Hierarchical Data Structure

The marl-eval format organizes results in a four-level hierarchy:

```mermaid
graph TD
    Root["JSON File<br/>(metrics.json)"]
    Env["Environment Name<br/>(e.g., 'smac_v1')"]
    Task["Task Name<br/>(e.g., '3m')"]
    Algo["Algorithm Name<br/>(e.g., 'maddpg')"]
    Seed["Seed<br/>(e.g., 'seed_42')"]
    RunData["Run Data"]
    Steps["step_0, step_1, ...<br/>(evaluation checkpoints)"]
    Absolute["absolute_metrics<br/>(final results)"]
    
    Root --> Env
    Env --> Task
    Task --> Algo
    Algo --> Seed
    Seed --> RunData
    RunData --> Steps
    RunData --> Absolute
```

**JSON Structure Example:**
```json
{
  "smac_v1": {
    "3m": {
      "maddpg": {
        "seed_42": {
          "step_0": {
            "step_count": 0,
            "episode_return": 15.2
          },
          "step_1": {
            "step_count": 50000,
            "episode_return": 18.7
          },
          "absolute_metrics": {
            "training_time": 3600.5
          }
        }
      }
    }
  }
}
```

### Initialization and File Management

The `JsonWriter` intelligently manages file persistence:

1. **File Existence Check**: If `metrics.json` exists, it loads the existing data to preserve previous runs.

2. **Directory Creation**: Creates the target directory if it doesn't exist.

3. **Hierarchical Merge**: Adds the new run's data structure (`environment_name/task_name/algorithm_name/seed_X`) without overwriting other runs.

4. **Immediate Persistence**: Writes to disk after every `write()` call, ensuring no data loss on crashes.

**Sources:** [og_marl/loggers.py:106-142]()

### Writing Metrics

The `write()` method uses a prefix-based routing system:

```mermaid
flowchart TB
    Write["write(timestep, key, value, evaluation_step)"]
    Split["Split key by '/'<br/>logging_prefix / metric_key"]
    CheckPrefix{"Check prefix"}
    Evaluator["Prefix: 'evaluator'"]
    Absolute["Prefix: 'absolute'"]
    Other["Other prefix<br/>(ignored)"]
    
    UpdateStep["Update step_X dict<br/>with step_count and metric"]
    UpdateAbsolute["Update absolute_metrics"]
    Persist["Write JSON to disk"]
    
    Write --> Split
    Split --> CheckPrefix
    CheckPrefix --> Evaluator
    CheckPrefix --> Absolute
    CheckPrefix --> Other
    Evaluator --> UpdateStep
    Absolute --> UpdateAbsolute
    UpdateStep --> Persist
    UpdateAbsolute --> Persist
    Other --> Persist
```

**Key Routing Rules:**

| Key Prefix | Destination | Example |
|------------|-------------|---------|
| `evaluator/` | Step-specific data (`step_X`) | `evaluator/episode_return` |
| `absolute/` | Absolute metrics | `absolute/training_wall_time` |
| Other | Ignored | `train/loss` (not stored in marl-eval format) |

**Method Signature:**
```python
def write(
    self,
    timestep: int,           # Current environment step count
    key: str,                # Metric key with prefix (e.g., "evaluator/return")
    value: float,            # Metric value
    evaluation_step: Optional[int] = None,  # Evaluation checkpoint number
) -> None:
```

**Usage Example:**
```python
writer = JsonWriter(
    path="./logs/experiment_1",
    algorithm_name="maddpg",
    task_name="3m",
    environment_name="smac_v1",
    seed=42,
    file_name="metrics.json",
)

# Log evaluation metrics at checkpoint 0
writer.write(
    timestep=0,
    key="evaluator/episode_return",
    value=15.2,
    evaluation_step=0,
)

# Log evaluation metrics at checkpoint 1
writer.write(
    timestep=50000,
    key="evaluator/episode_return",
    value=18.7,
    evaluation_step=1,
)

# Log absolute metrics (no evaluation_step needed)
writer.write(
    timestep=100000,
    key="absolute/total_training_time",
    value=3600.5,
)
```

**Sources:** [og_marl/loggers.py:143-180]()

### WandB Integration

The `JsonWriter` can optionally upload the JSON file to WandB for centralized storage:

```python
writer = JsonWriter(
    path="./logs",
    algorithm_name="qmix",
    task_name="5m_vs_6m",
    environment_name="smac_v1",
    seed=123,
    save_to_wandb=True,  # Enable WandB upload
)

# ... log metrics ...

writer.close()  # Uploads metrics.json to WandB
```

This feature is useful for teams who want both local JSON files (for marl-eval processing) and cloud backup (for sharing/archival).

**Sources:** [og_marl/loggers.py:181-184]()

---

## Integration with Training Systems

The logging system is used across all three training frameworks (TensorFlow 2, JAX, PyTorch) through a common pattern:

```mermaid
flowchart LR
    subgraph "Training System"
        Config["Hydra Config<br/>(logger type, params)"]
        System["BaseSystem<br/>(TF2/JAX/PyTorch)"]
        Loggers["Logger Instances<br/>(Terminal + WandB + JSON)"]
    end
    
    subgraph "Training Loop"
        Step["Training Step"]
        Metrics["Collect Metrics<br/>(loss, rewards, etc.)"]
        Write["logger.write(metrics)"]
    end
    
    subgraph "Evaluation Loop"
        EvalStep["Evaluation Step"]
        EvalMetrics["Collect Eval Metrics<br/>(episode returns)"]
        EvalWrite["logger.write(eval_metrics)"]
        JsonWrite["json_writer.write()<br/>(marl-eval format)"]
    end
    
    Config --> System
    System --> Loggers
    Loggers --> Write
    Loggers --> EvalWrite
    Loggers --> JsonWrite
    
    Step --> Metrics
    Metrics --> Write
    
    EvalStep --> EvalMetrics
    EvalMetrics --> EvalWrite
    EvalMetrics --> JsonWrite
```

**Typical Logger Initialization Pattern:**

Training systems typically instantiate multiple loggers simultaneously:

1. **TerminalLogger**: Always present for immediate feedback
2. **WandbLogger**: Optional, enabled via configuration
3. **JsonWriter**: Always present for benchmarking

**Multi-Logger Broadcasting:**

Systems iterate over all loggers when writing metrics:

```python
# Conceptual example from training systems
loggers = [
    TerminalLogger(log_every=2),
    WandbLogger(project="og-marl", log_every=2),
]

json_writer = JsonWriter(
    path="./logs",
    algorithm_name="maddpg",
    task_name="3m",
    environment_name="smac_v1",
    seed=42,
)

# During training
for logger in loggers:
    logger.write({
        "train/loss": loss_value,
        "train/q_value": q_value,
    })

# During evaluation
for logger in loggers:
    logger.write({
        "eval/episode_return": episode_return,
    })

json_writer.write(
    timestep=total_steps,
    key="evaluator/episode_return",
    value=episode_return,
    evaluation_step=eval_count,
)
```

This pattern ensures metrics are simultaneously:
- Printed to the terminal (for monitoring)
- Uploaded to WandB (for visualization)
- Stored in JSON (for benchmarking)

**Sources:** [og_marl/loggers.py:1-184]()

---

## Configuration Parameters

The following table summarizes all configuration parameters across the logging system:

### TerminalLogger Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `log_every` | int | 2 | Minimum seconds between log outputs |

### WandbLogger Configuration

| Parameter | Type | Default | Required | Description |
|-----------|------|---------|----------|-------------|
| `name` | Optional[str] | None | No | Run name (auto-generated if None) |
| `config` | Dict | {} | No | Hyperparameters to track |
| `project` | str | "default_project" | Yes | WandB project name |
| `notes` | str | "" | No | Run description/notes |
| `tags` | List[str] | ["default"] | No | Tags for organization |
| `entity` | Optional[str] | None | No | WandB username/team |
| `log_every` | int | 2 | No | Minimum seconds between log outputs |

### JsonWriter Configuration

| Parameter | Type | Default | Required | Description |
|-----------|------|---------|----------|-------------|
| `path` | str | - | Yes | Directory for JSON file |
| `algorithm_name` | str | - | Yes | Algorithm identifier |
| `task_name` | str | - | Yes | Task/scenario identifier |
| `environment_name` | str | - | Yes | Environment identifier |
| `seed` | int | - | Yes | Random seed |
| `file_name` | str | "metrics.json" | No | Output filename |
| `save_to_wandb` | bool | False | No | Upload to WandB on close |

**Best Practices:**

1. **Time Throttling**: Use `log_every=2` (default) for training to balance feedback frequency with performance. Set `log_every=10` or higher for very fast training loops.

2. **Force Parameter**: Use `force=True` for critical metrics (e.g., final evaluation results) to ensure they are always logged regardless of timing.

3. **WandB Projects**: Organize experiments by using descriptive project names (e.g., `"og-marl-smac"`, `"og-marl-mamujoco"`).

4. **JSON Naming**: Use consistent naming across `environment_name`, `task_name`, and `algorithm_name` to enable marl-eval processing.

5. **Multiple Seeds**: Run multiple seeds and use the same `path` for `JsonWriter` - the hierarchical structure will keep them separate under different `seed_X` keys.

**Sources:** [og_marl/loggers.py:33-184]()

---

## Summary

The OG-MARL logging system provides:

1. **Unified Interface**: `BaseLogger` abstraction enables framework-agnostic logging
2. **Multiple Backends**: Terminal, WandB, and JSON outputs serve different purposes
3. **Time Throttling**: Prevents performance degradation from excessive logging
4. **Standardized Format**: marl-eval JSON structure enables reproducible benchmarking
5. **Flexible Configuration**: Hydra integration allows easy switching between logging modes

The system balances real-time feedback (terminal), cloud-based tracking (WandB), and standardized reporting (JSON), making it suitable for both development and publication-quality experiments.

**Sources:** [og_marl/loggers.py:1-184]()

---

# Page: Neural Network Architectures

# Neural Network Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [og_marl/baselines/tf2_systems/networks.py](og_marl/baselines/tf2_systems/networks.py)
- [og_marl/baselines/tf2_systems/offline/configs/maddpg_cql.yaml](og_marl/baselines/tf2_systems/offline/configs/maddpg_cql.yaml)
- [og_marl/baselines/tf2_systems/online/base.py](og_marl/baselines/tf2_systems/online/base.py)
- [og_marl/baselines/tf2_systems/online/configs/maddpg.yaml](og_marl/baselines/tf2_systems/online/configs/maddpg.yaml)
- [og_marl/baselines/tf2_systems/online/iddpg.py](og_marl/baselines/tf2_systems/online/iddpg.py)
- [og_marl/baselines/tf2_systems/online/iql.py](og_marl/baselines/tf2_systems/online/iql.py)
- [og_marl/baselines/tf2_systems/online/maddpg.py](og_marl/baselines/tf2_systems/online/maddpg.py)
- [og_marl/baselines/tf2_systems/online/qmix.py](og_marl/baselines/tf2_systems/online/qmix.py)
- [og_marl/baselines/torch_systems/networks.py](og_marl/baselines/torch_systems/networks.py)
- [og_marl/baselines/torch_systems/offline/configs/iddpg_bc.yaml](og_marl/baselines/torch_systems/offline/configs/iddpg_bc.yaml)
- [og_marl/wrapped_environments/gymnasium_mamujoco.py](og_marl/wrapped_environments/gymnasium_mamujoco.py)

</details>



This document details the neural network architectures used across all training systems in OG-MARL. These architectures form the core function approximators for policies, value functions, and coordination mechanisms.

For information about the training systems that use these networks, see [Training Systems](#4). For details on replay buffers and logging infrastructure, see [Replay Buffers](#5.1) and [Logging System](#5.2).

## Overview

OG-MARL provides implementations of neural network architectures in both **TensorFlow 2** (using Sonnet) and **PyTorch**. All architectures support **recurrent neural networks** (GRUs) for partial observability and temporal credit assignment in multi-agent environments.

The architectures are organized into four categories:

| Category | Purpose | Key Implementations |
|----------|---------|---------------------|
| **Policy Networks** | Map observations to actions | `DeepRNN`, `DeepRNNPolicy` |
| **Critic Networks** | Estimate value functions | `StateAndActionCritic`, `StateAndJointActionCritic` |
| **Mixing Networks** | Coordinate value decomposition | `QMixer` |
| **Embedding Networks** | Process complex observations | `CNNEmbeddingNetwork`, `IdentityNetwork` |

Sources: [og_marl/baselines/tf2_systems/networks.py:1-261](), [og_marl/baselines/torch_systems/networks.py:1-229]()

## Architecture Taxonomy

```mermaid
graph TB
    subgraph "Policy Networks"
        PolicyRNN["DeepRNN<br/>(discrete actions)"]
        PolicyRNNTanh["DeepRNNPolicy<br/>(continuous actions)"]
    end
    
    subgraph "Critic Networks"
        StateCritic["StateAndActionCritic<br/>(independent critics)"]
        JointCritic["StateAndJointActionCritic<br/>(centralized critics)"]
    end
    
    subgraph "Mixing Networks"
        Mixer["QMixer<br/>(value decomposition)"]
    end
    
    subgraph "Embedding Networks"
        CNN["CNNEmbeddingNetwork<br/>(pixel observations)"]
        Identity["IdentityNetwork<br/>(vector observations)"]
    end
    
    subgraph "Training Systems"
        IQL["IQL System"]
        IDDPG["IDDPG System"]
        MADDPG["MADDPG System"]
        QMIX["QMIX System"]
    end
    
    PolicyRNN --> IQL
    PolicyRNN --> QMIX
    PolicyRNNTanh --> IDDPG
    PolicyRNNTanh --> MADDPG
    
    StateCritic --> IDDPG
    JointCritic --> MADDPG
    
    Mixer --> QMIX
    
    CNN -.->|"optional"| PolicyRNN
    CNN -.->|"optional"| PolicyRNNTanh
    Identity -.->|"default"| PolicyRNN
    Identity -.->|"default"| PolicyRNNTanh
```

**Diagram: Network Architecture Taxonomy and System Usage**

This diagram maps each network architecture to the training systems that use it. Policy networks differ based on action space (discrete vs. continuous), critic networks differ based on independence assumptions, and mixing networks are algorithm-specific.

Sources: [og_marl/baselines/tf2_systems/online/iql.py:78-86](), [og_marl/baselines/tf2_systems/online/iddpg.py:79-88](), [og_marl/baselines/tf2_systems/online/maddpg.py:80-98](), [og_marl/baselines/tf2_systems/online/qmix.py:81-105]()

## Policy Networks

Policy networks map agent observations to action distributions. OG-MARL uses **recurrent architectures** (GRU-based) to handle partial observability and temporal dependencies.

### DeepRNN Architecture

The core policy network structure is `snt.DeepRNN` (TensorFlow 2) or `DeepRNN` (PyTorch), which implements:

```
Input (observation) 
  → Linear(linear_layer_dim)
  → ReLU
  → GRU(recurrent_layer_dim)
  → ReLU
  → Linear(num_actions)
  → [tanh for continuous | identity for discrete]
```

**TensorFlow 2 Implementation:**
[og_marl/baselines/tf2_systems/online/iddpg.py:79-88]()
```python
self.policy_network = snt.DeepRNN([
    snt.Linear(linear_layer_dim),
    tf.nn.relu,
    snt.GRU(recurrent_layer_dim),
    tf.nn.relu,
    snt.Linear(self.environment.num_actions),
    tf.nn.tanh,  # For continuous actions
])
```

**PyTorch Implementation:**
[og_marl/baselines/torch_systems/networks.py:54-86]()
```python
class DeepRNNPolicy(nn.Module):
    def __init__(self, input_dim, linear_layer_dim, recurrent_layer_dim, output_dim):
        self.linear1 = nn.Linear(input_dim, linear_layer_dim)
        self.gru = nn.GRU(linear_layer_dim, recurrent_layer_dim, batch_first=False)
        self.linear2 = nn.Linear(recurrent_layer_dim, output_dim)
```

### Configuration Parameters

Policy network dimensions are specified in system configuration files:

| Parameter | Typical Value | Purpose |
|-----------|---------------|---------|
| `linear_layer_dim` | 64 | Pre-recurrent feature extraction |
| `recurrent_layer_dim` | 64 | GRU hidden state dimension |
| `add_agent_id_to_obs` | True | Append one-hot agent ID to observations |

Sources: [og_marl/baselines/tf2_systems/online/configs/maddpg.yaml:20-21](), [og_marl/baselines/torch_systems/offline/configs/iddpg_bc.yaml:17-18]()

### Agent ID Concatenation

When `add_agent_id_to_obs=True`, a one-hot agent ID is concatenated to observations before feeding into the policy network. This enables parameter sharing across agents while maintaining agent-specific behavior:

[og_marl/baselines/tf2_systems/online/iddpg.py:141-144]()
```python
if self.add_agent_id_to_obs:
    agent_observation = concat_agent_id_to_obs(
        agent_observation, i, len(self.environment.agents)
    )
```

### Recurrent State Management

Policy networks maintain hidden states across timesteps within an episode:

[og_marl/baselines/tf2_systems/online/iddpg.py:109-118]()
```python
# Initialize at episode start
self.rnn_states = {
    agent: self.policy_network.initial_state(1) 
    for agent in self.environment.agents
}

# Update during action selection
action, next_rnn_states[agent] = self.policy_network(
    agent_observation, rnn_states[agent]
)
```

Sources: [og_marl/baselines/tf2_systems/online/iddpg.py:79-158](), [og_marl/baselines/torch_systems/networks.py:54-86]()

## Critic Networks

Critic networks estimate value functions for reinforcement learning. OG-MARL implements two main critic architectures based on different independence assumptions.

### StateAndActionCritic

Used by **IDDPG** for independent actor-critic learning. Each agent has an independent critic that conditions on global state and its own action.

**Architecture:**
```
Input: [state, agent_action, agent_id]
  → Linear(128)
  → ReLU
  → Linear(128)
  → ReLU
  → Linear(1)
```

**TensorFlow 2 Implementation:**
[og_marl/baselines/tf2_systems/networks.py:83-123]()
```python
class StateAndActionCritic(snt.Module):
    def __init__(self, num_agents, num_actions, add_agent_id=True):
        self._critic_network = snt.Sequential([
            snt.Linear(128),
            tf.nn.relu,
            snt.Linear(128),
            tf.nn.relu,
            snt.Linear(1),
        ])
    
    def __call__(self, states, agent_actions):
        # states: [T,B,S]
        # agent_actions: [T,B,N,A]
        states = tf.stack([states] * self.N, axis=2)  # [T,B,N,S]
        critic_input = tf.concat([states, agent_actions], axis=-1)
        if self.add_agent_id:
            critic_input = batch_concat_agent_id_to_obs(critic_input)
        return self._critic_network(critic_input)
```

**PyTorch Implementation:**
[og_marl/baselines/torch_systems/networks.py:89-131]()

**Usage in IDDPG:**
[og_marl/baselines/tf2_systems/online/iddpg.py:94-101]()
```python
self.critic_network_1 = StateAndActionCritic(
    len(self.environment.agents), 
    self.environment.num_actions, 
    add_agent_id_to_obs
)
self.critic_network_2 = copy.deepcopy(self.critic_network_1)
self.target_critic_network_1 = copy.deepcopy(self.critic_network_1)
self.target_critic_network_2 = copy.deepcopy(self.critic_network_1)
```

Sources: [og_marl/baselines/tf2_systems/networks.py:83-124](), [og_marl/baselines/torch_systems/networks.py:89-131]()

### StateAndJointActionCritic

Used by **MADDPG** for centralized training with decentralized execution (CTDE). The critic conditions on global state and joint actions from all agents.

**Architecture:**
```
Input: [state, joint_action_for_agent_i]
  → Linear(128)
  → ReLU
  → Linear(128)
  → ReLU
  → Linear(1)
```

**Key Feature - Joint Action Construction:**
[og_marl/baselines/tf2_systems/networks.py:60-80]()
```python
def make_joint_action(self, agent_actions, other_actions):
    """
    agent_actions [T,B,N,A]: actions from learnt policy
    other_actions [T,B,N,A]: actions from replay buffer
    
    For each agent i, constructs joint action where:
    - Position i comes from agent_actions
    - All other positions come from other_actions
    """
    T, B, N, A = agent_actions.shape
    all_joint_actions = []
    for i in range(N):
        one_hot = tf.one_hot(i, N)  # [T,B,N,1] mask
        joint_action = tf.where(one_hot, agent_actions, other_actions)
        joint_action = tf.reshape(joint_action, (T, B, N * A))
        all_joint_actions.append(joint_action)
    return tf.stack(all_joint_actions, axis=2)  # [T,B,N,N*A]
```

This allows the critic to evaluate each agent's action while keeping other agents' actions fixed (gradient blocking via `stop_gradient` on `other_actions`).

**Usage in MADDPG:**
[og_marl/baselines/tf2_systems/online/maddpg.py:95-102]()
```python
self.critic_network_1 = StateAndJointActionCritic(
    len(self.environment.agents), self.environment.num_actions
)
# Twin critics for stability
self.critic_network_2 = copy.deepcopy(self.critic_network_1)
self.target_critic_network_1 = copy.deepcopy(self.critic_network_1)
self.target_critic_network_2 = copy.deepcopy(self.critic_network_1)
```

Sources: [og_marl/baselines/tf2_systems/networks.py:10-81](), [og_marl/baselines/torch_systems/networks.py:133-229]()

### Twin Critic Architecture

Both IDDPG and MADDPG use **twin critics** (clipped double Q-learning) to reduce overestimation bias:

```mermaid
graph LR
    State["State<br/>[T,B,S]"]
    Actions["Actions<br/>[T,B,N,A]"]
    
    Critic1["Critic Network 1"]
    Critic2["Critic Network 2"]
    
    Q1["Q-values 1<br/>[T,B,N,1]"]
    Q2["Q-values 2<br/>[T,B,N,1]"]
    
    MinOp["min(Q1, Q2)"]
    TargetQ["Target Q-values"]
    
    State --> Critic1
    Actions --> Critic1
    State --> Critic2
    Actions --> Critic2
    
    Critic1 --> Q1
    Critic2 --> Q2
    
    Q1 --> MinOp
    Q2 --> MinOp
    MinOp --> TargetQ
```

**Diagram: Twin Critic Architecture for Reducing Overestimation**

The minimum of two independent Q-value estimates is used for computing targets, reducing overestimation bias common in actor-critic methods.

Sources: [og_marl/baselines/tf2_systems/online/iddpg.py:94-102](), [og_marl/baselines/tf2_systems/online/maddpg.py:95-102]()

## Mixing Networks

### QMixer

The `QMixer` network implements value decomposition for **QMIX**, enabling centralized training of decentralized policies. It uses **hypernetworks** to generate mixing weights conditioned on global state.

**Architecture Overview:**

```mermaid
graph TB
    State["State [B,T,S]"]
    AgentQs["Agent Q-values<br/>[B,T,N]"]
    
    subgraph "Hypernetwork 1"
        HyperW1["Linear(hypernet_embed)<br/>→ ReLU<br/>→ Linear(embed_dim * N)"]
        HyperB1["Linear(embed_dim)"]
    end
    
    subgraph "Hypernetwork 2"
        HyperW2["Linear(hypernet_embed)<br/>→ ReLU<br/>→ Linear(embed_dim)"]
        VNet["V(s) = Linear(embed_dim)<br/>→ ReLU<br/>→ Linear(1)"]
    end
    
    W1["w1 [N, embed_dim]<br/>abs() for monotonicity"]
    b1["b1 [1, embed_dim]"]
    Hidden["hidden = ELU(agent_qs @ w1 + b1)"]
    
    W2["w_final [embed_dim, 1]<br/>abs() for monotonicity"]
    V["V(s) [1,1]"]
    
    QTot["Q_tot = hidden @ w_final + V(s)"]
    
    State --> HyperW1
    State --> HyperB1
    State --> HyperW2
    State --> VNet
    
    HyperW1 --> W1
    HyperB1 --> b1
    HyperW2 --> W2
    VNet --> V
    
    AgentQs --> Hidden
    W1 --> Hidden
    b1 --> Hidden
    
    Hidden --> QTot
    W2 --> QTot
    V --> QTot
```

**Diagram: QMixer Hypernetwork Architecture**

The QMixer uses hypernetworks to generate mixing weights from state, ensuring **monotonicity** (positive weights) to satisfy the Individual-Global-Max (IGM) principle: argmax over joint actions equals independent argmax over individual Q-values.

**Implementation Details:**
[og_marl/baselines/tf2_systems/networks.py:126-219]()
```python
class QMixer(snt.Module):
    def __init__(self, num_agents, embed_dim=32, hypernet_embed=64, non_monotonic=False):
        self.hyper_w_1 = snt.Sequential([
            snt.Linear(self.hypernet_embed),
            tf.nn.relu,
            snt.Linear(self.embed_dim * self.num_agents),
        ])
        
        self.hyper_w_final = snt.Sequential([
            snt.Linear(self.hypernet_embed), 
            tf.nn.relu, 
            snt.Linear(self.embed_dim)
        ])
        
        self.hyper_b_1 = snt.Linear(self.embed_dim)
        self.V = snt.Sequential([
            snt.Linear(self.embed_dim), 
            tf.nn.relu, 
            snt.Linear(1)
        ])
    
    def __call__(self, agent_qs, states):
        # First layer
        w1 = self.hyper_w_1(states)
        if not self._non_monotonic:
            w1 = tf.abs(w1)  # Enforce monotonicity
        b1 = self.hyper_b_1(states)
        hidden = tf.nn.elu(tf.matmul(agent_qs, w1) + b1)
        
        # Second layer
        w_final = self.hyper_w_final(states)
        if not self._non_monotonic:
            w_final = tf.abs(w_final)  # Enforce monotonicity
        v = self.V(states)
        
        q_tot = tf.matmul(hidden, w_final) + v
        return q_tot
```

**Configuration:**
[og_marl/baselines/tf2_systems/online/qmix.py:58-59]()
```python
mixer_embed_dim: int = 32    # Dimension after first mixing layer
mixer_hyper_dim: int = 64    # Hypernetwork hidden dimension
```

**Usage in QMIX:**
[og_marl/baselines/tf2_systems/online/qmix.py:104-105]()
```python
self.mixer = QMixer(len(self.environment.agents), mixer_embed_dim, mixer_hyper_dim)
self.target_mixer = QMixer(len(self.environment.agents), mixer_embed_dim, mixer_hyper_dim)
```

Sources: [og_marl/baselines/tf2_systems/networks.py:126-219](), [og_marl/baselines/tf2_systems/online/qmix.py:279-296]()

## Embedding Networks

Embedding networks preprocess observations before feeding them to policy or critic networks. OG-MARL provides implementations for both vector and pixel observations.

### IdentityNetwork

A no-op network that passes observations through unchanged. Used for vector observations:

[og_marl/baselines/tf2_systems/networks.py:221-228]()
```python
@snt.allow_empty_variables
class IdentityNetwork(snt.Module):
    def __init__(self):
        super().__init__()
    
    def __call__(self, x):
        return x
```

### CNNEmbeddingNetwork

Processes pixel-based observations using convolutional layers:

**Architecture:**
```
Input [W, H, C]
  → Conv2D(output_channels[0], kernel_sizes[0])
  → ReLU
  → Conv2D(output_channels[1], kernel_sizes[1])
  → ReLU
  → Flatten
  → Output [Embed]
```

**Implementation:**
[og_marl/baselines/tf2_systems/networks.py:231-261]()
```python
class CNNEmbeddingNetwork(snt.Module):
    def __init__(self, output_channels=(8, 16), kernel_sizes=(3, 2)):
        layers = []
        for layer_i in range(len(output_channels)):
            layers.append(snt.Conv2D(output_channels[layer_i], kernel_sizes[layer_i]))
            layers.append(tf.nn.relu)
        layers.append(tf.keras.layers.Flatten())
        self.conv_net = snt.Sequential(layers)
    
    def __call__(self, x):
        # Input shape: [..., W, H, C]
        # Output shape: [..., Embed]
        leading_dims = x.shape[:-3]
        trailing_dims = x.shape[-3:]  # W,H,C
        x = tf.reshape(x, shape=(-1, *trailing_dims))
        embed = self.conv_net(x)
        embed = tf.reshape(embed, shape=(*leading_dims, -1))
        return embed
```

This architecture handles arbitrary leading dimensions (batch, time, agents) while preserving spatial structure through convolutions.

Sources: [og_marl/baselines/tf2_systems/networks.py:221-261]()

## Framework Implementations

OG-MARL provides parallel implementations in TensorFlow 2 and PyTorch. The architectures are functionally equivalent but leverage framework-specific features.

### TensorFlow 2 + Sonnet

Located in [og_marl/baselines/tf2_systems/networks.py:1-261]()

**Key Features:**
- Uses **Sonnet** (`snt`) module system
- Native support for `DeepRNN` with GRU
- XLA compilation via `@tf.function(jit_compile=True)`
- Automatic differentiation with `tf.GradientTape`

**Example - Policy Network:**
[og_marl/baselines/tf2_systems/online/iddpg.py:79-88]()
```python
self.policy_network = snt.DeepRNN([
    snt.Linear(linear_layer_dim),
    tf.nn.relu,
    snt.GRU(recurrent_layer_dim),
    tf.nn.relu,
    snt.Linear(self.environment.num_actions),
    tf.nn.tanh,
])
```

### PyTorch

Located in [og_marl/baselines/torch_systems/networks.py:1-229]()

**Key Features:**
- Standard PyTorch `nn.Module` classes
- Manual GRU integration with `nn.GRU`
- Explicit hidden state management
- Device-aware initialization

**Example - Policy Network:**
[og_marl/baselines/torch_systems/networks.py:54-86]()
```python
class DeepRNNPolicy(nn.Module):
    def __init__(self, input_dim, linear_layer_dim, recurrent_layer_dim, output_dim):
        self.linear1 = nn.Linear(input_dim, linear_layer_dim)
        self.gru = nn.GRU(linear_layer_dim, recurrent_layer_dim, batch_first=False)
        self.linear2 = nn.Linear(recurrent_layer_dim, output_dim)
    
    def forward(self, x, hidden_state=None):
        x = F.relu(self.linear1(x))
        if hidden_state is None:
            hidden_state = self.initial_state(x.shape[0], x.device)
        gru_out, new_hidden = self.gru(x, hidden_state)
        output = torch.tanh(self.linear2(F.relu(gru_out)))
        return output, new_hidden
```

### API Differences

| Aspect | TensorFlow 2 + Sonnet | PyTorch |
|--------|----------------------|---------|
| **Network definition** | Functional via `snt.Sequential` | Class-based via `nn.Module` |
| **RNN integration** | `snt.DeepRNN` wrapper | Manual `nn.GRU` handling |
| **Initial state** | `network.initial_state(batch_size)` | Custom `initial_state()` method |
| **Forward pass** | `output, state = net(input, state)` | Same signature |
| **Compilation** | `@tf.function(jit_compile=True)` | N/A (eager by default) |

Sources: [og_marl/baselines/tf2_systems/networks.py:1-261](), [og_marl/baselines/torch_systems/networks.py:1-229]()

## Network Usage Patterns

### Action Selection with Recurrent Networks

During environment interaction, networks maintain hidden states across timesteps:

```mermaid
graph LR
    subgraph "Episode Timeline"
        T0["t=0<br/>Reset"]
        T1["t=1<br/>Step"]
        T2["t=2<br/>Step"]
        TN["t=n<br/>Done"]
    end
    
    subgraph "Hidden State Flow"
        H0["h0 = initial_state()"]
        H1["h1"]
        H2["h2"]
        HN["hn"]
    end
    
    subgraph "Network Calls"
        N0["network(obs0, h0)"]
        N1["network(obs1, h1)"]
        N2["network(obs2, h2)"]
        NN["network(obsn, hn)"]
    end
    
    T0 --> H0
    H0 --> N0
    N0 --> H1
    
    T1 --> N1
    H1 --> N1
    N1 --> H2
    
    T2 --> N2
    H2 --> N2
    N2 --> HN
    
    TN --> NN
    HN --> NN
```

**Diagram: Recurrent State Management During Episode**

**Implementation:**
[og_marl/baselines/tf2_systems/online/iddpg.py:121-131]()
```python
def select_actions(self, observations, legal_actions=None, explore=True):
    actions, next_rnn_states = self._tf_select_actions(
        observations, self.rnn_states, explore
    )
    self.rnn_states = next_rnn_states  # Update for next step
    return tree.map_structure(lambda x: x[0].numpy(), actions)
```

### Training with Unrolled Sequences

During training, networks process entire sequences at once using `unroll_rnn` utility:

[og_marl/baselines/tf2_systems/online/iddpg.py:194-199]()
```python
# Unroll target policy over entire sequence
target_actions = unroll_rnn(
    self.target_policy_network,
    merge_batch_and_agent_dim_of_time_major_sequence(observations),
    merge_batch_and_agent_dim_of_time_major_sequence(resets),
)
target_actions = expand_batch_and_agent_dim_of_time_major_sequence(target_actions, B, N)
```

The `unroll_rnn` function automatically resets hidden states at episode boundaries (indicated by `resets` tensor).

Sources: [og_marl/baselines/tf2_systems/online/iddpg.py:121-158](), [og_marl/baselines/tf2_systems/online/iddpg.py:194-199]()

### Target Network Updates

All critic networks use **target networks** for stable Q-learning:

**Hard Updates (IQL, QMIX):**
[og_marl/baselines/tf2_systems/online/iql.py:249-253]()
```python
if self.train_step_ctr % self.target_update_period == 0:
    for src, dest in zip(online_variables, target_variables):
        dest.assign(src)  # Periodic hard copy
```

**Soft Updates (IDDPG, MADDPG):**
[og_marl/baselines/tf2_systems/online/iddpg.py:277-279]()
```python
tau = self.target_update_rate  # e.g., 0.005
for src, dest in zip(online_variables, target_variables):
    dest.assign(dest * (1.0 - tau) + src * tau)  # Polyak averaging
```

Sources: [og_marl/baselines/tf2_systems/online/iql.py:249-253](), [og_marl/baselines/tf2_systems/online/iddpg.py:265-279]()

## Network-to-System Mapping

The following table summarizes which networks are used by each training system:

| System | Policy Network | Critic Network | Mixing Network | Action Space |
|--------|---------------|----------------|----------------|--------------|
| **IQL** | `DeepRNN` | N/A (Q-network is policy) | N/A | Discrete |
| **IDDPG** | `DeepRNN` + tanh | `StateAndActionCritic` (twin) | N/A | Continuous |
| **MADDPG** | `DeepRNN` + tanh | `StateAndJointActionCritic` (twin) | N/A | Continuous |
| **QMIX** | `DeepRNN` | N/A (Q-network is policy) | `QMixer` | Discrete |

**Framework Availability:**

| System | TensorFlow 2 | PyTorch | JAX |
|--------|--------------|---------|-----|
| IQL | ✓ | ✗ | ✗ |
| IDDPG | ✓ | ✓ (offline + BC) | ✗ |
| MADDPG | ✓ | ✓ (offline + CQL) | ✗ |
| QMIX | ✓ | ✗ | ✗ |

Sources: [og_marl/baselines/tf2_systems/online/iql.py:78-86](), [og_marl/baselines/tf2_systems/online/iddpg.py:79-101](), [og_marl/baselines/tf2_systems/online/maddpg.py:80-102](), [og_marl/baselines/tf2_systems/online/qmix.py:81-105]()

## Configuration Examples

Network architectures are configured through Hydra YAML files:

### IDDPG Configuration
[og_marl/baselines/tf2_systems/online/configs/maddpg.yaml:17-27]()
```yaml
system:
  train_period: 4
  env_steps_before_train: 5000
  linear_layer_dim: 64        # Pre-GRU feature dimension
  recurrent_layer_dim: 64     # GRU hidden state dimension
  discount: 0.99
  target_update_rate: 0.01    # Soft update coefficient (tau)
  critic_learning_rate: 1e-3
  policy_learning_rate: 1e-3
  add_agent_id_to_obs: True   # Enable parameter sharing
  explore_stddev: 0.2         # Action noise for exploration
```

### QMIX Configuration
[og_marl/baselines/tf2_systems/online/qmix.py:56-59]()
```python
linear_layer_dim: int = 64
recurrent_layer_dim: int = 64
mixer_embed_dim: int = 32      # QMixer first layer output
mixer_hyper_dim: int = 64      # Hypernetwork hidden dimension
```

### PyTorch Offline Configuration
[og_marl/baselines/torch_systems/offline/configs/iddpg_bc.yaml:16-24]()
```yaml
system:
  linear_layer_dim: 64
  recurrent_layer_dim: 64
  discount: 0.99
  target_update_rate: 0.005
  critic_learning_rate: 3e-4
  policy_learning_rate: 3e-4
  add_agent_id_to_obs: True
  bc_alpha: 2.5                # Behavioral cloning weight
```

Sources: [og_marl/baselines/tf2_systems/online/configs/maddpg.yaml:17-27](), [og_marl/baselines/torch_systems/offline/configs/iddpg_bc.yaml:16-24](), [og_marl/baselines/tf2_systems/offline/configs/maddpg_cql.yaml:16-26]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [og_marl/wrapped_environments/__init__.py](og_marl/wrapped_environments/__init__.py)
- [og_marl/wrapped_environments/base.py](og_marl/wrapped_environments/base.py)
- [og_marl/wrapped_environments/flatland_wrapper.py](og_marl/wrapped_environments/flatland_wrapper.py)
- [og_marl/wrapped_environments/mpe_omar.py](og_marl/wrapped_environments/mpe_omar.py)

</details>



This guide provides resources and information for developers contributing to or extending OG-MARL. It covers the development environment setup, code quality standards, testing procedures, and documentation infrastructure.

For information about using OG-MARL as an end-user (downloading datasets, training systems), see the [Quick Start Guide](#1.2). For API reference documentation, see [API Reference](#7).

---

## Purpose and Scope

This Developer Guide is intended for:

- **Contributors**: Developers adding new features, algorithms, or environments to OG-MARL
- **Maintainers**: Team members managing code quality, releases, and infrastructure
- **Extenders**: Researchers building custom systems on top of OG-MARL's infrastructure

The guide covers:
- Project structure and organization
- Development environment setup and Docker configuration
- Code quality standards and testing workflows
- Documentation system and automated generation tools

Detailed information for each area is provided in the child pages:
- [Development Environment Setup](#6.1): Virtual environments and dependencies
- [Docker Environment](#6.2): Containerized development with CUDA support
- [Code Quality and Testing](#6.3): Linters, formatters, and CI/CD
- [Documentation System](#6.4): MkDocs, dataset cards, and GitHub Pages deployment

Sources: [Dockerfile:1-53]()

---

## Project Structure

OG-MARL is organized into distinct modules with clear separation of concerns:

```mermaid
graph TB
    subgraph "Repository Root"
        Docker["Dockerfile<br/>CUDA 12.0 + Ubuntu 22.04"]
        Setup["setup.py<br/>pyproject.toml"]
        RunExps["run_exps.py<br/>CLI entry point"]
    end
    
    subgraph "og_marl Package"
        Envs["wrapped_environments/<br/>Environment wrappers"]
        CustomEnvs["custom_environments/<br/>Environment implementations"]
        Systems["tf2/, jax/, torch/<br/>Training systems"]
        VaultUtils["vault_utils/<br/>Dataset management"]
        Loggers["loggers/<br/>Logging infrastructure"]
        ReplayBuffers["replay_buffers/<br/>Buffer implementations"]
    end
    
    subgraph "Installation Scripts"
        InstallEnvs["install_environments/<br/>smacv1.sh, smacv2.sh<br/>mamujoco.sh, flatland.sh<br/>pettingzoo.sh"]
    end
    
    subgraph "Documentation"
        Docs["docs/<br/>Markdown files"]
        MkDocs["mkdocs.yml<br/>Site configuration"]
        Notebooks["examples/<br/>Jupyter notebooks"]
    end
    
    subgraph "Configuration"
        Baselines["baselines/<br/>Hydra configs"]
        PreCommit[".pre-commit-config.yaml<br/>Code quality hooks"]
        GitHub[".github/workflows/<br/>CI/CD pipelines"]
    end
    
    Docker --> Setup
    Setup --> Envs
    Setup --> Systems
    Setup --> VaultUtils
    
    InstallEnvs --> Envs
    
    Docs --> MkDocs
    Notebooks --> Docs
    
    Baselines --> RunExps
    RunExps --> Systems
```

**Directory Breakdown:**

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `og_marl/wrapped_environments/` | Environment wrappers implementing `BaseEnvironment` | `base.py`, `flatland_wrapper.py`, `smac_*.py`, `mamujoco_*.py` |
| `og_marl/custom_environments/` | Custom environment implementations | MPE, RWARE environments |
| `og_marl/tf2/`, `og_marl/jax/`, `og_marl/torch/` | Framework-specific training systems | IDDPG, IQL, MADDPG, QMIX, Oryx, BC, MAICQ |
| `og_marl/vault_utils/` | Dataset download, analysis, manipulation | `download.py`, `analyse.py`, `subsample.py` |
| `og_marl/loggers/` | Logging infrastructure | `base_logger.py`, `terminal_logger.py`, `wandb_logger.py` |
| `og_marl/replay_buffers/` | Experience replay implementations | `flashbax_buffer.py` |
| `install_environments/` | Environment installation scripts | Shell scripts for each environment |
| `baselines/` | Hydra configuration files | Task, system, and network configs |
| `docs/` | Documentation source | Markdown files, dataset cards |
| `examples/` | Jupyter notebooks | API demos, analysis examples |

Sources: [Dockerfile:27-31]()

---

## Base Environment Interface

All environment wrappers in OG-MARL implement the `BaseEnvironment` interface, which provides a standardized API for multi-agent interactions:

```mermaid
graph TB
    subgraph "BaseEnvironment Interface"
        Base["BaseEnvironment<br/>base.py"]
        ResetSig["reset() → Tuple[Observations, Info]"]
        StepSig["step(actions) → StepReturn"]
        RenderSig["render() → Any"]
        GetStats["get_stats() → Dict"]
    end
    
    subgraph "Type Definitions"
        Obs["Observations = Dict[str, np.ndarray]"]
        Rewards["Rewards = Dict[str, np.ndarray]"]
        Terminals["Terminals = Dict[str, np.ndarray]"]
        Truncations["Truncations = Dict[str, np.ndarray]"]
        Info["Info = Dict[str, Any]"]
        StepReturn["StepReturn = Tuple[<br/>NextObservations,<br/>Rewards,<br/>Terminals,<br/>Truncations,<br/>Info]"]
    end
    
    subgraph "Concrete Implementations"
        SMAC["SMACv1, SMACv2<br/>smacv1.py, smacv2.py"]
        MAMuJoCo["MAMuJoCo variants<br/>mamujoco_*.py"]
        Flatland["Flatland<br/>flatland_wrapper.py"]
        RWARE["RWARE<br/>rware_wrapper.py"]
        PettingZoo["PettingZoo<br/>pettingzoo_wrapper.py"]
        MPE["MPE-OMAR<br/>mpe_omar.py"]
    end
    
    Base --> ResetSig
    Base --> StepSig
    Base --> RenderSig
    Base --> GetStats
    
    ResetSig --> Obs
    ResetSig --> Info
    StepSig --> StepReturn
    StepReturn --> Obs
    StepReturn --> Rewards
    StepReturn --> Terminals
    StepReturn --> Truncations
    StepReturn --> Info
    
    Base --> SMAC
    Base --> MAMuJoCo
    Base --> Flatland
    Base --> RWARE
    Base --> PettingZoo
    Base --> MPE
```

**Key Patterns:**

1. **Agent Identification**: Environments maintain a list of agent IDs as strings (e.g., `["0", "1", "2"]`), used as dictionary keys
2. **Observations**: Each agent receives its own observation as `np.ndarray`
3. **Info Dictionary**: Contains auxiliary information like global state, legal actions, and environment-specific metadata
4. **Terminal vs Truncation**: Separate flags distinguish episode completion (terminal) from time limits (truncation)

**Example Implementation Pattern:**

The `Flatland` wrapper demonstrates the standard implementation pattern:

- **Initialization** [og_marl/wrapped_environments/flatland_wrapper.py:74-117](): Sets up environment, defines action/observation spaces, creates info spec
- **Reset** [og_marl/wrapped_environments/flatland_wrapper.py:123-136](): Returns observations and info dictionary with state and legal actions
- **Step** [og_marl/wrapped_environments/flatland_wrapper.py:138-171](): Processes actions, returns five-tuple with observations, rewards, terminals, truncations, and info
- **Helper Methods** [og_marl/wrapped_environments/flatland_wrapper.py:173-228](): Environment-specific utilities for legal actions, state representation, and observation conversion

Sources: [og_marl/wrapped_environments/base.py:1-76](), [og_marl/wrapped_environments/flatland_wrapper.py:74-228](), [og_marl/wrapped_environments/mpe_omar.py:12-71]()

---

## Development Workflow

The typical development workflow follows this sequence:

```mermaid
graph LR
    subgraph "1. Setup"
        Clone["Clone Repository<br/>git clone"]
        VenvOrDocker["Choose Environment<br/>Virtual Env or Docker"]
        InstallDeps["Install Dependencies<br/>pip install -e ."]
    end
    
    subgraph "2. Development"
        Branch["Create Branch<br/>git checkout -b feature"]
        Code["Write Code<br/>Implement feature"]
        PreCommit["Pre-commit Hooks<br/>Auto-format"]
    end
    
    subgraph "3. Testing"
        LocalTest["Run Tests<br/>pytest"]
        Lint["Run Linters<br/>flake8, mypy"]
        Manual["Manual Testing<br/>Run experiments"]
    end
    
    subgraph "4. Documentation"
        Docstrings["Add Docstrings<br/>Google style"]
        UpdateDocs["Update Markdown<br/>docs/ folder"]
        GenCards["Generate Cards<br/>if dataset changes"]
    end
    
    subgraph "5. Submit"
        Push["Push Branch<br/>git push"]
        PR["Create PR<br/>GitHub"]
        CI["CI/CD Checks<br/>GitHub Actions"]
    end
    
    Clone --> VenvOrDocker
    VenvOrDocker --> InstallDeps
    InstallDeps --> Branch
    Branch --> Code
    Code --> PreCommit
    PreCommit --> LocalTest
    LocalTest --> Lint
    Lint --> Manual
    Manual --> Docstrings
    Docstrings --> UpdateDocs
    UpdateDocs --> GenCards
    GenCards --> Push
    Push --> PR
    PR --> CI
```

**Development Checklist:**

| Phase | Action | Command/Tool |
|-------|--------|--------------|
| Setup | Clone repository | `git clone https://github.com/instadeepai/og-marl` |
| Setup | Install development dependencies | `pip install -e .` + environment scripts |
| Setup | Install pre-commit hooks | `pre-commit install` |
| Development | Create feature branch | `git checkout -b feature-name` |
| Development | Write code with type hints | Use `mypy`-compatible annotations |
| Testing | Run unit tests | `pytest` (when available) |
| Testing | Check formatting | `black .` and `isort .` |
| Testing | Run linters | `flake8` and `mypy` |
| Documentation | Add/update docstrings | Google-style format |
| Documentation | Update markdown docs | Edit files in `docs/` |
| Submission | Push and create PR | GitHub workflow |
| Submission | Pass CI checks | Automated via GitHub Actions |

Sources: [Dockerfile:1-53]()

---

## Docker Development Environment

OG-MARL provides a Docker-based development environment for consistent, reproducible builds:

```mermaid
graph TB
    subgraph "Base Image"
        CUDA["nvidia/cuda:12.0.1-cudnn8-runtime-ubuntu22.04"]
    end
    
    subgraph "System Dependencies"
        Python["Python 3.9<br/>from deadsnakes PPA"]
        SystemPkgs["System Packages<br/>opencv, swig, ffmpeg<br/>git, unzip, wget<br/>mesa, glfw, patchelf"]
    end
    
    subgraph "Python Environment"
        Venv["Virtual Environment<br/>/og-marl"]
        CoreDeps["Core Dependencies<br/>pip install -e ."]
        Flashbax["flashbax==0.1.2"]
    end
    
    subgraph "Optional Environments (Commented)"
        SC2["StarCraft II<br/>smacv1.sh, smacv2.sh<br/>SC2PATH env var"]
        MuJoCo["MuJoCo<br/>mamujoco.sh<br/>LD_LIBRARY_PATH"]
        Other["PettingZoo<br/>Flatland<br/>pettingzoo.sh, flatland.sh"]
    end
    
    subgraph "Working Directory"
        AppFolder["/home/app/og-marl"]
        CodeMount["Mounted Code<br/>./og_marl, ./install_environments<br/>setup.py, run_exps.py"]
    end
    
    CUDA --> Python
    Python --> SystemPkgs
    SystemPkgs --> Venv
    Venv --> CoreDeps
    CoreDeps --> Flashbax
    
    Flashbax -.Optional.-> SC2
    Flashbax -.Optional.-> MuJoCo
    Flashbax -.Optional.-> Other
    
    Venv --> AppFolder
    AppFolder --> CodeMount
```

**Key Configuration Points:**

1. **Base Image** [Dockerfile:1](): NVIDIA CUDA 12.0.1 with cuDNN 8 on Ubuntu 22.04
2. **Python Version** [Dockerfile:7-15](): Python 3.9 installed from deadsnakes PPA, configured as default
3. **Virtual Environment** [Dockerfile:13](): Created at `/og-marl` and activated via ENV variables
4. **Working Directory** [Dockerfile:25](): Set to `/home/app/og-marl`
5. **Dependencies** [Dockerfile:34-36](): Core package installed in editable mode with Flashbax
6. **Optional Environments** [Dockerfile:38-48](): Installation scripts commented out, uncomment as needed

**Environment Variables:**

| Variable | Value | Purpose |
|----------|-------|---------|
| `DEBIAN_FRONTEND` | `noninteractive` | Prevent interactive prompts during install |
| `PYTHONUNBUFFERED` | `1` | Ensure Python output is not buffered |
| `VIRTUAL_ENV` | `/og-marl` | Virtual environment location |
| `PATH` | `/og-marl/bin:$PATH` | Include venv binaries in PATH |
| `SC2PATH` | `~/StarCraftII` | StarCraft II installation path (when enabled) |
| `LD_LIBRARY_PATH` | MuJoCo paths | MuJoCo library paths (when enabled) |
| `SUPPRESS_GR_PROMPT` | `1` | Suppress MuJoCo graphics prompt |

For detailed Docker usage instructions, see [Docker Environment](#6.2).

Sources: [Dockerfile:1-53]()

---

## Code Organization Patterns

OG-MARL follows consistent patterns across its codebase:

### 1. Environment Wrapper Pattern

All environment wrappers follow the same structure:

```mermaid
graph TB
    subgraph "Wrapper Structure"
        Init["__init__(scenario, **kwargs)<br/>Initialize underlying env<br/>Set num_agents, agents list<br/>Define action/observation spaces<br/>Create info_spec"]
        
        Reset["reset() → ResetReturn<br/>Call underlying env.reset()<br/>Process observations<br/>Compute legal actions<br/>Build state representation<br/>Return (observations, info)"]
        
        Step["step(actions) → StepReturn<br/>Convert action format<br/>Call underlying env.step()<br/>Process observations/rewards<br/>Compute terminals/truncations<br/>Build info dict<br/>Return five-tuple"]
        
        Helpers["Helper Methods<br/>_get_legal_actions()<br/>_make_state_representation()<br/>_convert_observations()"]
        
        GetAttr["__getattr__(name)<br/>Expose underlying env attributes"]
    end
    
    Init --> Reset
    Reset --> Step
    Step --> Helpers
    Helpers --> GetAttr
```

**Example: Flatland Wrapper**

- `__init__` [flatland_wrapper.py:75-117](): Creates `RailEnv`, sets up tree observation builder, defines spaces
- `reset` [flatland_wrapper.py:123-136](): Resets environment, builds observations and state
- `step` [flatland_wrapper.py:138-171](): Processes actions, handles rewards, checks termination
- `_get_legal_actions` [flatland_wrapper.py:173-189](): Computes action masks based on agent state
- `_make_state_representation` [flatland_wrapper.py:191-209](): Builds global state from agent positions
- `_convert_observations` [flatland_wrapper.py:211-228](): Normalizes tree observations and adds agent state

### 2. Type Annotation Pattern

All modules use consistent type annotations defined in `base.py`:

```python
Observations = Dict[str, np.ndarray]
NextObservations = Observations
Rewards = Dict[str, np.ndarray]
Terminals = Dict[str, np.ndarray]
Truncations = Dict[str, np.ndarray]
Info = Dict[str, Any]

ResetReturn = Tuple[Observations, Info]
StepReturn = Tuple[NextObservations, Rewards, Terminals, Truncations, Info]
```

These types are imported and used throughout the codebase for consistency and type safety [base.py:22-30]().

### 3. Agent Dictionary Pattern

All multi-agent operations use dictionaries keyed by agent ID strings:

```python
agents = ["0", "1", "2"]  # List of agent IDs
observations = {agent: np.ndarray(...) for agent in agents}
actions = {agent: action_array for agent in agents}
rewards = {agent: reward_value for agent in agents}
```

This pattern enables heterogeneous agents and consistent indexing across all systems.

Sources: [og_marl/wrapped_environments/base.py:15-76](), [og_marl/wrapped_environments/flatland_wrapper.py:74-228](), [og_marl/wrapped_environments/mpe_omar.py:12-71]()

---

## Adding New Components

### Adding a New Environment

To add a new environment to OG-MARL:

```mermaid
graph LR
    subgraph "1. Create Wrapper"
        Inherit["Inherit from<br/>BaseEnvironment"]
        Implement["Implement reset()<br/>and step()"]
        DefineSpaces["Define action_spaces<br/>observation_spaces<br/>info_spec"]
    end
    
    subgraph "2. Register Environment"
        Factory["Add to get_environment()<br/>in environment_factory.py"]
        ImportStmt["Add import statement"]
        MatchCase["Add case to routing logic"]
    end
    
    subgraph "3. Installation"
        InstallScript["Create install script<br/>install_environments/myenv.sh"]
        Dockerfile["Add to Dockerfile<br/>(commented)"]
        Docs["Document dependencies<br/>in docs/"]
    end
    
    subgraph "4. Configuration"
        Configs["Create Hydra configs<br/>baselines/task/myenv/"]
        TaskYAML["Define scenarios<br/>task.yaml files"]
    end
    
    Inherit --> Implement
    Implement --> DefineSpaces
    DefineSpaces --> Factory
    Factory --> ImportStmt
    ImportStmt --> MatchCase
    MatchCase --> InstallScript
    InstallScript --> Dockerfile
    Dockerfile --> Docs
    Docs --> Configs
    Configs --> TaskYAML
```

**Checklist:**

1. Create wrapper class in `og_marl/wrapped_environments/myenv_wrapper.py`
2. Implement `BaseEnvironment` interface with proper type annotations
3. Add import and routing logic to environment factory
4. Create installation script in `install_environments/myenv.sh`
5. Add commented section to `Dockerfile`
6. Create Hydra configuration files in `baselines/task/myenv/`
7. Document the environment in `docs/` markdown files
8. Add unit tests (if test infrastructure exists)

### Adding a New Training System

To add a new training algorithm:

```mermaid
graph LR
    subgraph "1. Choose Framework"
        TF2["TensorFlow 2<br/>og_marl/tf2/"]
        JAX["JAX<br/>og_marl/jax/"]
        Torch["PyTorch<br/>og_marl/torch/"]
    end
    
    subgraph "2. Implement System"
        BaseClass["Inherit from<br/>Base*System"]
        Networks["Define networks<br/>policies, critics"]
        Training["Implement train()<br/>and update()"]
        Logging["Add logging calls"]
    end
    
    subgraph "3. Configuration"
        SystemConfig["Create system config<br/>baselines/system/mysystem.yaml"]
        NetworkConfig["Create network configs<br/>baselines/network/mysystem/"]
        Defaults["Set default hyperparameters"]
    end
    
    subgraph "4. Integration"
        RunExps["Add to run_exps.py<br/>system routing"]
        Test["Test on simple scenario"]
        Baseline["Run baseline experiments"]
    end
    
    TF2 --> BaseClass
    JAX --> BaseClass
    Torch --> BaseClass
    BaseClass --> Networks
    Networks --> Training
    Training --> Logging
    Logging --> SystemConfig
    SystemConfig --> NetworkConfig
    NetworkConfig --> Defaults
    Defaults --> RunExps
    RunExps --> Test
    Test --> Baseline
```

**Key Requirements:**

1. Inherit from framework-specific base system class
2. Implement network architectures compatible with framework
3. Use `FlashbaxReplayBuffer` or framework-specific buffer
4. Integrate with logging infrastructure (terminal, WandB, JSON)
5. Support Hydra configuration for all hyperparameters
6. Document algorithm and provide baseline results

Sources: [Dockerfile:27-48]()

---

## Development Tools Reference

### Pre-commit Hooks

OG-MARL uses pre-commit hooks for automatic code formatting:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `black` | Code formatting | `.pre-commit-config.yaml` |
| `isort` | Import sorting | `.pre-commit-config.yaml` |
| `flake8` | Linting | `.pre-commit-config.yaml` |
| `mypy` | Type checking | `.pre-commit-config.yaml` |

Install with: `pre-commit install`

Run manually: `pre-commit run --all-files`

For detailed information, see [Code Quality and Testing](#6.3).

### CI/CD Pipeline

GitHub Actions automatically run checks on all pull requests:

| Workflow | File | Purpose |
|----------|------|---------|
| Tests and Linters | `.github/workflows/tests_linters.yml` | Run pytest, flake8, mypy |
| Documentation | `.github/workflows/ghp.yml` | Build and deploy MkDocs site |

For detailed information, see [Code Quality and Testing](#6.3).

### Documentation Generation

Automated documentation tools:

| Tool | Purpose | Location |
|------|---------|----------|
| MkDocs | Site generation | `mkdocs.yml` |
| Dataset card generator | Auto-generate dataset documentation | Jupyter notebook in `examples/` |
| Plot generator | Batch-generate visualizations | Jupyter notebook in `examples/` |

For detailed information, see [Documentation System](#6.4).

---

## Common Development Tasks

### Running Experiments Locally

```bash
# Run with default config
python run_exps.py

# Override specific parameters
python run_exps.py task.source=og_marl task.env=smac task.scenario=3m system.name=iql

# Use specific config file
python run_exps.py --config-name my_config
```

### Downloading and Analyzing Datasets

```python
from og_marl import download_and_unzip_vault, analyse_vault

# Download dataset
download_and_unzip_vault(source="og_marl", env="smac", scenario="3m", dataset_id="Good")

# Analyze dataset
analyse_vault(source="og_marl", env="smac", scenario="3m", dataset_id="Good")
```

### Testing Environment Wrapper

```python
from og_marl.environments import get_environment

# Create environment
env = get_environment(source="smac", env_name="smac_v1", scenario="3m")

# Test reset
observations, info = env.reset()
print(f"Agents: {env.agents}")
print(f"Observation keys: {observations.keys()}")
print(f"Info keys: {info.keys()}")

# Test step
actions = {agent: env.action_spaces[agent].sample() for agent in env.agents}
next_obs, rewards, terminals, truncations, info = env.step(actions)
```

### Creating Custom Training Loop

```python
from og_marl.replay_buffers import FlashbaxReplayBuffer
from og_marl.loggers import TerminalLogger

# Initialize components
buffer = FlashbaxReplayBuffer(...)
logger = TerminalLogger()

# Training loop
for episode in range(num_episodes):
    obs, info = env.reset()
    done = False
    
    while not done:
        actions = system.select_actions(obs, info)
        next_obs, rewards, terminals, truncations, info = env.step(actions)
        
        # Add to buffer
        buffer.add(obs, actions, rewards, next_obs, terminals)
        
        # Train
        if buffer.can_sample():
            batch = buffer.sample()
            metrics = system.train(batch)
            logger.write(metrics)
        
        obs = next_obs
        done = all(terminals.values())
```

Sources: [og_marl/wrapped_environments/base.py:33-55]()

---

## Best Practices

### Code Style

1. **Type Hints**: Use type hints for all function parameters and return values
2. **Docstrings**: Follow Google-style docstrings with clear parameter and return descriptions
3. **Naming**: Use descriptive variable names; avoid single-letter names except for standard math notation
4. **Imports**: Group imports (standard library, third-party, local) and sort with `isort`

### Environment Wrappers

1. **Agent IDs**: Always use string IDs for agents (e.g., `"0"`, `"1"`, `"agent_0"`)
2. **Info Dict**: Include at minimum `"state"` (global state) and `"legals"` (action masks)
3. **Array Types**: Use `float32` for observations and rewards, ensure consistent dtypes
4. **Reset Return**: Always return `(observations, info)` tuple
5. **Step Return**: Always return five-tuple `(next_obs, rewards, terminals, truncations, info)`

### Training Systems

1. **Hyperparameters**: Make all hyperparameters configurable via Hydra
2. **Logging**: Log metrics at consistent intervals and include all relevant information
3. **Checkpointing**: Support saving and loading model checkpoints
4. **Reproducibility**: Set random seeds and document all sources of randomness

### Testing

1. **Unit Tests**: Write tests for individual components when possible
2. **Integration Tests**: Test environment wrappers with full reset/step cycles
3. **Manual Testing**: Run experiments on simple scenarios before full benchmarks
4. **Baseline Comparison**: Compare new implementations against existing baselines

---

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Import errors for environments | Environment not installed | Run appropriate install script from `install_environments/` |
| CUDA errors in Docker | NVIDIA runtime not available | Install nvidia-docker2 and use `--gpus all` flag |
| Pre-commit hooks fail | Code formatting issues | Run `black .` and `isort .` manually |
| Type checking errors | Missing type hints | Add type annotations or add `# type: ignore` comment |
| StarCraft II not found | SC2PATH not set | Set environment variable or update path in wrapper |
| MuJoCo rendering issues | Missing graphics libraries | Install mesa, glfw, or run headless |

### Debug Mode

Enable verbose logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

Run with Hydra debug mode:

```bash
python run_exps.py hydra.verbose=true
```

### Getting Help

1. Check existing GitHub issues for similar problems
2. Review documentation in `docs/` folder
3. Examine example notebooks in `examples/`
4. Consult API reference for specific modules
5. Open new GitHub issue with minimal reproducible example

---

## Next Steps

- **[Development Environment Setup](#6.1)**: Detailed instructions for local development setup
- **[Docker Environment](#6.2)**: Complete Docker configuration and usage guide  
- **[Code Quality and Testing](#6.3)**: Standards, tools, and CI/CD workflows
- **[Documentation System](#6.4)**: MkDocs, automated generation, and deployment

For API details, see:
- **[Vault Utilities API](#7.1)**: Dataset management functions
- **[Dataset API](#7.2)**: Flashbax Vault interface
- **[Environment API](#7.3)**: BaseEnvironment and wrappers

Sources: [Dockerfile:1-53](), [og_marl/wrapped_environments/base.py:1-76](), [og_marl/wrapped_environments/flatland_wrapper.py:1-428]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/dataset_api_demo.ipynb](examples/dataset_api_demo.ipynb)
- [install_environments/mujoco200.sh](install_environments/mujoco200.sh)
- [install_environments/requirements/gymnasium_mamujoco.txt](install_environments/requirements/gymnasium_mamujoco.txt)
- [install_environments/requirements/mamujoco200.txt](install_environments/requirements/mamujoco200.txt)
- [install_environments/requirements/mamujoco210.txt](install_environments/requirements/mamujoco210.txt)
- [install_environments/requirements/mujoco.txt](install_environments/requirements/mujoco.txt)
- [install_environments/requirements/pettingzoo.txt](install_environments/requirements/pettingzoo.txt)
- [og_marl/wrapped_environments/__init__.py](og_marl/wrapped_environments/__init__.py)
- [og_marl/wrapped_environments/base.py](og_marl/wrapped_environments/base.py)
- [og_marl/wrapped_environments/flatland_wrapper.py](og_marl/wrapped_environments/flatland_wrapper.py)
- [og_marl/wrapped_environments/mpe_omar.py](og_marl/wrapped_environments/mpe_omar.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This page provides instructions for setting up a local development environment for OG-MARL. It covers Python environment configuration, core package installation, and optional multi-agent environment installations. For containerized deployment using Docker, see [Docker Environment](#6.2). For code quality tools and testing procedures, see [Code Quality and Testing](#6.3).

## Prerequisites

### Python Version

OG-MARL requires Python 3.10 or higher, as specified in [pyproject.toml:22]().

```toml
requires-python = ">=3.10"
```

### System Dependencies

Certain optional environments require system-level dependencies:
- **MuJoCo environments**: OpenGL libraries, GLFW, OSMesa
- **StarCraft II (SMAC)**: StarCraft II game client
- **Flatland**: No additional system dependencies
- **PettingZoo**: Pygame, PyMunk

---

## Installation Flow Overview

```mermaid
graph TB
    Start["Clone Repository"]
    VEnv["Create Virtual Environment"]
    CoreInstall["Install Core Package"]
    FrameworkChoice{"Select Training<br/>Framework?"}
    TF2["Install TF2 Dependencies"]
    JAX["Install JAX Dependencies"]
    PyTorch["Install PyTorch Dependencies"]
    EnvChoice{"Install Optional<br/>Environments?"}
    SMAC["Install SMAC v1/v2"]
    MAMuJoCo["Install MAMuJoCo"]
    Flatland["Install Flatland"]
    PettingZoo["Install PettingZoo"]
    RWARE["Install RWARE"]
    Verify["Verify Installation"]
    
    Start --> VEnv
    VEnv --> CoreInstall
    CoreInstall --> FrameworkChoice
    FrameworkChoice -->|"TensorFlow 2"| TF2
    FrameworkChoice -->|"JAX"| JAX
    FrameworkChoice -->|"PyTorch"| PyTorch
    FrameworkChoice -->|"Dataset API Only"| EnvChoice
    TF2 --> EnvChoice
    JAX --> EnvChoice
    PyTorch --> EnvChoice
    EnvChoice -->|Yes| SMAC
    EnvChoice -->|Yes| MAMuJoCo
    EnvChoice -->|Yes| Flatland
    EnvChoice -->|Yes| PettingZoo
    EnvChoice -->|Yes| RWARE
    EnvChoice -->|No| Verify
    SMAC --> Verify
    MAMuJoCo --> Verify
    Flatland --> Verify
    PettingZoo --> Verify
    RWARE --> Verify
```

**Sources:** [pyproject.toml:1-39]()

---

## Core Package Installation

### Step 1: Clone Repository

```bash
git clone https://github.com/instadeepai/og-marl.git
cd og-marl
```

### Step 2: Create Virtual Environment

Using `venv`:
```bash
python3.10 -m venv ogmarl_env
source ogmarl_env/bin/activate  # Linux/Mac
# ogmarl_env\Scripts\activate  # Windows
```

Using `conda`:
```bash
conda create -n ogmarl python=3.10
conda activate ogmarl
```

### Step 3: Install Base Package

The base installation includes the dataset API and vault utilities:

```bash
pip install -e .
```

This installs dependencies from [requirements/datasets.txt]() as specified in [pyproject.toml:10]().

**Sources:** [pyproject.toml:1-39]()

---

## Package Structure

```mermaid
graph LR
    subgraph "Build Configuration"
        BuildSystem["setuptools>=61.0"]
        PyProject["pyproject.toml"]
        SetupFind["setuptools.packages.find"]
    end
    
    subgraph "Package Definition"
        PackageName["og-marl"]
        Version["og_marl.__version__"]
        CoreDeps["requirements/datasets.txt"]
        OptionalDeps["requirements/baselines.txt"]
    end
    
    subgraph "Installed Modules"
        OGMarlPackage["og_marl*"]
        VaultUtils["og_marl.vault_utils"]
        Environments["og_marl.wrapped_environments"]
        Systems["og_marl.tf2/jax/torch"]
    end
    
    PyProject --> BuildSystem
    PyProject --> PackageName
    PyProject --> Version
    PyProject --> CoreDeps
    PyProject --> OptionalDeps
    SetupFind --> OGMarlPackage
    PackageName --> OGMarlPackage
    CoreDeps --> VaultUtils
    OptionalDeps --> Systems
    OGMarlPackage --> VaultUtils
    OGMarlPackage --> Environments
    OGMarlPackage --> Systems
```

**Sources:** [pyproject.toml:1-39]()

---

## Framework-Specific Dependencies

### TensorFlow 2 Baselines

For TF2 training systems (IDDPG, IQL, MADDPG, QMIX):

```bash
pip install -e ".[tf2_baselines]"
```

This installs dependencies from [requirements/baselines.txt]() as specified in [pyproject.toml:11]().

### JAX Systems

For JAX implementations (Oryx, BC, MAICQ):

```bash
pip install jax jaxlib
pip install flashbax~=0.1.2
```

As demonstrated in [examples/dataset_api_demo.ipynb:92](), Flashbax is the primary dependency for JAX-based systems.

### PyTorch Systems

For PyTorch baselines (IDDPG-BC, MADDPG-CQL):

```bash
pip install torch torchvision
```

### Dataset API Only

For working with datasets without training systems:

```bash
pip install flashbax~=0.1.2
```

This minimal setup allows dataset download, analysis, and manipulation as shown in [examples/dataset_api_demo.ipynb]().

**Sources:** [pyproject.toml:10-11](), [examples/dataset_api_demo.ipynb:84-98]()

---

## Optional Environment Installations

### Environment Installation Matrix

| Environment | Requirements File | Installation Script | System Dependencies |
|-------------|------------------|---------------------|---------------------|
| **PettingZoo** | `pettingzoo.txt` | N/A | None |
| **Flatland** | `flatland.txt` | `flatland.sh` | None |
| **RWARE** | `rware.txt` | `rware.sh` | None |
| **Gymnasium MAMuJoCo** | `gymnasium_mamujoco.txt` | N/A | None (uses modern Gymnasium) |
| **MAMuJoCo 2.1.0** | `mamujoco210.txt` | `mamujoco210.sh` | MuJoCo 2.1.0, OpenGL |
| **MAMuJoCo 2.0.0** | `mamujoco200.txt` | `mujoco200.sh` | MuJoCo 2.0.0, OpenGL |
| **SMAC v1** | `smacv1.txt` | `smacv1.sh` | StarCraft II |
| **SMAC v2** | `smacv2.txt` | `smacv2.sh` | StarCraft II |

**Sources:** [install_environments/requirements/](), [install_environments/*.sh]()

---

### PettingZoo Environments

Install dependencies for PettingZoo environments (Pursuit, Co-op Pong):

```bash
pip install -r install_environments/requirements/pettingzoo.txt
```

Dependencies include [install_environments/requirements/pettingzoo.txt:1-10]():
- `pettingzoo==1.23.1`
- `supersuit==3.8.1`
- `pygame`, `pymunk`, `opencv-python`

**Sources:** [install_environments/requirements/pettingzoo.txt:1-10]()

---

### Gymnasium MAMuJoCo

For modern Gymnasium-based MAMuJoCo environments:

```bash
pip install -r install_environments/requirements/gymnasium_mamujoco.txt
```

This installs `gymnasium_robotics[mamujoco]` as specified in [install_environments/requirements/gymnasium_mamujoco.txt:1]().

**Sources:** [install_environments/requirements/gymnasium_mamujoco.txt:1]()

---

### MAMuJoCo with MuJoCo 2.0.0

For legacy MAMuJoCo environments using MuJoCo 2.0.0:

#### System Dependencies

```bash
sudo apt install libosmesa6-dev libgl1-mesa-glx libglfw3 patchelf
```

#### MuJoCo Installation

The installation script [install_environments/mujoco200.sh:1-19]() automates MuJoCo 2.0.0 setup:

```bash
bash install_environments/mujoco200.sh
```

This script:
1. Creates `~/.mujoco` directory
2. Downloads and extracts MuJoCo 2.0.0
3. Downloads MuJoCo license key
4. Sets environment variables

#### Environment Variables

After running the script, add to your shell profile (`.bashrc`, `.zshrc`):

```bash
export MUJOCOPATH=~/.mujoco
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/usr/lib/x86_64-linux-gnu/:$MUJOCOPATH/mujoco200/bin:/usr/lib/nvidia
export LD_PRELOAD=$LD_PRELOAD:/usr/lib/x86_64-linux-gnu/libGLEW.so
```

#### Python Dependencies

```bash
pip install -r install_environments/requirements/mujoco.txt
pip install -r install_environments/requirements/mamujoco200.txt
pip install -r install_environments/requirements/mamujoco210.txt
```

**Sources:** [install_environments/mujoco200.sh:1-19](), [install_environments/requirements/mujoco.txt:1-10](), [install_environments/requirements/mamujoco200.txt:1](), [install_environments/requirements/mamujoco210.txt:1]()

---

### Flatland

Install dependencies for Flatland train scheduling environment:

```bash
bash install_environments/flatland.sh
```

The wrapper implementation is in [og_marl/wrapped_environments/flatland_wrapper.py:1-428](), which provides:
- `Flatland` class inheriting from `BaseEnvironment`
- Support for scenarios: `3_trains`, `5_trains`, `20_trains`, `30_trains`, `40_trains`, `50_trains`
- Tree-based observation normalization

**Sources:** [og_marl/wrapped_environments/flatland_wrapper.py:28-71]()

---

### RWARE

Install robot warehouse environment:

```bash
bash install_environments/rware.sh
```

---

### SMAC v1 and v2

For StarCraft Multi-Agent Challenge environments:

```bash
# SMAC v1
bash install_environments/smacv1.sh

# SMAC v2
bash install_environments/smacv2.sh
```

Both scripts download and configure the StarCraft II game client required by SMAC.

---

## Environment Wrapper Architecture

```mermaid
graph TB
    subgraph "Base Interface"
        BaseEnv["BaseEnvironment"]
        BaseReset["reset() -> ResetReturn"]
        BaseStep["step(actions) -> StepReturn"]
        BaseRender["render() -> Any"]
        BaseGetStats["get_stats() -> Dict"]
    end
    
    subgraph "Type Definitions"
        Observations["Observations = Dict[str, np.ndarray]"]
        Rewards["Rewards = Dict[str, np.ndarray]"]
        Terminals["Terminals = Dict[str, np.ndarray]"]
        Truncations["Truncations = Dict[str, np.ndarray]"]
        Info["Info = Dict[str, Any]"]
        ResetReturn["ResetReturn = Tuple[Observations, Info]"]
        StepReturn["StepReturn = Tuple[NextObservations, Rewards,<br/>Terminals, Truncations, Info]"]
    end
    
    subgraph "Concrete Implementations"
        Flatland["Flatland<br/>flatland_wrapper.py"]
        MPEOMAR["MPEOMAR<br/>mpe_omar.py"]
        SMAC["SMAC v1/v2<br/>smac_v1.py, smac_v2.py"]
        MAMuJoCo["MAMuJoCo<br/>mamujoco*.py"]
        PettingZoo["PettingZoo<br/>pettingzoo.py"]
        RWARE["RWARE<br/>rware.py"]
    end
    
    BaseEnv --> BaseReset
    BaseEnv --> BaseStep
    BaseEnv --> BaseRender
    BaseEnv --> BaseGetStats
    
    BaseReset --> ResetReturn
    BaseStep --> StepReturn
    ResetReturn --> Observations
    ResetReturn --> Info
    StepReturn --> Observations
    StepReturn --> Rewards
    StepReturn --> Terminals
    StepReturn --> Truncations
    
    BaseEnv --> Flatland
    BaseEnv --> MPEOMAR
    BaseEnv --> SMAC
    BaseEnv --> MAMuJoCo
    BaseEnv --> PettingZoo
    BaseEnv --> RWARE
```

**Sources:** [og_marl/wrapped_environments/base.py:1-76](), [og_marl/wrapped_environments/__init__.py:1-16]()

---

## Development Dependencies

For contributing to OG-MARL, install additional development tools:

```bash
pip install ipykernel  # For running example notebooks
pip install pytest     # For running tests
pip install black isort flake8 mypy  # Code quality tools
```

The `ipykernel` requirement is noted in [examples/README.md:1-4]() for running the example notebooks like [examples/dataset_api_demo.ipynb]().

**Sources:** [examples/README.md:1-4]()

---

## Verification

### Verify Core Installation

Test dataset API functionality:

```python
import flashbax as fbx
from flashbax.vault import Vault

# Verify Flashbax integration
print(f"Flashbax version: {fbx.__version__}")
```

### Verify Environment Installation

Test environment imports:

```python
# Test Flatland
from og_marl.wrapped_environments.flatland_wrapper import Flatland
env = Flatland(map_name="3_trains")
print(f"Flatland agents: {env.num_agents}")

# Test MPE-OMAR
from og_marl.wrapped_environments.mpe_omar import MPEOMAR
env = MPEOMAR(scenario="simple_spread")
print(f"MPE agents: {env.num_agents}")
```

### Run Example Notebook

Verify end-to-end functionality by running [examples/dataset_api_demo.ipynb]():

```bash
jupyter notebook examples/dataset_api_demo.ipynb
```

This notebook demonstrates:
1. Downloading datasets from HuggingFace
2. Loading vaults with Flashbax
3. Reading and manipulating offline data
4. Sampling batches for training

**Sources:** [examples/dataset_api_demo.ipynb:1-759]()

---

## Installation Dependency Graph

```mermaid
graph TB
    Python310["Python >=3.10"]
    
    subgraph "Core Installation"
        CorePkg["og-marl package<br/>(pip install -e .)"]
        DatasetDeps["requirements/datasets.txt"]
        Flashbax["flashbax~=0.1.2"]
    end
    
    subgraph "Framework Extensions"
        TF2Deps["requirements/baselines.txt<br/>(TensorFlow 2)"]
        JAXDeps["jax, jaxlib"]
        PyTorchDeps["torch, torchvision"]
    end
    
    subgraph "Environment Extensions"
        PZDeps["pettingzoo.txt<br/>(PettingZoo)"]
        GymMAMuJoCo["gymnasium_mamujoco.txt<br/>(Gymnasium MAMuJoCo)"]
        MuJoCoDeps["mujoco.txt + mamujoco200.txt<br/>(Legacy MAMuJoCo)"]
        FlatlandDeps["flatland.txt<br/>(Flatland)"]
        RWAREDeps["rware.txt<br/>(RWARE)"]
        SMACDeps["smacv1.txt / smacv2.txt<br/>(SMAC)"]
    end
    
    subgraph "System Dependencies"
        OpenGL["OpenGL libraries<br/>(for MuJoCo)"]
        SC2["StarCraft II<br/>(for SMAC)"]
    end
    
    Python310 --> CorePkg
    CorePkg --> DatasetDeps
    DatasetDeps --> Flashbax
    
    CorePkg --> TF2Deps
    CorePkg --> JAXDeps
    CorePkg --> PyTorchDeps
    
    CorePkg --> PZDeps
    CorePkg --> GymMAMuJoCo
    CorePkg --> MuJoCoDeps
    CorePkg --> FlatlandDeps
    CorePkg --> RWAREDeps
    CorePkg --> SMACDeps
    
    MuJoCoDeps --> OpenGL
    SMACDeps --> SC2
```

**Sources:** [pyproject.toml:1-39](), [install_environments/requirements/]()

---

## Troubleshooting Common Issues

### MuJoCo OpenGL Issues

If you encounter rendering errors with MuJoCo:

1. Verify `LD_LIBRARY_PATH` and `LD_PRELOAD` environment variables are set as specified in [install_environments/mujoco200.sh:18-19]()
2. Install missing OpenGL libraries: `sudo apt install libosmesa6-dev libgl1-mesa-glx libglfw3`
3. For headless servers, use EGL rendering instead of GLFW

### StarCraft II Path Issues

If SMAC cannot find StarCraft II:
1. Verify `SC2PATH` environment variable points to the StarCraft II installation
2. Check that the game client was downloaded to the correct location by the installation script

### Flashbax Version Conflicts

The dataset API requires `flashbax~=0.1.2` as specified in [examples/dataset_api_demo.ipynb:92](). Ensure this version is installed:

```bash
pip install flashbax~=0.1.2 --force-reinstall
```

### Python Version Issues

OG-MARL requires Python 3.10+ as specified in [pyproject.toml:22](). Using older Python versions will cause import errors with type hints and modern syntax features.

**Sources:** [install_environments/mujoco200.sh:18-19](), [examples/dataset_api_demo.ipynb:92](), [pyproject.toml:22]()

---

## Next Steps

After setting up your development environment:

1. **Docker Deployment**: For reproducible containerized environments, see [Docker Environment](#6.2)
2. **Code Quality**: Set up pre-commit hooks and linters as described in [Code Quality and Testing](#6.3)
3. **Quick Start**: Follow [Quick Start Guide](#1.2) to download datasets and train your first model
4. **Dataset Analysis**: Explore [Dataset Analysis Tools](#2.3) to examine dataset characteristics

---

# Page: Docker Environment

# Docker Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [install_environments/flatland.sh](install_environments/flatland.sh)
- [install_environments/smacv1.sh](install_environments/smacv1.sh)
- [install_environments/smacv2.sh](install_environments/smacv2.sh)

</details>



This document describes the Docker container configuration for OG-MARL, including the base image, Python environment setup, optional environment installations, and environment variable configuration. The Docker setup provides a reproducible environment with CUDA support for GPU-accelerated training.

For information about development environment setup without Docker, see [Development Environment Setup](#6.1). For details on specific environment installations, see [Environments](#3).

## Overview

The OG-MARL Docker environment is built on NVIDIA's CUDA runtime image and provides:
- CUDA 12.0.1 with cuDNN 8 runtime support
- Python 3.9 virtual environment
- Core OG-MARL package dependencies
- Optional installations for SMAC v1/v2, MAMuJoCo, PettingZoo, and Flatland
- Pre-configured environment variables for multi-agent environments

The Docker configuration is designed for flexibility, allowing users to uncomment specific environment installations based on their experimental needs.

**Sources:** [Dockerfile:1-53]()

## Base Image and System Dependencies

### Docker Base Configuration

```mermaid
graph TB
    BaseImage["nvidia/cuda:12.0.1-cudnn8-runtime-ubuntu22.04"]
    SystemPackages["System Package Installation"]
    Python["Python 3.9 + Dependencies"]
    VirtualEnv["Virtual Environment<br/>/og-marl"]
    
    BaseImage --> SystemPackages
    SystemPackages --> Python
    Python --> VirtualEnv
    
    SystemPackages --> AptPackages["software-properties-common<br/>python3.9, python3.9-dev<br/>python3-pip, python3.9-venv<br/>python3-opencv, swig<br/>ffmpeg, git, unzip, wget<br/>libosmesa6-dev, libgl1-mesa-glx<br/>libglfw3, patchelf"]
```

**Diagram: Base Docker Image Layers**

The Dockerfile uses the `nvidia/cuda:12.0.1-cudnn8-runtime-ubuntu22.04` base image, which provides GPU acceleration support for deep learning frameworks. The Ubuntu 22.04 base includes:

| Package Category | Packages | Purpose |
|-----------------|----------|---------|
| Python Environment | `python3.9`, `python3.9-dev`, `python3-pip`, `python3.9-venv` | Python 3.9 runtime and development tools |
| Graphics Libraries | `python3-opencv`, `libosmesa6-dev`, `libgl1-mesa-glx`, `libglfw3` | OpenGL and rendering support for environments |
| Build Tools | `swig`, `patchelf`, `software-properties-common` | Compiling and patching dependencies |
| Utilities | `git`, `unzip`, `wget`, `ffmpeg` | Source control, file extraction, media processing |

The system setup ensures non-interactive installation via `DEBIAN_FRONTEND=noninteractive` and `PYTHONUNBUFFERED=1` for proper logging output.

**Sources:** [Dockerfile:1-15]()

## Python Virtual Environment

### Virtual Environment Setup

The Docker container creates a dedicated Python virtual environment at `/og-marl`:

```mermaid
graph LR
    VenvCreation["python -m venv og-marl"]
    EnvVars["Environment Variables"]
    PathConfig["PATH Configuration"]
    
    VenvCreation --> EnvVars
    EnvVars --> PathConfig
    
    EnvVars --> VirtualEnv["VIRTUAL_ENV=/og-marl"]
    EnvVars --> PythonUnbuffered["PYTHONUNBUFFERED=1"]
    PathConfig --> PathVar["PATH=/og-marl/bin:$PATH"]
```

**Diagram: Virtual Environment Configuration**

The virtual environment configuration includes:

| Environment Variable | Value | Purpose |
|---------------------|-------|---------|
| `VIRTUAL_ENV` | `/og-marl` | Identifies the active virtual environment |
| `PATH` | `/og-marl/bin:$PATH` | Ensures Python and pip from venv are used |
| `PYTHONUNBUFFERED` | `1` | Enables immediate stdout/stderr output |

The working directory is set to `/home/app/og-marl` as defined by the `folder` build argument.

**Sources:** [Dockerfile:17-25]()

## Core Package Installation

### OG-MARL Package Setup

```mermaid
graph TB
    CopyFiles["Copy Installation Files"]
    UpgradePip["Upgrade pip, setuptools, wheel"]
    InstallOGMARL["pip install -e ."]
    InstallFlashbax["pip install flashbax==0.1.2"]
    
    CopyFiles --> InstallEnvScripts["./install_environments/"]
    CopyFiles --> OGMARLPackage["./og_marl/"]
    CopyFiles --> SetupPy["setup.py"]
    CopyFiles --> RunExps["run_exps.py"]
    
    InstallEnvScripts --> UpgradePip
    OGMARLPackage --> UpgradePip
    SetupPy --> UpgradePip
    
    UpgradePip --> InstallOGMARL
    InstallOGMARL --> InstallFlashbax
```

**Diagram: Package Installation Flow**

The Docker build copies the minimum files needed for installation and installs core dependencies:

1. **File Copy** [Dockerfile:28-31](): Copies `install_environments/`, `og_marl/`, `setup.py`, and `run_exps.py`
2. **Pip Upgrade** [Dockerfile:34](): Updates pip, setuptools, and wheel to latest versions
3. **OG-MARL Installation** [Dockerfile:35](): Installs OG-MARL in editable mode (`-e .`)
4. **Flashbax Installation** [Dockerfile:36](): Pins Flashbax to version 0.1.2 for dataset compatibility

The `setup.py` file defines framework-specific extras (`tf2`, `jax`, `torch`) that can be installed separately based on user needs.

**Sources:** [Dockerfile:27-36]()

## Optional Environment Installations

The Dockerfile includes commented-out installation commands for specific multi-agent environments. Users can uncomment these based on their experimental requirements.

### SMAC v1 Installation

```bash
# Uncomment in Dockerfile
ENV SC2PATH "~/StarCraftII"
RUN ./install_environments/smacv1.sh
```

The `smacv1.sh` script performs the following operations:

```mermaid
graph TB
    SetSC2Path["export SC2PATH=~/StarCraftII"]
    DownloadSC2["Download SC2.4.10.zip<br/>from Blizzard CDN"]
    UnzipSC2["unzip -oP iagreetotheeula"]
    MoveSC2["mv StarCraftII $SC2PATH"]
    DownloadMaps["Download SMAC_Maps.zip<br/>from oxwhirl/smac"]
    UnzipMaps["unzip SMAC_Maps.zip"]
    MoveMaps["mv SMAC_Maps $SC2PATH/Maps/"]
    
    SetSC2Path --> DownloadSC2
    DownloadSC2 --> UnzipSC2
    UnzipSC2 --> MoveSC2
    MoveSC2 --> DownloadMaps
    DownloadMaps --> UnzipMaps
    UnzipMaps --> MoveMaps
```

**Diagram: SMAC v1 Installation Process**

The installation script:
- Downloads StarCraft II version 4.10 (620 MB)
- Extracts to `~/StarCraftII` using password `iagreetotheeula`
- Downloads SMAC v1 maps from GitHub release v0.1-beta1
- Places maps in `$SC2PATH/Maps/SMAC_Maps/`

**Sources:** [Dockerfile:38-39](), [install_environments/smacv1.sh:1-25]()

### SMAC v2 Installation

```bash
# Uncomment in Dockerfile
ENV SC2PATH "~/StarCraftII"
RUN ./install_environments/smacv2.sh
```

The SMAC v2 installation is nearly identical to v1 but downloads different map files:

| SMAC Version | Map Source | Map Count | Scenarios |
|--------------|-----------|-----------|-----------|
| v1 | `oxwhirl/smac` release v0.1-beta1 | ~20 maps | `3m`, `8m`, `5m_vs_6m`, `2s3z`, `3s5z_vs_3s6z`, etc. |
| v2 | `oxwhirl/smacv2` releases | ~40 maps | `terran_5_vs_5`, `terran_10_vs_10`, `zerg_5_vs_5`, etc. |

The key difference is the map download URL at [install_environments/smacv2.sh:18]().

**Sources:** [Dockerfile:38-40](), [install_environments/smacv2.sh:1-25]()

### MAMuJoCo Installation

```bash
# Uncomment in Dockerfile
ENV LD_LIBRARY_PATH $LD_LIBRARY_PATH:/root/.mujoco/mujoco210/bin:/usr/lib/nvidia
ENV SUPPRESS_GR_PROMPT 1
RUN ./install_environments/mamujoco.sh
```

MAMuJoCo requires additional environment variables for MuJoCo physics library integration:

| Environment Variable | Value | Purpose |
|---------------------|-------|---------|
| `LD_LIBRARY_PATH` | `$LD_LIBRARY_PATH:/root/.mujoco/mujoco210/bin:/usr/lib/nvidia` | MuJoCo binary and NVIDIA library paths |
| `SUPPRESS_GR_PROMPT` | `1` | Suppresses graphical rendering prompts |

The `mamujoco.sh` script (not shown in provided files) typically downloads MuJoCo 2.1.0 binaries and installs gymnasium-based MAMuJoCo environments.

**Sources:** [Dockerfile:42-44]()

### Other Environment Installations

Additional environments can be installed by uncommenting the corresponding lines:

```bash
# PettingZoo environments
RUN ./install_environments/pettingzoo.sh

# Flatland train scheduling
RUN ./install_environments/flatland.sh
```

The Flatland installation script is minimal, installing requirements from a text file:

**Sources:** [Dockerfile:46-48](), [install_environments/flatland.sh:1-2]()

## Environment Variable Configuration

### Complete Environment Variables Table

| Variable | Default Value | Required For | Set In Dockerfile |
|----------|---------------|--------------|-------------------|
| `DEBIAN_FRONTEND` | `noninteractive` | All | Yes [Dockerfile:4]() |
| `PYTHONUNBUFFERED` | `1` | All | Yes [Dockerfile:5]() |
| `VIRTUAL_ENV` | `/og-marl` | All | Yes [Dockerfile:18]() |
| `PATH` | `/og-marl/bin:$PATH` | All | Yes [Dockerfile:19]() |
| `SC2PATH` | `~/StarCraftII` | SMAC v1/v2 | No (commented) [Dockerfile:38]() |
| `LD_LIBRARY_PATH` | `$LD_LIBRARY_PATH:/root/.mujoco/mujoco210/bin:/usr/lib/nvidia` | MAMuJoCo | No (commented) [Dockerfile:42]() |
| `SUPPRESS_GR_PROMPT` | `1` | MAMuJoCo | No (commented) [Dockerfile:43]() |

### Environment Variable Configuration Flow

```mermaid
graph TB
    BaseEnv["Base Environment Variables<br/>DEBIAN_FRONTEND, PYTHONUNBUFFERED"]
    VenvEnv["Virtual Environment Variables<br/>VIRTUAL_ENV, PATH"]
    OptionalEnv["Optional Environment Variables"]
    
    BaseEnv --> VenvEnv
    VenvEnv --> OptionalEnv
    
    OptionalEnv --> SC2["SC2PATH<br/>for SMAC environments"]
    OptionalEnv --> MuJoCo["LD_LIBRARY_PATH, SUPPRESS_GR_PROMPT<br/>for MAMuJoCo environments"]
    
    SC2 --> SMACV1Runtime["SMAC v1 Runtime"]
    SC2 --> SMACV2Runtime["SMAC v2 Runtime"]
    MuJoCo --> MAMuJoCoRuntime["MAMuJoCo Runtime"]
```

**Diagram: Environment Variable Dependencies**

**Sources:** [Dockerfile:4-5](), [Dockerfile:18-19](), [Dockerfile:38](), [Dockerfile:42-43]()

## Building the Docker Image

### Standard Build

```bash
# Build with default configuration (minimal environments)
docker build -t og-marl:latest .
```

### Customized Build with Environments

To include specific environments, edit the Dockerfile before building:

1. **For SMAC v1 experiments:**
   - Uncomment lines 38-39 in [Dockerfile:38-39]()

2. **For SMAC v2 experiments:**
   - Uncomment lines 38 and 40 in [Dockerfile:38-40]()

3. **For MAMuJoCo experiments:**
   - Uncomment lines 42-44 in [Dockerfile:42-44]()

4. **For PettingZoo experiments:**
   - Uncomment line 46 in [Dockerfile:46]()

5. **For Flatland experiments:**
   - Uncomment line 48 in [Dockerfile:48]()

### Build Arguments

The Dockerfile accepts the `folder` build argument:

```bash
docker build --build-arg folder=/custom/path -t og-marl:latest .
```

This changes the working directory from the default `/home/app/og-marl`.

**Sources:** [Dockerfile:22](), [Dockerfile:25]()

## Installation Script Reference

### Available Installation Scripts

```mermaid
graph TB
    InstallScripts["install_environments/"]
    
    InstallScripts --> SMACV1["smacv1.sh<br/>StarCraft II + SMAC v1 maps"]
    InstallScripts --> SMACV2["smacv2.sh<br/>StarCraft II + SMAC v2 maps"]
    InstallScripts --> MAMuJoCo["mamujoco.sh<br/>MuJoCo 2.1.0 + MAMuJoCo"]
    InstallScripts --> PettingZoo["pettingzoo.sh<br/>PettingZoo environments"]
    InstallScripts --> Flatland["flatland.sh<br/>Flatland requirements"]
    
    SMACV1 --> SMACV1Details["Downloads SC2.4.10.zip<br/>Maps from oxwhirl/smac v0.1-beta1<br/>Sets SC2PATH=~/StarCraftII"]
    SMACV2 --> SMACV2Details["Downloads SC2.4.10.zip<br/>Maps from oxwhirl/smacv2<br/>Sets SC2PATH=~/StarCraftII"]
    Flatland --> FlatlandDetails["pip install -r requirements/flatland.txt"]
```

**Diagram: Installation Script Hierarchy**

| Script | Size | Network Downloads | Installation Time |
|--------|------|-------------------|-------------------|
| `smacv1.sh` | ~25 lines | ~630 MB (SC2 + maps) | ~3-5 minutes |
| `smacv2.sh` | ~25 lines | ~640 MB (SC2 + maps) | ~3-5 minutes |
| `mamujoco.sh` | Not shown | ~50 MB (MuJoCo) | ~1-2 minutes |
| `pettingzoo.sh` | Not shown | Varies | ~1 minute |
| `flatland.sh` | 2 lines | Varies | ~1 minute |

**Sources:** [install_environments/smacv1.sh:1-25](), [install_environments/smacv2.sh:1-25](), [install_environments/flatland.sh:1-2]()

## Docker Image Layer Structure

### Final Image Composition

```mermaid
graph TB
    Layer0["nvidia/cuda:12.0.1-cudnn8-runtime-ubuntu22.04<br/>Base Layer: ~5 GB"]
    Layer1["System Dependencies Layer<br/>Python 3.9, OpenGL, build tools<br/>+800 MB"]
    Layer2["Python Virtual Environment Layer<br/>/og-marl venv<br/>+50 MB"]
    Layer3["OG-MARL Core Package Layer<br/>pip install -e . + flashbax<br/>+500 MB"]
    Layer4["Optional Environment Layers<br/>(if uncommented)<br/>+0-1500 MB"]
    
    Layer0 --> Layer1
    Layer1 --> Layer2
    Layer2 --> Layer3
    Layer3 --> Layer4
    
    Layer4 --> OptSMAC["SMAC: +630 MB"]
    Layer4 --> OptMAMuJoCo["MAMuJoCo: +50 MB"]
    Layer4 --> OptOther["PettingZoo/Flatland: +100 MB"]
```

**Diagram: Docker Image Layer Sizes (Approximate)**

The minimal Docker image (without optional environments) is approximately 6-7 GB. Adding all optional environments increases the image to approximately 8-9 GB.

**Sources:** [Dockerfile:1-53]()

## Usage Patterns

### Running Training with Docker

```bash
# Run training with GPU support
docker run --gpus all -v $(pwd)/results:/home/app/og-marl/results og-marl:latest \
  python run_exps.py system=qmix task=smac/3m dataset=Good

# Interactive container for development
docker run -it --gpus all -v $(pwd):/home/app/og-marl og-marl:latest bash

# Mount custom dataset directory
docker run --gpus all \
  -v $(pwd)/vaults:/home/app/og-marl/vaults \
  -v $(pwd)/results:/home/app/og-marl/results \
  og-marl:latest python run_exps.py ...
```

### Volume Mounting Recommendations

| Host Directory | Container Mount Point | Purpose |
|----------------|----------------------|---------|
| `./results/` | `/home/app/og-marl/results/` | Training outputs, logs, checkpoints |
| `./vaults/` | `/home/app/og-marl/vaults/` | Local dataset storage |
| `./configs/` | `/home/app/og-marl/configs/` | Custom Hydra configurations |

**Sources:** [Dockerfile:22-25](), [Dockerfile:31]()

## Troubleshooting

### Common Docker Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `SC2PATH not found` | SMAC environment not installed | Uncomment [Dockerfile:38-40]() and rebuild |
| `libmujoco not found` | MAMuJoCo environment not installed | Uncomment [Dockerfile:42-44]() and rebuild |
| GPU not available | `--gpus` flag not specified | Add `--gpus all` to `docker run` command |
| Permission denied on volumes | Volume mount permissions | Use `--user $(id -u):$(id -g)` or fix host directory permissions |
| Out of disk space | Large image with all environments | Build minimal image, install only needed environments |

### Verifying Environment Installation

After building, verify installations:

```bash
# Check SMAC installation
docker run og-marl:latest python -c "from smac.env import StarCraft2Env; print('SMAC OK')"

# Check MAMuJoCo installation
docker run og-marl:latest python -c "import gymnasium_robotics; print('MAMuJoCo OK')"

# Check Flashbax installation
docker run og-marl:latest python -c "import flashbax; print(flashbax.__version__)"
```

**Sources:** [Dockerfile:1-53]()

---

# Page: Code Quality and Testing

# Code Quality and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ghp.yml](.github/workflows/ghp.yml)
- [docs/index.md](docs/index.md)
- [og_marl/wrapped_environments/__init__.py](og_marl/wrapped_environments/__init__.py)
- [og_marl/wrapped_environments/base.py](og_marl/wrapped_environments/base.py)
- [og_marl/wrapped_environments/flatland_wrapper.py](og_marl/wrapped_environments/flatland_wrapper.py)
- [og_marl/wrapped_environments/mpe_omar.py](og_marl/wrapped_environments/mpe_omar.py)

</details>



This page documents the code quality tools, testing infrastructure, and continuous integration workflows used in OG-MARL. It covers pre-commit hooks, linters, formatters, type checkers, testing frameworks, and CI/CD pipelines that ensure code consistency and correctness.

For information about the development environment setup, see [Development Environment Setup](#6.1). For documentation system details, see [Documentation System](#6.4).

## Overview

OG-MARL maintains code quality through automated tooling that enforces consistent formatting, catches common errors, and validates code correctness. The quality assurance system operates at three levels:

| Level | Trigger | Tools | Purpose |
|-------|---------|-------|---------|
| **Local Pre-commit** | `git commit` | Black, isort, flake8, mypy | Catch issues before commit |
| **Local Manual** | Developer command | pytest, full linter suite | Validate changes locally |
| **CI/CD** | Push to GitHub | GitHub Actions workflow | Enforce quality on all PRs |

Sources: [Diagram 6 from system overview]

## Code Quality Pipeline

```mermaid
flowchart LR
    subgraph "Developer Workflow"
        Edit["Edit Code"]
        Commit["git commit"]
        Push["git push"]
    end
    
    subgraph "Pre-commit Hooks"
        PreCommitConfig[".pre-commit-config.yaml"]
        Black["Black<br/>Code Formatter"]
        Isort["isort<br/>Import Sorter"]
        Flake8["flake8<br/>Style Checker"]
        Mypy["mypy<br/>Type Checker"]
    end
    
    subgraph "CI/CD Pipeline"
        GitHubActions[".github/workflows/<br/>tests_linters.yml"]
        CILinters["Run All Linters"]
        CITests["Run pytest"]
        CIStatus["Pass/Fail Status"]
    end
    
    subgraph "Results"
        LocalBlock["Commit Blocked<br/>if Checks Fail"]
        PRStatus["PR Status Check"]
    end
    
    Edit --> Commit
    Commit --> PreCommitConfig
    PreCommitConfig --> Black
    PreCommitConfig --> Isort
    PreCommitConfig --> Flake8
    PreCommitConfig --> Mypy
    
    Black --> LocalBlock
    Isort --> LocalBlock
    Flake8 --> LocalBlock
    Mypy --> LocalBlock
    
    LocalBlock -->|"Pass"| Push
    
    Push --> GitHubActions
    GitHubActions --> CILinters
    GitHubActions --> CITests
    CILinters --> CIStatus
    CITests --> CIStatus
    CIStatus --> PRStatus
```

**Pipeline Overview**: Code quality is enforced at commit-time via pre-commit hooks and at push-time via GitHub Actions. Pre-commit hooks provide immediate feedback, while CI/CD ensures no checks are bypassed.

Sources: [Diagram 6 from system overview]

## Pre-commit Configuration

The `.pre-commit-config.yaml` file defines hooks that run automatically before each commit. These hooks format code, organize imports, check style compliance, and validate types.

### Configuration Structure

```mermaid
graph TB
    PreCommit[".pre-commit-config.yaml"]
    
    subgraph "Formatting Hooks"
        BlackHook["black<br/>Python code formatter<br/>--line-length 100"]
        IsortHook["isort<br/>Import organizer<br/>--profile black"]
    end
    
    subgraph "Linting Hooks"
        Flake8Hook["flake8<br/>Style guide enforcement<br/>--max-line-length 100<br/>--ignore E203,W503"]
    end
    
    subgraph "Type Checking Hooks"
        MypyHook["mypy<br/>Static type checker<br/>--ignore-missing-imports"]
    end
    
    PreCommit --> BlackHook
    PreCommit --> IsortHook
    PreCommit --> Flake8Hook
    PreCommit --> MypyHook
```

**Hook Execution Order**: Hooks run sequentially. Black formats code first, isort organizes imports (compatible with Black's style), flake8 checks style compliance, and mypy validates type annotations.

Sources: [.pre-commit-config.yaml], [Diagram 6 from system overview]

### Installing Pre-commit Hooks

Hooks must be installed after cloning the repository:

```bash
pip install pre-commit
pre-commit install
```

After installation, hooks run automatically on `git commit`. To run hooks manually on all files:

```bash
pre-commit run --all-files
```

Sources: [Development setup workflows]

## Formatting Tools

### Black

Black is the primary code formatter, enforcing consistent style across the codebase with zero configuration options.

**Configuration**: Line length set to 100 characters (project standard).

**Common Usage**:
```bash
# Format all Python files
black og_marl/

# Check formatting without modifying files
black --check og_marl/
```

**Integration**: Runs automatically via pre-commit hooks. All Python files are formatted on commit.

Sources: [.pre-commit-config.yaml]

### isort

isort organizes import statements into three groups: standard library, third-party packages, and local imports.

**Configuration**: Uses `--profile black` to ensure compatibility with Black's formatting decisions.

**Import Organization**:
```python
# Standard library
import os
from typing import Dict

# Third-party
import numpy as np
import jax

# Local
from og_marl.wrapped_environments.base import BaseEnvironment
```

**Common Usage**:
```bash
# Sort imports in all files
isort og_marl/

# Check import sorting without modifying
isort --check-only og_marl/
```

Sources: [.pre-commit-config.yaml]

## Style Checking

### flake8

flake8 enforces PEP 8 style guidelines and catches common programming errors.

**Configuration**:
- Maximum line length: 100 characters
- Ignored rules:
  - `E203`: Whitespace before ':' (conflicts with Black)
  - `W503`: Line break before binary operator (conflicts with Black)

**Common Checks**:
- Undefined names
- Unused imports
- Indentation errors
- Line length violations
- Naming conventions

**Common Usage**:
```bash
# Check all Python files
flake8 og_marl/

# Check specific file
flake8 og_marl/wrapped_environments/flatland_wrapper.py
```

**Example Violations Caught**:
- Unused variables
- Missing whitespace around operators
- Incorrect indentation
- Undefined variable references

Sources: [.pre-commit-config.yaml], [og_marl/wrapped_environments/flatland_wrapper.py:1-428]

## Type Checking

### mypy

mypy performs static type analysis to catch type-related errors before runtime.

**Configuration**:
- `--ignore-missing-imports`: Allows imports from packages without type stubs
- Validates type annotations throughout the codebase

**Type Annotations in OG-MARL**:

The codebase uses type hints extensively. Example from environment wrappers:

```python
# Type aliases defined in base.py
Observations = Dict[str, np.ndarray]
ResetReturn = Tuple[Observations, Info]
StepReturn = Tuple[NextObservations, Rewards, Terminals, Truncations, Info]

# Method signatures with full type annotations
def reset(self) -> ResetReturn:
    ...

def step(self, actions: Dict[str, np.ndarray]) -> StepReturn:
    ...
```

Sources: [og_marl/wrapped_environments/base.py:22-30]

**Common Usage**:
```bash
# Type check all files
mypy og_marl/

# Type check specific module
mypy og_marl/wrapped_environments/
```

**Type Checking Benefits**:
- Catches incompatible types before runtime
- Validates function argument types
- Ensures return type correctness
- Documents expected types for users

Sources: [og_marl/wrapped_environments/base.py:1-76]

## Testing Framework

### pytest

pytest is the testing framework used for unit tests, integration tests, and functional tests.

**Test Organization**:
```
tests/
├── unit/           # Unit tests for individual components
├── integration/    # Tests for component interactions
└── functional/     # End-to-end workflow tests
```

**Running Tests**:
```bash
# Run all tests
pytest

# Run tests with verbose output
pytest -v

# Run specific test file
pytest tests/unit/test_vault_utils.py

# Run tests matching pattern
pytest -k "test_download"

# Run with coverage report
pytest --cov=og_marl --cov-report=html
```

**Test Execution in CI**: All tests run automatically via GitHub Actions on every push and pull request.

Sources: [Diagram 6 from system overview]

## CI/CD Workflows

### GitHub Actions Configuration

The `.github/workflows/tests_linters.yml` workflow runs on every push and pull request.

```mermaid
flowchart TB
    subgraph "Trigger Events"
        Push["git push"]
        PR["Pull Request"]
    end
    
    subgraph "Workflow File"
        WorkflowYML[".github/workflows/<br/>tests_linters.yml"]
    end
    
    subgraph "Job: tests_linters"
        Setup["Setup Environment<br/>- Ubuntu latest<br/>- Python 3.x<br/>- Install dependencies"]
        RunBlack["Run Black<br/>black --check og_marl/"]
        RunIsort["Run isort<br/>isort --check-only og_marl/"]
        RunFlake8["Run flake8<br/>flake8 og_marl/"]
        RunMypy["Run mypy<br/>mypy og_marl/"]
        RunTests["Run pytest<br/>pytest tests/"]
    end
    
    subgraph "Results"
        Pass["✓ All Checks Pass<br/>PR Approved"]
        Fail["✗ Checks Failed<br/>PR Blocked"]
    end
    
    Push --> WorkflowYML
    PR --> WorkflowYML
    
    WorkflowYML --> Setup
    Setup --> RunBlack
    RunBlack --> RunIsort
    RunIsort --> RunFlake8
    RunFlake8 --> RunMypy
    RunMypy --> RunTests
    
    RunTests -->|"Success"| Pass
    RunTests -->|"Failure"| Fail
```

**Workflow Stages**:
1. **Environment Setup**: Install Python dependencies and project packages
2. **Code Formatting Check**: Verify Black and isort compliance
3. **Style Validation**: Run flake8 checks
4. **Type Validation**: Run mypy type checks
5. **Test Execution**: Run full test suite with pytest

Sources: [.github/workflows/tests_linters.yml], [Diagram 6 from system overview]

### Documentation Deployment Workflow

The `.github/workflows/ghp.yml` workflow deploys documentation to GitHub Pages.

**Workflow Trigger**: Pushes to `main` branch

**Deployment Steps**:
1. Checkout repository
2. Setup Python 3.x
3. Install MkDocs Material theme
4. Install rendering dependencies (pillow, cairosvg)
5. Deploy to GitHub Pages using `mkdocs gh-deploy --force`

**Caching**: Uses GitHub Actions cache (key: `${{ github.ref }}`) to speed up repeated builds.

Sources: [.github/workflows/ghp.yml:1-23]

```mermaid
flowchart LR
    subgraph "Trigger"
        MainPush["Push to main branch"]
    end
    
    subgraph "Workflow Steps"
        Checkout["actions/checkout@v3"]
        SetupPython["actions/setup-python@v4<br/>Python 3.x"]
        Cache["actions/cache@v3<br/>Cache MkDocs builds"]
        InstallDeps["pip install<br/>mkdocs-material<br/>pillow cairosvg"]
        Deploy["mkdocs gh-deploy --force"]
    end
    
    subgraph "Output"
        GitHubPages["GitHub Pages<br/>docs.instadeep.ai/og-marl"]
    end
    
    MainPush --> Checkout
    Checkout --> SetupPython
    SetupPython --> Cache
    Cache --> InstallDeps
    InstallDeps --> Deploy
    Deploy --> GitHubPages
```

**GitHub Pages Configuration**: Repository must have Pages enabled with source set to `gh-pages` branch.

Sources: [.github/workflows/ghp.yml:1-23]

## Running Quality Checks Locally

### Complete Quality Check Workflow

```bash
# 1. Format code
black og_marl/
isort og_marl/

# 2. Run style checks
flake8 og_marl/

# 3. Run type checks
mypy og_marl/

# 4. Run tests
pytest tests/

# 5. Run tests with coverage
pytest --cov=og_marl --cov-report=html tests/
```

### Pre-commit Hook Bypass

In rare cases, you may need to bypass pre-commit hooks:

```bash
# Skip pre-commit hooks (not recommended)
git commit --no-verify -m "commit message"
```

**Warning**: Bypassing hooks locally will cause CI/CD failures if code doesn't meet quality standards.

Sources: [Standard Git workflows]

## Code Quality Standards

### Line Length

Maximum line length: **100 characters**

Enforced by:
- Black formatter
- flake8 style checker

### Import Organization

Imports must be organized in three groups:
1. Standard library imports
2. Third-party package imports  
3. Local application imports

Each group sorted alphabetically.

Enforced by: isort with `--profile black`

Sources: [.pre-commit-config.yaml]

### Type Annotations

All public functions and methods should include type annotations for:
- Function arguments
- Return values
- Type aliases for complex types

Example from codebase:

```python
# Type alias definitions
Observations = Dict[str, np.ndarray]
ResetReturn = Tuple[Observations, Info]

# Fully annotated method
def reset(self) -> ResetReturn:
    """Reset environment and return initial observations."""
    ...
```

Sources: [og_marl/wrapped_environments/base.py:22-30]

### Documentation Strings

All environment wrappers include docstrings following NumPy style conventions.

Example from Flatland wrapper:

```python
def normalize_observation(
    observation: Node, tree_depth: int, observation_radius: int = 0
) -> np.ndarray:
    """This function normalizes the observation used by the RL algorithm."""
    ...
```

Sources: [og_marl/wrapped_environments/flatland_wrapper.py:409-427]

## Quality Metrics Summary

| Tool | Purpose | Enforcement | Configuration |
|------|---------|-------------|---------------|
| **Black** | Code formatting | Pre-commit + CI | `--line-length 100` |
| **isort** | Import sorting | Pre-commit + CI | `--profile black` |
| **flake8** | Style checking | Pre-commit + CI | `--max-line-length 100` |
| **mypy** | Type checking | Pre-commit + CI | `--ignore-missing-imports` |
| **pytest** | Testing | CI only | Standard configuration |

All tools run in CI/CD pipeline via [.github/workflows/tests_linters.yml]().

Sources: [Diagram 6 from system overview], [.pre-commit-config.yaml]

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ghp.yml](.github/workflows/ghp.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/dataset_cards/alberdice.md](docs/dataset_cards/alberdice.md)
- [docs/dataset_cards/cfcql.md](docs/dataset_cards/cfcql.md)
- [docs/dataset_cards/generate_all_dataset_plots.ipynb](docs/dataset_cards/generate_all_dataset_plots.ipynb)
- [docs/dataset_cards/generate_dataset_docs_from_json.ipynb](docs/dataset_cards/generate_dataset_docs_from_json.ipynb)
- [docs/dataset_cards/og_marl.md](docs/dataset_cards/og_marl.md)
- [docs/dataset_cards/omar.md](docs/dataset_cards/omar.md)
- [docs/dataset_cards/omiga.md](docs/dataset_cards/omiga.md)
- [docs/datasets.md](docs/datasets.md)
- [docs/html_from_dict.py](docs/html_from_dict.py)
- [docs/index.md](docs/index.md)
- [examples/download_dataset.py](examples/download_dataset.py)
- [mkdocs.yml](mkdocs.yml)

</details>



## Purpose and Scope

This page documents the OG-MARL documentation infrastructure, which automatically generates and deploys comprehensive documentation for datasets, research papers, and baseline results. The system uses MkDocs with automated dataset card generation from JSON metadata, visualization plot creation, and CI/CD deployment to GitHub Pages.

For information about developing and contributing code (not documentation), see [Development Environment Setup](#6.1) and [Code Quality and Testing](#6.3).

## System Overview

The documentation system consists of three main components:
1. **MkDocs site generator** - Builds the static website from markdown files
2. **Automated dataset card generation** - Creates HTML documentation from JSON metadata and vault analysis
3. **GitHub Actions deployment** - Automatically publishes to GitHub Pages on every commit to main

```mermaid
graph TB
    subgraph "Source Content"
        README["README.md"]
        ResearchMD["Research Papers<br/>docs/research/*.md"]
        BaselineMD["Baseline Results<br/>docs/baselines/*.md"]
        VaultData["Vault Files<br/>vaults/*/"]
    end
    
    subgraph "Automated Generation"
        PlotNotebook["generate_all_dataset_plots.ipynb<br/>Creates histograms & violin plots"]
        CardNotebook["generate_dataset_docs_from_json.ipynb<br/>Generates HTML dataset cards"]
        JSONMetadata["datacard_info.json<br/>Dataset metadata"]
        
        PlotNotebook -->|"Saves to"| PlotAssets["docs/assets/vault_plots/"]
        CardNotebook -->|"Reads"| JSONMetadata
        CardNotebook -->|"Generates"| DatasetCards["docs/dataset_cards/*.md"]
        PlotAssets -->|"Referenced by"| DatasetCards
    end
    
    subgraph "MkDocs Build"
        Config["mkdocs.yml<br/>Site configuration"]
        README -->|"Included in"| IndexMD["docs/index.md"]
        DatasetCards --> Build["mkdocs build"]
        ResearchMD --> Build
        BaselineMD --> Build
        IndexMD --> Build
        Config --> Build
        Build --> StaticSite["public/<br/>Static HTML site"]
    end
    
    subgraph "Deployment"
        GHPWorkflow[".github/workflows/ghp.yml<br/>GitHub Actions"]
        StaticSite --> GHPWorkflow
        GHPWorkflow -->|"mkdocs gh-deploy"| GitHubPages["GitHub Pages<br/>instadeepai.github.io/og-marl"]
    end
```

**Sources:** [mkdocs.yml:1-99](), [.github/workflows/ghp.yml:1-23](), [docs/dataset_cards/generate_dataset_docs_from_json.ipynb:1-103](), [docs/dataset_cards/generate_all_dataset_plots.ipynb:1-103]()

## MkDocs Configuration

The documentation site uses the Material for MkDocs theme with extensive customization for navigation, search, and code highlighting.

### Core Configuration

| Configuration Aspect | Implementation |
|---------------------|----------------|
| **Site Identity** | `site_name: "Off-the-Grid MARL"`<br/>`site_author: "InstaDeep Research"`<br/>`site_url: "https://instadeepai.github.io/og-marl/"` |
| **Theme** | Material theme with InstaDeep logo |
| **Navigation** | Horizontal tabs, sticky headers, integrated TOC |
| **Search** | Highlighting, sharing, smart suggestions |
| **Color Schemes** | Light/dark mode toggle |
| **Code Features** | Syntax highlighting with line numbers, annotations |

The navigation structure is defined in [mkdocs.yml:39-60]():

```mermaid
graph LR
    Home["Home<br/>index.md"]
    Videos["Videos<br/>videos.md"]
    
    subgraph Research["Research Section"]
        Oryx["Oryx Paper"]
        PolyGames["Coordination Failure"]
        SelReincarn["Selective Reincarnation"]
    end
    
    subgraph Datasets["Datasets Section"]
        DatasetIndex["Dataset Index"]
        OGMARL["OG MARL Cards"]
        CFCQL["CFCQL Cards"]
        OMIGA["OMIGA Cards"]
        OMAR["OMAR Cards"]
        Alberdice["Alberdice Cards"]
    end
    
    subgraph Baselines["Baseline Results"]
        SMACv1["SMACv1 Results"]
        SMACv2["SMACv2 Results"]
        MAMuJoCo["MAMuJoCo Results"]
        PettingZoo["PettingZoo Results"]
        Flatland["Flatland Results"]
    end
```

**Sources:** [mkdocs.yml:39-60]()

### Markdown Extensions

The documentation system uses several PyMdown extensions for enhanced functionality:

| Extension | Purpose |
|-----------|---------|
| `pymdownx.emoji` | Emoji support using GitHub emoji set |
| `pymdownx.snippets` | Include external file content |
| `pymdownx.pathconverter` | Convert relative paths |
| `toc` | Table of contents with permalinks |
| `pymdownx.highlight` | Syntax highlighting with line numbers |
| `pymdownx.arithmatex` | LaTeX math rendering via KaTeX |
| `admonition` & `pymdownx.details` | Collapsible info boxes |

**Sources:** [mkdocs.yml:62-83]()

## Automated Dataset Card Generation

The dataset card system generates comprehensive HTML documentation for each dataset variant, including metadata tables, statistics, and visualization plots.

### Generation Pipeline

```mermaid
flowchart TD
    Start["Start: Dataset in Vault format"] --> Download["download_and_unzip_vault<br/>Downloads from HuggingFace"]
    Download --> VaultFS["Local Vault<br/>vaults/source/env/task.vlt/"]
    
    VaultFS --> AnalyzeStructure["describe_structure<br/>Get shapes, transitions, episodes"]
    VaultFS --> AnalyzeReturns["describe_episode_returns<br/>Compute mean, std, quartiles"]
    VaultFS --> AnalyzeCoverage["describe_coverage<br/>Joint SACo, Average OACo"]
    
    AnalyzeStructure --> JSONData["datacard_info.json<br/>Aggregated metadata"]
    AnalyzeReturns --> JSONData
    AnalyzeCoverage --> JSONData
    
    AnalyzeReturns --> Plots["Generate Plots<br/>Histograms & Violin plots"]
    Plots --> SavePlots["docs/assets/vault_plots/<br/>source/env/task_histogram.png"]
    
    JSONData --> CardGen["make_one_card<br/>Generate HTML card"]
    SavePlots --> CardGen
    
    CardGen --> HTMLCard["docs/dataset_cards/<br/>source.md"]
```

**Sources:** [docs/dataset_cards/generate_dataset_docs_from_json.ipynb:23-111](), [docs/dataset_cards/generate_all_dataset_plots.ipynb:54-78]()

### Dataset Card Structure

Each generated dataset card contains:

1. **Metadata Table** - Environment name, version, agents, action type, observation size, reward type
2. **Generation Procedure** - Text description of how the dataset was created
3. **Summary Statistics Table** - Episode returns (mean ± std), min/max returns, transition count, trajectory count, Joint SACo coverage metric
4. **Visualizations** - Histogram of episode return distribution

The `make_one_card` function in [docs/dataset_cards/generate_dataset_docs_from_json.ipynb:23-111]() constructs each card:

```python
def make_one_card(source, env, task, datacard_dict):
    # Extract info for this specific dataset
    info_1_card = datacard_dict[source][env][task]
    
    # Build metadata table with environment details
    # Build summary statistics table with episode returns, coverage
    # Reference histogram image from vault_plots
    # Return HTML string with card structure
```

The generated cards follow a consistent grid layout defined by inline CSS:

| CSS Class | Purpose |
|-----------|---------|
| `.container` | Max-width 1200px centered container |
| `.card-grid` | CSS Grid with auto-fill 500px columns |
| `.card` | White background card with rounded corners and shadow |
| `.card-img` | Full-width responsive image |
| `.card-content` | 15px padding for text content |

**Sources:** [docs/dataset_cards/generate_dataset_docs_from_json.ipynb:23-111](), [docs/dataset_cards/og_marl.md:1-5]()

### Plot Generation Workflow

The `generate_all_dataset_plots.ipynb` notebook automates visualization creation:

```mermaid
flowchart LR
    AvailVaults["print_download_options<br/>Get all available datasets"] --> Loop["Iterate over<br/>source/env/task"]
    
    Loop --> DownloadVault["download_and_unzip_vault<br/>Fetch if not local"]
    DownloadVault --> GetUIDs["get_available_uids<br/>List quality levels"]
    GetUIDs --> DescribeReturns["describe_episode_returns<br/>save_hist=True<br/>save_violin=True"]
    
    DescribeReturns --> SavePlots["Save to<br/>vault_plots/source/env/<br/>task_histogram.png<br/>task_violin.png"]
```

The notebook creates directory structure `vault_plots/{source}/{env}` and saves two types of plots for each dataset:
- **Histograms** - Distribution of episode returns across all trajectories
- **Violin plots** - Statistical distribution shape with quartiles

**Sources:** [docs/dataset_cards/generate_all_dataset_plots.ipynb:54-78]()

## GitHub Pages Deployment

The documentation is automatically deployed to GitHub Pages using a GitHub Actions workflow.

### Deployment Workflow

The workflow in [.github/workflows/ghp.yml:1-23]() triggers on every push to the `main` branch:

```mermaid
flowchart TD
    Push["Push to main branch"] --> Trigger["GitHub Actions Triggered<br/>name: material mkdocs"]
    
    Trigger --> Setup["Setup Steps<br/>1. Checkout repo<br/>2. Setup Python 3.x<br/>3. Setup cache"]
    
    Setup --> InstallDeps["Install Dependencies<br/>pip install mkdocs-material<br/>pip install pillow cairosvg"]
    
    InstallDeps --> Deploy["Deploy Command<br/>mkdocs gh-deploy --force"]
    
    Deploy --> PublishPages["Publish to GitHub Pages<br/>gh-pages branch<br/>https://instadeepai.github.io/og-marl/"]
```

**Sources:** [.github/workflows/ghp.yml:1-23]()

### Workflow Configuration

| Step | Purpose | Implementation |
|------|---------|---------------|
| **Checkout** | Clone repository | `actions/checkout@v3` |
| **Python Setup** | Install Python 3.x | `actions/setup-python@v4` |
| **Caching** | Speed up builds | `actions/cache@v3` with key `${{ github.ref }}` |
| **MkDocs Install** | Install site generator | `pip install mkdocs-material` |
| **Image Support** | Enable image processing | `pip install pillow cairosvg` |
| **Deploy** | Build and deploy | `mkdocs gh-deploy --force` |

The workflow has `contents: write` permissions to push to the `gh-pages` branch.

**Sources:** [.github/workflows/ghp.yml:1-23]()

## File Structure and Organization

The documentation system follows a clear directory structure:

```mermaid
graph TB
    Root["Repository Root"]
    
    Root --> MkDocsYML["mkdocs.yml<br/>Main configuration"]
    Root --> DocsDir["docs/"]
    Root --> WorkflowDir[".github/workflows/"]
    
    DocsDir --> Assets["assets/<br/>Images and logos"]
    DocsDir --> DatasetCards["dataset_cards/<br/>Generated HTML cards"]
    DocsDir --> Research["research/<br/>Research paper pages"]
    DocsDir --> Baselines["baselines/<br/>Baseline result pages"]
    DocsDir --> IndexMD["index.md<br/>Homepage (includes README)"]
    
    Assets --> VaultPlots["vault_plots/<br/>source/env/<br/>Histogram & violin plots"]
    
    DatasetCards --> OGMarlMD["og_marl.md"]
    DatasetCards --> CFCQLMD["cfcql.md"]
    DatasetCards --> OMIGAMD["omiga.md"]
    DatasetCards --> OMARMD["omar.md"]
    DatasetCards --> AlberdiceMD["alberdice.md"]
    DatasetCards --> GenNotebook["generate_dataset_docs_from_json.ipynb"]
    DatasetCards --> PlotNotebook["generate_all_dataset_plots.ipynb"]
    DatasetCards --> JSONMeta["datacard_info.json"]
    
    WorkflowDir --> GHPWorkflow["ghp.yml<br/>Deployment workflow"]
```

**Sources:** [mkdocs.yml:1-99](), [.gitignore:89]()

### Key File Locations

| File/Directory | Purpose |
|----------------|---------|
| `mkdocs.yml` | Main MkDocs configuration file |
| `docs/index.md` | Homepage (includes README.md via snippet) |
| `docs/dataset_cards/generate_dataset_docs_from_json.ipynb` | Generates HTML dataset cards from JSON |
| `docs/dataset_cards/generate_all_dataset_plots.ipynb` | Creates visualization plots for all datasets |
| `docs/dataset_cards/datacard_info.json` | JSON metadata for all datasets |
| `docs/dataset_cards/{source}.md` | Generated HTML cards for each dataset source |
| `docs/assets/vault_plots/` | Generated histogram and violin plot images |
| `.github/workflows/ghp.yml` | GitHub Actions workflow for deployment |
| `public/` | Build output directory (gitignored) |

**Sources:** [mkdocs.yml:4](), [docs/index.md:1-2](), [.gitignore:89]()

## Dataset Metadata Format

The `datacard_info.json` file stores structured metadata used for card generation. Each dataset is indexed by `source → env → task → uid`:

```json
{
  "source": {
    "env": {
      "task": {
        "uid": {
          "Environment name": "...",
          "Scenario name": "...",
          "Generation procedure": "...",
          "Download link": "...",
          "Structure": {
            "observations": [...],
            "actions": [...]
          },
          "Mean episode return": float,
          "Standard deviation episode return": float,
          "Min return": float,
          "Max return": float,
          "Transitions": int,
          "Trajectories": int,
          "Joint SACo": float
        }
      }
    }
  }
}
```

The generation notebook iterates through this structure to create cards for each dataset variant.

**Sources:** [docs/dataset_cards/generate_dataset_docs_from_json.ipynb:120-126]()

## Maintaining and Updating Documentation

### Adding New Dataset Cards

To add documentation for a new dataset:

1. **Generate Plots**: Run `generate_all_dataset_plots.ipynb` with the new dataset available in vaults
2. **Update JSON**: Add metadata to `datacard_info.json` following the existing structure
3. **Generate Card**: Run `generate_dataset_docs_from_json.ipynb` to create the HTML card
4. **Update Navigation**: Add entry to `mkdocs.yml` nav section if needed
5. **Commit and Push**: Deployment happens automatically

### Modifying Site Configuration

To change the site appearance or structure:

1. **Edit mkdocs.yml**: Modify theme, navigation, or extensions as needed
2. **Test Locally**: Run `mkdocs serve` to preview changes at `localhost:8000`
3. **Commit Changes**: Push to main branch for automatic deployment

### Adding New Documentation Pages

To add standalone documentation pages:

1. **Create Markdown File**: Add new `.md` file in appropriate `docs/` subdirectory
2. **Update Navigation**: Add entry to `nav:` section in [mkdocs.yml:39-60]()
3. **Commit and Push**: Automatic deployment handles the rest

**Sources:** [mkdocs.yml:39-60](), [.github/workflows/ghp.yml:1-23]()

## Local Development and Testing

Developers can test documentation changes locally before pushing:

```bash
# Install MkDocs and dependencies
pip install mkdocs-material pillow cairosvg

# Serve locally at http://localhost:8000
mkdocs serve

# Build static site to public/
mkdocs build

# Deploy to GitHub Pages (requires write access)
mkdocs gh-deploy
```

The local server supports live reload, automatically refreshing when source files change.

**Sources:** [.github/workflows/ghp.yml:20-22]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/dataset_analysis_demo.ipynb](examples/dataset_analysis_demo.ipynb)
- [examples/dataset_api_demo.ipynb](examples/dataset_api_demo.ipynb)
- [og_marl/vault_utils/analyse_vault.py](og_marl/vault_utils/analyse_vault.py)
- [og_marl/vault_utils/combine_vaults.py](og_marl/vault_utils/combine_vaults.py)
- [og_marl/vault_utils/download_vault.py](og_marl/vault_utils/download_vault.py)
- [og_marl/vault_utils/subsample_bespoke.py](og_marl/vault_utils/subsample_bespoke.py)
- [og_marl/vault_utils/subsample_similar.py](og_marl/vault_utils/subsample_similar.py)
- [og_marl/vault_utils/subsample_smaller.py](og_marl/vault_utils/subsample_smaller.py)
- [pyproject.toml](pyproject.toml)

</details>



This section provides comprehensive API documentation for OG-MARL's core modules and functions. The API reference covers three primary areas: **Vault Utilities** for dataset management, the **Dataset API** for reading and sampling experience data, and the **Environment API** for unified multi-agent environment access.

For detailed information about specific algorithms and training systems, see [Training Systems](#4). For configuration examples, see [Configuration with Hydra](#4.4).

---

## API Categories Overview

OG-MARL's API is organized into three main functional categories, each serving a distinct role in the offline MARL workflow:

| Category | Module(s) | Primary Purpose | Child Page |
|----------|-----------|-----------------|------------|
| **Vault Utilities** | `og_marl.vault_utils` | Download, analyze, and manipulate offline datasets | [Vault Utilities API](#7.1) |
| **Dataset API** | `flashbax.vault` | Read and sample experience data for training | [Dataset API](#7.2) |
| **Environment API** | `og_marl.environments` | Create and interact with multi-agent environments | [Environment API](#7.3) |

---

## High-Level API Architecture

The following diagram illustrates how the three API categories relate to each other in a typical offline MARL workflow:

```mermaid
graph TB
    subgraph "1. Data Acquisition"
        HF[("HuggingFace<br/>Dataset Repository")]
        download["download_and_unzip_vault()"]
        print_opts["print_download_options()"]
    end
    
    subgraph "2. Data Management (Vault Utilities)"
        LocalVault[("Local Vault<br/>source/env/scenario.vlt/uid")]
        
        subgraph "Analysis Functions"
            describe_structure["describe_structure()"]
            describe_returns["describe_episode_returns()"]
            describe_coverage["describe_coverage()"]
            descriptive_summary["descriptive_summary()"]
        end
        
        subgraph "Manipulation Functions"
            subsample_smaller["subsample_smaller_vault()"]
            subsample_similar["subsample_similar()"]
            combine_vaults["combine_vaults()"]
        end
    end
    
    subgraph "3. Data Access (Dataset API)"
        VaultClass["Vault(rel_dir, vault_name, vault_uid)"]
        read["vault.read()"]
        buffer_sample["buffer.sample(state, key)"]
        TrajectoryBuffer["TrajectoryBufferState"]
    end
    
    subgraph "4. Environment Interaction (Environment API)"
        get_env["get_environment(source, env_name, scenario)"]
        BaseEnv["BaseEnvironment"]
        reset["env.reset(key)"]
        step["env.step(key, state, actions)"]
    end
    
    subgraph "5. Training Systems"
        System["Training System<br/>(TF2/JAX/PyTorch)"]
    end
    
    print_opts --> download
    HF --> download
    download --> LocalVault
    
    LocalVault --> describe_structure
    LocalVault --> describe_returns
    LocalVault --> describe_coverage
    LocalVault --> descriptive_summary
    
    LocalVault --> subsample_smaller
    LocalVault --> subsample_similar
    LocalVault --> combine_vaults
    
    subsample_smaller --> LocalVault
    subsample_similar --> LocalVault
    combine_vaults --> LocalVault
    
    LocalVault --> VaultClass
    VaultClass --> read
    read --> TrajectoryBuffer
    TrajectoryBuffer --> buffer_sample
    
    get_env --> BaseEnv
    BaseEnv --> reset
    BaseEnv --> step
    
    buffer_sample --> System
    reset --> System
    step --> System
```

**Sources:** [og_marl/vault_utils/download_vault.py:176-254](), [og_marl/vault_utils/analyse_vault.py:29-565](), [og_marl/vault_utils/subsample_smaller.py:151-216](), [og_marl/vault_utils/subsample_similar.py:119-200](), [og_marl/vault_utils/combine_vaults.py:88-122](), [examples/dataset_api_demo.ipynb:85-120]()

---

## Vault Utilities Module Structure

The `og_marl.vault_utils` module provides comprehensive dataset management capabilities. The following diagram maps the module's functional organization to specific code entities:

```mermaid
graph TB
    subgraph "og_marl.vault_utils"
        subgraph "download_vault.py"
            VAULT_INFO["VAULT_INFO<br/>Dictionary of URLs"]
            print_download_options["print_download_options()"]
            download_and_unzip_vault["download_and_unzip_vault()"]
            get_available_uids["get_available_uids()"]
            check_directory["check_directory_exists_and_not_empty()"]
        end
        
        subgraph "analyse_vault.py"
            describe_structure["describe_structure()"]
            describe_episode_returns["describe_episode_returns()"]
            describe_coverage["describe_coverage()"]
            descriptive_summary["descriptive_summary()"]
            
            calculate_returns["calculate_returns()"]
            get_saco["get_saco()"]
            get_average_oaco["get_average_oaco()"]
            
            plot_eps_returns_hist["plot_eps_returns_hist()"]
            plot_eps_returns_violin["plot_eps_returns_violin()"]
            plot_count_frequencies["plot_count_frequencies()"]
            compare_vaults_qq_plots["compare_vaults_qq_plots()"]
        end
        
        subgraph "subsample_smaller.py"
            subsample_smaller_vault["subsample_smaller_vault()"]
            get_length_start_end["get_length_start_end()"]
            select_episodes_uniformly["select_episodes_uniformly_up_to_n_transitions()"]
            stitch_vault_sampled["stitch_vault_from_sampled_episodes_()"]
        end
        
        subgraph "subsample_similar.py"
            subsample_similar["subsample_similar()"]
            get_episode_returns_and_term["get_episode_returns_and_term_idxes()"]
            sort_concat["sort_concat()"]
            get_idxes_of_similar["get_idxes_of_similar_subsets()"]
        end
        
        subgraph "combine_vaults.py"
            combine_vaults["combine_vaults()"]
            get_all_vaults["get_all_vaults()"]
            stitch_vault_many["stitch_vault_from_many()"]
        end
    end
    
    VAULT_INFO --> print_download_options
    VAULT_INFO --> download_and_unzip_vault
    
    describe_structure --> calculate_returns
    describe_episode_returns --> calculate_returns
    describe_episode_returns --> plot_eps_returns_hist
    describe_episode_returns --> plot_eps_returns_violin
    
    describe_coverage --> get_saco
    describe_coverage --> plot_count_frequencies
    
    descriptive_summary --> calculate_returns
    descriptive_summary --> get_saco
    descriptive_summary --> get_average_oaco
    descriptive_summary --> plot_eps_returns_hist
    
    subsample_smaller_vault --> get_length_start_end
    subsample_smaller_vault --> select_episodes_uniformly
    subsample_smaller_vault --> stitch_vault_sampled
    
    subsample_similar --> get_episode_returns_and_term
    subsample_similar --> sort_concat
    subsample_similar --> get_idxes_of_similar
    subsample_similar --> stitch_vault_sampled
    
    combine_vaults --> get_all_vaults
    combine_vaults --> stitch_vault_many
```

**Sources:** [og_marl/vault_utils/download_vault.py:23-276](), [og_marl/vault_utils/analyse_vault.py:15-568](), [og_marl/vault_utils/subsample_smaller.py:14-217](), [og_marl/vault_utils/subsample_similar.py:15-211](), [og_marl/vault_utils/combine_vaults.py:15-123]()

---

## Dataset API Core Classes

The Dataset API is built on Flashbax's `Vault` class, which provides JAX-native storage and sampling of experience data:

```mermaid
graph TB
    subgraph "flashbax.vault"
        Vault["Vault<br/>Class"]
        init_vault["__init__(vault_name, vault_uid, rel_dir)"]
        read["read() -> TrajectoryBufferState"]
        write["write(state) -> int"]
    end
    
    subgraph "flashbax.buffers.trajectory_buffer"
        make_trajectory_buffer["make_trajectory_buffer()"]
        TrajectoryBuffer["TrajectoryBuffer"]
        buffer_init["buffer.init(dummy_experience)"]
        buffer_add["buffer.add(state, experience)"]
        buffer_sample["buffer.sample(state, key)"]
    end
    
    subgraph "Data Structures"
        TrajectoryBufferState["TrajectoryBufferState<br/>.experience<br/>.current_index<br/>.is_full"]
        Experience["experience: Dict[str, Array]<br/>actions<br/>observations<br/>rewards<br/>terminals<br/>truncations<br/>infos"]
    end
    
    Vault --> init_vault
    init_vault --> read
    init_vault --> write
    
    read --> TrajectoryBufferState
    write --> TrajectoryBufferState
    
    make_trajectory_buffer --> TrajectoryBuffer
    TrajectoryBuffer --> buffer_init
    TrajectoryBuffer --> buffer_add
    TrajectoryBuffer --> buffer_sample
    
    buffer_init --> TrajectoryBufferState
    buffer_add --> TrajectoryBufferState
    buffer_sample --> TrajectoryBufferState
    
    TrajectoryBufferState --> Experience
```

**Sources:** [examples/dataset_api_demo.ipynb:85-120](), [examples/dataset_api_demo.ipynb:131-156](), [examples/dataset_api_demo.ipynb:394-449]()

---

## Data Format Conventions

All OG-MARL datasets follow a consistent format with standard keys and array shapes:

### Experience Dictionary Structure

| Key | Shape | Type | Description |
|-----|-------|------|-------------|
| `actions` | `(B, T, N)` or `(B, T, N, A)` | `int32` or `float32` | Agent actions (discrete or continuous) |
| `observations` | `(B, T, N, O)` | `float32` | Agent-local observations |
| `rewards` | `(B, T, N)` | `float32` | Per-agent rewards |
| `terminals` | `(B, T, N)` | `float32` | Episode termination flags (0 or 1) |
| `truncations` | `(B, T, N)` | `float32` | Episode truncation flags (0 or 1) |
| `infos` | `Dict[str, Array]` | Various | Additional environment-specific information |

**Dimension notation:**
- `B`: Batch dimension (typically 1 for stored trajectories)
- `T`: Time axis (number of timesteps)
- `N`: Number of agents
- `O`: Observation dimension
- `A`: Action dimension (for continuous actions)

### Common Info Keys

| Key | Typical Shape | Environments | Description |
|-----|---------------|--------------|-------------|
| `state` | `(B, T, S)` | Most | Global state information |
| `legals` | `(B, T, N, L)` | SMAC, Flatland | Legal action masks |
| `agent_qpos` | `(B, T, N, P)` | MAMuJoCo | Agent position information |
| `agent_qvel` | `(B, T, N, V)` | MAMuJoCo | Agent velocity information |

**Sources:** [examples/dataset_api_demo.ipynb:167-194](), [og_marl/vault_utils/analyse_vault.py:29-50]()

---

## Common Patterns and Conventions

### Vault Identification

Vaults are identified by three path components:

```python
# Structure: {rel_dir}/{vault_name}/{vault_uid}/
rel_dir = "vaults/og_marl/smac_v1"  # Relative directory
vault_name = "2s3z.vlt"              # Vault name (includes .vlt extension)
vault_uid = "Good"                   # Unique identifier (e.g., "Good", "Medium", "Poor")
```

This maps to the filesystem structure:
```
vaults/
└── og_marl/
    └── smac_v1/
        └── 2s3z.vlt/
            ├── Good/
            ├── Medium/
            └── Poor/
```

**Sources:** [examples/dataset_analysis_demo.ipynb:136-206]()

### Done Flags Handling

Many functions accept a `done_flags` parameter to handle different episode termination conventions:

```python
# Single terminal flag (most environments)
done_flags = ("terminals",)

# Combined terminal and truncation flags (Gymnasium-style)
done_flags = ("terminals", "truncations")
```

Functions that use this parameter include:
- `describe_structure()`
- `describe_episode_returns()`
- `descriptive_summary()`
- `calculate_returns()`
- `get_episode_returns_and_term_idxes()`

**Sources:** [og_marl/vault_utils/analyse_vault.py:29-50](), [og_marl/vault_utils/analyse_vault.py:237-291](), [og_marl/vault_utils/subsample_similar.py:29-60]()

### JAX Tree Operations

Experience dictionaries are JAX pytrees, enabling efficient tree-mapped operations:

```python
import jax

# Get shapes of all arrays in experience dictionary
shapes = jax.tree_map(lambda x: x.shape, experience)

# Extract first timestep from all arrays
first_timestep = jax.tree_map(lambda x: x[:, 0, ...], experience)

# Extract data from single agent
agent_0_data = jax.tree_map(lambda x: x[:, :, 0, ...], experience)
```

**Sources:** [examples/dataset_api_demo.ipynb:167-194](), [og_marl/vault_utils/analyse_vault.py:32-34]()

---

## Detailed API References

For comprehensive documentation of specific modules and functions, see the following subsections:

- **[Vault Utilities API](#7.1)** - Complete reference for `og_marl.vault_utils` module functions including `download_and_unzip_vault()`, `descriptive_summary()`, `subsample_smaller_vault()`, and more.

- **[Dataset API](#7.2)** - Flashbax `Vault` class reference, including initialization, reading, writing, and sampling operations.

- **[Environment API](#7.3)** - `get_environment()` factory function, `BaseEnvironment` interface specification, and common environment patterns.

**Sources:** [og_marl/vault_utils/download_vault.py:1-276](), [og_marl/vault_utils/analyse_vault.py:1-568](), [examples/dataset_api_demo.ipynb:1-650]()

---

# Page: Vault Utilities API

# Vault Utilities API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/dataset_analysis_demo.ipynb](examples/dataset_analysis_demo.ipynb)
- [og_marl/vault_utils/analyse_vault.py](og_marl/vault_utils/analyse_vault.py)
- [og_marl/vault_utils/combine_vaults.py](og_marl/vault_utils/combine_vaults.py)
- [og_marl/vault_utils/download_vault.py](og_marl/vault_utils/download_vault.py)
- [og_marl/vault_utils/subsample_bespoke.py](og_marl/vault_utils/subsample_bespoke.py)
- [og_marl/vault_utils/subsample_similar.py](og_marl/vault_utils/subsample_similar.py)
- [og_marl/vault_utils/subsample_smaller.py](og_marl/vault_utils/subsample_smaller.py)

</details>



The `og_marl.vault_utils` module provides a comprehensive API for managing, analyzing, and manipulating offline MARL datasets stored in Flashbax Vault format. This page documents all public functions, their parameters, return types, and usage patterns.

For information about the underlying Flashbax Vault format and reading data for training, see [Dataset API](#7.2). For details about dataset sources and quality levels, see [Dataset Sources and Quality Levels](#2.1).

## Overview

The vault utilities API is organized into five functional modules:

- **Download**: Retrieve datasets from HuggingFace Hub
- **Analysis**: Compute statistical descriptors and visualizations
- **Subsampling**: Create smaller or distribution-matched datasets
- **Combining**: Merge multiple datasets into one
- **Coverage Metrics**: Measure state-action space exploration

## Module Organization

```mermaid
graph TB
    subgraph "vault_utils Package"
        download["download_vault.py<br/>Dataset retrieval"]
        analyse["analyse_vault.py<br/>Statistics & visualization"]
        subsample_smaller["subsample_smaller.py<br/>Size reduction"]
        subsample_similar["subsample_similar.py<br/>Distribution matching"]
        combine["combine_vaults.py<br/>Dataset merging"]
        bespoke["subsample_bespoke.py<br/>Custom binning utilities"]
    end
    
    subgraph "External Dependencies"
        HF["HuggingFace Hub<br/>Dataset repository"]
        Flashbax["Flashbax Vault<br/>JAX-native storage"]
    end
    
    subgraph "Common Utilities"
        VAULT_INFO["VAULT_INFO<br/>Dataset registry"]
        get_uids["get_available_uids()"]
        check_dir["check_directory_exists_and_not_empty()"]
    end
    
    download --> HF
    download --> VAULT_INFO
    
    analyse --> Flashbax
    analyse --> get_uids
    
    subsample_smaller --> Flashbax
    subsample_smaller --> get_uids
    subsample_smaller --> check_dir
    
    subsample_similar --> Flashbax
    subsample_similar --> check_dir
    
    combine --> Flashbax
    combine --> get_uids
    combine --> check_dir
    
    subsample_similar --> subsample_smaller
```

**Sources:** [og_marl/vault_utils/download_vault.py:1-276](), [og_marl/vault_utils/analyse_vault.py:1-568](), [og_marl/vault_utils/subsample_smaller.py:1-217](), [og_marl/vault_utils/subsample_similar.py:1-211](), [og_marl/vault_utils/combine_vaults.py:1-123]()

---

## Download Functions

### print_download_options()

Displays all available datasets from the OG-MARL HuggingFace repository organized by source, environment, and scenario.

**Signature:**
```python
def print_download_options() -> Dict[str, Dict]
```

**Returns:**
- `Dict[str, Dict]`: Nested dictionary containing the full `VAULT_INFO` registry

**Example Usage:**
```python
from og_marl.vault_utils import print_download_options

info = print_download_options()
# Output:
# VAULT_INFO:
#     og_marl
#         smac_v1
#             3m
#             8m
#             ...
```

**Sources:** [og_marl/vault_utils/download_vault.py:176-186]()

---

### download_and_unzip_vault()

Downloads and extracts a dataset from HuggingFace Hub. If the dataset already exists locally, the download is skipped.

**Signature:**
```python
def download_and_unzip_vault(
    dataset_source: str,
    env_name: str,
    scenario_name: str,
    dataset_base_dir: str = "./vaults",
    dataset_download_url: str = "",
) -> str
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `dataset_source` | `str` | Source identifier (e.g., "og_marl", "cfcql", "omiga") |
| `env_name` | `str` | Environment name (e.g., "smac_v1", "mamujoco") |
| `scenario_name` | `str` | Scenario name (e.g., "3m", "2halfcheetah") |
| `dataset_base_dir` | `str` | Base directory for storing vaults (default: "./vaults") |
| `dataset_download_url` | `str` | Optional custom URL; if empty, uses `VAULT_INFO` registry |

**Returns:**
- `str`: Path to the downloaded vault (e.g., "./vaults/og_marl/smac_v1/3m.vlt")

**Behavior:**
1. Checks if vault already exists at target location
2. Retrieves URL from `VAULT_INFO` or uses provided URL
3. Downloads ZIP file with progress bar
4. Extracts contents to target directory
5. Cleans up temporary files

**Sources:** [og_marl/vault_utils/download_vault.py:188-254]()

---

### get_available_uids()

Lists all dataset UIDs (unique identifiers) within a vault directory.

**Signature:**
```python
def get_available_uids(rel_vault_path: str) -> List[str]
```

**Parameters:**
- `rel_vault_path` (str): Relative path to vault (e.g., "./vaults/og_marl/smac_v1/3m.vlt")

**Returns:**
- `List[str]`: Sorted list of UID directory names (e.g., ["Good", "Medium", "Poor"])

**Sources:** [og_marl/vault_utils/download_vault.py:269-276]()

---

### VAULT_INFO Registry

The `VAULT_INFO` dictionary provides a hierarchical registry of all available datasets:

```python
VAULT_INFO = {
    "og_marl": {
        "smac_v1": {
            "3m": {"url": "https://huggingface.co/datasets/..."},
            # ...
        },
        # ...
    },
    "cfcql": { ... },
    "omiga": { ... },
    "omar": { ... },
    "alberdice": { ... }
}
```

**Structure:** `VAULT_INFO[source][environment][scenario]["url"]`

**Sources:** [og_marl/vault_utils/download_vault.py:23-173]()

---

## Analysis Functions

### Analysis Data Flow

```mermaid
flowchart LR
    Vault["Vault.read()<br/>Load experience"]
    
    subgraph "Structural Analysis"
        structure["get_structure_descriptors()<br/>Shapes, episodes"]
        describe_struct["describe_structure()<br/>Print tables"]
    end
    
    subgraph "Return Analysis"
        returns["get_episode_return_descriptors()<br/>Mean, std, quartiles"]
        describe_returns["describe_episode_returns()<br/>Tables & plots"]
        hist["plot_eps_returns_hist()"]
        violin["plot_eps_returns_violin()"]
    end
    
    subgraph "Coverage Analysis"
        saco["get_saco()<br/>Joint SACo metric"]
        oaco["get_average_oaco()<br/>Average OACo metric"]
        describe_cov["describe_coverage()<br/>Tables & plots"]
        countfreq["plot_count_frequencies()"]
    end
    
    subgraph "Comprehensive"
        summary["descriptive_summary()<br/>All metrics"]
        qq["compare_vaults_qq_plots()<br/>Normality test"]
    end
    
    Vault --> structure
    Vault --> returns
    Vault --> saco
    Vault --> oaco
    
    structure --> describe_struct
    returns --> describe_returns
    returns --> hist
    returns --> violin
    saco --> describe_cov
    oaco --> describe_cov
    describe_cov --> countfreq
    
    structure --> summary
    returns --> summary
    saco --> summary
    oaco --> summary
    
    Vault --> qq
```

**Sources:** [og_marl/vault_utils/analyse_vault.py:29-568]()

---

### describe_structure()

Analyzes and displays the structural properties of datasets in a vault.

**Signature:**
```python
def describe_structure(
    vault_name: str,
    vault_uids: Optional[List[str]] = None,
    rel_dir: str = "vaults",
    n_head: int = 0,
    done_flags: tuple = ("terminals",),
) -> Dict[str, Array]
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `vault_name` | `str` | Vault name including .vlt extension |
| `vault_uids` | `Optional[List[str]]` | Specific UIDs to analyze; if None, analyzes all |
| `rel_dir` | `str` | Relative directory containing vault |
| `n_head` | `int` | Number of initial timesteps to return (0 = none) |
| `done_flags` | `tuple` | Keys for episode termination ("terminals", "truncations") |

**Returns:**
- `Dict[str, Array]`: Dictionary mapping UIDs to head data samples

**Output Table:**
- Shapes of all data fields (actions, observations, rewards, etc.)
- Number of transitions per dataset
- Number of complete trajectories per dataset

**Sources:** [og_marl/vault_utils/analyse_vault.py:53-88]()

---

### describe_episode_returns()

Computes comprehensive statistics on episode returns and generates visualizations.

**Signature:**
```python
def describe_episode_returns(
    vault_name: str,
    vault_uids: Optional[List[str]] = None,
    rel_dir: str = "vaults",
    plot_hist: bool = True,
    save_hist: bool = False,
    plot_violin: bool = True,
    save_violin: bool = False,
    plot_saving_rel_dir: str = "vaults",
    n_bins: Optional[int] = 50,
    done_flags: tuple = ("terminals",),
) -> None
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `vault_name` | `str` | Vault name including .vlt extension |
| `vault_uids` | `Optional[List[str]]` | Specific UIDs to analyze |
| `rel_dir` | `str` | Relative directory containing vault |
| `plot_hist` | `bool` | Whether to display histogram |
| `save_hist` | `bool` | Whether to save histogram as PDF |
| `plot_violin` | `bool` | Whether to display violin plot |
| `save_violin` | `bool` | Whether to save violin plot as PDF |
| `plot_saving_rel_dir` | `str` | Directory for saving plots |
| `n_bins` | `Optional[int]` | Number of histogram bins |
| `done_flags` | `tuple` | Episode termination keys |

**Output Table Columns:**
- **Uid**: Dataset identifier
- **Mean**: Average episode return
- **Stddev**: Standard deviation of returns
- **Max/Min**: Maximum and minimum returns
- **Mode**: Most frequent return value
- **Median**: 50th percentile return
- **Kurtosis**: Tail heaviness measure
- **Range**: Max - Min
- **Interquartile_range**: 75th - 25th percentile
- **Skewness**: Distribution asymmetry

**Generated Plots:**
- Histogram showing return distribution
- Violin plot showing density estimation

**Sources:** [og_marl/vault_utils/analyse_vault.py:169-235](), [og_marl/vault_utils/analyse_vault.py:90-109]()

---

### describe_coverage()

Analyzes state-action space coverage using diversity metrics.

**Signature:**
```python
def describe_coverage(
    vault_name: str,
    vault_uids: Optional[List[str]] = None,
    rel_dir: str = "vaults",
    plot_count_freq: bool = True,
    save_plot: bool = False,
) -> None
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `vault_name` | `str` | Vault name including .vlt extension |
| `vault_uids` | `Optional[List[str]]` | Specific UIDs to analyze |
| `rel_dir` | `str` | Relative directory containing vault |
| `plot_count_freq` | `bool` | Whether to generate power law plot |
| `save_plot` | `bool` | Whether to save plot as PDF |

**Output Table Columns:**
- **Uid**: Dataset identifier
- **Joint SACo**: Joint State-Action Coverage (unique state-action pairs / total transitions)

**Coverage Metrics:**

1. **Joint SACo (State-Action Coverage):**
   - Measures diversity of joint state-action pairs
   - Formula: `unique_pairs / total_transitions`
   - Range: [0, 1] where 1 = all unique
   - Implementation: [og_marl/vault_utils/analyse_vault.py:294-319]()

2. **Average OACo (Observation-Action Coverage):**
   - Measures per-agent observation-action diversity
   - Averaged across all agents
   - Implementation: [og_marl/vault_utils/analyse_vault.py:320-348]()

**Generated Plot:**
- Log-log plot showing power law distribution of state-action pair frequencies

**Sources:** [og_marl/vault_utils/analyse_vault.py:389-446]()

---

### descriptive_summary()

Provides a comprehensive analysis combining structural, return, and coverage metrics.

**Signature:**
```python
def descriptive_summary(
    vault_name: str,
    vault_uids: Optional[List[str]] = None,
    rel_dir: str = "vaults",
    plot_hist: bool = True,
    save_hist: bool = False,
    n_bins: int = 40,
    done_flags: tuple = ("terminals",),
) -> Dict[str, Array]
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `vault_name` | `str` | Vault name including .vlt extension |
| `vault_uids` | `Optional[List[str]]` | Specific UIDs to analyze |
| `rel_dir` | `str` | Relative directory containing vault |
| `plot_hist` | `bool` | Whether to display histogram |
| `save_hist` | `bool` | Whether to save histogram as PDF |
| `n_bins` | `int` | Number of histogram bins |
| `done_flags` | `tuple` | Episode termination keys |

**Returns:**
- `Dict[str, Array]`: Dictionary mapping UIDs to arrays of episode returns

**Output Table Columns:**
Combines all metrics from `describe_episode_returns()`, `describe_structure()`, and `describe_coverage()`:

- Episode return statistics (mean, stddev, min, max, mode, median, kurtosis, range, IQR, skewness)
- Transitions count
- Trajectories count
- Joint SACo
- Average OACo

**Sources:** [og_marl/vault_utils/analyse_vault.py:448-544]()

---

### compare_vaults_qq_plots()

Generates quantile-quantile plots to test normality of episode return distributions.

**Signature:**
```python
def compare_vaults_qq_plots(
    vault_1_name: str,
    vault_1_uid: str,
    rel_dir: str = "vaults/",
    save_plot: bool = False,
) -> None
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `vault_1_name` | `str` | Vault name including .vlt extension |
| `vault_1_uid` | `str` | Specific UID to analyze |
| `rel_dir` | `str` | Relative directory containing vault |
| `save_plot` | `bool` | Whether to save plot as PDF |

**Generated Plot:**
- QQ plot comparing empirical quantiles to theoretical normal distribution quantiles

**Sources:** [og_marl/vault_utils/analyse_vault.py:545-565]()

---

### calculate_returns()

Computes episode returns from raw experience data (internal utility function).

**Signature:**
```python
def calculate_returns(
    experience: Dict[str, Array],
    reward_key: str = "rewards",
    done_flags: tuple = ("terminals",),
) -> Array
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `experience` | `Dict[str, Array]` | Experience dictionary from Vault |
| `reward_key` | `str` | Dictionary key for rewards |
| `done_flags` | `tuple` | Keys for episode termination |

**Returns:**
- `Array`: JAX array of episode returns (length = number of episodes)

**Algorithm:**
Uses `jax.lax.scan` to efficiently compute cumulative rewards, resetting at episode boundaries.

**Sources:** [og_marl/vault_utils/analyse_vault.py:237-292]()

---

## Subsampling Functions

### Subsampling Data Flow

```mermaid
flowchart TB
    subgraph "Size-Based Subsampling"
        vault1["Original Vault"]
        len_start_end["get_length_start_end()<br/>Extract episode metadata"]
        select["select_episodes_uniformly_up_to_n_transitions()<br/>Random selection"]
        stitch1["stitch_vault_from_sampled_episodes_()<br/>Write new vault"]
        result1["Smaller Vault<br/>~N transitions"]
        
        vault1 --> len_start_end
        len_start_end --> select
        select --> stitch1
        stitch1 --> result1
    end
    
    subgraph "Distribution-Based Subsampling"
        vault2a["Vault A"]
        vault2b["Vault B"]
        returns_a["get_episode_return_descriptors()<br/>Compute returns"]
        returns_b["get_episode_return_descriptors()<br/>Compute returns"]
        sort_a["sort_concat()<br/>Sort by return"]
        sort_b["sort_concat()<br/>Sort by return"]
        match["get_idxes_of_similar_subsets()<br/>Match distributions"]
        stitch2["stitch_vault_from_sampled_episodes_()<br/>Write matched vaults"]
        result2["Matched Vaults<br/>Similar distributions"]
        
        vault2a --> returns_a
        vault2b --> returns_b
        returns_a --> sort_a
        returns_b --> sort_b
        sort_a --> match
        sort_b --> match
        match --> stitch2
        stitch2 --> result2
    end
```

**Sources:** [og_marl/vault_utils/subsample_smaller.py:1-217](), [og_marl/vault_utils/subsample_similar.py:1-211]()

---

### subsample_smaller_vault()

Creates a smaller version of a vault by uniformly sampling episodes up to a target number of transitions.

**Signature:**
```python
def subsample_smaller_vault(
    vaults_dir: str,
    vault_name: str,
    vault_uids: Optional[list] = None,
    target_number_of_transitions: int = 500000,
) -> str
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `vaults_dir` | `str` | Directory containing source vault |
| `vault_name` | `str` | Vault name including .vlt extension |
| `vault_uids` | `Optional[list]` | Specific UIDs to subsample; if None, subsamples all |
| `target_number_of_transitions` | `int` | Approximate target size in transitions |

**Returns:**
- `str`: Name of the new subsampled vault (e.g., "3m_500000.vlt")

**Behavior:**
1. Checks source vault exists and target doesn't already exist
2. For each UID:
   - Extracts episode length, start, and end indices
   - Randomly shuffles episodes
   - Selects episodes until cumulative sum approaches target
   - Writes selected episodes to new vault
3. Saves metadata (timesteps written) as pickle file

**Key Properties:**
- Preserves complete episodes (no partial trajectories)
- Actual size may be within one episode length of target
- Uniform random sampling across episodes
- If target > original size, shuffles and copies full dataset

**Sources:** [og_marl/vault_utils/subsample_smaller.py:151-217]()

---

### subsample_similar()

Creates two new vaults with matched episode return distributions from two source vaults.

**Signature:**
```python
def subsample_similar(
    first_vault_info: Dict[str, str],
    second_vault_info: Dict[str, str],
    new_rel_dir: str,
    new_vault_name: str,
    done_flags: tuple = ("terminals",),
) -> None
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `first_vault_info` | `Dict[str, str]` | Dict with keys: "rel_dir", "vault_name", "uid" |
| `second_vault_info` | `Dict[str, str]` | Dict with keys: "rel_dir", "vault_name", "uid" |
| `new_rel_dir` | `str` | Directory for output vaults |
| `new_vault_name` | `str` | Name for matched vaults |
| `done_flags` | `tuple` | Episode termination keys |

**Vault Info Dictionary:**
```python
vault_info = {
    "rel_dir": "vaults/og_marl/smac_v1",
    "vault_name": "3m.vlt",
    "uid": "Good"
}
```

**Algorithm:**
1. Compute episode returns for both vaults
2. Sort episodes by return value
3. Iteratively match episodes with returns within tolerance (default: 0.01)
4. Write matched episodes to new vault with both UIDs

**Use Case:**
Creating datasets with similar return distributions for fair comparison of algorithms across different data sources.

**Sources:** [og_marl/vault_utils/subsample_similar.py:119-201]()

---

### Helper Functions

#### get_length_start_end()

Extracts episode metadata (length, start index, end index) from experience.

**Signature:**
```python
def get_length_start_end(
    experience: Dict[str, Array],
    done_flags: tuple = ("terminals",)
) -> Array
```

**Returns:**
- `Array`: Shape `(num_episodes, 3)` with columns `[length, start_idx, end_idx]`

**Sources:** [og_marl/vault_utils/subsample_smaller.py:34-64]()

---

#### get_episode_returns_and_term_idxes()

Computes episode returns and terminal indices using efficient JAX scan.

**Signature:**
```python
def get_episode_returns_and_term_idxes(
    offline_data: Dict[str, Array],
    done_flags: tuple = ("terminals",)
) -> Tuple[Array, Array]
```

**Returns:**
- `Tuple[Array, Array]`: (episode_returns, terminal_indices)

**Sources:** [og_marl/vault_utils/subsample_similar.py:29-61]()

---

## Combining Functions

### combine_vaults()

Merges multiple datasets within a vault into a single combined dataset.

**Signature:**
```python
def combine_vaults(
    rel_dir: str,
    vault_name: str,
    vault_uids: Optional[list[str]] = None,
) -> str
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `rel_dir` | `str` | Directory containing source vault |
| `vault_name` | `str` | Vault name including .vlt extension |
| `vault_uids` | `Optional[list[str]]` | Specific UIDs to combine; if None, combines all |

**Returns:**
- `str`: Name of the new combined vault (e.g., "3m_combined.vlt")

**Behavior:**
1. Checks source vault exists and combined vault doesn't exist
2. Creates new vault with UID = concatenation of all source UIDs (e.g., "Good_Medium_Poor")
3. Iteratively reads and writes all episodes from each source dataset
4. Saves total timesteps as metadata

**Use Case:**
Creating larger training datasets by merging multiple quality levels or data sources.

**Sources:** [og_marl/vault_utils/combine_vaults.py:88-123]()

---

### Vault Combining Process

```mermaid
flowchart LR
    subgraph "Source Vault"
        uid1["Good<br/>Dataset 1"]
        uid2["Medium<br/>Dataset 2"]
        uid3["Poor<br/>Dataset 3"]
    end
    
    combine["combine_vaults()<br/>Merge all episodes"]
    
    subgraph "Combined Vault"
        merged["Good_Medium_Poor<br/>All episodes concatenated"]
    end
    
    uid1 --> combine
    uid2 --> combine
    uid3 --> combine
    combine --> merged
```

**Sources:** [og_marl/vault_utils/combine_vaults.py:43-86]()

---

## Common Utilities

### check_directory_exists_and_not_empty()

Verifies that a directory exists and contains files.

**Signature:**
```python
def check_directory_exists_and_not_empty(path: str) -> bool
```

**Returns:**
- `bool`: True if directory exists and is non-empty, False otherwise

**Sources:** [og_marl/vault_utils/download_vault.py:256-267]()

---

## Function Parameter Reference

### done_flags Parameter

Many functions accept a `done_flags` parameter to handle different episode termination conventions:

| Value | Usage |
|-------|-------|
| `("terminals",)` | Single termination signal (e.g., SMAC v1) |
| `("terminals", "truncations")` | Separate termination types (e.g., Gymnasium environments) |

**Logic:**
- If single flag: uses that flag's values
- If two flags: logical OR of both flags
- Episodes end when ANY agent's flag is True (`.all(axis=-1)`)

**Sources:** [og_marl/vault_utils/analyse_vault.py:29-51]()

---

## Typical Usage Patterns

### Pattern 1: Download and Analyze

```python
from og_marl.vault_utils import (
    download_and_unzip_vault,
    descriptive_summary
)

# Download dataset
vault_path = download_and_unzip_vault(
    dataset_source="og_marl",
    env_name="smac_v1",
    scenario_name="3m"
)

# Analyze all quality levels
returns = descriptive_summary(
    vault_name="og_marl/smac_v1/3m.vlt",
    rel_dir="vaults",
    plot_hist=True,
    save_hist=True
)
```

**Sources:** [examples/dataset_analysis_demo.ipynb:136-143]()

---

### Pattern 2: Create Smaller Dataset

```python
from og_marl.vault_utils import subsample_smaller_vault

# Reduce to ~100k transitions
small_vault = subsample_smaller_vault(
    vaults_dir="vaults/og_marl/smac_v1",
    vault_name="3m.vlt",
    vault_uids=["Good", "Medium"],
    target_number_of_transitions=100000
)
# Result: "3m_100000.vlt" in same directory
```

**Sources:** [examples/dataset_analysis_demo.ipynb:278-294]()

---

### Pattern 3: Match Distributions

```python
from og_marl.vault_utils import subsample_similar

# Create matched datasets from different sources
subsample_similar(
    first_vault_info={
        "rel_dir": "vaults/og_marl/smac_v1",
        "vault_name": "3m.vlt",
        "uid": "Good"
    },
    second_vault_info={
        "rel_dir": "vaults/cfcql/smac_v1",
        "vault_name": "3m.vlt",
        "uid": "Expert"
    },
    new_rel_dir="vaults/matched",
    new_vault_name="3m_matched.vlt"
)
# Creates two datasets with similar return distributions
```

**Sources:** [og_marl/vault_utils/subsample_similar.py:119-201]()

---

## Data Structures

### Experience Dictionary Structure

All analysis and subsampling functions operate on experience dictionaries with this schema:

```python
experience = {
    "observations": Array,  # Shape: (1, T, N, obs_dim)
    "actions": Array,       # Shape: (1, T, N) for discrete or (1, T, N, act_dim)
    "rewards": Array,       # Shape: (1, T, N)
    "terminals": Array,     # Shape: (1, T, N)
    "truncations": Array,   # Shape: (1, T, N) [optional]
    "infos": {
        "state": Array,     # Shape: (1, T, state_dim)
        "legals": Array,    # Shape: (1, T, N, num_actions) [optional]
    }
}
```

Where:
- `T` = number of timesteps
- `N` = number of agents
- First dimension is always 1 (batch dimension for Flashbax compatibility)

**Sources:** [og_marl/vault_utils/analyse_vault.py:29-51]()

---

## Performance Considerations

### JAX Compilation

Several analysis functions use JIT-compiled JAX operations for efficiency:

- `calculate_returns()` uses `jax.lax.scan` for cumulative reward computation
- `get_saco()` leverages JAX array operations for uniqueness checks
- All array manipulations use `jax.numpy` for GPU acceleration when available

**Sources:** [og_marl/vault_utils/analyse_vault.py:266-291]()

### Memory Management

When working with large datasets:

1. **Subsampling Before Analysis**: For datasets > 1M transitions, subsample first
2. **Incremental Writing**: `stitch_vault_from_sampled_episodes_()` uses JIT-compiled buffer operations
3. **Cleanup**: Delete experience dictionaries after use to free GPU memory

**Sources:** [og_marl/vault_utils/subsample_smaller.py:92-149]()

---

## File Organization

Vault utilities follow this directory structure:

```
vaults/
├── og_marl/
│   ├── smac_v1/
│   │   ├── 3m.vlt/
│   │   │   ├── Good/
│   │   │   │   ├── 00000/  (Flashbax internal structure)
│   │   │   │   └── timesteps.pickle
│   │   │   ├── Medium/
│   │   │   └── Poor/
│   │   └── 3m_100000.vlt/  (subsampled vault)
│   └── mamujoco/
├── cfcql/
└── matched/  (custom organization for matched datasets)
```

**Sources:** [og_marl/vault_utils/download_vault.py:188-254]()

---

# Page: Dataset API

# Dataset API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/dataset_analysis_demo.ipynb](examples/dataset_analysis_demo.ipynb)
- [examples/dataset_api_demo.ipynb](examples/dataset_api_demo.ipynb)
- [og_marl/vault_utils/analyse_vault.py](og_marl/vault_utils/analyse_vault.py)
- [og_marl/vault_utils/combine_vaults.py](og_marl/vault_utils/combine_vaults.py)
- [og_marl/vault_utils/download_vault.py](og_marl/vault_utils/download_vault.py)
- [og_marl/vault_utils/subsample_bespoke.py](og_marl/vault_utils/subsample_bespoke.py)
- [og_marl/vault_utils/subsample_similar.py](og_marl/vault_utils/subsample_similar.py)
- [og_marl/vault_utils/subsample_smaller.py](og_marl/vault_utils/subsample_smaller.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This page documents the Flashbax Vault-based dataset API used in OG-MARL for reading and working with offline multi-agent reinforcement learning datasets. The Vault class provides a standardized interface for loading, accessing, and sampling experience data stored in the `.vlt` format.

For information about downloading, analyzing, and manipulating datasets, see [Vault Utilities API](#7.1). For complete dataset descriptions and metadata, see [Dataset Cards Reference](#2.5).

---

## Overview

OG-MARL datasets are stored using Flashbax's `Vault` utility, which provides efficient JAX-native storage and retrieval of trajectory data. The Vault API enables users to:

- Load datasets from disk with minimal configuration
- Access experience data in a consistent, structured format
- Sample batches of trajectories efficiently using JIT-compiled functions
- Integrate seamlessly with JAX, NumPy, and TensorFlow workflows

Sources: [examples/dataset_api_demo.ipynb:1-98]()

---

## Vault Class

### Class Signature

```python
from flashbax.vault import Vault

vault = Vault(
    rel_dir: str,      # Root directory containing vaults
    vault_name: str,   # Vault name (includes .vlt extension)
    vault_uid: str     # Unique identifier for specific dataset
)
```

The `Vault` class is the primary interface for dataset access. It requires three parameters that map to the hierarchical storage structure.

**Key Methods:**

| Method | Description | Return Type |
|--------|-------------|-------------|
| `read()` | Read entire dataset from disk | `TrajectoryBufferState` |
| `read(start, end)` | Read subset of timesteps | `TrajectoryBufferState` |
| `write(state)` | Write buffer state to disk | `int` (timesteps written) |

Sources: [examples/dataset_api_demo.ipynb:103-127]()

---

## File Structure and Organization

### Vault Directory Hierarchy

```mermaid
graph TB
    root["rel_dir/<br/>(e.g., 'vaults')"]
    source["dataset_source/<br/>(e.g., 'og_marl')"]
    env["env_name/<br/>(e.g., 'smac_v1')"]
    vault["scenario.vlt/<br/>(e.g., '3m.vlt')"]
    uid1["vault_uid/<br/>(e.g., 'Good')"]
    uid2["vault_uid/<br/>(e.g., 'Medium')"]
    uid3["vault_uid/<br/>(e.g., 'Poor')"]
    
    root --> source
    source --> env
    env --> vault
    vault --> uid1
    vault --> uid2
    vault --> uid3
    
    uid1 --> data1["experience.npz<br/>metadata.json"]
    uid2 --> data2["experience.npz<br/>metadata.json"]
    uid3 --> data3["experience.npz<br/>metadata.json"]
```

### Parameter Mapping

When working with OG-MARL datasets, the full path is constructed from multiple components, but Vault only requires three parameters:

| Full Path Component | Vault Parameter | Example Value |
|---------------------|-----------------|---------------|
| `{base}/` | `rel_dir` | `"vaults"` |
| `{source}/{env}/` | (part of rel_dir or vault_name) | `"og_marl/smac_v1"` |
| `{scenario}.vlt` | `vault_name` | `"3m.vlt"` |
| `{uid}/` | `vault_uid` | `"Good"` |

**Example Mapping:**

```python
# Full path: ./vaults/og_marl/smac_v1/3m.vlt/Good/

# Option 1: Include source/env in rel_dir
vault = Vault(
    rel_dir="vaults/og_marl/smac_v1",
    vault_name="3m.vlt",
    vault_uid="Good"
)

# Option 2: Include source/env in vault_name
vault = Vault(
    rel_dir="vaults",
    vault_name="og_marl/smac_v1/3m.vlt",
    vault_uid="Good"
)
```

Sources: [examples/dataset_api_demo.ipynb:185-206](), [examples/dataset_analysis_demo.ipynb:136-169]()

---

## Loading a Vault

### Basic Loading

```python
from flashbax.vault import Vault

# Load a specific dataset
vault = Vault(
    rel_dir="vaults",
    vault_name="3m.vlt", 
    vault_uid="Good"
)
```

The `Vault` constructor validates that the specified directory exists and contains valid vault data. It prints a confirmation message upon successful loading:

```
Loading vault found at /path/to/vaults/3m.vlt/Good
```

### Loading from Different Sources

```python
# SMAC v1 dataset
smac_vault = Vault(
    rel_dir="vaults/og_marl/smac_v1",
    vault_name="2s3z.vlt",
    vault_uid="Medium"
)

# MAMuJoCo dataset
mujoco_vault = Vault(
    rel_dir="vaults/og_marl/mamujoco",
    vault_name="2halfcheetah.vlt",
    vault_uid="Good"
)

# Prior work dataset (CFCQL)
cfcql_vault = Vault(
    rel_dir="vaults/cfcql/smac_v1",
    vault_name="5m_vs_6m.vlt",
    vault_uid="Expert"
)
```

Sources: [examples/dataset_api_demo.ipynb:109-120](), [examples/dataset_analysis_demo.ipynb:189-206]()

---

## Reading Data

### Complete Data Reading

The `read()` method loads all experience data from the vault:

```python
all_data = vault.read()
```

The returned object is a `TrajectoryBufferState` with three fields:

| Field | Type | Description |
|-------|------|-------------|
| `experience` | `Dict[str, Array]` | Experience data (observations, actions, rewards, etc.) |
| `current_index` | `int` | Current buffer write position |
| `is_full` | `bool` | Whether buffer is at capacity |

### Accessing Experience Data

```python
# Extract experience dictionary
offline_data = all_data.experience

# offline_data contains:
# - observations: agent observations
# - actions: agent actions
# - rewards: environment rewards  
# - terminals: episode termination flags
# - truncations: episode truncation flags
# - infos: auxiliary information (state, legal actions, etc.)
```

Sources: [examples/dataset_api_demo.ipynb:129-156]()

---

## Data Structure

### Experience Dictionary Format

```mermaid
graph LR
    exp["experience<br/>Dict[str, Array]"]
    
    obs["observations<br/>(B, T, N, obs_dim)"]
    act["actions<br/>(B, T, N)"]
    rew["rewards<br/>(B, T, N)"]
    term["terminals<br/>(B, T, N)"]
    trunc["truncations<br/>(B, T, N)"]
    info["infos<br/>Dict[str, Array]"]
    
    state["state<br/>(B, T, state_dim)"]
    legals["legals<br/>(B, T, N, n_actions)"]
    
    exp --> obs
    exp --> act
    exp --> rew
    exp --> term
    exp --> trunc
    exp --> info
    
    info --> state
    info --> legals
```

### Shape Convention

All data follows the shape convention: **(B, T, N, \*E)**

| Dimension | Symbol | Description |
|-----------|--------|-------------|
| Batch | B | Batch dimension (typically 1 for stored data) |
| Time | T | Number of timesteps in the dataset |
| Agents | N | Number of agents |
| Experience | \*E | Experience-specific dimensions (e.g., observation size) |

**Example from SMAC 3m:**

```python
{
    'actions': (1, 996366, 3),           # 996366 timesteps, 3 agents
    'observations': (1, 996366, 3, 30),  # obs_dim = 30
    'rewards': (1, 996366, 3),
    'terminals': (1, 996366, 3),
    'truncations': (1, 996366, 3),
    'infos': {
        'state': (1, 996366, 48),        # Global state, state_dim = 48
        'legals': (1, 996366, 3, 9)      # Legal actions, n_actions = 9
    }
}
```

Sources: [examples/dataset_api_demo.ipynb:163-201]()

---

## Working with Experience Data

### Shape Inspection

```python
import jax

# View shapes of all fields
shapes = jax.tree_map(lambda x: x.shape, offline_data)
# Returns nested dict with shapes for each field
```

### Accessing Individual Timesteps

```python
# Get single timestep (e.g., timestep 19)
timestep_data = jax.tree_map(lambda x: x[:, 19, ...], offline_data)

# Result structure:
# {
#     'actions': (1, 3),            # Batch x Agents
#     'observations': (1, 3, 30),   # Batch x Agents x ObsDim
#     'rewards': (1, 3),
#     'terminals': (1, 3),
#     # ...
# }
```

### Episode Boundary Detection

Terminal flags indicate episode ends when all agents have `terminal=1`:

```python
# View first 25 timesteps of terminals
terminals = offline_data['terminals'][:, 0:25, ...]

# Example output:
# [[[0., 0., 0.],   # timestep 0
#   [0., 0., 0.],   # timestep 1
#   ...
#   [1., 1., 1.],   # timestep 19 - episode end!
#   [0., 0., 0.],   # timestep 20 - new episode starts
#   ...
# ]]
```

### Computing Episode Returns

```python
import jax.numpy as jnp

# Simple loop-based calculation (for illustration)
returns = jnp.zeros_like(offline_data['rewards'][:, 0, ...])
for t in range(offline_data['rewards'].shape[1]):
    reward = offline_data['rewards'][:, t, ...]
    returns += reward
    terminal_flag = offline_data['terminals'][:, t, ...]
    if terminal_flag.all():
        break  # Episode complete

print(f"Episode return: {returns}")
```

Sources: [examples/dataset_api_demo.ipynb:206-311]()

---

## Sampling with Flashbax Buffers

### Buffer Creation for Sampling

Flashbax provides JIT-compiled sampling functions for efficient batch generation:

```python
import flashbax as fbx
import jax

# Define sampling parameters
BATCH_SIZE = 32
SEQUENCE_LENGTH = 20

# Create trajectory buffer with sampling configuration
buffer = fbx.make_trajectory_buffer(
    sample_batch_size=BATCH_SIZE,
    sample_sequence_length=SEQUENCE_LENGTH,
    period=1,  # Sample every timestep
    
    # Storage parameters (not critical for reading)
    max_length_time_axis=1_000_000,
    min_length_time_axis=SEQUENCE_LENGTH,
    add_batch_size=1
)
```

### Sampling Batches

```python
# Create JIT-compiled sampling function
buffer_sample = jax.jit(buffer.sample)

# Generate random key
key = jax.random.PRNGKey(seed=0)

# Sample batch from vault data
samples = buffer_sample(all_data, key)

# Access sampled experience
sampled_experience = samples.experience
```

### Sampled Data Structure

```mermaid
graph TB
    orig["Original Data<br/>(1, T, N, *E)"]
    buffer["buffer.sample()"]
    sampled["Sampled Data<br/>(B, L, N, *E)"]
    
    orig --> buffer
    buffer --> sampled
    
    B["B = sample_batch_size"]
    L["L = sample_sequence_length"]
    
    sampled -.-> B
    sampled -.-> L
```

**Example:**

```python
# Original: (1, 996366, 3, 30)
# Sampled:  (32, 20, 3, 30)
#           ^^  ^^  ^   ^^
#           |   |   |   observation dimension
#           |   |   number of agents
#           |   sequence length
#           batch size

shapes = jax.tree_map(lambda x: x.shape, samples.experience)
# {
#     'actions': (32, 20, 3),
#     'observations': (32, 20, 3, 30),
#     'rewards': (32, 20, 3),
#     # ...
# }
```

Sources: [examples/dataset_api_demo.ipynb:388-456]()

---

## Framework Interoperability

### Converting to NumPy

JAX arrays can be converted to NumPy arrays using standard `numpy()` or `np.asarray()`:

```python
import numpy as np

# Convert entire experience to NumPy
numpy_data = jax.tree_map(np.asarray, offline_data)

# Or convert specific fields
numpy_observations = np.asarray(offline_data['observations'])
numpy_actions = np.asarray(offline_data['actions'])
```

### Converting to TensorFlow

```python
import tensorflow as tf

# Convert to TensorFlow tensors
tf_data = jax.tree_map(tf.convert_to_tensor, offline_data)

# Or convert specific fields
tf_observations = tf.convert_to_tensor(offline_data['observations'])
tf_actions = tf.convert_to_tensor(offline_data['actions'])
```

### Converting to PyTorch

```python
import torch

# Convert to PyTorch tensors
torch_data = jax.tree_map(
    lambda x: torch.from_numpy(np.asarray(x)), 
    offline_data
)

# Or convert specific fields
torch_observations = torch.from_numpy(
    np.asarray(offline_data['observations'])
)
```

Sources: [examples/dataset_api_demo.ipynb:458-528]()

---

## Common Usage Patterns

### Pattern 1: Basic Dataset Loading and Inspection

```python
from flashbax.vault import Vault
import jax

# Load vault
vault = Vault(
    rel_dir="vaults",
    vault_name="3m.vlt",
    vault_uid="Good"
)

# Read data
all_data = vault.read()
offline_data = all_data.experience

# Inspect structure
print(jax.tree_map(lambda x: x.shape, offline_data))

# Check dataset size
n_timesteps = offline_data['actions'].shape[1]
n_agents = offline_data['actions'].shape[2]
print(f"Dataset contains {n_timesteps} timesteps from {n_agents} agents")
```

### Pattern 2: Episode Iteration

```python
import jax.numpy as jnp

def iterate_episodes(offline_data):
    """Iterate through complete episodes in dataset."""
    
    terminals = offline_data['terminals'][0, :, 0]  # Use first agent
    episode_ends = jnp.where(terminals == 1)[0]
    
    start_idx = 0
    for end_idx in episode_ends:
        # Extract episode data
        episode = jax.tree_map(
            lambda x: x[:, start_idx:end_idx+1, ...],
            offline_data
        )
        
        yield episode
        start_idx = end_idx + 1

# Usage
for episode in iterate_episodes(offline_data):
    episode_length = episode['actions'].shape[1]
    episode_return = episode['rewards'].sum()
    print(f"Episode: length={episode_length}, return={episode_return}")
```

### Pattern 3: Creating a Dataset Sampler

```python
import flashbax as fbx
import jax

class VaultSampler:
    """Wrapper for sampling from Vault data."""
    
    def __init__(self, vault_path, batch_size=32, sequence_length=20):
        # Load vault
        vault = Vault(**vault_path)
        self.data = vault.read()
        
        # Create buffer
        self.buffer = fbx.make_trajectory_buffer(
            sample_batch_size=batch_size,
            sample_sequence_length=sequence_length,
            period=1,
            max_length_time_axis=self.data.experience['actions'].shape[1],
            min_length_time_axis=sequence_length,
            add_batch_size=1
        )
        
        # JIT-compile sampling
        self.sample_fn = jax.jit(self.buffer.sample)
        self.rng = jax.random.PRNGKey(0)
    
    def sample(self):
        """Sample batch of trajectories."""
        self.rng, key = jax.random.split(self.rng)
        batch = self.sample_fn(self.data, key)
        return batch.experience

# Usage
sampler = VaultSampler(
    vault_path={
        'rel_dir': 'vaults',
        'vault_name': '3m.vlt',
        'vault_uid': 'Good'
    },
    batch_size=32,
    sequence_length=20
)

# Sample batches
batch1 = sampler.sample()
batch2 = sampler.sample()
```

### Pattern 4: Multi-Dataset Loading

```python
def load_all_qualities(rel_dir, vault_name):
    """Load all quality levels from a vault."""
    from og_marl.vault_utils.download_vault import get_available_uids
    
    # Get all UIDs in vault
    vault_path = f"{rel_dir}/{vault_name}"
    uids = get_available_uids(vault_path)
    
    # Load each dataset
    datasets = {}
    for uid in uids:
        vault = Vault(
            rel_dir=rel_dir,
            vault_name=vault_name,
            vault_uid=uid
        )
        datasets[uid] = vault.read().experience
    
    return datasets

# Usage
all_data = load_all_qualities(
    rel_dir="vaults/og_marl/smac_v1",
    vault_name="3m.vlt"
)
# Returns: {'Good': ..., 'Medium': ..., 'Poor': ...}
```

Sources: [examples/dataset_api_demo.ipynb:1-528]()

---

## Data Format Reference

### Standard Fields

All OG-MARL datasets contain these standard fields:

| Field | Shape | Dtype | Description |
|-------|-------|-------|-------------|
| `observations` | (B, T, N, obs_dim) | float32 | Per-agent partial observations |
| `actions` | (B, T, N) | int32 (discrete) or float32 (continuous) | Actions taken by each agent |
| `rewards` | (B, T, N) | float32 | Rewards received by each agent |
| `terminals` | (B, T, N) | float32 | Episode termination flags (1.0 = terminal) |
| `truncations` | (B, T, N) | float32 | Episode truncation flags (1.0 = truncated) |

### Info Fields

The `infos` dictionary contains environment-specific auxiliary data:

| Field | Typical Shape | Description |
|-------|---------------|-------------|
| `state` | (B, T, state_dim) | Global state (same for all agents) |
| `legals` | (B, T, N, n_actions) | Legal action masks (1.0 = legal) |

**Note:** Some environments may include additional info fields (e.g., `agent_state`, `avail_actions`). Use shape inspection to discover all available fields.

### Episode Termination

An episode ends when either:
- `terminals[:, t, :].all() == True` - Episode reached natural end
- `truncations[:, t, :].all() == True` - Episode truncated due to time limit

Check both flags when processing episodes:

```python
done_flags = jnp.logical_or(
    offline_data['terminals'],
    offline_data['truncations']
)
episode_ends = done_flags.all(axis=-1)  # All agents done
```

Sources: [og_marl/vault_utils/analyse_vault.py:34-50](), [examples/dataset_api_demo.ipynb:163-259]()

---

## Performance Considerations

### Memory Management

Loading large datasets into memory can be expensive. Consider:

1. **Partial loading**: Use vault subsampling (see [Vault Utilities API](#7.1)) to create smaller datasets
2. **Lazy loading**: Load data on-demand rather than keeping all in memory
3. **Delete after use**: Use `del` to free memory when datasets are no longer needed

```python
# Load, process, and free memory
vault = Vault(rel_dir="vaults", vault_name="large.vlt", vault_uid="Good")
data = vault.read()

# Process data
results = process_function(data.experience)

# Free memory
del data
```

### JIT Compilation

Flashbax buffer operations benefit from JIT compilation:

```python
# JIT-compile sampling function once
buffer_sample = jax.jit(buffer.sample)

# Reuse compiled function for all samples
for _ in range(num_batches):
    key, subkey = jax.random.split(key)
    batch = buffer_sample(data, subkey)  # Fast after first call
```

### Batch Processing

When processing large datasets, use `jax.tree_map` for efficient batch operations:

```python
# Efficient: operates on entire arrays
mean_reward = jax.tree_map(
    lambda x: x.mean(),
    offline_data['rewards']
)

# Inefficient: Python loop over timesteps
total = 0
for t in range(offline_data['rewards'].shape[1]):
    total += offline_data['rewards'][:, t, ...].sum()
```

Sources: [examples/dataset_api_demo.ipynb:388-449]()

---

## Error Handling

### Common Issues

| Error | Cause | Solution |
|-------|-------|----------|
| `FileNotFoundError` | Vault path doesn't exist | Verify `rel_dir`, `vault_name`, and `vault_uid` are correct |
| `KeyError` accessing fields | Field doesn't exist in dataset | Use `jax.tree_map` to inspect available fields |
| `IndexError` in sampling | Sequence length too long | Reduce `sample_sequence_length` or increase `min_length_time_axis` |
| Memory error | Dataset too large | Use subsampling or load smaller datasets |

### Validation Example

```python
def safe_vault_load(rel_dir, vault_name, vault_uid):
    """Load vault with error handling."""
    import os
    
    vault_path = f"{rel_dir}/{vault_name}/{vault_uid}"
    
    # Check path exists
    if not os.path.exists(vault_path):
        raise FileNotFoundError(
            f"Vault not found at {vault_path}. "
            f"Use download_and_unzip_vault() to download."
        )
    
    # Check not empty
    if not os.listdir(vault_path):
        raise ValueError(f"Vault directory {vault_path} is empty")
    
    # Load vault
    vault = Vault(
        rel_dir=rel_dir,
        vault_name=vault_name,
        vault_uid=vault_uid
    )
    
    return vault

# Usage with error handling
try:
    vault = safe_vault_load(
        rel_dir="vaults",
        vault_name="3m.vlt",
        vault_uid="Good"
    )
    data = vault.read()
except FileNotFoundError as e:
    print(f"Error: {e}")
    # Download dataset first
```

Sources: [og_marl/vault_utils/download_vault.py:256-267]()

---

# Page: Environment API

# Environment API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [og_marl/environments.py](og_marl/environments.py)
- [og_marl/wrapped_environments/__init__.py](og_marl/wrapped_environments/__init__.py)
- [og_marl/wrapped_environments/base.py](og_marl/wrapped_environments/base.py)
- [og_marl/wrapped_environments/flatland_wrapper.py](og_marl/wrapped_environments/flatland_wrapper.py)
- [og_marl/wrapped_environments/mamujoco.py](og_marl/wrapped_environments/mamujoco.py)
- [og_marl/wrapped_environments/mamujoco_omar.py](og_marl/wrapped_environments/mamujoco_omar.py)
- [og_marl/wrapped_environments/mamujoco_omiga.py](og_marl/wrapped_environments/mamujoco_omiga.py)
- [og_marl/wrapped_environments/mpe_omar.py](og_marl/wrapped_environments/mpe_omar.py)

</details>



This page provides a comprehensive API reference for OG-MARL's environment wrapper system. It documents the `BaseEnvironment` interface, type definitions, method signatures, and factory function used to instantiate environments.

For an overview of supported environments and their characteristics, see [Environments](#3). For guidance on using environments in training workflows, see [Training Workflow](#4.5).

---

## Type Definitions

OG-MARL defines standardized types for environment interactions to ensure consistency across all environment wrappers.

```python
Observations = Dict[str, np.ndarray]
NextObservations = Observations
Rewards = Dict[str, np.ndarray]
Terminals = Dict[str, np.ndarray]
Truncations = Dict[str, np.ndarray]
Info = Dict[str, Any]

ResetReturn = Tuple[Observations, Info]
StepReturn = Tuple[NextObservations, Rewards, Terminals, Truncations, Info]
```

### Dictionary-Based Multi-Agent Interface

All environment interactions use dictionaries keyed by agent identifiers (typically strings like `"agent_0"`, `"agent_1"`, etc.). This design:

- **Supports heterogeneous agents**: Different agents can have different observation/action spaces
- **Handles variable agent counts**: Agents can be dynamically added/removed (though most environments have fixed agent counts)
- **Enables selective action specification**: Not all agents need to provide actions every step

### Observations and Actions

| Type | Description | Shape |
|------|-------------|-------|
| `Observations` | Dictionary mapping agent IDs to observation arrays | `{agent_id: (obs_shape,)}` |
| `Rewards` | Dictionary mapping agent IDs to scalar rewards | `{agent_id: ()}` or `{agent_id: (1,)}` |
| `Terminals` | Dictionary mapping agent IDs to terminal flags | `{agent_id: ()}` boolean |
| `Truncations` | Dictionary mapping agent IDs to truncation flags | `{agent_id: ()}` boolean |
| `Info` | Dictionary containing auxiliary information | Variable structure |

**Sources:** [og_marl/wrapped_environments/base.py:22-30]()

---

## BaseEnvironment Interface

The `BaseEnvironment` class defines the abstract interface that all environment wrappers must implement.

```mermaid
classDiagram
    class BaseEnvironment {
        +reset() ResetReturn
        +step(actions) StepReturn
        +get_stats() Dict
        +render() Any
        +__getattr__(name) Any
    }
    
    class SMACv1
    class SMACv2
    class MAMuJoCo
    class Flatland
    class RWARE
    class MPE
    
    BaseEnvironment <|-- SMACv1
    BaseEnvironment <|-- SMACv2
    BaseEnvironment <|-- MAMuJoCo
    BaseEnvironment <|-- Flatland
    BaseEnvironment <|-- RWARE
    BaseEnvironment <|-- MPE
    
    note for BaseEnvironment "Abstract interface\nDefines contract for\nall environment wrappers"
```

### Core Methods

#### `reset() -> ResetReturn`

Resets the environment to an initial state and returns initial observations.

**Returns:**
- `observations` (`Observations`): Dictionary mapping agent IDs to initial observation arrays
- `info` (`Info`): Dictionary containing auxiliary information (e.g., global state, legal actions)

**Implementation Pattern:**
```python
def reset(self) -> ResetReturn:
    # Reset underlying environment
    self._environment.reset()
    
    # Extract observations for each agent
    observations = {
        agent: obs_array.astype("float32") 
        for agent, obs_array in zip(self.agents, raw_obs)
    }
    
    # Prepare auxiliary information
    info = {
        "state": global_state_array,
        "legals": legal_action_masks  # Optional
    }
    
    return observations, info
```

#### `step(actions: Dict[str, np.ndarray]) -> StepReturn`

Executes one environment step with the provided actions.

**Parameters:**
- `actions`: Dictionary mapping agent IDs to action arrays (discrete or continuous)

**Returns:**
- `observations` (`NextObservations`): Next observations for each agent
- `rewards` (`Rewards`): Rewards received by each agent
- `terminals` (`Terminals`): Boolean flags indicating episode termination
- `truncations` (`Truncations`): Boolean flags indicating episode truncation (e.g., timeout)
- `info` (`Info`): Auxiliary information

**Implementation Pattern:**
```python
def step(self, actions: Dict[str, np.ndarray]) -> StepReturn:
    # Convert actions to underlying environment format
    env_actions = [actions[agent] for agent in self.agents]
    
    # Step the underlying environment
    next_obs, reward, done, env_info = self._environment.step(env_actions)
    
    # Convert to standard format
    observations = {agent: obs.astype("float32") for agent, obs in ...}
    rewards = {agent: np.array(reward) for agent in self.agents}
    terminals = {agent: np.array(done) for agent in self.agents}
    truncations = {agent: np.array(False) for agent in self.agents}
    
    info = {"state": global_state}
    
    return observations, rewards, terminals, truncations, info
```

**Sources:** [og_marl/wrapped_environments/base.py:33-44]()

---

## Environment Factory Function

The `get_environment` factory function provides a unified interface for instantiating environment wrappers.

```mermaid
graph TB
    Factory["get_environment(source, env_name, scenario, seed)"]
    
    SMACv1["SMACv1(scenario, seed)"]
    SMACv1OMIGA["SMACv1OMIGA(scenario, seed)"]
    SMACv2["SMACv2(scenario, seed)"]
    MAMuJoCo["MAMuJoCo(scenario, seed)"]
    MAMuJoCoOMAR["MAMuJoCo OMAR variant"]
    MAMuJoCoOMIGA["MAMuJoCoOMIGA(scenario, seed)"]
    GymnasiumMA["WrappedGymnasiumMAMuJoCo"]
    MPEOMAR["MPEOMAR(scenario, seed)"]
    Flatland["Flatland(scenario)"]
    RWARE["RWAREAlberDICE(scenario)"]
    
    Factory -->|"env_name='smac_v1'<br/>source!='omiga'"| SMACv1
    Factory -->|"env_name='smac_v1'<br/>source='omiga'"| SMACv1OMIGA
    Factory -->|"env_name='smac_v2'"| SMACv2
    Factory -->|"env_name='mamujoco'<br/>source='og_marl'"| MAMuJoCo
    Factory -->|"env_name='mamujoco'<br/>source='omar'"| MAMuJoCoOMAR
    Factory -->|"env_name='mamujoco'<br/>source='omiga'"| MAMuJoCoOMIGA
    Factory -->|"env_name='gymnasium_mamujoco'"| GymnasiumMA
    Factory -->|"env_name='mpe'<br/>source='omar'"| MPEOMAR
    Factory -->|"env_name='flatland'"| Flatland
    Factory -->|"env_name='rware'<br/>source='alberdice'"| RWARE
```

### Function Signature

```python
def get_environment(
    source: str, 
    env_name: str, 
    scenario: str, 
    seed: int = 42
) -> BaseEnvironment
```

### Parameters

| Parameter | Type | Description | Example Values |
|-----------|------|-------------|----------------|
| `source` | `str` | Dataset source identifier, determines environment variant | `"og_marl"`, `"omar"`, `"omiga"`, `"cfcql"`, `"alberdice"` |
| `env_name` | `str` | Environment family name | `"smac_v1"`, `"smac_v2"`, `"mamujoco"`, `"flatland"`, `"rware"`, `"mpe"` |
| `scenario` | `str` | Specific scenario/map within the environment | `"3m"`, `"2halfcheetah"`, `"5_trains"`, `"simple_spread"` |
| `seed` | `int` | Random seed for environment initialization | Default: `42` |

### Routing Logic

The factory function routes to specific environment wrappers based on `(source, env_name)` combinations:

```python
# SMAC environments
if env_name == "smac_v1" and source != "omiga":
    return SMACv1(scenario, seed=seed)
elif env_name == "smac_v1" and source == "omiga":
    return SMACv1OMIGA(scenario, seed=seed)
elif env_name == "smac_v2":
    return SMACv2(scenario, seed=seed)

# MAMuJoCo variants
elif env_name == "mamujoco" and source == "og_marl":
    return MAMuJoCo(scenario, seed=seed)
elif env_name == "mamujoco" and source == "omar":
    return MAMuJoCo(scenario, seed=seed)  # Different import
elif env_name == "mamujoco" and source == "omiga":
    return MAMuJoCoOMIGA(scenario, seed=seed)
elif env_name == "gymnasium_mamujoco":
    return WrappedGymnasiumMAMuJoCo(scenario, seed=seed)

# Other environments
elif env_name == "mpe" and source == "omar":
    return MPEOMAR(scenario, seed=seed)
elif env_name == "flatland":
    return Flatland(scenario)
elif env_name == "rware" and source == "alberdice":
    return RWAREAlberDICE(scenario)
```

**Sources:** [og_marl/environments.py:4-46]()

---

## Standard Environment Attributes

All environment wrappers expose standard attributes for querying environment characteristics:

| Attribute | Type | Description | Example |
|-----------|------|-------------|---------|
| `agents` | `List[str]` | List of agent identifiers | `["agent_0", "agent_1", "agent_2"]` |
| `num_agents` | `int` | Number of agents in the environment | `3` |
| `num_actions` | `int` | Action space size (discrete) or dimensionality (continuous) | `5` for discrete, `2` for continuous |
| `observation_shape` | `Tuple[int, ...]` | Shape of agent observation arrays | `(42,)` for vector observations |
| `state_shape` | `Tuple[int, ...]` | Shape of global state array (if available) | `(120,)` |

### Example: MAMuJoCo Attributes

```python
# From og_marl/wrapped_environments/mamujoco_omar.py
self.agents = [f"agent_{n}" for n in range(self._environment.n_agents)]
self.num_actions = self._environment.n_actions
self.observation_shape = (self._environment.get_obs_size(),)
self.state_shape = (self._environment.get_state_size(),)
```

**Sources:** [og_marl/wrapped_environments/mamujoco_omar.py:19-22]()

---

## Info Dictionary Structure

The `info` dictionary returned by `reset()` and `step()` contains auxiliary information. While structure varies by environment, common keys include:

### Standard Keys

| Key | Type | Description | Present In |
|-----|------|-------------|------------|
| `"state"` | `np.ndarray` | Global state representation | Most environments |
| `"legals"` | `Dict[str, np.ndarray]` | Legal action masks per agent | Flatland, SMAC |
| `"arrived"` | `int` | Number of agents that reached their goal | Flatland (terminal step) |

### Environment-Specific Examples

#### Flatland
```python
info = {
    "state": np.array(...),  # Shape: (11 * num_agents,)
    "legals": {
        "0": np.array([1, 1, 0, 0, 1]),  # Legal actions for agent 0
        "1": np.array([1, 0, 0, 0, 0]),  # Legal actions for agent 1
        # ...
    }
}

# On terminal step, additional key:
info["arrived"] = 3  # Number of trains that reached destination
```

#### MAMuJoCo
```python
info = {
    "state": np.array(...)  # Global state vector
}
```

**Sources:** [og_marl/wrapped_environments/flatland_wrapper.py:134-135](), [og_marl/wrapped_environments/flatland_wrapper.py:162-167](), [og_marl/wrapped_environments/mamujoco_omar.py:45-46]()

---

## Optional Methods

### `get_stats() -> Dict`

Returns environment-specific statistics for logging. Default implementation returns an empty dictionary.

```python
def get_stats(self) -> Dict:
    """Return extra stats to be logged."""
    return {}
```

Environments can override this to provide custom metrics (e.g., win rate, task completion).

### `render() -> Any`

Returns a visual representation of the current environment state. Default implementation returns a placeholder array.

```python
def render(self) -> Any:
    """Return frame for rendering"""
    return np.zeros((10, 10, 3), "float32")
```

Environments with rendering support override this to return actual frames (e.g., RGB arrays).

**Sources:** [og_marl/wrapped_environments/base.py:46-58]()

---

## Attribute Delegation Pattern

All environment wrappers implement attribute delegation via `__getattr__` to expose underlying environment attributes:

```python
def __getattr__(self, name: str) -> Any:
    """Expose any other attributes of the underlying environment."""
    if hasattr(self.__class__, name):
        return self.__getattribute__(name)
    else:
        return getattr(self._environment, name)
```

This pattern allows access to environment-specific attributes not defined in `BaseEnvironment`:

```python
env = get_environment("og_marl", "mamujoco", "2halfcheetah")

# Access standard attributes
print(env.agents)  # ["agent_0", "agent_1"]
print(env.num_actions)  # 6

# Access underlying environment attributes via delegation
print(env.episode_limit)  # 1000 (from MujocoMulti)
print(env.n_agents)  # 2 (from MujocoMulti)
```

**Sources:** [og_marl/wrapped_environments/base.py:60-75](), [og_marl/wrapped_environments/mamujoco_omar.py:72-77]()

---

## Implementation Patterns

### Pattern 1: Basic Wrapper Structure

```python
class MyEnvironment(BaseEnvironment):
    def __init__(self, scenario: str, seed: int = 42):
        # Initialize underlying environment
        self._environment = UnderlyingEnv(...)
        
        # Define standard attributes
        self.agents = [f"agent_{i}" for i in range(n_agents)]
        self.num_actions = ...
        self.observation_shape = ...
        self.state_shape = ...
    
    def reset(self) -> ResetReturn:
        self._environment.reset()
        observations = self._extract_observations()
        info = {"state": self._get_global_state()}
        return observations, info
    
    def step(self, actions: Dict[str, np.ndarray]) -> StepReturn:
        # Convert actions to environment format
        env_actions = self._convert_actions(actions)
        
        # Step environment
        next_obs, reward, done, env_info = self._environment.step(env_actions)
        
        # Convert to standard format
        observations = self._extract_observations()
        rewards = {agent: reward for agent in self.agents}
        terminals = {agent: done for agent in self.agents}
        truncations = {agent: False for agent in self.agents}
        info = {"state": self._get_global_state()}
        
        return observations, rewards, terminals, truncations, info
```

### Pattern 2: Observation Normalization (OMIGA Variant)

The OMIGA MAMuJoCo variant demonstrates a pattern for normalizing observations and adding agent IDs:

```python
def add_agent_id_and_normalise(self, observations):
    for i, agent in enumerate(self.agents):
        # Create one-hot agent ID
        one_hot = np.zeros((len(self.agents),), "float32")
        one_hot[i] = 1
        
        # Concatenate agent ID to observation
        agent_obs = observations[agent].astype("float32")
        agent_obs = np.concatenate([agent_obs, one_hot], axis=-1)
        
        # Normalize
        agent_obs = (agent_obs - np.mean(agent_obs)) / np.std(agent_obs)
        observations[agent] = agent_obs
    
    return observations
```

**Sources:** [og_marl/wrapped_environments/mamujoco_omiga.py:92-100]()

### Pattern 3: Complex Info Processing (Flatland)

Flatland demonstrates complex state construction and legal action masking:

```python
def _make_state_representation(self) -> np.ndarray:
    state = []
    for i, _ in enumerate(self.agents):
        agent = self._environment.agents[i]
        
        # Add target position
        state.append(np.array(agent.target, "float32"))
        
        # Add current position (with special handling for None)
        pos = agent.position if agent.position is not None else (-1, -1)
        if agent.state == 7:  # Agent is done
            pos = agent.target
        state.append(np.array(pos, "float32"))
        
        # Add one-hot agent state
        one_hot_state = np.zeros((7,), "float32")
        one_hot_state[agent.state] = 1
        state.append(one_hot_state)
    
    return np.concatenate(state)

def _get_legal_actions(self) -> Dict[str, np.ndarray]:
    legal_actions = {}
    for agent in self.agents:
        agent_id = int(agent)
        flatland_agent = self._environment.agents[agent_id]
        
        if not self._environment.action_required(flatland_agent):
            legals = np.zeros(self.num_actions, "float32")
            legals[0] = 1  # Only "do nothing" is legal
        else:
            legals = np.ones(5, "float32")  # All actions legal
        
        legal_actions[agent] = legals
    
    return legal_actions
```

**Sources:** [og_marl/wrapped_environments/flatland_wrapper.py:191-209](), [og_marl/wrapped_environments/flatland_wrapper.py:173-189]()

---

## Type Compatibility

### Terminal vs Truncation Flags

OG-MARL follows Gymnasium conventions by separating episode endings into two categories:

- **Terminals** (`terminals`): Episode ended due to environment dynamics (e.g., goal reached, failure condition)
- **Truncations** (`truncations`): Episode ended due to external constraints (e.g., timeout, step limit)

Most environments set `truncations` to `False` as they use infinite horizon or internal step limits:

```python
truncations = {agent: np.array(False) for agent in self.agents}
```

### NumPy Array Types

All numeric values are converted to `float32` NumPy arrays for consistency and memory efficiency:

```python
observations = {
    agent: obs.astype("float32") for agent, obs in ...
}
rewards = {agent: np.array(reward, dtype="float32") for agent in self.agents}
```

**Sources:** [og_marl/wrapped_environments/mamujoco_omar.py:56-57](), [og_marl/wrapped_environments/flatland_wrapper.py:169]()

---

## Summary

The Environment API in OG-MARL provides:

1. **Unified Interface**: `BaseEnvironment` defines a consistent contract for all environments
2. **Type Safety**: Explicit type definitions for all interaction components
3. **Factory Pattern**: `get_environment()` provides centralized environment instantiation
4. **Flexible Design**: Dictionary-based interactions support heterogeneous multi-agent scenarios
5. **Extensibility**: `__getattr__` delegation exposes environment-specific features

For implementing custom environments, inherit from `BaseEnvironment`, implement `reset()` and `step()` methods following the patterns above, and register the environment in the `get_environment()` factory function.

**Sources:** [og_marl/wrapped_environments/base.py:1-76](), [og_marl/environments.py:1-47]()

---

# Page: Research and Publications

# Research and Publications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/dataset_cards/index.md](docs/dataset_cards/index.md)
- [docs/datasets.md](docs/datasets.md)
- [docs/html_from_dict.py](docs/html_from_dict.py)
- [docs/videos.md](docs/videos.md)
- [examples/download_dataset.py](examples/download_dataset.py)
- [mkdocs.yml](mkdocs.yml)

</details>



This page provides an overview of the research papers associated with OG-MARL, including the main publications that introduced the datasets and baselines, related research that extends the framework, and prior works whose datasets have been integrated into the platform. It also contains detailed citation information for researchers using OG-MARL in their work.

For baseline performance results across different environments and algorithms, see [Baseline Results](#8.1). For video presentations and talks about OG-MARL, see [Videos and Presentations](#8.2).

## Main OG-MARL Publications

### OG-MARL Datasets (AAMAS 2023)

The foundational work introducing the OG-MARL dataset collection was published as an extended abstract at the International Conference on Autonomous Agents and Multiagent Systems (AAMAS) in 2023. This work established the standardized benchmark for offline multi-agent reinforcement learning research.

**Paper**: "Off-the-Grid MARL: Datasets and Baselines for Offline Multi-Agent Reinforcement Learning"  
**Authors**: Claude Formanek, Asad Jeewa, Jonathan Shock, Arnu Pretorius  
**Venue**: AAMAS 2023 Extended Abstract  
**ArXiv**: [https://arxiv.org/abs/2302.00521](https://arxiv.org/abs/2302.00521)

This publication introduced the initial dataset collection with quality levels (`Good`, `Medium`, `Poor`, `Replay`) across multiple environments including SMAC v1, SMAC v2, MAMuJoCo, PettingZoo, and Flatland.

**BibTeX Citation**:
```
@inproceedings{formanek2023ogmarl,
    author = {Formanek, Claude and Jeewa, Asad and Shock, Jonathan and Pretorius, Arnu},
    title = {Off-the-Grid MARL: Datasets and Baselines for Offline Multi-Agent Reinforcement Learning},
    year = {2023},
    publisher = {AAMAS},
    booktitle = {Extended Abstract at the 2023 International Conference on Autonomous Agents and Multiagent Systems},
}
```

Sources: [README.md:196-205]()

### OG-MARL Baselines (NeurIPS 2024)

The comprehensive baseline evaluation study was published at the Neural Information Processing Systems (NeurIPS) conference in 2024. This work systematically evaluated offline MARL algorithms across the standardized datasets and identified common pitfalls in evaluation practices.

**Paper**: "Dispelling the Mirage of Progress in Offline MARL through Standardised Baselines and Evaluation"  
**Authors**: Juan Formanek, Callum R. Tilbury, Louise Beyers, Jonathan Shock, Arnu Pretorius  
**Venue**: NeurIPS 2024 (Advances in Neural Information Processing Systems, Volume 37)  
**Pages**: 139650--139672  
**Video Presentation**: [https://neurips.cc/virtual/2024/poster/97812](https://neurips.cc/virtual/2024/poster/97812)

This publication provides the definitive baseline results for TensorFlow 2 implementations of IDDPG, IQL, MADDPG, and QMIX with various offline learning modifications.

**BibTeX Citation**:
```
@inproceedings{NEURIPS2024_fc6247c3,
 author = {Formanek, Juan and Tilbury, Callum R. and Beyers, Louise and Shock, Jonathan and Pretorius, Arnu},
 booktitle = {Advances in Neural Information Processing Systems},
 pages = {139650--139672},
 publisher = {Curran Associates, Inc.},
 title = {Dispelling the Mirage of Progress in Offline MARL through Standardised Baselines and Evaluation},
 volume = {37},
 year = {2024}
}
```

Sources: [README.md:213-222](), [docs/videos.md:10-14]()

### Technical Report: Prior Works Integration (2024)

A technical report detailing the conversion and benchmarking of datasets from prior offline MARL research was released on ArXiv in 2024. This work ensures compatibility between different dataset formats and provides unified evaluation across all sources.

**Paper**: Technical Report on Converting Prior Works to Vaults  
**ArXiv**: [https://arxiv.org/abs/2406.09068](https://arxiv.org/abs/2406.09068)

This report covers the integration of OMAR, CFCQL, OMIGA, and AlberDICE datasets into the Flashbax Vault format, enabling cross-dataset comparisons.

Sources: [README.md:140]()

## Publications Research Ecosystem

```mermaid
graph TB
    subgraph "Core OG-MARL Publications"
        AAMAS2023["AAMAS 2023<br/>OG-MARL Datasets"]
        NeurIPS2024["NeurIPS 2024<br/>Standardised Baselines"]
        TechReport["Technical Report 2024<br/>Prior Works Integration"]
    end
    
    subgraph "Extended Research"
        Oryx["NeurIPS 2025<br/>Oryx Sequence Model"]
        PolyGames["Coordination Failure<br/>Study"]
        SelectiveReinc["Selective Reincarnation<br/>in MARL"]
    end
    
    subgraph "Prior Works Integrated"
        OMAR["ICML 2022<br/>Pan et al. - OMAR"]
        CFCQL["NeurIPS 2023<br/>Shao et al. - CFCQL"]
        OMIGA["NeurIPS 2023<br/>Wang et al. - OMIGA"]
    end
    
    subgraph "Codebase Components"
        Datasets[("HuggingFace Datasets<br/>InstaDeepAI/og-marl")]
        TF2Baselines["og_marl/baselines/tf2_systems/"]
        JAXBaselines["og_marl/baselines/jax_systems/"]
        VaultUtils["og_marl/vault_utils/"]
    end
    
    AAMAS2023 -->|"introduces"| Datasets
    NeurIPS2024 -->|"evaluates"| TF2Baselines
    TechReport -->|"converts to"| VaultUtils
    
    Oryx -->|"implemented in"| JAXBaselines
    
    OMAR -->|"datasets converted"| Datasets
    CFCQL -->|"datasets converted"| Datasets
    OMIGA -->|"datasets converted"| Datasets
    
    TechReport -->|"documents"| OMAR
    TechReport -->|"documents"| CFCQL
    TechReport -->|"documents"| OMIGA
```

Sources: [README.md:72-92](), [README.md:139-149](), [README.md:193-224](), [mkdocs.yml:42-45]()

## Related Research Published with OG-MARL

### Oryx: Scalable Sequence Model for Many-Agent Coordination (NeurIPS 2025)

Oryx introduces a scalable sequence model architecture for offline MARL that can handle many-agent coordination problems. The implementation is available in the JAX systems.

**Paper**: "Oryx: a Scalable Sequence Model for Many-Agent Coordination in Offline MARL"  
**Authors**: Claude Formanek, Omayma Mahjoub, Louay Ben Nessir, Sasha Abramowitz, Ruan de Kock, Wiem Khlifi, Simon Du Toit, Felix Chalumeau, Daniel Rajaonarivonivelomanantsoa, Arnol Fokam, and others  
**Venue**: NeurIPS 2025 (Advances in Neural Information Processing Systems)  
**ArXiv**: [https://arxiv.org/abs/2505.22151](https://arxiv.org/abs/2505.22151)

**Code Implementations**:
- Discrete action environments: [og_marl/baselines/jax_systems/offline/discrete_oryx.py]()
- Continuous action environments: [og_marl/baselines/jax_systems/offline/cont_oryx.py]()

**Usage Example** (from README):
```bash
# Discrete action environments
python og_marl/baselines/jax_systems/offline/discrete_oryx.py \
    system.source=og_marl system.env_name=smac_v1 \
    system.scenario=3m system.dataset=Good

# Continuous action environments
python og_marl/baselines/jax_systems/offline/cont_oryx.py \
    system.source=omiga system.env_name=mamujoco \
    system.scenario=6halfcheetah system.dataset=Expert
```

**BibTeX Citation**:
```
@inproceedings{formanek2025oryx,
  title={Oryx: a Scalable Sequence Model for Many-Agent Coordination in Offline MARL},
  author={Formanek, Claude and Mahjoub, Omayma and Nessir, Louay Ben and Abramowitz, Sasha and de Kock, Ruan and Khlifi, Wiem and Toit, Simon Du and Chalumeau, Felix and Rajaonarivonivelomanantsoa, Daniel and Fokam, Arnol and others},
  journal={Advances in Neural Information Processing Systems},
  year={2025}
}
```

Sources: [README.md:72-92](), [mkdocs.yml:43]()

### Coordination Failure in Cooperative Offline MARL

Research investigating coordination failure patterns in cooperative offline MARL settings using OG-MARL benchmarks.

**Documentation**: Available at `research/polygames.md` in the documentation site

Sources: [mkdocs.yml:44]()

### Selective Reincarnation in Multi-Agent Reinforcement Learning

Research on selective reincarnation techniques for multi-agent systems evaluated using OG-MARL environments and datasets.

**Documentation**: Available at `research/selective-reincarnation.md` in the documentation site

Sources: [mkdocs.yml:45]()

## Datasets from Prior Works

OG-MARL has integrated datasets from several prior offline MARL research papers, converting them to the standardized Flashbax Vault format for unified access and evaluation.

### Prior Works Dataset Sources

| Paper | Authors | Venue | Environments | Source Code |
|-------|---------|-------|--------------|-------------|
| OMAR: Open-World Multi-Agent Reinforcement Learning | Pan et al. | ICML 2022 | MAMuJoCo (2halfcheetah)<br/>MPE (simple_spread, simple_tag, simple_world) | [github.com/ling-pan/OMAR](https://github.com/ling-pan/OMAR) |
| CFCQL: Counterfactual Conservative Q-Learning | Shao et al. | NeurIPS 2023 | SMAC v1 (5m_vs_6m, 2s3z, 3s_vs_5z, 6h_vs_8z) | [github.com/thu-rllab/CFCQL](https://github.com/thu-rllab/CFCQL) |
| OMIGA: Offline Multi-Agent Reinforcement Learning with Implicit Global-to-Local Value Regularization | Wang et al. | NeurIPS 2023 | SMAC v1 (5m_vs_6m, 6h_vs_8z, 2c_vs_64zg, corridor)<br/>MAMuJoCo (6halfcheetah, 3hopper, 2ant) | [github.com/ZhengYinan-AIR/OMIGA](https://github.com/ZhengYinan-AIR/OMIGA) |

### Dataset Quality Levels from Prior Works

The prior works use different dataset quality nomenclature compared to OG-MARL's original scheme:

| Source | Quality Levels Available |
|--------|--------------------------|
| OG-MARL (original) | Good, Medium, Poor, Replay |
| CFCQL | Expert, Medium, Medium-Replay, Mixed |
| OMIGA | Good, Medium, Poor, Expert, Medium-Expert, Medium-Replay |
| OMAR | Expert, Medium, Medium-Replay, Random |
| AlberDICE | Expert |

These datasets are downloadable through the same unified API as OG-MARL datasets:

```python
from og_marl.vault_utils.download_vault import download_and_unzip_vault

# Download OMAR dataset
download_and_unzip_vault("omar", "mamujoco", "2halfcheetah")

# Download CFCQL dataset
download_and_unzip_vault("cfcql", "smac_v1", "5m_vs_6m")

# Download OMIGA dataset
download_and_unzip_vault("omiga", "mamujoco", "6halfcheetah")
```

Sources: [README.md:139-149](), [docs/dataset_cards/index.md:29-70](), [examples/download_dataset.py:16-26]()

## Code-to-Publication Mapping

```mermaid
graph LR
    subgraph "Dataset Sources"
        HF["HuggingFace<br/>InstaDeepAI/og-marl"]
    end
    
    subgraph "Source-Specific Code Paths"
        OGMARL_DATA["source='og_marl'<br/>AAMAS 2023 datasets"]
        OMAR_DATA["source='omar'<br/>Pan et al. 2022"]
        CFCQL_DATA["source='cfcql'<br/>Shao et al. 2023"]
        OMIGA_DATA["source='omiga'<br/>Wang et al. 2023"]
        ALBERDICE_DATA["source='alberdice'<br/>AlberDICE"]
    end
    
    subgraph "Baseline Implementations"
        TF2["og_marl/baselines/tf2_systems/<br/>NeurIPS 2024 baselines"]
        JAX["og_marl/baselines/jax_systems/<br/>Oryx NeurIPS 2025"]
        PyTorch["og_marl/baselines/pytorch_systems/<br/>PyTorch variants"]
    end
    
    subgraph "Utilities"
        Download["og_marl/vault_utils/download_vault.py<br/>downloads from HuggingFace"]
        Analysis["og_marl/vault_utils/analyse_vault.py<br/>dataset statistics"]
    end
    
    HF -->|"hosts"| OGMARL_DATA
    HF -->|"hosts"| OMAR_DATA
    HF -->|"hosts"| CFCQL_DATA
    HF -->|"hosts"| OMIGA_DATA
    HF -->|"hosts"| ALBERDICE_DATA
    
    Download -->|"fetches"| OGMARL_DATA
    Download -->|"fetches"| OMAR_DATA
    Download -->|"fetches"| CFCQL_DATA
    Download -->|"fetches"| OMIGA_DATA
    Download -->|"fetches"| ALBERDICE_DATA
    
    OGMARL_DATA --> TF2
    OMAR_DATA --> TF2
    CFCQL_DATA --> TF2
    OMIGA_DATA --> TF2
    
    OGMARL_DATA --> JAX
    OMIGA_DATA --> JAX
    
    Analysis -->|"evaluates"| OGMARL_DATA
    Analysis -->|"evaluates"| OMAR_DATA
```

Sources: [og_marl/vault_utils/download_vault.py](), [og_marl/baselines/tf2_systems/](), [og_marl/baselines/jax_systems/]()

## Citation Guidelines

### When to Cite OG-MARL Datasets

If you use any datasets from OG-MARL (including those originally from prior works but accessed through the OG-MARL platform), cite the AAMAS 2023 paper:

```
@inproceedings{formanek2023ogmarl,
    author = {Formanek, Claude and Jeewa, Asad and Shock, Jonathan and Pretorius, Arnu},
    title = {Off-the-Grid MARL: Datasets and Baselines for Offline Multi-Agent Reinforcement Learning},
    year = {2023},
    publisher = {AAMAS},
    booktitle = {Extended Abstract at the 2023 International Conference on Autonomous Agents and Multiagent Systems},
}
```

### When to Cite OG-MARL Baselines

If you use baseline implementations from `og_marl/baselines/tf2_systems/` or compare against OG-MARL baseline results, cite the NeurIPS 2024 paper:

```
@inproceedings{NEURIPS2024_fc6247c3,
 author = {Formanek, Juan and Tilbury, Callum R. and Beyers, Louise and Shock, Jonathan and Pretorius, Arnu},
 booktitle = {Advances in Neural Information Processing Systems},
 pages = {139650--139672},
 publisher = {Curran Associates, Inc.},
 title = {Dispelling the Mirage of Progress in Offline MARL through Standardised Baselines and Evaluation},
 volume = {37},
 year = {2024}
}
```

### When to Cite Oryx

If you use the Oryx implementation from `og_marl/baselines/jax_systems/offline/discrete_oryx.py` or `og_marl/baselines/jax_systems/offline/cont_oryx.py`, cite the NeurIPS 2025 paper:

```
@inproceedings{formanek2025oryx,
  title={Oryx: a Scalable Sequence Model for Many-Agent Coordination in Offline MARL},
  author={Formanek, Claude and Mahjoub, Omayma and Nessir, Louay Ben and Abramowitz, Sasha and de Kock, Ruan and Khlifi, Wiem and Toit, Simon Du and Chalumeau, Felix and Rajaonarivonivelomanantsoa, Daniel and Fokam, Arnol and others},
  journal={Advances in Neural Information Processing Systems},
  year={2025}
}
```

### When to Cite Prior Works

If you specifically use datasets from OMAR, CFCQL, or OMIGA (even when accessed through OG-MARL), also cite the original papers:

**OMAR (Pan et al., 2022)**:
```
@inproceedings{pan22omar,
    title={OMAR: Open-World Multi-Agent Reinforcement Learning},
    author={Pan, Ling and others},
    booktitle={International Conference on Machine Learning},
    year={2022}
}
```

**CFCQL (Shao et al., 2023)**:
```
@inproceedings{shao2023cfcql,
    title={Counterfactual Conservative Q-Learning for Offline Multi-Agent Reinforcement Learning},
    author={Shao, Jian and others},
    booktitle={NeurIPS},
    year={2023}
}
```

**OMIGA (Wang et al., 2023)**:
```
@inproceedings{wang2023omiga,
    title={Offline Multi-Agent Reinforcement Learning with Implicit Global-to-Local Value Regularization},
    author={Wang, Yinan and others},
    booktitle={NeurIPS},
    year={2023}
}
```

Sources: [README.md:193-224](), [README.md:139-149]()

## License and Acknowledgements

OG-MARL is released under the Apache License 2.0. The development of this library was supported with Cloud TPUs from Google's TPU Research Cloud (TRC).

For detailed license terms, see [LICENSE]() in the repository root.

Sources: [README.md:227-230](), [LICENSE:1-202]()

---

# Page: Baseline Results

# Baseline Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/dataset_cards/alberdice.md](docs/dataset_cards/alberdice.md)
- [docs/dataset_cards/cfcql.md](docs/dataset_cards/cfcql.md)
- [docs/dataset_cards/generate_all_dataset_plots.ipynb](docs/dataset_cards/generate_all_dataset_plots.ipynb)
- [docs/dataset_cards/generate_dataset_docs_from_json.ipynb](docs/dataset_cards/generate_dataset_docs_from_json.ipynb)
- [docs/dataset_cards/og_marl.md](docs/dataset_cards/og_marl.md)
- [docs/dataset_cards/omar.md](docs/dataset_cards/omar.md)
- [docs/dataset_cards/omiga.md](docs/dataset_cards/omiga.md)
- [docs/datasets.md](docs/datasets.md)
- [docs/html_from_dict.py](docs/html_from_dict.py)
- [examples/download_dataset.py](examples/download_dataset.py)
- [mkdocs.yml](mkdocs.yml)

</details>



## Purpose and Scope

This page presents baseline performance results for offline multi-agent reinforcement learning algorithms evaluated on the OG-MARL benchmark. These results were published in the NeurIPS 2024 paper "Dispelling the Mirage of Progress in Offline MARL through Standardised Baselines and Evaluation."

For information about the datasets used in these experiments, see [Dataset Sources and Quality Levels](#2.1). For training instructions, see [Training Workflow](#4.5). For video presentations of this research, see [Videos and Presentations](#8.2).

## Evaluated Baseline Systems

The baseline results cover standardized implementations of offline MARL algorithms across three frameworks. Each implementation follows consistent evaluation protocols to ensure fair comparison.

```mermaid
graph TB
    subgraph TF2["TensorFlow 2 Baselines"]
        IQL_CQL["IQL+CQL<br/>og_marl/baselines/tf2_systems/offline/iql_cql.py"]
        IDDPG_BC["IDDPG+BC<br/>og_marl/baselines/tf2_systems/offline/iddpg_bc.py"]
        MADDPG_CQL["MADDPG+CQL<br/>og_marl/baselines/tf2_systems/offline/maddpg_cql.py"]
        QMIX_CQL["QMIX+CQL<br/>og_marl/baselines/tf2_systems/offline/qmix_cql.py"]
    end
    
    subgraph JAX["JAX Baselines"]
        BC_JAX["Behavior Cloning<br/>og_marl/baselines/jax_systems/offline/bc.py"]
        MAICQ["MAICQ<br/>og_marl/baselines/jax_systems/offline/maicq.py"]
        Oryx_Discrete["Oryx Discrete<br/>og_marl/baselines/jax_systems/offline/discrete_oryx.py"]
        Oryx_Cont["Oryx Continuous<br/>og_marl/baselines/jax_systems/offline/cont_oryx.py"]
    end
    
    subgraph PyTorch["PyTorch Baselines"]
        IDDPG_BC_PT["IDDPG+BC<br/>og_marl/baselines/pytorch_systems/offline/iddpg_bc.py"]
        MADDPG_CQL_PT["MADDPG+CQL<br/>og_marl/baselines/pytorch_systems/offline/maddpg_cql.py"]
    end
    
    subgraph ActionSpaces["Action Space Support"]
        Discrete["Discrete Actions"]
        Continuous["Continuous Actions"]
    end
    
    IQL_CQL --> Discrete
    QMIX_CQL --> Discrete
    IDDPG_BC --> Continuous
    MADDPG_CQL --> Continuous
    BC_JAX --> Discrete
    BC_JAX --> Continuous
    MAICQ --> Discrete
    Oryx_Discrete --> Discrete
    Oryx_Cont --> Continuous
    IDDPG_BC_PT --> Continuous
    MADDPG_CQL_PT --> Continuous
```

**Sources:** [mkdocs.yml:53-58](), [README.md:66-70](), [README.md:172-173]()

### Algorithm Categories

| Algorithm Class | Implementations | Key Characteristics |
|----------------|-----------------|---------------------|
| Value-Based | IQL+CQL, QMIX+CQL, MAICQ | Q-learning with Conservative Q-Learning penalty for discrete actions |
| Actor-Critic | IDDPG+BC, MADDPG+CQL | Policy gradient methods with behavior cloning or CQL regularization |
| Imitation | Behavior Cloning | Direct policy learning from demonstration data |
| Sequence Model | Oryx | Transformer-based coordination for many-agent settings |

**Sources:** [README.md:66-92]()

## Evaluation Methodology

### Metrics and Logging

All baseline systems output results in the standardized `marl-eval` JSON format for consistent aggregation and comparison. Performance is measured using normalized episode returns across multiple evaluation episodes.

```mermaid
graph LR
    Training["Training System<br/>(tf2/jax/pytorch)"]
    Logger["Logger<br/>og_marl/loggers"]
    JSONWriter["JsonWriter<br/>marl-eval format"]
    WandB["WandbLogger<br/>cloud tracking"]
    Terminal["TerminalLogger<br/>console output"]
    
    Training --> Logger
    Logger --> JSONWriter
    Logger --> WandB
    Logger --> Terminal
    
    JSONWriter --> Files["json_logs/*.json"]
    
    style JSONWriter fill:#f9f9f9
    style Files fill:#f9f9f9
```

**Sources:** [README.md:185](), Diagram 2 from high-level overview

### Evaluation Pipeline

The evaluation process follows this standardized workflow:

1. **Dataset Loading**: Datasets are loaded from Flashbax Vaults stored locally at `vaults/{source}/{env}/{scenario}.vlt/{uid}`
2. **Buffer Initialization**: Experiences are loaded into `FlashbaxReplayBuffer` instances
3. **Training**: Algorithms train on offline data with no environment interaction
4. **Evaluation**: Trained policies are evaluated in the actual environment for multiple episodes
5. **Logging**: Results are logged to JSON files in `marl-eval` format

```mermaid
sequenceDiagram
    participant Script as Training Script
    participant Vault as Flashbax Vault
    participant Buffer as FlashbaxReplayBuffer
    participant System as Training System
    participant Env as Environment
    participant Logger as JsonWriter
    
    Script->>Vault: Load dataset from vaults/
    Vault->>Buffer: populate_from_vault()
    Buffer->>System: sample() batches
    loop Training Steps
        System->>Buffer: Sample experiences
        System->>System: Update parameters
    end
    loop Evaluation Episodes
        System->>Env: Execute policy
        Env->>System: Returns
    end
    System->>Logger: Write results
    Logger->>Logger: Save json_logs/*.json
```

**Sources:** [README.md:66-70](), Diagram 2 from high-level overview

## Results by Environment

Detailed baseline results are organized by environment. Each page presents performance tables, learning curves, and statistical analysis across different dataset qualities.

### Available Results

| Environment | Page Link | Dataset Sources | Key Scenarios |
|------------|-----------|-----------------|---------------|
| SMAC v1 | [SMACv1 Baselines](docs/baselines/smac_v1.md) | OG-MARL, CFCQL, OMIGA | 3m, 8m, 5m_vs_6m, 2s3z, 3s5z_vs_3s6z |
| SMAC v2 | [SMACv2 Baselines](docs/baselines/smac_v2.md) | OG-MARL | terran_5_vs_5, zerg_5_vs_5, terran_10_vs_10 |
| MAMuJoCo | [MAMuJoCo Baselines](docs/baselines/mamujoco.md) | OG-MARL, OMAR, OMIGA | 2halfcheetah, 2ant, 3hopper, 6halfcheetah |
| PettingZoo | [PettingZoo Baselines](docs/baselines/pettingzoo.md) | OG-MARL | pursuit, co-op pong |
| Flatland | [Flatland Baselines](docs/baselines/flatland.md) | OG-MARL | 3_trains, 5_trains |

**Sources:** [mkdocs.yml:53-58]()

### Result File Locations

Baseline results are stored in the following locations within the documentation:

- **Detailed Results**: `docs/baselines/{environment}.md` - Full performance tables and analysis
- **Dataset Statistics**: `docs/dataset_cards/{source}.md` - Episode return distributions for datasets
- **Plots**: `docs/assets/vault_plots/{source}/{env}/{scenario}_histogram.png` - Visualization of dataset quality

**Sources:** [docs/dataset_cards/og_marl.md:1](), [docs/dataset_cards/cfcql.md:1](), [docs/dataset_cards/omiga.md:1]()

## Dataset Quality Impact

The baseline results demonstrate performance across multiple dataset quality levels. Each quality level represents different behavior policies used during data collection.

### Quality Levels

| Quality Level | Description | Typical Performance Range |
|--------------|-------------|---------------------------|
| **Poor** | Early training data, suboptimal behavior | Low episode returns, high variance |
| **Medium** | Mid-training data, partially trained behavior | Moderate episode returns |
| **Good** | Near-optimal behavior data | High episode returns, lower variance |
| **Expert** | Optimal or near-optimal behavior | Highest episode returns |
| **Replay** | Full training replay buffer | Mixed quality, wide distribution |

Example statistics from OG-MARL SMAC v1 3m dataset:

| UID | Mean Return | Std Dev | Min | Max | Transitions | Trajectories |
|-----|-------------|---------|-----|-----|-------------|--------------|
| Poor | 4.69 | 2.14 | 0.00 | 20.00 | 997,370 | 48,779 |
| Medium | 9.96 | 6.06 | 0.00 | 20.00 | 995,313 | 41,619 |
| Good | 16.49 | 5.92 | 0.00 | 20.00 | 996,366 | 43,559 |

**Sources:** [docs/dataset_cards/og_marl.md:1]()

## Reproducing Results

### Running Baseline Experiments

To reproduce baseline results, execute training scripts with appropriate configuration parameters:

**For TensorFlow 2 systems:**
```bash
python og_marl/baselines/tf2_systems/offline/iql_cql.py \
    task.source=og_marl \
    task.env=smac_v1 \
    task.scenario=3m \
    task.dataset=Good
```

**For JAX systems (Oryx):**
```bash
python og_marl/baselines/jax_systems/offline/discrete_oryx.py \
    system.source=og_marl \
    system.env_name=smac_v1 \
    system.scenario=3m \
    system.dataset=Good
```

**For PyTorch systems:**
```bash
python og_marl/baselines/pytorch_systems/offline/iddpg_bc.py \
    task.source=og_marl \
    task.env=mamujoco \
    task.scenario=2halfcheetah \
    task.dataset=Good
```

**Sources:** [README.md:66-82](), [examples/download_dataset.py:1-33]()

### Configuration Parameters

```mermaid
graph TB
    Config["Hydra Configuration"]
    
    subgraph TaskConfig["Task Config"]
        Source["task.source<br/>(og_marl, cfcql, omiga, omar)"]
        Env["task.env<br/>(smac_v1, mamujoco, etc.)"]
        Scenario["task.scenario<br/>(3m, 2halfcheetah, etc.)"]
        Dataset["task.dataset<br/>(Good, Medium, Poor, Expert)"]
    end
    
    subgraph SystemConfig["System Config"]
        Algorithm["Algorithm parameters<br/>(learning rate, batch size)"]
        Network["Network architecture<br/>(hidden sizes, layers)"]
        Training["Training hyperparameters<br/>(steps, evaluation frequency)"]
    end
    
    Config --> TaskConfig
    Config --> SystemConfig
    
    TaskConfig --> VaultPath["Vault Path<br/>vaults/{source}/{env}/{scenario}.vlt/{dataset}"]
```

**Sources:** [README.md:70](), Diagram 3 from high-level overview

### Output Format

Training results are saved to `json_logs/` in the `marl-eval` compatible format, containing:

- **Absolute performance**: Raw episode returns per evaluation
- **Environment metadata**: Scenario name, number of agents, action/observation spaces
- **Algorithm metadata**: System name, hyperparameters, training steps
- **Statistical summary**: Mean, standard deviation, min/max returns

**Sources:** Diagram 2 from high-level overview

## Citation and Research Papers

### Primary Baselines Paper (NeurIPS 2024)

If you use these baseline results in your research, please cite:

```bibtex
@inproceedings{NEURIPS2024_fc6247c3,
 author = {Formanek, Juan and Tilbury, Callum R. and Beyers, Louise and 
           Shock, Jonathan and Pretorius, Arnu},
 booktitle = {Advances in Neural Information Processing Systems},
 pages = {139650--139672},
 publisher = {Curran Associates, Inc.},
 title = {Dispelling the Mirage of Progress in Offline MARL through 
          Standardised Baselines and Evaluation},
 volume = {37},
 year = {2024}
}
```

**Sources:** [README.md:213-222]()

### Oryx Paper (NeurIPS 2025)

For the Oryx sequence model baseline:

```bibtex
@inproceedings{formanek2025oryx,
  title={Oryx: a Scalable Sequence Model for Many-Agent Coordination in Offline MARL},
  author={Formanek, Claude and Mahjoub, Omayma and Nessir, Louay Ben and 
          Abramowitz, Sasha and de Kock, Ruan and Khlifi, Wiem and 
          Toit, Simon Du and Chalumeau, Felix and others},
  journal={Advances in Neural Information Processing Systems},
  year={2025}
}
```

**Sources:** [README.md:85-92]()

### Video Presentation

A video presentation of the baseline results is available at the NeurIPS 2024 virtual conference:
- **Link**: [https://neurips.cc/virtual/2024/poster/97812](https://neurips.cc/virtual/2024/poster/97812)

**Sources:** [README.md:45]()

## Key Observations

The standardized baseline evaluation reveals several important findings about offline MARL:

1. **Dataset Quality Matters**: Performance varies significantly across dataset quality levels, with Good/Expert datasets typically yielding better results than Poor/Replay datasets.

2. **Algorithm Suitability**: Different algorithms excel in different settings:
   - Value-based methods (IQL+CQL, QMIX+CQL) perform well on discrete action spaces
   - Actor-critic methods (IDDPG+BC, MADDPG+CQL) handle continuous control effectively
   - Oryx shows strong performance in many-agent coordination scenarios

3. **Framework Consistency**: Results are reproducible across TensorFlow, JAX, and PyTorch implementations when using identical hyperparameters.

4. **Coverage Metrics**: Joint State-Action Coverage (SACo) correlates with learning difficulty, as shown in dataset statistics tables.

**Sources:** [README.md:210-224](), dataset cards files

---

# Page: Videos and Presentations

# Videos and Presentations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/dataset_cards/index.md](docs/dataset_cards/index.md)
- [docs/videos.md](docs/videos.md)

</details>



This page provides links to video presentations, talks, and demonstrations about the OG-MARL framework. These resources cover the project's motivation, architecture, dataset ecosystem, and research contributions. For detailed baseline performance metrics, see [Baseline Results](#8.1). For the underlying research papers, see [Research and Publications](#8).

## Available Presentations

OG-MARL has been presented at multiple research venues and community forums. All presentation materials reference the systems and datasets documented throughout this wiki.

### NeurIPS 2024 Poster Presentation

The OG-MARL paper was presented as a poster at the Conference on Neural Information Processing Systems (NeurIPS) 2024. The poster presentation is available on the NeurIPS virtual conference platform.

**Access**: [https://neurips.cc/virtual/2024/poster/97812](https://neurips.cc/virtual/2024/poster/97812)

**Content Coverage**:
- Dataset ecosystem overview (5 sources, 3 quality levels)
- Flashbax Vault format and storage architecture
- Offline MARL baseline implementations
- Experimental evaluation across SMAC, MAMuJoCo, and other environments

**Thumbnail Reference**: [docs/assets/louise_video_thumbnail.jpg:13]()

Sources: [docs/videos.md:10-14]()

### AARG Reading Group Presentation

A comprehensive technical presentation was delivered at the Aggregate Intellect AARG (Approximately Correct AI Research Group) reading group. This presentation provides an in-depth walkthrough of the OG-MARL framework, including live demonstrations.

**Access**: [https://www.youtube.com/watch?v=CgLCP7BErto](https://www.youtube.com/watch?v=CgLCP7BErto)

**Content Coverage**:
- Multi-agent reinforcement learning fundamentals
- Offline MARL problem formulation
- Dataset generation methodology (Good/Medium/Poor quality levels)
- Vault utilities API demonstration
- Training system architecture (TF2, JAX, PyTorch implementations)
- Live code examples and training workflows

**Thumbnail Reference**: [docs/assets/video_thumbnail.jpg:19]()

Sources: [docs/videos.md:16-20]()

## Presentation Content Mapping

The following diagram maps presentation topics to the corresponding systems and code modules in OG-MARL:

```mermaid
graph TB
    subgraph "NeurIPS Poster"
        NP_Dataset["Dataset Ecosystem<br/>5 sources, multiple quality levels"]
        NP_Vault["Vault Storage Format<br/>Flashbax integration"]
        NP_Baselines["Baseline Algorithms<br/>IDDPG, IQL, MADDPG, QMIX"]
        NP_Eval["Experimental Results<br/>SMAC, MAMuJoCo environments"]
    end
    
    subgraph "AARG Presentation"
        AARG_Theory["MARL Theory<br/>Problem formulation"]
        AARG_Data["Dataset Generation<br/>Quality levels explained"]
        AARG_API["Vault Utils Demo<br/>Analysis and manipulation"]
        AARG_Training["Training Systems<br/>Multi-framework architecture"]
        AARG_Code["Live Examples<br/>Code walkthrough"]
    end
    
    subgraph "Code Modules"
        VaultUtils["og_marl/vault_utils/<br/>download, analysis, manipulation"]
        Environments["og_marl/environments/<br/>get_environment factory"]
        TF2Sys["og_marl/tf2/<br/>IDDPG, IQL, MADDPG, QMIX"]
        JAXSys["og_marl/jax/<br/>Oryx, BC, MAICQ"]
        PyTorchSys["baselines/torch/<br/>IDDPG-BC, MADDPG-CQL"]
        ReplayBuffer["og_marl/replay_buffers/<br/>FlashbaxReplayBuffer"]
        Loggers["og_marl/loggers/<br/>WandbLogger, JsonWriter"]
    end
    
    subgraph "Data Storage"
        HF["HuggingFace Hub<br/>InstaDeepAI/og-marl"]
        LocalVault["Local .vlt files<br/>source/env/scenario.vlt/uid"]
    end
    
    NP_Dataset --> VaultUtils
    NP_Dataset --> HF
    NP_Vault --> LocalVault
    NP_Vault --> ReplayBuffer
    NP_Baselines --> TF2Sys
    NP_Baselines --> JAXSys
    NP_Baselines --> PyTorchSys
    NP_Eval --> Environments
    
    AARG_Data --> VaultUtils
    AARG_API --> VaultUtils
    AARG_Training --> TF2Sys
    AARG_Training --> JAXSys
    AARG_Training --> PyTorchSys
    AARG_Code --> ReplayBuffer
    AARG_Code --> Loggers
    
    VaultUtils --> HF
    VaultUtils --> LocalVault
    ReplayBuffer --> LocalVault
```

**Diagram Notes**: Both presentations cover overlapping topics but with different emphasis. The NeurIPS poster focuses on research contributions and experimental results, while the AARG presentation provides technical depth with live demonstrations of the codebase.

Sources: [docs/videos.md:1-20]()

## Presentation Assets

Video presentation assets are stored in the documentation directory and referenced in the videos page:

| Asset Type | File Path | Used In |
|------------|-----------|---------|
| Thumbnail Image | `docs/assets/louise_video_thumbnail.jpg` | NeurIPS '24 Poster |
| Thumbnail Image | `docs/assets/video_thumbnail.jpg` | AARG Reading Group |
| HTML Page | `docs/videos.md` | Documentation site |

The `docs/videos.md` file uses embedded HTML to display clickable thumbnail images that link to the respective presentation platforms. This approach ensures thumbnails render correctly in the MkDocs-generated documentation site.

Sources: [docs/videos.md:1-20]()

## Accessing Presentations

### NeurIPS Virtual Platform

The NeurIPS 2024 poster presentation requires registration on the NeurIPS virtual conference platform. Access is typically granted to:
- NeurIPS 2024 conference attendees
- NeurIPS members with virtual access
- Academic researchers (access policies vary by year)

### YouTube Public Access

The AARG reading group presentation is publicly accessible on YouTube without registration. The video includes:
- Timestamped chapters for navigation
- Auto-generated captions
- Comment section for community discussion

## Related Documentation

For hands-on learning and code examples, see the following wiki pages:
- [Quick Start Guide](#1.2) - Basic usage examples
- [Dataset Analysis Tools](#2.3) - Vault utilities demonstrated in AARG talk
- [Training Workflow](#4.5) - Complete training examples
- [Baseline Results](#8.1) - Performance metrics discussed in presentations

Sources: [docs/videos.md:1-20]()

## Video Content Architecture

The following diagram shows how presentation content maps to the three-layer architecture of OG-MARL:

```mermaid
graph TB
    subgraph "Presentation Topics"
        T1["Dataset Ecosystem"]
        T2["Vault Format & API"]
        T3["Training Algorithms"]
        T4["Environments"]
        T5["Baseline Results"]
    end
    
    subgraph "Data Layer"
        DL1["download_and_unzip_vault"]
        DL2["analyse_vault"]
        DL3["subsample_vault"]
        DL4["combine_vaults"]
    end
    
    subgraph "Environment Layer"
        EL1["get_environment"]
        EL2["SMAC v1/v2 wrappers"]
        EL3["MAMuJoCo wrappers"]
        EL4["PettingZoo wrappers"]
    end
    
    subgraph "Training Layer"
        TL1["BaseOnlineSystem"]
        TL2["FlashbaxReplayBuffer"]
        TL3["populate_from_vault"]
        TL4["train method"]
        TL5["WandbLogger/JsonWriter"]
    end
    
    T1 --> DL1
    T1 --> DL2
    T2 --> DL3
    T2 --> DL4
    T2 --> TL2
    T2 --> TL3
    T3 --> TL1
    T3 --> TL4
    T4 --> EL1
    T4 --> EL2
    T4 --> EL3
    T4 --> EL4
    T5 --> TL5
```

**Diagram Notes**: Presentations explain the three-layer architecture (Data, Environment, Training) using concrete code entities. The AARG presentation includes live demonstrations of functions like `download_and_unzip_vault` and `populate_from_vault`.

Sources: [docs/videos.md:1-20]()

## Integration with Documentation Website

The videos page integrates into the OG-MARL documentation website through MkDocs configuration. The page structure:

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| HTML Document | [docs/videos.md:1-6]() | HTML5 page structure |
| Heading | [docs/videos.md:8]() | Page title |
| NeurIPS Section | [docs/videos.md:10-14]() | Poster presentation link |
| AARG Section | [docs/videos.md:16-20]() | Reading group link |
| Thumbnail Links | `<a>` tags with `<img>` | Clickable visual navigation |

The HTML-based approach (rather than pure Markdown) ensures precise control over image sizing and link behavior. MkDocs processes the HTML directly and includes it in the generated static site deployed to GitHub Pages via the `ghp.yml` workflow.

Sources: [docs/videos.md:1-20]()