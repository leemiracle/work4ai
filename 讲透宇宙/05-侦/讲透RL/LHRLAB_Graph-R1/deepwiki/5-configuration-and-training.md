<!-- source: DeepWiki mcp.deepwiki.com · repo LHRLAB/Graph-R1 · page 5 Configuration and Training · fetched 2026-11-13 -->

# Configuration and Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run_grpo.sh](run_grpo.sh)
- [run_ppo.sh](run_ppo.sh)
- [run_rpp.sh](run_rpp.sh)

</details>



This page provides a comprehensive guide to configuring and running reinforcement learning training for Graph-R1 models. It covers the training pipeline architecture, supported RL algorithms, configuration management, and execution workflows.

For detailed configuration parameter reference, see [Training Configuration Reference](#5.1). For development environment setup, see [Development Environment](#5.2). For the core training system implementation details, see [Training Framework Architecture](#6.2).

## Training System Architecture

Graph-R1's training system is built on the `verl` (Versatile Reinforcement Learning) framework and supports three reinforcement learning algorithms: PPO, GRPO, and REINFORCE++. The system uses Ray for distributed computing and integrates with vLLM for efficient model inference during rollout generation.

```mermaid
graph TB
    subgraph "Training Entry Points"
        RunPPO["run_ppo.sh<br/>PPO Training"]
        RunGRPO["run_grpo.sh<br/>GRPO Training"] 
        RunRPP["run_rpp.sh<br/>REINFORCE++ Training"]
    end
    
    subgraph "Core Training Framework"
        MainPPO["verl.trainer.main_ppo<br/>Training Orchestrator"]
        RayCluster["Ray Cluster<br/>Distributed Computing"]
        TrainerConfig["ppo_trainer.yaml<br/>Base Configuration"]
    end
    
    subgraph "Model Components"
        Actor["Actor Model<br/>Policy Network"]
        Critic["Critic Model<br/>Value Network"] 
        Reference["Reference Model<br/>KL Regularization"]
        Rollout["vLLM Rollout Engine<br/>Response Generation"]
    end
    
    subgraph "Data Pipeline"
        TrainData["datasets/{dataset}/processed/train.parquet"]
        ValData["datasets/{dataset}/processed/test.parquet"]
        RewardManager["RewardManager<br/>Score Computation"]
    end
    
    subgraph "Tool Integration" 
        SearchEnv["tool.env=search<br/>Knowledge Retrieval"]
        ToolFormat["Tool Call Formatting<br/><query>/<knowledge> tags"]
    end
    
    RunPPO --> MainPPO
    RunGRPO --> MainPPO  
    RunRPP --> MainPPO
    
    MainPPO --> RayCluster
    MainPPO --> TrainerConfig
    
    RayCluster --> Actor
    RayCluster --> Critic
    RayCluster --> Reference
    RayCluster --> Rollout
    
    TrainData --> MainPPO
    ValData --> MainPPO
    RewardManager --> MainPPO
    
    SearchEnv --> ToolFormat
    ToolFormat --> Rollout
```

**Training System Architecture Overview**

Sources: [run_ppo.sh:23](), [run_grpo.sh:23](), [run_rpp.sh:23](), [verl/trainer/config/ppo_trainer.yaml:1-197]()

## Supported RL Algorithms

Graph-R1 supports three reinforcement learning algorithms, each optimized for different aspects of the reasoning task:

| Algorithm | Script | Key Configuration | Purpose |
|-----------|--------|-------------------|---------|
| **PPO** | `run_ppo.sh` | `algorithm.adv_estimator=gae` | Standard Proximal Policy Optimization |
| **GRPO** | `run_grpo.sh` | `algorithm.adv_estimator=grpo` | Graph-Reinforced Policy Optimization |
| **REINFORCE++** | `run_rpp.sh` | `algorithm.adv_estimator=reinforce_plus_plus` | Enhanced REINFORCE with baseline |

```mermaid
graph LR
    subgraph "Algorithm Selection"
        PPO["PPO<br/>algorithm.adv_estimator=gae<br/>Standard RL approach"]
        GRPO["GRPO<br/>algorithm.adv_estimator=grpo<br/>Graph-enhanced rewards"]
        RPP["REINFORCE++<br/>algorithm.adv_estimator=reinforce_plus_plus<br/>Improved baseline estimation"]
    end
    
    subgraph "Algorithm-Specific Settings"
        PPOConfig["PPO Settings<br/>critic_warmup=3<br/>kl_coef=0.001"]
        GRPOConfig["GRPO Settings<br/>n_repeat=5<br/>kl_loss_type=low_var_kl<br/>critic_warmup=0"]
        RPPConfig["REINFORCE++ Settings<br/>critic_warmup=3<br/>kl_coef=0.001"]
    end
    
    subgraph "Common Framework"
        VerlTrainer["verl.trainer.main_ppo<br/>Unified Training Loop"]
        RayBackend["Ray Distributed Backend<br/>Multi-GPU Support"]
    end
    
    PPO --> PPOConfig
    GRPO --> GRPOConfig
    RPP --> RPPConfig
    
    PPOConfig --> VerlTrainer
    GRPOConfig --> VerlTrainer
    RPPConfig --> VerlTrainer
    
    VerlTrainer --> RayBackend
```

**Algorithm Configuration Differences**

### GRPO-Specific Features
GRPO includes additional graph-aware configurations:
- `actor_rollout_ref.rollout.n_repeat=5` - Multiple response sampling for graph exploration
- `actor_rollout_ref.actor.use_kl_loss=True` - Additional KL loss regularization  
- `actor_rollout_ref.actor.kl_loss_type=low_var_kl` - Low-variance KL estimation
- `trainer.critic_warmup=0` - No critic warmup for faster graph integration

Sources: [run_grpo.sh:24,37-40,47,51](), [run_ppo.sh:52-54](), [run_rpp.sh:52-54]()

## Configuration System

Graph-R1 uses Hydra for hierarchical configuration management, combining YAML base configurations with command-line overrides. The configuration system is structured around key component groups:

```mermaid
graph TB
    subgraph "Configuration Hierarchy"
        BaseConfig["ppo_trainer.yaml<br/>Base Configuration"]
        CLIOverrides["Command Line Overrides<br/>Hydra Configuration"]
        EnvVars["Environment Variables<br/>EXPERIMENT_NAME, BASE_MODEL"]
    end
    
    subgraph "Configuration Groups"
        DataConfig["data.*<br/>Dataset & Tokenization"]
        ActorConfig["actor_rollout_ref.*<br/>Actor, Rollout, Reference"]
        CriticConfig["critic.*<br/>Critic Model Settings"]
        AlgorithmConfig["algorithm.*<br/>RL Algorithm Parameters"]
        TrainerConfig["trainer.*<br/>Training Loop Settings"]
        ToolConfig["tool.*<br/>Tool Integration"]
    end
    
    subgraph "Model Paths & Resources"
        ModelPath["BASE_MODEL<br/>Model Path Resolution"]
        DataPath["datasets/{dataset}/processed/<br/>Training Data Location"]
        CheckpointPath["checkpoints/{project}/{experiment}<br/>Checkpoint Storage"]
    end
    
    BaseConfig --> CLIOverrides
    EnvVars --> CLIOverrides
    
    CLIOverrides --> DataConfig
    CLIOverrides --> ActorConfig
    CLIOverrides --> CriticConfig
    CLIOverrides --> AlgorithmConfig
    CLIOverrides --> TrainerConfig
    CLIOverrides --> ToolConfig
    
    ModelPath --> ActorConfig
    ModelPath --> CriticConfig
    DataPath --> DataConfig
    CheckpointPath --> TrainerConfig
```

**Configuration Management Structure**

### Key Configuration Groups

| Group | Purpose | Key Parameters |
|-------|---------|----------------|
| `data.*` | Data loading and tokenization | `train_files`, `val_files`, `train_batch_size`, `max_prompt_length` |
| `actor_rollout_ref.*` | Actor model, rollout engine, reference model | `model.path`, `actor.optim.lr`, `rollout.name` |
| `critic.*` | Value function model | `model.path`, `optim.lr`, `ppo_micro_batch_size_per_gpu` |
| `algorithm.*` | RL algorithm parameters | `adv_estimator`, `kl_ctrl.kl_coef`, `gamma`, `lam` |
| `trainer.*` | Training loop control | `total_epochs`, `n_gpus_per_node`, `save_freq`, `test_freq` |
| `tool.*` | Knowledge retrieval integration | `env`, `max_turns`, `tool_call_start`, `tool_call_end` |

Sources: [verl/trainer/config/ppo_trainer.yaml:1-16,17-95,96-131,152-160,161-181,182-197]()

## Training Execution

### Command-Line Interface

All training scripts follow a consistent interface pattern:

```bash
# PPO Training
./run_ppo.sh -p /path/to/model -m model_name -d dataset_name [additional_args]

# GRPO Training  
./run_grpo.sh -p /path/to/model -m model_name -d dataset_name [additional_args]

# REINFORCE++ Training
./run_rpp.sh -p /path/to/model -m model_name -d dataset_name [additional_args]
```

### Environment Setup

Each training script configures the execution environment:

```bash
export VLLM_ATTENTION_BACKEND=XFORMERS
export BASE_MODEL="${path}"
export PROJECT_NAME='Graph-R1'
export EXPERIMENT_NAME="${model}_${dataset}_${algorithm}"
export HYDRA_FULL_ERROR=1
export CUDA_LAUNCH_BLOCKING=1
```

### Ray Cluster Management

Training scripts automatically manage Ray distributed computing:

```bash
ray stop    # Clean up any existing cluster
ray start --head    # Start new Ray head node
```

Sources: [run_ppo.sh:1-22](), [run_grpo.sh:1-22](), [run_rpp.sh:1-22]()

## Training Pipeline Flow

```mermaid
sequenceDiagram
    participant Script as "Training Script<br/>(run_*.sh)"
    participant Ray as "Ray Cluster"
    participant MainPPO as "verl.trainer.main_ppo"
    participant Actor as "Actor Model"
    participant vLLM as "vLLM Rollout Engine"
    participant Critic as "Critic Model"
    participant RewardMgr as "RewardManager"
    participant WandB as "Weights & Biases"
    
    Script->>Ray: ray start --head
    Script->>MainPPO: Launch training with config
    MainPPO->>Actor: Initialize policy network
    MainPPO->>Critic: Initialize value network
    MainPPO->>vLLM: Start rollout engine
    
    loop Training Epochs
        MainPPO->>Actor: Generate policy responses
        Actor->>vLLM: Request rollout generation
        vLLM-->>Actor: Generated responses with tool calls
        MainPPO->>RewardMgr: Compute reward scores
        RewardMgr-->>MainPPO: Reward values
        MainPPO->>Critic: Update value function
        MainPPO->>Actor: Update policy with PPO/GRPO/R++
        MainPPO->>WandB: Log training metrics
    end
```

**Training Execution Flow**

## Reward System Integration

Graph-R1 uses custom reward functions that evaluate both format compliance and answer correctness. The reward system is integrated through the `RewardManager` component:

```mermaid
graph LR
    subgraph "Generated Response"
        Response["Model Response<br/>with <think>/<query>/<answer> tags"]
        ToolCalls["Tool Interactions<br/><knowledge> responses"]
    end
    
    subgraph "Reward Components"
        FormatReward["compute_score_format()<br/>Structure validation"]
        AnswerReward["compute_score_answer()<br/>Ground truth matching"]
        CombinedScore["compute_score_format_answer()<br/>Combined evaluation"]
    end
    
    subgraph "Scoring Logic"
        ThinkQuery["<think>/<query> validation<br/>+0.5 per valid pair"]
        ThinkAnswer["<think>/<answer> validation<br/>+0.5 for final block"]
        ExactMatch["Exact answer matching<br/>+1.0 for correct answer"]
        Penalty["Base penalty: -1.0<br/>Recovered by format/answer"]
    end
    
    Response --> FormatReward
    Response --> AnswerReward
    ToolCalls --> FormatReward
    
    FormatReward --> ThinkQuery
    FormatReward --> ThinkAnswer
    AnswerReward --> ExactMatch
    
    CombinedScore --> Penalty
    ThinkQuery --> CombinedScore
    ThinkAnswer --> CombinedScore
    ExactMatch --> CombinedScore
```

**Reward Function Architecture**

The reward system evaluates responses using pattern matching for structured reasoning:

- **Format Reward**: Validates proper use of `<think>`, `<query>`, and `<answer>` tags
- **Answer Reward**: Checks for exact match with ground truth answers  
- **Combined Scoring**: Applies base penalty (-1.0) recovered through format compliance and correctness

Sources: [verl/utils/reward_score/gsm8k.py:39-88,91-121,122-144]()

## Monitoring and Logging

Training progress is monitored through multiple channels:

### Weights & Biases Integration
- Project name: `Graph-R1` 
- Experiment naming: `{model}_{dataset}_{algorithm}`
- Automatic metric logging during training

### Training Checkpoints
- Checkpoint frequency controlled by `trainer.save_freq`
- Default location: `checkpoints/{project_name}/{experiment_name}`
- Automatic cleanup of previous checkpoints

### Validation and Testing
- Validation before training: `trainer.val_before_train=True`
- Test frequency: `trainer.test_freq=10` (every 10 epochs)
- Validation dataset evaluation at specified intervals

Sources: [run_ppo.sh:55-57](), [verl/trainer/config/ppo_trainer.yaml:166-181]()

---

