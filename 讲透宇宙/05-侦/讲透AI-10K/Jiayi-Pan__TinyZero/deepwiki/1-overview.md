<!-- source: DeepWiki mcp.deepwiki.com · repo Jiayi-Pan/TinyZero · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OLD_README.md](OLD_README.md)
- [README.md](README.md)
- [docs/index.rst](docs/index.rst)
- [docs/start/install.rst](docs/start/install.rst)
- [docs/start/quickstart.rst](docs/start/quickstart.rst)
- [docs/workers/ray_trainer.rst](docs/workers/ray_trainer.rst)
- [examples/data_preprocess/countdown.py](examples/data_preprocess/countdown.py)
- [scripts/train_tiny_zero.sh](scripts/train_tiny_zero.sh)
- [verl/utils/reward_score/countdown.py](verl/utils/reward_score/countdown.py)

</details>



## Purpose and Scope

TinyZero is a reproduction of DeepSeek R1 Zero capabilities using the veRL framework for countdown and mathematical reasoning tasks. The project demonstrates how language models can develop self-verification and search abilities through reinforcement learning, with base models as small as 3B parameters developing sophisticated reasoning skills. TinyZero provides a complete end-to-end implementation including data preprocessing, distributed PPO training, and reward scoring systems.

The system is built on the veRL (Volcano Engine Reinforcement Learning) framework and supports multiple training strategies including FSDP and Megatron-LM backends. Through RL training, models learn to solve arithmetic problems by generating valid equations using available numbers to reach target values.

