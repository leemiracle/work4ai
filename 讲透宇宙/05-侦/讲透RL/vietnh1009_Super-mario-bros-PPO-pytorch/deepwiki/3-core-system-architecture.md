<!-- source: DeepWiki mcp.deepwiki.com · repo vietnh1009/Super-mario-bros-PPO-pytorch · page 3 Core System Architecture · fetched 2026-12-07 -->

# Core System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/env.py](src/env.py)

</details>



This document provides a comprehensive overview of the core system architecture for the Super Mario Bros PPO reinforcement learning system. It covers the main architectural components, their relationships, data flow patterns, and integration points that enable the system to train and evaluate PPO agents across 32 Super Mario Bros levels.

The architecture consists of three primary subsystems: the training pipeline, testing/evaluation system, and environment management layer. For detailed information about the PPO algorithm implementation, see [Training Pipeline](#3.1). For model evaluation specifics, see [Testing and Evaluation](#3.2). For environment wrapper details, see [Environment Management System](#3.3).

## System Overview

The system follows a modular architecture with clear separation between training, testing, and environment management concerns. The core components work together to provide a complete reinforcement learning pipeline.

### Primary System Components

```mermaid
graph TB
    subgraph "Main Entry Points"
        TrainPy["train.py<br/>Training Controller"]
        TestPy["test.py<br/>Evaluation Controller"]
    end
    
    subgraph "Environment Layer"
        EnvPy["src/env.py<br/>Environment Management"]
        CustomReward["CustomReward<br/>Reward Shaping Wrapper"]
        CustomSkipFrame["CustomSkipFrame<br/>Frame Stacking Wrapper"]
        MultipleEnvs["MultipleEnvironments<br/>Parallel Processing"]
        Monitor["Monitor<br/>Video Recording"]
    end
    
    subgraph "Game Interface"
        GymSMB["gym_super_mario_bros<br/>Game Environment"]
        JoypadSpace["JoypadSpace<br/>Action Space Wrapper"]
    end
    
    subgraph "Data Storage"
        TrainedModels["trained_models/<br/>Model Persistence"]
        DemoVideos["demo/<br/>Performance Videos"]
        OutputVideos["output/<br/>Test Results"]
    end
    
    TrainPy --> EnvPy
    TestPy --> EnvPy
    EnvPy --> CustomReward
    EnvPy --> CustomSkipFrame
    EnvPy --> MultipleEnvs
    EnvPy --> Monitor
    CustomReward --> JoypadSpace
    CustomSkipFrame --> CustomReward
    JoypadSpace --> GymSMB
    Monitor --> OutputVideos
    
    TrainPy --> TrainedModels
    TestPy --> TrainedModels
    TestPy --> DemoVideos
    
    style TrainPy fill:#f9f9f9
    style TestPy fill:#f9f9f9
    style EnvPy fill:#f9f9f9
```

Sources: [README.md:57-58](), [src/env.py:118-128](), [src/env.py:131-147]()

## Core Component Architecture

The system implements a layered architecture where each component has specific responsibilities and well-defined interfaces.

### Component Relationships and Dependencies

```mermaid
graph TB
    subgraph "Application Layer"
        TrainScript["train.py<br/>--world --stage --lr args"]
        TestScript["test.py<br/>--world --stage args"]
    end
    
    subgraph "Environment Abstraction Layer"
        CreateTrainEnv["create_train_env()<br/>Environment Factory"]
        ProcessFrame["process_frame()<br/>Frame Preprocessing"]
    end
    
    subgraph "Wrapper Stack"
        JoypadWrapper["JoypadSpace<br/>Action Mapping"]
        RewardWrapper["CustomReward<br/>step() reset()"]
        SkipFrameWrapper["CustomSkipFrame<br/>Frame Stacking"]
    end
    
    subgraph "Parallel Processing"
        MultiEnvClass["MultipleEnvironments<br/>__init__ run()"]
        AgentConns["agent_conns<br/>Communication Pipes"]
        EnvConns["env_conns<br/>Worker Processes"]
    end
    
    subgraph "Media Pipeline"
        MonitorClass["Monitor<br/>__init__ record()"]
        FFmpegCmd["ffmpeg command<br/>Video Encoding"]
    end
    
    TrainScript --> CreateTrainEnv
    TestScript --> CreateTrainEnv
    CreateTrainEnv --> JoypadWrapper
    JoypadWrapper --> RewardWrapper
    RewardWrapper --> SkipFrameWrapper
    
    ProcessFrame --> RewardWrapper
    ProcessFrame --> SkipFrameWrapper
    
    MultiEnvClass --> CreateTrainEnv
    MultiEnvClass --> AgentConns
    MultiEnvClass --> EnvConns
    
    MonitorClass --> FFmpegCmd
    RewardWrapper --> MonitorClass
```

Sources: [src/env.py:118-128](), [src/env.py:30-36](), [src/env.py:39-87](), [src/env.py:89-116](), [src/env.py:131-158](), [src/env.py:16-28]()

## Data Flow Architecture

The system processes game observations through multiple transformation stages before reaching the PPO algorithm.

### Observation Processing Pipeline

| Stage | Component | Input | Output | Purpose |
|-------|-----------|-------|--------|---------|
| 1 | `gym_super_mario_bros` | User actions | Raw RGB frames (256x240) | Game simulation |
| 2 | `process_frame()` | RGB frames | Grayscale frames (84x84) | Dimensionality reduction |
| 3 | `CustomReward` | Game state + info | Shaped rewards | Reward engineering |
| 4 | `CustomSkipFrame` | Individual frames | Stacked frames (4x84x84) | Temporal context |
| 5 | PPO Algorithm | Processed observations | Action probabilities | Policy inference |

Sources: [src/env.py:30-36](), [src/env.py:52-81](), [src/env.py:96-110]()

### Multi-Environment Data Flow

```mermaid
sequenceDiagram
    participant Main as "Main Process"
    participant MultiEnv as "MultipleEnvironments"
    participant Worker1 as "Worker Process 1"
    participant Worker2 as "Worker Process N"
    participant Env1 as "Environment 1"
    participant Env2 as "Environment N"
    
    Main->>MultiEnv: "__init__(world, stage, num_envs)"
    MultiEnv->>Worker1: "mp.Process(target=run)"
    MultiEnv->>Worker2: "mp.Process(target=run)"
    Worker1->>Env1: "create_train_env()"
    Worker2->>Env2: "create_train_env()"
    
    loop Training Loop
        Main->>Worker1: "('step', action) via agent_conns"
        Main->>Worker2: "('step', action) via agent_conns"
        Worker1->>Env1: "env.step(action)"
        Worker2->>Env2: "env.step(action)"
        Env1-->>Worker1: "(state, reward, done, info)"
        Env2-->>Worker2: "(state, reward, done, info)"
        Worker1-->>Main: "processed observations"
        Worker2-->>Main: "processed observations"
    end
```

Sources: [src/env.py:131-158](), [src/env.py:148-157]()

## Environment Wrapper Stack

The system implements a sophisticated wrapper stack that transforms the raw game environment into a format suitable for PPO training.

### Wrapper Chain Configuration

```mermaid
graph LR
    subgraph "Raw Environment"
        SMB["SuperMarioBros-{world}-{stage}-v0<br/>Original Game"]
    end
    
    subgraph "Action Space Wrapper" 
        Joypad["JoypadSpace(env, actions)<br/>Action Filtering"]
    end
    
    subgraph "Reward Shaping Wrapper"
        Reward["CustomReward(env, world, stage, monitor)<br/>Score-based + Progress + Penalties"]
    end
    
    subgraph "Frame Processing Wrapper"
        SkipFrame["CustomSkipFrame(env, skip=4)<br/>Frame Stacking + Max Pooling"]
    end
    
    SMB --> Joypad
    Joypad --> Reward
    Reward --> SkipFrame
    
    SkipFrame --> "PPO Agent"
```

Sources: [src/env.py:118-128](), [src/env.py:125-127]()

### Reward Shaping Implementation

The `CustomReward` wrapper implements sophisticated reward shaping with level-specific logic:

| Reward Component | Calculation | Purpose |
|------------------|-------------|---------|
| Score Reward | `(info["score"] - self.curr_score) / 40.0` | Incentivize point collection |
| Completion Bonus | `+50` if `info["flag_get"]` | Reward level completion |
| Death Penalty | `-50` if not completed | Penalize failure |
| Maze Penalties | Level-specific position checks | Handle puzzle levels 4-4, 7-4 |

Sources: [src/env.py:57-81](), [src/env.py:64-78]()

## Integration Points

The system integrates multiple external libraries and provides several extension points for customization.

### External Dependencies Integration

```mermaid
graph TB
    subgraph "Core Dependencies"
        PyTorch["PyTorch<br/>Neural Networks + CUDA"]
        GymSMB["gym-super-mario-bros<br/>Game Environment"]
        OpenCV["cv2<br/>Image Processing"]
        NESPy["nes_py.wrappers<br/>Joypad Interface"]
    end
    
    subgraph "Media Dependencies"
        FFmpeg["ffmpeg<br/>Video Encoding"]
        Subprocess["subprocess<br/>Process Management"]
    end
    
    subgraph "Parallel Processing"
        Multiprocessing["torch.multiprocessing<br/>Process Parallelism"]
        Pipes["mp.Pipe()<br/>Inter-process Communication"]
    end
    
    subgraph "System Components"
        EnvModule["src/env.py"]
        TrainModule["train.py"]
        TestModule["test.py"]
    end
    
    GymSMB --> EnvModule
    NESPy --> EnvModule
    OpenCV --> EnvModule
    FFmpeg --> EnvModule
    Subprocess --> EnvModule
    Multiprocessing --> EnvModule
    PyTorch --> TrainModule
    PyTorch --> TestModule
    EnvModule --> TrainModule
    EnvModule --> TestModule
```

Sources: [src/env.py:5-13](), [src/env.py:19-24](), [src/env.py:133]()

### Configuration Extension Points

The system provides several configuration points for customization:

- **Action Spaces**: `RIGHT_ONLY`, `SIMPLE_MOVEMENT`, `COMPLEX_MOVEMENT` via [src/env.py:134-139]()
- **Frame Skip**: Configurable skip parameter in `CustomSkipFrame` via [src/env.py:90]()
- **Reward Shaping**: Level-specific reward logic in `CustomReward.step()` via [src/env.py:52-81]()
- **Parallel Environments**: Configurable `num_envs` parameter via [src/env.py:132]()
- **Video Output**: Optional `output_path` for recording via [src/env.py:118-123]()

Sources: [src/env.py:9](), [src/env.py:89-116](), [src/env.py:39-87](), [src/env.py:131-158]()

---

