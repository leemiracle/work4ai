<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-MARL/DexterousHands · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/image_folder/quick_demo.gif](assets/image_folder/quick_demo.gif)
- [bidexhands/train_rlgames.py](bidexhands/train_rlgames.py)
- [docs/todo.md](docs/todo.md)

</details>



This document provides a comprehensive overview of the Bi-DexHands framework, a bimanual dexterous manipulation platform built on Isaac Gym for reinforcement learning research. The framework enables high-performance training of RL agents across diverse bimanual manipulation tasks with support for multiple algorithm paradigms including single-agent, multi-agent, multi-task, and meta-learning approaches.

For specific training procedures and algorithm configurations, see [Training System](#3). For detailed task environment specifications, see [Task Environments](#4). For algorithm implementations and usage, see [RL Algorithms](#5).

## Framework Architecture

The Bi-DexHands framework follows a layered architecture design that separates concerns across user interfaces, training orchestration, algorithm implementations, environment simulation, and observation processing.

### System Component Overview

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["Command Line Interface<br/>train.py / train_rlgames.py"]
        PyAPI["Python API<br/>bidexhands.make()"]
    end
    
    subgraph "Training Orchestration"
        TrainPy["train.py<br/>Main Training Entry Point"]
        TrainRLG["train_rlgames.py<br/>RL-Games Integration"]
        ConfigSystem["Config System<br/>YAML + Python configs"]
    end
    
    subgraph "Algorithm Layer"
        SARL["Single-Agent RL<br/>process_sarl()"]
        MARL["Multi-Agent RL<br/>process_marl()"]
        MTRL["Multi-Task RL<br/>process_mtrl()"]
        MetaRL["Meta RL<br/>process_metarl()"]
        OfflineRL["Offline RL<br/>process_offrl()"]
        RLGames["rl_games Integration<br/>Runner class"]
    end
    
    subgraph "Environment Layer"
        TaskRegistry["Task Registry<br/>parse_task()"]
        EnvFactory["Environment Factory<br/>MultiVecTaskPython"]
        BaseTask["BaseTask<br/>Abstract Base Class"]
    end
    
    subgraph "Simulation Foundation"
        IsaacGym["Isaac Gym<br/>Physics Simulation"]
        GPU["GPU Acceleration<br/>CUDA Tensors"]
    end
    
    CLI --> TrainPy
    CLI --> TrainRLG
    PyAPI --> EnvFactory
    
    TrainPy --> ConfigSystem
    TrainRLG --> ConfigSystem
    ConfigSystem --> SARL
    ConfigSystem --> MARL
    ConfigSystem --> MTRL
    ConfigSystem --> MetaRL
    ConfigSystem --> OfflineRL
    ConfigSystem --> RLGames
    
    SARL --> TaskRegistry
    MARL --> TaskRegistry
    MTRL --> TaskRegistry
    MetaRL --> TaskRegistry
    OfflineRL --> TaskRegistry
    RLGames --> TaskRegistry
    
    TaskRegistry --> EnvFactory
    EnvFactory --> BaseTask
    BaseTask --> IsaacGym
    IsaacGym --> GPU
```

Sources: [README.md:1-540](), [bidexhands/train_rlgames.py:1-73]()

### Environment and Task Hierarchy

```mermaid
graph TB
    subgraph "Base Environment Architecture"
        BaseTask["BaseTask<br/>Abstract Environment Class"]
        MultiVec["MultiVecTaskPython<br/>Multi-Agent Wrapper"]
        VecTask["VecTask<br/>Vectorized Environment"]
    end
    
    subgraph "Task Categories"
        ObjectManip["Object Manipulation<br/>ShadowHandOver, ShadowHandBottleCap"]
        SpatialCoord["Spatial Coordination<br/>ShadowHandCatchUnderarm, ShadowHandLiftUnderarm"]
        EnvInteraction["Environmental Interaction<br/>ShadowHandDoorOpenInward, ShadowHandDoorOpenOutward"]
        PrecisionTasks["Precision Tasks<br/>ShadowHandGraspAndPlace, ShadowHandSwingCup"]
    end
    
    subgraph "Observation Modes"
        FullState["Full State Observations<br/>398+ dimensions"]
        PointCloud["Point Cloud Observations<br/>Visual + State"]
        CameraSystem["Camera System<br/>RGB/Depth Processing"]
    end
    
    subgraph "Multi-Task Extensions"
        MetaMT4["ShadowHandMetaMT4<br/>2000+ Objects"]
        PointCloudTasks["Point Cloud Variants<br/>PC suffix tasks"]
    end
    
    BaseTask --> MultiVec
    BaseTask --> VecTask
    MultiVec --> ObjectManip
    MultiVec --> SpatialCoord
    MultiVec --> EnvInteraction
    MultiVec --> PrecisionTasks
    
    ObjectManip --> MetaMT4
    SpatialCoord --> MetaMT4
    EnvInteraction --> MetaMT4
    PrecisionTasks --> MetaMT4
    
    BaseTask --> FullState
    BaseTask --> PointCloud
    PointCloud --> CameraSystem
    ObjectManip --> PointCloudTasks
    SpatialCoord --> PointCloudTasks
```

Sources: [README.md:104-126](), [README.md:184-233]()

## Core Framework Components

### Training Entry Points

The framework provides two primary training entry points:

- **`train.py`**: Main training script supporting all algorithm categories including single-agent RL, multi-agent RL, multi-task RL, meta-RL, and offline RL
- **`train_rlgames.py`**: Integration with the rl_games library for PPO and PPO-LSTM algorithms

Both entry points use the same configuration system and task parsing infrastructure but route to different algorithm implementations.

Sources: [README.md:133-144](), [bidexhands/train_rlgames.py:32-73]()

### Algorithm Categories

The framework supports five distinct algorithm paradigms:

1. **Single-Agent RL**: PPO, TRPO, TD3, SAC, DDPG algorithms treating the bimanual system as a single agent
2. **Multi-Agent RL**: HAPPO, HATRPO, MAPPO, IPPO, MADDPG algorithms with heterogeneous agent cooperation
3. **Multi-Task RL**: MTPPO, MTTRPO, MTSAC algorithms for learning across multiple task variations
4. **Meta-RL**: ProMP algorithm for rapid adaptation to new tasks
5. **Offline RL**: Training from pre-collected datasets with expert, medium, and random data

Sources: [README.md:146-179]()

### Environment System

The environment system is built on Isaac Gym for high-performance physics simulation with GPU acceleration. Key characteristics include:

- **Multi-vectorized environments**: Support for thousands of parallel environments (40,000+ FPS on RTX 3090)
- **Heterogeneous agents**: Each hand, finger, and joint can be treated as a separate agent with different observation and action spaces
- **Flexible observation modes**: Full state observations (398+ dimensions) or point cloud observations with visual input
- **Task generalization**: Over 2,000 objects from YCB and SAPIEN datasets for meta-learning

Sources: [README.md:19-25](), [README.md:184-233]()

## Python API Interface

The framework provides a gym-like Python API for programmatic environment control:

```python
import bidexhands as bi
env = bi.make(env_name, algo)
obs = env.reset()
obs, reward, done, info = env.step(action)
```

The `MultiVecTaskPython` class provides the core multi-agent wrapper functionality, handling observation distribution across agents and action aggregation.

Sources: [README.md:315-332](), [README.md:184-233]()

## Performance and Scalability

The framework leverages Isaac Gym's GPU-accelerated physics simulation to achieve exceptional performance:

- **High throughput**: 40,000+ FPS with 2,048 parallel environments on a single RTX 3090 GPU
- **Memory efficiency**: All operations performed on GPU using CUDA tensors to eliminate CPU-GPU data transfers
- **Scalable training**: Support for distributed training across multiple GPUs

Sources: [README.md:21](), [README.md:234-237]()

## Visual Observation System

The framework supports both traditional state-based observations and visual observations through point cloud processing:

- **Depth cameras**: Configurable camera poses and pixel density for point cloud generation
- **Multi-view fusion**: Support for multiple camera angles for comprehensive scene understanding
- **Real-time processing**: GPU-accelerated point cloud generation and processing

Sources: [README.md:25](), [README.md:15]()

---