For installation and setup instructions, see [Getting Started](#2). For detailed explanations of the training framework, see [Core Training System](#3).

Sources: [README.md:1-14]()

## System Architecture

TinyZero implements a multi-layered distributed training architecture built on the veRL framework. The system consists of a demo layer, core training framework, distributed computing infrastructure, and backend model integrations.

### Overall System Architecture

```mermaid
graph TB
    subgraph "TinyZero Demo Layer"
        TZ["TinyZero Countdown Task Demo"]
        TZ_Data["Data Preprocessing<br/>examples/data_preprocess/countdown.py"]
        TZ_Reward["Countdown Reward Scoring<br/>verl/utils/reward_score/countdown.py"]
    end
    
    subgraph "Core Training Framework"
        PPO["PPO Training Engine"]
        MainPPO["main_ppo Entry Point<br/>verl.trainer.main_ppo"]
        RayTrainer["RayPPOTrainer"]
        RewardManager["RewardManager"]
    end
    
    subgraph "Distributed Computing Layer"
        Ray["Ray Framework"]
        WorkerGroups["Worker Groups"]
        ResourceMgmt["Resource Management"]
    end
    
    subgraph "Worker System"
        ActorWorker["ActorRolloutRefWorker"]
        CriticWorker["CriticWorker"] 
        RewardWorker["RewardModelWorker"]
    end
    
    subgraph "Model Integration"
        FSDP["FSDP Backend"]
        Megatron["Megatron Backend"]
        vLLM["vLLM Inference"]
    end
    
    subgraph "Data & Logging"
        DataPipeline["Data Processing Pipeline"]
        Tracking["Experiment Tracking"]
        Config["Configuration System"]
    end
    
    TZ --> PPO
    TZ_Data --> DataPipeline
    TZ_Reward --> RewardManager
    
    MainPPO --> RayTrainer
    PPO --> RayTrainer
    RayTrainer --> Ray
    Ray --> WorkerGroups
    WorkerGroups --> ActorWorker
    WorkerGroups --> CriticWorker
    WorkerGroups --> RewardWorker
    
    ActorWorker --> FSDP
    ActorWorker --> Megatron
    ActorWorker --> vLLM
    CriticWorker --> FSDP
    CriticWorker --> Megatron
    
    RayTrainer --> RewardManager
    RayTrainer --> Tracking
    RayTrainer --> Config
    
    DataPipeline --> Config
```

Sources: [README.md:1-14](), [docs/index.rst:1-91](), [examples/data_preprocess/countdown.py:1-132](), [verl/utils/reward_score/countdown.py:1-111]()

## Core Components

TinyZero implements a distributed PPO training pipeline with the following key components:

### 1. Data Preprocessing Pipeline

The data preprocessing system generates countdown task data and formats it for training using the `gen_dataset()` and `make_prefix()` functions in [examples/data_preprocess/countdown.py:15-66]().

```mermaid
graph LR
    subgraph "Data Preprocessing"
        RawData["Raw Datasets<br/>GSM8K, MATH, Countdown"]
        DataPrep["Data Preprocessing<br/>examples/data_preprocess/countdown.py"]
        ParquetFiles["Parquet Files<br/>train.parquet, test.parquet"]
    end
    
    subgraph "Key Functions"
        GenDataset["gen_dataset()<br/>Generate random problems"]
        MakePrefix["make_prefix()<br/>Format prompts"]
        ProcessFn["process_fn()<br/>Create training data"]
    end
    
    RawData --> DataPrep
    DataPrep --> GenDataset
    GenDataset --> MakePrefix
    MakePrefix --> ProcessFn
    ProcessFn --> ParquetFiles
```

Sources: [examples/data_preprocess/countdown.py:15-132]()

### 2. PPO Training Flow

The PPO training system orchestrates distributed training through `verl.trainer.main_ppo` and `RayPPOTrainer`, coordinating between actor, critic, and reward components.

```mermaid
graph LR
    subgraph "Training Orchestration"
        MainPPO["verl.trainer.main_ppo<br/>Entry Point"]
        RayPPOTrainer["RayPPOTrainer<br/>Distributed Coordinator"]
        Config["Hydra Configuration<br/>ppo_trainer.yaml"]
    end
    
    subgraph "PPO Components"
        Actor["Actor Model<br/>Policy Generation"]
        Critic["Critic Model<br/>Value Estimation"]
        Ref["Reference Model<br/>KL Baseline"]
        Rollout["Rollout Engine<br/>vLLM/HF"]
    end
    
    subgraph "Distributed Workers"
        ActorWorker["ActorRolloutRefWorker<br/>FSDP/Megatron"]
        CriticWorker["CriticWorker<br/>FSDP/Megatron"]
        RMWorker["RewardModelWorker<br/>FSDP/Megatron"]
    end
    
    MainPPO --> RayPPOTrainer
    Config --> RayPPOTrainer
    
    RayPPOTrainer --> ActorWorker
    RayPPOTrainer --> CriticWorker
    RayPPOTrainer --> RMWorker
    
    ActorWorker --> Actor
    ActorWorker --> Ref
    ActorWorker --> Rollout
    CriticWorker --> Critic
    RMWorker --> Actor
```

Sources: [scripts/train_tiny_zero.sh:1-32](), [docs/workers/ray_trainer.rst:1-244]()

### 3. Reward Scoring System

The reward scoring system evaluates model outputs using rule-based functions. For countdown tasks, it uses `compute_score()`, `extract_solution()`, `validate_equation()`, and `evaluate_equation()` functions.

```mermaid
graph TD
    subgraph "Reward System"
        RewardMgr["RewardManager<br/>Score Dispatcher"]
        RuleBased["Rule-based Rewards<br/>gsm8k, countdown, math"]
        RewardModel["Reward Model<br/>Optional"]
    end
    
    subgraph "Countdown Reward Functions"
        ComputeScore["compute_score()<br/>Main scoring function"]
        ExtractSol["extract_solution()<br/>Parse answer tags"]
        ValidateEq["validate_equation()<br/>Check number usage"]
        EvalEq["evaluate_equation()<br/>Safe arithmetic eval"]
    end
    
    RewardMgr --> RuleBased
    RewardMgr --> RewardModel
    RuleBased --> ComputeScore
    ComputeScore --> ExtractSol
    ExtractSol --> ValidateEq
    ValidateEq --> EvalEq
```

Sources: [verl/utils/reward_score/countdown.py:59-111]()

### 4. Distributed Worker Architecture

The system uses Ray for distributed coordination with specialized worker roles for different aspects of PPO training.

```mermaid
graph TD
    subgraph "Ray Cluster Management"
        RayCluster["Ray Cluster"]
        ResourcePool["RayResourcePool<br/>GPU Allocation"]
        WorkerGroup["RayWorkerGroup<br/>Worker Orchestration"]
    end
    
    subgraph "Worker Roles"
        ActorRole["Actor Role<br/>Policy Training"]
        RolloutRole["Rollout Role<br/>Sequence Generation"]
        RefRole["Reference Role<br/>KL Computation"]
        CriticRole["Critic Role<br/>Value Estimation"]
        RMRole["Reward Model Role<br/>Score Computation"]
    end
    
    subgraph "Compute Backends"
        FSDPBackend["FSDP Backend<br/>FullyShardedDataParallel"]
        MegatronBackend["Megatron-LM Backend<br/>Pipeline/Tensor Parallel"]
        vLLMBackend["vLLM Backend<br/>Optimized Inference"]
    end
    
    RayCluster --> ResourcePool
    ResourcePool --> WorkerGroup
    
    WorkerGroup --> ActorRole
    WorkerGroup --> RolloutRole
    WorkerGroup --> RefRole
    WorkerGroup --> CriticRole
    WorkerGroup --> RMRole
    
    ActorRole --> FSDPBackend
    ActorRole --> MegatronBackend
    CriticRole --> FSDPBackend
    CriticRole --> MegatronBackend
    RolloutRole --> vLLMBackend
```

Sources: [docs/workers/ray_trainer.rst:34-98](), [docs/start/install.rst:10-21]()

## Task Implementation: Countdown

The primary task implemented in TinyZero is the "Countdown" task, which challenges language models to develop arithmetic reasoning abilities. The task works as follows:

1. **Challenge**: Given a target number and a set of numbers, create an equation that equals the target using basic arithmetic operations (+, -, *, /) where each number can only be used once.

2. **Data Generation**: Random target numbers and sets of operands are generated for training.

3. **Prompt Format**: The model receives a structured prompt that encourages it to show its reasoning process.

4. **Reward Mechanism**: The model receives a reward based on whether it produces a valid equation that correctly reaches the target value.

### Example Prompt Structure

```
User: Using the numbers [5, 10, 25, 3, 7, 2], create an equation that equals 42. You can use basic arithmetic operations (+, -, *, /) and each number can only be used once. Show your work in  tags. And return the final answer in <answer> </answer> tags.

---

