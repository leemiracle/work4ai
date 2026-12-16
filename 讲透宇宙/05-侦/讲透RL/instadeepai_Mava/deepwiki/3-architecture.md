<!-- source: DeepWiki mcp.deepwiki.com · repo instadeepai/Mava · page 3 Architecture · fetched 2026-11-13 -->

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

