# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/integration_tests.yaml](.github/workflows/integration_tests.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [commitlint.config.js](commitlint.config.js)
- [docs/DETAILED_INSTALL.md](docs/DETAILED_INSTALL.md)
- [mava/configs/system/sable/ff_sable.yaml](mava/configs/system/sable/ff_sable.yaml)
- [mava/configs/system/sable/rec_sable.yaml](mava/configs/system/sable/rec_sable.yaml)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page provides an introduction to Mava, a framework for distributed multi-agent reinforcement learning (MARL) built in JAX. It explains the core concepts, architecture, and components of the Mava codebase. For installation instructions, see [Getting Started](#2).

## What is Mava?

Mava is a research framework designed to enable fast experimentation with multi-agent reinforcement learning algorithms. Its single-file JAX implementations are built for rapid research iteration, allowing researchers to quickly modify and test new ideas. The framework includes state-of-the-art algorithms that scale seamlessly across accelerator devices.

Key features of Mava include:

- Implementations of several MARL algorithms with distributed computing capabilities
- Environment wrappers for JAX-based MARL environment suites
- Logging system that supports statistically robust evaluation
- Two different distribution architectures for different types of environments
- Fast experiment runtime compared to non-JAX based MARL libraries

Sources: [README.md:22-41]()

## Core Architecture

Mava's architecture is organized around a few key components that work together to enable multi-agent reinforcement learning research. The following diagram illustrates the high-level components of the framework:

```mermaid
flowchart TD
    subgraph "Configuration System"
        Config["Hydra-based Config System"]
    end

    subgraph "Distribution Architectures"
        Anakin["Anakin Architecture\n(JAX environments)"]
        Sebulba["Sebulba Architecture\n(non-JAX environments)"]
    end

    subgraph "Algorithms"
        PPO["PPO Variants\n(IPPO, MAPPO)"]
        QL["Q-Learning Variants\n(IQL, QMIX)"]
        SAC["SAC Variants\n(ISAC, MASAC, HASAC)"]
        MAT["Multi-Agent Transformer\n(MAT)"]
        SABLE["SABLE\n(FF & Recurrent)"]
    end

    subgraph "Environment Wrappers"
        EnvFactory["Environment Factory\n(make_env.py)"]
        Wrappers["Environment Wrappers"]
    end

    subgraph "Environments"
        JAXEnvs["JAX Environments\n(Jumanji, JaxMARL, Matrax)"]
        NonJAXEnvs["Non-JAX Environments\n(Gym, SMAC)"]
    end

    subgraph "Training & Evaluation"
        Logger["Logging System"]
        Checkpoint["Checkpointing"]
    end

    Config --> PPO & QL & SAC & MAT & SABLE
    Config --> EnvFactory
    Config --> Logger

    PPO & QL & SAC & MAT & SABLE --> Anakin
    PPO & QL & SAC & MAT & SABLE --> Sebulba

    EnvFactory --> Wrappers
    Wrappers --> JAXEnvs
    Wrappers --> NonJAXEnvs

    JAXEnvs --> Anakin
    NonJAXEnvs --> Sebulba

    Anakin & Sebulba --> Logger
    Logger --> Checkpoint
```

Sources: [README.md:30-41](), [README.md:85-104]()

## Distribution Architectures

Mava implements two different distribution architectures for reinforcement learning, originally described in the DeepMind Podracer paper. These architectures determine how computation is distributed across devices:

1. **Anakin Architecture**: Used for JAX-based environments, enabling end-to-end JIT compilation of the entire training loop for maximizing accelerator usage.

2. **Sebulba Architecture**: Used for non-JAX environments, allowing hardware accelerators to effectively interact with multiple CPU cores.

The choice between these architectures depends on whether the target environment is implemented in JAX or not.

```mermaid
flowchart LR
    subgraph "Architecture Selection"
        EnvType{"Environment Type"}
        EnvType -->|"JAX-based\n(Jumanji, JaxMARL, Matrax)"| Anakin
        EnvType -->|"Non-JAX\n(Gym, SMAC)"| Sebulba
    end

    subgraph "Anakin Features"
        Anakin["Anakin Architecture"] --> JITComp["End-to-end JIT Compilation"]
        JITComp --> JAXOpt["JAX-optimized Data Collection"]
        JAXOpt --> Parallel["Parallelized via pmap/vmap"]
    end

    subgraph "Sebulba Features"
        Sebulba["Sebulba Architecture"] --> Threading["Multi-threaded Data Collection"]
        Threading --> CPUs["CPUs for Environment Interaction"]
        CPUs --> Accel["Accelerators for Learning"]
    end
```

Sources: [README.md:38-40](), [README.md:182-183]()

## Algorithm Implementations

Mava implements multiple MARL algorithms across different paradigms: independent learning (IL), centralized training with decentralized execution (CTDE), and heterogeneous agent learning. The following diagram shows the relationship between algorithm families and their variants:

```mermaid
flowchart TD
    MARL["Multi-Agent RL Algorithms"] --> ILearning["Independent Learning\n(IL)"]
    MARL --> CTDE["Centralized Training\nDecentralized Execution\n(CTDE)"]
    
    ILearning --> IQLR["Recurrent IQL\n(rec_iql.py)"]
    ILearning --> IPPOR["Recurrent IPPO\n(rec_ippo.py)"]
    ILearning --> IPPOFF["Feedforward IPPO\n(ff_ippo.py)"]
    ILearning --> ISACFF["Feedforward ISAC\n(ff_isac.py)"]
    
    CTDE --> QMIXR["Recurrent QMIX\n(rec_qmix.py)"]
    CTDE --> MAPPOR["Recurrent MAPPO\n(rec_mappo.py)"]
    CTDE --> MAPPOFF["Feedforward MAPPO\n(ff_mappo.py)"]
    CTDE --> MASACFF["Feedforward MASAC\n(ff_masac.py)"]
    CTDE --> HASACFF["Feedforward HASAC\n(ff_hasac.py)"]
    CTDE --> MAT["Multi-Agent Transformer\n(mat.py)"]
    CTDE --> SABLEFF["Feedforward SABLE\n(ff_sable.py)"]
    CTDE --> SABLER["Recurrent SABLE\n(rec_sable.py)"]
    
    subgraph "Network Types"
        FF["Feedforward Networks"]
        RNN["Recurrent Networks"]
        TF["Transformer Networks"]
    end
    
    IPPOFF & MAPPOFF & ISACFF & MASACFF & HASACFF & SABLEFF --> FF
    IQLR & IPPOR & QMIXR & MAPPOR & SABLER --> RNN
    MAT --> TF
```

The algorithms implemented in Mava include:
- **PPO variants**: Feedforward and recurrent versions of IPPO and MAPPO
- **Q-Learning variants**: Recurrent versions of IQL and QMIX
- **SAC variants**: Feedforward versions of ISAC, MASAC, and HASAC
- **Transformer-based**: Multi-Agent Transformer (MAT)
- **Memory-based**: SABLE (both feedforward and recurrent versions)

Each algorithm has separate implementations for the Anakin architecture, with some also having Sebulba implementations.

Sources: [README.md:85-104](), [README.md:88-103]()

## Environment Support

Mava provides wrappers to adapt various environment types to a common interface. This allows the algorithms to work with diverse environments without changing the algorithm implementation.

```mermaid
flowchart TD
    EnvHandler["Environment Factory\n(make_env.py)"] --> EnvType{"Environment Type"}
    
    EnvType --> Jumanji["Jumanji Environments"]
    EnvType --> JaxMarl["JaxMARL Environments"]
    EnvType --> Gym["Gymnasium Environments"]
    EnvType --> Matrax["Matrax Environments"]
    EnvType --> Gigastep["Gigastep Environments"]
    
    Jumanji --> JumanjiWrapper["JumanjiMarlWrapper"]
    JaxMarl --> JaxMarlWrapper["JaxMarlWrapper"]
    Gym --> GymWrapper["GymWrapper"]
    Matrax --> MatraxWrapper["MatraxWrapper"]
    Gigastep --> GigastepWrapper["GigastepWrapper"]
    
    JumanjiWrapper & JaxMarlWrapper & GymWrapper & MatraxWrapper & GigastepWrapper --> CommonInterface["Standardized MarlEnv Interface"]
```

Supported environments include:

| Environment | Action Space | JAX-based | Non-JAX |
|-------------|--------------|-----------|---------|
| Multi-Robot Warehouse | Discrete | ✓ | ✓ |
| Level-based Foraging | Discrete | ✓ | ✓ |
| StarCraft Multi-Agent Challenge | Discrete | ✓ | ✓ |
| Multi-Agent Brax | Continuous | ✓ | |
| Matrax | Discrete | ✓ | |
| Multi Particle Environments | Discrete/Continuous | ✓ | |

Sources: [README.md:104-117](), [README.md:109-116]()

## Training Process

The following diagram illustrates the typical training process in Mava:

```mermaid
sequenceDiagram
    participant Config as Hydra Config
    participant System as MARL System
    participant Env as Environment
    participant Buffer as Experience Buffer
    participant Network as Neural Networks
    participant Logger as Logger

    Config->>System: Initialize with parameters
    System->>Env: Create environment
    System->>Network: Initialize networks
    System->>Buffer: Initialize experience buffer
    
    loop Training
        System->>Env: Step environment
        Env->>System: Return observations/rewards
        System->>Buffer: Store experiences
        
        alt Update period reached
            System->>Network: Update parameters
            System->>Logger: Log metrics
        end
        
        alt Evaluation period reached
            System->>Env: Run evaluation episodes
            System->>Logger: Log evaluation metrics
        end
    end
```

Training is typically started by running one of the system files, such as:

```
python mava/systems/ppo/anakin/ff_ippo.py
```

Mava uses Hydra for config management, allowing parameters to be set in config YAML files or overridden from the command line:

```
python mava/systems/ppo/anakin/ff_ippo.py env=lbf
```

Sources: [README.md:64-82]()

## Code Philosophy

Mava follows a philosophy inspired by PureJaxRL and CleanRL, focusing on simplicity and clarity in implementations. Key aspects include:

- Single-file implementations for easy understanding and modification
- Not designed as a modular importable library
- Utilities for heavily reused elements like networks and logging
- Hydra configs for improved readability of algorithms
- Research-friendly features for experimentation

The codebase is structured to be easily hackable, modifiable, and extensible for researchers to build upon.

Sources: [README.md:147-150]()

## Related Projects

Mava is part of a larger ecosystem of JAX-based reinforcement learning tools:

- **OG-MARL**: Datasets with baselines for offline MARL in JAX
- **Jumanji**: A diverse suite of scalable reinforcement learning environments in JAX
- **Matrax**: A collection of matrix games in JAX
- **Flashbax**: Accelerated replay buffers in JAX
- **MARL-eval**: Standardized experiment data aggregation and visualization for MARL
- **JaxMARL**: Accelerated MARL environments with baselines in JAX

Sources: [README.md:169-185]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/integration_tests.yaml](.github/workflows/integration_tests.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [commitlint.config.js](commitlint.config.js)
- [docs/DETAILED_INSTALL.md](docs/DETAILED_INSTALL.md)
- [mava/configs/system/sable/ff_sable.yaml](mava/configs/system/sable/ff_sable.yaml)
- [mava/configs/system/sable/rec_sable.yaml](mava/configs/system/sable/rec_sable.yaml)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page provides instructions on how to install Mava and get started with training your first multi-agent reinforcement learning system. It covers installation options, basic usage, and provides examples to help you understand how to use the framework effectively. For detailed information about specific algorithms, see [Algorithms](#5), and for information about environment handling, see [Environments](#4).

## Installation

Mava offers several installation methods to accommodate different user preferences and environments.

### Using uv (Recommended)

The recommended installation method is using [uv](https://github.com/astral-sh/uv), a fast Python package installer:

```bash
# Clone the repository
git clone https://github.com/instadeepai/Mava.git
cd Mava
# Create a virtual environment and install all dependencies
uv sync
# Activate the virtual environment
source .venv/bin/activate
```

### Using pip

Alternatively, you can use pip:

```bash
git clone https://github.com/instadeepai/Mava.git
cd Mava
# Create and activate a virtual environment (recommended)
python -m venv .venv
source .venv/bin/activate
# Install in editable mode
pip install -e .
```

### Using Docker

For those who prefer containerized environments, Mava provides Docker support:

```bash
# Build the Docker image
make build
# Run a system
make run example=mava/systems/ppo/anakin/ff_ippo.py
# Or start a bash shell within the container
make bash
```

### Installing JAX

Since JAX installation depends on your hardware accelerator, you should install the appropriate version explicitly. For example, for NVIDIA GPUs with CUDA 12:

```bash
# If using uv
uv pip install "jax[cuda12]==0.4.30"
# If using pip
pip install "jax[cuda12]==0.4.30"
```

For other accelerators, follow the [official JAX installation guide](https://github.com/google/jax#installation).

Sources: [README.md:42-62](), [docs/DETAILED_INSTALL.md:1-59](), [pyproject.toml:41-43]()

## Installation Process Overview

```mermaid
flowchart TD
    subgraph "Installation Options"
        uv["Clone & Install with uv<br>(Recommended)"] -->|"uv sync"| deps["Install Dependencies"]
        pip["Clone & Install with pip"] -->|"pip install -e ."| deps
        docker["Build Docker Image"] -->|"make build"| container["Run in Container"]
    end

    deps --> jax["Install JAX for<br>Your Hardware"]
    container --> run["Ready to Run<br>Examples"]
    jax --> run

    style uv fill:#f5f5f5,stroke:#333,stroke-width:1px
    style pip fill:#f5f5f5,stroke:#333,stroke-width:1px
    style docker fill:#f5f5f5,stroke:#333,stroke-width:1px
    style deps fill:#f5f5f5,stroke:#333,stroke-width:1px
    style jax fill:#f5f5f5,stroke:#333,stroke-width:1px
    style container fill:#f5f5f5,stroke:#333,stroke-width:1px
    style run fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [README.md:42-62](), [docs/DETAILED_INSTALL.md:1-59](), [Dockerfile:1-24](), [Makefile:1-22]()

## Basic Usage

Once Mava is installed, you can run one of the system files to train your first multi-agent system.

### Running a System

The simplest way to run a system is to execute one of the provided system files:

```bash
python mava/systems/ppo/anakin/ff_ippo.py
```

This command will run the feedforward Independent Proximal Policy Optimization (IPPO) algorithm with default configurations.

### Configuring Systems with Hydra

Mava uses [Hydra](https://github.com/facebookresearch/hydra) for configuration management. You can modify system parameters by editing YAML files in the `mava/configs/` directory or by overriding them from the command line:

```bash
# Run IPPO on Level-based Foraging environment
python mava/systems/ppo/anakin/ff_ippo.py env=lbf

# Run IPPO on Robot Warehouse environment with specific scenario
python mava/systems/ppo/anakin/ff_ippo.py env=rware env/scenario=tiny-4ag
```

Sources: [README.md:64-84](), [mava/configs/system/sable/ff_sable.yaml:1-24](), [mava/configs/system/sable/rec_sable.yaml:1-24]()

## System Selection and Execution Flow

```mermaid
flowchart TD
    start["Start"] --> selectAlgo["Select Algorithm<br>(e.g., IPPO, QMIX, SABLE)"]
    selectAlgo --> selectArch["Select Architecture<br>(Anakin for JAX Environments<br>Sebulba for non-JAX Environments)"]
    selectArch --> selectEnv["Select Environment<br>(e.g., lbf, rware)"]
    selectEnv --> config["Configure Parameters<br>(via Hydra)"]
    config --> run["Run System<br>(e.g., python mava/systems/ppo/anakin/ff_ippo.py)"]
    run --> training["Training Loop Starts"]

    style start fill:#f5f5f5,stroke:#333,stroke-width:1px
    style selectAlgo fill:#f5f5f5,stroke:#333,stroke-width:1px
    style selectArch fill:#f5f5f5,stroke:#333,stroke-width:1px
    style selectEnv fill:#f5f5f5,stroke:#333,stroke-width:1px
    style config fill:#f5f5f5,stroke:#333,stroke-width:1px
    style run fill:#f5f5f5,stroke:#333,stroke-width:1px
    style training fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [README.md:64-84](), [README.md:85-103]()

## Algorithms and Environments

Mava provides implementations of multiple MARL algorithms and supports various environments. Here's a quick overview of available algorithms and their variants:

### Available Algorithms

| Algorithm | Variants | Usage Example |
|-----------|----------|---------------|
| PPO | `ff_ippo.py`, `ff_mappo.py`, `rec_ippo.py`, `rec_mappo.py` | `python mava/systems/ppo/anakin/ff_ippo.py` |
| Q Learning | `rec_iql.py`, `rec_qmix.py` | `python mava/systems/q_learning/anakin/rec_qmix.py` |
| SAC | `ff_isac.py`, `ff_masac.py`, `ff_hasac.py` | `python mava/systems/sac/anakin/ff_isac.py` |
| MAT | `mat.py` | `python mava/systems/mat/anakin/mat.py` |
| SABLE | `ff_sable.py`, `rec_sable.py` | `python mava/systems/sable/anakin/ff_sable.py` |

### Supported Environments

| Environment | Action Space | JAX Support | Example |
|-------------|--------------|-------------|---------|
| Multi-Robot Warehouse | Discrete | ✅ | `env=rware` |
| Level-based Foraging | Discrete | ✅ | `env=lbf` |
| StarCraft Multi-Agent Challenge | Discrete | ✅ | `env=smax` |
| Multi-Agent Brax | Continuous | ✅ | `env=mabrax` |
| Matrax | Discrete | ✅ | `env=matrax` |
| Multi Particle Environments | Discrete/Continuous | ✅ | `env=mpe` |

Sources: [README.md:85-103](), [README.md:104-117]()

## Distribution Architectures and Code Structure

Mava implements two distribution architectures for handling different environment types:

```mermaid
graph TB
    subgraph "Mava Distribution Architectures"
        direction LR
        
        subgraph "Anakin Architecture"
            direction TB
            AnakinImpl["Anakin Implementation<br>in mava/systems/{algo}/anakin/"]
            JAXEnv["JAX Environments<br>(Jumanji, JaxMARL, etc.)"]
            JIT["End-to-End JIT Compilation"]
            
            AnakinImpl --> JAXEnv
            AnakinImpl --> JIT
        end
        
        subgraph "Sebulba Architecture"
            direction TB
            SebulbaImpl["Sebulba Implementation<br>in mava/systems/{algo}/sebulba/"]
            NonJAXEnv["Non-JAX Environments<br>(Gym, etc.)"]
            CPUInter["CPU-Accelerator Interaction"]
            
            SebulbaImpl --> NonJAXEnv
            SebulbaImpl --> CPUInter
        end
        
        Algo["Algorithm<br>(PPO, Q-Learning, SAC, etc.)"] --> AnakinImpl
        Algo --> SebulbaImpl
    end
    
    style Algo fill:#f5f5f5,stroke:#333,stroke-width:1px
    style AnakinImpl fill:#f5f5f5,stroke:#333,stroke-width:1px
    style JAXEnv fill:#f5f5f5,stroke:#333,stroke-width:1px
    style JIT fill:#f5f5f5,stroke:#333,stroke-width:1px
    style SebulbaImpl fill:#f5f5f5,stroke:#333,stroke-width:1px
    style NonJAXEnv fill:#f5f5f5,stroke:#333,stroke-width:1px
    style CPUInter fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [README.md:36-41]()

## Example: Training Agents in Level-based Foraging

Here's a step-by-step example of training agents in the Level-based Foraging environment:

1. **Select an algorithm**: For this example, we'll use Feedforward Independent PPO (IPPO).

2. **Run with the LBF environment**:
   ```bash
   python mava/systems/ppo/anakin/ff_ippo.py env=lbf
   ```

3. **Configure hyperparameters** (optional):
   ```bash
   python mava/systems/ppo/anakin/ff_ippo.py env=lbf actor_lr=3e-4 rollout_length=256
   ```

4. **Monitor training**: Training logs will be saved in the output directory and can be viewed using tools like TensorBoard.

Sources: [README.md:64-84]()

## Core Workflow for Training a Multi-Agent System

```mermaid
sequenceDiagram
    participant User
    participant System as "MARL System<br>(mava/systems/{algo})"
    participant Env as "Environment<br>(via make_env)"
    participant Config as "Hydra Config<br>(mava/configs)"
    participant Logger as "Logging System"
    
    User->>System: Run system file
    System->>Config: Load configuration
    System->>Env: Initialize environment
    System->>System: Initialize agents
    
    loop Training Loop
        System->>Env: Step environment
        Env->>System: Return observations/rewards
        System->>System: Update agent policies
        System->>Logger: Log metrics
        
        alt Evaluation Period
            System->>Env: Run evaluation episodes
            Env->>System: Return evaluation metrics
            System->>Logger: Log evaluation results
        end
    end
    
    System->>User: Return final model and metrics
```

Sources: [README.md:64-84](), [README.md:85-103]()

## Common Issues and Troubleshooting

Here are some common issues you might encounter and how to resolve them:

1. **JAX version conflicts**: Ensure you have the correct JAX version installed for your hardware. Mava is tested with JAX 0.4.30.

2. **Environment dependencies**: Some environments may require additional dependencies. Install them as needed.

3. **CUDA errors**: If using a GPU, ensure your CUDA drivers are compatible with your JAX installation.

4. **Memory issues**: Multi-agent RL can be memory-intensive. Try reducing batch sizes or using fewer environments if you encounter memory errors.

Sources: [README.md:61-62](), [pyproject.toml:41-43]()

## Next Steps

After getting started with Mava, you may want to explore:

- Different algorithms for your problem: See the [Algorithms](#5) wiki page
- Detailed environment information: Check the [Environments](#4) wiki page
- Architecture details: Refer to the [Architecture](#3) wiki page
- Advanced usage: Check the example notebooks in the repository

For more detailed documentation on specific components, refer to the relevant wiki pages or the READMEs in the algorithm-specific directories.

Sources: [README.md:85-103](), [README.md:104-117]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/integration_tests.yaml](.github/workflows/integration_tests.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [commitlint.config.js](commitlint.config.js)
- [docs/DETAILED_INSTALL.md](docs/DETAILED_INSTALL.md)
- [mava/configs/system/sable/ff_sable.yaml](mava/configs/system/sable/ff_sable.yaml)
- [mava/configs/system/sable/rec_sable.yaml](mava/configs/system/sable/rec_sable.yaml)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page provides detailed instructions for installing Mava, a multi-agent reinforcement learning framework in JAX. It covers different installation methods including direct installation, virtual environment setup, and Docker-based installation.

## Prerequisites

Before installing Mava, ensure you have the following prerequisites:

- **Python Version**: Mava supports Python 3.10, 3.11, and 3.12.
- **Hardware**: While Mava can run on CPU, it's designed to leverage hardware accelerators (NVIDIA GPUs, Google TPUs) for optimal performance.

```mermaid
flowchart TD
    Start["Start Installation"] --> PythonCheck{"Python Version\n3.10-3.12?"}
    PythonCheck -->|No| InstallPython["Install Compatible\nPython Version"]
    PythonCheck -->|Yes| HardwareCheck{"Hardware\nAccelerator?"}
    InstallPython --> PythonCheck
    
    HardwareCheck -->|None/CPU| BasicInstall["Basic Installation"]
    HardwareCheck -->|NVIDIA GPU| GPUSetup["GPU Setup\n(CUDA Toolkit)"]
    HardwareCheck -->|Google TPU| TPUSetup["TPU Setup"]
    
    GPUSetup --> InstallMethod
    TPUSetup --> InstallMethod
    BasicInstall --> InstallMethod
    
    InstallMethod{"Choose\nInstallation Method"}
    InstallMethod -->|"Direct (uv)"| UvInstall["Install with uv"]
    InstallMethod -->|"Direct (pip)"| PipInstall["Install with pip"]
    InstallMethod -->|"Docker"| DockerInstall["Install via Docker"]
```

Sources: [README.md:60-62](), [pyproject.toml:11-30](), [docs/DETAILED_INSTALL.md:1-4]()

## Installation Methods

Mava is designed to be used as a research tool rather than installed as a library. The repository should be cloned and dependencies installed within that directory.

### Direct Installation

#### Using uv (Recommended)

[uv](https://github.com/astral-sh/uv) is the recommended package manager for installing Mava:

1. Clone the repository:
```bash
git clone https://github.com/instadeepai/Mava.git
cd Mava
```

2. Install dependencies using uv:
```bash
uv sync
```

3. Activate the virtual environment:
```bash
source .venv/bin/activate
```

4. Install the appropriate JAX version for your hardware accelerator (see JAX Installation section).

#### Using pip

Alternatively, you can use pip:

1. Clone the repository:
```bash
git clone https://github.com/instadeepai/Mava.git
cd Mava
```

2. Install dependencies using pip:
```bash
pip install -e .
```

Sources: [README.md:42-59](), [docs/DETAILED_INSTALL.md:6-36]()

### Docker Installation

Using Docker is recommended if you're having trouble with dependencies.

1. Ensure Docker is installed on your system.

2. Build the Docker image using the provided Makefile:
```bash
make build
```

3. Run an example:
```bash
make run example=mava/systems/ppo/anakin/ff_ippo.py
```

4. Alternatively, start a bash shell in the container:
```bash
make bash
```

The Docker image automatically detects NVIDIA GPUs if available and configures the environment appropriately.

```mermaid
flowchart TD
    subgraph "Mava Docker Container"
        Python["Python 3.12"]
        Dependencies["Dependencies"]
        MavaCode["Mava Codebase"]
        
        Python --> Dependencies
        Dependencies --> MavaCode
        
        subgraph "Acceleration Options"
            CPU["CPU Only"]
            CUDA["CUDA 12\n(Optional)"]
        end
        
        Dependencies --> Acceleration
        Acceleration{"Acceleration\nMethod"}
        Acceleration -->|"USE_CUDA=false"| CPU
        Acceleration -->|"USE_CUDA=true"| CUDA
    end
    
    DockerBuild["docker build"]
    MakeRun["make run"]
    MakeBash["make bash"]
    
    DockerBuild --> MavaContainer
    MakeRun --> ContainerExec["Execute System"]
    MakeBash --> BashShell["Interactive Shell"]
    
    MavaContainer{"Mava Container"} --> ContainerExec
    MavaContainer --> BashShell
```

Sources: [Dockerfile:1-24](), [Makefile:1-22](), [docs/DETAILED_INSTALL.md:38-59]()

## JAX Installation

JAX installation depends on your hardware accelerator. Mava uses JAX 0.4.30 which should be explicitly installed for your target hardware.

### For NVIDIA GPUs

Install JAX with CUDA support:

```bash
uv pip install "jax[cuda12]==0.4.30"
```

Replace `cuda12` with the appropriate CUDA version for your system if needed.

### For Google TPUs

Install JAX with TPU support according to the [official JAX documentation](https://github.com/google/jax#installation).

### For CPU-only

Install CPU-only JAX:

```bash
uv pip install "jax[cpu]==0.4.30"
```

Sources: [README.md:60-62](), [pyproject.toml:40-43](), [docs/DETAILED_INSTALL.md:22-26]()

## Verification

To verify your installation is working correctly, run one of the example systems:

```bash
python mava/systems/ppo/anakin/ff_ippo.py
```

You can also specify different environments via Hydra configuration:

```bash
python mava/systems/ppo/anakin/ff_ippo.py env=lbf
```

Or specify both environment and scenario:

```bash
python mava/systems/ppo/anakin/ff_ippo.py env=rware env/scenario=tiny-4ag
```

```mermaid
flowchart LR
    subgraph "Mava Installation Structure"
        MavaRepo["mava/\nRepository Root"]
        
        MavaRepo --> Systems["mava/systems/\nAlgorithm Implementations"]
        MavaRepo --> Configs["mava/configs/\nHydra Configurations"]
        MavaRepo --> Utils["mava/utils/\nUtility Functions"]
        MavaRepo --> Types["mava/types.py\nType Definitions"]
        MavaRepo --> Wrappers["mava/wrappers/\nEnvironment Wrappers"]
        
        Systems --> Algorithms["Algorithm Families"]
        Algorithms --> PPO["ppo/\n(e.g., ff_ippo.py)"]
        Algorithms --> QL["q_learning/\n(e.g., rec_qmix.py)"]
        Algorithms --> SAC["sac/\n(e.g., ff_isac.py)"]
        Algorithms --> MAT["mat/\n(e.g., mat.py)"]
        Algorithms --> SABLE["sable/\n(e.g., ff_sable.py)"]
        
        Configs --> EnvConfigs["env/\nEnvironment Configs"]
        Configs --> SystemConfigs["system/\nSystem Configs"]
    end
```

Sources: [README.md:64-84]()

## Continuous Integration

Mava uses GitHub Actions for continuous integration to ensure code quality and compatibility across Python versions. The CI workflow runs:

- Python linters (ruff, mypy)
- Integration tests
- Compatibility checks for Python 3.11 and 3.12

When contributing to Mava, ensure your code passes these checks by running the pre-commit hooks locally:

```bash
pre-commit run --all-files
```

Sources: [.github/workflows/ci.yaml:1-37](), [.pre-commit-config.yaml:1-62]()

## Troubleshooting

If you encounter dependency conflicts, try the following:

1. Ensure you're using the correct Python version (3.10-3.12).
2. For JAX installation issues, refer to the [official JAX installation guide](https://github.com/google/jax#installation).
3. Use the Docker installation method which provides a controlled environment.
4. Check that your CUDA drivers are compatible with the JAX version if using NVIDIA GPUs.

## Additional Resources

For other aspects of using Mava, refer to these related pages:

- [Basic Usage Examples](#2.2) - How to run your first experiments after installation
- [Environment Creation](#4.1) - How to configure environments for your experiments
- [Development Setup](#8.1) - For contributors who want to develop Mava

---

# Page: Basic Usage Examples

# Basic Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/integration_tests.yaml](.github/workflows/integration_tests.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [commitlint.config.js](commitlint.config.js)
- [docs/DETAILED_INSTALL.md](docs/DETAILED_INSTALL.md)
- [mava/configs/arch/sebulba.yaml](mava/configs/arch/sebulba.yaml)
- [mava/configs/default/rec_iql_sebulba.yaml](mava/configs/default/rec_iql_sebulba.yaml)
- [mava/configs/system/sable/ff_sable.yaml](mava/configs/system/sable/ff_sable.yaml)
- [mava/configs/system/sable/rec_sable.yaml](mava/configs/system/sable/rec_sable.yaml)
- [mava/evaluator.py](mava/evaluator.py)
- [mava/systems/ppo/sebulba/ff_ippo.py](mava/systems/ppo/sebulba/ff_ippo.py)
- [mava/utils/config.py](mava/utils/config.py)
- [mava/utils/make_env.py](mava/utils/make_env.py)
- [mava/wrappers/__init__.py](mava/wrappers/__init__.py)
- [mava/wrappers/episode_metrics.py](mava/wrappers/episode_metrics.py)
- [mava/wrappers/gym.py](mava/wrappers/gym.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page provides practical examples for training and evaluating multi-agent reinforcement learning systems using Mava. It covers running basic commands, configuring different environments and algorithms, and evaluating trained agents. For installation instructions, see [Installation](#2.1).

## 1. Running Your First Mava System

The simplest way to get started with Mava is to run one of the system implementation files directly:

```bash
python mava/systems/ppo/anakin/ff_ippo.py
```

This command runs a feedforward independent PPO (IPPO) algorithm with default settings on the default environment (Level-based Foraging).

Sources: [README.md:64-72]()

## 2. Configuring Systems with Hydra

Mava uses [Hydra](https://hydra.cc/) for configuration management. You can override default configurations by specifying parameters as command-line arguments:

### Changing the Environment

```bash
python mava/systems/ppo/anakin/ff_ippo.py env=lbf
```

### Changing the Environment Scenario

```bash
python mava/systems/ppo/anakin/ff_ippo.py env=rware env/scenario=tiny-4ag
```

### Modifying Training Parameters

```bash
python mava/systems/ppo/anakin/ff_ippo.py system.num_updates=2000 system.clip_eps=0.1
```

Sources: [README.md:72-82](), [mava/configs/system/sable/ff_sable.yaml:1-23]()

## 3. Understanding Mava's Architecture

Mava supports two different distribution architectures:

**Anakin Architecture**
- For JAX-based environments
- End-to-end JIT compilation
- Example usage: `python mava/systems/ppo/anakin/ff_ippo.py`

**Sebulba Architecture**
- For non-JAX environments (e.g., Gym-based)
- Multi-threaded execution
- Example usage: `python mava/systems/ppo/sebulba/ff_ippo.py`

### Mava Basic Usage Flow

```mermaid
flowchart TD
    subgraph "Step 1: Choose Algorithm"
        PPO["PPO\n(ff_ippo.py, rec_ippo.py)"]
        QMIX["Q-Learning\n(rec_qmix.py, rec_iql.py)"]
        SAC["SAC\n(ff_isac.py, ff_masac.py)"]
        MAT["MAT\n(mat.py)"]
        SABLE["SABLE\n(ff_sable.py, rec_sable.py)"]
    end

    subgraph "Step 2: Choose Architecture"
        ANA["Anakin\n(JAX environments)"]
        SEB["Sebulba\n(Non-JAX environments)"]
    end

    subgraph "Step 3: Configure Environment"
        ENV["Environment Selection\n(lbf, rware, smax, etc.)"]
        SCENARIO["Scenario Selection\n(tiny-4ag, medium-8ag, etc.)"]
        PARAMS["Environment Parameters"]
    end

    subgraph "Step 4: Configure Training"
        TRAIN_PARAMS["Training Parameters\n(num_updates, lr, etc.)"]
        EVAL_PARAMS["Evaluation Parameters"]
    end

    subgraph "Step 5: Execute"
        CMD["Command Line\npython mava/systems/..."]
    end

    PPO & QMIX & SAC & MAT & SABLE --> ANA & SEB
    ANA & SEB --> ENV
    ENV --> SCENARIO
    SCENARIO --> PARAMS
    PARAMS --> TRAIN_PARAMS
    TRAIN_PARAMS --> EVAL_PARAMS
    EVAL_PARAMS --> CMD
```

Sources: [README.md:86-103](), [mava/configs/arch/sebulba.yaml:1-26]()

## 4. Supported Environments

Mava supports various environments through a unified wrapper system. The following table shows key supported environments:

| Environment | Action Space | JAX | Non-JAX | Usage Example |
|-------------|--------------|-----|---------|---------------|
| Multi-Robot Warehouse | Discrete | ✅ | ✅ | `env=rware` |
| Level-based Foraging | Discrete | ✅ | ✅ | `env=lbf` |
| StarCraft Multi-Agent Challenge | Discrete | ✅ | ✅ | `env=smax` |
| Multi-Agent Brax | Continuous | ✅ | | `env=mabrax` |
| Matrax | Discrete | ✅ | | `env=matrax` |
| Multi Particle Environments | Discrete/Continuous | ✅ | | `env=mpe` |

### Environment Creation Flow

```mermaid
flowchart TD
    CLI["Command Line Interface\nenv=rware"]
    HC["Hydra Config\nconfig.env.env_name='RobotWarehouse'"]
    ME["make_env.py\nmake() function"]
    
    subgraph "Environment Factory"
        MJE["make_jumanji_env()"]
        MJXE["make_jaxmarl_env()"]
        MME["make_matrax_env()"]
        MGE["make_gigastep_env()"]
        MGYE["make_gym_env()"]
    end
    
    subgraph "Wrapper Selection"
        JW["Jumanji Wrappers\nRwareWrapper, LbfWrapper, etc."]
        JXW["JaxMARL Wrappers\nSmaxWrapper, MabraxWrapper, etc."]
        MW["Matrax Wrapper"]
        GW["Gigastep Wrapper"]
        GYW["Gym Wrappers\nUoeWrapper, SmacWrapper, etc."]
    end
    
    subgraph "Additional Wrappers"
        AID["AgentIDWrapper"]
        AR["AutoResetWrapper"]
        REM["RecordEpisodeMetrics"]
    end
    
    CLI --> HC
    HC --> ME
    ME --> MJE & MJXE & MME & MGE & MGYE
    
    MJE --> JW
    MJXE --> JXW
    MME --> MW
    MGE --> GW
    MGYE --> GYW
    
    JW & JXW & MW & GW & GYW --> AID --> AR --> REM
```

Sources: [mava/utils/make_env.py:63-82](), [mava/utils/make_env.py:103-132](), [mava/utils/make_env.py:267-292](), [mava/wrappers/__init__.py:16-37]()

## 5. Algorithm Selection

Mava implements multiple on-policy and off-policy multi-agent algorithms. Here's a summary of available algorithms:

| Algorithm Family | Variants | Command Example |
|-----------------|----------|----------------|
| PPO | FF IPPO, FF MAPPO, Recurrent IPPO, Recurrent MAPPO | `python mava/systems/ppo/anakin/ff_ippo.py` |
| Q-Learning | Recurrent IQL, Recurrent QMIX | `python mava/systems/q_learning/anakin/rec_qmix.py` |
| SAC | FF ISAC, FF MASAC, FF HASAC | `python mava/systems/sac/anakin/ff_isac.py` |
| MAT | Transformer-based | `python mava/systems/mat/anakin/mat.py` |
| SABLE | FF SABLE, Recurrent SABLE | `python mava/systems/sable/anakin/ff_sable.py` |

Sources: [README.md:86-103]()

## 6. Training and Evaluation

When you run a Mava system, it automatically handles both training and evaluation. The training process follows this general pattern:

1. Initialize the environment and networks
2. Collect experiences via rollouts
3. Update network parameters
4. Periodically evaluate the current policy
5. Log metrics and (optionally) save checkpoints

### Configuration Options for Training and Evaluation

Key parameters that can be configured:

```bash
# Number of updates
python mava/systems/ppo/anakin/ff_ippo.py system.num_updates=1000

# Learning rate
python mava/systems/ppo/anakin/ff_ippo.py system.actor_lr=0.0001

# Number of environments for parallel training
python mava/systems/ppo/anakin/ff_ippo.py arch.num_envs=64

# Number of evaluation episodes
python mava/systems/ppo/anakin/ff_ippo.py arch.num_eval_episodes=32

# Enable/disable greedy evaluation
python mava/systems/ppo/anakin/ff_ippo.py arch.evaluation_greedy=True
```

### The Evaluation Process

```mermaid
flowchart TD
    subgraph "Evaluation Configuration"
        EC["Evaluator Config\nnum_eval_episodes, evaluation_greedy"]
    end
    
    subgraph "Evaluator Creation"
        GEF["get_eval_fn()\nin evaluator.py"]
        EAF["eval_act_fn\nmake_ff_eval_act_fn() or make_rec_eval_act_fn()"]
        ME["make_env\ncreates environments for evaluation"]
    end
    
    subgraph "Evaluation Loop"
        RF["reset environments"]
        ES["for each step:\n1. Get actions from policy\n2. Step environments\n3. Record metrics"]
        CM["Collect Metrics\nepisode_return, episode_length, win_rate"]
    end
    
    subgraph "Metrics Logging"
        LM["Logger\nlog metrics to desired outputs"]
    end
    
    EC --> GEF
    GEF --> EAF
    GEF --> ME
    EAF & ME --> RF --> ES --> CM --> LM
```

Sources: [mava/evaluator.py:66-81](), [mava/evaluator.py:82-171](), [mava/evaluator.py:174-207](), [mava/wrappers/episode_metrics.py:47-112]()

## 7. Docker Usage

For users who prefer Docker, Mava provides a Docker configuration and Makefile for easy setup:

### Building the Docker Image

```bash
make build
```

### Running a System with Docker

```bash
make run example=mava/systems/ppo/anakin/ff_ippo.py
```

### Running an Interactive Bash Session

```bash
make bash
```

Sources: [Dockerfile:1-24](), [Makefile:1-21](), [docs/DETAILED_INSTALL.md:38-59]()

## 8. System State During Training

The following diagram shows the state of the system during training, illustrating how the components interact:

```mermaid
sequenceDiagram
    participant CLI as Command Line
    participant HC as Hydra Config
    participant System
    participant Env as Environment
    participant Actor
    participant Learner
    participant Evaluator
    participant Logger
    
    CLI->>HC: Parse command line arguments
    HC->>System: Create system with configuration
    System->>Env: Create environment
    System->>Actor: Initialize actor network
    System->>Learner: Initialize learner
    System->>Evaluator: Initialize evaluator
    
    loop Training Loop
        Actor->>Env: Collect experiences
        Actor->>Learner: Send experiences
        Learner->>Learner: Update parameters
        
        alt Evaluation Period
            Learner->>Evaluator: Send current parameters
            Evaluator->>Env: Evaluate policy
            Evaluator->>Logger: Log evaluation metrics
        end
        
        Learner->>Logger: Log training metrics
    end
    
    System->>CLI: Return final metrics
```

Sources: [mava/systems/ppo/sebulba/ff_ippo.py:525-707](), [mava/evaluator.py:115-144]()

## 9. Common Usage Patterns

Here are some common usage patterns for different scenarios:

### Training on Level-Based Foraging

```bash
python mava/systems/ppo/anakin/ff_ippo.py env=lbf
```

### Training on Robot Warehouse with 4 Agents

```bash
python mava/systems/ppo/anakin/ff_ippo.py env=rware env/scenario=tiny-4ag
```

### Training with QMIX Instead of PPO

```bash
python mava/systems/q_learning/anakin/rec_qmix.py env=lbf
```

### Training with Recurrent Networks Instead of Feedforward

```bash
python mava/systems/ppo/anakin/rec_ippo.py env=lbf
```

### Using a Non-JAX Environment with Sebulba

```bash
python mava/systems/ppo/sebulba/ff_ippo.py
```

Sources: [README.md:70-82](), [mava/configs/default/rec_iql_sebulba.yaml:1-12]()

## 10. Tips for Successful Training

- **Hardware Acceleration**: Mava is designed to leverage JAX's hardware acceleration. For best performance, use a GPU or TPU.
- **Environment Selection**: Start with simpler environments like Level-based Foraging before moving to more complex ones.
- **Hyperparameter Tuning**: Key hyperparameters include learning rate, number of environments, and number of updates.
- **Monitoring Training**: Check the logged metrics to ensure training is progressing as expected.
- **Memory Usage**: For large environments or many parallel environments, monitor memory usage to avoid out-of-memory errors.

Sources: [README.md:118-147]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/integration_tests.yaml](.github/workflows/integration_tests.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [commitlint.config.js](commitlint.config.js)
- [docs/DETAILED_INSTALL.md](docs/DETAILED_INSTALL.md)
- [mava/configs/system/sable/ff_sable.yaml](mava/configs/system/sable/ff_sable.yaml)
- [mava/configs/system/sable/rec_sable.yaml](mava/configs/system/sable/rec_sable.yaml)
- [mava/types.py](mava/types.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document describes the architectural design of Mava, a multi-agent reinforcement learning (MARL) framework implemented in JAX. It explains the overall system structure, core types, distribution architectures, and how these components interact to enable efficient MARL experimentation.

## High-Level Architecture Overview

Mava is designed with a focus on simplicity, speed, and research flexibility. The system follows a modular architecture that enables users to work with different algorithms, environments, and network architectures while maintaining high performance through JAX's acceleration capabilities.

```mermaid
graph TD
    subgraph "Core Infrastructure"
        Config["Config System\n(Hydra)"]
        Types["Type System"]
        Logger["Logging System"]
    end

    subgraph "Environment Interface"
        EnvMaker["Environment Factory"]
        Wrappers["Environment Wrappers"]
        EnvTypes["Environment Types\n(Jumanji, JaxMarl, etc.)"]
    end

    subgraph "Distribution Architectures"
        Anakin["Anakin Architecture\n(JAX Environments)"]
        Sebulba["Sebulba Architecture\n(non-JAX Environments)"]
    end

    subgraph "MARL Algorithms"
        QLearning["Q-Learning Systems\n(QMIX, IQL)"]
        PPO["Policy Gradient Systems\n(IPPO, MAPPO)"]
        SAC["Actor-Critic Systems\n(ISAC, MASAC)"]
        Transformer["Transformer Systems\n(MAT)"]
        Memory["Memory-based Systems\n(SABLE)"]
    end

    subgraph "Neural Networks"
        FF["Feedforward Networks"]
        RNN["Recurrent Networks"]
        TransformerNets["Transformer Networks"]
        RetentionNets["Retention Networks"]
    end

    Config --> EnvMaker
    Config --> QLearning & PPO & SAC & Transformer & Memory
    Config --> Anakin & Sebulba
    
    Types --> EnvMaker
    Types --> Wrappers
    Types --> QLearning & PPO & SAC & Transformer & Memory
    
    EnvMaker --> Wrappers
    Wrappers --> EnvTypes
    
    QLearning & PPO & SAC & Transformer & Memory --> Anakin
    QLearning & PPO & SAC & Transformer & Memory --> Sebulba
    
    QLearning & PPO & SAC --> FF & RNN
    Transformer --> TransformerNets
    Memory --> RetentionNets
    
    Logger --> Anakin & Sebulba
```

Sources: [README.md:1-223](), [mava/types.py:1-168]()

## Core Types

Mava's architecture is built on a well-defined type system that establishes the foundation for the framework's components. These types define the interfaces and data structures used throughout the system.

The central types are defined in `mava/types.py` and include:

### Environment Interface

The `MarlEnv` protocol defines the interface that all environments must implement to be compatible with Mava:

```mermaid
classDiagram
    class MarlEnv {
        +num_agents: int
        +time_limit: int
        +action_dim: int
        +reset(key: PRNGKey) -> Tuple[State, TimeStep]
        +step(state: State, action: Array) -> Tuple[State, TimeStep]
        +observation_spec() -> specs.Spec
        +action_spec() -> specs.Spec
        +reward_spec() -> specs.Array
        +discount_spec() -> specs.BoundedArray
        +unwrapped -> Any
    }
```

### Observation Types

```mermaid
classDiagram
    class Observation {
        +agents_view: Array
        +action_mask: Array
        +step_count: Optional[Array]
    }
    
    class ObservationGlobalState {
        +agents_view: Array
        +action_mask: Array
        +global_state: Array
        +step_count: Optional[Array]
    }
    
    Observation <|-- ObservationGlobalState
```

### Function Types

```mermaid
classDiagram
    class LearnerFn {
        <<type alias>>
        Callable[[MavaState], ExperimentOutput[MavaState]]
    }
    
    class SebulbaLearnerFn {
        <<type alias>>
        Callable[[MavaState, MavaTransition], Tuple[MavaState, Metrics]]
    }
    
    class ActorApply {
        <<type alias>>
        Callable[[FrozenDict, Observation], Distribution]
    }
    
    class CriticApply {
        <<type alias>>
        Callable[[FrozenDict, Observation], Value]
    }
    
    class RecActorApply {
        <<type alias>>
        Callable[[FrozenDict, HiddenState, RNNObservation], Tuple[HiddenState, Distribution]]
    }
    
    class RecCriticApply {
        <<type alias>>
        Callable[[FrozenDict, HiddenState, RNNObservation], Tuple[HiddenState, Value]]
    }
```

Sources: [mava/types.py:15-168]()

## Distribution Architectures

Mava provides two distribution architectures to optimize for different environment types: Anakin and Sebulba.

```mermaid
graph TB
    subgraph "Anakin Architecture"
        direction LR
        A_Env["JAX Environment"]
        A_Train["JAX Training Pipeline"]
        A_JIT["End-to-End JIT Compilation"]
        A_Parallel["JAX Parallelization\n(pmap/vmap)"]
        
        A_Env --> A_Train
        A_Train --> A_JIT
        A_JIT --> A_Parallel
    end
    
    subgraph "Sebulba Architecture"
        direction LR
        S_Env["Non-JAX Environment"]
        S_Thread["Multi-threaded Data Collection"]
        S_CPU["CPUs for Environment Interaction"]
        S_Accel["Accelerators for Learning"]
        S_Pipeline["Pipeline Communication"]
        
        S_Env --> S_Thread
        S_Thread --> S_CPU
        S_CPU --> S_Accel
        S_Accel --> S_Pipeline
    end
```

### Anakin Architecture

The Anakin architecture is designed for environments implemented in JAX, enabling:
- End-to-end JIT compilation of the full training loop
- Efficient execution on hardware accelerators
- JAX's automatic parallelization through `pmap` and `vmap`

This architecture is optimal when both the environment and learning algorithms can be executed in JAX, providing maximum performance.

### Sebulba Architecture

The Sebulba architecture is designed for environments not implemented in JAX, providing:
- Multi-threaded environment stepping on CPUs
- Transfer of collected transitions to accelerators for learning
- Communication pipeline between CPUs and accelerators

This architecture allows using Mava with a wide range of existing environments not written in JAX while still leveraging accelerators for the learning process.

Sources: [README.md:39-40](), [README.md:86-88]()

## Algorithm Implementation Structure

Mava organizes its algorithm implementations in a structured way, with distinctions based on learning paradigm, network architecture, and distribution architecture.

```mermaid
graph TD
    subgraph "Algorithm Organization"
        direction LR
        ParadigmLevel["Learning Paradigm Level\n(IL, CTDE, Heterogeneous)"]
        AlgLevel["Algorithm Level\n(PPO, SAC, Q-Learning, etc.)"]
        ArchLevel["Network Architecture Level\n(Feedforward, Recurrent)"]
        DistLevel["Distribution Architecture Level\n(Anakin, Sebulba)"]
        
        ParadigmLevel --> AlgLevel
        AlgLevel --> ArchLevel
        ArchLevel --> DistLevel
    end
    
    subgraph "File Structure Example"
        FileStructure["mava/systems/ppo/anakin/ff_ippo.py\n↓\nmava/systems/ppo/anakin/ff_mappo.py\n↓\nmava/systems/ppo/anakin/rec_ippo.py\n↓\nmava/systems/ppo/anakin/rec_mappo.py"]
    end
    
    DistLevel --> FileStructure
```

The algorithm implementations are organized by:
1. **Algorithm family** (PPO, SAC, Q-Learning, MAT, SABLE)
2. **Distribution architecture** (Anakin, Sebulba)
3. **Network architecture** (Feedforward, Recurrent)
4. **Learning paradigm** (Independent Learning, CTDE)

This organization allows researchers to easily locate and modify specific implementations based on their needs.

Sources: [README.md:92-103]()

## System Workflow

The typical workflow of a Mava system follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant Config as Hydra Config
    participant System as MARL System
    participant Env as Environment
    participant Training as Training Loop
    participant Eval as Evaluation

    User->>Config: Set parameters
    Config->>System: Initialize system
    System->>Env: Create environment
    
    loop Training Process
        System->>Training: Run training iterations
        Training->>Env: Collect experiences
        Env->>Training: Return observations/rewards
        Training->>System: Update parameters
        
        alt Evaluation Period
            System->>Eval: Evaluate policy
            Eval->>Env: Run evaluation episodes
            Env->>Eval: Return evaluation metrics
            Eval->>System: Log evaluation results
        end
    end
    
    System->>User: Return trained system
```

1. **Configuration**: Users configure the system using Hydra configuration files or command-line parameters
2. **Initialization**: The system initializes the environment, networks, and other components
3. **Training**: The system runs training iterations, collecting experiences and updating parameters
4. **Evaluation**: Periodically, the system evaluates the current policy and logs metrics
5. **Completion**: The system returns the trained policy and evaluation metrics

Sources: [README.md:64-84]()

## Environment Handling

Mava provides a unified interface for working with various environment types through wrappers that adapt environments to a common API.

```mermaid
graph LR
    subgraph "Environment Creation"
        EnvFactory["Environment Factory\n(make_env.py)"]
        EnvConfig["Environment Configuration"]
        EnvType["Environment Type Detection"]
        
        EnvConfig --> EnvFactory
        EnvFactory --> EnvType
    end
    
    subgraph "Environment Wrappers"
        JumanjiWrapper["JumanjiMarlWrapper"]
        JaxMarlWrapper["JaxMarlWrapper"]
        GymWrapper["GymToJumanji"]
        MatraxWrapper["MatraxWrapper"]
        GigastepWrapper["GigastepWrapper"]
        
        CommonWrappers["Common Wrappers\n(AgentID, AutoReset, etc.)"]
    end
    
    EnvType --> JumanjiWrapper & JaxMarlWrapper & GymWrapper & MatraxWrapper & GigastepWrapper
    
    JumanjiWrapper & JaxMarlWrapper & GymWrapper & MatraxWrapper & GigastepWrapper --> CommonWrappers
    
    CommonWrappers --> MarlEnv["MarlEnv Interface"]
```

The environment handling system includes:
1. An environment factory that creates environments based on configuration
2. Type-specific wrappers that adapt different environment types to a common interface
3. Common wrappers that add functionality like agent ID management and automatic episode resetting
4. A standardized `MarlEnv` interface that all systems interact with

This abstraction allows Mava to support a wide range of environments while providing a consistent interface for algorithm implementations.

Sources: [mava/types.py:35-114](), [README.md:104-117]()

## Configuration System

Mava uses Hydra for configuration management, allowing for flexible experimentation without code modifications.

```mermaid
graph TD
    subgraph "Configuration System"
        BaseConfig["Base Configuration\n(mava/configs/)"]
        EnvConfig["Environment Configs"]
        SystemConfig["System Configs"]
        
        CLI["Command Line Interface"]
        
        BaseConfig --> MergedConfig["Merged Configuration"]
        EnvConfig --> MergedConfig
        SystemConfig --> MergedConfig
        CLI --> MergedConfig
        
        MergedConfig --> System["Mava System"]
    end
```

The configuration system allows:
1. Setting default configurations in YAML files
2. Overriding configurations through command-line arguments
3. Composing configurations from multiple sources
4. Easy experimentation with different parameters

Examples of configuration usage:
```
python mava/systems/ppo/anakin/ff_ippo.py env=lbf
python mava/systems/ff_ippo.py env=rware env/scenario=tiny-4ag
```

Sources: [README.md:64-84](), [mava/configs/system/sable/ff_sable.yaml:1-24](), [mava/configs/system/sable/rec_sable.yaml:1-24]()

## Code Philosophy and Design Principles

Mava's architecture is guided by several design principles:

1. **Simplicity and Clarity**: Implementations are kept simple and clear, organized in single-file systems that are easy to understand and modify.

2. **Research-Friendly**: The codebase is designed for research experimentation, making it easy to modify and extend.

3. **JAX Integration**: The architecture leverages JAX's capabilities for parallelization and optimization to provide high-performance implementations.

4. **Modularity**: Common utilities are created for heavily reused elements (networks, logging, etc.) to improve readability and maintainability.

5. **Hydra Configuration**: The use of Hydra for configuration management allows for flexible experimentation without code modifications.

```mermaid
graph LR
    subgraph "Design Principles"
        Simplicity["Simplicity\nand Clarity"]
        Research["Research-\nFriendly"]
        JAX["JAX\nIntegration"]
        Modularity["Modularity"]
        Config["Hydra\nConfiguration"]
    end
    
    subgraph "Consequences"
        SingleFile["Single-File\nImplementations"]
        EasyModify["Easy to Modify\nand Extend"]
        Parallelization["Efficient\nParallelization"]
        ReusableUtils["Reusable\nUtilities"]
        FlexibleConfig["Flexible\nExperimentation"]
    end
    
    Simplicity --> SingleFile
    Research --> EasyModify
    JAX --> Parallelization
    Modularity --> ReusableUtils
    Config --> FlexibleConfig
```

Sources: [README.md:147-149]()

---

# Page: Core Types

# Core Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mava/types.py](mava/types.py)

</details>



This document provides a detailed overview of the core type system that forms the foundation of Mava. These types define the fundamental data structures and interfaces used throughout the framework for implementing multi-agent reinforcement learning (MARL) algorithms. For information about distribution architectures that use these types, see [Distribution Architectures](#3.2).

## Purpose and Scope

The core types in Mava serve several crucial purposes:
- Define common interfaces for environments
- Establish standard representations for observations, actions, and states
- Provide type definitions for function signatures in the framework
- Create a consistent vocabulary across the codebase

## Basic Type Aliases

Mava defines several basic type aliases that serve as building blocks for more complex types:

| Type Alias | Description | Definition |
|------------|-------------|------------|
| `Action` | Agent actions | `chex.Array` |
| `Value` | Value estimates | `chex.Array` |
| `Done` | Episode termination indicator | `chex.Array` |
| `HiddenState` | Recurrent network state | `chex.Array` |
| `State` | Environment state | `Any` |
| `Metrics` | Performance metrics | `Dict[str, jax.typing.ArrayLike]` |

These type aliases provide semantic meaning to arrays used throughout the codebase and make function signatures more readable and self-documenting.

Sources: [mava/types.py:26-32]()

## Environment Protocol

The `MarlEnv` protocol defines the interface that all multi-agent environments must implement to be compatible with Mava:

```mermaid
classDiagram
    class MarlEnv {
        <<Protocol>>
        +int num_agents
        +int time_limit
        +int action_dim
        +reset(key: PRNGKey) Tuple[State, TimeStep]
        +step(state: State, action: Array) Tuple[State, TimeStep]
        +observation_spec() specs.Spec
        +action_spec() specs.Spec
        +reward_spec() specs.Array
        +discount_spec() specs.BoundedArray
        +unwrapped Any
    }
```

This protocol extends the Jumanji environment API with additional attributes needed for multi-agent scenarios. Key methods include:

- `reset`: Initializes the environment to a starting state
- `step`: Advances the environment by taking actions for all agents
- Various spec properties that describe the shape and bounds of observations, actions, rewards, and discounts

Sources: [mava/types.py:35-114]()

## Observation Types

Mava defines several observation types to handle different requirements for independent and centralized training approaches:

```mermaid
classDiagram
    class Observation {
        +agents_view: Array
        +action_mask: Array
        +step_count: Optional[Array]
    }
    
    class ObservationGlobalState {
        +agents_view: Array
        +action_mask: Array
        +global_state: Array
        +step_count: Optional[Array]
    }
    
    Observation <|-- ObservationGlobalState
    
    class "RNNObservation (TypeAlias)" {
        Tuple[Observation, Done]
    }
    
    class "RNNGlobalObservation (TypeAlias)" {
        Tuple[ObservationGlobalState, Done]
    }
    
    class "MavaObservation (TypeAlias)" {
        Union[Observation, ObservationGlobalState]
    }
    
    Observation --> "RNNObservation (TypeAlias)"
    ObservationGlobalState --> "RNNGlobalObservation (TypeAlias)"
    Observation --> "MavaObservation (TypeAlias)"
    ObservationGlobalState --> "MavaObservation (TypeAlias)"
```

The key observation types are:

- `Observation`: Basic structure containing the agent's view, action mask, and step count
- `ObservationGlobalState`: Extends `Observation` by adding a global state field for centralized training
- Type aliases for RNN-compatible observations and a union type for representing both observation types

Sources: [mava/types.py:116-144]()

## State and Transition Types

Mava uses generic type variables to represent state and transition information:

```mermaid
graph TD
    A["MavaState<br>(TypeVar)"] --> B["ExperimentOutput<br>(NamedTuple)"]
    C["MavaTransition<br>(TypeVar)"] --> D["SebulbaLearnerFn<br>(Callable)"]
    
    B -- "contains" --> A
    B -- "contains" --> E["Metrics<br>(Dict[str, ArrayLike])"]
```

- `MavaState`: A generic type variable representing system state in algorithms
- `MavaTransition`: A generic type variable representing transitions in experience data
- `ExperimentOutput`: A named tuple containing the learner state and metrics from training and evaluation

Sources: [mava/types.py:148-158]()

## Function Types

Mava defines several function type definitions to standardize interfaces across the codebase:

| Function Type | Description | Signature |
|---------------|-------------|-----------|
| `LearnerFn` | Update function for learner | `Callable[[MavaState], ExperimentOutput[MavaState]]` |
| `SebulbaLearnerFn` | Update function in Sebulba architecture | `Callable[[MavaState, MavaTransition], Tuple[MavaState, Metrics]]` |
| `ActorApply` | Policy network application | `Callable[[FrozenDict, Observation], Distribution]` |
| `CriticApply` | Value network application | `Callable[[FrozenDict, Observation], Value]` |
| `RecActorApply` | Recurrent policy network application | `Callable[[FrozenDict, HiddenState, RNNObservation], Tuple[HiddenState, Distribution]]` |
| `RecCriticApply` | Recurrent value network application | `Callable[[FrozenDict, HiddenState, RNNObservation], Tuple[HiddenState, Value]]` |

These function types define the interfaces for policy networks, value networks, and learning algorithms throughout the codebase.

Sources: [mava/types.py:160-168]()

## Type System in Context

The following diagram illustrates how the core types fit into the overall Mava architecture:

```mermaid
flowchart TD
    subgraph "Environment System"
        MarlEnv["MarlEnv Protocol"] --> State["State"]
        MarlEnv --> action["Action"]
        MarlEnv --> obs["Observation Types"]
    end
    
    subgraph "Agent System"
        obs --> networks["Network Functions"]
        networks --> action
        networks --> value["Value"]
    end
    
    subgraph "Learning System"
        LearnerFn["LearnerFn / SebulbaLearnerFn"] --> networks
        transition["MavaTransition"] --> LearnerFn
        LearnerFn --> state_out["MavaState"]
        LearnerFn --> metrics["Metrics"]
    end
    
    subgraph "Experiment System"
        state_out --> experiment["ExperimentOutput"]
        metrics --> experiment
    end
    
    action --> MarlEnv
```

This diagram shows how data flows between the different components of the system, using the core types as the interface between them.

## Relationship to Jumanji

Mava's environment protocol extends the Jumanji environment API, an environment framework built on JAX. The following diagram illustrates this relationship:

```mermaid
graph TD
    subgraph "Jumanji Components"
        J_TimeStep["jumanji.types.TimeStep"]
        J_Specs["jumanji.specs.Spec"]
    end
    
    subgraph "Mava Extensions"
        M_Protocol["MarlEnv Protocol"]
        M_Obs["Observation Types"]
    end
    
    J_TimeStep --> M_Protocol
    J_Specs --> M_Protocol
    M_Protocol --> M_Obs
```

By extending the Jumanji API, Mava ensures compatibility with JAX-based environments while adding multi-agent specific functionality.

Sources: [mava/types.py:35-40]()

## Type Usage Flow

The following diagram illustrates how types flow through a typical Mava system:

```mermaid
sequenceDiagram
    participant Env as MarlEnv
    participant Agent as Agent Network
    participant Buffer as Experience Buffer
    participant Learner as Learner System
    
    Note over Env,Learner: Environment Interaction
    Env->>Env: reset() → State, TimeStep
    Env->>Agent: Observation
    Agent->>Env: Action
    Env->>Env: step(State, Action) → State, TimeStep
    Env->>Buffer: State, Observation, Action, Reward, Done
    
    Note over Env,Learner: Learning Update
    Buffer->>Learner: MavaTransition
    Learner->>Learner: Update networks
    Learner->>Agent: Updated parameters
    
    Note over Env,Learner: Experiment Output
    Learner->>Learner: ExperimentOutput(MavaState, Metrics)
```

This sequence diagram shows how the core types are used during the training loop, from environment interaction to learning updates.

Sources: [mava/types.py:35-168]()

---

# Page: Distribution Architectures

# Distribution Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/integration_tests.yaml](.github/workflows/integration_tests.yaml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [commitlint.config.js](commitlint.config.js)
- [docs/DETAILED_INSTALL.md](docs/DETAILED_INSTALL.md)
- [mava/configs/arch/sebulba.yaml](mava/configs/arch/sebulba.yaml)
- [mava/configs/default/rec_iql_sebulba.yaml](mava/configs/default/rec_iql_sebulba.yaml)
- [mava/configs/system/sable/ff_sable.yaml](mava/configs/system/sable/ff_sable.yaml)
- [mava/configs/system/sable/rec_sable.yaml](mava/configs/system/sable/rec_sable.yaml)
- [mava/evaluator.py](mava/evaluator.py)
- [mava/systems/ppo/anakin/ff_ippo.py](mava/systems/ppo/anakin/ff_ippo.py)
- [mava/systems/ppo/anakin/ff_mappo.py](mava/systems/ppo/anakin/ff_mappo.py)
- [mava/systems/ppo/anakin/rec_ippo.py](mava/systems/ppo/anakin/rec_ippo.py)
- [mava/systems/ppo/anakin/rec_mappo.py](mava/systems/ppo/anakin/rec_mappo.py)
- [mava/systems/ppo/sebulba/ff_ippo.py](mava/systems/ppo/sebulba/ff_ippo.py)
- [mava/systems/q_learning/anakin/rec_iql.py](mava/systems/q_learning/anakin/rec_iql.py)
- [mava/systems/q_learning/anakin/rec_qmix.py](mava/systems/q_learning/anakin/rec_qmix.py)
- [mava/systems/q_learning/types.py](mava/systems/q_learning/types.py)
- [mava/systems/sable/anakin/ff_sable.py](mava/systems/sable/anakin/ff_sable.py)
- [mava/systems/sable/anakin/rec_sable.py](mava/systems/sable/anakin/rec_sable.py)
- [mava/systems/sac/anakin/ff_hasac.py](mava/systems/sac/anakin/ff_hasac.py)
- [mava/systems/sac/anakin/ff_isac.py](mava/systems/sac/anakin/ff_isac.py)
- [mava/systems/sac/anakin/ff_masac.py](mava/systems/sac/anakin/ff_masac.py)
- [mava/utils/config.py](mava/utils/config.py)
- [mava/utils/make_env.py](mava/utils/make_env.py)
- [mava/wrappers/__init__.py](mava/wrappers/__init__.py)
- [mava/wrappers/episode_metrics.py](mava/wrappers/episode_metrics.py)
- [mava/wrappers/gym.py](mava/wrappers/gym.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page explains the two distribution architectures in Mava: Anakin and Sebulba. These architectures determine how multi-agent reinforcement learning (MARL) algorithms are distributed and executed across computing resources. The key distinction is that Anakin is designed for JAX-based environments, enabling end-to-end JIT compilation, while Sebulba is designed for non-JAX environments, allowing hardware accelerators to interact with multiple CPU cores.

## Overview of Distribution Architectures

In Mava, distribution architectures define how agents interact with environments and how parameter updates are computed and applied. The choice of architecture significantly impacts performance and hardware utilization.

```mermaid
graph TB
    subgraph "Mava Distribution Architectures"
        A["Distribution<br>Architecture"] --> Anakin["Anakin Architecture"]
        A --> Sebulba["Sebulba Architecture"]
        
        Anakin --> AE["JAX-based Environments<br>(End-to-end JIT)"]
        Sebulba --> SE["Non-JAX Environments<br>(CPU-Accelerator Pipeline)"]
        
        AE --> AAlgs["IPPO, MAPPO, IQL, QMIX,<br>ISAC, MASAC, MAT, SABLE"]
        SE --> SAlgs["IPPO (more planned)"]
    end
```

Sources: [README.md:38-40](), [mava/utils/make_env.py:267-292]()

## Anakin Architecture

The Anakin architecture is designed for JAX-based environments and enables end-to-end JIT compilation of the entire MARL training loop. This design is inspired by DeepMind's Podracer architecture and optimized for performance on hardware accelerators.

### Key Components and Data Flow

```mermaid
graph TB
    subgraph "Anakin Architecture Components"
        JAXEnv["JAX Environment<br>(Jumanji/JaxMARL/Matrax)"]
        LearnerState["LearnerState<br>(params, opt_state, key, env_state, timestep)"]
        JITLoop["JIT-compiled Training Loop"]
        ParallelExec["Parallelized Execution<br>(vmap/pmap)"]
        
        JAXEnv <--> JITLoop
        LearnerState <--> JITLoop
        JITLoop <--> ParallelExec
        
        subgraph "Update Step"
            EnvStep["_env_step<br>Environment Interaction"]
            Advantage["Advantage Calculation"]
            UpdateEpoch["_update_epoch<br>Network Update"]
        end
        
        JITLoop --> EnvStep --> Advantage --> UpdateEpoch
    end
```

### Implementation Structure

In Anakin, the training process consists of these key components:

1. **Environment Stepping**: JAX-based environments are stepped forward using vectorized functions.
2. **Parameter Updates**: Network parameters are updated using gradient-based optimization.
3. **Parallelization**: Both environment stepping and learning are parallelized using JAX's `vmap` and `pmap`.

All these components are compiled into a single JIT-compiled function, enabling efficient execution on accelerators like GPUs and TPUs.

```mermaid
graph TB
    subgraph "Anakin Code Structure"
        direction LR
        LearnerFn["get_learner_fn"]
        UpdateStep["_update_step"]
        EnvStep["_env_step"]
        UpdateEpoch["_update_epoch"]
        UpdateMinibatch["_update_minibatch"]
        
        LearnerFn --> UpdateStep
        UpdateStep --> EnvStep
        UpdateStep --> UpdateEpoch
        UpdateEpoch --> UpdateMinibatch
    end
    
    subgraph "Execution Flow"
        RunExp["run_experiment"]
        LearnSetup["learner_setup"]
        JITCompile["jax.jit(learner_fn)"]
        Train["for loop calling learner_fn"]
        
        RunExp --> LearnSetup
        LearnSetup --> JITCompile
        JITCompile --> Train
    end
```

Sources: [mava/systems/ppo/anakin/ff_ippo.py:46-314](), [mava/systems/q_learning/anakin/rec_qmix.py:59-231](), [mava/systems/sable/anakin/ff_sable.py:52-321]()

### Environment Compatibility

Anakin works with JAX-based environments:

- **Jumanji**: Robot Warehouse, Level-based Foraging, Connector
- **JaxMARL**: StarCraft Multi-Agent Challenge, Multi-Agent Brax, MPE
- **Matrax**: Matrix games
- **Gigastep**: Gigastep scenarios

Sources: [mava/utils/make_env.py:104-226]()

## Sebulba Architecture

The Sebulba architecture is designed for non-JAX environments. It uses a multi-threaded approach where environment interactions happen on CPU cores while learning happens on hardware accelerators, with a pipeline connecting them.

### Key Components and Data Flow

```mermaid
graph TB
    subgraph "Sebulba Architecture Components"
        NonJAXEnv["Non-JAX Environment<br>(Gymnasium/UoE environments)"]
        
        ActorThreads["Actor Threads<br>(rollout function)"]
        Pipeline["Pipeline<br>(rollout_queue)"]
        LearnerThread["Learner Thread<br>(learner_thread function)"]
        ParamsSource["ParamsSource<br>(parameter sharing)"]
        EvalThread["Main Thread<br>(evaluation/logging)"]
        
        NonJAXEnv <--> ActorThreads
        ActorThreads --> Pipeline
        Pipeline --> LearnerThread
        LearnerThread --> ParamsSource
        ParamsSource --> ActorThreads
        LearnerThread --> EvalThread
    end
```

### Implementation Structure

In Sebulba, the training process is divided into three main components:

1. **Actor Threads**: Multiple threads interact with environments on CPU cores and collect experiences.
2. **Learner Thread**: A separate thread takes experiences from actors, updates network parameters, and shares them back.
3. **Main Thread**: Handles evaluation and logging.

```mermaid
graph TB
    subgraph "Sebulba Code Structure"
        Rollout["rollout function<br>(actor threads)"]
        LearnerThread["learner_thread function"]
        GetLearnerFn["get_learner_step_fn"]
        UpdateStep["_update_step"]
        RunExp["run_experiment"]
        
        Rollout -->|"Collects experience"| Pipeline["Pipeline<br>(rollout_queue)"]
        Pipeline -->|"Provides experience"| LearnerThread
        LearnerThread -->|"Calls"| Learn["learn_fn"]
        GetLearnerFn -->|"Creates"| Learn
        Learn -->|"Calls"| UpdateStep
        LearnerThread -->|"Updates"| ParamsSource["params_source"]
        ParamsSource -->|"Provides params"| Rollout
        RunExp -->|"Creates threads"| Rollout & LearnerThread
        RunExp -->|"Evaluates"| Eval["evaluator"]
    end
```

Sources: [mava/systems/ppo/sebulba/ff_ippo.py:66-159](), [mava/systems/ppo/sebulba/ff_ippo.py:164-369](), [mava/systems/ppo/sebulba/ff_ippo.py:380-417]()

### Environment Compatibility

Sebulba works with non-JAX environments:

- **Gymnasium/Gym**: Standard reinforcement learning environments
- **UoE Environments**: RobotWarehouse, Level-based Foraging
- **SMACLite**: StarCraft Multi-Agent Challenge (non-JAX version)

Sources: [mava/utils/make_env.py:229-264](), [mava/wrappers/gym.py:70-188]()

## Detailed Data Flow Comparison

This diagram illustrates the key differences in data flow between Anakin and Sebulba architectures:

```mermaid
graph TD
    subgraph "Anakin Architecture (Data Flow)"
        A_ENV["JAX Environment"]
        A_PARAMS["Network Parameters"]
        A_JIT["JIT-compiled Function"]
        
        A_ENV -->|"State, Observation"| A_JIT
        A_JIT -->|"Action"| A_ENV
        A_JIT -->|"Update"| A_PARAMS
        A_PARAMS -->|"Read"| A_JIT
    end
    
    subgraph "Sebulba Architecture (Data Flow)"
        S_ENV["Non-JAX Environment"]
        S_ACTOR["Actor Threads"]
        S_QUEUE["Pipeline Queue"]
        S_LEARNER["Learner Thread"]
        S_PARAMS["ParamsSource"]
        
        S_ENV -->|"State, Observation"| S_ACTOR
        S_ACTOR -->|"Action"| S_ENV
        S_ACTOR -->|"Experience"| S_QUEUE
        S_QUEUE -->|"Batched Experience"| S_LEARNER
        S_LEARNER -->|"Updated Parameters"| S_PARAMS
        S_PARAMS -->|"Current Parameters"| S_ACTOR
    end
```

Sources: [mava/evaluator.py:82-321](), [mava/systems/ppo/sebulba/ff_ippo.py:66-159]()

## Hardware Utilization

The two architectures use hardware resources differently:

```mermaid
graph TB
    subgraph "Anakin Hardware Utilization"
        A_ACC["Hardware Accelerator<br>(GPU/TPU)"]
        A_COMP["All Components:<br>Environment, Actor, Learner"]
        
        A_ACC -->|"Runs"| A_COMP
    end
    
    subgraph "Sebulba Hardware Utilization"
        S_CPU["CPU Cores"]
        S_ACC["Hardware Accelerator<br>(GPU/TPU)"]
        S_ENV["Environment<br>Interaction"]
        S_LEARN["Learning<br>Components"]
        
        S_CPU -->|"Runs"| S_ENV
        S_ACC -->|"Runs"| S_LEARN
    end
```

Sources: [mava/systems/ppo/sebulba/ff_ippo.py:532-538](), [README.md:38-40]()

## Algorithm Support

The table below shows algorithm support across both architectures:

| Algorithm | Anakin | Sebulba | Description |
|-----------|--------|---------|-------------|
| FF IPPO | ✅ | ✅ | Feedforward Independent PPO |
| Rec IPPO | ✅ | ❌ | Recurrent Independent PPO |
| FF MAPPO | ✅ | ❌ | Feedforward Multi-Agent PPO |
| Rec MAPPO | ✅ | ❌ | Recurrent Multi-Agent PPO |
| Rec IQL | ✅ | ❌ | Recurrent Independent Q-Learning |
| Rec QMIX | ✅ | ❌ | Recurrent QMIX |
| FF ISAC | ✅ | ❌ | Feedforward Independent SAC |
| FF MASAC | ✅ | ❌ | Feedforward Multi-Agent SAC |
| FF HASAC | ✅ | ❌ | Feedforward Heterogeneous-Agent SAC |
| MAT | ✅ | ❌ | Multi-Agent Transformer |
| FF SABLE | ✅ | ❌ | Feedforward SABLE |
| Rec SABLE | ✅ | ❌ | Recurrent SABLE |

Sources: [README.md:90-103]()

## Configuration

Configuration for both architectures is handled through Hydra. Here are the key configuration parameters for each:

### Anakin Configuration

```yaml
# Anakin configuration (from mava/configs/arch/anakin.yaml)
architecture_name: anakin
num_envs: 32  # number of vectorized environments per device
evaluation_greedy: False  # whether to evaluate greedily
num_eval_episodes: 32  # evaluation episodes per evaluation
num_evaluation: 100  # number of evaluations during training
```

### Sebulba Configuration

```yaml
# Sebulba configuration (from mava/configs/arch/sebulba.yaml)
architecture_name: sebulba
num_envs: 32  # number of environments per thread
n_threads_per_executor: 2  # number of threads per actor device
actor_device_ids: [0]  # ids of actor devices
learner_device_ids: [0]  # ids of learner devices
rollout_queue_size: 5  # size of pipeline queue
```

Sources: [mava/configs/arch/sebulba.yaml:1-26]()

## When to Use Each Architecture

### Use Anakin When:

- Your environment is written in JAX
- You want maximum computational efficiency through end-to-end JIT compilation
- Your hardware setup has powerful accelerators (GPUs/TPUs)
- You need one of the algorithms only implemented for Anakin

### Use Sebulba When:

- Your environment is not written in JAX (e.g., Gym-based environments)
- Your environment is computationally expensive to run
- You have many CPU cores available alongside accelerators
- You want to run many environment instances in parallel on CPUs

Sources: [README.md:38-40](), [mava/utils/make_env.py:267-292]()

## Example Implementation

Here is a comparison of how each architecture is initialized and used:

### Anakin Implementation Pattern

```python
# Create JAX environment
env, eval_env = environments.make(config)

# Get JIT-compiled learner function
learner_fn = get_learner_fn(env, apply_fns, update_fns, config)
learner_fn = jax.pmap(jax.vmap(learner_fn))

# Training loop
for eval_step in range(config.arch.num_evaluation):
    # Run JIT-compiled function
    learner_state, (episode_metrics, loss_info) = learner_fn(learner_state)
    
    # Log and evaluate
    logger.log(episode_metrics, eval_step)
```

### Sebulba Implementation Pattern

```python
# Create non-JAX environment (for rollout threads)
env = environments.make_gym_env(config, config.arch.num_envs)

# Create communication pipeline
pipe = Pipeline(config.arch.rollout_queue_size, learner_sharding)
pipe.start()

# Create parameter source
params_source = ParamsSource(initial_params, actor_device)
params_source.start()

# Start actor threads
for thread_id in range(config.arch.n_threads_per_executor):
    actor = threading.Thread(
        target=rollout,
        args=(key, env, config, pipe, params_source, apply_fns, 
              actor_device, seeds, actors_stop_event),
        name=f"Actor-{actor_device}-{thread_id}",
    )
    actor.start()

# Start learner thread
threading.Thread(
    target=learner_thread,
    args=(learn, learner_state, config, eval_queue, pipe, params_sources),
    name="Learner",
).start()

# Main thread handles evaluation and logging
for eval_step in range(config.arch.num_evaluation):
    episode_metrics, train_metrics, learner_state, time_metrics = eval_queue.get()
    logger.log(episode_metrics, train_metrics, eval_step)
```

Sources: [mava/systems/ppo/anakin/ff_ippo.py:458-591](), [mava/systems/ppo/sebulba/ff_ippo.py:527-670]()

## Conclusion

Both Anakin and Sebulba provide effective distribution architectures for MARL algorithms, but they are designed for different environment types and hardware configurations. Anakin offers optimal performance for JAX-based environments through end-to-end JIT compilation, while Sebulba provides a flexible pipeline architecture for non-JAX environments, leveraging both CPU cores and hardware accelerators efficiently.

Understanding these architectures helps researchers choose the appropriate setup for their specific MARL experiments and hardware resources.

Sources: [README.md:38-40](), [mava/utils/make_env.py:267-292](), [mava/evaluator.py:82-321](), [mava/systems/ppo/sebulba/ff_ippo.py:66-159]()

---

# Page: Environments

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mava/configs/arch/sebulba.yaml](mava/configs/arch/sebulba.yaml)
- [mava/configs/default/rec_iql_sebulba.yaml](mava/configs/default/rec_iql_sebulba.yaml)
- [mava/configs/env/connector.yaml](mava/configs/env/connector.yaml)
- [mava/configs/env/lbf.yaml](mava/configs/env/lbf.yaml)
- [mava/configs/env/mabrax.yaml](mava/configs/env/mabrax.yaml)
- [mava/configs/env/matrax.yaml](mava/configs/env/matrax.yaml)
- [mava/configs/env/rware.yaml](mava/configs/env/rware.yaml)
- [mava/configs/env/smax.yaml](mava/configs/env/smax.yaml)
- [mava/configs/env/vector-connector.yaml](mava/configs/env/vector-connector.yaml)
- [mava/evaluator.py](mava/evaluator.py)
- [mava/systems/ppo/sebulba/ff_ippo.py](mava/systems/ppo/sebulba/ff_ippo.py)
- [mava/utils/config.py](mava/utils/config.py)
- [mava/utils/make_env.py](mava/utils/make_env.py)
- [mava/wrappers/__init__.py](mava/wrappers/__init__.py)
- [mava/wrappers/episode_metrics.py](mava/wrappers/episode_metrics.py)
- [mava/wrappers/gigastep.py](mava/wrappers/gigastep.py)
- [mava/wrappers/gym.py](mava/wrappers/gym.py)
- [mava/wrappers/jaxmarl.py](mava/wrappers/jaxmarl.py)
- [mava/wrappers/jumanji.py](mava/wrappers/jumanji.py)
- [mava/wrappers/matrax.py](mava/wrappers/matrax.py)
- [mava/wrappers/observation.py](mava/wrappers/observation.py)

</details>



This page documents the environment handling system in Mava, which provides a unified interface for creating and interacting with multi-agent reinforcement learning (MARL) environments across different frameworks. The environment system standardizes how environments are created, wrapped, and used within both the Anakin and Sebulba distribution architectures. For information about these distribution architectures, see [Distribution Architectures](#3.2).

## Environment Creation System

Mava centralizes environment creation through a single entry point while supporting multiple environment frameworks. This design allows algorithms to work with diverse environments through a consistent interface.

### Environment Creation Flow

```mermaid
graph TD
    subgraph "Environment Creation Process"
        Config["Configuration\n(DictConfig)"]
        MakeEnv["make(config, add_global_state)"]
        EnvType{"Environment Type?"}
        
        MakeJumanji["make_jumanji_env"]
        MakeJaxMarl["make_jaxmarl_env"]
        MakeMatrax["make_matrax_env"]
        MakeGigastep["make_gigastep_env"]
        MakeGym["make_gym_env"]
        
        AddWrappers["add_extra_wrappers\n(AgentID, AutoReset, RecordMetrics)"]
        
        EnvPair["train_env, eval_env"]
    end
    
    Config --> MakeEnv
    MakeEnv --> EnvType
    
    EnvType -->|"Jumanji"| MakeJumanji
    EnvType -->|"JaxMarl"| MakeJaxMarl
    EnvType -->|"Matrax"| MakeMatrax
    EnvType -->|"Gigastep"| MakeGigastep
    EnvType -->|"Gym"| MakeGym
    
    MakeJumanji --> AddWrappers
    MakeJaxMarl --> AddWrappers
    MakeMatrax --> AddWrappers
    MakeGigastep --> AddWrappers
    MakeGym --> EnvPair
    
    AddWrappers --> EnvPair
```

Sources: 
- [mava/utils/make_env.py:267-292]()

The main entry point for environment creation is the `make()` function which examines the configuration to determine which environment-specific factory function to call. Based on the environment type specified in the configuration, it delegates to one of several environment-specific factory functions:

1. `make_jumanji_env()` - For Jumanji environments
2. `make_jaxmarl_env()` - For JaxMarl environments
3. `make_matrax_env()` - For Matrax environments
4. `make_gigastep_env()` - For Gigastep environments
5. `make_gym_env()` - For Gymnasium (Gym) environments

Each factory function creates and configures the environment, applies appropriate wrappers, and returns a pair of environments for training and evaluation.

### Environment Registry

```mermaid
graph TD
    subgraph "Environment Registries"
        JumanjiReg["_jumanji_registry"]
        MatraxReg["_matrax_registry"]
        JaxMarlReg["_jaxmarl_registry"] 
        GigastepReg["_gigastep_registry"]
        GymReg["_gym_registry"]
    end
    
    subgraph "Jumanji Mappings"
        JumanjiReg --- RW["RobotWarehouse → RwareWrapper"]
        JumanjiReg --- LBF["LevelBasedForaging → LbfWrapper"]
        JumanjiReg --- Con["Connector → ConnectorWrapper"]
        JumanjiReg --- VCon["VectorConnector → VectorConnectorWrapper"]
        JumanjiReg --- Clean["Cleaner → CleanerWrapper"]
    end
    
    subgraph "JaxMarl Mappings"
        JaxMarlReg --- Smax["Smax → SmaxWrapper"]
        JaxMarlReg --- MaBrax["MaBrax → MabraxWrapper"]
        JaxMarlReg --- MPE["MPE → MPEWrapper"]
    end
    
    subgraph "Other Mappings"
        MatraxReg --- MT["Matrax → MatraxWrapper"]
        GigastepReg --- GS["Gigastep → GigastepWrapper"]
        GymReg --- GymUoe["RobotWarehouse/LevelBasedForaging → UoeWrapper"]
        GymReg --- SMAC["SMACLite → SmacWrapper"]
    end
```

Sources:
- [mava/utils/make_env.py:64-84]()

Mava uses registry dictionaries to map environment names to their corresponding wrapper classes and, in some cases, generator classes. These registries enable the system to select the appropriate environment implementation based on the configuration.

## Common Environment Interface

All environments in Mava conform to a unified interface, allowing algorithms to be environment-agnostic.

### Interface Structure

```mermaid
classDiagram
    class MarlEnv {
        +reset(key: PRNGKey) Tuple[State, TimeStep]
        +step(state: State, action: Array) Tuple[State, TimeStep]
        +observation_spec() specs.Spec
        +action_spec() specs.Spec
        +reward_spec() specs.Array
        +discount_spec() specs.BoundedArray
        +num_agents int
        +time_limit int
        +action_dim int
    }
    
    class Observation {
        +agents_view Array
        +action_mask Array
        +step_count Array
    }
    
    class ObservationGlobalState {
        +agents_view Array
        +action_mask Array
        +step_count Array
        +global_state Array
    }
    
    class TimeStep {
        +step_type StepType
        +reward Array
        +discount Array
        +observation Observation|ObservationGlobalState
        +extras Dict
    }
    
    MarlEnv -- TimeStep
    TimeStep -- Observation
    TimeStep -- ObservationGlobalState
```

Sources:
- [mava/wrappers/jumanji.py:49-134]()
- [mava/wrappers/jaxmarl.py:164-334]()

The environment interface consists of core methods:

1. `reset(key)`: Resets the environment to an initial state using the provided random key
2. `step(state, action)`: Advances the environment by one step given the current state and an action
3. `observation_spec()`: Returns the specification for observations
4. `action_spec()`: Returns the specification for actions
5. `reward_spec()`: Returns the specification for rewards
6. `discount_spec()`: Returns the specification for discounts

These methods operate on standardized data structures:

- `State`: Environment-specific state information
- `TimeStep`: Contains step information (observation, reward, discount, step type, extras)
- `Observation`: Contains agent-specific views, action masks, and step counts
- `ObservationGlobalState`: Extends `Observation` with global state information

### Global State

Many MARL algorithms use global state information that is shared across agents. Mava supports this through the `add_global_state` parameter in environment creation:

```python
train_env, eval_env = make_env.make(config, add_global_state=True)
```

When global state is enabled, observations include an additional `global_state` field accessible to all agents. This field typically contains information that would not be available to individual agents in a decentralized execution setting but can be used during centralized training.

Sources:
- [mava/wrappers/jumanji.py:61-97]()
- [mava/wrappers/jaxmarl.py:241-255]()

## Environment Wrappers

Mava uses the wrapper pattern to modify environment behavior or add functionality. Wrappers are arranged in a chain, with each wrapper building on the functionality of the previous one.

### Wrapper Architecture

```mermaid
graph TD
    subgraph "Environment-Specific Base Wrappers"
        JumanjiWrapper["JumanjiMarlWrapper"]
        JaxMarlWrapper["JaxMarlWrapper"]
        GymWrapper["UoeWrapper/SmacWrapper"]
        MatraxWrapper["MatraxWrapper"]
        GigastepWrapper["GigastepWrapper"]
    end
    
    subgraph "Environment-Specific Implementations"
        JumanjiWrapper --> RW["RwareWrapper"]
        JumanjiWrapper --> LBF["LbfWrapper"]
        JumanjiWrapper --> Con["ConnectorWrapper"]
        JumanjiWrapper --> VCon["VectorConnectorWrapper"]
        JumanjiWrapper --> Cln["CleanerWrapper"]
        
        JaxMarlWrapper --> SMX["SmaxWrapper"]
        JaxMarlWrapper --> MBX["MabraxWrapper"]
        JaxMarlWrapper --> MPE["MPEWrapper"]
    end
    
    subgraph "Core Wrappers"
        AgentID["AgentIDWrapper\nAdds agent IDs to observations"]
        AutoReset["AutoResetWrapper\nAutomatically resets environment"]
        RecordMetrics["RecordEpisodeMetrics\nTracks returns and episodes"]
    end
    
    RW & LBF & Con & VCon & Cln & SMX & MBX & MPE & GymWrapper & MatraxWrapper & GigastepWrapper --> AgentID
    AgentID --> AutoReset
    AutoReset --> RecordMetrics
```

Sources:
- [mava/wrappers/__init__.py:1-37]()
- [mava/utils/make_env.py:87-101]()

### Core Wrappers

1. **AgentIDWrapper**: Adds a one-hot encoded agent ID to each agent's observation, facilitating learning in environments where agent identity is important.
   - Source: [mava/wrappers/observation.py:27-84]()

2. **AutoResetWrapper**: Automatically resets the environment when an episode terminates, simplifying training loops.

3. **RecordEpisodeMetrics**: Tracks and records metrics like episode returns and lengths for evaluation and logging.
   - Source: [mava/wrappers/episode_metrics.py:47-112]()

### Environment-Specific Wrappers

Each environment type has one or more dedicated wrappers that adapt it to the common Mava interface:

1. **Jumanji Wrappers**: Adapt Jumanji environments (RobotWarehouse, LevelBasedForaging, Connector, Cleaner)
   - Source: [mava/wrappers/jumanji.py:137-605]()

2. **JaxMarl Wrappers**: Adapt JaxMarl environments (SMAX, MaBrax, MPE)
   - Source: [mava/wrappers/jaxmarl.py:337-450]()

3. **Gym Wrappers**: Adapt Gymnasium environments (UoeWrapper, SmacWrapper)
   - Source: [mava/wrappers/gym.py:70-183]()

4. **Matrax Wrapper**: Adapts Matrax matrix game environments
   - Source: [mava/wrappers/matrax.py:29-102]()

5. **Gigastep Wrapper**: Adapts Gigastep physics-based environments
   - Source: [mava/wrappers/gigastep.py:46-311]()

## Supported Environment Types

Mava supports a diverse set of MARL environments, each with different characteristics and use cases.

### Environment Comparison

| Environment Type | Implementation | JAX-Native | Distribution Architecture | Key Features |
|------------------|----------------|------------|---------------------------|--------------|
| Jumanji          | JAX            | Yes        | Anakin                    | Grid-based environments |
| JaxMarl          | JAX            | Yes        | Anakin                    | Various environment types |
| Gymnasium        | Python         | No         | Sebulba                   | Compatibility with Python envs |
| Matrax           | JAX            | Yes        | Anakin                    | Matrix game environments |
| Gigastep         | JAX            | Yes        | Anakin                    | Physics-based team combat |

Sources:
- [mava/utils/make_env.py:104-264]()

### Jumanji Environments

Jumanji provides JAX-native grid-based MARL environments:

- **RobotWarehouse**: Agents navigate a warehouse to deliver items to designated locations
- **LevelBasedForaging**: Agents collect food items with varying level requirements, encouraging cooperation
- **Connector**: Agents build paths to connect their assigned targets
- **Cleaner**: Agents clean dirty cells in a grid

Sources:
- [mava/wrappers/jumanji.py:137-605]()
- [mava/configs/env/connector.yaml:1-25]()
- [mava/configs/env/lbf.yaml:1-25]()

### JaxMarl Environments

JaxMarl provides JAX implementations of popular MARL environments:

- **SMAX**: JAX implementation of StarCraft Multi-Agent Challenge (SMAC)
- **MaBrax**: Multi-agent extensions of Brax physics-based environments
- **MPE**: Multi-Particle Environment tasks

Sources:
- [mava/wrappers/jaxmarl.py:337-450]()
- [mava/configs/env/smax.yaml:1-27]()
- [mava/configs/env/mabrax.yaml:1-26]()

### Gymnasium (Gym) Environments

Mava supports Python-based environments from the Gymnasium ecosystem:

- **RobotWarehouse and LevelBasedForaging**: University of Edinburgh implementations
- **SMACLite**: Python implementation of StarCraft Multi-Agent Challenge

Sources:
- [mava/wrappers/gym.py:70-183]()
- [mava/configs/env/rware.yaml:1-21]()

### Matrax Environments

Matrax provides JAX-native matrix game environments:

- **Penalty, Climbing, Conflict, NoConflict**: Different payoff structures to test coordination

Sources:
- [mava/wrappers/matrax.py:29-102]()
- [mava/configs/env/matrax.yaml:1-36]()

### Gigastep Environments

Gigastep is a JAX-native physics-based environment:

- Fast multi-agent team combat simulation with various team configurations

Sources:
- [mava/wrappers/gigastep.py:46-311]()

## Environment Configuration

Mava uses Hydra for configuration management, with YAML files defining environment parameters.

### Configuration Structure

```mermaid
graph TD
    subgraph "Environment Configuration"
        EnvConfig["env: EnvironmentConfig"]
        EnvName["env_name: String\n(Environment type)"]
        ScenarioConfig["scenario: ScenarioConfig\n(Environment variant)"]
        EvalMetric["eval_metric: String\n(Metric for evaluation)"]
        ImplicitAgentID["implicit_agent_id: Boolean\n(Whether to add agent IDs)"]
        LogWinRate["log_win_rate: Boolean\n(Whether to log win rate)"]
        EnvKwargs["kwargs: Dict\n(Additional parameters)"]
    end
    
    EnvConfig --> EnvName
    EnvConfig --> ScenarioConfig
    EnvConfig --> EvalMetric
    EnvConfig --> ImplicitAgentID
    EnvConfig --> LogWinRate
    EnvConfig --> EnvKwargs
    
    ScenarioConfig --> ScenarioName["name: String"]
    ScenarioConfig --> TaskName["task_name: String"]
    ScenarioConfig --> TaskConfig["task_config: Dict"]
    ScenarioConfig --> EnvKwargs2["env_kwargs: Dict"]
```

Sources:
- [mava/configs/env/connector.yaml:1-25]()
- [mava/configs/env/lbf.yaml:1-25]()
- [mava/configs/env/smax.yaml:1-27]()
- [mava/configs/env/mabrax.yaml:1-26]()
- [mava/configs/env/vector-connector.yaml:1-25]()

Key configuration fields:

- `env_name`: Specifies the environment type (e.g., "Connector", "LevelBasedForaging")
- `scenario`: Defines the specific variant or task
- `eval_metric`: Specifies which metric to use for evaluation (e.g., "episode_return", "win_rate")
- `implicit_agent_id`: Whether the environment already encodes agent IDs in observations
- `log_win_rate`: Whether to track and log win rate metrics
- `kwargs`: Additional environment-specific parameters

## Integration with Distribution Architectures

Mava integrates environments with two distribution architectures depending on whether they are JAX-native.

### Anakin (JAX Environments)

Anakin is used for JAX-native environments (Jumanji, JaxMarl, Matrax, Gigastep) and enables:
- End-to-end JIT compilation
- Efficient parallelization via JAX's pmap/vmap
- Direct environment vectorization

### Sebulba (Non-JAX Environments)

Sebulba is used for non-JAX environments (Gymnasium) and provides:

```mermaid
graph TD
    subgraph "Sebulba Environment Flow"
        EnvThreads["Environment Threads (CPU)"]
        RolloutQueue["Rollout Queue (Pipeline)"]
        Learner["Learner (GPU/TPU)"]
        ParamsSource["Parameter Source"]
    end
    
    EnvThreads -->|"Experience Collection"| RolloutQueue
    RolloutQueue -->|"Batch Experiences"| Learner
    Learner -->|"Update Parameters"| ParamsSource
    ParamsSource -->|"Updated Policy"| EnvThreads
```

In Sebulba:
1. Environment interactions run in separate CPU threads
2. Experiences are collected and sent to the learner via a queue
3. The learner, running on accelerator hardware, processes batches of experiences
4. Updated policy parameters are shared back to the environment threads

Sources:
- [mava/systems/ppo/sebulba/ff_ippo.py:66-160]()
- [mava/configs/arch/sebulba.yaml:1-26]()

## Environment Creation and Usage

### Creating Environments

Environments are created using the `make` function in `mava/utils/make_env.py`:

```python
from mava.utils import make_env
from omegaconf import DictConfig

# Configuration loaded via Hydra
config = DictConfig(...)

# Create training and evaluation environments
train_env, eval_env = make_env.make(config, add_global_state=False)
```

Sources:
- [mava/utils/make_env.py:267-292]()

### Environment in Training Loop

The basic pattern for using environments in a training loop:

```python
# Reset the environment
state, timestep = train_env.reset(key)

# Interaction loop
for _ in range(num_steps):
    # Get action from policy
    action = policy(timestep.observation)
    
    # Step the environment
    state, timestep = train_env.step(state, action)
    
    # Process the timestep (store in buffer, update policy, etc.)
    process_timestep(timestep)
```

Sources:
- [mava/systems/ppo/sebulba/ff_ippo.py:66-160]()

### Environment in Evaluation

Environments are used with an evaluator function to assess policy performance:

```python
# Create an evaluator with the environment
evaluator = get_eval_fn(env, act_fn, config, np_rng, absolute_metric=False)

# Evaluate the policy
metrics = evaluator(params, key, init_act_state)
```

The evaluator runs the policy for multiple episodes and collects metrics such as:
- Episode return
- Episode length
- Win rate (for supported environments)
- Steps per second (execution speed)

Sources:
- [mava/evaluator.py:82-170]()

---

# Page: Environment Creation

# Environment Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mava/configs/arch/sebulba.yaml](mava/configs/arch/sebulba.yaml)
- [mava/configs/default/rec_iql_sebulba.yaml](mava/configs/default/rec_iql_sebulba.yaml)
- [mava/evaluator.py](mava/evaluator.py)
- [mava/systems/ppo/sebulba/ff_ippo.py](mava/systems/ppo/sebulba/ff_ippo.py)
- [mava/utils/config.py](mava/utils/config.py)
- [mava/utils/make_env.py](mava/utils/make_env.py)
- [mava/wrappers/__init__.py](mava/wrappers/__init__.py)
- [mava/wrappers/episode_metrics.py](mava/wrappers/episode_metrics.py)
- [mava/wrappers/gym.py](mava/wrappers/gym.py)

</details>



## Purpose and Scope

This document explains how environments are created and configured in Mava. It covers the environment creation workflow, supported environment types, wrappers, and configuration options. For information about specific environment wrappers, see [Environment Wrappers](#4.2). For details on the different environments that Mava supports, see [Supported Environments](#4.3).

## Environment Creation Workflow

The environment creation system in Mava provides a unified interface for creating and interacting with different types of multi-agent reinforcement learning environments. The main entry point is the `make` function in [mava/utils/make_env.py:267-292](), which returns a pair of environments for training and evaluation.

```mermaid
graph TD
    Config["Configuration\nDictConfig"]
    Make["make(config, add_global_state)"]
    Dispatch{"env_name in\nwhich registry?"}
    JumanjiMake["make_jumanji_env()"]
    JaxMarlMake["make_jaxmarl_env()"]
    MatraxMake["make_matrax_env()"]
    GigastepMake["make_gigastep_env()"]
    Error["ValueError:\nUnsupported environment"]
    BaseEnv["Create base environment"]
    EnvWrap["Apply environment-specific wrapper"]
    CommonWrap["add_extra_wrappers()"]
    Return["Return (train_env, eval_env)"]
    
    Config --> Make
    Make --> Dispatch
    
    Dispatch -->|"_jumanji_registry"| JumanjiMake
    Dispatch -->|"_jaxmarl_registry"| JaxMarlMake
    Dispatch -->|"_matrax_registry"| MatraxMake
    Dispatch -->|"_gigastep_registry"| GigastepMake
    Dispatch -->|"None"| Error
    
    JumanjiMake & JaxMarlMake & MatraxMake & GigastepMake --> BaseEnv
    BaseEnv --> EnvWrap
    EnvWrap --> CommonWrap
    CommonWrap --> Return
```

Sources: [mava/utils/make_env.py:267-292]()

## Environment Type Registry System

Mava uses registry dictionaries defined in [mava/utils/make_env.py:64-77]() to map environment names to their corresponding wrappers and generators. Each registry is associated with a specific creation function:

```mermaid
graph TD
    subgraph "Registry Dictionaries"
        jumanji_registry["_jumanji_registry\nmava/utils/make_env.py:64-73"]
        jaxmarl_registry["_jaxmarl_registry\nmava/utils/make_env.py:77"]
        matrax_registry["_matrax_registry\nmava/utils/make_env.py:76"]
        gigastep_registry["_gigastep_registry\nmava/utils/make_env.py:78"]
        gym_registry["_gym_registry\nmava/utils/make_env.py:80-84"]
    end
    
    subgraph "Environment Creator Functions"
        make_jumanji["make_jumanji_env()\nmava/utils/make_env.py:104-132"]
        make_jaxmarl["make_jaxmarl_env()\nmava/utils/make_env.py:135-168"]
        make_matrax["make_matrax_env()\nmava/utils/make_env.py:171-197"]
        make_gigastep["make_gigastep_env()\nmava/utils/make_env.py:200-226"]
        make_gym["make_gym_env()\nmava/utils/make_env.py:229-264"]
    end
    
    subgraph "Base Environment Libraries"
        jumanji["jumanji.make()"]
        jaxmarl["jaxmarl.make()"]
        matrax["matrax.make()"]
        gigastep["ScenarioBuilder.make()"]
        gym["gymnasium.make()"]
    end
    
    jumanji_registry --> make_jumanji --> jumanji
    jaxmarl_registry --> make_jaxmarl --> jaxmarl
    matrax_registry --> make_matrax --> matrax
    gigastep_registry --> make_gigastep --> gigastep
    gym_registry --> make_gym --> gym
```

Sources: [mava/utils/make_env.py:64-84](), [mava/utils/make_env.py:104-264]()

## Supported Environment Types

Mava supports five categories of environments, each with its own creation function and associated wrappers:

### Jumanji Environments

Created using `make_jumanji_env` [mava/utils/make_env.py:104-132]():

| Environment | Wrapper | Generator |
|-------------|---------|-----------|
| RobotWarehouse | RwareWrapper | RwareRandomGenerator |
| LevelBasedForaging | LbfWrapper | LbfRandomGenerator |
| Connector | ConnectorWrapper | ConnectorRandomGenerator |
| VectorConnector | VectorConnectorWrapper | ConnectorRandomGenerator |
| Cleaner | CleanerWrapper | CleanerRandomGenerator |

### JaxMarl Environments

Created using `make_jaxmarl_env` [mava/utils/make_env.py:135-168]():

| Environment | Wrapper |
|-------------|---------|
| Smax | SmaxWrapper |
| MaBrax | MabraxWrapper |
| MPE | MPEWrapper |

### Matrax Environments

Created using `make_matrax_env` [mava/utils/make_env.py:171-197]():

| Environment | Wrapper |
|-------------|---------|
| Matrax | MatraxWrapper |

### Gigastep Environments

Created using `make_gigastep_env` [mava/utils/make_env.py:200-226]():

| Environment | Wrapper |
|-------------|---------|
| Gigastep | GigastepWrapper |

### Gym Environments

Created using `make_gym_env` [mava/utils/make_env.py:229-264]():

| Environment | Wrapper |
|-------------|---------|
| RobotWarehouse | UoeWrapper |
| LevelBasedForaging | UoeWrapper |
| SMACLite | SmacWrapper |

Sources: [mava/utils/make_env.py:104-264](), [mava/wrappers/__init__.py:16-36]()

## Common Wrappers

After environment-specific wrapping, common wrappers are applied in the `add_extra_wrappers` function [mava/utils/make_env.py:87-101]():

```mermaid
graph LR
    subgraph "add_extra_wrappers() Flow"
        Input["train_env, eval_env, config"]
        CheckAgentID{"config.system.add_agent_id\n& ~config.env.implicit_agent_id?"}
        AddAgentID["AgentIDWrapper()"]
        AddAutoReset["AutoResetWrapper()"]
        AddRecordMetrics["RecordEpisodeMetrics()"]
        Output["Return wrapped envs"]
    end
    
    Input --> CheckAgentID
    CheckAgentID -->|"Yes"| AddAgentID
    CheckAgentID -->|"No"| AddAutoReset
    AddAgentID --> AddAutoReset
    AddAutoReset --> AddRecordMetrics
    AddRecordMetrics --> Output
```

Common wrappers include:

1. **AgentIDWrapper**: Adds agent IDs to observations when `config.system.add_agent_id` is True and `config.env.implicit_agent_id` is False.
2. **AutoResetWrapper**: Automatically resets environments when episodes end.
3. **RecordEpisodeMetrics**: Records metrics like episode return and length.

Sources: [mava/utils/make_env.py:87-101](), [mava/wrappers/episode_metrics.py:47-112]()

## Detailed Environment Creation Process

Let's examine how Jumanji environments are created as an example:

```mermaid
graph TD
    subgraph "make_jumanji_env() Process"
        Config["Config with env.env_name,\nenv.scenario, etc."]
        GetRegistry["Get generator & wrapper\nfrom _jumanji_registry"]
        CreateGenerator["Create generator\nwith task_config"]
        MergeConfig["Merge env.kwargs\nwith env.scenario.env_kwargs"]
        CreateEnv["Create environments\nwith jumanji.make()"]
        WrapEnv["Apply environment-specific\nwrapper"]
        AddCommonWrappers["Call add_extra_wrappers()"]
        Return["Return (train_env, eval_env)"]
    end
    
    Config --> GetRegistry
    GetRegistry --> CreateGenerator
    Config --> MergeConfig
    CreateGenerator --> CreateEnv
    MergeConfig --> CreateEnv
    CreateEnv --> WrapEnv
    WrapEnv --> AddCommonWrappers
    AddCommonWrappers --> Return
```

Sources: [mava/utils/make_env.py:104-132]()

## Global State Parameter

The `make` function accepts an `add_global_state` parameter that, when True, adds global state information to observations. This is useful for centralized training approaches like QMIX or MAPPO that require access to global information during training but not during execution.

This parameter is passed to environment-specific wrappers, which then add global state to the observation space. In Gym environments, this is done in the `UoeWrapper.reset` and `UoeWrapper.step` methods [mava/wrappers/gym.py:119-151]().

Sources: [mava/utils/make_env.py:267](), [mava/wrappers/gym.py:79-92](), [mava/wrappers/gym.py:119-151]()

## Configuration Parameters

Environment creation is driven by configuration. Here are the key parameters and their hierarchy:

```mermaid
graph TD
    env["env"]
    env_name["env_name"]
    scenario["scenario"]
    name["name"]
    task_config["task_config"]
    env_kwargs["env_kwargs"]
    kwargs["kwargs"]
    implicit_agent_id["implicit_agent_id"]
    system["system"]
    add_agent_id["add_agent_id"]
    
    env --> env_name
    env --> scenario
    env --> kwargs
    env --> implicit_agent_id
    scenario --> name
    scenario --> task_config
    scenario --> env_kwargs
    system --> add_agent_id
```

| Parameter | Description | Example |
|-----------|-------------|---------|
| `env.env_name` | Name of the environment | "RobotWarehouse" |
| `env.scenario.name` | Specific scenario name | "rware-tiny-4ag-v1" |
| `env.scenario.task_config` | Task-specific parameters | {"num_agents": 4} |
| `env.scenario.env_kwargs` | Environment-specific parameters | {"max_steps": 500} |
| `env.kwargs` | General parameters for all envs | {"seed": 42} |
| `env.implicit_agent_id` | Whether env already has agent IDs | False |
| `system.add_agent_id` | Whether to add agent IDs | True |

Sources: [mava/utils/make_env.py:104-264](), [mava/configs/arch/sebulba.yaml:1-26]()

## Usage in Mava's Architecture

The environment creation system serves both Anakin and Sebulba architectures:

```mermaid
graph TD
    make["make() Function\nmava/utils/make_env.py:267-292"]
    
    subgraph "Anakin Architecture (JAX Environments)"
        AnakinEnv["JAX-Accelerated Environment"]
        JITStep["JIT-Compiled env.step()"]
        PMapped["P-mapped across devices"]
    end
    
    subgraph "Sebulba Architecture (Non-JAX Environments)"
        SebulbaEnv["CPU Environment\nGymToJumanji Wrapper"]
        ThreadedRollout["Multi-threaded Rollout\nmava/systems/ppo/sebulba/ff_ippo.py:66-162"]
        AcceleratorUpdate["Accelerator for Updates\nmava/systems/ppo/sebulba/ff_ippo.py:164-370"]
    end
    
    make -->|"JAX Environments"| AnakinEnv
    make -->|"Non-JAX Environments"| SebulbaEnv
    
    AnakinEnv --> JITStep --> PMapped
    SebulbaEnv --> ThreadedRollout --> AcceleratorUpdate
```

### In Training

In the Sebulba architecture, environments for training are created in the `rollout` function [mava/systems/ppo/sebulba/ff_ippo.py:66-162]() using `environments.make_gym_env(config, config.arch.num_envs)`.

### In Evaluation

Evaluation environments are created through the `get_eval_fn` [mava/evaluator.py:82-171]() or `get_sebulba_eval_fn` [mava/evaluator.py:211-320]() functions, which also handle the evaluation logic.

Sources: [mava/systems/ppo/sebulba/ff_ippo.py:66-162](), [mava/evaluator.py:82-171](), [mava/evaluator.py:211-320]()

## Converting Between Environment APIs

For non-JAX environments like Gym, Mava uses the `GymToJumanji` wrapper [mava/wrappers/gym.py:273-362]() to convert from the Gym API to the Jumanji API. This allows Mava to provide a consistent interface across all environment types.

```mermaid
graph TD
    gymenv["gymnasium.vector.VectorEnv"]
    gymtojumanji["GymToJumanji\nmava/wrappers/gym.py:273-362"]
    marlenv["MarlEnv (Jumanji-compatible)"]
    
    gymenv --> gymtojumanji --> marlenv
    
    subgraph "GymToJumanji Methods"
        reset["reset(seed=None, options=None)"]
        step["step(action)"]
        format_obs["_format_observation(obs, action_mask, step_count, global_obs)"]
        create_ts["_create_timestep(obs, step_type, terminated, rewards, info)"]
    end
    
    gymtojumanji --> reset
    gymtojumanji --> step
    step --> format_obs
    step --> create_ts
    reset --> format_obs
    reset --> create_ts
```

Sources: [mava/wrappers/gym.py:273-362]()

## Configuring Environment Creation

Environment creation is typically configured through Hydra config files. Here's an example configuration structure for a Level-Based Foraging environment:

```mermaid
graph TD
    config["Hydra Config"]
    env["env"]
    env_name["env_name: LevelBasedForaging"]
    scenario["scenario"]
    name["name: lbf-8x8-2p-2f"]
    task_config["task_config: {num_agents: 2, ...}"]
    kwargs["kwargs: {max_steps: 500, ...}"]
    system["system"]
    add_agent_id["add_agent_id: true"]
    
    config --> env
    config --> system
    env --> env_name
    env --> scenario
    env --> kwargs
    scenario --> name
    scenario --> task_config
    system --> add_agent_id
```

This configuration would be loaded by Hydra and passed to the `make` function in a training script like [mava/systems/ppo/sebulba/ff_ippo.py:527-690]().

Sources: [mava/configs/default/rec_iql_sebulba.yaml:1-12]()

## Environment Creation and Total Timesteps

The environment creation system is also tied to the calculation of total timesteps in `check_total_timesteps` [mava/utils/config.py:47-81](). This function calculates the total number of timesteps based on the architecture, number of updates, rollout length, batch size, and number of environments.

Sources: [mava/utils/config.py:47-81]()

## Summary

The environment creation system in Mava provides a flexible and consistent interface for working with different types of multi-agent environments. By abstracting away the differences between environment implementations, it allows algorithms to be written once and applied to many different environments.

The core components are:
1. The `make` function as the main entry point
2. Environment-specific creation functions for different environment types
3. Registry dictionaries mapping environment names to wrappers and generators
4. Common wrappers for functionality like agent IDs and episode metrics recording
5. Configuration parameters for customizing environment creation

This modular design enables Mava to support a wide range of multi-agent reinforcement learning tasks across different environment frameworks.

---

# Page: Environment Wrappers

# Environment Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mava/configs/arch/sebulba.yaml](mava/configs/arch/sebulba.yaml)
- [mava/configs/default/rec_iql_sebulba.yaml](mava/configs/default/rec_iql_sebulba.yaml)
- [mava/configs/env/connector.yaml](mava/configs/env/connector.yaml)
- [mava/configs/env/lbf.yaml](mava/configs/env/lbf.yaml)
- [mava/configs/env/mabrax.yaml](mava/configs/env/mabrax.yaml)
- [mava/configs/env/matrax.yaml](mava/configs/env/matrax.yaml)
- [mava/configs/env/rware.yaml](mava/configs/env/rware.yaml)
- [mava/configs/env/smax.yaml](mava/configs/env/smax.yaml)
- [mava/configs/env/vector-connector.yaml](mava/configs/env/vector-connector.yaml)
- [mava/evaluator.py](mava/evaluator.py)
- [mava/systems/ppo/sebulba/ff_ippo.py](mava/systems/ppo/sebulba/ff_ippo.py)
- [mava/utils/config.py](mava/utils/config.py)
- [mava/utils/make_env.py](mava/utils/make_env.py)
- [mava/wrappers/__init__.py](mava/wrappers/__init__.py)
- [mava/wrappers/episode_metrics.py](mava/wrappers/episode_metrics.py)
- [mava/wrappers/gigastep.py](mava/wrappers/gigastep.py)
- [mava/wrappers/gym.py](mava/wrappers/gym.py)
- [mava/wrappers/jaxmarl.py](mava/wrappers/jaxmarl.py)
- [mava/wrappers/jumanji.py](mava/wrappers/jumanji.py)
- [mava/wrappers/matrax.py](mava/wrappers/matrax.py)
- [mava/wrappers/observation.py](mava/wrappers/observation.py)

</details>



## Overview

This document details the environment wrapper system in Mava, which provides a standardized interface to various multi-agent reinforcement learning (MARL) environments. Environment wrappers adapt different environment types (Jumanji, JaxMARL, Gymnasium/Gym, Matrax, Gigastep) to a common API, enabling algorithms to work with any supported environment without modification.

For information about environment creation, see [Environment Creation](#4.1), and for supported environments, see [Supported Environments](#4.3).

## Environment Wrapper Architecture

The wrapper system follows a hierarchical structure where environment-specific base wrappers are extended by specialized implementations for particular environments.

```mermaid
graph TD
    subgraph "Base Wrapper Classes"
        JumanjiWrapper["JumanjiMarlWrapper"]
        JaxMarlWrapper["JaxMarlWrapper"]
        GymWrapper["GymToJumanji"]
    end

    subgraph "Specialized Environment Wrappers"
        RwareWrapper["RwareWrapper"]
        LbfWrapper["LbfWrapper"] 
        ConnectorWrapper["ConnectorWrapper"]
        VectorConnectorWrapper["VectorConnectorWrapper"]
        CleanerWrapper["CleanerWrapper"]
        
        SmaxWrapper["SmaxWrapper"]
        MabraxWrapper["MabraxWrapper"]
        MPEWrapper["MPEWrapper"]
        
        UoeWrapper["UoeWrapper"]
        SmacWrapper["SmacWrapper"]

        MatraxWrapper["MatraxWrapper"]
        GigastepWrapper["GigastepWrapper"]
    end

    subgraph "Utility Wrappers"
        AgentID["AgentIDWrapper"]
        AutoReset["AutoResetWrapper"]
        RecordMetrics["RecordEpisodeMetrics"]
    end

    JumanjiWrapper --> RwareWrapper & LbfWrapper & ConnectorWrapper & VectorConnectorWrapper & CleanerWrapper
    JaxMarlWrapper --> SmaxWrapper & MabraxWrapper & MPEWrapper
    GymWrapper --> UoeWrapper & SmacWrapper

    RwareWrapper & LbfWrapper & ConnectorWrapper & VectorConnectorWrapper & CleanerWrapper & SmaxWrapper & MabraxWrapper & MPEWrapper & UoeWrapper & SmacWrapper & MatraxWrapper & GigastepWrapper --> AgentID
    AgentID --> AutoReset
    AutoReset --> RecordMetrics
```

Sources: [mava/wrappers/__init__.py:1-37](), [mava/utils/make_env.py:40-61]()

## Environment Creation Flow

The environment creation process is handled by the `make_env.py` utility, which determines the appropriate wrappers based on the environment type.

```mermaid
flowchart TD
    Config["Environment Config"] --> MakeEnv["make_env.make()"]
    
    MakeEnv --> EnvType{"Environment Type"}
    
    EnvType -->|"Jumanji"| MakeJumanji["make_jumanji_env()"]
    EnvType -->|"JaxMARL"| MakeJaxMarl["make_jaxmarl_env()"]
    EnvType -->|"Matrax"| MakeMatrax["make_matrax_env()"]
    EnvType -->|"Gigastep"| MakeGigastep["make_gigastep_env()"]
    EnvType -->|"Gym"| MakeGym["make_gym_env()"]
    
    MakeJumanji & MakeJaxMarl & MakeMatrax & MakeGigastep & MakeGym --> AddExtraWrappers["add_extra_wrappers()"]
    
    AddExtraWrappers -->|"if config.system.add_agent_id"| AgentIDWrapper["AgentIDWrapper"]
    AddExtraWrappers --> AutoResetWrapper["AutoResetWrapper"]
    AutoResetWrapper --> RecordEpisodeMetrics["RecordEpisodeMetrics"]
    AgentIDWrapper --> AutoResetWrapper
```

Sources: [mava/utils/make_env.py:86-102](), [mava/utils/make_env.py:267-292]()

## Common Interface

All environment wrappers in Mava adhere to a common interface, defined by the `MarlEnv` type, ensuring uniform interaction regardless of the underlying environment.

### Key Components

| Component | Description |
|-----------|-------------|
| `reset(key)` | Initializes the environment with a random key and returns initial state and timestep |
| `step(state, action)` | Advances the environment based on the provided action, returning the new state and timestep |
| `observation_spec` | Specifies the structure of observations returned by the environment |
| `action_spec` | Specifies the structure of actions that can be provided to the environment |
| `action_dim` | The dimension of the action space for each agent |
| `num_agents` | The number of agents in the environment |
| `time_limit` | Maximum number of steps in an episode |

Sources: [mava/wrappers/jumanji.py:49-134](), [mava/wrappers/jaxmarl.py:164-334]()

## Environment Types and Wrappers

### Jumanji Environments

Jumanji provides a collection of JAX-based environments with a common API. The `JumanjiMarlWrapper` class adapts these environments to Mava's interface.

```mermaid
classDiagram
    class JumanjiMarlWrapper {
        +__init__(env, add_global_state)
        +modify_timestep(timestep)
        +get_global_state(obs)
        +reset(key)
        +step(state, action)
        +observation_spec()
        +action_dim
    }
    
    JumanjiMarlWrapper <|-- RwareWrapper
    JumanjiMarlWrapper <|-- LbfWrapper
    JumanjiMarlWrapper <|-- ConnectorWrapper
    JumanjiMarlWrapper <|-- VectorConnectorWrapper
    JumanjiMarlWrapper <|-- CleanerWrapper
    
    class RwareWrapper {
        +__init__(env, add_global_state)
        +modify_timestep(timestep)
        +observation_spec()
    }
    
    class LbfWrapper {
        +__init__(env, add_global_state, aggregate_rewards)
        +modify_timestep(timestep)
        +observation_spec()
    }
    
    class ConnectorWrapper {
        +__init__(env, add_global_state, aggregate_rewards)
        +modify_timestep(timestep)
        +get_global_state(obs)
        +observation_spec()
    }
    
    class VectorConnectorWrapper {
        +__init__(env, add_global_state, aggregate_rewards)
        +modify_timestep(timestep)
        +observation_spec()
    }
    
    class CleanerWrapper {
        +__init__(env, add_global_state)
        +modify_timestep(timestep)
        +get_global_state(obs)
        +observation_spec()
    }
```

Sources: [mava/wrappers/jumanji.py:49-605](), [mava/utils/make_env.py:64-73]()

#### Key Specialized Wrappers

- **RwareWrapper**: For the Robotic Warehouse environment, where robots navigate a warehouse to deliver items.
- **LbfWrapper**: For Level-Based Foraging, where agents cooperate to collect items.
- **ConnectorWrapper**: For the Connector environment, where agents must connect to targets.
- **VectorConnectorWrapper**: A variant of ConnectorWrapper that provides vector-based observations.
- **CleanerWrapper**: For the Cleaner environment, where agents clean dirty tiles.

Sources: [mava/wrappers/jumanji.py:137-605]()

### JaxMARL Environments

JaxMARL provides another set of JAX-based environments focused on multi-agent scenarios. `JaxMarlWrapper` adapts these to Mava.

```mermaid
classDiagram
    class JaxMarlWrapper {
        +__init__(env, has_global_state, time_limit)
        +reset(key)
        +step(state, action)
        +_create_observation(obs, wrapped_env_state)
        +observation_spec()
        +action_spec()
        +reward_spec()
        +discount_spec()
        +action_mask()*
        +get_global_state()*
        +action_dim*
        +state_size*
    }
    
    JaxMarlWrapper <|-- SmaxWrapper
    JaxMarlWrapper <|-- MabraxWrapper
    JaxMarlWrapper <|-- MPEWrapper
    
    class SmaxWrapper {
        +__init__(env, has_global_state)
        +reset(key)
        +step(state, action)
        +state_size
        +action_dim
        +action_mask(wrapped_env_state)
        +get_global_state(wrapped_env_state, obs)
    }
    
    class MabraxWrapper {
        +__init__(env, has_global_state)
        +action_dim
        +state_size
        +action_mask(wrapped_env_state)
        +get_global_state(wrapped_env_state, obs)
    }
    
    class MPEWrapper {
        +__init__(env, has_global_state)
        +action_dim
        +state_size
        +action_mask(wrapped_env_state)
        +get_global_state(wrapped_env_state, obs)
    }
```

Sources: [mava/wrappers/jaxmarl.py:164-450](), [mava/utils/make_env.py:77]()

#### Key Specialized Wrappers

- **SmaxWrapper**: For StarCraft Multi-Agent Challenge (SMAX), a competitive multi-agent strategy environment.
- **MabraxWrapper**: For Multi-Agent Brax physics environments.
- **MPEWrapper**: For Multi-Particle Environment (MPE) scenarios.

Sources: [mava/wrappers/jaxmarl.py:337-450]()

### Gym/Gymnasium Environments

For non-JAX environments, Mava provides a bridge using Gymnasium (formerly Gym) wrappers, starting with `GymToJumanji`.

```mermaid
classDiagram
    class GymToJumanji {
        +__init__(env)
        +reset(seed)
        +step(action)
        +_format_observation(obs, action_mask, step_count, global_obs)
        +_create_timestep(obs, step_type, terminated, rewards, info)
        +close()
    }
    
    class UoeWrapper {
        +__init__(env, use_shared_rewards, add_global_state)
        +reset(seed, options)
        +step(actions)
        +get_action_mask(info)
        +get_global_obs(obs)
    }
    
    class SmacWrapper {
        +reset(seed, options)
        +step(actions)
        +get_action_mask(info)
    }
    
    UoeWrapper <|-- SmacWrapper
```

Sources: [mava/wrappers/gym.py:273-364](), [mava/wrappers/gym.py:70-188]()

#### Key Specialized Wrappers

- **UoeWrapper**: For University of Edinburgh environments like RobotWarehouse and Level-Based Foraging.
- **SmacWrapper**: For StarCraft Multi-Agent Challenge (SMAC) environments.

Sources: [mava/wrappers/gym.py:70-188](), [mava/utils/make_env.py:80-84]()

### Other Environment Wrappers

Mava also supports additional environment types:

- **MatraxWrapper**: For matrix game environments from the Matrax library.
- **GigastepWrapper**: For Gigastep environments, which provide fast multi-agent physics simulations.

Sources: [mava/wrappers/matrax.py:29-102](), [mava/wrappers/gigastep.py:35-311](), [mava/utils/make_env.py:76]()

## Utility Wrappers

Mava provides several utility wrappers that add common functionality across environment types:

### AgentIDWrapper

Adds a one-hot encoded agent ID to observations, which is important for environments where agents have identical observation spaces but need to act differently.

```python
def _add_agent_ids(self, timestep: TimeStep, num_agents: int) -> Union[Observation, ObservationGlobalState]:
    """Adds agent IDs to the observation."""
    obs = timestep.observation
    agent_ids = jnp.eye(num_agents)
    agents_view = jnp.concatenate(
        [agent_ids, obs.agents_view],
        axis=-1,
        dtype=obs.agents_view.dtype,
    )
    return obs._replace(agents_view=agents_view)
```

Sources: [mava/wrappers/observation.py:27-84]()

### AutoResetWrapper

Automatically resets the environment when an episode ends, simplifying the interaction loop.

Sources: [mava/wrappers/__init__.py:16]()

### RecordEpisodeMetrics

Tracks and records metrics for each episode, including episode return and length.

```python
def step(self, state: RecordEpisodeMetricsState, action: chex.Array) -> Tuple[RecordEpisodeMetricsState, TimeStep]:
    """Step the environment and record metrics."""
    env_state, timestep = self._env.step(state.env_state, action)
    
    done = timestep.last()
    not_done = 1 - done
    
    # Counting episode return and length.
    new_episode_return = state.running_count_episode_return + jnp.mean(timestep.reward)
    new_episode_length = state.running_count_episode_length + 1
    
    # Previous episode return/length until done and then the next episode return.
    episode_return_info = state.episode_return * not_done + new_episode_return * done
    episode_length_info = state.episode_length * not_done + new_episode_length * done
    
    timestep.extras["episode_metrics"] = {
        "episode_return": episode_return_info,
        "episode_length": episode_length_info,
        "is_terminal_step": done,
    }
    
    # Update state
    state = RecordEpisodeMetricsState(
        env_state=env_state,
        key=state.key,
        running_count_episode_return=new_episode_return * not_done,
        running_count_episode_length=new_episode_length * not_done,
        episode_return=episode_return_info,
        episode_length=episode_length_info,
    )
    return state, timestep
```

Sources: [mava/wrappers/episode_metrics.py:47-112]()

## Standard Observation and State Types

All wrappers transform environment-specific observations into standardized types:

| Type | Description |
|------|-------------|
| `Observation` | Standard observation type with agents_view, action_mask, and step_count |
| `ObservationGlobalState` | Extends Observation with a global_state field for centralized information |
| `State` | Environment-specific state representation |

Sources: [mava/wrappers/jumanji.py:102-129](), [mava/wrappers/jaxmarl.py:258-290]()

## Distribution Architectures and Environment Wrappers

Mava's environment wrappers interface with two distribution architectures:

1. **Anakin**: For JAX-native environments, enabling end-to-end JIT compilation
2. **Sebulba**: For non-JAX environments, using multi-threading for environment interaction

```mermaid
flowchart TD
    subgraph "Anakin Architecture"
        JaxEnvironments["JAX Environments\n(Jumanji, JaxMARL, Matrax, Gigastep)"]
        JaxWrappers["JAX Environment Wrappers"]
        EndToEndJIT["End-to-End JIT Compilation"]
        
        JaxEnvironments --> JaxWrappers
        JaxWrappers --> EndToEndJIT
    end
    
    subgraph "Sebulba Architecture"
        NonJaxEnvironments["Non-JAX Environments\n(Gym/Gymnasium)"]
        GymWrappers["Gym Environment Wrappers"]
        GymToJumanjiWrapper["GymToJumanji Bridge"]
        MultiThreaded["Multi-threaded Data Collection"]
        
        NonJaxEnvironments --> GymWrappers
        GymWrappers --> GymToJumanjiWrapper
        GymToJumanjiWrapper --> MultiThreaded
    end
    
    MavaAgent["Mava Agent Algorithms"] --> Anakin
    MavaAgent --> Sebulba
```

Sources: [mava/evaluator.py:62-79](), [mava/evaluator.py:211-320]()

## Environment Configuration

Environment wrappers are configured through Hydra configuration files specifying the environment type, wrapper options, and environment-specific parameters.

```yaml
# Example configuration for Connector environment
env_name: Connector  # Used for logging purposes
aggregate_rewards: True  # Aggregate individual rewards to team reward
implicit_agent_id: True  # Environment encodes agent IDs
log_win_rate: False  # Don't log win rate metric
```

Sources: [mava/configs/env/connector.yaml:1-25](), [mava/configs/env/lbf.yaml:1-24](), [mava/configs/env/smax.yaml:1-27]()

## Adding a New Environment Type

To add a new environment type to Mava:

1. Create a new wrapper class inheriting from an appropriate base wrapper
2. Implement required methods (reset, step, get_global_state, etc.)
3. Register the environment in `make_env.py`
4. Create corresponding configuration files

This standardized approach ensures that new environments can be easily integrated into the Mava framework.

---

# Page: Supported Environments

# Supported Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/integration_tests.yaml](.github/workflows/integration_tests.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [commitlint.config.js](commitlint.config.js)
- [docs/DETAILED_INSTALL.md](docs/DETAILED_INSTALL.md)
- [mava/configs/arch/sebulba.yaml](mava/configs/arch/sebulba.yaml)
- [mava/configs/default/rec_iql_sebulba.yaml](mava/configs/default/rec_iql_sebulba.yaml)
- [mava/configs/env/connector.yaml](mava/configs/env/connector.yaml)
- [mava/configs/env/lbf.yaml](mava/configs/env/lbf.yaml)
- [mava/configs/env/mabrax.yaml](mava/configs/env/mabrax.yaml)
- [mava/configs/env/matrax.yaml](mava/configs/env/matrax.yaml)
- [mava/configs/env/rware.yaml](mava/configs/env/rware.yaml)
- [mava/configs/env/smax.yaml](mava/configs/env/smax.yaml)
- [mava/configs/env/vector-connector.yaml](mava/configs/env/vector-connector.yaml)
- [mava/configs/system/sable/ff_sable.yaml](mava/configs/system/sable/ff_sable.yaml)
- [mava/configs/system/sable/rec_sable.yaml](mava/configs/system/sable/rec_sable.yaml)
- [mava/evaluator.py](mava/evaluator.py)
- [mava/systems/ppo/sebulba/ff_ippo.py](mava/systems/ppo/sebulba/ff_ippo.py)
- [mava/utils/config.py](mava/utils/config.py)
- [mava/utils/make_env.py](mava/utils/make_env.py)
- [mava/wrappers/__init__.py](mava/wrappers/__init__.py)
- [mava/wrappers/episode_metrics.py](mava/wrappers/episode_metrics.py)
- [mava/wrappers/gigastep.py](mava/wrappers/gigastep.py)
- [mava/wrappers/gym.py](mava/wrappers/gym.py)
- [mava/wrappers/jaxmarl.py](mava/wrappers/jaxmarl.py)
- [mava/wrappers/jumanji.py](mava/wrappers/jumanji.py)
- [mava/wrappers/matrax.py](mava/wrappers/matrax.py)
- [mava/wrappers/observation.py](mava/wrappers/observation.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document provides a comprehensive overview of the environments that Mava supports out-of-the-box. It covers both JAX and non-JAX environments, their integration with Mava's distribution architectures, and configuration options. For information about how to create environments programmatically, see [Environment Creation](#4.1), and for details about environment wrappers, see [Environment Wrappers](#4.2).

## Environment Support Overview

Mava supports a variety of multi-agent reinforcement learning environments. These environments are divided into two categories based on their implementation:

1. **JAX-based environments** - Compatible with the Anakin distribution architecture, allowing end-to-end JIT compilation.
2. **Non-JAX environments** - Compatible with the Sebulba distribution architecture, using CPUs for environment interaction and accelerators for learning.

The following diagram shows the relationship between environments, wrappers, and Mava's distribution architectures:

```mermaid
flowchart TB
    subgraph "Environment Types"
        JAXEnvs["JAX Environments"]
        NonJAXEnvs["Non-JAX Environments"]
    end

    subgraph "Environment Families"
        direction LR
        Jumanji["Jumanji Environments"]
        JaxMarl["JaxMARL Environments"]
        Matrax["Matrax Environments"]
        Gigastep["Gigastep Environments"]
        Gym["Gymnasium/Gym Environments"]
    end

    subgraph "Specific Environments"
        RWare["Robot Warehouse"]
        LBF["Level-based Foraging"]
        Connector["Connector"]
        Cleaner["Cleaner"]
        Smax["SMAX (StarCraft)"]
        MaBrax["Multi-Agent Brax"]
        MPE["Multi-Particle Environments"]
        MatrixGames["Matrix Games"]
        GigastepEnv["Gigastep"]
        GymEnvs["Gym-based Environments"]
    end
    
    subgraph "Wrappers"
        JumanjiWrappers["Jumanji Wrappers"]
        JaxMarlWrappers["JaxMARL Wrappers"]
        MatraxWrappers["Matrax Wrappers"]
        GigastepWrappers["Gigastep Wrappers"]
        GymWrappers["Gym Wrappers"]
    end
    
    subgraph "Mava Architecture"
        Anakin["Anakin Architecture"]
        Sebulba["Sebulba Architecture"]
    end

    JAXEnvs --> Jumanji & JaxMarl & Matrax & Gigastep
    NonJAXEnvs --> Gym
    
    Jumanji --> RWare & LBF & Connector & Cleaner
    JaxMarl --> Smax & MaBrax & MPE
    Matrax --> MatrixGames
    Gigastep --> GigastepEnv
    Gym --> GymEnvs
    
    RWare & LBF & Connector & Cleaner --> JumanjiWrappers
    Smax & MaBrax & MPE --> JaxMarlWrappers
    MatrixGames --> MatraxWrappers
    GigastepEnv --> GigastepWrappers
    GymEnvs --> GymWrappers
    
    JumanjiWrappers & JaxMarlWrappers & MatraxWrappers & GigastepWrappers --> Anakin
    GymWrappers --> Sebulba
    
    class JAXEnvs,Jumanji,JaxMarl,Matrax,Gigastep,RWare,LBF,Connector,Cleaner,Smax,MaBrax,MPE,MatrixGames,GigastepEnv,JumanjiWrappers,JaxMarlWrappers,MatraxWrappers,GigastepWrappers,Anakin jaxnode;
    class NonJAXEnvs,Gym,GymEnvs,GymWrappers,Sebulba nonjaxnode;
    
    classDef jaxnode fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef nonjaxnode fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [mava/utils/make_env.py:1-293](), [README.md:104-117]()

### Environment Registry System

Mava uses a registry system to map environment names to their corresponding generator and wrapper classes:

```mermaid
flowchart TB
    Make["make(config, add_global_state)"]
    MakeJumanji["make_jumanji_env(config, add_global_state)"]
    MakeJaxmarl["make_jaxmarl_env(config, add_global_state)"]
    MakeMatrax["make_matrax_env(config, add_global_state)"]
    MakeGigastep["make_gigastep_env(config, add_global_state)"]
    MakeGym["make_gym_env(config, num_env, add_global_state)"]
    
    JumanjiRegistry["_jumanji_registry\n- RobotWarehouse\n- LevelBasedForaging\n- Connector\n- VectorConnector\n- Cleaner"]
    JaxmarlRegistry["_jaxmarl_registry\n- Smax\n- MaBrax\n- MPE"]
    MatraxRegistry["_matrax_registry\n- Matrax"]
    GigastepRegistry["_gigastep_registry\n- Gigastep"]
    GymRegistry["_gym_registry\n- RobotWarehouse\n- LevelBasedForaging\n- SMACLite"]
    
    Make --> |env_name in _jumanji_registry| MakeJumanji
    Make --> |env_name in _jaxmarl_registry| MakeJaxmarl
    Make --> |env_name in _matrax_registry| MakeMatrax
    Make --> |env_name in _gigastep_registry| MakeGigastep
    Make --> |For Sebulba architecture| MakeGym
    
    MakeJumanji --> JumanjiRegistry
    MakeJaxmarl --> JaxmarlRegistry
    MakeMatrax --> MatraxRegistry
    MakeGigastep --> GigastepRegistry
    MakeGym --> GymRegistry
    
    JumanjiRegistry --> AddWrappers["add_extra_wrappers"]
    JaxmarlRegistry --> AddWrappers
    MatraxRegistry --> AddWrappers
    GigastepRegistry --> AddWrappers
    GymRegistry --> GymToJumanji["GymToJumanji wrapper"]
    
    AddWrappers --> |If config.system.add_agent_id| AgentIDWrapper["AgentIDWrapper"]
    AddWrappers --> AutoResetWrapper["AutoResetWrapper"]
    AddWrappers --> RecordEpisodeMetrics["RecordEpisodeMetrics"]
```

Sources: [mava/utils/make_env.py:63-80](), [mava/utils/make_env.py:267-292]()

## Jumanji Environments

Jumanji is a suite of JAX-based environments developed by InstaDeep. These environments are fully compatible with the Anakin architecture.

### Robot Warehouse (RobotWarehouse)

A multi-agent pathfinding environment where agents need to collect packages and deliver them to designated locations while avoiding collisions.

- **Implementation**: JAX-based with Jumanji, also available as a non-JAX version through `rware` package
- **Observation space**: Grid-based observation with agent view
- **Action space**: Discrete (Move Up/Down/Left/Right, Load/Unload)
- **Scenarios**: tiny-2ag, tiny-4ag, tiny-4ag-easy, small-4ag

```python
# Example configuration
python mava/systems/ppo/anakin/ff_ippo.py env=rware env/scenario=tiny-4ag
```

Sources: [README.md:111-112](), [mava/configs/env/rware.yaml:1-21](), [mava/wrappers/jumanji.py:137-168]()

### Level-based Foraging (LevelBasedForaging)

A cooperative multi-agent environment where agents with different levels need to collect food items collectively.

- **Implementation**: JAX-based with Jumanji, also available as a non-JAX version
- **Observation space**: Grid-based observation with agent and food locations
- **Action space**: Discrete (Move Up/Down/Left/Right, Stay, Collect)
- **Scenarios**: Multiple variations with different grid sizes, number of players, and food items

```python
# Example configuration
python mava/systems/ppo/anakin/ff_ippo.py env=lbf env/scenario=10x10-3p-3f
```

Sources: [README.md:112-113](), [mava/configs/env/lbf.yaml:1-25](), [mava/wrappers/jumanji.py:171-221]()

### Connector

A path-planning environment where agents need to connect their initial positions to target positions.

- **Implementation**: JAX-based with Jumanji
- **Observation space**: Grid representation showing positions, targets, and paths
- **Action space**: Discrete actions for movement
- **Scenarios**: Various grid sizes and agent numbers (con-5x5x3a, con-7x7x5a, con-10x10x10a, con-15x15x23a)

```python
# Example configuration
python mava/systems/ppo/anakin/ff_ippo.py env=connector env/scenario=con-10x10x10a
```

Sources: [mava/configs/env/connector.yaml:1-25](), [mava/wrappers/jumanji.py:244-343]()

### VectorConnector

A variation of the Connector environment that uses a vector representation instead of a grid, reducing the observation space dimensionality.

- **Scenarios**: Same as Connector
- **Key difference**: Uses lower-dimensional vector observations instead of grid representations

Sources: [mava/configs/env/vector-connector.yaml:1-25](), [mava/wrappers/jumanji.py:368-496]()

### Cleaner

An environment where agents need to clean dirty tiles in a grid while navigating around walls.

- **Implementation**: JAX-based with Jumanji
- **Observation space**: Grid representation showing dirt, walls, and agent positions
- **Action space**: Discrete actions for movement

Sources: [mava/wrappers/jumanji.py:499-605]()

## JaxMARL Environments

JaxMARL provides a collection of multi-agent environments implemented in JAX.

### SMAX (StarCraft Multi-Agent Challenge)

A JAX implementation of the popular StarCraft Multi-Agent Challenge.

- **Implementation**: JAX-based with JaxMARL
- **Observation space**: Unit-specific features, ally and enemy state information
- **Action space**: Discrete (unit-specific actions)
- **Scenarios**: 2s3z, 3s5z, 5m_vs_6m, 10m_vs_11m, 27m_vs_30m, and more

```python
# Example configuration
python mava/systems/ppo/anakin/ff_ippo.py env=smax env/scenario/task_name=2s3z
```

Sources: [README.md:113-114](), [mava/configs/env/smax.yaml:1-27](), [mava/wrappers/jaxmarl.py:337-385]()

### Multi-Agent Brax (MaBrax)

Continuous control environments based on Brax physics simulator with multiple agents.

- **Implementation**: JAX-based with JaxMARL
- **Observation space**: Agent state, joint positions, velocities
- **Action space**: Continuous (joint torques)
- **Scenarios**: ant_4x2, halfcheetah_6x1, hopper_3x1, humanoid_9|8, walker2d_2x3

```python
# Example configuration
python mava/systems/ppo/anakin/ff_ippo.py env=mabrax env/scenario/name=ant_4x2
```

Sources: [README.md:114-115](), [mava/configs/env/mabrax.yaml:1-26](), [mava/wrappers/jaxmarl.py:387-417]()

### Multi-Particle Environments (MPE)

Simple environments with physics-based agents that can interact with each other.

- **Implementation**: JAX-based with JaxMARL
- **Observation space**: Agent positions, velocities, relative positions
- **Action space**: Can be discrete or continuous
- **Scenarios**: Various predefined scenarios (e.g., simple_spread)

Sources: [README.md:116-117](), [mava/wrappers/jaxmarl.py:419-451]()

## Matrax Environments

Matrax is a collection of matrix games implemented in JAX.

### Matrix Games

Simple environments for studying multi-agent coordination and conflict.

- **Implementation**: JAX-based with Matrax
- **Observation space**: Agent-specific observations
- **Action space**: Discrete actions
- **Scenarios**:
  - Penalty games with different penalty values (0, 25, 50, 75, 100)
  - Climbing games
  - NoConflict games with various IDs
  - Conflict games with various IDs
  - Each game can be stateful or stateless

```python
# Example configuration
python mava/systems/ppo/anakin/ff_ippo.py env=matrax env/scenario/task_name=Climbing-stateless-v0
```

Sources: [README.md:115-116](), [mava/configs/env/matrax.yaml:1-36](), [mava/wrappers/matrax.py:1-103]()

## Gigastep Environments

Gigastep provides fast multi-agent environments with continuous state spaces and discrete action spaces.

### Gigastep

A multi-agent environment with teams of agents competing against each other.

- **Implementation**: JAX-based
- **Observation space**: Vector observations of agent state
- **Action space**: Discrete
- **Scenarios**: Created using ScenarioBuilder with configurable parameters

Sources: [mava/wrappers/gigastep.py:1-312]()

## Gymnasium/Gym Environments

For non-JAX environments, Mava supports Gymnasium/Gym environments through the Sebulba distribution architecture.

### SMACLite

A non-JAX version of the StarCraft Multi-Agent Challenge.

- **Implementation**: Python-based (non-JAX)
- **Observation space**: Unit-specific features, ally and enemy state information
- **Action space**: Discrete (unit-specific actions)

```python
# Example configuration
python mava/systems/ppo/sebulba/ff_ippo.py env=smax_gym
```

Sources: [mava/wrappers/gym.py:167-188]()

### RobotWarehouse (Gym version)

A non-JAX version of the Robot Warehouse environment.

- **Implementation**: Python-based (non-JAX)
- **API compatibility**: Uses UoeWrapper for adapting to Mava's interface

Sources: [mava/wrappers/gym.py:70-165]()

### Level-based Foraging (Gym version)

A non-JAX version of the Level-based Foraging environment.

- **Implementation**: Python-based (non-JAX)
- **API compatibility**: Uses UoeWrapper for adapting to Mava's interface

## Environment Configuration

Mava uses Hydra for configuration management. Environment configurations are defined in YAML files in the `mava/configs/env/` directory.

### Common Configuration Parameters

Each environment configuration typically includes the following parameters:

| Parameter | Description |
|-----------|-------------|
| `env_name` | Name of the environment (used for logging and wrapper selection) |
| `scenario` | Environment variant or scenario to use |
| `eval_metric` | Metric used to evaluate performance (e.g., episode_return, win_rate) |
| `implicit_agent_id` | Whether the environment observations encode implicit agent IDs |
| `log_win_rate` | Whether to log win rate metrics (for environments that support it) |
| `kwargs` | Environment-specific parameters |

### Using Different Environments

Environments can be specified using Hydra's command-line interface:

```bash
# Basic usage
python mava/systems/ppo/anakin/ff_ippo.py env=rware

# Specifying a specific scenario
python mava/systems/ppo/anakin/ff_ippo.py env=lbf env/scenario=10x10-3p-3f

# Specifying environment parameters
python mava/systems/ppo/anakin/ff_ippo.py env=mabrax env/kwargs.episode_length=2000
```

Sources: [README.md:64-76](), [mava/configs/env/rware.yaml:1-21](), [mava/configs/env/lbf.yaml:1-25](), [mava/configs/env/smax.yaml:1-27](), [mava/configs/env/mabrax.yaml:1-26](), [mava/configs/env/matrax.yaml:1-36]()

## Environment Wrapper System

Mava provides wrappers to standardize the interface of different environment types:

```mermaid
flowchart TB
    subgraph "Base Wrappers"
        JumanjiMarlWrapper["JumanjiMarlWrapper\n(Abstract base wrapper for Jumanji environments)"]
        JaxMarlWrapper["JaxMarlWrapper\n(Abstract base wrapper for JaxMARL environments)"]
        GymWrapper["UoeWrapper\n(Base wrapper for Gym environments)"]
    end
    
    subgraph "Environment-Specific Wrappers"
        RwareWrapper["RwareWrapper"]
        LbfWrapper["LbfWrapper"]
        ConnectorWrapper["ConnectorWrapper"]
        VectorConnectorWrapper["VectorConnectorWrapper"]
        CleanerWrapper["CleanerWrapper"]
        SmaxWrapper["SmaxWrapper"]
        MabraxWrapper["MabraxWrapper"]
        MPEWrapper["MPEWrapper"]
        MatraxWrapper["MatraxWrapper"]
        GigastepWrapper["GigastepWrapper"]
        SmacWrapper["SmacWrapper"]
    end
    
    subgraph "Common Wrappers"
        AgentIDWrapper["AgentIDWrapper\n(Adds one-hot agent IDs)"]
        AutoResetWrapper["AutoResetWrapper\n(Resets environment automatically)"]
        RecordEpisodeMetrics["RecordEpisodeMetrics\n(Tracks episode returns and lengths)"]
    end
    
    subgraph "Conversion Wrapper"
        GymToJumanji["GymToJumanji\n(Converts Gym API to Jumanji API)"]
    end
    
    JumanjiMarlWrapper --> RwareWrapper & LbfWrapper & ConnectorWrapper & VectorConnectorWrapper & CleanerWrapper
    JaxMarlWrapper --> SmaxWrapper & MabraxWrapper & MPEWrapper
    GymWrapper --> SmacWrapper
    
    RwareWrapper & LbfWrapper & ConnectorWrapper & VectorConnectorWrapper & CleanerWrapper & SmaxWrapper & MabraxWrapper & MPEWrapper & MatraxWrapper & GigastepWrapper --> AgentIDWrapper
    AgentIDWrapper --> AutoResetWrapper
    AutoResetWrapper --> RecordEpisodeMetrics
    
    SmacWrapper --> GymToJumanji
```

These wrappers provide the following standardized functionality:

1. Converting environment-specific observations to a common format
2. Handling action masks for valid actions
3. Adding agent IDs when required
4. Tracking episode metrics
5. Providing global state information when requested

Sources: [mava/wrappers/jumanji.py:42-105](), [mava/wrappers/jaxmarl.py:164-334](), [mava/wrappers/gym.py:70-105](), [mava/wrappers/observation.py:14-84](), [mava/wrappers/episode_metrics.py:14-137]()

## Adding New Environments

To add support for a new environment to Mava, you need to:

1. Create a wrapper that adapts the environment's interface to Mava's standard interface
2. Add the environment to the appropriate registry in `make_env.py`
3. Create a configuration file in `mava/configs/env/`

The base wrappers (`JumanjiMarlWrapper`, `JaxMarlWrapper`, etc.) provide common functionality that can be extended for new environments.

## Summary

Mava supports a wide range of multi-agent environments, both JAX-based and non-JAX. Each environment is wrapped to provide a standardized interface that works with Mava's algorithms. JAX-based environments can take advantage of the Anakin architecture for end-to-end JIT compilation, while non-JAX environments use the Sebulba architecture to separate environment interaction from learning.

The key environments supported by Mava include:

| Environment Family | Environment Type | JAX-based | Non-JAX | Action Space | Distribution Architecture |
|--------------------|-----------------|-----------|--------|--------------|---------------------------|
| Jumanji | Robot Warehouse | ✅ | ✅ | Discrete | Anakin/Sebulba |
| Jumanji | Level-based Foraging | ✅ | ✅ | Discrete | Anakin/Sebulba |
| Jumanji | Connector | ✅ | ❌ | Discrete | Anakin |
| Jumanji | Cleaner | ✅ | ❌ | Discrete | Anakin |
| JaxMARL | SMAX (StarCraft) | ✅ | ✅ | Discrete | Anakin/Sebulba |
| JaxMARL | Multi-Agent Brax | ✅ | ❌ | Continuous | Anakin |
| JaxMARL | Multi-Particle Environments | ✅ | ❌ | Discrete/Continuous | Anakin |
| Matrax | Matrix Games | ✅ | ❌ | Discrete | Anakin |
| Gigastep | Gigastep | ✅ | ❌ | Discrete | Anakin |

Environments can be easily configured using Hydra's command-line interface, allowing for quick experimentation with different scenarios and parameters.

Sources: [README.md:104-117](), [mava/utils/make_env.py:1-293]()

---

# Page: Algorithms

# Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/integration_tests.yaml](.github/workflows/integration_tests.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [commitlint.config.js](commitlint.config.js)
- [docs/DETAILED_INSTALL.md](docs/DETAILED_INSTALL.md)
- [mava/configs/system/q_learning/rec_iql.yaml](mava/configs/system/q_learning/rec_iql.yaml)
- [mava/configs/system/sable/ff_sable.yaml](mava/configs/system/sable/ff_sable.yaml)
- [mava/configs/system/sable/rec_sable.yaml](mava/configs/system/sable/rec_sable.yaml)
- [mava/systems/ppo/anakin/ff_ippo.py](mava/systems/ppo/anakin/ff_ippo.py)
- [mava/systems/ppo/anakin/ff_mappo.py](mava/systems/ppo/anakin/ff_mappo.py)
- [mava/systems/ppo/anakin/rec_ippo.py](mava/systems/ppo/anakin/rec_ippo.py)
- [mava/systems/ppo/anakin/rec_mappo.py](mava/systems/ppo/anakin/rec_mappo.py)
- [mava/systems/q_learning/anakin/rec_iql.py](mava/systems/q_learning/anakin/rec_iql.py)
- [mava/systems/q_learning/anakin/rec_qmix.py](mava/systems/q_learning/anakin/rec_qmix.py)
- [mava/systems/q_learning/types.py](mava/systems/q_learning/types.py)
- [mava/systems/sable/anakin/ff_sable.py](mava/systems/sable/anakin/ff_sable.py)
- [mava/systems/sable/anakin/rec_sable.py](mava/systems/sable/anakin/rec_sable.py)
- [mava/systems/sac/anakin/ff_hasac.py](mava/systems/sac/anakin/ff_hasac.py)
- [mava/systems/sac/anakin/ff_isac.py](mava/systems/sac/anakin/ff_isac.py)
- [mava/systems/sac/anakin/ff_masac.py](mava/systems/sac/anakin/ff_masac.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page documents the multi-agent reinforcement learning (MARL) algorithms implemented in Mava. These algorithms enable training of cooperative multi-agent systems using JAX-based implementations. For information about environment integration, see [Environments](#4), and for distribution architectures, see [Distribution Architectures](#3.2).

## Algorithm Overview

Mava implements multiple state-of-the-art MARL algorithms following different learning paradigms:

1. **Independent Learning (IL)**: Agents learn individually without explicit coordination
2. **Centralized Training with Decentralized Execution (CTDE)**: Agents train with access to global information but act based only on local observations
3. **Heterogeneous Agent Learning**: Different types of agents with specialized policies

Each algorithm comes in various implementations based on:
- **Neural Network Type**: Feedforward (FF) or Recurrent (REC)
- **Distribution Architecture**: Anakin (for JAX environments) or Sebulba (for non-JAX environments)
- **Action Space**: Discrete or continuous

```mermaid
graph TD
    subgraph "Algorithm Families"
        direction LR
        MARL["Multi-Agent RL Algorithms"]
        PPO["Proximal Policy Optimization"]
        QL["Q-Learning"]
        SAC["Soft Actor-Critic"]
        MAT["Multi-Agent Transformer"]
        SABLE["State Attention By Local Embedding"]
    end
    
    MARL --> PPO & QL & SAC & MAT & SABLE
    
    subgraph "Learning Paradigms"
        IL["Independent Learning"]
        CTDE["Centralized Training\nDecentralized Execution"]
    end
    
    PPO --> IPPO["Independent PPO"] & MAPPO["Multi-Agent PPO"]
    QL --> IQL["Independent Q-Learning"] & QMIX["QMIX"]
    SAC --> ISAC["Independent SAC"] & MASAC["Multi-Agent SAC"] & HASAC["Hierarchical SAC"]
    MAT --> MAT_IMPL["MAT Implementation"]
    SABLE --> SABLE_IMPL["SABLE Implementation"]
    
    IPPO & IQL & ISAC --> IL
    MAPPO & QMIX & MASAC & HASAC & MAT_IMPL & SABLE_IMPL --> CTDE
    
    subgraph "Network Types"
        FF["Feedforward Networks"]
        REC["Recurrent Networks"]
    end
    
    IPPO & MAPPO --> FF_IPPO["FF-IPPO"] & REC_IPPO["REC-IPPO"]
    IPPO & MAPPO --> FF_MAPPO["FF-MAPPO"] & REC_MAPPO["REC-MAPPO"]
    IQL & QMIX --> REC_IQL["REC-IQL"] & REC_QMIX["REC-QMIX"]
    ISAC & MASAC & HASAC --> FF_ISAC["FF-ISAC"] & FF_MASAC["FF-MASAC"] & FF_HASAC["FF-HASAC"]
    SABLE_IMPL --> FF_SABLE["FF-SABLE"] & REC_SABLE["REC-SABLE"]
```

Sources: [README.md:86-103](), [mava/systems/q_learning/anakin/rec_qmix.py](), [mava/systems/sable/anakin/ff_sable.py](), [mava/systems/sable/anakin/rec_sable.py]()

## Algorithm Families

### Policy Gradient Algorithms

#### PPO (Proximal Policy Optimization)

PPO is an on-policy algorithm that uses clipped surrogate objectives to ensure stable policy updates. Mava implements:

- **FF-IPPO**: Feedforward network-based Independent PPO where agents learn separately
- **FF-MAPPO**: Feedforward network-based Multi-Agent PPO with centralized critics
- **REC-IPPO**: Recurrent network-based Independent PPO for partially observable environments
- **REC-MAPPO**: Recurrent network-based Multi-Agent PPO for partially observable environments

The core PPO update uses the clipped surrogate objective:

```mermaid
graph TB
    subgraph "PPO System Implementation"
        direction LR
        PPOInit["init()\nInitialize networks, optimizer, environment"]
        GetLearnerFn["get_learner_fn()\nCreate learning function"]
        LearnerSetup["learner_setup()\nSet up learning components"]
        RunExp["run_experiment()\nRun training loop"]
        
        subgraph "Learning Process"
            EnvStep["_env_step()\nCollect trajectories"]
            CalcGAE["calculate_gae()\nCompute advantages"]
            UpdateEpoch["_update_epoch()\nPerform PPO updates"]
            UpdateMinibatch["_update_minibatch()\nUpdate on minibatches"]
        end
        
        PPOInit --> GetLearnerFn
        GetLearnerFn --> LearnerSetup
        LearnerSetup --> RunExp
        
        RunExp --> EnvStep
        EnvStep --> CalcGAE
        CalcGAE --> UpdateEpoch
        UpdateEpoch --> UpdateMinibatch
    end
```

The key components in PPO implementations include:
- Actor network for policy representation
- Critic network for value estimation
- Advantage calculation using Generalized Advantage Estimation (GAE)
- Clipped surrogate objective for policy updates
- Value function clipping for critic updates

Sources: [mava/systems/ppo/anakin/ff_ippo.py](), [mava/systems/ppo/anakin/ff_mappo.py](), [mava/systems/ppo/anakin/rec_ippo.py](), [mava/systems/ppo/anakin/rec_mappo.py]()

### Value-Based Algorithms

#### Q-Learning

Mava implements two Q-learning variants:

- **REC-IQL**: Recurrent Independent Q-Learning where each agent learns its own Q-function independently
- **REC-QMIX**: Recurrent QMIX that uses a mixing network to combine per-agent Q-values while maintaining monotonicity

```mermaid
graph TD
    subgraph "Q-Learning Architecture"
        direction LR
        
        subgraph "REC-IQL"
            IQLNet["RecQNetwork\nIndependent Q-Values"]
            IQLTarget["Target Q-Network"]
            IQLBuffer["Experience Buffer"]
            IQLLoss["TD Loss"]
        end
        
        subgraph "REC-QMIX"
            QMIXNet["RecQNetwork\nPer-agent Q-Values"]
            QMIXTarget["Target Q-Network"]
            MixerNet["QMixingNetwork\nCombines Q-values"]
            MixerTarget["Target Mixer Network"]
            QMIXBuffer["Experience Buffer"]
            QMIXLoss["TD Loss"]
        end
        
        IQLNet --> IQLTarget
        IQLNet --> IQLLoss
        IQLTarget --> IQLLoss
        IQLBuffer --> IQLLoss
        
        QMIXNet --> QMIXTarget
        QMIXNet --> MixerNet
        QMIXTarget --> MixerTarget
        MixerNet --> QMIXLoss
        MixerTarget --> QMIXLoss
        QMIXBuffer --> QMIXLoss
    end
```

Key components in Q-learning implementations:
- Recurrent Q-networks for temporal dependencies
- Experience replay with trajectory sampling
- Target networks for stable learning
- Double Q-learning to reduce overestimation bias
- Monotonic mixing network in QMIX to ensure consistency between joint and local values

Sources: [mava/systems/q_learning/anakin/rec_iql.py](), [mava/systems/q_learning/anakin/rec_qmix.py](), [mava/systems/q_learning/types.py]()

### Actor-Critic Algorithms

#### SAC (Soft Actor-Critic)

Mava implements three SAC variants:

- **FF-ISAC**: Feedforward Independent SAC where each agent learns independently
- **FF-MASAC**: Feedforward Multi-Agent SAC with centralized critics
- **FF-HASAC**: Feedforward Hierarchical SAC with centralized training

```mermaid
graph TD
    subgraph "SAC System Architecture"
        direction LR
        
        subgraph "Components"
            Actor["Actor Network\nPolicy Distribution"]
            QNet1["Q-Network 1"]
            QNet2["Q-Network 2"]
            TargetQ1["Target Q-Network 1"]
            TargetQ2["Target Q-Network 2"]
            EntCoef["Entropy Coefficient α"]
        end
        
        subgraph "Learning Process"
            Sample["Sample from Buffer"]
            CalcLoss["Calculate Losses"]
            UpdateActor["Update Actor"]
            UpdateCritic["Update Critics"]
            UpdateAlpha["Update Entropy Coefficient"]
            UpdateTargets["Update Target Networks"]
        end
        
        Sample --> CalcLoss
        CalcLoss --> UpdateActor & UpdateCritic & UpdateAlpha
        UpdateActor & UpdateCritic --> UpdateTargets
        
        Actor --> CalcLoss
        QNet1 & QNet2 --> CalcLoss
        TargetQ1 & TargetQ2 --> CalcLoss
        EntCoef --> CalcLoss
    end
```

Key features of SAC implementations:
- Maximum entropy reinforcement learning framework
- Twin critics to mitigate overestimation bias
- Automatic entropy coefficient tuning
- Reparameterization trick for gradient propagation through stochastic actions
- Off-policy learning with experience replay

Sources: [mava/systems/sac/anakin/ff_isac.py](), [mava/systems/sac/anakin/ff_masac.py](), [mava/systems/sac/anakin/ff_hasac.py]()

### Transformer-Based Algorithms

#### MAT (Multi-Agent Transformer)

MAT uses transformer architectures to model agent interactions through self-attention mechanisms. Mava's implementation uses the Anakin architecture for JAX environments.

### Memory-Based Algorithms

#### SABLE (State Attention By Local Embedding)

SABLE is a memory-based algorithm that leverages retention networks for improved long-term dependencies. Mava implements two variants:

- **FF-SABLE**: Feedforward SABLE that processes observations in parallel
- **REC-SABLE**: Recurrent SABLE that maintains memory over time

```mermaid
graph TD
    subgraph "SABLE Architecture"
        direction LR
        
        subgraph "Components"
            Network["SableNetwork"]
            Encoder["Input Encoder"]
            Memory["Memory Module\nRetention Mechanism"]
            PolicyHead["Policy Head"]
            ValueHead["Value Head"]
        end
        
        subgraph "Training Loop"
            Rollout["Collect Trajectories"]
            ComputeAdvantages["Compute GAE"]
            UpdatePPO["PPO-style Updates"]
        end
        
        Encoder --> Memory
        Memory --> PolicyHead & ValueHead
        
        Rollout --> ComputeAdvantages
        ComputeAdvantages --> UpdatePPO
    end
```

Key features of SABLE:
- Retention-based memory mechanism for long-term dependencies
- Attention mechanisms for agent interaction modeling
- PPO-style policy updates
- Support for both feedforward and recurrent processing

Sources: [mava/systems/sable/anakin/ff_sable.py](), [mava/systems/sable/anakin/rec_sable.py](), [mava/configs/system/sable/ff_sable.yaml](), [mava/configs/system/sable/rec_sable.yaml]()

## Implementation Structure

The algorithm implementations are structured to separate the learning logic from the environment interaction:

```mermaid
graph TD
    subgraph "Algorithm Implementation Structure"
        direction LR
        
        Init["init()\nInitialize components"]
        MakeFns["make_update_fns()\nCreate update functions"]
        RunExp["run_experiment()\nTraining loop"]
        
        subgraph "Update Functions"
            ActionFn["Action Selection"]
            EnvStep["Environment Step"]
            UpdateFn["Parameter Update"]
            TrainFn["Training Step"]
        end
        
        subgraph "Components"
            Networks["Networks"]
            Optimizers["Optimizers"]
            Buffer["Experience Buffer"]
            Environment["Environment"]
            Logger["Logger"]
        end
        
        Init --> Networks & Optimizers & Buffer & Environment & Logger
        Init --> MakeFns
        MakeFns --> ActionFn & EnvStep & UpdateFn & TrainFn
        MakeFns --> RunExp
    end
```

Common implementation patterns across algorithms:
1. Initialization of networks, optimizers, environments, and logging
2. Creation of action selection and environment stepping functions
3. Creation of parameter update functions based on algorithm-specific losses
4. Training loop with evaluation and checkpointing

Sources: [mava/systems/q_learning/anakin/rec_qmix.py:59-230](), [mava/systems/ppo/anakin/ff_ippo.py:45-292](), [mava/systems/sac/anakin/ff_isac.py:58-182]()

## Algorithm Hyperparameters

Each algorithm has specific hyperparameters that can be configured using Hydra. Below are some key hyperparameters for different algorithm families:

### PPO Hyperparameters

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `actor_lr` | Learning rate for actor | 2.5e-4 |
| `critic_lr` | Learning rate for critic | 2.5e-4 |
| `gamma` | Discount factor | 0.99 |
| `gae_lambda` | GAE lambda parameter | 0.95 |
| `clip_eps` | PPO clipping parameter | 0.2 |
| `ent_coef` | Entropy coefficient | 0.01 |
| `vf_coef` | Value function coefficient | 0.5 |
| `max_grad_norm` | Maximum gradient norm | 0.5 |
| `ppo_epochs` | Number of PPO epochs per batch | 4 |
| `rollout_length` | Number of steps per rollout | 128 |
| `num_minibatches` | Number of minibatches | 2 |

### Q-Learning Hyperparameters

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `q_lr` | Learning rate for Q-networks | 3e-4 |
| `buffer_size` | Replay buffer size | 1000 |
| `sample_batch_size` | Batch size for training | 32 |
| `gamma` | Discount factor | 0.99 |
| `tau` | Target network update rate | 0.01 |
| `eps_min` | Minimum exploration epsilon | 0.05 |
| `eps_decay` | Epsilon decay rate | 1e5 |
| `rollout_length` | Number of steps per rollout | 2 |
| `epochs` | Training epochs per batch | 2 |

### SAC Hyperparameters

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `policy_lr` | Learning rate for policy | 3e-4 |
| `q_lr` | Learning rate for Q-networks | 3e-4 |
| `alpha_lr` | Learning rate for alpha | 3e-4 |
| `buffer_size` | Replay buffer size | 1e6 |
| `batch_size` | Batch size for training | 256 |
| `gamma` | Discount factor | 0.99 |
| `tau` | Target network update rate | 0.005 |
| `autotune` | Whether to auto-tune entropy coefficient | True |
| `target_entropy_scale` | Scale for target entropy | 1.0 |

Sources: [mava/configs/system/q_learning/rec_iql.yaml](), [mava/configs/system/sable/ff_sable.yaml](), [mava/configs/system/sable/rec_sable.yaml]()

## Algorithm Selection Guide

When choosing which algorithm to use in Mava, consider the following factors:

1. **Observation Type**:
   - Fully observable: Feedforward networks are sufficient
   - Partially observable: Recurrent networks (REC-variants) are recommended

2. **Action Space**:
   - Discrete: All algorithms support discrete actions
   - Continuous: PPO, SAC, MAT, and SABLE support continuous actions

3. **Learning Paradigm**:
   - Independent learning (simpler): IPPO, IQL, ISAC
   - Centralized training (better coordination): MAPPO, QMIX, MASAC, HASAC, MAT, SABLE

4. **Environment Type**:
   - JAX environments: Use Anakin architecture
   - Non-JAX environments: Use Sebulba architecture

```mermaid
flowchart TD
    Start["Choose Algorithm"] --> ObsType{"Observation Type?"}
    ObsType -->|"Fully Observable"| ActionType1{"Action Space?"}
    ObsType -->|"Partially Observable"| ActionType2{"Action Space?"}
    
    ActionType1 -->|"Discrete"| Paradigm1{"Learning Paradigm?"}
    ActionType1 -->|"Continuous"| Paradigm2{"Learning Paradigm?"}
    
    ActionType2 -->|"Discrete"| Paradigm3{"Learning Paradigm?"}
    ActionType2 -->|"Continuous"| Paradigm4{"Learning Paradigm?"}
    
    Paradigm1 -->|"Independent"| FF_IPPO["FF-IPPO"] & FF_IQL["Not Implemented"]
    Paradigm1 -->|"Centralized"| FF_MAPPO["FF-MAPPO"] & FF_QMIX["Not Implemented"] & MAT1["MAT"]
    
    Paradigm2 -->|"Independent"| FF_IPPO_C["FF-IPPO"] & FF_ISAC["FF-ISAC"]
    Paradigm2 -->|"Centralized"| FF_MAPPO_C["FF-MAPPO"] & FF_MASAC["FF-MASAC"] & FF_HASAC["FF-HASAC"] & MAT2["MAT"] & FF_SABLE["FF-SABLE"]
    
    Paradigm3 -->|"Independent"| REC_IPPO["REC-IPPO"] & REC_IQL["REC-IQL"]
    Paradigm3 -->|"Centralized"| REC_MAPPO["REC-MAPPO"] & REC_QMIX["REC-QMIX"] & MAT3["MAT"]
    
    Paradigm4 -->|"Independent"| REC_IPPO_C["REC-IPPO"]
    Paradigm4 -->|"Centralized"| REC_MAPPO_C["REC-MAPPO"] & MAT4["MAT"] & REC_SABLE["REC-SABLE"]
```

Sources: [README.md:86-103]()

## Performance Benchmarks

Mava's algorithms have been benchmarked across multiple environments including:
- Multi-Robot Warehouse (15 scenarios)
- Level-based Foraging (7 scenarios)
- StarCraft Multi-Agent Challenge (11 scenarios)
- Connector (4 scenarios)
- Multi-Agent Brax (5 scenarios)
- Multi-Particle Environments (3 scenarios)

Each algorithm was tuned using 40 trials with the TPE optimizer and benchmarked over 10 seeds per scenario.

For detailed performance results and hyperparameters, refer to the [SABLE paper](https://arxiv.org/abs/2410.01706) and the associated [website](https://sites.google.com/view/sable-marl).

Sources: [README.md:118-144]()

## Running Algorithms

To run an algorithm in Mava, you can use the following command structure:

```bash
python mava/systems/<algorithm_family>/<architecture>/<algorithm_variant>.py env=<environment>
```

For example, to run FF-IPPO on the robot warehouse environment:

```bash
python mava/systems/ppo/anakin/ff_ippo.py env=rware
```

You can override configurations using Hydra's command-line interface:

```bash
python mava/systems/ppo/anakin/ff_ippo.py env=rware env/scenario=tiny-4ag
```

Sources: [README.md:64-82]()

---

# Page: Q-Learning Algorithms

# Q-Learning Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mava/configs/system/q_learning/rec_iql.yaml](mava/configs/system/q_learning/rec_iql.yaml)
- [mava/systems/ppo/anakin/ff_ippo.py](mava/systems/ppo/anakin/ff_ippo.py)
- [mava/systems/ppo/anakin/ff_mappo.py](mava/systems/ppo/anakin/ff_mappo.py)
- [mava/systems/ppo/anakin/rec_ippo.py](mava/systems/ppo/anakin/rec_ippo.py)
- [mava/systems/ppo/anakin/rec_mappo.py](mava/systems/ppo/anakin/rec_mappo.py)
- [mava/systems/q_learning/anakin/rec_iql.py](mava/systems/q_learning/anakin/rec_iql.py)
- [mava/systems/q_learning/anakin/rec_qmix.py](mava/systems/q_learning/anakin/rec_qmix.py)
- [mava/systems/q_learning/types.py](mava/systems/q_learning/types.py)
- [mava/systems/sable/anakin/ff_sable.py](mava/systems/sable/anakin/ff_sable.py)
- [mava/systems/sable/anakin/rec_sable.py](mava/systems/sable/anakin/rec_sable.py)
- [mava/systems/sac/anakin/ff_hasac.py](mava/systems/sac/anakin/ff_hasac.py)
- [mava/systems/sac/anakin/ff_isac.py](mava/systems/sac/anakin/ff_isac.py)
- [mava/systems/sac/anakin/ff_masac.py](mava/systems/sac/anakin/ff_masac.py)

</details>



## Purpose and Scope

This document provides detailed information about Q-Learning based multi-agent reinforcement learning algorithms implemented in Mava. It covers Independent Q-Learning (IQL) and QMIX, both with recurrent network support. For information about policy gradient algorithms like PPO, see [Policy Gradient Algorithms](#5.2), and for actor-critic methods like SAC, see [Actor-Critic Algorithms](#5.3).

## Overview of Q-Learning in Multi-Agent Systems

Q-Learning is a value-based reinforcement learning approach where agents learn to estimate expected future rewards for state-action pairs. In multi-agent systems, Q-Learning can be implemented in various ways, primarily differentiated by how much information is shared between agents.

```mermaid
flowchart TB
    subgraph "Q-Learning Approaches in Mava"
        direction LR
        MARL["Multi-Agent Q-Learning"] --> IQL["Independent Q-Learning (IQL)"]
        MARL --> CTDE["Centralized Training, Decentralized Execution (CTDE)"]
        
        IQL --> RIQL["Recurrent IQL"]
        CTDE --> RQMIX["Recurrent QMIX"]
    end
    
    class MARL,IQL,CTDE,RIQL,RQMIX node
```

Sources: [mava/systems/q_learning/anakin/rec_qmix.py], [mava/systems/q_learning/anakin/rec_iql.py], [mava/systems/q_learning/types.py]

## Shared Architecture Components

Both Q-Learning algorithms in Mava share common components and follow a similar structure:

```mermaid
flowchart TB
    subgraph "Core Q-Learning Components"
        direction TB
        ActionSelection["Action Selection\n(ε-greedy policy)"] --> EnvironmentStep
        EnvironmentStep["Environment Step"] --> TransitionStorage["Transition Storage\n(Replay Buffer)"]
        TransitionStorage --> ExpSampling["Experience Sampling"]
        ExpSampling --> QUpdate["Q-Network Update"]
        QUpdate --> TargetUpdate["Target Network Update"]
        TargetUpdate --> ActionSelection
    end
    
    subgraph "Shared Data Types"
        Transition["Transition Type\n(obs, action, reward, terminal, next_obs)"]
        QNetParams["QNetParams\n(online, target)"]
        QMIXParams["QMIXParams\n(online, target, mixer_online, mixer_target)"]
        ActionState["ActionState\n(selection state, env state, buffer state, obs)"]
    end
    
    Transition -.-> TransitionStorage
    QNetParams & QMIXParams -.-> QUpdate & TargetUpdate
    ActionState -.-> ActionSelection
```

Sources: [mava/systems/q_learning/types.py:28-111]

### Common Implementation Components

1. **Double Q-Learning**: Both algorithms use double Q-learning to reduce overestimation bias:
   - An online network for action selection
   - A target network for value estimation

2. **Experience Replay**: Transitions are stored in a replay buffer and sampled for training
   - Uses `TrajectoryBuffer` from Flashbax for efficient storage and retrieval
   - Supports recurrent networks with sequence sampling

3. **Target Network Updates**: 
   - Supports both hard updates (periodic copying) and soft updates (Polyak averaging)
   - Controlled by configuration parameters `hard_update`, `update_period`, and `tau`

4. **ε-greedy Exploration**:
   - Decaying exploration rate from initial value to minimum
   - Configured via `eps_min` and `eps_decay` parameters

Sources: [mava/systems/q_learning/anakin/rec_qmix.py:229-231], [mava/systems/q_learning/anakin/rec_iql.py:114-116], [mava/configs/system/q_learning/rec_iql.yaml:26-34]

## Independent Q-Learning (IQL)

Independent Q-Learning is the simplest approach to multi-agent Q-learning where each agent learns independently without considering other agents.

### Key Characteristics

- Each agent has its own Q-network
- Agents observe only their local observations
- Agents select actions based only on their own policies
- No information sharing between agents during training
- Simple but can suffer from non-stationarity (other agents become part of the environment)

### IQL System Architecture

```mermaid
flowchart TB
    subgraph "Recurrent IQL Architecture"
        direction LR
        Observations["Observations"] --> |"Per-Agent"| RNN["Recurrent Q-Network"]
        RNN --> |"Per-Agent"| QValues["Q-Values"]
        QValues --> |"ε-greedy"| Actions["Actions"]
        Actions --> Environment["Environment"]
        Environment --> Observations
        
        Transitions["Replay Buffer"] --> |"Sample"| SequenceBatch["Sequence Batch"]
        SequenceBatch --> Loss["Q-Learning Loss"]
        Loss --> |"Gradient Update"| RNN
    end
    
    subgraph "Network Structure"
        ObsInput["Observation Input"] --> PreTorso["Pre-Torso MLP"]
        PreTorso --> RecurrentLayer["GRU Cell"]
        RecurrentLayer --> PostTorso["Post-Torso MLP"]
        PostTorso --> ActionValues["Action Values"]
    end
```

Sources: [mava/systems/q_learning/anakin/rec_iql.py:57-177], [mava/systems/q_learning/anakin/rec_iql.py:282-373]

### IQL Implementation Highlights

1. **Recurrent Q-Network**:
   - Processes sequences of observations through a GRU cell
   - Maintains hidden state for temporal dependencies
   - Network structure includes pre-torso MLP, recurrent layer, and post-torso MLP
   
2. **Q-Function Update**:
   - Uses Double DQN approach for target calculation
   - Target is `reward + (1-terminal) * gamma * Q_target(next_obs, argmax_a Q_online(next_obs, a))`
   - Updates are performed on sampled trajectory sequences

3. **Action Selection**:
   ```python
   def select_eps_greedy_action(action_selection_state, obs, term_or_trunc):
       # Epsilon calculation with decay
       eps = max(eps_min, 1 - (t / eps_decay) * (1 - eps_min))
       
       # Apply Q-network to get distribution
       next_hidden_state, eps_greedy_dist = q_net.apply(params, hidden_state, (obs, term_or_trunc), eps)
       
       # Sample action
       action = eps_greedy_dist.sample(seed=explore_key)
       
       return next_action_selection_state, action
   ```

Sources: [mava/systems/q_learning/anakin/rec_iql.py:210-237], [mava/systems/q_learning/anakin/rec_iql.py:299-378]

## QMIX

QMIX is a Centralized Training, Decentralized Execution (CTDE) algorithm that allows value function factorization while maintaining a consistent global optimum.

### Key Characteristics

- Individual agents have their own Q-networks
- A mixer network combines individual Q-values into a joint Q-value
- Mixer ensures monotonicity (∂Q_total/∂Q_agent ≥ 0)
- Uses global state information during training
- Only requires local observations during execution

### QMIX System Architecture

```mermaid
flowchart TB
    subgraph "Recurrent QMIX Architecture"
        direction TB
        Observations["Agent Observations"] --> |"Per-Agent"| AgentQNets["Agent Q-Networks"]
        AgentQNets --> |"Per-Agent"| QValues["Individual Q-Values"]
        
        subgraph "Training Only"
            QValues --> MixerNetwork["Mixer Network"]
            GlobalState["Global State"] --> MixerNetwork
            MixerNetwork --> JointQValue["Joint Q-Value"]
            JointQValue --> |"Used for Training"| QLearningLoss["Q-Learning Loss"]
        end
        
        QValues --> |"Per-Agent\nArgmax(Q)"| Actions["Agent Actions"]
        Actions --> Environment["Environment"]
        Environment --> Observations
        Environment --> GlobalState
    end
```

Sources: [mava/systems/q_learning/anakin/rec_qmix.py:107-228], [mava/systems/q_learning/anakin/rec_qmix.py:330-413]

### QMIX Implementation Details

1. **Mixer Network**:
   - Takes individual agent Q-values and global state as input
   - Outputs a joint Q-value for the entire team
   - Enforces monotonicity (non-decreasing in all agent Q-values)
   - Implemented using `QMixingNetwork` class

2. **Training Process**:
   - Agents select greedy actions based on their local observations
   - Transitions include individual observations, actions, joint reward, and next observations
   - Training uses both agent networks and mixer network
   - Target calculation includes target mixer network

3. **Double Q-Learning Target Calculation**:
   ```
   # Get greedy next actions using online network
   next_action = next_greedy_dist.mode()
   
   # Get Q-values for these actions using target network
   next_q_vals_target = q_net.apply(params.target, ...)
   
   # Use target mixer to get joint Q-value
   next_q_val = mixer.apply(params.mixer_target, next_q_val, next_obs.global_state)
   
   # Calculate TD target
   target_q_val = reward + (1.0 - next_done) * gamma * next_q_val
   ```

4. **Cooperative Setting**:
   - QMIX is designed for cooperative settings where agents share a common reward
   - In the implementation, individual agent rewards are averaged: `reward = jnp.mean(next_timestep.reward, axis=-1, keepdims=True)`

Sources: [mava/systems/q_learning/anakin/rec_qmix.py:126-144], [mava/systems/q_learning/anakin/rec_qmix.py:387-411]

## Network Architecture

Both algorithms use recurrent neural networks to handle partial observability and temporal dependencies:

```mermaid
flowchart TB
    subgraph "Recurrent Q-Network Architecture"
        direction TB
        Input["Input\n(obs_t, hidden_t-1)"] --> PreTorso["Pre-Torso\n(MLP Embedding)"]
        PreTorso --> |"Embedded Observation"| RecurrentCore["Recurrent Core\n(GRU Cell)"]
        RecurrentCore --> |"hidden_t"| PostTorso["Post-Torso\n(MLP)"]
        PostTorso --> ActionValues["Action Values\n(Q-Values)"]
        RecurrentCore --> |"For Next Step"| HiddenState["Hidden State"]
    end
    
    subgraph "QMIX Mixer Network"
        direction TB
        AgentQs["Agent Q-Values"] --> Hypernetwork["Hypernetwork"]
        GlobalState["Global State"] --> Hypernetwork
        Hypernetwork --> |"Weights\n& Biases"| MixingNetwork["Mixing Network\nWith Non-Negative Weights"]
        AgentQs --> MixingNetwork
        MixingNetwork --> JointQValue["Joint Q-Value"]
    end
```

Sources: [mava/networks/base.py], [mava/networks.py], [mava/systems/q_learning/anakin/rec_qmix.py:105-117], [mava/systems/q_learning/anakin/rec_iql.py:102-116]

## Learning Parameters

Key hyperparameters for Q-learning algorithms in Mava:

| Parameter | Description | Default (IQL) |
|-----------|-------------|---------------|
| `buffer_size` | Size of the replay buffer | 1000 |
| `min_buffer_size` | Minimum transitions before learning starts | 32 |
| `sample_batch_size` | Number of transitions sampled per update | 32 |
| `sample_sequence_length` | Length of trajectory sequences sampled | 32 |
| `q_lr` | Learning rate for Q-networks | 3e-4 |
| `gamma` | Discount factor | 0.99 |
| `tau` | Soft update coefficient for target networks | 0.01 |
| `hard_update` | Whether to use hard updates instead of soft | False |
| `update_period` | Update period for hard updates | 200 |
| `eps_min` | Minimum exploration rate | 0.05 |
| `eps_decay` | Number of steps to decay epsilon | 1e5 |

Sources: [mava/configs/system/q_learning/rec_iql.yaml:10-38]

## Usage and Integration

Q-Learning algorithms in Mava are integrated into the broader architecture using the following pattern:

1. **Initialization**:
   - Create environments, networks, optimizers, and replay buffer
   - Initialize learner state with parameters and buffers

2. **Learning Loop**:
   - Act in the environment following epsilon-greedy policy
   - Store transitions in replay buffer
   - Sample batches from buffer and update Q-networks
   - Update target networks
   - Evaluate policy periodically

3. **Execution**:
   - After training, use only the agent Q-networks
   - In QMIX, the mixer network is only used during training

Sources: [mava/systems/q_learning/anakin/rec_qmix.py:546-667], [mava/systems/q_learning/anakin/rec_iql.py:535-669]

## Comparison of Q-Learning Algorithms

| Feature | Recurrent IQL | Recurrent QMIX |
|---------|---------------|---------------|
| Learning Approach | Independent | Centralized Training, Decentralized Execution |
| State Information | Local observations only | Local observations + global state |
| Network Structure | Individual Q-networks | Individual Q-networks + Mixer network |
| Value Function | Per-agent Q-values | Joint Q-value factorized into per-agent contributions |
| Coordination | Implicit (through environment) | Explicit (through mixer) |
| Scalability | Better for many agents | More complex with increasing agents |
| Suitable For | General MARL tasks | Cooperative tasks with shared reward |

Sources: [mava/systems/q_learning/anakin/rec_qmix.py], [mava/systems/q_learning/anakin/rec_iql.py]

## Implementation Challenges and Optimizations

1. **Efficient JAX Implementation**:
   - Careful management of array shapes and axes
   - Use of `jax.vmap` and `jax.pmap` for vectorization
   - Memory-efficient implementation of recurrent networks

2. **Replay Buffer Handling**:
   - Special handling for recurrent networks requiring sequence data
   - Efficient implementation using Flashbax trajectory buffer

3. **State Management**:
   - Complex state handling for recurrent networks across time steps
   - Proper resetting of hidden states on episode boundaries

Sources: [mava/systems/q_learning/anakin/rec_qmix.py:77-97], [mava/systems/q_learning/anakin/rec_iql.py:282-298]

## Conclusion

Mava provides efficient implementations of key Q-learning algorithms for multi-agent reinforcement learning, with support for recurrent networks to handle partial observability. The implementations follow a common structure while accommodating the specific requirements of each algorithm, with a focus on JAX-based efficiency and scalability.

---

# Page: Policy Gradient Algorithms

# Policy Gradient Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [mava/systems/ppo/anakin/ff_ippo.py](mava/systems/ppo/anakin/ff_ippo.py)
- [mava/systems/ppo/anakin/ff_mappo.py](mava/systems/ppo/anakin/ff_mappo.py)
- [mava/systems/ppo/anakin/rec_ippo.py](mava/systems/ppo/anakin/rec_ippo.py)
- [mava/systems/ppo/anakin/rec_mappo.py](mava/systems/ppo/anakin/rec_mappo.py)
- [mava/systems/q_learning/anakin/rec_iql.py](mava/systems/q_learning/anakin/rec_iql.py)
- [mava/systems/q_learning/anakin/rec_qmix.py](mava/systems/q_learning/anakin/rec_qmix.py)
- [mava/systems/q_learning/types.py](mava/systems/q_learning/types.py)
- [mava/systems/sable/anakin/ff_sable.py](mava/systems/sable/anakin/ff_sable.py)
- [mava/systems/sable/anakin/rec_sable.py](mava/systems/sable/anakin/rec_sable.py)
- [mava/systems/sac/anakin/ff_hasac.py](mava/systems/sac/anakin/ff_hasac.py)
- [mava/systems/sac/anakin/ff_isac.py](mava/systems/sac/anakin/ff_isac.py)
- [mava/systems/sac/anakin/ff_masac.py](mava/systems/sac/anakin/ff_masac.py)

</details>



## Purpose and Scope

This page documents the policy gradient algorithms implemented in Mava, focusing on Proximal Policy Optimization (PPO) variants. These implementations include both independent (IPPO) and multi-agent (MAPPO) approaches with feedforward and recurrent neural network architectures. For actor-critic algorithms like SAC, see [Actor-Critic Algorithms](#5.3).

## Overview of Policy Gradient Methods

Policy gradient methods are a family of reinforcement learning algorithms that directly optimize the policy by estimating the gradient of expected return with respect to the policy parameters. Unlike value-based methods (see [Q-Learning Algorithms](#5.1)), policy gradient methods can naturally handle continuous action spaces and learn stochastic policies.

```mermaid
flowchart TB
    subgraph "Multi-Agent Policy Gradient Algorithms in Mava"
        direction TB
        PG["Policy Gradient Methods"]
        PPO["Proximal Policy Optimization (PPO)"]
        
        subgraph "Network Architectures"
            FF["Feedforward Networks"]
            RNN["Recurrent Networks"]
        end
        
        subgraph "Training Paradigms"
            IND["Independent Learning"]
            CENT["Centralized Training\nDecentralized Execution"]
        end
        
        PG --> PPO
        
        PPO & IND --> IPPO["IPPO\n(Independent PPO)"]
        PPO & CENT --> MAPPO["MAPPO\n(Multi-Agent PPO)"]
        
        IPPO & FF --> FF_IPPO["FF-IPPO"]
        IPPO & RNN --> REC_IPPO["Recurrent IPPO"]
        MAPPO & FF --> FF_MAPPO["FF-MAPPO"]
        MAPPO & RNN --> REC_MAPPO["Recurrent MAPPO"]
    end
```

Sources: 
- [mava/systems/ppo/anakin/ff_ippo.py]()
- [mava/systems/ppo/anakin/rec_ippo.py]()
- [mava/systems/ppo/anakin/ff_mappo.py]()
- [mava/systems/ppo/anakin/rec_mappo.py]()

## Key Implementations

Mava provides four main PPO algorithm variants:

| Algorithm | Training Paradigm | Network Type | Implementation File |
|-----------|-------------------|--------------|---------------------|
| FF-IPPO   | Independent       | Feedforward  | `ff_ippo.py`        |
| Rec-IPPO  | Independent       | Recurrent    | `rec_ippo.py`       |
| FF-MAPPO  | Centralized       | Feedforward  | `ff_mappo.py`       |
| Rec-MAPPO | Centralized       | Recurrent    | `rec_mappo.py`      |

### Independent vs. Centralized Training

* **Independent PPO (IPPO)**: Each agent maintains its own policy and critic networks, learning independently without sharing information with other agents.
* **Multi-Agent PPO (MAPPO)**: Employs centralized training with decentralized execution, where critics have access to global information during training, but actors only use local observations during execution.

### Feedforward vs. Recurrent Architectures

* **Feedforward**: Simpler architecture that processes current observations without memory of past states.
* **Recurrent**: Uses recurrent networks (RNNs) to maintain memory of previous observations, enabling better performance in partially observable environments.

## Implementation Architecture

### System Components

```mermaid
flowchart TD
    subgraph "PPO System Architecture"
        direction LR
        Config["Configuration\n(Hydra)"]
        Env["Environment Interface"]
        Networks["Neural Networks"]
        
        subgraph "Networks"
            Actor["Actor Network"]
            Critic["Critic Network"]
        end
        
        subgraph "Training Components"
            Learner["Learner Function"]
            OptState["Optimizer States"]
            TrainStep["Update Step Function"]
            GAE["Advantage Estimation"]
            LossFn["PPO Loss Functions"]
        end
        
        subgraph "Execution Components"
            EnvStep["Environment Step"]
            ActionSelect["Action Selection"]
            Evaluation["Policy Evaluation"]
        end
        
        Config --> Env
        Config --> Networks
        Config --> Learner
        
        EnvStep --> TrainStep
        Networks --> ActionSelect
        ActionSelect --> EnvStep
        TrainStep --> GAE
        GAE --> LossFn
        LossFn --> TrainStep
        TrainStep --> OptState
        OptState --> Networks
        Networks --> Evaluation
    end
```

Sources:
- [mava/systems/ppo/anakin/ff_ippo.py:45-295]()
- [mava/systems/ppo/anakin/rec_ippo.py:60-394]()

### Core Data Types

The implementation uses various named tuples to organize the system state:

```mermaid
classDiagram
    class LearnerState {
        +Params params
        +OptStates opt_states
        +PRNGKey key
        +State env_state
        +TimeStep timestep
        +Array dones
    }
    
    class RNNLearnerState {
        +Params params
        +OptStates opt_states
        +PRNGKey key
        +State env_state
        +TimeStep timestep
        +Array dones
        +HiddenStates hstates
    }
    
    class Params {
        +FrozenDict actor_params
        +FrozenDict critic_params
    }
    
    class OptStates {
        +OptState actor_opt_state
        +OptState critic_opt_state
    }
    
    class HiddenStates {
        +Array policy_hidden_state
        +Array critic_hidden_state
    }
    
    class PPOTransition {
        +Array done
        +Array action
        +Array value
        +Array reward
        +Array log_prob
        +Observation obs
    }
    
    LearnerState --> Params
    LearnerState --> OptStates
    RNNLearnerState --|> LearnerState
    RNNLearnerState --> HiddenStates
```

Sources:
- [mava/systems/ppo/types.py]()

## Core Algorithm Components

### PPO Loss Functions

Both IPPO and MAPPO use the same core PPO loss functions:

1. **Actor Loss**: Implements the clipped surrogate objective of PPO
2. **Critic Loss**: Uses a clipped value function loss
3. **Entropy Bonus**: Encourages exploration through policy entropy

```mermaid
flowchart LR
    subgraph "PPO Loss Functions"
        direction TB
        
        subgraph "Actor Loss"
            Ratio["Policy Ratio\nπ_new(a|s)/π_old(a|s)"]
            Adv["Advantages"]
            ClipRatio["Clipped Ratio\nmin(ratio, clip(ratio, 1-ε, 1+ε))"]
            ActorLoss["Actor Loss\n-min(ratio*adv, clip*adv)"]
            
            Ratio & Adv --> ClipRatio
            ClipRatio --> ActorLoss
        end
        
        subgraph "Critic Loss"
            Value["Value Prediction"]
            Target["Value Target"]
            ClipValue["Clipped Value\nV + clip(V' - V, -ε, ε)"]
            CriticLoss["Critic Loss\nmax(MSE(V', target), MSE(clip, target))"]
            
            Value & Target --> ClipValue
            ClipValue --> CriticLoss
        end
        
        subgraph "Entropy"
            EntropyCalc["Policy Entropy"]
            EntropyBonus["Entropy Bonus\nent_coef * entropy"]
            
            EntropyCalc --> EntropyBonus
        end
        
        TotalLoss["Total Loss\nactor_loss - entropy_bonus + vf_coef * critic_loss"]
        
        ActorLoss --> TotalLoss
        EntropyBonus --> TotalLoss
        CriticLoss --> TotalLoss
    end
```

Sources:
- [mava/systems/ppo/anakin/ff_ippo.py:122-174]()
- [mava/systems/ppo/anakin/rec_ippo.py:177-231]()
- [mava/systems/ppo/anakin/ff_mappo.py:122-172]()
- [mava/systems/ppo/anakin/rec_mappo.py:176-232]()

### Generalized Advantage Estimation (GAE)

The implementations use GAE to calculate advantages:

```mermaid
flowchart LR
    subgraph "Generalized Advantage Estimation"
        Rewards["Rewards"]
        Values["Value Estimates"]
        NextValue["Bootstrap Value"]
        Terminal["Terminal States"]
        
        Delta["TD Error\nδ = r + γV(s') - V(s)"]
        GAE["GAE\nA = δ + γλ(1-done)A'"]
        Targets["Value Targets\nA + V(s)"]
        
        Rewards & Values & NextValue & Terminal --> Delta
        Delta --> GAE
        GAE & Values --> Targets
    end
```

Sources:
- [mava/utils/multistep.py]()
- [mava/systems/ppo/anakin/ff_ippo.py:110-113]()
- [mava/systems/ppo/anakin/rec_ippo.py:130-165]()

## Training Process

The training process follows these steps:

```mermaid
sequenceDiagram
    participant Config as Configuration
    participant Learner as Learner Function
    participant Env as Environment
    participant Buffer as Trajectory
    participant Net as Networks
    participant Opt as Optimizer
    
    Config->>Learner: Initialize with parameters
    
    loop For each evaluation period
        loop For num_updates_per_eval
            Learner->>Net: Get current policy
            Net-->>Learner: Return policy
            Learner->>Env: Step environment for rollout_length
            Env-->>Learner: Return transitions
            Learner->>Buffer: Store trajectory
            Learner->>Learner: Calculate advantages
            
            loop For ppo_epochs
                Learner->>Buffer: Sample minibatches
                loop For each minibatch
                    Learner->>Net: Forward pass
                    Learner->>Learner: Compute losses
                    Learner->>Opt: Update network parameters
                    Opt-->>Net: Apply updates
                end
            end
        end
        
        Learner->>Net: Get evaluation policy
        Net-->>Learner: Return policy
        Learner->>Env: Evaluate policy
        Env-->>Learner: Return metrics
        Learner->>Learner: Log metrics
    end
```

Sources:
- [mava/systems/ppo/anakin/ff_ippo.py:265-294]()
- [mava/systems/ppo/anakin/rec_ippo.py:362-392]()
- [mava/systems/ppo/anakin/ff_mappo.py:265-294]()
- [mava/systems/ppo/anakin/rec_mappo.py:364-392]()

## Implementation Details

### Code Structure Comparison

Here's a comparison of the code structure between different PPO variants:

```mermaid
flowchart TD
    subgraph "Common Components Across PPO Variants"
        direction TB
        init["learner_setup()\nInitialize networks, optimizers"]
        get_fn["get_learner_fn()\nDefine learning functions"]
        update["_update_step()\nRollout and update"]
        env_step["_env_step()\nStep environment"]
        loss["loss functions\nActor/critic losses"]
        update_epoch["_update_epoch()\nEpoch iterations"]
        minibatch["_update_minibatch()\nMinibatch updates"]
    end
    
    subgraph "FF-IPPO/MAPPO Specific"
        ff_actor["FeedForwardActor"]
        ff_critic["FeedForwardValueNet"]
        ff_eval["make_ff_eval_act_fn()"]
    end
    
    subgraph "Rec-IPPO/MAPPO Specific"
        rec_actor["RecurrentActor"]
        rec_critic["RecurrentValueNet"]
        rec_eval["make_rec_eval_act_fn()"]
        hidden["HiddenStates management"]
    end
    
    subgraph "IPPO vs MAPPO Difference"
        ippo_critic["Independent critic\neach agent has own critic"]
        mappo_critic["Centralized critic\naccesses all agents' data"]
    end
    
    init --> get_fn
    get_fn --> update
    update --> env_step
    update --> loss
    update --> update_epoch
    update_epoch --> minibatch
    
    ff_actor & ff_critic --> ff_eval
    rec_actor & rec_critic --> rec_eval
    rec_eval --> hidden
    
    FF-IPPO/MAPPO Specific --> ippo_critic & mappo_critic
    Rec-IPPO/MAPPO Specific --> ippo_critic & mappo_critic
```

Sources:
- [mava/systems/ppo/anakin/ff_ippo.py:298-420]()
- [mava/systems/ppo/anakin/rec_ippo.py:395-531]()
- [mava/systems/ppo/anakin/ff_mappo.py:298-420]()
- [mava/systems/ppo/anakin/rec_mappo.py:397-493]()

### Key Differences Between Variants

#### Independent vs. Centralized Critics

```mermaid
flowchart LR
    subgraph "IPPO Critic Structure"
        ippo_agent1["Agent 1\nObservation"]
        ippo_agent2["Agent 2\nObservation"]
        
        ippo_critic1["Critic 1"]
        ippo_critic2["Critic 2"]
        
        ippo_agent1 --> ippo_critic1
        ippo_agent2 --> ippo_critic2
    end
    
    subgraph "MAPPO Critic Structure"
        mappo_agent1["Agent 1\nObservation"]
        mappo_agent2["Agent 2\nObservation"]
        mappo_global["Global State"]
        
        mappo_critic["Centralized Critic"]
        
        mappo_agent1 & mappo_agent2 & mappo_global --> mappo_critic
    end
```

Sources:
- [mava/systems/ppo/anakin/ff_ippo.py:318]()
- [mava/systems/ppo/anakin/ff_mappo.py:318-430]()

#### Feedforward vs. Recurrent Processing

```mermaid
flowchart LR
    subgraph "Feedforward Network Flow"
        ff_obs["Current Observation"]
        ff_actor["Actor Network"]
        ff_critic["Critic Network"]
        
        ff_obs --> ff_actor
        ff_obs --> ff_critic
        ff_actor --> ff_action["Action"]
        ff_critic --> ff_value["Value"]
    end
    
    subgraph "Recurrent Network Flow"
        rec_obs["Current Observation"]
        rec_done["Terminal Flag"]
        rec_hstate["Hidden State"]
        
        rec_actor["Actor Network\n(RNN)"]
        rec_critic["Critic Network\n(RNN)"]
        
        rec_obs & rec_done & rec_hstate --> rec_actor
        rec_obs & rec_done & rec_hstate --> rec_critic
        
        rec_actor --> rec_next_hstate["Updated Hidden State"]
        rec_actor --> rec_action["Action"]
        rec_critic --> rec_value["Value"]
    end
```

Sources:
- [mava/systems/ppo/anakin/ff_ippo.py:84-88]()
- [mava/systems/ppo/anakin/rec_ippo.py:108-118]()

## Configuration and Usage

The PPO implementations are configured using Hydra. Key parameters include:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `system.gamma` | Discount factor | 0.99 |
| `system.gae_lambda` | GAE parameter | 0.95 |
| `system.clip_eps` | PPO clipping parameter | 0.2 |
| `system.ent_coef` | Entropy coefficient | 0.01 |
| `system.vf_coef` | Value function coefficient | 0.5 |
| `system.ppo_epochs` | Number of PPO epochs | 4-10 |
| `system.rollout_length` | Steps per rollout | 128-2048 |
| `system.num_minibatches` | Minibatches per epoch | 4-32 |
| `network.hidden_state_dim` | RNN hidden state size | 64-256 |

Sources:
- [mava/systems/ppo/anakin/ff_ippo.py:600-614]()
- [mava/systems/ppo/anakin/rec_ippo.py:671-687]()

## Evaluation and Metrics

The policy gradient implementations track several key metrics:

| Metric | Description |
|--------|-------------|
| `actor_loss` | Loss of the actor network |
| `value_loss` | Loss of the critic/value network |
| `entropy` | Entropy of the policy |
| `episode_return` | Total reward per episode |
| `episode_length` | Length of episodes |
| `steps_per_second` | Training throughput |

Sources:
- [mava/systems/ppo/anakin/ff_ippo.py:222-232]()
- [mava/systems/ppo/anakin/rec_ippo.py:284-291]()

---

# Page: Actor-Critic Algorithms

# Actor-Critic Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mava/configs/system/sac/ff_isac.yaml](mava/configs/system/sac/ff_isac.yaml)
- [mava/configs/system/sac/ff_masac.yaml](mava/configs/system/sac/ff_masac.yaml)
- [mava/systems/ppo/anakin/ff_ippo.py](mava/systems/ppo/anakin/ff_ippo.py)
- [mava/systems/ppo/anakin/ff_mappo.py](mava/systems/ppo/anakin/ff_mappo.py)
- [mava/systems/ppo/anakin/rec_ippo.py](mava/systems/ppo/anakin/rec_ippo.py)
- [mava/systems/ppo/anakin/rec_mappo.py](mava/systems/ppo/anakin/rec_mappo.py)
- [mava/systems/q_learning/anakin/rec_iql.py](mava/systems/q_learning/anakin/rec_iql.py)
- [mava/systems/q_learning/anakin/rec_qmix.py](mava/systems/q_learning/anakin/rec_qmix.py)
- [mava/systems/q_learning/types.py](mava/systems/q_learning/types.py)
- [mava/systems/sable/anakin/ff_sable.py](mava/systems/sable/anakin/ff_sable.py)
- [mava/systems/sable/anakin/rec_sable.py](mava/systems/sable/anakin/rec_sable.py)
- [mava/systems/sac/anakin/ff_hasac.py](mava/systems/sac/anakin/ff_hasac.py)
- [mava/systems/sac/anakin/ff_isac.py](mava/systems/sac/anakin/ff_isac.py)
- [mava/systems/sac/anakin/ff_masac.py](mava/systems/sac/anakin/ff_masac.py)
- [mava/wrappers/auto_reset_wrapper.py](mava/wrappers/auto_reset_wrapper.py)

</details>



This page documents the actor-critic algorithms implemented in Mava. Actor-critic methods combine policy-based (actor) and value-based (critic) approaches to reinforcement learning. In Mava, these algorithms include independent and centralized variants of Soft Actor-Critic (SAC), as well as the SABLE architecture which utilizes an actor-critic structure. For policy gradient algorithms like PPO, see [Policy Gradient Algorithms](#5.2).

## Overview of Actor-Critic Methods

Actor-critic methods maintain two separate networks:
1. **Actor** (policy network): Learns to select actions by directly optimizing the policy
2. **Critic** (value network): Evaluates actions by estimating their value or advantage

This separation allows for more stable learning compared to pure policy gradient methods, as the critic provides a lower-variance baseline for policy updates.

```mermaid
graph TD
    subgraph "Actor-Critic Architecture"
        ENV["Environment"]
        ACTOR["Actor (Policy)"]
        CRITIC["Critic (Value)"]
        ENV -->|"Observation"| ACTOR
        ENV -->|"Observation"| CRITIC
        ACTOR -->|"Action"| ENV
        ENV -->|"Reward"| CRITIC
        CRITIC -->|"Value Estimate"| ACTOR
        ACTOR -->|"Update"| ACTOR
        CRITIC -->|"Update"| CRITIC
    end
```

Sources: 
- [mava/systems/sac/anakin/ff_isac.py:211-263]()
- [mava/systems/sac/anakin/ff_masac.py:211-263]()

## Soft Actor-Critic (SAC) Variants

Mava implements three main variants of Soft Actor-Critic, each with different training approaches for multi-agent environments:

```mermaid
graph TD
    SAC["Soft Actor-Critic (SAC)"]
    SAC --> ISAC["Independent SAC (ISAC)"]
    SAC --> MASAC["Multi-Agent SAC (MASAC)"]
    SAC --> HASAC["Heterogeneous Agent SAC (HASAC)"]
    
    subgraph "Training Approach"
        ISAC -->|"Trains"| IndepQ["Independent Q-Networks"]
        MASAC -->|"Trains"| CentQ["Centralized Q-Networks"]
        HASAC -->|"Trains"| HetQ["Agent-Specific Q-Networks"]
    end
    
    subgraph "Policy Structure"
        ISAC --> IndPolicy["Separate policies per agent"]
        MASAC --> CentPolicy["Decentralized execution with\ncentralized critic"]
        HASAC --> HetPolicy["Different policies for\ndifferent agent types"]
    end
```

Sources:
- [mava/systems/sac/anakin/ff_isac.py:58-209]()
- [mava/systems/sac/anakin/ff_masac.py:59-209]()
- [mava/systems/sac/anakin/ff_hasac.py:73-252]()

### Independent SAC (ISAC)

ISAC treats each agent as an independent learner with its own actor and critic networks. Each agent learns independently without considering other agents' behaviors.

Key features:
- Each agent maintains its own actor and critic networks
- No information sharing between agents during training
- Simple to implement but may struggle in highly cooperative tasks

Sources:
- [mava/systems/sac/anakin/ff_isac.py:58-209]()
- [mava/configs/system/sac/ff_isac.yaml:1-38]()

### Multi-Agent SAC (MASAC)

MASAC uses a centralized critic that has access to all agents' observations and actions, while maintaining decentralized actors for execution.

Key features:
- Decentralized execution with centralized training (CTDE)
- Critic has access to global state and joint actions
- Better suited for cooperative tasks than ISAC

Sources:
- [mava/systems/sac/anakin/ff_masac.py:59-209]()
- [mava/configs/system/sac/ff_masac.yaml:1-38]()

### Heterogeneous Agent SAC (HASAC)

HASAC is designed for scenarios with heterogeneous agent types, allowing different agents to have different network architectures or learning parameters.

Key features:
- Support for agents with different capabilities or roles
- Per-agent actor networks with potentially different architectures
- Centralized critic with awareness of agent types

Sources:
- [mava/systems/sac/anakin/ff_hasac.py:73-252]()

## Core Components

The actor-critic algorithms in Mava share several key components:

```mermaid
graph TB
    subgraph "SAC Architecture Components"
        direction LR
        NET["Networks"]
        REPLAY["Replay Buffer"]
        OPT["Optimizers"]
        PARAMS["Parameters"]
        
        NET --> |"Contains"| ACTOR["Actor Network"]
        NET --> |"Contains"| QNET["Q-Networks"]
        
        PARAMS --> |"Contains"| ACTOR_PARAMS["Actor Parameters"]
        PARAMS --> |"Contains"| Q_PARAMS["Q-Network Parameters"]
        PARAMS --> |"Contains"| ALPHA["Log Alpha"]
        
        OPT --> |"Contains"| ACTOR_OPT["Actor Optimizer"]
        OPT --> |"Contains"| Q_OPT["Q-Networks Optimizer"]
        OPT --> |"Contains"| ALPHA_OPT["Alpha Optimizer"]
        
        REPLAY --> |"Stores"| TRANS["Transitions"]
    end
```

Sources:
- [mava/systems/sac/anakin/ff_isac.py:58-209]()
- [mava/systems/sac/anakin/ff_masac.py:59-209]()
- [mava/systems/sac/anakin/ff_hasac.py:98-253]()

### Network Architecture

Each algorithm uses two types of networks:

1. **Actor Network**: Implements the policy that maps observations to actions
2. **Q-Networks**: Two Q-networks are maintained for each critic (to reduce overestimation bias)

Sources:
- [mava/systems/sac/anakin/ff_isac.py:112-123]()
- [mava/systems/sac/anakin/ff_masac.py:114-128]()
- [mava/systems/sac/anakin/ff_hasac.py:154-170]()

### Parameter Structure

The parameters are organized in a structured way using named tuples:

```
SacParams
├── actor_params: Parameters for actor networks
├── q: QValsAndTarget
│   ├── online: QVals
│   │   ├── q1: Q-network 1 parameters
│   │   └── q2: Q-network 2 parameters
│   └── target: QVals
│       ├── q1: Target Q-network 1 parameters
│       └── q2: Target Q-network 2 parameters
└── log_alpha: Log of the temperature parameter
```

Sources:
- [mava/systems/sac/anakin/ff_isac.py:142-145]()
- [mava/systems/sac/anakin/ff_masac.py:143-145]()
- [mava/systems/sac/anakin/ff_hasac.py:186]()
- [mava/systems/sac/types.py:1-113]()

### Training Process

SAC algorithms follow a typical actor-critic training process with some key differences:

```mermaid
flowchart TD
    Init["Initialize networks and buffers"] --> Collect["Collect experience\nwith initial exploration"]
    Collect --> Sample["Sample batch from\nreplay buffer"]
    Sample --> TrainCritic["Update critic networks\nusing TD learning"]
    TrainCritic --> TrainActor["Update actor network\nto maximize expected return\nand entropy"]
    TrainActor --> TrainAlpha["Update temperature parameter\nto achieve target entropy"]
    TrainAlpha --> UpdateTargets["Soft update of\ntarget networks"]
    UpdateTargets --> Sample
    
    subgraph "Entropy Regularization"
        TrainActor
        TrainAlpha
    end
```

Sources:
- [mava/systems/sac/anakin/ff_isac.py:264-402]()
- [mava/systems/sac/anakin/ff_masac.py:264-424]()
- [mava/systems/sac/anakin/ff_hasac.py:254-427]()

## SABLE Architecture

SABLE (State-Action-Based Long-term memory Encoding) is a memory-based architecture that also utilizes an actor-critic structure. It can be implemented with either feedforward or recurrent networks.

Key components:
- Memory mechanism for storing agent interactions
- Actor-critic training with PPO-style updates
- Support for both feedforward and recurrent variants

Sources:
- [mava/systems/sable/anakin/ff_sable.py:52-321]()
- [mava/systems/sable/anakin/rec_sable.py:53-348]()

## Configuration

### Core Parameters

Actor-critic algorithms in Mava can be configured using various hyperparameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `seed` | Random seed for reproducibility | 1 |
| `gamma` | Discount factor | 0.99 |
| `tau` | Target network update rate | 0.005 |
| `policy_lr` | Actor learning rate | 3e-4 |
| `q_lr` | Critic learning rate | 1e-3 |
| `alpha_lr` | Temperature parameter learning rate | 3e-4 |
| `buffer_size` | Replay buffer capacity | 1000000 |
| `batch_size` | Training batch size | 32 |
| `explore_steps` | Initial random exploration steps | 5000 |
| `autotune` | Whether to automatically adjust entropy | True |
| `target_entropy_scale` | Scale factor for target entropy | 5.0 |

Sources:
- [mava/configs/system/sac/ff_isac.yaml:1-38]()
- [mava/configs/system/sac/ff_masac.yaml:1-38]()

### SAC-Specific Configuration

SAC algorithms have specific parameters for entropy regularization:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `autotune` | Whether to automatically adjust temperature parameter | True |
| `target_entropy_scale` | Scale factor for target entropy calculation | 5.0 |
| `init_alpha` | Initial temperature value when not auto-tuning | 0.1 |
| `policy_update_delay` | Steps between policy updates (like TD3) | 4 |

Sources:
- [mava/configs/system/sac/ff_isac.yaml:30-38]()
- [mava/configs/system/sac/ff_masac.yaml:30-38]()

## Implementation Details

### Learning Process

The actor-critic learning process in Mava follows these steps:

1. **Experience Collection**: Agents interact with the environment to collect transitions
2. **Critic Update**: Q-networks are updated to minimize TD error
3. **Actor Update**: Policy networks are updated to maximize expected returns and entropy
4. **Temperature Update**: Alpha parameter is adjusted to maintain target entropy
5. **Target Networks Update**: Target Q-networks are soft-updated for stability

```mermaid
graph TB
    subgraph "Learning Update"
        direction TB
        Start["Start Update"] --> Sample["Sample Batch\nfrom Replay Buffer"]
        Sample --> QUpdate["Update Q-Networks"]
        QUpdate --> ActorUpdate["Update Actor Network"]
        ActorUpdate --> AlphaUpdate["Update Temperature\nParameter"]
        AlphaUpdate --> TargetUpdate["Soft Update\nTarget Networks"]
        TargetUpdate --> End["End Update"]
    end
    
    subgraph "Q-Network Update"
        QUpdate --> TD["Compute TD Error"]
        TD --> QGrad["Compute Q Gradients"]
        QGrad --> QOpt["Apply Q Optimizer"]
    end
    
    subgraph "Actor Update"
        ActorUpdate --> Policy["Sample Actions\nfrom Policy"]
        Policy --> QValues["Get Q-Values\nfor Sampled Actions"]
        QValues --> ActorLoss["Compute Actor Loss\nwith Entropy Bonus"]
        ActorLoss --> ActorGrad["Compute Actor Gradients"]
        ActorGrad --> ActorOpt["Apply Actor Optimizer"]
    end
```

Sources:
- [mava/systems/sac/anakin/ff_isac.py:264-402]()
- [mava/systems/sac/anakin/ff_masac.py:264-424]()

### Replay Buffer

All SAC implementations use a replay buffer to store and sample transitions:

```
Transition
├── obs: Agent observations 
├── action: Agent actions
├── reward: Rewards received
├── done: Terminal state flags
└── next_obs: Next observations
```

The replay buffer is implemented using Flashbax's `make_item_buffer` function, with configurable capacity and sampling batch size.

Sources:
- [mava/systems/sac/anakin/ff_isac.py:164-180]()
- [mava/systems/sac/anakin/ff_masac.py:175-181]()
- [mava/systems/sac/anakin/ff_hasac.py:167-182]()
- [mava/wrappers/auto_reset_wrapper.py:29-101]()

### Auto-Reset Mechanism

Mava uses an `AutoResetWrapper` to automatically reset environments when they reach terminal states. This wrapper:

1. Stores the original terminal observation in `timestep.extras["real_next_obs"]`
2. Resets the environment state when a terminal state is reached
3. Replaces the terminal observation with the reset observation

This mechanism allows for continuous training without manually resetting environments.

Sources:
- [mava/wrappers/auto_reset_wrapper.py:29-101]()

## Comparison with Other Algorithm Families

In the context of Mava's algorithm ecosystem, actor-critic methods offer a middle ground between pure value-based methods (Q-learning) and pure policy-based methods (policy gradients):

| Algorithm Family | Value Function | Policy | Key Characteristics |
|------------------|---------------|--------|---------------------|
| Q-Learning (IQL, QMIX) | Explicit | Derived | Value-based, off-policy |
| Policy Gradient (IPPO, MAPPO) | Baseline only | Explicit | On-policy, potentially high variance |
| Actor-Critic (ISAC, MASAC) | Explicit | Explicit | Off-policy, entropy regularization |

Actor-critic algorithms balance the stability of value-based methods with the direct policy optimization of policy gradient approaches, making them versatile for various multi-agent tasks.

Sources:
- [mava/systems/q_learning/types.py:1-119]()
- [mava/systems/sac/types.py:1-113]()

---

# Page: Transformer-Based Algorithms

# Transformer-Based Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mava/configs/network/transformer.yaml](mava/configs/network/transformer.yaml)
- [mava/configs/system/mat/mat.yaml](mava/configs/system/mat/mat.yaml)
- [mava/networks/attention.py](mava/networks/attention.py)
- [mava/networks/mat_network.py](mava/networks/mat_network.py)
- [mava/networks/utils/__init__.py](mava/networks/utils/__init__.py)
- [mava/networks/utils/mat/__init__.py](mava/networks/utils/mat/__init__.py)
- [mava/networks/utils/mat/decode.py](mava/networks/utils/mat/decode.py)
- [mava/systems/mat/anakin/mat.py](mava/systems/mat/anakin/mat.py)
- [mava/systems/mat/types.py](mava/systems/mat/types.py)
- [mava/utils/checkpointing.py](mava/utils/checkpointing.py)

</details>



This page documents the transformer-based multi-agent reinforcement learning algorithms implemented in Mava. Currently, Mava provides an implementation of the Multi-Agent Transformer (MAT) framework, which leverages transformer architectures to enable coordination and learning across multiple agents. For information about memory-based algorithms such as SABLE, see [Memory-Based Algorithms](#5.5).

## Overview of Multi-Agent Transformer (MAT)

The Multi-Agent Transformer (MAT) is an architecture that applies transformer networks to multi-agent reinforcement learning. MAT uses a transformer-based policy network with self-attention mechanisms to enable agents to model interactions with other agents and solve complex coordination tasks.

In Mava, the MAT implementation builds on the Proximal Policy Optimization (PPO) algorithm, allowing effective policy improvement while maintaining stability during training. The key innovation is using transformer architectures for both encoding observations and decoding actions in an autoregressive manner.

```mermaid
graph TD
    subgraph "MAT Architecture"
        Input["Input (Observations)"] --> Encoder["Encoder\nObservation Processing"]
        Encoder --> Value["Value Head\nState Value Estimation"]
        Encoder --> RepresentationVector["Agent Representation Vectors"]
        RepresentationVector --> CrossAttention["Cross-Attention\nAgent Interaction Modeling"]
        PreviousActions["Previous Agent Actions"] --> ActionEmbedding["Action Embedding"]
        ActionEmbedding --> CrossAttention
        CrossAttention --> Decoder["Decoder\nAction Generation"]
        Decoder --> Output["Output (Actions)"]
    end
```

Sources: [mava/networks/mat_network.py:209-279](), [mava/networks/mat_network.py:48-207]()

## Architecture Components

The MAT implementation consists of several key components working together:

```mermaid
classDiagram
    class MultiAgentTransformer{
        +action_dim: int
        +n_agent: int
        +net_config: MATNetworkConfig
        +action_space_type: str
        +setup()
        +__call__()
        +get_actions()
    }
    
    class Encoder{
        +action_dim: int
        +n_agent: int
        +net_config: MATNetworkConfig
        +setup()
        +__call__()
    }
    
    class Decoder{
        +action_dim: int
        +n_agent: int
        +action_space_type: str
        +net_config: MATNetworkConfig
        +setup()
        +__call__()
    }
    
    class EncodeBlock{
        +n_agent: int
        +net_config: MATNetworkConfig
        +masked: bool
        +setup()
        +__call__()
    }
    
    class DecodeBlock{
        +n_agent: int
        +net_config: MATNetworkConfig
        +masked: bool
        +setup()
        +__call__()
    }
    
    class SelfAttention{
        +embed_dim: int
        +n_head: int
        +n_agent: int
        +masked: bool
        +setup()
        +__call__()
    }
    
    MultiAgentTransformer --> Encoder
    MultiAgentTransformer --> Decoder
    Encoder --> EncodeBlock
    Decoder --> DecodeBlock
    EncodeBlock --> SelfAttention
    DecodeBlock --> SelfAttention
```

Sources: [mava/networks/mat_network.py:209-279](), [mava/networks/attention.py:23-77]()

### Encoder

The encoder processes agent observations and produces value estimates and agent representation vectors:

1. Observations for all agents are first passed through an observation encoder (dense layer with activation)
2. The encoded observations are then processed through multiple transformer blocks (EncodeBlock)
3. Each transformer block applies self-attention followed by a feed-forward network
4. The encoder outputs both value estimates and agent representation vectors

Sources: [mava/networks/mat_network.py:70-112]()

### Decoder

The decoder generates action distributions in an autoregressive fashion:

1. For each agent, the decoder takes the actions of previous agents as input
2. The decoder applies multiple transformer blocks with masked self-attention
3. Cross-attention is used to attend to the agent representation vectors from the encoder
4. The decoder outputs action logits or means (for discrete or continuous actions respectively)

Sources: [mava/networks/mat_network.py:141-206]()

### Self-Attention Mechanism

At the core of both encoder and decoder is the self-attention mechanism:

```mermaid
flowchart LR
    subgraph "Self-Attention"
        direction TB
        Input["Input\nSequence"] --> QueryProj["Query\nProjection"]
        Input --> KeyProj["Key\nProjection"]
        Input --> ValueProj["Value\nProjection"]
        
        QueryProj --> Attention["Scaled Dot-Product\nAttention"]
        KeyProj --> Attention
        ValueProj --> Attention
        
        Attention --> MaskedAttention{"Apply Mask\n(if needed)"}
        MaskedAttention --> Softmax["Softmax"]
        Softmax --> WeightedSum["Weighted Sum\nof Values"]
        WeightedSum --> OutputProj["Output\nProjection"]
        OutputProj --> Output["Output\nSequence"]
    end
```

The self-attention mechanism allows each agent to attend to the information of other agents, which is crucial for coordinated decision-making. When used in the decoder with masking, it enables autoregressive action generation where each agent's action depends on the actions of previous agents.

Sources: [mava/networks/attention.py:23-77]()

## Action Generation Modes

MAT supports two modes of action generation: parallel (for training) and autoregressive (for inference):

### Autoregressive Action Generation

During inference, actions are generated sequentially in an autoregressive manner. This process allows each agent to condition its action on the actions of previous agents:

```mermaid
sequenceDiagram
    participant Env as Environment
    participant MAT as MAT Network
    participant A1 as Agent 1
    participant A2 as Agent 2
    participant AN as Agent N
    
    Env->>MAT: Observations
    MAT->>MAT: Encode observations
    MAT->>A1: Generate action for Agent 1
    A1->>MAT: Action 1
    MAT->>A2: Generate action for Agent 2 (conditioned on Action 1)
    A2->>MAT: Action 2
    MAT->>AN: Generate action for Agent N (conditioned on Actions 1...N-1)
    AN->>MAT: Action N
    MAT->>Env: Return all agent actions
```

Sources: [mava/networks/utils/mat/decode.py:90-124](), [mava/networks/utils/mat/decode.py:127-161]()

### Parallel Action Computation

During training, actions are computed in parallel to improve computational efficiency. This is done by using a shifted action input that includes the ground truth previous actions:

```mermaid
flowchart LR
    Obs["Agent Observations"] --> Encoder["Encoder"]
    Encoder --> RepVectors["Agent Representation Vectors"]
    RepVectors --> Decoder["Decoder"]
    
    InputActions["Input Actions\n(one-hot or continuous)"] --> ShiftedActions["Shifted Actions\n(previous agent actions)"]
    ShiftedActions --> Decoder
    
    Decoder --> ActionLogits["Action Logits/Means"]
    ActionLogits --> ActionDistribution["Action Distribution"]
    TargetActions["Target Actions"] --> ProbComputation["Log Probability Computation"]
    ActionDistribution --> ProbComputation
    ProbComputation --> ActionLogProbs["Action Log Probabilities"]
```

Sources: [mava/networks/utils/mat/decode.py:33-58](), [mava/networks/utils/mat/decode.py:61-87]()

## Training Process

MAT uses a PPO-like training approach with the following steps:

1. **Data Collection**: Collect trajectories by stepping through the environment
2. **Advantage Calculation**: Calculate advantages using Generalized Advantage Estimation (GAE)
3. **PPO Updates**: Update the network parameters through multiple epochs of PPO updates

The training algorithm is implemented in the `get_learner_fn` function in [mava/systems/mat/anakin/mat.py:52-307]().

```mermaid
flowchart TD
    subgraph "MAT Training Loop"
        EnvInteraction["Environment\nInteraction"] --> CollectTrajectories["Collect Trajectories"]
        CollectTrajectories --> CalculateGAE["Calculate GAE\nAdvantages"]
        CalculateGAE --> PPOUpdates["Multiple PPO Updates"]
        PPOUpdates --> EnvInteraction
    end
    
    subgraph "PPO Update"
        direction LR
        Batch["Trajectory Batch"] --> ShuffleBatch["Shuffle Batch"]
        ShuffleBatch --> MiniBatches["Create Minibatches"]
        MiniBatches --> UpdateModel["Update Model Parameters"]
        UpdateModel --> ComputeLoss["Compute Loss\n(Actor + Value + Entropy)"]
        ComputeLoss --> GradientStep["Apply Gradient Step"]
    end
```

The loss function used for updating the network combines actor loss, value loss, and entropy regularization:

```
total_loss = actor_loss - entropy_coef * entropy + vf_coef * value_loss
```

Where:
- `actor_loss` is the clipped PPO policy loss
- `entropy` is the entropy of the policy distribution (to encourage exploration)
- `value_loss` is the clipped mean squared error between value predictions and targets

Sources: [mava/systems/mat/anakin/mat.py:159-205]()

## Configuration

The MAT algorithm can be configured through two main configuration files:

### Network Configuration

The transformer network architecture can be configured through parameters specified in [mava/configs/network/transformer.yaml]():

| Parameter | Description | Default |
|-----------|-------------|---------|
| n_block | Number of transformer blocks | 1 |
| embed_dim | Embedding dimension | 64 |
| n_head | Number of attention heads | 1 |
| use_rmsnorm | Whether to use RMSNorm instead of LayerNorm | False |
| use_swiglu | Whether to use SwiGLU instead of standard MLP | False |

Sources: [mava/configs/network/transformer.yaml:1-7](), [mava/systems/mat/types.py:37-44]()

### System Configuration

The training process can be configured through parameters specified in [mava/configs/system/mat/mat.yaml]():

| Parameter | Description | Default |
|-----------|-------------|---------|
| actor_lr | Learning rate for the actor network | 0.0005 |
| rollout_length | Number of environment steps per rollout | 128 |
| ppo_epochs | Number of PPO epochs per training batch | 5 |
| num_minibatches | Number of minibatches per PPO epoch | 1 |
| gamma | Discount factor | 0.99 |
| gae_lambda | Lambda value for GAE computation | 0.95 |
| clip_eps | Clipping parameter for PPO | 0.1 |
| ent_coef | Entropy coefficient | 0.01 |
| vf_coef | Value function coefficient | 0.5 |
| max_grad_norm | Maximum gradient norm for clipping | 5 |

Sources: [mava/configs/system/mat/mat.yaml:1-26]()

## Action Space Support

MAT supports both discrete and continuous action spaces:

1. **Discrete Action Spaces**: Uses categorical distributions with softmax outputs
2. **Continuous Action Spaces**: Uses normal distributions with tanh transformation

The action space type is automatically detected from the environment specification and the appropriate decoding functions are selected.

```mermaid
flowchart LR
    ActionSpaceType{"Action Space Type"} -->|"Discrete"| DiscreteFunctions["Discrete Functions\ndiscrete_autoregressive_act()\ndiscrete_parallel_act()"]
    ActionSpaceType -->|"Continuous"| ContinuousFunctions["Continuous Functions\ncontinuous_autoregressive_act()\ncontinuous_parallel_act()"] 
```

Sources: [mava/networks/mat_network.py:237-245](), [mava/networks/utils/mat/decode.py:33-161]()

## Usage Example

The MAT algorithm can be run using the Hydra entry point in [mava/systems/mat/anakin/mat.py:548-565](). The experiment pipeline includes:

1. Environment creation
2. Network initialization
3. Training loop with regular evaluation
4. Checkpointing of the best model

The MAT system can be configured through command-line arguments or by modifying the configuration files directly.

## Performance Considerations

When using the MAT algorithm, consider the following factors that affect performance:

1. **Computational Complexity**: Transformer architectures have quadratic complexity with respect to the number of agents, which may limit scalability to very large numbers of agents.

2. **Memory Requirements**: The attention mechanisms store attention maps which can consume significant memory for many agents or long sequences.

3. **Network Size**: The embedding dimension, number of heads, and number of blocks directly affect the model size and computational requirements.

4. **Batch Size**: Due to the computational demands, smaller batch sizes may be necessary compared to other MARL algorithms.

## Relationship to Other Algorithms

MAT builds upon techniques from both multi-agent reinforcement learning and natural language processing:

```mermaid
graph TD
    subgraph "Foundation Algorithms"
        PPO["Proximal Policy Optimization\n(PPO)"]
        Transformers["Transformer Architecture\nfrom NLP"]
    end
    
    subgraph "MARL Algorithms"
        IPPO["Independent PPO\n(IPPO)"]
        MAPPO["Multi-Agent PPO\n(MAPPO)"]
        MAT["Multi-Agent Transformer\n(MAT)"]
    end
    
    PPO --> IPPO
    PPO --> MAPPO
    Transformers --> MAT
    MAPPO --> MAT
```

MAT combines the stability of PPO with the expressive power of transformers to enable effective coordination among agents. For other policy gradient algorithms in Mava, see [Policy Gradient Algorithms](#5.2).

---

# Page: Memory-Based Algorithms

# Memory-Based Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/integration_tests.yaml](.github/workflows/integration_tests.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [commitlint.config.js](commitlint.config.js)
- [docs/DETAILED_INSTALL.md](docs/DETAILED_INSTALL.md)
- [mava/configs/network/ff_retention.yaml](mava/configs/network/ff_retention.yaml)
- [mava/configs/network/rec_retention.yaml](mava/configs/network/rec_retention.yaml)
- [mava/configs/system/sable/ff_sable.yaml](mava/configs/system/sable/ff_sable.yaml)
- [mava/configs/system/sable/rec_sable.yaml](mava/configs/system/sable/rec_sable.yaml)
- [mava/networks/retention.py](mava/networks/retention.py)
- [mava/networks/sable_network.py](mava/networks/sable_network.py)
- [mava/networks/utils/sable/__init__.py](mava/networks/utils/sable/__init__.py)
- [mava/networks/utils/sable/decode.py](mava/networks/utils/sable/decode.py)
- [mava/networks/utils/sable/encode.py](mava/networks/utils/sable/encode.py)
- [mava/networks/utils/sable/get_init_hstates.py](mava/networks/utils/sable/get_init_hstates.py)
- [mava/networks/utils/sable/positional_encoding.py](mava/networks/utils/sable/positional_encoding.py)
- [mava/systems/sable/types.py](mava/systems/sable/types.py)
- [mava/utils/jax_utils.py](mava/utils/jax_utils.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page documents the memory-based algorithms implemented in Mava, with a focus on SABLE (Scalable Agent with Blocked Long-range Encoded Memory). Memory-based algorithms address limitations of standard neural networks by incorporating mechanisms that allow the network to maintain and utilize information over long time horizons. For information about transformer-based algorithms, see [Transformer-Based Algorithms](#5.4).

## Introduction to Memory-Based Algorithms

Memory-based algorithms in reinforcement learning enable agents to better handle partially observable environments by maintaining state information across timesteps. In multi-agent settings, maintaining memory becomes even more critical as it allows agents to model interactions and remember past events that might influence current decision-making.

Currently, Mava implements SABLE, a state-of-the-art memory-based algorithm that leverages retention mechanisms for efficient information storage and processing.

Sources: [README.md:102-103]()

## SABLE Algorithm Overview

SABLE (Scalable Agent with Blocked Long-range Encoded Memory) is a multi-agent reinforcement learning algorithm that uses retention mechanisms to efficiently process and store information over time. It supports both discrete and continuous action spaces and can be configured in two variants: feedforward SABLE (ff-SABLE) and recurrent SABLE (Memory SABLE).

SABLE was designed to address challenges in multi-agent environments while maintaining computational efficiency. It uses an encoder-decoder architecture with retention mechanisms that allow for long-range information processing without the quadratic computational cost of transformer-based approaches.

### Key Components of SABLE Architecture

```mermaid
flowchart TD
    subgraph "SABLE Network Architecture"
        direction TB
        obs["Observations"] --> Encoder
        
        subgraph "Encoder"
            direction TB
            obsEnc["ObservationEncoder"] --> EncBlock["EncodeBlocks"]
            EncBlock --> ValueHead["ValueFunction"]
        end
        
        Encoder --> obsRep["Observation Representation"]
        obsRep --> Decoder
        
        subgraph "Decoder"
            direction TB
            actEnc["ActionEncoder"] --> DecBlocks["DecodeBlocks"]
            DecBlocks --> ActionHead["ActionDistribution"]
        end
        
        Decoder --> act["Actions"]
        
        subgraph "Retention Mechanisms"
            direction TB
            SR["SimpleRetention"] 
            MSR["MultiScaleRetention"]
        end
        
        EncBlock --> SR & MSR
        DecBlocks --> SR & MSR
    end
    
    subgraph "Hidden States"
        direction TB
        EncHS["Encoder Hidden State"]
        DecSelfHS["Decoder Self-Retention Hidden State"]
        DecCrossHS["Decoder Cross-Retention Hidden State"]
    end
    
    SR & MSR <--> EncHS & DecSelfHS & DecCrossHS
```

Sources: [mava/networks/sable_network.py:40-483](), [mava/networks/retention.py:33-323]()

## Retention Mechanisms

At the core of SABLE is the retention mechanism, which enables efficient information storage and retrieval across timesteps and agents. There are two main retention components:

### SimpleRetention

The SimpleRetention mechanism provides a basic implementation of information retention with decay over time. It maintains a hidden state that is updated based on queries, keys, and values (similar to attention mechanisms) but with an exponential decay factor.

Key features:
- Applies causal masking to ensure information only flows in the forward direction
- Handles done signals to reset memory appropriately
- Supports both recurrent and chunkwise processing modes

```mermaid
flowchart LR
    subgraph "SimpleRetention"
        direction TB
        k["Key"] --> |"Project"| kProj["Key Projection"]
        q["Query"] --> |"Project"| qProj["Query Projection"]
        v["Value"] --> |"Project"| vProj["Value Projection"]
        
        subgraph "Memory Update"
            direction LR
            kProj -->|"Matrix Multiply"| kv["k × v"]
            kv -->|"Add"| nextHS["Next Hidden State"]
            hstate["Previous Hidden State"] -->|"Decay"| decayedHS["Decayed Hidden State"]
            decayedHS -->|"Add"| nextHS
        end
        
        subgraph "Output Computation"
            direction LR
            qProj -->|"Matrix Multiply"| qk["q × k"]
            qk -->|"Apply Decay Matrix"| decayedQK["Decayed q × k"]
            decayedQK -->|"Matrix Multiply"| innerChunk["Inner Chunk"]
            
            qProj -->|"Matrix Multiply"| qHS["q × Hidden State"]
            qHS -->|"Apply Xi"| crossChunk["Cross Chunk"]
            
            innerChunk -->|"Add"| ret["Retention Output"]
            crossChunk -->|"Add"| ret
        end
    end
```

Sources: [mava/networks/retention.py:33-214]()

### MultiScaleRetention

MultiScaleRetention extends SimpleRetention by using multiple heads with different decay rates, allowing the model to capture patterns at various timescales. This is analogous to having multiple filters in convolutional networks but for sequential data.

Key features:
- Uses multiple heads with different decay rates
- Processes both short-term and long-term dependencies
- Incorporates positional encoding for better temporal awareness
- Combines outputs from all heads with a group normalization

```mermaid
flowchart TD
    subgraph "MultiScaleRetention"
        direction TB
        input["Input: keys, queries, values"] --> PE["Positional Encoding"]
        PE --> Heads["Multiple Retention Heads"]
        
        subgraph "Heads"
            direction LR
            Head1["Head 1 (Fast Decay)"] 
            Head2["Head 2"] 
            HeadN["Head N (Slow Decay)"]
        end
        
        Heads --> Concat["Concatenate Outputs"]
        Concat --> GN["Group Normalization"]
        GN --> Gate["SwiGLU Gate"]
        Gate --> Output["Output"]
    end
    
    hstates["Hidden States (per head)"] <--> Heads
```

Sources: [mava/networks/retention.py:216-323]()

## SABLE Network Components

The SABLE network consists of encoder and decoder components, each utilizing retention mechanisms to process information.

### Encoder Structure

The encoder processes observations and maintains a hidden state that captures relevant information over time. It consists of one or more encoder blocks, each containing a MultiScaleRetention module and a feedforward neural network.

```mermaid
flowchart TD
    subgraph "SABLE Encoder"
        direction TB
        obs["Observations"] --> obsEnc["Observation Encoder"]
        obsEnc --> encBlocks["Encoder Blocks"]
        
        subgraph "Encoder Block"
            direction TB
            ln1["Layer Norm"] --> retn["MultiScaleRetention"]
            retn --> residual1["Residual Connection"]
            residual1 --> ln2["Layer Norm"]
            ln2 --> ffn["SwiGLU FFN"]
            ffn --> residual2["Residual Connection"]
        end
        
        encBlocks --> valueHead["Value Head"]
        encBlocks --> obsRep["Observation Representation"]
    end
    
    encHState["Encoder Hidden State"] <--> retn
```

Sources: [mava/networks/sable_network.py:40-157]()

### Decoder Structure

The decoder uses the encoded observation representation to generate actions. It also maintains its own hidden states and uses two types of retention: self-retention over actions and cross-retention between observations and actions.

```mermaid
flowchart TD
    subgraph "SABLE Decoder"
        direction TB
        action["Actions (shifted)"] --> actEnc["Action Encoder"]
        actEnc --> decBlocks["Decoder Blocks"]
        
        subgraph "Decoder Block"
            direction TB
            ln1["Layer Norm"] --> selfRetn["Self MultiScaleRetention"]
            selfRetn --> residual1["Residual Connection"]
            residual1 --> ln2["Layer Norm"]
            obsRep["Observation Representation"] --> crossRetn["Cross MultiScaleRetention"]
            ln2 --> crossRetn
            crossRetn --> residual2["Residual Connection"]
            residual2 --> ln3["Layer Norm"]
            ln3 --> ffn["SwiGLU FFN"]
            ffn --> residual3["Residual Connection"]
        end
        
        decBlocks --> actionHead["Action Head"]
    end
    
    selfHS["Self-Retention Hidden State"] <--> selfRetn
    crossHS["Cross-Retention Hidden State"] <--> crossRetn
```

Sources: [mava/networks/sable_network.py:159-344]()

## SABLE Variants

SABLE comes in two main variants: Feedforward SABLE (ff-SABLE) and Recurrent SABLE (Memory SABLE).

### Feedforward SABLE

Feedforward SABLE focuses on spatial dependencies between agents rather than temporal dependencies. It's particularly useful for scenarios where the current state provides sufficient information for decision-making.

Key characteristics:
- No decay matrices for temporal dependencies
- Self-attention across agents within a timestep
- Simpler implementation with fewer parameters
- Lower computational cost

Configuration parameters (from `ff_retention.yaml`):
```
net_config:
  n_block: 1     # Number of blocks
  embed_dim: 64  # Embedding dimension
  n_head: 1      # Number of heads

memory_config:
  type: "ff_sable"  # Type of the network
  agents_chunk_size: ~  # Size of the chunk: calculated over agents dim
```

Sources: [mava/networks/retention.py:79-84](), [mava/configs/network/ff_retention.yaml:1-11]()

### Recurrent SABLE (Memory SABLE)

Recurrent SABLE (also called Memory SABLE) incorporates both spatial and temporal dependencies, allowing it to maintain information across timesteps. This makes it suitable for partially observable environments where historical information is crucial.

Key characteristics:
- Uses decay matrices to model temporal dependencies
- Maintains hidden states across timesteps
- Handles done signals to reset memory appropriately
- More complex with higher computational requirements

Configuration parameters (from `rec_retention.yaml`):
```
net_config:
  n_block: 1     # Number of blocks
  embed_dim: 64  # Embedding dimension
  n_head: 1      # Number of heads

memory_config:
  type: "rec_sable"  # Type of the network
  decay_scaling_factor: 0.8  # Decay scaling factor for the kappa parameter
  timestep_positional_encoding: True  # Timestamp positional encoding
  timestep_chunk_size: ~  # Size of the chunk: calculated over timesteps dim
```

Sources: [mava/networks/retention.py:85-92](), [mava/configs/network/rec_retention.yaml:1-17]()

## Hidden State Management

SABLE maintains several types of hidden states to store information:

```mermaid
flowchart TD
    subgraph "SABLE Hidden States"
        direction TB
        HS["HiddenStates Type"] -->|"contains"| EncHS["Encoder Hidden State"]
        HS -->|"contains"| DecSelfHS["Decoder Self-Retention Hidden State"]
        HS -->|"contains"| DecCrossHS["Decoder Cross-Retention Hidden State"]
    end
    
    subgraph "Hidden State Shape"
        direction TB
        shape["Shape: [batch_size, n_head, n_block, hidden_size, hidden_size]"]
    end
    
    subgraph "Initialization"
        direction TB
        init["get_init_hidden_state()"]
    end
    
    HS ---|"is initialized by"| init
    HS ---|"has"| shape
```

Hidden states are managed differently in each SABLE variant:

1. **Feedforward SABLE**: Hidden states primarily capture agent-to-agent dependencies within a timestep
2. **Recurrent SABLE**: Hidden states capture both agent-to-agent and temporal dependencies

The hidden states are automatically initialized via the `get_init_hidden_state` function and updated during inference and training.

Sources: [mava/systems/sable/types.py:32-39](), [mava/networks/utils/sable/get_init_hstates.py:20-43]()

## Autoregressive Action Selection

During inference, SABLE selects actions in an autoregressive manner, where each agent's action depends on previous agents' actions within the same timestep:

```mermaid
sequenceDiagram
    participant Env as Environment
    participant Enc as Encoder
    participant Dec as Decoder
    participant Agent1
    participant Agent2
    participant Agent3
    
    Env->>Enc: Observations
    Enc->>Enc: Process observations
    Enc->>Dec: Observation representation
    
    Dec->>Agent1: Generate action
    Agent1->>Dec: Action
    
    Dec->>Agent2: Generate action (conditioned on Agent1's action)
    Agent2->>Dec: Action
    
    Dec->>Agent3: Generate action (conditioned on Agent1 & Agent2's actions)
    Agent3->>Dec: Action
    
    Dec->>Env: All agents' actions
```

This autoregressive process is implemented differently for discrete and continuous action spaces:
- For discrete actions: `discrete_autoregressive_act` function
- For continuous actions: `continuous_autoregressive_act` function

Sources: [mava/networks/utils/sable/decode.py:111-153](), [mava/networks/utils/sable/decode.py:224-268]()

## Usage and Integration in Mava

To use SABLE in Mava, you can run one of the provided system files:

For feedforward SABLE:
```
python mava/systems/sable/anakin/ff_sable.py
```

For recurrent SABLE:
```
python mava/systems/sable/anakin/rec_sable.py
```

SABLE is fully integrated with Mava's Anakin architecture, allowing it to take advantage of JAX's optimization capabilities for efficient training and inference.

Sources: [README.md:102-103]()

## Configuration

SABLE can be configured through Hydra configuration files. The main configuration parameters include:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `net_config.n_block` | Number of encoder/decoder blocks | 1 |
| `net_config.embed_dim` | Dimension of embeddings | 64 |
| `net_config.n_head` | Number of retention heads | 1 |
| `memory_config.type` | Type of SABLE network (ff_sable or rec_sable) | Depends on variant |
| `memory_config.decay_scaling_factor` | Factor for scaling decay rates | 0.8 |
| `memory_config.timestep_positional_encoding` | Whether to use positional encoding | True |

Additional RL hyperparameters can be found in the system configuration files:
- `mava/configs/system/sable/ff_sable.yaml`
- `mava/configs/system/sable/rec_sable.yaml`

Sources: [mava/configs/network/ff_retention.yaml:1-11](), [mava/configs/network/rec_retention.yaml:1-17](), [mava/configs/system/sable/ff_sable.yaml:1-24](), [mava/configs/system/sable/rec_sable.yaml:1-24]()

---

# Page: Neural Networks

# Neural Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mava/configs/network/ff_retention.yaml](mava/configs/network/ff_retention.yaml)
- [mava/configs/network/rec_retention.yaml](mava/configs/network/rec_retention.yaml)
- [mava/configs/network/transformer.yaml](mava/configs/network/transformer.yaml)
- [mava/configs/system/mat/mat.yaml](mava/configs/system/mat/mat.yaml)
- [mava/networks/attention.py](mava/networks/attention.py)
- [mava/networks/mat_network.py](mava/networks/mat_network.py)
- [mava/networks/retention.py](mava/networks/retention.py)
- [mava/networks/sable_network.py](mava/networks/sable_network.py)
- [mava/networks/utils/__init__.py](mava/networks/utils/__init__.py)
- [mava/networks/utils/mat/__init__.py](mava/networks/utils/mat/__init__.py)
- [mava/networks/utils/mat/decode.py](mava/networks/utils/mat/decode.py)
- [mava/networks/utils/sable/__init__.py](mava/networks/utils/sable/__init__.py)
- [mava/networks/utils/sable/decode.py](mava/networks/utils/sable/decode.py)
- [mava/networks/utils/sable/encode.py](mava/networks/utils/sable/encode.py)
- [mava/networks/utils/sable/get_init_hstates.py](mava/networks/utils/sable/get_init_hstates.py)
- [mava/networks/utils/sable/positional_encoding.py](mava/networks/utils/sable/positional_encoding.py)
- [mava/systems/mat/anakin/mat.py](mava/systems/mat/anakin/mat.py)
- [mava/systems/mat/types.py](mava/systems/mat/types.py)
- [mava/systems/ppo/anakin/ff_ippo.py](mava/systems/ppo/anakin/ff_ippo.py)
- [mava/systems/ppo/anakin/ff_mappo.py](mava/systems/ppo/anakin/ff_mappo.py)
- [mava/systems/ppo/anakin/rec_ippo.py](mava/systems/ppo/anakin/rec_ippo.py)
- [mava/systems/ppo/anakin/rec_mappo.py](mava/systems/ppo/anakin/rec_mappo.py)
- [mava/systems/q_learning/anakin/rec_iql.py](mava/systems/q_learning/anakin/rec_iql.py)
- [mava/systems/q_learning/anakin/rec_qmix.py](mava/systems/q_learning/anakin/rec_qmix.py)
- [mava/systems/q_learning/types.py](mava/systems/q_learning/types.py)
- [mava/systems/sable/anakin/ff_sable.py](mava/systems/sable/anakin/ff_sable.py)
- [mava/systems/sable/anakin/rec_sable.py](mava/systems/sable/anakin/rec_sable.py)
- [mava/systems/sable/types.py](mava/systems/sable/types.py)
- [mava/systems/sac/anakin/ff_hasac.py](mava/systems/sac/anakin/ff_hasac.py)
- [mava/systems/sac/anakin/ff_isac.py](mava/systems/sac/anakin/ff_isac.py)
- [mava/systems/sac/anakin/ff_masac.py](mava/systems/sac/anakin/ff_masac.py)
- [mava/utils/checkpointing.py](mava/utils/checkpointing.py)
- [mava/utils/jax_utils.py](mava/utils/jax_utils.py)

</details>



This document provides a technical overview of the neural network architectures and components used in the Mava framework for multi-agent reinforcement learning. It covers the core network types, their internal structure, and how they integrate with different algorithms. For details about specific algorithm implementations that use these networks, see [Algorithms](#5).

## Core Network Types

Mava implements four primary neural network architectures that form the foundation of its learning algorithms:

```mermaid
graph TD
    subgraph "Neural Network Architectures"
        FF["Feedforward Networks"]
        RNN["Recurrent Networks"]
        TFM["Transformer Networks"]
        RET["Retention Networks"]
    end
    
    FF --> FFA["FeedForwardActor"]
    FF --> FFV["FeedForwardValueNet"]
    FF --> FFQ["FeedForwardQNet"]
    
    RNN --> RecA["RecurrentActor"]
    RNN --> RecV["RecurrentValueNet"]
    RNN --> RecQ["RecQNetwork"]
    RNN --> SRNN["ScannedRNN"]
    
    TFM --> MAT["MultiAgentTransformer"]
    TFM --> SA["SelfAttention"]
    
    RET --> SR["SimpleRetention"]
    RET --> MSR["MultiScaleRetention"]
    RET --> SABLE["SableNetwork"]
    
    classDef architecure fill:#eee,stroke:#333,stroke-width:1px
    class FF,RNN,TFM,RET architecure
```

Sources: [mava/networks/retention.py](mava/networks/retention.py), [mava/networks/mat_network.py](mava/networks/mat_network.py), [mava/networks/sable_network.py](mava/networks/sable_network.py)

### Feedforward Networks

Feedforward networks are the simplest architecture, processing observations without maintaining internal state. They're suitable for fully observable environments and used in algorithms like FF-IPPO, FF-MAPPO, FF-ISAC, and FF-MASAC.

```mermaid
graph LR
    subgraph "FeedForward Network Structure"
        Input["Observation Input"] --> Torso["Torso Module\n(Feature Extraction)"]
        Torso --> Head["Output Head\n(Distribution/Value)"]
        Head --> Output["Action/Value Output"]
    end
```

Sources: [mava/systems/ppo/anakin/ff_ippo.py:33-34](mava/systems/ppo/anakin/ff_ippo.py:33-34), [mava/systems/sac/anakin/ff_isac.py:35](mava/systems/sac/anakin/ff_isac.py:35)

### Recurrent Networks

Recurrent networks maintain internal state across timesteps, making them effective for partially observable tasks. Mava implements recurrent networks using GRU cells wrapped in a ScannedRNN interface for efficient sequence processing in JAX.

```mermaid
graph TD
    subgraph "RecQNetwork Architecture"
        Input["Obs Sequence (T,B,N,...)"] --> PreTorso["Pre-Torso MLP"]
        PreTorso --> RNN["Scanned RNN (GRU)"]
        RNN --> PostTorso["Post-Torso MLP"]
        PostTorso --> QHead["Q-Value Head"]
        QHead --> QValues["Q-Values (T,B,N,A)"]
        
        HState["Hidden State (B,N,H)"] --> RNN
        RNN --> NewHState["New Hidden State"]
    end
```

Sources: [mava/systems/q_learning/anakin/rec_qmix.py:103-114](mava/systems/q_learning/anakin/rec_qmix.py:103-114), [mava/systems/ppo/anakin/rec_ippo.py:33-34](mava/systems/ppo/anakin/rec_ippo.py:33-34)

### Transformer Networks

Transformer networks in Mava use self-attention mechanisms to model complex agent interactions. The Multi-Agent Transformer (MAT) employs an encoder-decoder architecture where the encoder processes observations and the decoder autoregressively generates actions.

```mermaid
graph TD
    subgraph "MAT Architecture"
        Input["Agent Observations"] --> Encoder["Encoder"]
        Encoder --> ValHead["Value Head"]
        ValHead --> Value["Value Function"]
        
        Encoder --> EncRep["Encoder Representation"]
        EncRep --> Decoder["Decoder"]
        PrevActs["Previous Actions"] --> Decoder
        Decoder --> ActHead["Action Head"]
        ActHead --> Actions["Action Distribution"]
    end
    
    subgraph "Encoder Components"
        EncBlock["EncodeBlock"] --> SelfAttn["Self-Attention"]
        SelfAttn --> EncNorm1["LayerNorm"]
        EncNorm1 --> EncFFN["Feed-Forward Network"]
        EncFFN --> EncNorm2["LayerNorm"]
    end
    
    subgraph "Decoder Components"
        DecBlock["DecodeBlock"] --> MaskedAttn["Masked Self-Attention"]
        MaskedAttn --> DecNorm1["LayerNorm"]
        DecNorm1 --> CrossAttn["Cross-Attention"]
        CrossAttn --> DecNorm2["LayerNorm"]
        DecNorm2 --> DecFFN["Feed-Forward Network"]
        DecFFN --> DecNorm3["LayerNorm"]
    end
```

Sources: [mava/networks/mat_network.py:209-279](mava/networks/mat_network.py:209-279), [mava/networks/attention.py:23-77](mava/networks/attention.py:23-77)

### Retention Networks

Retention networks implement a memory mechanism that provides an efficient alternative to attention. Used in the SABLE algorithm, they have a structure similar to transformers but replace attention with a retention mechanism.

```mermaid
graph TD
    subgraph "SABLE Network Architecture"
        Input["Agent Observations"] --> Encoder["Encoder"]
        Encoder --> ValHead["Value Head"]
        ValHead --> Value["Value Function"]
        
        Encoder --> EncRep["Encoder Representation"]
        EncRep --> Decoder["Decoder"]
        PrevActs["Previous Actions"] --> Decoder
        Decoder --> ActHead["Action Head"] 
        ActHead --> Actions["Action Distribution"]
    end
    
    subgraph "Multi-Scale Retention"
        MSR["MultiScaleRetention"] --> SR1["SimpleRetention\n(slow decay)"]
        MSR --> SR2["SimpleRetention\n(medium decay)"]
        MSR --> SR3["SimpleRetention\n(fast decay)"]
        SR1 & SR2 & SR3 --> GN["GroupNorm"]
        GN --> SWG["SwiGLU Gate"]
    end
    
    subgraph "Simple Retention"
        SR["SimpleRetention"] --> QProj["Query Projection"]
        SR --> KProj["Key Projection"] 
        SR --> VProj["Value Projection"]
        QProj & KProj & VProj --> Mem["Memory Mechanism"]
        Mem --> HState["Hidden State Update"]
    end
```

Sources: [mava/networks/retention.py:33-101](mava/networks/retention.py:33-101), [mava/networks/retention.py:216-323](mava/networks/retention.py:216-323), [mava/networks/sable_network.py:346-483](mava/networks/sable_network.py:346-483)

## Network Components

### Torsos and Heads

Mava networks are constructed from reusable components:

```mermaid
graph TD
    subgraph "Network Components"
        Torsos["Feature Extraction Torsos"] 
        Heads["Output Heads"]
    end
    
    Torsos --> MLP["Multi-Layer Perceptron"]
    Torsos --> SwiGLU["SwiGLU Networks"]
    Torsos --> CNN["Convolutional Networks"]
    
    Heads --> DiscHead["Discrete Action Head\n(Categorical)"]
    Heads --> ContHead["Continuous Action Head\n(TanhNormal)"]
    Heads --> ValHead["Value Head"]
    Heads --> QHead["Q-Value Head"]
    
    MLP --> Input["Network Input"]
    Input --> HL1["Hidden Layer 1"]
    HL1 --> Act1["Activation"]
    Act1 --> HL2["Hidden Layer 2"]
    HL2 --> Features["Feature Output"]
    
    Features --> DiscHead
    DiscHead --> Logits["Logits"]
    Logits --> CatDist["Categorical Distribution"]
    
    Features --> ContHead
    ContHead --> Mean["Mean"]
    ContHead --> LogStd["Log Standard Deviation"]
    Mean & LogStd --> TanhDist["TanhNormal Distribution"]
```

Sources: [mava/networks/mat_network.py:35-46](mava/networks/mat_network.py:35-46), [mava/networks/sable_network.py:40-81](mava/networks/sable_network.py:40-81)

### Attention and Retention Mechanisms

```mermaid
graph TD
    subgraph "Memory Mechanisms"
        direction LR
        Attn["Self-Attention"] 
        Ret["Retention"]
    end
    
    Attn --> QKV["Query-Key-Value Projections"]
    QKV --> AttnWeights["Attention Weights\n(softmax(QK^T/√d))"]
    AttnWeights --> WeightedVal["Weighted Values"]
    
    Ret --> QKVRet["Query-Key-Value Projections"]
    QKVRet --> StateUpdate["Hidden State Update\n(KV^T)"]
    QKVRet --> RetOutput["Retention Output\n(Q·State)"]
    
    subgraph "Multi-Scale Retention"
        MSR["Multiple Retention Heads"]
        DecayRates["Different Decay Rates\n(1/32 to 1/512)"]
    end
```

Sources: [mava/networks/attention.py:23-77](mava/networks/attention.py:23-77), [mava/networks/retention.py:33-101](mava/networks/retention.py:33-101)

## Network Initialization and Usage

### Network Initialization

Networks in Mava are initialized using a consistent pattern:

```mermaid
graph TD
    subgraph "Network Initialization Process"
        Config["Configuration from Hydra"] --> NetworkParams["Network Parameters"]
        NetworkParams --> DummyInputs["Generate Dummy Inputs"]
        DummyInputs --> InitKey["Initialize PRNGKey"]
        InitKey --> InitCall["Network.init() Call"]
        InitCall --> Params["Network Parameters"]
    end
```

Sources: [mava/systems/q_learning/anakin/rec_qmix.py:96-114](mava/systems/q_learning/anakin/rec_qmix.py:96-114), [mava/systems/mat/anakin/mat.py:350-354](mava/systems/mat/anakin/mat.py:350-354)

### Network Integration with Algorithms

Different networks serve different algorithms:

```mermaid
graph TD
    subgraph "Algorithm-Network Mapping"
        QL["Q-Learning"] --> RecQ["RecQNetwork"]
        QL --> FFQ["FeedForwardQNet"]
        
        PPO["Policy Gradient (PPO)"] --> FFA["FeedForwardActor"]
        PPO --> RecA["RecurrentActor"]
        PPO --> FFV["FeedForwardValueNet"]
        PPO --> RecV["RecurrentValueNet"]
        
        SAC["Actor-Critic (SAC)"] --> FFA
        SAC --> FFQ
        
        MAT["Transformer (MAT)"] --> MATN["MultiAgentTransformer"]
        
        SABLE["Memory-Based (SABLE)"] --> SN["SableNetwork"]
    end
```

Sources: [mava/systems/q_learning/anakin/rec_qmix.py](mava/systems/q_learning/anakin/rec_qmix.py), [mava/systems/mat/anakin/mat.py](mava/systems/mat/anakin/mat.py), [mava/systems/sable/anakin/ff_sable.py](mava/systems/sable/anakin/ff_sable.py), [mava/systems/sable/anakin/rec_sable.py](mava/systems/sable/anakin/rec_sable.py)

## Feedforward Networks in Detail

Feedforward networks in Mava process observations directly without maintaining state:

```mermaid
graph LR
    subgraph "Feedforward Network Components"
        Obs["Observation"] --> Torso["Torso (Feature Extractor)"]
        Torso --> ValueHead["Value Function Head"]
        Torso --> PolicyHead["Policy Head"]
        
        ValueHead --> Value["Value Output"]
        PolicyHead --> ActDist["Action Distribution"]
        ActDist --> ActionSample["Action Sample"]
        ActDist --> LogProb["Log Probability"]
    end
```

Implementation example:

Sources: [mava/systems/ppo/anakin/ff_ippo.py:84-90](mava/systems/ppo/anakin/ff_ippo.py:84-90), [mava/systems/ppo/anakin/ff_mappo.py:84-87](mava/systems/ppo/anakin/ff_mappo.py:84-87)

## Recurrent Networks in Detail

Recurrent networks in Mava use a ScannedRNN architecture for efficient sequence processing:

```mermaid
graph TD
    subgraph "Recurrent Network Processing"
        ObsSeq["Observation Sequence (T,B,N,...)"] --> PreProc["Pre-Processing (Batch, Add Dimension)"]
        PreProc --> RNN["ScannedRNN (with GRU)"]
        HiddenState["Previous Hidden State"] --> RNN
        RNN --> NewHState["New Hidden State"]
        RNN --> Features["RNN Features"]
        Features --> Head["Network Head"]
        Head --> Output["Output (Q-Values/Actions)"]
    end
```

The ScannedRNN approach enables efficient training with sequences:

Sources: [mava/systems/q_learning/anakin/rec_qmix.py:341-392](mava/systems/q_learning/anakin/rec_qmix.py:341-392), [mava/systems/ppo/anakin/rec_ippo.py:112-123](mava/systems/ppo/anakin/rec_ippo.py:112-123)

## Transformer Networks in Detail

The MultiAgentTransformer network has distinct encoder and decoder components:

```mermaid
graph TD
    subgraph "MAT Network Architecture"
        Obs["Agent Observations"] --> Encoder["Encoder"]
        Encoder --> Value["Value Function"]
        Encoder --> ObsRep["Observation Representation"]
        ObsRep --> Decoder["Decoder"]
        PrevActions["Previous Actions"] --> ActEmbed["Action Embedding"]
        ActEmbed --> Decoder
        Decoder --> ActionProbs["Action Probabilities"]
    end
    
    subgraph "Autoregressive Action Selection"
        Init["Initial State"] --> A1["Select Action for Agent 1"]
        A1 --> Embed1["Embed Action 1"]
        Embed1 --> A2["Select Action for Agent 2"]
        A2 --> Embed2["Embed Action 2"]
        Embed2 --> A3["...continue for all agents"]
    end
```

The transformer processes agent information using self-attention:

Sources: [mava/networks/mat_network.py:209-279](mava/networks/mat_network.py:209-279), [mava/networks/utils/mat/decode.py](mava/networks/utils/mat/decode.py)

## Retention Networks in Detail

The SABLE network uses retention mechanisms for efficient memory processing:

```mermaid
graph TD
    subgraph "SABLE Retention Mechanism"
        Input["Input"] --> Retention["Retention Block"]
        
        Retention --> QProj["Query Projection"]
        Retention --> KProj["Key Projection"]
        Retention --> VProj["Value Projection"]
        
        KProj --> KVProduct["K·V^T Product"]
        VProj --> KVProduct
        
        KVProduct --> HState["Hidden State"]
        HState --> QHProduct["Q·H Product"]
        QProj --> QHProduct
        
        KVProduct --> InnerChunk["Inner-Chunk Retention"]
        QHProduct --> CrossChunk["Cross-Chunk Retention"]
        
        InnerChunk --> Output["Output"]
        CrossChunk --> Output
    end
    
    subgraph "Multi-Scale Properties"
        MScale["Multiple Retention Heads"]
        Decay["Decay Rates: 1-exp(log(1/32) to log(1/512))"]
        Chunk["Chunk Size Configuration"]
    end
```

The retention mechanism handles time dependencies efficiently:

Sources: [mava/networks/retention.py:33-101](mava/networks/retention.py:33-101), [mava/networks/retention.py:216-323](mava/networks/retention.py:216-323), [mava/networks/sable_network.py:347-483](mava/networks/sable_network.py:347-483)

## Network Configuration

Mava uses Hydra for configuration, with dedicated files for network architectures:

```mermaid
graph LR
    subgraph "Network Configuration"
        Hydra["Hydra Config System"] 
        Defaults["Default Configurations"]
        Override["Command-line Overrides"]
        
        Hydra --> NetworkConfigs["Network Configs"]
        Defaults --> NetworkConfigs
        Override --> NetworkConfigs
        
        NetworkConfigs --> FF["FF Networks"]
        NetworkConfigs --> RNN["RNN Networks"]
        NetworkConfigs --> TF["Transformer"]
        NetworkConfigs --> Ret["Retention"]
    end
```

Sources: [mava/configs/network/ff_retention.yaml](mava/configs/network/ff_retention.yaml), [mava/configs/network/rec_retention.yaml](mava/configs/network/rec_retention.yaml), [mava/configs/network/transformer.yaml](mava/configs/network/transformer.yaml)

## Algorithm-Specific Network Extensions

Different algorithms extend the base networks with specialized components:

```mermaid
graph TD
    subgraph "Algorithm-Specific Extensions"
        QMix["QMIX"] --> Mixer["Mixing Network"]
        SABLE["SABLE"] --> EncoderDecoder["Encoder-Decoder Architecture"]
        MAT["MAT"] --> Autoregressive["Autoregressive Decoder"]
    end
    
    subgraph "Mixing Network (QMIX)"
        AgentQs["Agent Q-Values"] --> MixNet["Hypernetwork Mixer"]
        GlobalState["Global State"] --> MixNet
        MixNet --> TeamQ["Team Q-Value"]
    end
    
    subgraph "SABLE Networks"
        FF["FF-SABLE"] --> AgentMemory["Agent-based Memory"]
        Rec["Recurrent SABLE"] --> TimeMemory["Time-based Memory"]
    end
```

Sources: [mava/systems/q_learning/anakin/rec_qmix.py:136-147](mava/systems/q_learning/anakin/rec_qmix.py:136-147), [mava/systems/sable/anakin/ff_sable.py:355-394](mava/systems/sable/anakin/ff_sable.py:355-394), [mava/systems/sable/anakin/rec_sable.py:386-429](mava/systems/sable/anakin/rec_sable.py:386-429)

## Checkpointing Neural Networks

Mava provides functionality to save and restore network parameters:

```mermaid
graph TD
    subgraph "Checkpointing System"
        Train["Training Loop"] --> SaveCheck["Save Checkpoint"]
        SaveCheck --> CheckpointFile["Checkpoint File"]
        CheckpointFile --> LoadCheck["Load Checkpoint"]
        LoadCheck --> Resume["Resume Training"]
        LoadCheck --> Evaluate["Evaluation"]
    end
```

Sources: [mava/utils/checkpointing.py:34-207](mava/utils/checkpointing.py:34-207)

This architecture enables saving and restoring neural network parameters and hidden states, facilitating experiment resumption and policy deployment.

---

# Page: Feedforward Networks

# Feedforward Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mava/configs/system/sac/ff_isac.yaml](mava/configs/system/sac/ff_isac.yaml)
- [mava/configs/system/sac/ff_masac.yaml](mava/configs/system/sac/ff_masac.yaml)
- [mava/systems/ppo/anakin/ff_ippo.py](mava/systems/ppo/anakin/ff_ippo.py)
- [mava/systems/ppo/anakin/ff_mappo.py](mava/systems/ppo/anakin/ff_mappo.py)
- [mava/systems/ppo/anakin/rec_ippo.py](mava/systems/ppo/anakin/rec_ippo.py)
- [mava/systems/ppo/anakin/rec_mappo.py](mava/systems/ppo/anakin/rec_mappo.py)
- [mava/systems/q_learning/anakin/rec_iql.py](mava/systems/q_learning/anakin/rec_iql.py)
- [mava/systems/q_learning/anakin/rec_qmix.py](mava/systems/q_learning/anakin/rec_qmix.py)
- [mava/systems/q_learning/types.py](mava/systems/q_learning/types.py)
- [mava/systems/sable/anakin/ff_sable.py](mava/systems/sable/anakin/ff_sable.py)
- [mava/systems/sable/anakin/rec_sable.py](mava/systems/sable/anakin/rec_sable.py)
- [mava/systems/sac/anakin/ff_hasac.py](mava/systems/sac/anakin/ff_hasac.py)
- [mava/systems/sac/anakin/ff_isac.py](mava/systems/sac/anakin/ff_isac.py)
- [mava/systems/sac/anakin/ff_masac.py](mava/systems/sac/anakin/ff_masac.py)
- [mava/wrappers/auto_reset_wrapper.py](mava/wrappers/auto_reset_wrapper.py)

</details>



## Overview

Feedforward networks in Mava form a foundational neural network architecture used across various multi-agent reinforcement learning (MARL) algorithms. Unlike recurrent networks (see [Recurrent Networks](#6.2)) or transformer-based architectures (see [Transformer Networks](#6.3)), feedforward networks do not maintain an internal state between timesteps, making them simpler but unable to capture temporal dependencies.

This page documents the implementation, usage, and configuration of feedforward networks within the Mava framework, focusing on how they're structured and applied in different algorithms.

Sources: 
- [mava/systems/sable/anakin/ff_sable.py:53-457]()
- [mava/systems/ppo/anakin/ff_ippo.py:46-264]()

## Architecture

Feedforward networks in Mava follow a modular design that allows for flexibility and customization. The key components are:

```mermaid
graph TD
    subgraph "Feedforward Network Architecture"
        Input["Input Layer\n(Observations)"]
        Torso["Torso Module\n(Configurable MLP)"]
        Output["Output Layer\n(Action Distribution/Value)"]
        
        Input --> Torso
        Torso --> Output
    end
    
    subgraph "Common Network Types"
        Actor["FeedForwardActor\n(Policy Network)"]
        QNetwork["FeedForwardQNet\n(Q-Value Network)"]
        ValueNet["FeedForwardValueNet\n(State-Value Network)"]
    end
    
    Actor -.-> |"Uses"| Torso
    QNetwork -.-> |"Uses"| Torso
    ValueNet -.-> |"Uses"| Torso
```

### Actor Networks

Actor networks (policy networks) take observations as input and output action distributions. In Mava, the `FeedForwardActor` class implements this functionality with customizable torso architectures and action heads.

Key characteristics:
- Configurable torso architecture for feature extraction
- Different action heads for discrete/continuous action spaces
- Optional stochastic layers with adjustable temperature

Sources:
- [mava/systems/ppo/anakin/ff_ippo.py:312-318]()
- [mava/systems/sac/anakin/ff_isac.py:112-119]()

### Value Networks

Value networks estimate expected returns (value functions). Mava provides two main types:

1. **Q-Networks**: Implemented via `FeedForwardQNet`, these estimate action-values (Q-values)
2. **Value Networks**: Implemented via `FeedForwardValueNet`, these estimate state-values

Both can be configured with different torso architectures and may have centralized variants for multi-agent settings.

Sources:
- [mava/systems/sac/anakin/ff_isac.py:121-126]()
- [mava/systems/ppo/anakin/ff_mappo.py:317-318]()

### Torso Modules

The "torso" is the main feature extraction component of the network, typically implemented as a Multi-Layer Perceptron (MLP). In Mava, torso modules are configurable via Hydra, allowing for customization of:

- Number of layers
- Layer widths
- Activation functions
- Normalization layers

Sources:
- [mava/systems/ppo/anakin/ff_ippo.py:312]()
- [mava/systems/sac/anakin/ff_masac.py:124-125]()

## Integration with Algorithms

Feedforward networks are used across multiple algorithm families in Mava. Here's how they're integrated into different algorithms:

```mermaid
graph TD
    FeedForward["Feedforward Network"]
    
    subgraph "Policy Gradient Algorithms"
        FFIPPO["FF-IPPO\n(Independent PPO)"]
        FFMAPPO["FF-MAPPO\n(Multi-Agent PPO)"]
    end
    
    subgraph "Actor-Critic Algorithms"
        FFISAC["FF-ISAC\n(Independent SAC)"]
        FFMASAC["FF-MASAC\n(Multi-Agent SAC)"]
        FFHASAC["FF-HASAC\n(Heterogeneous-Agent SAC)"]
    end
    
    subgraph "Memory-Based Algorithms"
        FFSABLE["FF-SABLE"]
    end
    
    FeedForward --> FFIPPO
    FeedForward --> FFMAPPO
    FeedForward --> FFISAC
    FeedForward --> FFMASAC
    FeedForward --> FFHASAC
    FeedForward --> FFSABLE
```

### Policy Gradient Algorithms

In policy gradient algorithms like IPPO and MAPPO, feedforward networks are used for both the actor (policy) and critic (value function). Key differences between independent (IPPO) and multi-agent (MAPPO) variants:

- **FF-IPPO**: Each agent has its own actor and critic networks, with no information sharing
- **FF-MAPPO**: Each agent has its own actor network, but shares a centralized critic network

Sources:
- [mava/systems/ppo/anakin/ff_ippo.py:40-295]()
- [mava/systems/ppo/anakin/ff_mappo.py:40-262]()

### Actor-Critic Algorithms

In SAC variants, feedforward networks implement both the policy and Q-value networks:

- **FF-ISAC**: Independent SAC, where each agent has separate networks
- **FF-MASAC**: Multi-agent SAC with centralized critics
- **FF-HASAC**: Heterogeneous-agent SAC, designed for asymmetric agent capabilities

All SAC variants feature automatic entropy tuning and dual Q-networks for reduced overestimation bias.

Sources:
- [mava/systems/sac/anakin/ff_isac.py:58-209]()
- [mava/systems/sac/anakin/ff_masac.py:59-209]()
- [mava/systems/sac/anakin/ff_hasac.py:73-253]()

### Memory-Based Algorithms

**FF-SABLE** is an interesting case where a feedforward variant of a traditionally memory-based algorithm is implemented:

- Uses retention mechanisms for agent coordination
- Memory is maintained within a single timestep (between agents) but not across timesteps
- Differs from recurrent SABLE where memory spans both agents and time

Sources:
- [mava/systems/sable/anakin/ff_sable.py:52-397]()

## Data Flow

The following diagram illustrates how data flows through feedforward networks in a typical MARL training loop:

```mermaid
sequenceDiagram
    participant Env as "Environment"
    participant Agent as "Agent(s)"
    participant Actor as "Feedforward Actor"
    participant Critic as "Feedforward Critic"
    participant Buffer as "Experience Buffer"
    participant Optimizer as "Optimizer"
    
    Env->>Agent: observations
    Agent->>Actor: forward(observations)
    Actor->>Agent: action distribution
    Agent->>Agent: sample action
    Agent->>Env: actions
    Env->>Agent: next_observations, rewards, dones
    Agent->>Buffer: store(obs, actions, rewards, next_obs, dones)
    
    loop Training
        Buffer->>Optimizer: sample batch
        Optimizer->>Actor: compute policy loss
        Optimizer->>Critic: compute value loss
        Optimizer->>Actor: update parameters
        Optimizer->>Critic: update parameters
    end
```

Sources:
- [mava/systems/ppo/anakin/ff_ippo.py:76-263]()
- [mava/systems/sac/anakin/ff_isac.py:212-240]()

## Configuration

Feedforward networks in Mava are configured via Hydra. Here are the main configuration parameters:

### Network Structure Configuration

| Parameter | Description | Example |
|-----------|-------------|---------|
| `network.actor_network.pre_torso` | Actor network torso configuration | MLP with hidden layers |
| `network.critic_network.pre_torso` | Critic network torso configuration | MLP with hidden layers |
| `network.actor_network.post_torso` | Optional post-processing layers for actor | NA for feedforward networks |
| `network.critic_network.post_torso` | Optional post-processing layers for critic | NA for feedforward networks |

### SAC-Specific Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| `system.policy_lr` | Learning rate for policy network | 3e-4 |
| `system.q_lr` | Learning rate for Q-networks | 1e-3 |
| `system.alpha_lr` | Learning rate for entropy coefficient | 3e-4 |
| `system.autotune` | Whether to auto-tune entropy coefficient | True |
| `system.target_entropy_scale` | Scale factor for target entropy | 5.0 |

Sources:
- [mava/configs/system/sac/ff_isac.yaml:1-37]()
- [mava/configs/system/sac/ff_masac.yaml:1-37]()

## Advantages and Limitations

### Advantages

1. **Simplicity**: Easier to implement and debug than recurrent or transformer networks
2. **Computational Efficiency**: Typically faster to train and evaluate
3. **Parallelization**: Can be easily parallelized across multiple environments/batches

### Limitations

1. **No Memory**: Cannot maintain information across timesteps
2. **Limited Context**: Cannot directly account for sequential dependencies
3. **Limited Coordination**: May struggle with complex multi-agent coordination tasks requiring memory

Sources:
- [mava/systems/sable/anakin/ff_sable.py:341-343]()
- [mava/systems/sable/anakin/rec_sable.py:376-384]()

## Code Examples

### Example: Actor Network Initialization

```python
# Define feedforward actor network components
actor_torso = hydra.utils.instantiate(config.network.actor_network.pre_torso)
action_head, _ = get_action_head(env.action_spec)
actor_action_head = hydra.utils.instantiate(action_head, action_dim=env.action_dim)

# Create the actor network
actor_network = Actor(torso=actor_torso, action_head=actor_action_head)

# Initialize parameters
actor_params = actor_network.init(actor_key, obs_single_batched)
```

Sources:
- [mava/systems/ppo/anakin/ff_ippo.py:312-318]()
- [mava/systems/sac/anakin/ff_isac.py:112-119]()

## Comparison with Other Network Types

The following diagram compares the architectural differences between the network types available in Mava:

```mermaid
graph LR
    subgraph "Network Architectures in Mava"
        FF["Feedforward Networks\n(No temporal memory)"]
        RNN["Recurrent Networks\n(LSTM/GRU memory)"]
        T["Transformer Networks\n(Attention-based memory)"]
        Ret["Retention Networks\n(SABLE-specific memory)"]
    end
    
    subgraph "Time Handling"
        NoMem["No Memory\nBetween Timesteps"]
        SeqMem["Sequential Memory"]
        AttMem["Attention-Based\nMemory"]
        SelMem["Selective Memory\nRetention"]
    end
    
    FF --> NoMem
    RNN --> SeqMem
    T --> AttMem
    Ret --> SelMem
```

Sources:
- [mava/systems/sable/anakin/ff_sable.py:349-351]()
- [mava/systems/sable/anakin/rec_sable.py:383-384]()
- [mava/systems/q_learning/anakin/rec_qmix.py:95-114]()

## Conclusion

Feedforward networks provide a simple yet effective backbone for many MARL algorithms in Mava. While they lack the temporal modeling capabilities of recurrent or transformer networks, their simplicity and efficiency make them an excellent choice for environments where immediate observations provide sufficient information for decision-making.

For more complex environments requiring temporal memory, consider the other network architectures available in Mava such as [Recurrent Networks](#6.2), [Transformer Networks](#6.3), or [Retention Networks](#6.4).

---

# Page: Recurrent Networks

# Recurrent Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mava/configs/system/q_learning/rec_iql.yaml](mava/configs/system/q_learning/rec_iql.yaml)
- [mava/systems/ppo/anakin/ff_ippo.py](mava/systems/ppo/anakin/ff_ippo.py)
- [mava/systems/ppo/anakin/ff_mappo.py](mava/systems/ppo/anakin/ff_mappo.py)
- [mava/systems/ppo/anakin/rec_ippo.py](mava/systems/ppo/anakin/rec_ippo.py)
- [mava/systems/ppo/anakin/rec_mappo.py](mava/systems/ppo/anakin/rec_mappo.py)
- [mava/systems/q_learning/anakin/rec_iql.py](mava/systems/q_learning/anakin/rec_iql.py)
- [mava/systems/q_learning/anakin/rec_qmix.py](mava/systems/q_learning/anakin/rec_qmix.py)
- [mava/systems/q_learning/types.py](mava/systems/q_learning/types.py)
- [mava/systems/sable/anakin/ff_sable.py](mava/systems/sable/anakin/ff_sable.py)
- [mava/systems/sable/anakin/rec_sable.py](mava/systems/sable/anakin/rec_sable.py)
- [mava/systems/sac/anakin/ff_hasac.py](mava/systems/sac/anakin/ff_hasac.py)
- [mava/systems/sac/anakin/ff_isac.py](mava/systems/sac/anakin/ff_isac.py)
- [mava/systems/sac/anakin/ff_masac.py](mava/systems/sac/anakin/ff_masac.py)

</details>



This page documents the recurrent neural network architectures in Mava, which provide agents with memory capabilities for handling partial observability and temporal dependencies in multi-agent environments. For information about feedforward architectures, see [Feedforward Networks](#6.1), and for transformer-based architectures, see [Transformer Networks](#6.3).

## Overview

Recurrent networks in Mava extend standard neural networks by maintaining a hidden state that captures information from past observations, allowing agents to base their decisions on historical context rather than just current observations. Mava implements recurrent networks primarily through:

1. **ScannedRNN** - A core recurrent component that maintains hidden states across timesteps
2. **RecQNetwork** - A Q-network with recurrent capabilities for value-based methods
3. **RecurrentActor/Critic** - Policy networks with memory for policy-based methods

These components are used in several recurrent algorithm implementations, including Recurrent QMIX, Recurrent IQL, Recurrent IPPO, Recurrent MAPPO, and Recurrent SABLE.

Sources: [mava/systems/q_learning/anakin/rec_qmix.py:35-36](), [mava/systems/ppo/anakin/rec_ippo.py:31-34]()

## Architecture

The recurrent network architecture in Mava follows a modular design that separates preprocessing, recurrent processing, and output generation.

```mermaid
flowchart TD
    subgraph "RecurrentNetworkArchitecture"
        Input["Input\n(Observations, Done flags)"]
        PreTorso["Pre-Torso Network\n(Feature extraction)"]
        RNN["ScannedRNN\n(Temporal processing)"]
        PostTorso["Post-Torso Network\n(Feature transformation)"]
        OutputHead["Output Head\n(Actions, Q-values, etc.)"]
        HiddenState["Hidden State\n(Memory)"]
        
        Input --> PreTorso
        PreTorso --> RNN
        HiddenState --> RNN
        RNN --> PostTorso
        RNN --> |"Updated"| HiddenState
        PostTorso --> OutputHead
    end
```

### Recurrent Q-Network Structure

```mermaid
classDiagram
    class RecQNetwork {
        +pre_torso: nn.Module
        +post_torso: nn.Module
        +core: ScannedRNN
        +num_actions: int
        +hidden_state_dim: int
        +__call__(hidden_state, x, epsilon)
        +get_q_values(hidden_state, x)
    }
    class ScannedRNN {
        +feature_dim: int
        +initialize_carry(shapes, feature_dim)
        +__call__(carry, inputs)
    }
    RecQNetwork --> ScannedRNN: uses
```

Sources: [mava/systems/q_learning/anakin/rec_qmix.py:107-115](), [mava/systems/q_learning/anakin/rec_iql.py:100-114]()

## Hidden State Management

Hidden states are a crucial aspect of recurrent networks as they store temporal information. In Mava, hidden states are:

1. **Initialized** at the beginning of episodes or during evaluation
2. **Updated** at each time step based on new observations
3. **Reset** when episodes end (when `done` flag is True)
4. **Preserved** between time steps within an episode

### Hidden State Initialization

```python
# Initialize hidden state for a batch of environments and agents
hidden_state = ScannedRNN.initialize_carry(
    (batch_size, num_agents), hidden_state_dim
)
```

### Hidden State Update Pattern

```mermaid
sequenceDiagram
    participant Agent as Agent
    participant RNN as Recurrent Network
    participant Env as Environment
    
    Agent->>RNN: Pass initial hidden state
    loop For each timestep
        Agent->>RNN: observation, done, hidden_state
        RNN->>RNN: Process through pre-torso
        RNN->>RNN: Update hidden state
        RNN->>RNN: Process through post-torso
        RNN->>Agent: action, new_hidden_state
        Agent->>Env: Take action
        Env->>Agent: new_observation, reward, done
        
        alt Episode ended (done=True)
            Agent->>RNN: Reset hidden state to zeros
        else Episode continuing
            Agent->>RNN: Keep updated hidden state
        end
    end
```

Sources: [mava/systems/q_learning/anakin/rec_qmix.py:100-103](), [mava/systems/sable/anakin/rec_sable.py:107-110]()

## Recurrent Network Types

Mava implements several types of recurrent networks for different algorithms:

### RecQNetwork (for Q-learning methods)

Used in recurrent QMIX and recurrent IQL, this network:
- Processes observations through feature extractors
- Updates a hidden state using RNN
- Outputs Q-values for actions

```python
# RecQNetwork definition structure
class RecQNetwork(nn.Module):
    pre_torso: nn.Module  # Feature extraction
    post_torso: nn.Module  # Post-processing
    num_actions: int  # Action space size
    hidden_state_dim: int  # Dimension of hidden state
```

### Recurrent Actor (for policy-based methods)

Used in recurrent IPPO and MAPPO, this network:
- Maintains a hidden state across timesteps
- Outputs action distributions for policy sampling

```python
# RecurrentActor definition structure
class RecurrentActor(nn.Module):
    pre_torso: nn.Module
    post_torso: nn.Module
    action_head: nn.Module
    hidden_state_dim: int
```

Sources: [mava/systems/q_learning/anakin/rec_qmix.py:109-114](), [mava/systems/ppo/anakin/rec_ippo.py:417-423]()

## Using Recurrent Networks with Replay Buffers

Training recurrent networks requires careful handling of sequences to maintain temporal dependencies. This is done using trajectory buffers that store sequences of transitions.

### Data Handling for Recurrent Networks

```mermaid
flowchart LR
    subgraph "Replay Experience Handling"
        direction TB
        Collect["Collect experience\n(TS: t, t+1, t+2, ...)"]
        Buffer["Trajectory Buffer\n(Maintains sequences)"]
        Sample["Sample sequences\n(length=sample_sequence_length)"]
        Process["Process for RNN\nSwitch leading axes\n(B,T) -> (T,B)"]
        Train["Train RNN\nwith full sequences"]
        
        Collect --> Buffer
        Buffer --> Sample
        Sample --> Process
        Process --> Train
    end
```

Key considerations when using recurrent networks with replay buffers:

1. **Storing full trajectories** with proper sequence information
2. **Sampling sequences** instead of individual transitions
3. **Reshaping data** to match RNN input expectations (time-major format)
4. **Handling hidden states** during training (initialized at sequence start)

Sources: [mava/systems/q_learning/anakin/rec_qmix.py:176-184](), [mava/systems/q_learning/anakin/rec_iql.py:142-151]()

## Implementation Pattern in Algorithms

The Mava codebase follows a consistent pattern for implementing recurrent networks across different algorithms:

### 1. Network Initialization

```python
# Example from rec_qmix.py
pre_torso = hydra.utils.instantiate(cfg.network.q_network.pre_torso)
post_torso = hydra.utils.instantiate(cfg.network.q_network.post_torso)
q_net = RecQNetwork(
    pre_torso=pre_torso,
    post_torso=post_torso,
    num_actions=action_dim,
    hidden_state_dim=cfg.network.hidden_state_dim,
)
```

### 2. Hidden State Management

```python
# Initialize hidden state
init_hidden_state = ScannedRNN.initialize_carry(
    (cfg.arch.num_envs, num_agents), cfg.network.hidden_state_dim
)

# Reset hidden state when episode ends
done = timestep.last()
done = jnp.expand_dims(done, (1, 2, 3, 4))
hidden_state = tree.map(lambda hs: jnp.where(done, jnp.zeros_like(hs), hs), hidden_state)
```

### 3. Network Application Pattern

```python
# Apply network and get updated hidden state
next_hidden_state, output = network.apply(
    params, hidden_state, (observation, done_flags)
)
```

Sources: [mava/systems/q_learning/anakin/rec_qmix.py:257-269](), [mava/systems/sable/anakin/rec_sable.py:107-110]()

## Preparing Data for Recurrent Networks

A critical aspect of working with recurrent networks is preparing data in the correct format. In Mava, this often involves:

1. **Axis manipulation** - Switching batch and time dimensions for scanning over time
2. **Padding and masking** - Handling variable-length sequences
3. **Reshaping** - Restructuring data for efficient processing

```python
# Example of preparing inputs for RNN (simplified)
def prep_inputs_to_scannedrnn(obs, term_or_trunc):
    # Initialize hidden state
    hidden_state = ScannedRNN.initialize_carry(
        (batch_size, num_agents), hidden_state_dim
    )
    # Switch batch and time dimensions
    obs = switch_leading_axes(obs)  # (B, T) -> (T, B)
    term_or_trunc = switch_leading_axes(term_or_trunc)
    
    return hidden_state, (obs, term_or_trunc)
```

Sources: [mava/systems/q_learning/anakin/rec_qmix.py:313-328](), [mava/systems/q_learning/anakin/rec_iql.py:282-298]()

## Evaluation with Recurrent Networks

When evaluating agents with recurrent networks, hidden states must be maintained across timesteps but reset between episodes:

```mermaid
flowchart TD
    subgraph "Evaluation with Recurrent Networks"
        ResetHS["Reset hidden state\nbefore evaluation"]
        ObsInput["Get observation\nfrom environment"]
        ApplyNetwork["Apply recurrent network\n(update hidden state)"]
        SelectAction["Select action"]
        StepEnv["Step environment"]
        CheckDone{"Episode done?"}
        
        ResetHS --> ObsInput
        ObsInput --> ApplyNetwork
        ApplyNetwork --> SelectAction
        SelectAction --> StepEnv
        StepEnv --> CheckDone
        
        CheckDone -->|"Yes"| ResetHS
        CheckDone -->|"No"| ObsInput
    end
```

Sources: [mava/systems/q_learning/anakin/rec_qmix.py:571-583](), [mava/systems/ppo/anakin/rec_ippo.py:570-571]()

## Recurrent Networks vs. Feedforward Networks

The main differences between recurrent and feedforward networks in Mava:

| Feature | Recurrent Networks | Feedforward Networks |
|---------|-------------------|---------------------|
| Memory capability | Maintains state across timesteps | No memory between timesteps |
| Input handling | Processes sequences (T, B, ...) | Processes individual states (B, ...) |
| State management | Requires hidden state tracking | No state to track |
| Training data | Requires trajectory sequences | Can use individual transitions |
| Use case | Partially observable environments | Fully observable environments |
| Implementation complexity | Higher (state management) | Lower (stateless) |

Sources: [mava/systems/sable/anakin/ff_sable.py:344-350](), [mava/systems/sable/anakin/rec_sable.py:380-388]()

## Algorithms Using Recurrent Networks

Mava implements several algorithms that leverage recurrent networks:

1. **Recurrent QMIX** - Centralized training with decentralized execution using recurrent Q-networks
2. **Recurrent IQL** - Independent Q-learning with recurrent networks
3. **Recurrent IPPO** - Independent PPO with recurrent actor and critic networks
4. **Recurrent MAPPO** - Multi-agent PPO with recurrent networks and centralized critics
5. **Recurrent SABLE** - State-action-belief learning with recurrent networks

Sources: [mava/systems/q_learning/anakin/rec_qmix.py](), [mava/systems/q_learning/anakin/rec_iql.py](), [mava/systems/ppo/anakin/rec_ippo.py](), [mava/systems/ppo/anakin/rec_mappo.py](), [mava/systems/sable/anakin/rec_sable.py]()

## Configuration

Recurrent networks in Mava are configured through the Hydra configuration system. Key configuration parameters include:

| Parameter | Description | Example Value |
|-----------|-------------|--------------|
| network.hidden_state_dim | Dimension of RNN hidden state | 64 |
| system.sample_sequence_length | Length of sequences for training | 32 |
| system.recurrent_chunk_size | Size of chunks for processing | Equal to rollout_length |
| network.q_network.pre_torso | Feature extraction before RNN | MLP configuration |
| network.q_network.post_torso | Processing after RNN | MLP configuration |

Sources: [mava/configs/system/q_learning/rec_iql.yaml]()

## Summary

Recurrent networks in Mava provide a powerful way to handle temporal dependencies and partial observability in multi-agent reinforcement learning. By maintaining and updating hidden states, these networks enable agents to make decisions based on historical context rather than just current observations. While they add complexity in terms of implementation and data handling, recurrent networks are essential for solving many realistic multi-agent problems where complete state information is not available to individual agents.

---

# Page: Transformer Networks

# Transformer Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mava/configs/network/transformer.yaml](mava/configs/network/transformer.yaml)
- [mava/configs/system/mat/mat.yaml](mava/configs/system/mat/mat.yaml)
- [mava/networks/attention.py](mava/networks/attention.py)
- [mava/networks/mat_network.py](mava/networks/mat_network.py)
- [mava/networks/utils/__init__.py](mava/networks/utils/__init__.py)
- [mava/networks/utils/mat/__init__.py](mava/networks/utils/mat/__init__.py)
- [mava/networks/utils/mat/decode.py](mava/networks/utils/mat/decode.py)
- [mava/systems/mat/anakin/mat.py](mava/systems/mat/anakin/mat.py)
- [mava/systems/mat/types.py](mava/systems/mat/types.py)
- [mava/utils/checkpointing.py](mava/utils/checkpointing.py)

</details>



## Purpose and Scope

This document describes the transformer network architectures implemented in Mava, focusing on their design, functionality, and usage within the multi-agent reinforcement learning framework. Transformer networks in Mava are primarily used in the Multi-Agent Transformer (MAT) algorithm for enabling sophisticated agent communication and coordination through attention mechanisms.

For information about transformer-based algorithms, see [Transformer-Based Algorithms](#5.4).

Sources: [mava/networks/mat_network.py](), [mava/systems/mat/anakin/mat.py]()

## Overview

Transformer networks in Mava are implemented as encoder-decoder architectures that use self-attention mechanisms to model dependencies between agents. These networks are particularly effective for problems requiring coordination among multiple agents, as they can learn rich representations of agent interactions through the attention mechanism.

```mermaid
graph TD
    subgraph "MultiAgentTransformer Architecture"
        Input["Input\n(Observations)"] --> Encoder
        Encoder --> ValueHead["Value Head\n(State value estimation)"]
        Encoder --> EncoderRep["Encoder Representation"]
        
        ActionInput["Action Input\n(Previous actions)"] --> Decoder
        EncoderRep --> Decoder
        Decoder --> ActionOutput["Action Output\n(Action logits)"]
    end
    
    subgraph "Internal Components"
        Encoder --> EncBlocks["Encoder Blocks"]
        EncBlocks --> SelfAtt1["Self-Attention"]
        EncBlocks --> FFN1["Feed-Forward Network"]
        
        Decoder --> DecBlocks["Decoder Blocks"]
        DecBlocks --> SelfAtt2["Masked Self-Attention"]
        DecBlocks --> CrossAtt["Cross-Attention"]
        DecBlocks --> FFN2["Feed-Forward Network"]
    end
    
    style Input fill:white
    style ActionInput fill:white
    style ValueHead fill:white
    style ActionOutput fill:white
```

Sources: [mava/networks/mat_network.py:209-279](), [mava/networks/attention.py:23-77]()

## Key Components

### MultiAgentTransformer

The main transformer implementation in Mava is the `MultiAgentTransformer` class, which provides both an encoder for processing observations and a decoder for generating actions. This architecture supports both discrete and continuous action spaces.

```mermaid
classDiagram
    class MultiAgentTransformer {
        +action_dim: int
        +n_agent: int
        +net_config: MATNetworkConfig
        +action_space_type: str
        +setup()
        +__call__(observation, action, key)
        +get_actions(observation, key)
    }
    
    class Encoder {
        +action_dim: int
        +n_agent: int
        +net_config: MATNetworkConfig
        +setup()
        +__call__(obs)
    }
    
    class Decoder {
        +action_dim: int
        +n_agent: int
        +action_space_type: str
        +net_config: MATNetworkConfig
        +setup()
        +__call__(action, obs_rep)
    }
    
    class EncodeBlock {
        +n_agent: int
        +net_config: MATNetworkConfig
        +masked: bool
        +setup()
        +__call__(x)
    }
    
    class DecodeBlock {
        +n_agent: int
        +net_config: MATNetworkConfig
        +masked: bool
        +setup()
        +__call__(x, rep_enc)
    }
    
    class SelfAttention {
        +embed_dim: int
        +n_head: int
        +n_agent: int
        +masked: bool
        +setup()
        +__call__(key, value, query)
    }

    MultiAgentTransformer *-- Encoder
    MultiAgentTransformer *-- Decoder
    Encoder *-- EncodeBlock
    Decoder *-- DecodeBlock
    EncodeBlock *-- SelfAttention
    DecodeBlock *-- SelfAttention
```

Sources: [mava/networks/mat_network.py:209-279](), [mava/networks/mat_network.py:70-112](), [mava/networks/mat_network.py:141-206]()

### Network Configuration

Transformer networks in Mava are configured using the `MATNetworkConfig` class and corresponding YAML configuration files. The main configuration parameters include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| n_block | Number of transformer blocks in encoder and decoder | 1 |
| embed_dim | Dimension of the transformer embedding | 64 |
| n_head | Number of attention heads | 1 |
| use_rmsnorm | Whether to use RMSNorm instead of LayerNorm | False |
| use_swiglu | Whether to use SwiGLU for feed-forward networks | False |

Sources: [mava/configs/network/transformer.yaml](), [mava/systems/mat/types.py:37-44]()

### Self-Attention Mechanism

The core of the transformer architecture is the self-attention mechanism, implemented in the `SelfAttention` class. This mechanism allows the network to attend to different parts of the input sequence.

```mermaid
flowchart TD
    subgraph "SelfAttention Mechanism"
        direction LR
        Input["Input\n(B, S, E)"] --> QueryProj["Query Projection"]
        Input --> KeyProj["Key Projection"]
        Input --> ValueProj["Value Projection"]
        
        QueryProj --> QueryHeads["Query Heads\n(B, nh, S, hs)"]
        KeyProj --> KeyHeads["Key Heads\n(B, nh, S, hs)"]
        ValueProj --> ValueHeads["Value Heads\n(B, nh, S, hs)"]
        
        QueryHeads & KeyHeads --> AttentionScores["Attention Scores\n(B, nh, S, S)"]
        
        AttentionScores --> MaskedScores["Masked Attention Scores\n(optional)"]
        MaskedScores --> Softmax["Softmax"]
        
        Softmax & ValueHeads --> WeightedValues["Weighted Values\n(B, nh, S, hs)"]
        
        WeightedValues --> Reshape["Reshape to (B, S, E)"]
        Reshape --> OutputProj["Output Projection"]
        OutputProj --> Output["Output\n(B, S, E)"]
    end
    
    classDef dim fill:white,stroke:black
    class Input,Output,QueryHeads,KeyHeads,ValueHeads,AttentionScores,WeightedValues dim
```

Where:
- B: Batch size
- S: Sequence length (number of agents)
- E: Embedding dimension
- nh: Number of heads
- hs: Head size (embed_dim / n_head)

Sources: [mava/networks/attention.py:23-77]()

## Encoder-Decoder Architecture

### Encoder

The encoder processes agent observations to produce value estimates and high-level representations of the state:

1. Observations are first embedded into a continuous space
2. A sequence of encoder blocks processes the embeddings
3. Each encoder block contains self-attention and feed-forward layers
4. The final representation is used to generate value estimates and as input to the decoder

### Decoder

The decoder generates actions based on the encoder representation and previous actions:

1. In inference mode, actions are generated autoregressively (one agent at a time)
2. In training mode, actions can be processed in parallel for efficiency
3. Each decoder block contains masked self-attention, cross-attention with encoder outputs, and feed-forward layers
4. For continuous action spaces, the network outputs mean values and uses a learned standard deviation

```mermaid
sequenceDiagram
    participant Obs as Observations
    participant Enc as Encoder
    participant Dec as Decoder
    participant Act as Actions
    
    Note over Obs,Act: Inference (get_actions)
    
    Obs->>Enc: Process observations
    Enc->>Enc: Self-attention + FFN
    Enc->>Dec: Pass encoder representation
    
    loop For each agent i
        Dec->>Dec: Process previous actions (1...i-1)
        Dec->>Dec: Generate action for agent i
        Dec->>Act: Store action i
        Dec->>Dec: Update previous actions
    end
    
    Note over Obs,Act: Training (__call__)
    
    Obs->>Enc: Process observations
    Enc->>Enc: Self-attention + FFN
    Enc->>Dec: Pass encoder representation
    
    Act->>Dec: Pass all previous actions (shifted)
    Dec->>Dec: Process in parallel
    Dec->>Dec: Calculate log probs and entropy
```

Sources: [mava/networks/mat_network.py:48-206](), [mava/networks/utils/mat/decode.py:33-161]()

## Action Decoding

Mava implements two approaches for action decoding in transformer networks:

### Autoregressive Decoding

Used during inference, autoregressive decoding generates actions sequentially, with each agent's action conditioned on the previous agents' actions:

1. Start with a dummy action (zeros) for the first agent
2. Generate an action for the first agent
3. Use the first agent's action as input when generating the second agent's action
4. Continue this process for all agents

### Parallel Decoding

Used during training, parallel decoding processes all actions simultaneously by using ground truth previous actions:

1. Shift the action sequence so that each agent sees the ground truth previous actions
2. Process all actions in parallel through the decoder
3. Calculate log probabilities and entropy for loss computation

Sources: [mava/networks/utils/mat/decode.py:33-161]()

## Action Space Handling

The transformer architecture supports both discrete and continuous action spaces:

### Discrete Action Spaces

For discrete action spaces:
- Actions are one-hot encoded
- Output logits are masked by legal actions
- A categorical distribution is used to sample actions

### Continuous Action Spaces

For continuous action spaces:
- The network outputs mean values for actions
- A learned standard deviation parameter (`log_std`) is used
- Actions are sampled from a normal distribution
- A tanh transformation is applied to bound the action range

Sources: [mava/networks/mat_network.py:142-168](), [mava/networks/utils/mat/decode.py:33-161]()

## Integration with MAT Algorithm

The transformer network integrates with the Multi-Agent Transformer (MAT) algorithm through the following process:

1. The algorithm initializes the transformer network with specified configurations
2. During each training iteration:
   - The network's `get_actions` method is used to collect experience
   - Value estimates from the encoder are used for advantage calculation
   - The network's `__call__` method is used during policy updates to compute log probabilities and entropy
   - Parameters are updated using PPO-style optimization

```mermaid
flowchart TD
    subgraph "MAT System"
        Config["Configuration\n(transformer.yaml)"] --> NetworkInit["Network Initialization"]
        NetworkInit --> TrainingLoop["Training Loop"]
        
        TrainingLoop --> ExperienceCollection["Experience Collection"]
        ExperienceCollection --> AdvantageCalculation["Advantage Calculation"]
        AdvantageCalculation --> PolicyUpdate["Policy Update"]
        PolicyUpdate --> TrainingLoop
        
        TrainingLoop --> Evaluation["Policy Evaluation"]
        Evaluation --> Checkpointing["Model Checkpointing"]
    end
    
    subgraph "Transformer Network Usage"
        ExperienceCollection --> |"get_actions()"|TransformerInference["Transformer Inference"]
        PolicyUpdate --> |"__call__()"|TransformerTraining["Transformer Training"]
    end
    
    subgraph "Network Components"
        TransformerInference & TransformerTraining --> MAT["MultiAgentTransformer"]
        MAT --> EncoderComponent["Encoder"]
        MAT --> DecoderComponent["Decoder"]
        EncoderComponent & DecoderComponent --> Attention["Self-Attention"]
    end
```

Sources: [mava/systems/mat/anakin/mat.py:310-404](), [mava/systems/mat/anakin/mat.py:425-443]()

## Configuration Guidelines

When configuring transformer networks in Mava, consider the following guidelines:

1. **Network Size**:
   - `embed_dim`: Larger embedding dimensions provide more representational capacity but require more computation
   - `n_block`: More transformer blocks increase network depth and modeling capacity
   - `n_head`: Multiple attention heads allow the network to focus on different aspects of agent interactions

2. **Normalization and Activation**:
   - `use_rmsnorm`: RMSNorm can provide better training stability in some cases
   - `use_swiglu`: SwiGLU activation can improve performance but increases computation

3. **Training Parameters**:
   - Batch size and learning rate should be adjusted based on network size
   - For complex environments, consider increasing the encoder and decoder depth

Example configuration from `transformer.yaml`:
```yaml
n_block: 1  # Transformer blocks
embed_dim: 64  # Transformer embedding dimension
n_head: 1  # Transformer heads
use_rmsnorm: False  # Whether to use RMSNorm instead of LayerNorm
use_swiglu: False  # Use SwiGLU instead of a 2-layer MLP for feedforward networks
```

Sources: [mava/configs/network/transformer.yaml](), [mava/configs/system/mat/mat.yaml]()

## Performance Considerations

When working with transformer networks in Mava, consider the following performance aspects:

1. **Computational Efficiency**:
   - Transformer networks scale quadratically with the number of agents due to the attention mechanism
   - For large numbers of agents, consider using smaller embedding dimensions or fewer attention heads

2. **Memory Usage**:
   - Attention scores require O(n²) memory where n is the number of agents
   - During training, this can become a bottleneck for systems with many agents

3. **Parallelization**:
   - The MAT implementation leverages JAX's parallelization capabilities
   - Training is parallelized across devices using `pmap`
   - Batching is implemented to maximize hardware utilization

4. **Checkpointing**:
   - Model states can be saved and loaded using the built-in checkpointing system
   - This allows for experiment resumption and model sharing

Sources: [mava/utils/checkpointing.py:34-206](), [mava/systems/mat/anakin/mat.py:364-403]()

---

# Page: Retention Networks

# Retention Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mava/configs/network/ff_retention.yaml](mava/configs/network/ff_retention.yaml)
- [mava/configs/network/rec_retention.yaml](mava/configs/network/rec_retention.yaml)
- [mava/networks/retention.py](mava/networks/retention.py)
- [mava/networks/sable_network.py](mava/networks/sable_network.py)
- [mava/networks/utils/sable/__init__.py](mava/networks/utils/sable/__init__.py)
- [mava/networks/utils/sable/decode.py](mava/networks/utils/sable/decode.py)
- [mava/networks/utils/sable/encode.py](mava/networks/utils/sable/encode.py)
- [mava/networks/utils/sable/get_init_hstates.py](mava/networks/utils/sable/get_init_hstates.py)
- [mava/networks/utils/sable/positional_encoding.py](mava/networks/utils/sable/positional_encoding.py)
- [mava/systems/sable/types.py](mava/systems/sable/types.py)
- [mava/utils/jax_utils.py](mava/utils/jax_utils.py)

</details>



## Purpose and Scope

This document describes retention networks in Mava, a specialized memory mechanism used primarily in the SABLE (Self-Attention Based on Latent Embeddings) algorithm for multi-agent reinforcement learning. Retention networks provide an efficient alternative to recurrent neural networks ([Recurrent Networks](#6.2)) and transformer networks ([Transformer Networks](#6.3)) for maintaining memory in sequential decision-making tasks.

Retention networks implement a memory mechanism that adapts specifically to the multi-agent reinforcement learning setting by tracking causal dependencies between agents and handling environment resets properly.

Sources: [mava/networks/retention.py:33-40](), [mava/networks/sable_network.py:347-352]()

## Core Concepts

Retention networks implement an efficient memory mechanism that combines aspects of attention mechanisms and recurrent networks. The key idea is to maintain a "memory" of past states using exponentially decaying weights, allowing the network to focus on recent information while maintaining some knowledge of the distant past.

```mermaid
flowchart TD
    subgraph "SimpleRetention"
        direction LR
        Q["Query Projection"] -->|"@"| K["Key Projection"]
        K --> |"@ Value Projection"| V["Memory Creation"]
        V --> |"+"| HS["Hidden State"] 
        HS --> |"* Decay"| NextHS["Next Hidden State"]
        Q --> |"@"| NextHS
        NextHS --> |"Output"| R["Retention Output"]
    end

    subgraph "MultiScaleRetention"
        direction LR
        H1["Head 1 (γ = 1/32)"] --> MS["Merge Outputs"]
        H2["Head 2"] --> MS
        H3["..."] --> MS
        Hn["Head n (γ = 1/512)"] --> MS
        MS --> |"Group Norm"| GN["Normalized Output"]
        GN --> |"* SwiGLU(x)"| FinalOut["Final Output"]
    end

    SimpleRetention -.-> H1 & H2 & H3 & Hn
```

Sources: [mava/networks/retention.py:33-100](), [mava/networks/retention.py:216-265]()

### Key Features

1. **Exponential Decay**: Information is weighted by an exponential decay factor, giving more importance to recent observations.
2. **Multi-Scale Processing**: Uses multiple retention heads with different decay rates.
3. **MARL Adaptation**: Special handling of environment terminations and agent dependencies.
4. **Chunkwise Computation**: Supports both autoregressive (one step at a time) and parallel (chunk-based) computation.

Sources: [mava/networks/retention.py:117-137](), [mava/networks/retention.py:226-240]()

## Retention Mechanism Implementation

### Simple Retention

The core mechanism is implemented in the `SimpleRetention` class. It maintains a hidden state that gets updated with each new observation according to the following steps:

1. Project inputs into query, key, and value spaces
2. Compute a decay matrix based on temporal relationships
3. Update the hidden state by combining new information with decayed old information
4. Compute retention output by combining inner-chunk and cross-chunk attention

```mermaid
sequenceDiagram
    participant Input as "Input Tensor"
    participant Proj as "Projections (Q,K,V)"
    participant Decay as "Decay Matrix Generation"
    participant HState as "Hidden State"
    participant Out as "Output"
    
    Input->>Proj: Forward inputs
    Proj->>Decay: Generate decay matrix
    Note over Decay: Adapts to MARL with<br>agent-based masking
    Decay->>HState: Apply decay to past info
    Proj->>HState: Add new information
    HState->>Out: Compute retention output
    HState->>HState: Update for next step
```

Sources: [mava/networks/retention.py:66-100](), [mava/networks/retention.py:117-137]()

### Multi-Scale Retention

The `MultiScaleRetention` class extends simple retention by using multiple heads with different decay rates. This allows the network to capture both short-term and long-term dependencies:

```mermaid
flowchart TD
    Input["Input Tensor"] --> PE["Positional Encoding"]
    PE --> SplitHeads["Split into Heads"]
    
    subgraph "Multiple Retention Heads"
        Head1["Head 1<br>Fast Decay (γ=1/32)"]
        Head2["Head 2<br>Medium Decay"]
        Head3["..."]
        HeadN["Head N<br>Slow Decay (γ=1/512)"]
    end
    
    SplitHeads --> Head1 & Head2 & Head3 & HeadN
    Head1 & Head2 & Head3 & HeadN --> Concat["Concatenate Outputs"]
    Concat --> GroupNorm["Group Normalization"]
    GroupNorm --> SwiGLU["SwiGLU Activation"]
    SwiGLU --> Output["Output Tensor"]
```

Sources: [mava/networks/retention.py:216-230](), [mava/networks/retention.py:265-295]()

### Adapting to Multi-Agent RL

Retention networks include special mechanisms to adapt to multi-agent reinforcement learning challenges:

1. **Done signal handling**: Resets memory when environment episodes terminate
2. **Agent-based masking**: Controls information flow between agents using causal masks
3. **Temporal decay adjustment**: Modifies decay rates based on episode boundaries

The decay matrix is adapted specifically for MARL through the `_get_decay_matrix_mask_timestep` method which handles episode terminations by resetting the memory at appropriate time steps:

```mermaid
flowchart LR
    subgraph "Decay Matrix Generation"
        direction TB
        Dones["Episode Done Signals"]
        DM["Default Decay Matrix<br>(γ^(n-m))"]
        TM["Timestep Mask<br>(Reset on Episode End)"]
        CM["Causal Mask<br>(Future can't affect past)"]
        
        Dones --> TM
        DM --> |"*"| TM
        TM --> |"Apply"| CM
        CM --> Output["Final Decay Matrix"]
    end
```

Sources: [mava/networks/retention.py:117-169](), [mava/networks/retention.py:145-168]()

## Integration with SABLE

Retention networks form a core component of the SABLE algorithm in Mava. They are used in both the encoder and decoder blocks:

```mermaid
flowchart TD
    subgraph "SABLE Network Architecture"
        direction LR
        Input["Observation Input"] --> Encoder["Encoder"]
        Actions["Action Input"] --> Decoder["Decoder"]
        
        subgraph "Encoder Block"
            EncodeRet["MultiScaleRetention<br>(Full Retention)"]
            EncodeLN["Layer Normalization"]
            EncodeFFN["SwiGLU Feedforward"]
        end
        
        subgraph "Decoder Block"
            SelfRet["MultiScaleRetention<br>(Masked Self-Retention)"]
            CrossRet["MultiScaleRetention<br>(Masked Cross-Retention)"]
            DecodeLN["Layer Normalization"]
            DecodeFFN["SwiGLU Feedforward"]
        end
        
        Encoder --> EncodeRet
        EncodeRet --> EncodeLN
        EncodeLN --> EncodeFFN
        EncodeFFN --> EmbedOut["Observation Embeddings"]
        
        Decoder --> SelfRet
        SelfRet --> DecodeLN
        EmbedOut --> CrossRet
        DecodeLN --> CrossRet
        CrossRet --> DecodeFFN
        DecodeFFN --> Output["Output Logits"]
    end
```

Sources: [mava/networks/sable_network.py:32-60](), [mava/networks/sable_network.py:159-217](), [mava/networks/sable_network.py:346-363]()

### Two Modes of Operation

Retention networks in Mava support two primary modes of operation:

1. **Chunkwise (Parallel) Mode**: Processes chunks of sequence data in parallel during training
2. **Recurrent Mode**: Processes one step at a time during inference/acting

```mermaid
flowchart LR
    subgraph "Training Phase"
        direction TB
        TrainObs["Observation Sequence"] --> ChunkSplit["Split into Chunks"]
        ChunkSplit --> C1["Chunk 1"] & C2["Chunk 2"] & CX["..."]
        C1 & C2 & CX --> ParallelProc["Parallel Processing"]
        ParallelProc --> TrainOut["Training Output"]
    end
    
    subgraph "Inference Phase"
        direction TB
        InferObs["Current Observation"] --> HiddenState["Hidden State<br>(from previous step)"]
        HiddenState --> RecurrentProc["Recurrent Processing"]
        RecurrentProc --> NewHiddenState["Updated Hidden State"]
        RecurrentProc --> Action["Selected Action"]
        NewHiddenState --> |"For next step"| HiddenState
    end
```

Sources: [mava/networks/retention.py:66-115](), [mava/networks/sable_network.py:412-483]()

## Hidden State Management

Hidden states in retention networks have a specific structure to efficiently track memory across time steps:

```mermaid
flowchart TD
    subgraph "HiddenStates Structure"
        direction LR
        HS["HiddenStates"]
        ENC["encoder<br>(Shape: B,H,NB,HS,HS)"]
        DSR["decoder_self_retn<br>(Shape: B,H,NB,HS,HS)"]
        DCR["decoder_cross_retn<br>(Shape: B,H,NB,HS,HS)"]
        
        HS --> ENC
        HS --> DSR
        HS --> DCR
    end
    
    subgraph "Dimensions"
        direction TB
        B["B: Batch Size"]
        H["H: Number of Heads"]
        NB["NB: Number of Blocks"]
        HSZ["HS: Head Size<br>(embed_dim / n_head)"]
    end
```

Where:
- B: Batch size
- H: Number of heads (from `n_head` in config)
- NB: Number of blocks (from `n_block` in config)
- HS: Head size (embed_dim / n_head)

Sources: [mava/systems/sable/types.py:32-38](), [mava/networks/utils/sable/get_init_hstates.py:20-43]()

## Configuration Options

Retention networks in Mava can be configured through YAML files with the following main parameters:

### Memory-Based (Recurrent) Retention

```yaml
net_config:
  n_block: 1     # Number of encoder/decoder blocks
  embed_dim: 64  # Embedding dimension
  n_head: 1      # Number of retention heads

memory_config:
  type: "rec_sable"                   # Recurrent SABLE type
  decay_scaling_factor: 0.8           # Decay factor for retention
  timestep_positional_encoding: True  # Enable positional encoding
  # timestep_chunk_size is calculated automatically if not specified
```

Sources: [mava/configs/network/rec_retention.yaml:1-16]()

### Feedforward Retention

```yaml
net_config:
  n_block: 1     # Number of encoder/decoder blocks
  embed_dim: 64  # Embedding dimension
  n_head: 1      # Number of retention heads

memory_config:
  type: "ff_sable"  # Feedforward SABLE type
  # agents_chunk_size is calculated automatically if not specified
```

Sources: [mava/configs/network/ff_retention.yaml:1-10]()

## Performance Considerations

### Memory Efficiency

Retention networks provide an efficient alternative to transformers and RNNs:
- No need to store the full sequence history (unlike transformers)
- Can process sequences in parallel during training (unlike RNNs)
- Hidden state size is independent of sequence length

### Computational Patterns

The code supports two primary computational patterns:

1. **Parallel (Chunkwise)**: Used during training for efficiency
   - Splits sequences into chunks for parallel processing
   - Compute retention for all agents in a chunk simultaneously

2. **Recurrent (Sequential)**: Used during inference/acting
   - Process one timestep at a time
   - More memory efficient but less computationally efficient

Sources: [mava/networks/retention.py:66-100](), [mava/networks/retention.py:102-115](), [mava/networks/utils/sable/encode.py:27-84]()

## Relation to SABLE Algorithm

Retention networks are a core component of the SABLE algorithm in Mava. SABLE uses an encoder-decoder architecture where:

1. The encoder uses retention to process observations
2. The decoder uses retention for self-attention on actions
3. The decoder also uses cross-retention between observations and actions

```mermaid
flowchart TD
    subgraph "SABLE Architecture with Retention"
        direction TB
        OBS["Observations"] --> ENC["Encoder<br>(Full Retention)"]
        
        ENC --> OBSREP["Observation Representations"]
        
        OBSREP --> DEC["Decoder"]
        ACT["Actions"] --> DEC
        
        subgraph "Decoder Internals"
            SELF["Self-Retention<br>(Actions)"]
            CROSS["Cross-Retention<br>(Obs x Actions)"]
            SELF --> CROSS
        end
        
        DEC --> OUT["Action Logits"]
    end
```

Sources: [mava/networks/sable_network.py:159-242](), [mava/networks/sable_network.py:346-483]()

## Implementation Details

### Key Classes and Methods

The key classes implementing retention networks are:

1. `SimpleRetention`: Basic retention mechanism
   - `__call__`: Chunkwise (parallel) retention
   - `recurrent`: Sequential retention for inference
   - `get_decay_matrix`: Computes decay weights for retention
   - `get_xi`: Computes cross-chunk decay

2. `MultiScaleRetention`: Multi-head retention with different decay rates
   - Uses multiple `SimpleRetention` instances with different decay rates
   - Applies group normalization to stabilize training
   - Supports positional encoding for timesteps

3. Supporting classes:
   - `PositionalEncoding`: Adds positional information to sequences
   - `EncodeBlock`/`DecodeBlock`: Integrates retention into encoder-decoder architecture

Sources: [mava/networks/retention.py:33-214](), [mava/networks/retention.py:216-323](), [mava/networks/sable_network.py:40-242]()

## Summary

Retention networks provide an efficient memory mechanism for multi-agent reinforcement learning in Mava. They combine benefits of attention mechanisms and recurrent networks while adapting specifically to the challenges of multi-agent environments. The implementation supports both parallel processing for efficient training and sequential processing for inference, making them suitable for a variety of MARL tasks.

Sources: [mava/networks/retention.py](), [mava/networks/sable_network.py]()

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mava/__init__.py](mava/__init__.py)
- [mava/configs/arch/sebulba.yaml](mava/configs/arch/sebulba.yaml)
- [mava/configs/default/rec_iql_sebulba.yaml](mava/configs/default/rec_iql_sebulba.yaml)
- [mava/configs/logger/logger.yaml](mava/configs/logger/logger.yaml)
- [mava/evaluator.py](mava/evaluator.py)
- [mava/systems/ppo/sebulba/ff_ippo.py](mava/systems/ppo/sebulba/ff_ippo.py)
- [mava/utils/config.py](mava/utils/config.py)
- [mava/utils/logger.py](mava/utils/logger.py)
- [mava/utils/make_env.py](mava/utils/make_env.py)
- [mava/wrappers/__init__.py](mava/wrappers/__init__.py)
- [mava/wrappers/episode_metrics.py](mava/wrappers/episode_metrics.py)
- [mava/wrappers/gym.py](mava/wrappers/gym.py)

</details>



The Mava utilities package provides foundational tools and infrastructure that support the operational aspects of multi-agent reinforcement learning (MARL) in JAX. This section documents the core utilities for environment creation, logging, evaluation, and configuration management that underpin the Mava framework.

## Environment Creation Utilities

The environment creation utilities provide standardized functions for instantiating and configuring various environment types with a consistent interface.

### Environment Factory

The environment factory system is implemented in the `make_env.py` module, which creates and configures environments for training and evaluation.

```mermaid
graph TD
    subgraph "Environment Factory System"
        Config["Configuration Object"] --> make["make()"]
        make --> EnvType{"Environment Type"}
        EnvType -->|"Jumanji"| makeJumanji["make_jumanji_env()"]
        EnvType -->|"JaxMarl"| makeJaxMarl["make_jaxmarl_env()"] 
        EnvType -->|"Matrax"| makeMatrax["make_matrax_env()"]
        EnvType -->|"Gigastep"| makeGigastep["make_gigastep_env()"]
        EnvType -->|"Gym"| makeGym["make_gym_env()"]
        
        makeJumanji & makeJaxMarl & makeMatrax & makeGigastep --> AddWrappers["add_extra_wrappers()"]
        makeGym --> GymToJumanji["GymToJumanji"]
        
        AddWrappers --> TrainEnv["train_env: MarlEnv"]
        AddWrappers --> EvalEnv["eval_env: MarlEnv"]
        GymToJumanji --> EnvOut["Standardized Environment"]
    end
```

Sources: [mava/utils/make_env.py:267-292]()

The environment factory leverages various registries that map environment names to appropriate generator and wrapper classes:

```
Environment Type    Registry Variable       Supported Environments
------------------  ---------------------   -------------------------
Jumanji             _jumanji_registry       RobotWarehouse, LevelBasedForaging, Connector, VectorConnector, Cleaner
JaxMarl             _jaxmarl_registry       Smax, MaBrax, MPE
Matrax              _matrax_registry        Matrax
Gigastep            _gigastep_registry      Gigastep
Gymnasium           _gym_registry           RobotWarehouse, LevelBasedForaging, SMACLite
```

Sources: [mava/utils/make_env.py:64-84]()

### Standard Wrappers

The `add_extra_wrappers` function applies standard wrappers to ensure consistent environment interfaces:

```mermaid
graph TD
    subgraph "Environment Wrapper Flow"
        Env["Raw Environment"] --> Config{"config.system.add_agent_id & ~config.env.implicit_agent_id?"}
        Config -->|"True"| AgentID["AgentIDWrapper"]
        Config -->|"False"| AutoReset["AutoResetWrapper"]
        AgentID --> AutoReset
        AutoReset --> RecordMetrics["RecordEpisodeMetrics"]
        RecordMetrics --> StandardizedEnv["Standardized Environment"]
    end
```

Sources: [mava/utils/make_env.py:87-101](), [mava/wrappers/__init__.py:16-36]()

## Logging System

The logging system in Mava provides infrastructure for recording metrics during training, evaluation, and inference.

```mermaid
graph TD
    subgraph "Logging System Architecture"
        SystemInteraction["System Components"] --> Metrics["Metrics Dictionary"]
        Metrics --> MavaLogger["MavaLogger"]
        MavaLogger --> CustomMetricsFn["custom_metrics_fn"]
        CustomMetricsFn --> ProcessedMetrics["Processed Metrics"]
        
        LogEvent["LogEvent Enum"] --> MavaLogger
        LogEvent --> TRAIN["TRAIN: trainer"]
        LogEvent --> EVAL["EVAL: evaluator"]
        LogEvent --> ACT["ACT: actor"]
        LogEvent --> ABSOLUTE["ABSOLUTE: absolute"]
        LogEvent --> MISC["MISC: misc"]
        
        MavaLogger --> MultiLogger["MultiLogger"]
        
        MultiLogger --> ConsoleLogger["ConsoleLogger\n(Terminal Output)"]
        MultiLogger --> NeptuneLogger["NeptuneLogger\n(Neptune.ai Integration)"]
        MultiLogger --> JsonLogger["JsonLogger\n(marl-eval Compatible)"]
        MultiLogger --> TensorboardLogger["TensorboardLogger\n(TensorBoard Integration)"]
    end
```

Sources: [mava/utils/logger.py:42-48](), [mava/utils/logger.py:91-155](), [mava/utils/logger.py:190-209]()

### MavaLogger

The `MavaLogger` class serves as the main entry point for all logging operations:

```python
class MavaLogger:
    def __init__(self, config: DictConfig, custom_metrics_fn: Callable = winrate_custom_metric)
    def log_config(self, config: Dict | None = None) -> None
    def log(self, metrics: Metrics, t: int, t_eval: int, event: LogEvent) -> None
    def stop(self) -> None
```

The logger supports various event types through the `LogEvent` enum, enabling categorization of metrics by their source:

```python
class LogEvent(Enum):
    ACT = "actor"      # Metrics from acting in the environment
    TRAIN = "trainer"  # Metrics from training/learning
    EVAL = "evaluator" # Metrics from evaluation
    ABSOLUTE = "absolute" # Final evaluation metrics
    MISC = "misc"      # Miscellaneous metrics
```

Sources: [mava/utils/logger.py:42-48](), [mava/utils/logger.py:91-155]()

### Backend Loggers

Mava supports multiple logging backends through a common `BaseLogger` interface:

```mermaid
graph TD
    subgraph "Logger Implementation Hierarchy"
        BaseLogger["BaseLogger\n(Abstract Base Class)"] --> MultiLogger["MultiLogger"]
        BaseLogger --> ConsoleLogger["ConsoleLogger"]
        BaseLogger --> NeptuneLogger["NeptuneLogger"]
        BaseLogger --> JsonLogger["JsonLogger"]
        BaseLogger --> TensorboardLogger["TensorboardLogger"]
        
        MultiLogger -->|"contains"| Loggers["Multiple Logger Instances"]
    end
```

Each logger implements methods to:
- Log individual statistics (`log_stat`)
- Log configuration (`log_config`)
- Log dictionaries of metrics (`log_dict`)
- Clean up resources (`stop`)

Sources: [mava/utils/logger.py:157-187](), [mava/utils/logger.py:190-209]()

### Custom Metrics

The logging system supports custom metric transformations, such as calculating win rates from episode outcomes:

```python
def winrate_custom_metric(metrics: Metrics) -> Metrics:
    """Calculate win rate from episode metrics."""
    if "won_episode" not in metrics:
        return metrics
    
    # Count episodes and wins
    is_terminal_steps = metrics.get("is_terminal_step", np.array([]))
    n_episodes: int = np.sum(is_terminal_steps)
    
    if n_episodes == 0:
        return metrics
        
    n_won_episodes: int = np.sum(metrics["won_episode"])
    win_rate: float = (n_won_episodes / n_episodes) * 100
    
    # Update metrics dictionary
    metrics["win_rate"] = win_rate
    metrics.pop("won_episode")
    
    return metrics
```

Sources: [mava/utils/logger.py:50-88]()

## Evaluation System

The evaluation system provides tools for assessing agent performance in environments.

```mermaid
graph TD
    subgraph "Evaluation System Architecture"
        Config["Configuration"] --> get_eval_fn["get_eval_fn()"]
        Env["Environment"] --> get_eval_fn
        ActorFn["ActorApply Function"] --> make_ff_eval_act_fn["make_ff_eval_act_fn()"]
        ActorFn --> make_rec_eval_act_fn["make_rec_eval_act_fn()"]
        
        make_ff_eval_act_fn & make_rec_eval_act_fn --> act_fn["act_fn: EvalActFn"]
        act_fn --> get_eval_fn
        
        get_eval_fn --> EvaluationFunction["eval_fn: EvalFn"]
        
        EvaluationFunction --> ResetEnv["Reset Environment"]
        ResetEnv --> EnvStep["Step Environment"]
        EnvStep --> CollectMetrics["Collect Metrics"]
        CollectMetrics --> CheckDone{"Episode Done?"}
        CheckDone -->|"No"| EnvStep
        CheckDone -->|"Yes"| AggregateMetrics["Aggregate Metrics"]
        AggregateMetrics --> ReturnMetrics["Return Metrics Dictionary"]
    end
```

Sources: [mava/evaluator.py:82-171](), [mava/evaluator.py:174-208]()

### EvalFn Generation

The `get_eval_fn` function creates an evaluation function that can assess agent performance:

```python
def get_eval_fn(
    env: MarlEnv, 
    act_fn: EvalActFn, 
    config: DictConfig, 
    absolute_metric: bool
) -> EvalFn:
    """Creates a function that can be used to evaluate agents on a given environment."""
    # Configure evaluation parameters
    n_devices = jax.device_count()
    eval_episodes = (
        config.arch.num_absolute_metric_eval_episodes
        if absolute_metric
        else config.arch.num_eval_episodes
    )
    # ...
    
    def eval_fn(params: FrozenDict, key: PRNGKey, init_act_state: ActorState) -> Metrics:
        """Evaluates the given params on an environment and returns relevant metrics."""
        # ...implementation...
    
    def timed_eval_fn(params: FrozenDict, key: PRNGKey, init_act_state: ActorState) -> Metrics:
        """Wrapper around eval function to time it and add steps per second metric."""
        # ...implementation...
    
    return timed_eval_fn
```

Sources: [mava/evaluator.py:82-171]()

### Actor Functions

Mava provides utility functions to create standardized actor functions for both feedforward and recurrent networks:

```python
def make_ff_eval_act_fn(actor_apply_fn: ActorApply, config: DictConfig) -> EvalActFn:
    """Makes an act function for feedforward networks."""
    
    def eval_act_fn(params, timestep, key, actor_state):
        pi = actor_apply_fn(params, timestep.observation)
        action = pi.mode() if config.arch.evaluation_greedy else pi.sample(seed=key)
        return action, {}
        
    return eval_act_fn

def make_rec_eval_act_fn(actor_apply_fn: RecActorApply, config: DictConfig) -> EvalActFn:
    """Makes an act function for recurrent networks."""
    
    def eval_act_fn(params, timestep, key, actor_state):
        # Handle recurrent state
        hidden_state = actor_state["hidden_state"]
        # Process observation with recurrent network
        hidden_state, pi = actor_apply_fn(params, hidden_state, processed_obs)
        action = pi.mode() if config.arch.evaluation_greedy else pi.sample(seed=key)
        return action, {"hidden_state": hidden_state}
        
    return eval_act_fn
```

Sources: [mava/evaluator.py:174-208]()

## Configuration Utilities

The configuration utilities ensure that system parameters are valid and consistent.

```mermaid
graph TD
    subgraph "Configuration System"
        Config["Configuration Object"] --> check_total_timesteps["check_total_timesteps()"]
        
        Config --> ArchCheck{"Architecture?"}
        ArchCheck -->|"Anakin"| AnakinConfig["Anakin Configuration"]
        ArchCheck -->|"Sebulba"| SebulbaConfig["Sebulba Configuration"]
        
        SebulbaConfig --> SebulbaChecks["base_sebulba_checks()\nppo_sebulba_checks()"]
        
        check_total_timesteps & AnakinConfig & SebulbaChecks --> ValidatedConfig["Validated Configuration"]
    end
```

Sources: [mava/utils/config.py:21-46](), [mava/utils/config.py:47-81]()

### Total Timesteps Calculation

The `check_total_timesteps` function calculates and validates the total number of environment timesteps for training:

```python
def check_total_timesteps(config: DictConfig) -> DictConfig:
    """Check if total_timesteps is set, if not, set it based on other parameters"""
    
    # Determine architecture-specific parameters
    if config.arch.architecture_name == "anakin":
        n_devices = len(jax.devices())
        update_batch_size = config.system.update_batch_size
    else:
        n_devices = 1  # Sebulba uses a single device for updating
        update_batch_size = 1
    
    # Calculate total timesteps or number of updates
    if config.system.total_timesteps is None:
        config.system.total_timesteps = int(
            n_devices
            * config.system.num_updates
            * config.system.rollout_length
            * update_batch_size
            * config.arch.num_envs
        )
    else:
        config.system.num_updates = int(
            config.system.total_timesteps
            // config.system.rollout_length
            // update_batch_size
            // config.arch.num_envs
            // n_devices
        )
        
    return config
```

Sources: [mava/utils/config.py:47-81]()

### Sebulba Configuration Checks

For the Sebulba architecture, special configuration checks ensure parameter compatibility:

```python
def base_sebulba_checks(config: DictConfig) -> None:
    """Checks that the given config does not have conflicting values."""
    # Ensure number of updates is greater than number of evaluations
    assert config.system.num_updates > config.arch.num_evaluation
    
    # Calculate updates per evaluation
    config.system.num_updates_per_eval = config.system.num_updates // config.arch.num_evaluation
    
    # Ensure environment count is divisible by learner device count
    assert config.arch.num_envs % len(config.arch.learner_device_ids) == 0
```

Sources: [mava/utils/config.py:21-33]()

## Episode Metrics Recording

The `RecordEpisodeMetrics` wrapper tracks episode metrics such as returns and lengths.

```mermaid
graph TD
    subgraph "Episode Metrics Recording"
        Env["Environment Step"] --> UpdateMetrics["Update Running Metrics"]
        UpdateMetrics --> IsDone{"Episode Done?"}
        IsDone -->|"Yes"| FinalizeMetrics["Store Final Metrics"]
        IsDone -->|"No"| ContinueTracking["Continue Tracking"]
        
        FinalizeMetrics --> ResetCounters["Reset Running Counters"]
        
        ResetCounters & ContinueTracking --> NextStep["Next Step"]
    end
```

The wrapper maintains:
- Running counters for episode returns and lengths
- Final episode metrics for completed episodes
- Terminal step flags for identifying episode boundaries

Sources: [mava/wrappers/episode_metrics.py:47-112]()

## Checkpointing

The checkpointing system enables saving and loading model parameters and experiment state.

```mermaid
graph TD
    subgraph "Checkpointing System"
        CheckpointConfig["Checkpointing Configuration"] --> SaveModel{"save_model?"}
        SaveModel -->|"True"| Checkpointer["Checkpointer"]
        SaveModel -->|"False"| NoCheckpoints["No Checkpoints"]
        
        Checkpointer --> SaveInterval["save_interval_steps"]
        Checkpointer --> MaxKeep["max_to_keep"]
        Checkpointer --> KeepPeriod["keep_period"]
        
        CheckpointConfig --> LoadModel{"load_model?"}
        LoadModel -->|"True"| RestoreParams["restore_params()"]
        LoadModel -->|"False"| NoRestore["Start Fresh"]
    end
```

Configuration parameters for checkpointing include:
- `save_model`: Whether to save model checkpoints
- `save_interval_steps`: Number of steps between saving checkpoints
- `max_to_keep`: Maximum number of checkpoints to maintain
- `load_model`: Whether to load a model checkpoint
- `checkpoint_uid`: Unique identifier for the checkpoint

Sources: [mava/configs/logger/logger.yaml:44-56]()

## Summary

The utilities package in Mava provides critical infrastructure components that enable:
1. Standardized environment creation and configuration
2. Comprehensive metric logging across multiple backends
3. Robust evaluation of agent performance
4. Parameter validation and configuration management
5. State tracking and checkpointing

These utilities form the foundation upon which the rest of the Mava framework is built, allowing researchers to focus on algorithm development rather than infrastructure concerns.

---

# Page: Logging

# Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mava/configs/logger/logger.yaml](mava/configs/logger/logger.yaml)
- [mava/utils/logger.py](mava/utils/logger.py)

</details>



## Purpose and Overview

The Mava logging system provides flexible, configurable mechanisms for tracking, storing, and visualizing metrics during multi-agent reinforcement learning experiments. This document describes the logging architecture, available logger types, configuration options, and usage patterns.

For information about checkpointing functionality, which is closely related but separate, see [Checkpointing](#7.2).

Sources: [mava/utils/logger.py:91-154]()

## Logging Architecture

The Mava logging system is designed with a modular architecture that supports multiple logging backends simultaneously. This enables metrics to be captured and presented in various formats suitable for different use cases.

```mermaid
graph TD
    App["Application Code"] -->|"Uses"| MavaLogger["MavaLogger"]
    MavaLogger -->|"Wraps"| MultiLogger["MultiLogger"]
    MavaLogger -->|"Applies"| CustomMetrics["Custom Metrics Function"]
    
    MultiLogger -->|"Routes to"| ConsoleLogger["ConsoleLogger"]
    MultiLogger -->|"Routes to"| NeptuneLogger["NeptuneLogger"]
    MultiLogger -->|"Routes to"| TensorboardLogger["TensorboardLogger"]
    MultiLogger -->|"Routes to"| JsonLogger["JsonLogger"]
    
    ConsoleLogger -->|"Outputs to"| Console["Console/Stdout"]
    NeptuneLogger -->|"Uploads to"| Neptune["Neptune.ai"]
    TensorboardLogger -->|"Writes to"| Tensorboard["Tensorboard Files"]
    JsonLogger -->|"Writes to"| Json["JSON Files"]
    
    Config["Configuration (YAML)"] -->|"Configures"| MavaLogger
```

At the core of the system is the `MavaLogger` class, which serves as the main entry point for logging operations. It wraps a `MultiLogger` that routes logging calls to one or more specialized logger implementations. Each specialized logger handles a specific backend (console, Neptune.ai, TensorBoard, or JSON files).

The system is configured through a YAML configuration file using Hydra, which allows for flexible customization of logging behavior.

Sources: [mava/utils/logger.py:91-154](), [mava/utils/logger.py:190-209](), [mava/utils/logger.py:436-467]()

## Logger Types and Class Hierarchy

The logging system follows an object-oriented architecture with a clear class hierarchy:

```mermaid
classDiagram
    class BaseLogger {
        <<abstract>>
        +log_stat(key, value, step, eval_step, event)
        +log_dict(data, step, eval_step, event)
        +log_config(config)
        +stop()
    }
    
    class MultiLogger {
        -loggers: List[BaseLogger]
        +log_stat(key, value, step, eval_step, event)
        +log_dict(data, step, eval_step, event)
        +log_config(config)
        +stop()
    }
    
    class ConsoleLogger {
        +log_stat(key, value, step, eval_step, event)
        +log_dict(data, step, eval_step, event)
        +log_config(config)
    }
    
    class NeptuneLogger {
        -logger: Neptune
        -detailed_logging: bool
        -upload_json_data: bool
        +log_stat(key, value, step, eval_step, event)
        +log_config(config)
        +stop()
    }
    
    class TensorboardLogger {
        -log: Function
        +log_stat(key, value, step, eval_step, event)
        +log_config(config)
    }
    
    class JsonLogger {
        -logger: MarlEvalJsonLogger
        -_METRICS_TO_LOG: List[str]
        +log_stat(key, value, step, eval_step, event)
        +log_config(config)
    }
    
    class MavaLogger {
        -logger: BaseLogger
        -cfg: DictConfig
        -custom_metrics_fn: Function
        +log_config(config)
        +log(metrics, t, t_eval, event)
        +stop()
    }
    
    BaseLogger <|-- MultiLogger
    BaseLogger <|-- ConsoleLogger
    BaseLogger <|-- NeptuneLogger
    BaseLogger <|-- TensorboardLogger
    BaseLogger <|-- JsonLogger
    
    MavaLogger o-- BaseLogger
    MultiLogger o-- BaseLogger
```

### Logger Types

Mava provides several specialized logger implementations:

1. **ConsoleLogger**: Outputs metrics to the console with color-coded formatting for different event types. Useful for real-time monitoring during development and debugging.

2. **NeptuneLogger**: Logs metrics to Neptune.ai, a powerful experiment tracking platform. Supports uploading experiment configurations, detailed metrics, and optional JSON data for comprehensive experiment tracking.

3. **TensorboardLogger**: Writes metrics to TensorBoard, which provides visualization capabilities and is widely used in the machine learning community.

4. **JsonLogger**: Logs specific metrics to JSON files in a format compatible with marl-eval, facilitating post-experiment analysis and visualization.

Sources: [mava/utils/logger.py:157-187](), [mava/utils/logger.py:212-287](), [mava/utils/logger.py:289-309](), [mava/utils/logger.py:312-370](), [mava/utils/logger.py:373-434]()

## Log Events

The logging system categorizes metrics using the `LogEvent` enum, which defines different types of events:

| Event Type | Description | Color (Console) |
|------------|-------------|-----------------|
| ACT | Actor-related events | Cyan |
| TRAIN | Trainer-related events | Magenta |
| EVAL | Evaluator-related events | Green |
| ABSOLUTE | Absolute events (not relative to training progress) | Blue |
| MISC | Miscellaneous events | Yellow |

Events affect how metrics are displayed and where they're logged. For example, only EVAL and ABSOLUTE events are logged to JSON files, while all events are logged to the console with appropriate color coding.

Sources: [mava/utils/logger.py:42-47](), [mava/utils/logger.py:374-380]()

## Configuration

The logging system is configured through a YAML file (`logger.yaml`), which is loaded by Hydra. Here's an example of the configuration structure:

```yaml
base_exp_path: results/  # Base path where logs will be stored

loggers:
  console:
    _target_: mava.utils.logger.ConsoleLogger
    enabled: True
  neptune:
    _target_: mava.utils.logger.NeptuneLogger
    enabled: False
    run_id: ~
    project: Instadeep/mava-benchmark
    tag: [delete]
    group_tag: [delete]
    detailed_logging: False
    architecture_name: ${arch.architecture_name}
    upload_json_data: False
  json:
    _target_: mava.utils.logger.JsonLogger
    enabled: False
    path: ~
    task_name: ${env.scenario.task_name}
    env_name: ${env.env_name}
    seed: ${system.seed}
  tensorboard:
    _target_: mava.utils.logger.TensorboardLogger
    enabled: False
```

Each logger has an `enabled` flag that determines whether it's activated. Additional configuration options are specific to each logger type. The system creates only the enabled loggers during initialization.

Sources: [mava/configs/logger/logger.yaml:1-43](), [mava/utils/logger.py:436-467]()

## Logging Process

When metrics are logged, they go through several processing steps before being sent to the logging backends:

```mermaid
sequenceDiagram
    participant App as "Algorithm Code"
    participant ML as "MavaLogger"
    participant Multi as "MultiLogger"
    participant SL as "Specialized Loggers"
    
    App->>ML: log(metrics, t, t_eval, event)
    Note over ML: Apply custom metrics function
    
    alt event == LogEvent.TRAIN
        ML->>ML: Apply mean to metrics
    else
        ML->>ML: Apply describe to metrics (mean/std/min/max)
    end
    
    ML->>Multi: log_dict(metrics, t, t_eval, event)
    
    loop for each enabled logger
        Multi->>SL: log_dict(metrics, t, t_eval, event)
        SL->>SL: Flatten nested metrics
        
        loop for each metric
            SL->>SL: log_stat(key, value, t, t_eval, event)
        end
    end
```

1. Metrics are passed to `MavaLogger.log()` along with timestep information and an event type.
2. Custom metrics functions are applied (e.g., calculating win rate from raw metrics).
3. Metrics are processed differently based on the event type:
   - For TRAIN events, mean values are calculated.
   - For other events, mean, std, min, and max are calculated using the `describe` function.
4. The processed metrics are passed to each enabled specialized logger.
5. Each logger flattens nested metrics and logs them according to its specific implementation.

Sources: [mava/utils/logger.py:124-150](), [mava/utils/logger.py:177-184](), [mava/utils/logger.py:475-481]()

## Custom Metrics

The logging system supports custom metric calculations through the `custom_metrics_fn` parameter of `MavaLogger`. This function takes raw metrics and processes them to derive new metrics.

A default implementation, `winrate_custom_metric`, is provided as an example. It calculates win rate by dividing the number of won episodes by the total number of episodes:

```python
def winrate_custom_metric(metrics: Metrics) -> Metrics:
    # Check if won_episode exists
    if "won_episode" not in metrics:
        return metrics
        
    # Count terminal steps (episode completions)
    is_terminal_steps = metrics.get("is_terminal_step", np.array([]))
    n_episodes: int = np.sum(is_terminal_steps)
    
    # If no complete episodes, return unchanged
    if n_episodes == 0:
        return metrics
        
    # Calculate win rate
    n_won_episodes: int = np.sum(metrics["won_episode"])
    win_rate: float = (n_won_episodes / n_episodes) * 100
    
    # Update metrics
    metrics["win_rate"] = win_rate
    metrics.pop("won_episode")
    
    return metrics
```

To implement custom metrics, create a function with the same signature and pass it to `MavaLogger` during initialization.

Sources: [mava/utils/logger.py:50-88](), [mava/utils/logger.py:124-136]()

## Usage Example

Here's a typical usage pattern for the logging system:

1. **Initialize the logger**:
   ```python
   # Config loaded through Hydra
   logger = MavaLogger(config)
   ```

2. **Log configuration**:
   ```python
   logger.log_config()
   ```

3. **Log metrics during training**:
   ```python
   # Log training metrics
   logger.log(training_metrics, timestep, eval_count, LogEvent.TRAIN)
   
   # Log evaluation metrics
   logger.log(eval_metrics, timestep, eval_count, LogEvent.EVAL)
   ```

4. **Stop the logger when done**:
   ```python
   logger.stop()
   ```

Sources: [mava/utils/logger.py:91-154]()

## Viewing Logs

Each logger type has a different method for viewing logs:

| Logger Type | Viewing Method |
|-------------|----------------|
| ConsoleLogger | Output appears directly in the console during execution |
| NeptuneLogger | Access the Neptune.ai dashboard using your account credentials |
| TensorboardLogger | Run TensorBoard and point it to the logs directory: `tensorboard --logdir=results/tensorboard/system_name/unique_token` |
| JsonLogger | Process the JSON file with marl-eval or other tools that can visualize JSON metrics |

Sources: [mava/utils/logger.py:289-309](), [mava/utils/logger.py:212-287](), [mava/utils/logger.py:312-370](), [mava/utils/logger.py:373-434]()

---

# Page: Checkpointing

# Checkpointing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mava/configs/network/transformer.yaml](mava/configs/network/transformer.yaml)
- [mava/configs/system/mat/mat.yaml](mava/configs/system/mat/mat.yaml)
- [mava/networks/attention.py](mava/networks/attention.py)
- [mava/networks/mat_network.py](mava/networks/mat_network.py)
- [mava/networks/utils/__init__.py](mava/networks/utils/__init__.py)
- [mava/networks/utils/mat/__init__.py](mava/networks/utils/mat/__init__.py)
- [mava/networks/utils/mat/decode.py](mava/networks/utils/mat/decode.py)
- [mava/systems/mat/anakin/mat.py](mava/systems/mat/anakin/mat.py)
- [mava/systems/mat/types.py](mava/systems/mat/types.py)
- [mava/systems/ppo/anakin/ff_ippo.py](mava/systems/ppo/anakin/ff_ippo.py)
- [mava/systems/ppo/anakin/ff_mappo.py](mava/systems/ppo/anakin/ff_mappo.py)
- [mava/systems/ppo/anakin/rec_ippo.py](mava/systems/ppo/anakin/rec_ippo.py)
- [mava/systems/ppo/anakin/rec_mappo.py](mava/systems/ppo/anakin/rec_mappo.py)
- [mava/systems/q_learning/anakin/rec_iql.py](mava/systems/q_learning/anakin/rec_iql.py)
- [mava/systems/q_learning/anakin/rec_qmix.py](mava/systems/q_learning/anakin/rec_qmix.py)
- [mava/systems/q_learning/types.py](mava/systems/q_learning/types.py)
- [mava/systems/sable/anakin/ff_sable.py](mava/systems/sable/anakin/ff_sable.py)
- [mava/systems/sable/anakin/rec_sable.py](mava/systems/sable/anakin/rec_sable.py)
- [mava/systems/sac/anakin/ff_hasac.py](mava/systems/sac/anakin/ff_hasac.py)
- [mava/systems/sac/anakin/ff_isac.py](mava/systems/sac/anakin/ff_isac.py)
- [mava/systems/sac/anakin/ff_masac.py](mava/systems/sac/anakin/ff_masac.py)
- [mava/utils/checkpointing.py](mava/utils/checkpointing.py)

</details>



The Mava checkpointing system provides robust mechanisms for saving and loading model states during multi-agent reinforcement learning training. This page documents the checkpointing functionality, explaining how to use it to preserve training progress and resume experiments.

## Overview

The checkpointing system allows researchers to:

- Save model parameters at regular intervals during training
- Track and save the best-performing models based on evaluation metrics
- Preserve and restore hidden states for recurrent models
- Continue training from previously saved checkpoints
- Store experiment configuration and metadata alongside model parameters

For configuration details regarding training environments and agents, see other relevant pages in this wiki.

```mermaid
graph TD
    subgraph "Checkpoint System Components"
        direction LR
        CP["Checkpointer"]
        OR["orbax.checkpoint<br>Backend"]
        META["Metadata Storage"]
        VERSIONING["Version Control"]
        
        CP --> OR
        CP --> META
        CP --> VERSIONING
    end

    subgraph "Interfaces"
        SAVE["save()"] 
        RESTORE["restore_params()"]
        CONFIG["get_cfg()"]
        
        SAVE --> CP
        RESTORE --> CP
        CONFIG --> CP
    end

    subgraph "Common Operations"
        TRAIN_SAVE["Save during training"]
        EVAL_SAVE["Save after evaluation"]
        BEST_SAVE["Save best model"]
        RESUME["Resume training"]
        
        TRAIN_SAVE --> SAVE
        EVAL_SAVE --> SAVE
        BEST_SAVE --> SAVE
        RESUME --> RESTORE
    end
```

Sources: [mava/utils/checkpointing.py:34-207]()

## Core Implementation

The checkpointing system is built around the `Checkpointer` class, which provides a wrapper around Orbax's checkpointing library with additional functionality specific to Mava's needs.

### Checkpointer Class

The `Checkpointer` class offers the following key methods:

1. **Initialization**: Configures checkpoint storage location and retention policies
2. **Save**: Saves model parameters and metadata at specific timesteps
3. **Restore**: Loads model parameters and optionally hidden states
4. **Get Configuration**: Retrieves stored metadata from checkpoints

```mermaid
classDiagram
    class Checkpointer {
        +__init__(model_name, metadata, rel_dir, checkpoint_uid, save_interval_steps, max_to_keep, keep_period)
        +save(timestep, unreplicated_learner_state, episode_return)
        +restore_params(input_params, timestep, restore_hstates, THiddenState)
        +get_cfg()
        -_manager: CheckpointManager
    }
    
    class OrbaxBackend {
        +CheckpointManager
        +PyTreeCheckpointer
        +CheckpointManagerOptions
    }
    
    Checkpointer --> OrbaxBackend : uses
```

Sources: [mava/utils/checkpointing.py:34-207]()

### Version Compatibility

The checkpointer includes version tracking to ensure compatibility between different versions:

```python
CHECKPOINTER_VERSION = 2.0
```

When loading checkpoints, the system verifies major version compatibility, allowing minor version differences but preventing loading from incompatible major versions.

Sources: [mava/utils/checkpointing.py:31]()

## Usage in Training Systems

The checkpointing system is integrated into various training systems in Mava. Here's how it's typically used:

```mermaid
sequenceDiagram
    participant Training as Training Loop
    participant Evaluator as Evaluator
    participant Checkpointer as Checkpointer
    participant FS as File System

    Training->>Evaluator: Evaluate current model
    Evaluator->>Training: Return evaluation metrics
    
    alt Save current checkpoint
        Training->>Checkpointer: save(timestep, learner_state, episode_return)
        Checkpointer->>FS: Write checkpoint files
    end
    
    alt Save best checkpoint
        Training->>Training: Check if best performance
        Training->>Checkpointer: save best parameters
        Checkpointer->>FS: Write best model files
    end
    
    alt Measure absolute metric
        Training->>Evaluator: Evaluate with best params
        Evaluator->>Training: Return absolute metrics
        Training->>Checkpointer: Save final results
    end
```

Sources: 
- [mava/systems/q_learning/anakin/rec_qmix.py:640-649]()
- [mava/systems/sable/anakin/ff_sable.py:562-569]()
- [mava/systems/mat/anakin/mat.py:513-519]()

### Integration Examples

Different MARL systems integrate checkpointing in similar ways:

#### Q-Learning Example (QMIX)

```python
# Initialize checkpointer
checkpointer = Checkpointer(
    metadata=cfg,  # Save all config as metadata
    model_name=cfg.logger.system_name,
    **cfg.logger.checkpointing.save_args,  # Checkpoint args
)

# During training loop
checkpointer.save(
    timestep=t,
    unreplicated_learner_state=unreplicated_learner_state,
    episode_return=episode_return,
)
```

Sources: [mava/systems/q_learning/anakin/rec_qmix.py:587-649]()

#### Actor-Critic Example (MAT)

```python
# Save checkpoint of learner state
checkpointer.save(
    timestep=steps_per_rollout * (eval_step + 1),
    unreplicated_learner_state=unreplicate_n_dims(learner_output.learner_state),
    episode_return=episode_return,
)
```

Sources: [mava/systems/mat/anakin/mat.py:513-519]()

## Configuration

Checkpointing behavior is configured through the Hydra configuration system. The following options are typically available:

| Option | Description | Default |
|--------|-------------|---------|
| `save_model` | Whether to enable checkpoint saving | `True` |
| `load_model` | Whether to load from an existing checkpoint | `False` |
| `save_args` | Arguments passed to checkpointer, including path, frequency | Varies |
| `load_args` | Arguments for loading, including checkpoint path | Varies |
| `save_interval_steps` | How frequently to save checkpoints (in timesteps) | `1` |
| `max_to_keep` | Maximum number of checkpoints to retain | `1` |
| `keep_period` | Checkpoints to keep at regular intervals | `None` |

Sources:
- [mava/systems/q_learning/anakin/rec_qmix.py:587-591]()
- [mava/utils/checkpointing.py:37-46]()

## File Structure

Checkpoints are organized in the filesystem as follows:

```
{working_directory}/checkpoints/{model_name}/{checkpoint_uid}/...
```

Where:
- `working_directory`: Current working directory
- `model_name`: Name of the model (e.g., "rec_qmix", "mat")
- `checkpoint_uid`: Unique identifier (timestamp by default or user-specified)

Within each checkpoint directory, Orbax creates structured storage for model parameters and metadata.

Sources: [mava/utils/checkpointing.py:101-102]()

## Saving and Loading Checkpoints

### Saving Checkpoints

The save function stores unreplicated learner states along with metric information:

```python
def save(
    self,
    timestep: int,
    unreplicated_learner_state: MavaState,
    episode_return: Numeric = 0.0,
) -> bool:
    """Save the learner state."""
    model_save_success: bool = self._manager.save(
        step=timestep,
        items={"learner_state": unreplicated_learner_state},
        metrics={"episode_return": float(episode_return)},
    )
    return model_save_success
```

Sources: [mava/utils/checkpointing.py:114-145]()

### Restoring Checkpoints

The restore function loads model parameters and optionally hidden states:

```python
def restore_params(
    self,
    input_params: Any,
    timestep: Optional[int] = None,
    restore_hstates: bool = False,
    THiddenState: Optional[Type] = None,
) -> Tuple[Any, Optional[Any]]:
    """Restore params and hidden states"""
    # ... implementation details ...
    return restored_params, restored_hstates
```

Sources: [mava/utils/checkpointing.py:147-196]()

## Checkpointing Flow in Training

The following diagram shows how checkpointing fits into the training loop:

```mermaid
graph TD
    subgraph "Mava Training Loop"
        direction LR
        INIT["Initialize"]
        TRAIN["Train"]
        EVAL["Evaluate"]
        CHECK["Save Checkpoint"]
        RESUME["Resume Training"]
        
        INIT --> TRAIN
        TRAIN --> EVAL
        EVAL --> CHECK
        CHECK --> TRAIN
        RESUME -->|"Load checkpoint"| TRAIN
    end
    
    subgraph "Checkpointing Components"
        ORBAX["Orbax Checkpoint Manager"]
        META_STORE["Metadata Storage"]
        VERSIONING["Version Compatibility"]
        BEST_TRACK["Best Model Tracking"]
        
        ORBAX --> META_STORE
        ORBAX --> VERSIONING
        ORBAX --> BEST_TRACK
    end
    
    CHECK --> ORBAX
    RESUME --> ORBAX
```

Sources:
- [mava/systems/q_learning/anakin/rec_qmix.py:547-667]()
- [mava/systems/sable/anakin/ff_sable.py:457-597]()
- [mava/systems/mat/anakin/mat.py:407-545]()

## Handling Recurrent Networks

For recurrent networks (like QMIX, recurrent SABLE, etc.), the checkpointing system can also save and restore hidden states:

```mermaid
graph TD
    subgraph "Recurrent Model Checkpointing"
        SAVE_PARAM["Save Parameters"]
        SAVE_HS["Save Hidden States"]
        LOAD_PARAM["Restore Parameters"]
        LOAD_HS["Restore Hidden States"]
        CONT["Continue Training"]
        
        SAVE_PARAM --> SAVE_HS
        LOAD_PARAM --> LOAD_HS
        LOAD_HS --> CONT
    end
    
    CP["Checkpointer.save()"] --> SAVE_PARAM
    RP["Checkpointer.restore_params()"] --> LOAD_PARAM
```

Examples of restoring hidden states in recurrent networks:

```python
# Restoring parameters and hidden states for recurrent networks
restored_params, restored_hstates = loaded_checkpoint.restore_params(
    input_params=params, 
    restore_hstates=True, 
    THiddenState=HiddenStates
)

# Update the params and hidden states
params = restored_params
hstates = restored_hstates if restored_hstates else hstates
```

Sources: 
- [mava/systems/ppo/anakin/rec_ippo.py:484-489]()
- [mava/systems/sable/anakin/rec_sable.py:446-451]()

## Best Practices

When using the checkpointing system, consider the following best practices:

1. **Save Frequency**: Set appropriate `save_interval_steps` to balance storage usage and training safety
2. **Checkpoint Retention**: Configure `max_to_keep` based on storage constraints and needs
3. **Version Compatibility**: Be cautious when loading checkpoints from different Mava versions
4. **Absolute Metrics**: Use the absolute metric feature to capture final performance with the best model

Sources: 
- [mava/systems/q_learning/anakin/rec_qmix.py:635-637]()
- [mava/systems/sable/anakin/ff_sable.py:570-573]()

## Implementation Details

The Checkpointer class uses Orbax to handle the PyTree structure of JAX/Flax parameters:

```python
# Initialize Orbax components
orbax_checkpointer = orbax.checkpoint.PyTreeCheckpointer()
options = orbax.checkpoint.CheckpointManagerOptions(
    create=True,
    best_fn=lambda x: x["episode_return"],
    best_mode="max",
    save_interval_steps=save_interval_steps,
    max_to_keep=max_to_keep,
    keep_period=keep_period,
)

# Create the checkpoint manager
self._manager = orbax.checkpoint.CheckpointManager(
    directory=os.path.join(os.getcwd(), rel_dir, model_name, checkpoint_str),
    checkpointers=orbax_checkpointer,
    options=options,
    metadata={"checkpointer_version": CHECKPOINTER_VERSION, ...},
)
```

Sources: [mava/utils/checkpointing.py:70-109]()

## Conclusion

The Mava checkpointing system provides a flexible and robust way to save and restore training progress in multi-agent reinforcement learning experiments. By integrating with various training systems and supporting both parameters and hidden states, it enables researchers to conduct long-running experiments with safety and reproducibility.

To use checkpointing effectively, configure its behavior through the Hydra configuration system, making sure to set appropriate saving frequency and retention policies based on your experimental needs.

---

# Page: Data Collection

# Data Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mava/__init__.py](mava/__init__.py)
- [mava/configs/system/q_learning/rec_iql.yaml](mava/configs/system/q_learning/rec_iql.yaml)

</details>



This page documents the data collection system in Mava, focusing on how experience data is gathered, stored, and sampled during the training of multi-agent reinforcement learning algorithms. For information about how this data is used during training, see [Algorithms](#5).

## Purpose and Architecture

Mava's data collection system is responsible for:
1. Collecting agent experiences from environment interactions
2. Storing experiences efficiently in replay buffers
3. Sampling from these buffers to provide training data for learning algorithms

The data collection components function differently depending on which distribution architecture is being used (Anakin for JAX environments or Sebulba for non-JAX environments). See [Distribution Architectures](#3.2) for more details on these systems.

```mermaid
graph TD
    subgraph "Data Collection System"
        direction LR
        
        subgraph "Experience Collection"
            EnvInteraction["Environment Interaction"]
            DataStorage["Data Storage"]
        end
        
        subgraph "Replay Buffers"
            StandardBuffer["Standard Replay Buffer"]
            SequenceBuffer["Sequence Replay Buffer"]
            PrioritizedBuffer["Prioritized Replay Buffer"]
        end
        
        subgraph "Sampling"
            BatchSampling["Batch Sampling"]
            SequenceSampling["Sequence Sampling"]
            PrioritizedSampling["Prioritized Sampling"]
        end
    end
    
    EnvInteraction --> DataStorage
    DataStorage --> StandardBuffer & SequenceBuffer & PrioritizedBuffer
    StandardBuffer --> BatchSampling
    SequenceBuffer --> SequenceSampling
    PrioritizedBuffer --> PrioritizedSampling
    
    BatchSampling & SequenceSampling & PrioritizedSampling --> Training["Training Algorithms"]
```

Sources: [mava/configs/system/q_learning/rec_iql.yaml]()

## Replay Buffer Configuration

Replay buffers in Mava are highly configurable through the config system. Key parameters include:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `buffer_size` | Size of the replay buffer per device | 1000 |
| `min_buffer_size` | Minimum buffer filling before training starts | 32 |
| `sample_batch_size` | Size of training data batch from buffer | 32 |
| `sample_sequence_length` | Length of sequences for recurrent networks | 32 |
| `replay_ratio` | Target ratio of learning updates to new experiences | 4 |
| `error_tolerance` | Allowed deviation from target sampling ratio | 64 |

Here's an example configuration from the rec_iql.yaml file:

```yaml
buffer_size: 1000 # size of the replay buffer. Note: total size is this * num_devices
sample_batch_size: 32  # size of training data batch sampled from the buffer
sample_sequence_length: 32 # 20 transitions are sampled, giving 19 complete data points
```

Sources: [mava/configs/system/q_learning/rec_iql.yaml:18-20]()

## Buffer Types and Sampling Methods

Mava supports different types of replay buffers to accommodate various algorithm requirements:

```mermaid
graph TD
    subgraph "Buffer Types"
        Standard["Standard Replay Buffer"]
        Sequence["Sequence Replay Buffer"]
        Prioritized["Prioritized Replay Buffer"]
    end
    
    subgraph "Algorithm Requirements"
        FF["Feedforward Networks"]
        RNN["Recurrent Networks"]
        QL["Q-Learning Algorithms"]
        PG["Policy Gradient Algorithms"]
        AC["Actor-Critic Algorithms"]
    end
    
    Standard --> FF
    Standard --> QL & PG & AC
    Sequence --> RNN
    Prioritized --> QL
    
    subgraph "Buffer Configuration Parameters"
        BS["buffer_size: 1000"]
        SBS["sample_batch_size: 32"]
        SSL["sample_sequence_length: 32"]
        MBS["min_buffer_size: 32"]
    end
    
    BS --> Standard & Sequence & Prioritized
    SBS --> Standard & Sequence & Prioritized
    SSL --> Sequence
    MBS --> Standard & Sequence & Prioritized
```

Sources: [mava/configs/system/q_learning/rec_iql.yaml:11-20]()

### Standard Replay Buffer

The standard replay buffer stores individual transitions (state, action, reward, next state) and samples them randomly during training. This is typically used for feedforward network architectures in algorithms like IQL, IPPO, and ISAC.

### Sequence Replay Buffer

For recurrent neural networks, the sequence buffer samples consecutive transitions to maintain temporal dependencies. This is crucial for algorithms like Recurrent IQL, Recurrent IPPO, and QMIX that use RNNs to maintain state information across time steps.

The `sample_sequence_length` parameter (typically set to 32) determines how many consecutive transitions are sampled for each training batch.

Sources: [mava/configs/system/q_learning/rec_iql.yaml:20]()

### Prioritized Replay Buffer

Prioritized experience replay assigns importance weights to transitions based on their TD error, sampling high-error transitions more frequently. This can improve learning efficiency for Q-learning algorithms.

## Integration with Distribution Architectures

The data collection system integrates differently with Mava's two distribution architectures:

```mermaid
graph TD
    subgraph "Anakin Architecture"
        AnakinEnv["JAX Environment"]
        AnakinBuff["JAX-based Buffer"]
        AnakinSample["JIT-compiled Sampling"]
    end
    
    subgraph "Sebulba Architecture"
        SebulbaEnv["Non-JAX Environment"]
        SebulbaBuff["CPU-based Buffer"]
        SebulbaSample["Parallel Sampling"]
    end
    
    AnakinEnv --> AnakinBuff
    AnakinBuff --> AnakinSample
    AnakinSample --> AnakinTrain["End-to-End Training"]
    
    SebulbaEnv --> SebulbaBuff
    SebulbaBuff --> SebulbaSample
    SebulbaSample --> SebulbaTrain["Accelerator Training"]
    
    subgraph "Sebulba-specific Parameters"
        ReplayRatio["replay_ratio: 4"]
        ErrorTol["error_tolerance: 64"]
    end
    
    ReplayRatio & ErrorTol --> SebulbaSample
```

Sources: [mava/configs/system/q_learning/rec_iql.yaml:36-37]()

### Anakin Architecture

In the Anakin architecture (for JAX environments), the entire data collection pipeline is JIT-compiled for efficiency. The replay buffer is implemented in JAX, allowing for end-to-end optimization.

### Sebulba Architecture

For the Sebulba architecture (non-JAX environments), data collection runs on CPUs while learning occurs on accelerators. This architecture introduces additional parameters:

- `replay_ratio`: Controls how many times each experience should be sampled on average, typically set to 4
- `error_tolerance`: Determines how much deviation from the target sampling ratio is allowed, set to 64 to prevent deadlocks

Sources: [mava/configs/system/q_learning/rec_iql.yaml:36-37]()

## Data Flow During Training

The following diagram illustrates how data flows through the collection system during training:

```mermaid
sequenceDiagram
    participant Env as Environment
    participant Agent as Agent(s)
    participant Buffer as Replay Buffer
    participant Learner as Learning Algorithm
    
    Note over Env,Learner: Initialization Phase
    Agent->>Buffer: Initialize empty buffer
    
    loop Until min_buffer_size is reached
        Agent->>Env: Take random actions
        Env->>Agent: Return observations/rewards
        Agent->>Buffer: Store transitions
    end
    
    Note over Env,Learner: Training Phase
    loop For num_updates
        Agent->>Env: Take actions using current policy
        Env->>Agent: Return observations/rewards
        Agent->>Buffer: Store transitions
        
        loop For replay_ratio times per transition
            Buffer->>Learner: Sample batch/sequence
            Learner->>Learner: Update parameters
            Learner->>Agent: Update policy
        end
    end
```

Sources: [mava/configs/system/q_learning/rec_iql.yaml:11-37]()

## Performance Considerations

Several parameters impact the performance of the data collection system:

1. **Buffer Size**: Larger buffers (`buffer_size: 1000`) can store more diverse experiences but require more memory
2. **Batch Size**: Larger batch sizes (`sample_batch_size: 32`) can improve training stability but increase memory requirements
3. **Sequence Length**: For recurrent networks, longer sequences (`sample_sequence_length: 32`) capture longer temporal dependencies but require more computation
4. **Replay Ratio**: Higher ratios (`replay_ratio: 4`) mean more learning updates per collected experience, which can improve sample efficiency
5. **Update Period**: For target networks, the `update_period: 200` parameter controls how frequently the target network is updated

Sources: [mava/configs/system/q_learning/rec_iql.yaml:18-30]()

## Integration with Other Components

The data collection system interacts with multiple other Mava components:

1. **Environment Wrappers**: Standardize observation and action formats before storage in the buffer
2. **Neural Networks**: Define the state and action spaces that determine buffer entry formats
3. **Learning Algorithms**: Determine how experiences are used for parameter updates
4. **Checkpointing System**: Buffer states can be saved and loaded as part of system checkpoints

For more details on how these components interact, see the [Architecture](#3) page.

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/integration_tests.yaml](.github/workflows/integration_tests.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [commitlint.config.js](commitlint.config.js)
- [docs/DETAILED_INSTALL.md](docs/DETAILED_INSTALL.md)
- [mava/configs/system/sable/ff_sable.yaml](mava/configs/system/sable/ff_sable.yaml)
- [mava/configs/system/sable/rec_sable.yaml](mava/configs/system/sable/rec_sable.yaml)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page provides comprehensive information for developers who want to contribute to the Mava codebase. It covers development environment setup, code quality tools, continuous integration, and contribution guidelines.

## Development Environment Setup

Setting up a development environment for Mava involves installing the necessary dependencies and tools to build, test, and contribute to the codebase.

### Local Development Setup

Mava recommends using [uv](https://github.com/astral-sh/uv) for package management in local development environments. This setup creates a virtual environment with all the required dependencies.

```bash
# Clone the repository
git clone https://github.com/instadeepai/Mava.git
cd Mava

# Create a virtual environment and install all dependencies using uv
uv sync

# Activate the virtual environment
source .venv/bin/activate
```

Alternatively, you can use pip to install the dependencies:

```bash
# Install in development mode
pip install -e .

# Install developer dependencies
pip install -e ".[dev]"
```

Note that JAX installation depends on your hardware accelerator. You should explicitly install the correct JAX version according to the [official installation guide](https://github.com/google/jax#installation).

Sources: [README.md:42-64](), [docs/DETAILED_INSTALL.md:1-36]()

### Docker Development Environment

For a more isolated development environment, you can use Docker:

```bash
# Build the docker image
make build

# Run a specific system within the Docker container
make run example=mava/systems/ppo/anakin/ff_ippo.py

# Or get a bash shell in the container
make bash
```

Sources: [Dockerfile:1-24](), [Makefile:1-21](), [docs/DETAILED_INSTALL.md:38-59]()

## Development Workflow

Here's a diagram illustrating the high-level development workflow for contributing to Mava:

```mermaid
flowchart TD
    subgraph "Setup"
        Clone["Clone Repository"]
        Install["Install Dependencies"]
        PreCommit["Install Pre-commit Hooks"]
    end

    subgraph "Development"
        Branch["Create Feature Branch"]
        Code["Write Code"]
        Format["Auto-formatting with Ruff"]
        Lint["Linting with Ruff"]
        Type["Type Checking with MyPy"]
        Test["Run Tests"]
    end

    subgraph "Contribution"
        Commit["Create Conventional Commits"]
        PR["Create Pull Request"]
        Review["Address Review Feedback"]
        Merge["Merge to develop"]
    end

    Clone --> Install
    Install --> PreCommit
    PreCommit --> Branch
    Branch --> Code
    Code --> Format
    Format --> Lint
    Lint --> Type
    Type --> Test
    Test --> Commit
    Commit --> PR
    PR --> Review
    Review --> Merge
```

Sources: [.pre-commit-config.yaml:1-62](), [README.md:152-153]()

### Code Style and Quality

Mava enforces code quality and consistency through several tools that run automatically as part of the pre-commit hooks:

#### Linting and Formatting with Ruff

Ruff is used for both linting and formatting Python code:

```bash
# To manually run ruff to check for issues
ruff check mava/

# To manually run ruff to format code
ruff format mava/
```

The Ruff configuration in the project specifies:
- Maximum line length of 100 characters
- Various linting rules (A, B, E, F, I, N, W, RUF, ANN)
- Some exceptions to these rules, like allowing lambdas to be assigned to variables

Sources: [.pre-commit-config.yaml:6-16](), [pyproject.toml:85-99]()

#### Static Type Checking with MyPy

MyPy is used for static type checking:

```bash
# To manually run type checking
python -m mypy mava/
```

The MyPy configuration specifies:
- Python 3.10 compatibility
- Disallowing untyped definitions
- Enabling strict equality checks
- Ignoring missing imports

Sources: [.pre-commit-config.yaml:35-42](), [pyproject.toml:77-84]()

#### Commit Message Linting

Commit messages are linted to follow the [Conventional Commits](https://www.conventionalcommits.org/) format using commitlint:

```
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

Common types include `feat`, `fix`, `docs`, `style`, `refactor`, `test`, and `chore`.

Sources: [.pre-commit-config.yaml:44-50](), [commitlint.config.js:1-4]()

#### License Headers

A license header is automatically inserted at the top of each Python file:

Sources: [.pre-commit-config.yaml:52-61]()

## Development Tools and Technologies

The following diagram illustrates the key development tools and technologies used in the Mava codebase:

```mermaid
graph TD
    subgraph "Core Technologies"
        JAX["JAX"]
        Flax["Flax"]
        Python["Python 3.10-3.12"]
    end

    subgraph "Development Tools"
        UV["uv - Package Manager"]
        PreCommit["Pre-commit"]
        Docker["Docker"]
        Make["Make"]
        Git["Git & GitHub"]
    end

    subgraph "Code Quality"
        Ruff["Ruff - Linter & Formatter"]
        MyPy["MyPy - Type Checker"]
        CommitLint["Commitlint"]
    end

    subgraph "CI/CD"
        GHActions["GitHub Actions"]
        CI["CI Workflow"]
        IntegrationTests["Integration Tests"]
    end

    JAX --> Flax
    Flax --> Mava
    Python --> Mava
    
    UV --> PreCommit
    PreCommit --> Ruff
    PreCommit --> MyPy
    PreCommit --> CommitLint
    
    Git --> GHActions
    GHActions --> CI
    GHActions --> IntegrationTests
    
    Docker --> Make
```

Sources: [pyproject.toml:1-99](), [.pre-commit-config.yaml:1-62](), [.github/workflows/ci.yaml:1-38]()

## Continuous Integration System

Mava uses GitHub Actions for continuous integration to automatically test and validate changes.

### CI Workflow

The main CI workflow runs on pull requests and performs the following steps:

1. Sets up Python environments (3.11 and 3.12)
2. Installs uv package manager
3. Installs project dependencies
4. Runs pre-commit hooks to check:
   - Code formatting with Ruff
   - Linting with Ruff
   - Type checking with MyPy
   - Commit message format
   - License headers

```mermaid
flowchart TD
    PR["Pull Request Created/Updated"]
    Setup["Setup Python Environment"]
    InstallUV["Install uv"]
    InstallDeps["Install Dependencies"]
    Linters["Run Linters"]
    Result["CI Result: Success/Failure"]
    
    PR --> Setup
    Setup --> InstallUV
    InstallUV --> InstallDeps
    InstallDeps --> Linters
    Linters --> Result
```

Sources: [.github/workflows/ci.yaml:1-38]()

### Integration Tests Workflow

A separate workflow runs integration tests on the `develop` branch:

1. Sets up Python environments (3.11 and 3.12)
2. Installs dependencies
3. Runs integration tests

This ensures that all changes integrated into the main development branch maintain compatibility with the rest of the codebase.

Sources: [.github/workflows/integration_tests.yaml:1-41]()

## Contributing Guidelines

To contribute to Mava, follow these steps:

1. **Fork the repository**: Create your own fork of the Mava repository on GitHub.

2. **Create a feature branch**: Create a branch for your feature or bugfix.

3. **Make your changes**: Implement your feature or bugfix while following the code style guidelines.

4. **Run pre-commit hooks**: Ensure all pre-commit hooks pass before committing your changes.
   ```bash
   pre-commit run --all-files
   ```

5. **Write conventional commits**: Follow the conventional commits format for your commit messages.

6. **Create a pull request**: Submit a pull request to the main repository's `develop` branch.

7. **Address feedback**: Respond to any feedback from code reviewers and make necessary changes.

The detailed contributing guidelines can be found in the CONTRIBUTING.md file in the docs directory.

Sources: [README.md:152-153]()

## Project Structure for Development

The following diagram illustrates the key directories and files relevant for developers:

```mermaid
graph TD
    Root["Mava Repository Root"]
    Mava["mava/ - Main Source Code"]
    Configs["mava/configs/ - Configuration Files"]
    Systems["mava/systems/ - Algorithm Implementations"]
    Utils["mava/utils/ - Utility Functions"]
    Wrappers["mava/wrappers/ - Environment Wrappers"]
    Tests["test/ - Test Cases"]
    Docs["docs/ - Documentation"]
    CI[".github/workflows/ - CI Configuration"]
    DevTools[".pre-commit-config.yaml, pyproject.toml\n- Development Tools Configuration"]
    
    Root --> Mava
    Root --> Tests
    Root --> Docs
    Root --> CI
    Root --> DevTools
    
    Mava --> Configs
    Mava --> Systems
    Mava --> Utils
    Mava --> Wrappers
```

Sources: [README.md:86-104]()

## Supported Python Versions

Mava officially supports Python 3.11 and 3.12, though it may work with Python 3.10 as well. The CI system tests against Python 3.11 and 3.12 to ensure compatibility.

Sources: [.github/workflows/ci.yaml:12-13](), [pyproject.toml:15-30]()

## Docker Configuration

The Dockerfile configures a containerized environment for Mava development and execution:

1. Uses Python 3.12 slim as the base image
2. Installs necessary system dependencies
3. Adds the uv package manager for Python dependency management
4. Installs Mava and its dependencies
5. Conditionally installs the CUDA version of JAX if requested

```mermaid
flowchart TD
    BaseImage["Python 3.12 Slim Base Image"]
    InstallSysDeps["Install System Dependencies\n(git, build-essential, etc.)"]
    AddUV["Add uv Package Manager"]
    CopyMava["Copy Mava Code"]
    InstallDeps["Install Dependencies"]
    ConditionalCUDA["Conditionally Install JAX[CUDA]"]
    FinalImage["Final Mava Docker Image"]
    
    BaseImage --> InstallSysDeps
    InstallSysDeps --> AddUV
    AddUV --> CopyMava
    CopyMava --> InstallDeps
    InstallDeps --> ConditionalCUDA
    ConditionalCUDA --> FinalImage
```

Sources: [Dockerfile:1-24]()

## Makefile Commands

The Makefile provides convenient commands for working with the Docker container:

- `make build`: Builds the Docker image, with CUDA support if available
- `make run example=path/to/example.py`: Runs a specific example in the Docker container
- `make bash`: Opens a bash shell in the Docker container

Sources: [Makefile:1-21]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/integration_tests.yaml](.github/workflows/integration_tests.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [commitlint.config.js](commitlint.config.js)
- [docs/DETAILED_INSTALL.md](docs/DETAILED_INSTALL.md)
- [mava/configs/system/sable/ff_sable.yaml](mava/configs/system/sable/ff_sable.yaml)
- [mava/configs/system/sable/rec_sable.yaml](mava/configs/system/sable/rec_sable.yaml)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page provides instructions for setting up a development environment for the Mava codebase. For information about CI/CD workflow, refer to [Continuous Integration](#8.2). For contribution guidelines, see [Contributing Guidelines](#8.3).

## Overview

The Mava development setup process includes installing dependencies, setting up appropriate Python environments, configuring pre-commit hooks, and verifying your installation. The project supports multiple installation methods including uv (recommended), pip, and Docker.

```mermaid
flowchart TD
    Start["Start"] --> Clone["Clone Repository"]
    Clone --> Method{"Choose Setup Method"}
    Method --> UV["uv (Recommended)"]
    Method --> Pip["pip"]
    Method --> Docker["Docker"]
    
    UV --> InstallUV["Install uv"]
    InstallUV --> SyncUV["Run uv sync"]
    SyncUV --> InstallJAX["Install JAX for\nyour hardware"]
    
    Pip --> VirtualEnv["Create Virtual Environment"]
    VirtualEnv --> InstallPip["pip install -e ."]
    InstallPip --> InstallJAX
    
    Docker --> BuildDocker["Build Docker Image\nwith make build"]
    BuildDocker --> RunDocker["Run with make run\nor make bash"]
    
    InstallJAX --> PreCommit["Setup Pre-commit Hooks"]
    RunDocker --> Verify["Verify Installation"]
    PreCommit --> Verify
    
    Verify --> End["Ready for Development"]
```

Sources: [README.md:42-63](), [docs/DETAILED_INSTALL.md:1-58]()

## System Requirements

### Python Version
Mava is tested with Python 3.11 and 3.12, though Python 3.10 might also work in some environments.

### Hardware Accelerator Support
Mava is built on JAX, which supports various hardware accelerators:

| Hardware | Support Level | Notes |
|----------|--------------|-------|
| NVIDIA GPU | Full support | CUDA 12 recommended |
| AMD GPU | Experimental | ROCm backend |
| TPU | Full support | Particularly optimal for the Anakin architecture |
| CPU only | Supported | Slower performance but works for testing |

Sources: [README.md:61-62](), [pyproject.toml:16-30]()

## Development Environment Setup

### Method 1: Using uv (Recommended)

[uv](https://github.com/astral-sh/uv) is the recommended package manager for Mava development due to its speed and reliability.

1. Install uv:
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

2. Clone the repository:
```bash
git clone https://github.com/instadeepai/Mava.git
cd Mava
```

3. Create environment and install dependencies:
```bash
uv sync -p=3.12
```

4. Install JAX for your specific accelerator:
```bash
uv pip install "jax[cuda12]==0.4.30"  # For NVIDIA GPUs
```

Sources: [docs/DETAILED_INSTALL.md:2-26](), [README.md:43-49]()

### Method 2: Using pip

1. Clone the repository:
```bash
git clone https://github.com/instadeepai/Mava.git
cd Mava
```

2. Create and activate a virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -e .
```

4. Install JAX for your specific accelerator:
```bash
pip install "jax[cuda12]==0.4.30"  # For NVIDIA GPUs
```

Sources: [README.md:56-59]()

### Method 3: Using Docker

Docker provides an isolated environment with all dependencies pre-configured.

1. Clone the repository:
```bash
git clone https://github.com/instadeepai/Mava.git
cd Mava
```

2. Build the Docker image:
```bash
make build
```

3. Run the environment:
```bash
make bash  # For interactive shell
# or
make run example=mava/systems/ppo/anakin/ff_ippo.py  # To run a system
```

The Docker setup automatically detects NVIDIA GPUs if available and configures the environment appropriately.

Sources: [docs/DETAILED_INSTALL.md:38-58](), [Dockerfile:1-24](), [Makefile:1-22]()

## Development Environment Components

```mermaid
graph TD
    subgraph "Development Tools"
        UV["uv Package Manager"]
        Pip["pip Package Manager"]
        Docker["Docker Container"]
        PreCommit["Pre-commit Framework"]
        Git["Git Version Control"]
    end
    
    subgraph "Code Quality Tools"
        Ruff["Ruff\nLinter & Formatter"]
        Mypy["MyPy\nType Checker"]
        EOL["End-of-file Fixer"]
        CommitLint["Commitlint\nCommit Message Linter"]
        License["License Header Inserter"]
    end
    
    subgraph "Testing Framework"
        PyTest["pytest\nTesting Framework"]
        CI["GitHub Actions CI"]
    end
    
    UV --> MavaCode["Mava Codebase"]
    Pip --> MavaCode
    Docker --> MavaCode
    Git --> MavaCode
    
    PreCommit --> Ruff
    PreCommit --> Mypy
    PreCommit --> EOL
    PreCommit --> CommitLint
    PreCommit --> License
    
    Ruff --> MavaCode
    Mypy --> MavaCode
    EOL --> MavaCode
    CommitLint --> MavaCode
    License --> MavaCode
    
    PyTest --> MavaCode
    CI --> PyTest
```

Sources: [.pre-commit-config.yaml:1-61](), [.github/workflows/ci.yaml:1-37]()

## Setting Up Pre-commit Hooks

Pre-commit hooks ensure code quality standards before committing changes.

1. Install pre-commit (inside your activated environment):
```bash
uv pip install pre-commit  # If using uv
# or
pip install pre-commit     # If using pip
```

2. Install the git hooks:
```bash
pre-commit install
```

This configures the following hooks:

| Hook | Purpose |
|------|---------|
| Ruff | Code linting and formatting |
| MyPy | Static type checking |
| End-of-file fixer | Ensures files end with a newline |
| Debug imports checker | Prevents debug imports from being committed |
| Requirements.txt fixer | Sorts and cleans requirements files |
| Mixed line ending fixer | Normalizes line endings |
| YAML checker | Validates YAML files |
| Whitespace fixer | Removes trailing whitespace |
| Commitlint | Validates commit message format |
| License header inserter | Adds license header to Python files |

Sources: [.pre-commit-config.yaml:1-61](), [.github/workflows/ci.yaml:32-37]()

## CI Workflow

The CI workflow runs on GitHub Actions for every pull request and ensures the codebase maintains quality standards.

```mermaid
flowchart LR
    PR["Pull Request"] --> Checkout["Checkout Repository"]
    Checkout --> SetupUV["Setup uv\nInstall Python"]
    SetupUV --> InstallDeps["Install Dependencies\nwith uv pip install"]
    InstallDeps --> RunLinters["Run Pre-commit Hooks\n(linters & formatters)"]
    RunLinters --> Tests["Run Tests\n(integration tests)"]
    Tests --> Status{{"Tests Pass?"}}
    Status -->|Yes| Merge["Ready to Merge"]
    Status -->|No| Fix["Fix Issues"]
    Fix --> PR
```

Sources: [.github/workflows/ci.yaml:1-37](), [.github/workflows/integration_tests.yaml:1-41]()

## Verifying Your Installation

After setting up your development environment, verify it's working correctly:

1. Run a simple system to confirm JAX and Mava are working:
```bash
python mava/systems/ppo/anakin/ff_ippo.py
```

2. Run pre-commit manually to ensure hooks are working:
```bash
pre-commit run --all-files
```

Sources: [README.md:64-76](), [.pre-commit-config.yaml:1-61]()

## Common Issues and Troubleshooting

### JAX Installation Issues

JAX installation varies depending on hardware. If you encounter issues:

1. Check the [official JAX installation guide](https://github.com/google/jax#installation) for your specific hardware
2. Verify the JAX version matches Mava's requirements in pyproject.toml

### Docker GPU Access Issues

If your GPU is not detected in Docker:
1. Ensure NVIDIA drivers are properly installed
2. Install nvidia-docker2
3. Verify your Docker version is compatible with GPU support

### Package Conflicts

In case of package conflicts or dependency issues:
1. Use a clean virtual environment
2. Check for conflicting packages with `pip list`
3. Consider using Docker for an isolated environment

Sources: [README.md:61-62](), [docs/DETAILED_INSTALL.md:22-24](), [Makefile:1-11]()

## Development Workflow

```mermaid
flowchart TD
    Start["Start Development"] --> Feature["Create Feature Branch"]
    Feature --> Code["Write Code"]
    Code --> Hooks["Pre-commit Hooks Run\n(on git commit)"]
    Hooks --> QualityCheck{"Passes?"}
    QualityCheck -->|No| FixIssues["Fix Issues"]
    FixIssues --> Code
    QualityCheck -->|Yes| LocalTest["Run Local Tests"]
    LocalTest --> TestsPass{"Tests Pass?"}
    TestsPass -->|No| FixTests["Fix Tests"]
    FixTests --> Code
    TestsPass -->|Yes| PR["Create Pull Request"]
    PR --> CI["CI Runs on GitHub"]
    CI --> CIPass{"CI Passes?"}
    CIPass -->|No| FixCI["Fix CI Issues"]
    FixCI --> Code
    CIPass -->|Yes| Review["Code Review"]
    Review --> Merge["Merge to develop"]
```

Sources: [.github/workflows/ci.yaml:1-37](), [README.md:151-153]()

## Using Development Environment

After setting up your environment, here are some common development tasks:

### Running Different Algorithms

```bash
# Run IPPO on default environment
python mava/systems/ppo/anakin/ff_ippo.py

# Run IPPO on LBF environment
python mava/systems/ppo/anakin/ff_ippo.py env=lbf

# Run IPPO on Robot Warehouse with tiny-4ag scenario
python mava/systems/ppo/anakin/ff_ippo.py env=rware env/scenario=tiny-4ag
```

### Logging Configuration

Mava uses Hydra for configuration management. Logging configurations can be found in the `mava/configs` directory.

### Testing Code Changes

1. Make your changes
2. Run pre-commit hooks: `pre-commit run`
3. Test by running a relevant system
4. Run integration tests if appropriate: `pytest test/integration_test.py`

Sources: [README.md:64-83](), [.github/workflows/integration_tests.yaml:39-40]()

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)

</details>



This document outlines the Continuous Integration (CI) system used in the Mava repository. It covers the structure, configuration, and operation of the automated testing and validation processes that maintain code quality. For information about setting up a development environment, see [Development Setup](#8.1), and for contributing guidelines, see [Contributing Guidelines](#8.3).

## Overview

The Mava CI system is built on GitHub Actions and automatically validates all pull requests before they can be merged. The system ensures code quality by running linters and style checkers across multiple Python versions.

```mermaid
graph TD
    subgraph "CI Process Flow"
        PR["Pull Request Created/Updated"] --> Trigger["GitHub Actions Triggered"]
        Trigger --> Setup["Setup Environment"]
        Setup --> Install["Install Dependencies"]
        Install --> Lint["Run Linters/Style Checks"]
        Lint --> Result{"All Checks Pass?"}
        Result -->|Yes| Success["PR Ready for Review"]
        Result -->|No| Failure["PR Needs Fixes"]
    end
```

Sources: [.github/workflows/ci.yaml:1-5]()

## CI Workflow Structure

The CI workflow consists of a single job called `linters` that runs on multiple Python versions to ensure compatibility across different environments.

```mermaid
graph TD
    subgraph "CI Workflow Components"
        Workflow["ci.yaml Workflow"] --> Job["linters Job"]
        Job --> Matrix["Matrix Strategy\n- Python 3.11\n- Python 3.12"]
        
        Matrix --> Checkout["actions/checkout@v4"]
        Checkout --> SetupUV["astral-sh/setup-uv@v5"]
        SetupUV --> SetupPython["actions/setup-python@v5"]
        SetupPython --> InstallDeps["uv pip install . --group dev"]
        InstallDeps --> RunLinters["pre-commit run --all-files"]
    end
```

Sources: [.github/workflows/ci.yaml:5-37]()

## CI Configuration Details

The CI configuration is defined in the `.github/workflows/ci.yaml` file, which specifies:

1. Trigger conditions (pull requests)
2. Environment configuration (Ubuntu latest)
3. Matrix of Python versions to test against (3.11 and 3.12)
4. Installation steps and dependency management
5. Linting commands to execute

### Workflow Trigger

The CI workflow is triggered automatically on all pull requests, ensuring that every code change is validated before it can be merged.

Sources: [.github/workflows/ci.yaml:3-3]()

### Environment Configuration

The CI jobs run on Ubuntu latest with a timeout of 10 minutes per job. The workflow uses a matrix strategy to test against multiple Python versions concurrently.

| Parameter | Value |
|-----------|-------|
| Operating System | ubuntu-latest |
| Timeout | 10 minutes |
| Python Versions | 3.11, 3.12 |

Sources: [.github/workflows/ci.yaml:7-13]()

### Package Management

The CI workflow uses `uv` for efficient Python package management:

1. Installs `uv` version 0.6.12
2. Enables caching for faster dependency resolution
3. Uses system Python for installation
4. Installs the development dependencies group

```mermaid
graph TD
    subgraph "Dependency Management"
        Step1["Install uv Tool"] --> Step2["Setup Python Environment"]
        Step2 --> Step3["uv pip install . --group dev"]
        Step3 --> Step4["Dependencies Available for Tests"]
    end
```

Sources: [.github/workflows/ci.yaml:19-34]()

### Linting Process

The workflow runs all configured linters using `pre-commit`, which checks for coding standards and style guidelines.

```mermaid
flowchart LR
    subgraph "pre-commit Linting Process"
        PreCommit["pre-commit run --all-files"] --> Linters
        subgraph "Linters"
            L1["Code Formatters"]
            L2["Style Checkers"]
            L3["Type Checkers"]
            L4["Security Scanners"]
        end
    end
```

Sources: [.github/workflows/ci.yaml:36-37]()

## CI Integration with Codebase

The CI system is designed to validate all critical components of the Mava codebase, checking for style consistency, type safety, and adherence to best practices.

```mermaid
graph TD
    subgraph "CI System Relationship to Codebase"
        CI["GitHub Actions CI"] --> Check["Run Checks On"]
        
        subgraph "Mava Components"
            Core["Core Infrastructure"]
            Algorithms["MARL Algorithms"]
            Environments["Environment Handling"]
            Networks["Neural Networks"]
            Utils["Utilities"]
        end
        
        Check --> Core & Algorithms & Environments & Networks & Utils
    end
```

Sources: [.github/workflows/ci.yaml:1-37]()

## Troubleshooting CI Failures

When the CI workflow fails, it typically indicates issues with:

1. Code style violations detected by linters
2. Incompatibility with one of the tested Python versions
3. Dependency installation problems

To resolve CI failures:

1. Review the detailed error logs in the GitHub Actions tab
2. Run the same linting tools locally to identify and fix issues
3. Test against all supported Python versions locally before pushing changes

Sources: [.github/workflows/ci.yaml:36-37]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/integration_tests.yaml](.github/workflows/integration_tests.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [commitlint.config.js](commitlint.config.js)
- [docs/DETAILED_INSTALL.md](docs/DETAILED_INSTALL.md)
- [mava/configs/system/sable/ff_sable.yaml](mava/configs/system/sable/ff_sable.yaml)
- [mava/configs/system/sable/rec_sable.yaml](mava/configs/system/sable/rec_sable.yaml)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page provides guidelines and instructions for contributing to the Mava repository. It covers the development environment setup, code style standards, testing procedures, and the pull request process. For information about setting up a development environment without contributing, see [Development Setup](#8.1).

## Development Environment Setup

To contribute to Mava, you'll need to set up a local development environment. Mava supports both direct installation and Docker-based development.

### Direct Installation

```mermaid
flowchart TD
    subgraph "Development Environment Setup"
        A["Clone Repository<br>git clone https://github.com/instadeepai/Mava.git"] --> B["Install uv<br>curl -LsSf https://astral.sh/uv/install.sh | sh"]
        B --> C["Install Dependencies<br>uv sync -p=3.12"]
        C --> D["Install JAX for your hardware<br>uv pip install jax[cuda12]==0.4.30"]
        D --> E["Install Development Dependencies<br>uv pip install . --group dev"]
        E --> F["Activate Pre-commit Hooks<br>pre-commit install"]
    end
```

1. **Clone the repository**:
   ```bash
   git clone https://github.com/instadeepai/Mava.git
   cd Mava
   ```

2. **Install dependencies using uv**:
   ```bash
   uv sync -p=3.12  # Creates a virtual environment with Python 3.12
   source .venv/bin/activate
   ```

3. **Install JAX for your hardware**:
   Mava uses JAX, which requires hardware-specific installation. For NVIDIA GPUs:
   ```bash
   uv pip install "jax[cuda12]==0.4.30"
   ```
   For other hardware accelerators, refer to the [JAX installation guide](https://github.com/google/jax#installation).

4. **Install development dependencies**:
   ```bash
   uv pip install . --group dev
   ```

5. **Install pre-commit hooks**:
   ```bash
   pre-commit install
   ```

Sources: [README.md:42-62](), [docs/DETAILED_INSTALL.md:1-42]()

### Docker-based Setup

For a containerized development environment:

1. **Build the Docker image**:
   ```bash
   make build
   ```

2. **Run bash in the container**:
   ```bash
   make bash
   ```

The Makefile automatically detects CUDA availability and configures the container appropriately.

Sources: [Dockerfile:1-23](), [Makefile:1-22]()

## Code Style and Standards

Mava follows strict code quality and style guidelines enforced through automated tools.

### Code Style Tools

```mermaid
flowchart LR
    subgraph "Pre-commit Hooks"
        direction TB
        Ruff["Ruff<br>Linting & Formatting"] --> |enforces| Style["Python Style<br>line-length=100"]
        MyPy["MyPy<br>Static Type Checking"] --> |enforces| Types["Type Annotations<br>disallow_untyped_defs=true"]
        CommitLint["CommitLint<br>Conventional Commits"] --> |enforces| GitCommits["Git Commit Format<br>feat/fix/docs/etc."]
        License["License Header<br>Inserter"] --> |adds to| PyFiles["All Python Files"]
    end
```

1. **Ruff**: Used for linting and formatting Python code
   - Line length: 100 characters
   - Selected rules: A, B, E, F, I, N, W, RUF, ANN

2. **MyPy**: Static type checking with strict rules
   - Disallows untyped definitions
   - Enforces strict equality

3. **Conventional Commits**: All commit messages must follow the conventional commits format
   - Format: `<type>(<scope>): <description>`
   - Types: feat, fix, docs, style, refactor, test, chore

4. **Other Standards**:
   - No debug statements or breakpoints
   - Consistent line endings
   - No trailing whitespace
   - Valid YAML files
   - License headers in all Python files

Sources: [.pre-commit-config.yaml:1-62](), [pyproject.toml:77-99](), [commitlint.config.js:1-3]()

## Testing and CI/CD Pipeline

Mava uses GitHub Actions for continuous integration and testing.

```mermaid
flowchart TD
    PR["Pull Request<br>Created/Updated"] --> CI["CI Pipeline<br>ci.yaml"]
    Push["Push to develop<br>branch"] --> IntegrationTests["Integration Tests<br>integration_tests.yaml"]
    
    subgraph "CI Job (Python 3.11, 3.12)"
        CI --> Checkout["Checkout Code"]
        Checkout --> InstallDeps["Install Dependencies"]
        InstallDeps --> RunLinters["Run Pre-commit Hooks<br>all files"]
    end
    
    subgraph "Integration Tests Job (Python 3.11, 3.12)"
        IntegrationTests --> CheckoutIT["Checkout Code"]
        CheckoutIT --> InstallDepsIT["Install Dependencies"]
        InstallDepsIT --> RunTests["Run Integration Tests<br>pytest test/integration_test.py"]
    end
```

### CI Pipeline

- **Trigger**: Runs on every pull request
- **Python Versions**: Tests on Python 3.11 and 3.12
- **Steps**:
  1. Checkout code
  2. Install dependencies
  3. Run all pre-commit hooks
  4. Verify code quality

### Integration Tests

- **Trigger**: Runs on pushes to the `develop` branch
- **Python Versions**: Tests on Python 3.11 and 3.12
- **Steps**:
  1. Checkout code
  2. Install dependencies
  3. Run integration tests

Sources: [.github/workflows/ci.yaml:1-37](), [.github/workflows/integration_tests.yaml:1-41]()

## Pull Request Process

To contribute to Mava, follow these steps:

1. **Fork and Clone**: Fork the Mava repository and clone it locally.

2. **Create a Branch**: Create a branch for your feature or fix.
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make Changes**: Implement your changes following the code style guidelines.

4. **Test Locally**: Ensure your changes pass all tests locally.
   ```bash
   pre-commit run --all-files
   pytest test/integration_test.py
   ```

5. **Commit Changes**: Use conventional commit messages.
   ```bash
   git commit -m "feat: add new feature X"
   ```

6. **Push Changes**: Push your branch to your fork.
   ```bash
   git push origin feature/your-feature-name
   ```

7. **Create Pull Request**: Submit a pull request to the main repository.

8. **Review Process**: Respond to feedback and make necessary changes.

9. **Merge**: Once approved, your PR will be merged.

Sources: [README.md:152-153](), [.github/workflows/ci.yaml:1-37]()

## Code Organization

Understanding Mava's code structure is essential for effective contributions.

```mermaid
flowchart TD
    subgraph "Mava Repository Structure"
        Mava["Mava Repository"] --> Systems["mava/systems/<br>Algorithm Implementations"]
        Mava --> Types["mava/types.py<br>Core Type Definitions"]
        Mava --> Wrappers["mava/wrappers/<br>Environment Adapters"]
        Mava --> Utils["mava/utils/<br>Utility Functions"]
        Mava --> Configs["mava/configs/<br>Hydra Configurations"]
        
        Systems --> PPO["ppo/<br>Policy Gradient"]
        Systems --> QL["q_learning/<br>Q-Learning Algorithms"]
        Systems --> SAC["sac/<br>Actor-Critic"]
        Systems --> MAT["mat/<br>Transformer-Based"]
        Systems --> SABLE["sable/<br>Memory-Based"]
        
        subgraph "Distribution Architectures"
            direction LR
            PPO --> Anakin["anakin/<br>JAX Environments"]
            PPO --> Sebulba["sebulba/<br>Non-JAX Environments"]
        end
    end
```

### Key Directories

1. **Systems (`mava/systems/`)**: Contains implementations of MARL algorithms
   - Organized by algorithm family (ppo, q_learning, sac, mat, sable)
   - Each algorithm has Anakin (JAX) and/or Sebulba (non-JAX) variants

2. **Wrappers (`mava/wrappers/`)**: Environment wrappers that adapt various environments to a common interface
   - Supports Jumanji, JaxMarl, Gym, Matrax, Gigastep, etc.

3. **Configs (`mava/configs/`)**: Hydra configuration files for systems
   - Default configurations for all algorithms
   - Environment-specific configurations

4. **Utils (`mava/utils/`)**: Utility functions and classes
   - Logging utilities
   - Environment creation helpers
   - Checkpointing

### Adding New Features

- **New Algorithm**: Add to appropriate directory in `mava/systems/`
- **New Environment Support**: Add wrapper to `mava/wrappers/`
- **Configuration Changes**: Modify files in `mava/configs/`

Sources: [README.md:84-103](), [mava/configs/system/sable/ff_sable.yaml:1-24](), [mava/configs/system/sable/rec_sable.yaml:1-24]()

## Documentation Guidelines

Good documentation is crucial for a research codebase like Mava.

### Code Documentation

- **Docstrings**: Include docstrings for all public functions, classes, and methods
- **Type Annotations**: Use Python type annotations for all function parameters and return values
- **Example Usage**: Provide example usage in docstrings where appropriate

### Commit Messages

Follow the conventional commits format:

```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation only changes
- `style`: Changes that do not affect code meaning
- `refactor`: Code change that neither fixes a bug nor adds a feature
- `test`: Adding missing tests
- `chore`: Changes to the build process or auxiliary tools

Sources: [.pre-commit-config.yaml:42-50](), [commitlint.config.js:1-3]()

## License and Attribution

When contributing to Mava, be aware of licensing considerations:

- All contributions are submitted under the Apache 2.0 License
- All Python files must include the proper license header (added automatically by pre-commit)
- Cite Mava appropriately when using it in your research

Sources: [README.md:186-199](), [.pre-commit-config.yaml:52-61]()