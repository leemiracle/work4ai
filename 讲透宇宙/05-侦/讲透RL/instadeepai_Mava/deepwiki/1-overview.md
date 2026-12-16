<!-- source: DeepWiki mcp.deepwiki.com · repo instadeepai/Mava · page 1 Overview · fetched 2026-11-13 -->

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

