<!-- source: DeepWiki mcp.deepwiki.com · repo AgileRL/AgileRL · page 4 Training Framework · fetched 2026-11-13 -->

# Training Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl/algorithms/ilql.py](agilerl/algorithms/ilql.py)
- [agilerl/training/train_bandits.py](agilerl/training/train_bandits.py)
- [agilerl/training/train_off_policy.py](agilerl/training/train_off_policy.py)
- [agilerl/training/train_offline.py](agilerl/training/train_offline.py)
- [agilerl/training/train_on_policy.py](agilerl/training/train_on_policy.py)
- [agilerl/training/trainer.py](agilerl/training/trainer.py)
- [agilerl/utils/log_utils.py](agilerl/utils/log_utils.py)
- [docs/api/train.rst](docs/api/train.rst)
- [tests/test_models/test_pydantic_models.py](tests/test_models/test_pydantic_models.py)
- [tests/test_train/test_trainer.py](tests/test_train/test_trainer.py)

</details>



AgileRL's Training Framework provides the core orchestration system that coordinates reinforcement learning training across different paradigms. It serves as the central hub that integrates algorithms, evolutionary hyperparameter optimization, neural networks, and data management components into unified training loops.

This framework handles five main training paradigms: on-policy, off-policy, offline, multi-agent, and LLM fine-tuning. For specific algorithm implementations, see [Reinforcement Learning Algorithms](#2). For evolutionary optimization details, see [Training Framework](#4).

## Training Framework Architecture

The Training Framework consists of specialized training functions that orchestrate different RL paradigms while maintaining a consistent interface for evolutionary hyperparameter optimization.

### Core Training Functions

```mermaid
graph TB
    subgraph "Training Framework Entry Points"
        TRAIN_ON["train_on_policy()"]
        TRAIN_OFF["train_off_policy()"]
        TRAIN_OFFLINE["train_offline()"]
        TRAIN_MA_ON["train_multi_agent_on_policy()"]
        TRAIN_MA_OFF["train_multi_agent_off_policy()"]
        TRAIN_LLM_ROLLOUT["train_llm_rollout()"]
        TRAIN_LLM_DATASET["train_llm_dataset()"]
        TRAIN_BANDITS["train_bandits()"]
    end

    subgraph "Common Infrastructure"
        SELECTION_STRATEGY["SelectionStrategyProtocol"]
        TOURNAMENT["TournamentSelection"]
        MUTATIONS["Mutations"]
        CHECKPOINT["save_population_checkpoint()"]
        LOGGERS["init_loggers()"]
        RUN_EVO["run_selection_and_mutation()"]
    end

    subgraph "Algorithm Integration"
        POP["Population of Agents"]
        ALGO_INTERFACE["Algorithm.learn()"]
        ALGO_TEST["Algorithm.test()"]
    end

    subgraph "Data Management"
        ENV["Environment Interface"]
        MEMORY["ReplayBuffer"]
        SAMPLER["Sampler"]
        DATASET["ReplayDataset"]
    end

    TRAIN_ON --> SELECTION_STRATEGY
    TRAIN_OFF --> SELECTION_STRATEGY
    TRAIN_OFFLINE --> SELECTION_STRATEGY
    TRAIN_MA_ON --> SELECTION_STRATEGY
    TRAIN_MA_OFF --> SELECTION_STRATEGY
    TRAIN_LLM_ROLLOUT --> SELECTION_STRATEGY
    TRAIN_LLM_DATASET --> SELECTION_STRATEGY
    TRAIN_BANDITS --> SELECTION_STRATEGY

    TRAIN_ON --> MUTATIONS
    TRAIN_OFF --> MUTATIONS
    TRAIN_OFFLINE --> MUTATIONS
    TRAIN_MA_ON --> MUTATIONS
    TRAIN_MA_OFF --> MUTATIONS
    TRAIN_LLM_ROLLOUT --> MUTATIONS
    TRAIN_LLM_DATASET --> MUTATIONS
    TRAIN_BANDITS --> MUTATIONS

    SELECTION_STRATEGY --> RUN_EVO
    MUTATIONS --> RUN_EVO

    TRAIN_ON --> POP
    TRAIN_OFF --> POP
    TRAIN_OFFLINE --> POP
    TRAIN_MA_ON --> POP
    TRAIN_MA_OFF --> POP
    TRAIN_LLM_ROLLOUT --> POP
    TRAIN_LLM_DATASET --> POP
    TRAIN_BANDITS --> POP

    POP --> ALGO_INTERFACE
    POP --> ALGO_TEST

    TRAIN_OFF --> MEMORY
    TRAIN_OFFLINE --> MEMORY
    TRAIN_BANDITS --> MEMORY

    MEMORY --> SAMPLER
    SAMPLER --> DATASET

    TRAIN_ON --> ENV
    TRAIN_OFF --> ENV
    TRAIN_OFFLINE --> ENV
    TRAIN_MA_ON --> ENV
    TRAIN_MA_OFF --> ENV
    TRAIN_LLM_ROLLOUT --> ENV
    TRAIN_LLM_DATASET --> ENV
    TRAIN_BANDITS --> ENV

    TRAIN_ON --> CHECKPOINT
    TRAIN_OFF --> CHECKPOINT
    TRAIN_OFFLINE --> CHECKPOINT
    TRAIN_MA_ON --> CHECKPOINT
    TRAIN_MA_OFF --> CHECKPOINT
    TRAIN_LLM_ROLLOUT --> CHECKPOINT
    TRAIN_LLM_DATASET --> CHECKPOINT
    TRAIN_BANDITS --> CHECKPOINT

    TRAIN_ON --> LOGGERS
    TRAIN_OFF --> LOGGERS
    TRAIN_OFFLINE --> LOGGERS
    TRAIN_MA_ON --> LOGGERS
    TRAIN_MA_OFF --> LOGGERS
    TRAIN_LLM_ROLLOUT --> LOGGERS
    TRAIN_LLM_DATASET --> LOGGERS
    TRAIN_BANDITS --> LOGGERS
```

Sources:
- [agilerl/training/train_on_policy.py:41-69]()
- [agilerl/training/train_off_policy.py:37-48]()
- [agilerl/training/train_offline.py:30-40]()
- [agilerl/training/train_bandits.py:23-32]()
- [agilerl/utils/utils.py:25-28]()
- [docs/api/train.rst:28-50]()

### Training Function Interface

All training functions share a consistent interface that enables seamless integration with evolutionary hyperparameter optimization:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `env` | `gym.Env` | Training environment |
| `env_name` | `str` | Environment identifier |
| `algo` | `str` | Algorithm name |
| `pop` | `List[Algorithm]` | Population of agents |
| `max_steps` | `int` | Maximum training steps |
| `evo_steps` | `int` | Evolution frequency |
| `selection_strategy` | `SelectionStrategyProtocol` | Selection mechanism for evolution |
| `mutation` | `Mutations` | Mutation operators |
| `accelerator` | `Accelerator` | Distributed training support |

Sources:
- [agilerl/training/train_on_policy.py:41-69]()
- [agilerl/training/train_off_policy.py:123-155]()
- [agilerl/training/train_offline.py:67-98]()
- [agilerl/training/train_bandits.py:37-66]()

## Training Paradigm Implementation

### Training Loop Structure

Each training paradigm follows a consistent structure while adapting to specific requirements. The `train_on_policy` function, for example, iterates through steps, collects rollouts, learns from experiences, and periodically evaluates and evolves the population [agilerl/training/train_on_policy.py:199-314](). Similarly, `train_off_policy` manages experience replay and learning steps [agilerl/training/train_off_policy.py:235-511]().

```mermaid
graph TD
    START["Initialize Training"] --> SETUP["Setup Environment & Population"]
    SETUP --> PREMUT["Pre-training Mutation"]
    PREMUT --> LOOP_START["Training Loop Start"]

    LOOP_START --> POP_LOOP["For Each Agent in Population"]
    POP_LOOP --> COLLECT["Collect Experiences"]
    COLLECT --> LEARN["Agent.learn()"]
    LEARN --> NEXT_AGENT["Next Agent"]
    NEXT_AGENT --> POP_LOOP

    NEXT_AGENT --> EVAL["Evaluate Population"]
    EVAL --> FITNESS["Calculate Fitness Scores"]
    FITNESS --> TARGET_CHECK{"Target Reached?"}

    TARGET_CHECK -->|"Yes"| END["Training Complete"]
    TARGET_CHECK -->|"No"| EVO_CHECK{"Evolution Time?"}

    EVO_CHECK -->|"Yes"| SELECTION["selection_strategy.select()"]
    SELECTION --> MUTATE["mutation.mutation()"]
    MUTATE --> CHECKPOINT["Save Checkpoints"]

    EVO_CHECK -->|"No"| CHECKPOINT
    CHECKPOINT --> LOOP_START
```

Sources:
- [agilerl/training/train_on_policy.py:199-314]()
- [agilerl/training/train_off_policy.py:235-511]()
- [agilerl/training/train_offline.py:245-345]()
- [agilerl/training/train_bandits.py:170-319]()

### Experience Collection Patterns

Different paradigms handle experience collection distinctly:

```mermaid
graph LR
    subgraph "On-Policy Pattern"
        ON_ENV["env.step()"] --> ON_BATCH["Collect Rollouts (collect_rollouts)"]
        ON_BATCH --> ON_LEARN["Immediate Learning (agent.learn())"]
    end

    subgraph "Off-Policy Pattern"
        OFF_ENV["env.step()"] --> OFF_BUFFER["ReplayBuffer.add()"]
        OFF_BUFFER --> OFF_SAMPLE["Sampler.sample()"]
        OFF_SAMPLE --> OFF_LEARN["Deferred Learning (agent.learn())"]
    end

    subgraph "Offline Pattern"
        DATASET["Static Dataset (HDF5/Minari)"] --> PRE_FILL["Pre-fill ReplayBuffer (load_offline_transitions)"]
        PRE_FILL --> OFFLINE_SAMPLE["Sampler.sample()"]
        OFFLINE_SAMPLE --> OFFLINE_LEARN["Learning Only (agent.learn())"]
    end

    subgraph "Bandit Pattern"
        BANDIT_CONTEXT["Context"] --> BANDIT_ACTION["Action Selection"]
        BANDIT_ACTION --> BANDIT_REWARD["Immediate Reward"]
        BANDIT_REWARD --> BANDIT_BUFFER["ReplayBuffer.add()"]
        BANDIT_BUFFER --> BANDIT_LEARN["Learn from Buffer (agent.learn())"]
    end
```

Sources:
- [agilerl/training/train_on_policy.py:212-296]()
- [agilerl/training/train_off_policy.py:255-408]()
- [agilerl/training/train_offline.py:45-65]()
- [agilerl/training/train_offline.py:173-207]()
- [agilerl/training/train_bandits.py:208-239]()

## Integration with Evolutionary Components

### Population Management Flow

The training framework integrates evolutionary hyperparameter optimization through a standardized flow. The `create_population_from_spec` utility function initializes the population [tests/test_train/test_trainer.py:70](), and `run_selection_and_mutation` orchestrates the evolutionary steps [agilerl/utils/utils.py:25-28]().

```mermaid
graph TD
    INIT_POP["create_population_from_spec()"] --> TRAIN_CYCLE["Training Cycle"]

    TRAIN_CYCLE --> AGENT_LOOP["For Each Agent"]
    AGENT_LOOP --> EXPERIENCE["Collect Experiences"]
    EXPERIENCE --> AGENT_LEARN["agent.learn()"]
    AGENT_LEARN --> NEXT["Next Agent"]
    NEXT --> AGENT_LOOP

    NEXT --> EVAL_POP["Evaluate Population"]
    EVAL_POP --> RUN_EVO["run_selection_and_mutation()"]
    RUN_EVO --> SELECTION_STRATEGY["SelectionStrategyProtocol.select()"]
    SELECTION_STRATEGY --> MUTATION_OP["Mutations.mutation()"]

    MUTATION_OP --> NEW_POP["Updated Population"]
    NEW_POP --> SAVE_ELITE["save_elite()"]
    SAVE_ELITE --> TRAIN_CYCLE

    subgraph "Mutation Types Applied"
        ARCH_MUT["Architecture Mutation"]
        PARAM_MUT["Parameter Mutation"]
        HP_MUT["Hyperparameter Mutation"]
        ACT_MUT["Activation Mutation"]
        NO_MUT["No Mutation"]
    end

    MUTATION_OP --> ARCH_MUT
    MUTATION_OP --> PARAM_MUT
    MUTATION_OP --> HP_MUT
    MUTATION_OP --> ACT_MUT
    MUTATION_OP --> NO_MUT
```

Sources:
- [agilerl/training/train_on_policy.py:314]()
- [agilerl/training/train_off_policy.py:511]()
- [agilerl/utils/utils.py:25-28]()
- [tests/test_train/test_trainer.py:70]()

### Distributed Training Integration

The framework supports distributed training through `HuggingFace Accelerate`. The `Accelerator` object is passed to the training functions [agilerl/training/train_on_policy.py:65](), which then use it to prepare models and data loaders for distributed execution. Logging is also handled in a distributed-aware manner using `DistributeCombineLogs` [agilerl/utils/log_utils.py:16-20]().

```mermaid
graph TB
    ACCELERATOR["Accelerator()"] --> PREPARE["accelerator.prepare()"]
    PREPARE --> DIST_DATA["Distributed DataLoader"]
    PREPARE --> DIST_MODEL["Distributed Models"]

    DIST_DATA --> SAMPLER_DIST["Sampler(distributed=True)"]
    DIST_MODEL --> AGENT_TRAIN["Distributed Agent Training"]

    AGENT_TRAIN --> SYNC1["accelerator.wait_for_everyone()"]
    SYNC1 --> MAIN_PROCESS["accelerator.is_main_process"]

    MAIN_PROCESS -->|"True"| EVOLUTION["Selection & Mutation"]
    MAIN_PROCESS -->|"False"| WAIT["Wait for Evolution"]

    EVOLUTION --> SAVE_MODELS["Save Population"]
    WAIT --> LOAD_MODELS["Load Population"]

    SAVE_MODELS --> SYNC2["accelerator.wait_for_everyone()"]
    LOAD_MODELS --> SYNC2
    SYNC2 --> AGENT_TRAIN
```

Sources:
- [agilerl/training/train_on_policy.py:65]()
- [agilerl/training/train_off_policy.py:152]()
- [agilerl/training/train_offline.py:95]()
- [agilerl/utils/log_utils.py:16-20]()

## Monitoring and Checkpointing

### Logging Integration

The framework provides comprehensive logging through Weights & Biases and TensorBoard, initialized via `init_loggers` [agilerl/utils/utils.py:26](). The `DistributeCombineLogs` class handles log accumulation and gathering in distributed environments [agilerl/utils/log_utils.py:16-20]().

| Metric Category | Tracked Values |
|-----------------|----------------|
| Training Progress | `global_step`, `fps`, `train/mean_score` |
| Evaluation | `eval/mean_fitness`, `eval/best_fitness` |
| Population Stats | Individual agent losses, entropy values |
| Evolution | Agent indices, mutation types, step counts |

Sources:
- [agilerl/training/train_on_policy.py:314]()
- [agilerl/training/train_off_policy.py:448-507]()
- [agilerl/utils/utils.py:26]()
- [agilerl/utils/log_utils.py:16-20]()

### Checkpoint Management

Checkpoints are managed by the `save_population_checkpoint` function [agilerl/utils/utils.py:28](), which can save the entire population at specified intervals. The `overwrite_checkpoints` and `save_elite` parameters control the behavior of checkpointing [agilerl/training/train_on_policy.py:58-60]().

```mermaid
graph LR
    CHECKPOINT_FREQ["checkpoint"] --> CHECK_TIME{"Checkpoint Time?"}
    CHECK_TIME -->|"Yes"| SAVE_POP["save_population_checkpoint()"]
    SAVE_POP --> OVERWRITE_CHECK{"overwrite_checkpoints?"}

    OVERWRITE_CHECK -->|"True"| OVERWRITE["Overwrite Previous"]
    OVERWRITE_CHECK -->|"False"| TIMESTAMP["Add Timestamp"]

    OVERWRITE --> SAVED["Checkpoint Saved"]
    TIMESTAMP --> SAVED

    ELITE_FLAG["save_elite"] --> ELITE_CHECK{"Save Elite?"}
    ELITE_CHECK -->|"True"| ELITE_SAVE["Save Best Agent"]
    ELITE_CHECK -->|"False"| CONTINUE["Continue Training"]

    ELITE_SAVE --> ELITE_PATH["elite_path"]
```

Sources:
- [agilerl/training/train_on_policy.py:314]()
- [agilerl/training/train_off_policy.py:511]()
- [agilerl/utils/utils.py:28]()
- [agilerl/training/train_on_policy.py:58-60]()

---

