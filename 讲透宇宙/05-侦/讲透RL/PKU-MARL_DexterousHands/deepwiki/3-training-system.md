<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-MARL/DexterousHands · page 3 Training System · fetched 2026-12-07 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/image_folder/quick_demo.gif](assets/image_folder/quick_demo.gif)
- [bidexhands/train.py](bidexhands/train.py)
- [bidexhands/train_rlgames.py](bidexhands/train_rlgames.py)
- [docs/todo.md](docs/todo.md)

</details>



## Purpose and Scope

The Training System is the core orchestration layer of the Bi-DexHands framework that manages the execution of reinforcement learning experiments. It provides unified entry points for running different types of RL algorithms, handles configuration management, environment setup, and coordinates the training loop execution across multiple algorithm categories.

For detailed information about specific algorithm implementations, see [RL Algorithms](#5). For Python API usage outside of the training scripts, see [Python API](#3.3). For configuration of specific task environments, see [Task Environments](#4).

## Training Entry Points

The training system provides two primary entry points that serve different use cases:

### Main Training Script (`train.py`)

The `train.py` script serves as the primary entry point for most training scenarios, supporting the full range of algorithm types implemented in the framework.

```mermaid
graph TD
    CLI["Command Line Interface<br/>--task --algo --test --model_dir"]
    TrainMain["train.py"]
    AlgoClassify["Algorithm Classification"]
    
    SARL["SARL_ALGOS<br/>['ppo', 'ddpg', 'sac', 'td3', 'trpo']"]
    MARL["MARL_ALGOS<br/>['mappo', 'happo', 'hatrpo', 'maddpg', 'ippo']"]
    MTRL["MTRL_ALGOS<br/>['mtppo', 'random']"]
    META["META_ALGOS<br/>['mamlppo']"]
    OFFRL["OFFRL_ALGOS<br/>['td3_bc', 'bcq', 'iql', 'ppo_collect']"]
    
    CLI --> TrainMain
    TrainMain --> AlgoClassify
    AlgoClassify --> SARL
    AlgoClassify --> MARL
    AlgoClassify --> MTRL
    AlgoClassify --> META
    AlgoClassify --> OFFRL
```

**Algorithm Classification and Routing**

The training system categorizes algorithms into five distinct types, each with specific processing requirements:

| Algorithm Type | Task Type | Processor Function | Supported Algorithms |
|----------------|-----------|-------------------|---------------------|
| Single-Agent RL | Default | `process_sarl` | PPO, DDPG, SAC, TD3, TRPO |
| Multi-Agent RL | "MultiAgent" | `process_MultiAgentRL` | MAPPO, HAPPO, HATRPO, MADDPG, IPPO |
| Multi-Task RL | "MultiTask" | `process_mtrl` | MTPPO, Random |
| Meta RL | "Meta" | `process_metarl` | MAMLPPO |
| Offline RL | Default | `process_offrl` | TD3_BC, BCQ, IQL, PPO_Collect |

Sources: [bidexhands/train.py:20-24](), [bidexhands/train.py:26-61]()

### RL-Games Integration (`train_rlgames.py`)

The `train_rlgames.py` script provides integration with the external rl-games library, supporting a subset of algorithms with optimized implementations.

```mermaid
graph TD
    CLI["Command Line Interface<br/>--task --algo"]
    TrainRLG["train_rlgames.py"]
    ConfigSelect["Configuration Selection"]
    
    PPO["PPO<br/>cfg/ppo/ppo_continuous.yaml"]
    PPOLSTM["PPO_LSTM<br/>cfg/ppo/ppo_continuous_lstm.yaml"]
    
    Runner["rl_games.torch_runner.Runner"]
    AlgoObserver["IsaacAlgoObserver"]
    
    CLI --> TrainRLG
    TrainRLG --> ConfigSelect
    ConfigSelect --> PPO
    ConfigSelect --> PPOLSTM
    PPO --> Runner
    PPOLSTM --> Runner
    Runner --> AlgoObserver
```

**Supported RL-Games Algorithms**

The rl-games integration currently supports:
- `ppo`: Standard PPO with continuous action spaces
- `ppo_lstm`: PPO with LSTM memory for recurrent policies

Sources: [bidexhands/train_rlgames.py:38-44](), [bidexhands/train_rlgames.py:57-72]()

## Configuration and Environment Setup

The training system follows a consistent initialization pipeline regardless of the chosen algorithm type:

**Configuration Loading Pipeline**

```mermaid
graph TD
    Args["get_args()"]
    LoadCfg["load_cfg(args)"]
    SimParams["parse_sim_params()"]
    SetSeed["set_seed()"]
    
    AgentIndex["get_AgentIndex(cfg)"]
    ParseTask["parse_task()"]
    EnvCreation["Environment Creation"]
    
    Args --> LoadCfg
    LoadCfg --> SimParams
    SimParams --> SetSeed
    SetSeed --> AgentIndex
    AgentIndex --> ParseTask
    ParseTask --> EnvCreation
```

**Key Configuration Components**

- **`cfg`**: Task-specific configuration containing environment parameters
- **`cfg_train`**: Training configuration with algorithm hyperparameters
- **`sim_params`**: Isaac Gym simulation parameters
- **`agent_index`**: Multi-agent environment indexing for agent coordination
- **`logdir`**: Output directory for training logs and model checkpoints

Sources: [bidexhands/train.py:63-68](), [bidexhands/train_rlgames.py:49-54]()

## Training Pipeline Architecture

The training pipeline varies based on algorithm type, but follows a consistent pattern of processor initialization and execution:

**Training Flow Control**

```mermaid
graph TD
    ProcessorInit["Processor Initialization<br/>eval('process_{}'.format(algo))"]
    TestMode{"Test Mode?<br/>--test flag"}
    ModelDir{"Model Directory<br/>Specified?"}
    
    TrainExec["Training Execution<br/>runner.run()"]
    EvalExec["Evaluation Execution<br/>runner.eval(1000)"]
    
    IterConfig["Iteration Configuration<br/>max_iterations"]
    TrainMethod["Training Method Selection"]
    
    MetaTrain["runner.train(train_epoch=iterations)"]
    StandardTrain["runner.run(num_learning_iterations=iterations)"]
    
    ProcessorInit --> TestMode
    TestMode -->|No| TrainExec
    TestMode -->|Yes| ModelDir
    ModelDir -->|Yes| EvalExec
    ModelDir -->|No| TrainExec
    
    TrainExec --> IterConfig
    IterConfig --> TrainMethod
    TrainMethod -->|Meta RL| MetaTrain
    TrainMethod -->|Others| StandardTrain
```

**Algorithm-Specific Processing**

Each algorithm type uses specialized processor functions:

- **Single-Agent RL**: Uses `process_sarl()` function with direct environment interaction
- **Multi-Agent RL**: Uses `process_MultiAgentRL()` with specialized agent indexing and coordination
- **Multi-Task RL**: Uses `process_mtrl()` for handling multiple task variants
- **Meta RL**: Uses `process_metarl()` with episodic training structure
- **Offline RL**: Uses `process_offrl()` for training on pre-collected datasets

Sources: [bidexhands/train.py:33-61](), [bidexhands/utils/process_sarl.py:1](), [bidexhands/utils/process_marl.py:1]()

## Testing and Evaluation Mode

The training system supports inference-only mode for evaluating trained models:

**Testing Mode Configuration**

```mermaid
graph TD
    TestFlag["--test flag"]
    ModelDir["--model_dir parameter"]
    AlgoType["Algorithm Type Check"]
    
    SARLModel["Single-Agent Model<br/>model_5000.pt"]
    MARLModel["Multi-Agent Models<br/>models_seed0/"]
    
    LoadModel["Model Loading"]
    InferenceOnly["Inference Execution<br/>No training updates"]
    
    TestFlag --> ModelDir
    ModelDir --> AlgoType
    AlgoType -->|SARL| SARLModel
    AlgoType -->|MARL| MARLModel
    SARLModel --> LoadModel
    MARLModel --> LoadModel
    LoadModel --> InferenceOnly
```

**Model Loading Requirements**

- **Single-Agent RL**: Requires exact `.pt` file path specification
- **Multi-Agent RL**: Requires directory path containing all agent model files
- **Evaluation Duration**: Fixed at 1000 iterations for MARL, configurable for others

Example usage patterns:
```bash
# Single-agent testing
python train.py --task=ShadowHandOver --algo=ppo --model_dir=logs/shadow_hand_over/ppo/ppo_seed0/model_5000.pt --test

# Multi-agent testing  
python train.py --task=ShadowHandOver --algo=happo --model_dir=logs/shadow_hand_over/happo/models_seed0 --test
```

Sources: [bidexhands/train.py:39-42](), [README.md:287-301]()

## Output and Logging

The training system generates structured outputs in the `logs/` directory:

**Log Directory Structure**
```
logs/
├── {task_name}/
│   ├── {algorithm_name}/
│   │   ├── {algorithm_name}_seed{n}/
│   │   │   ├── model_{iteration}.pt
│   │   │   ├── summaries/
│   │   │   └── config.yaml
│   │   └── models_seed{n}/  # For multi-agent
└── tensorboard_logs/
```

**Model Checkpointing**

Models are saved periodically based on the `save_interval` configuration parameter, with the final model always saved upon training completion.

Sources: [bidexhands/train.py:54-60](), [README.md:287-288]()

---

