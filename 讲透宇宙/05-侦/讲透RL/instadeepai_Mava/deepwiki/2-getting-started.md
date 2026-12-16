<!-- source: DeepWiki mcp.deepwiki.com · repo instadeepai/Mava · page 2 Getting Started · fetched 2026-11-13 -->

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

