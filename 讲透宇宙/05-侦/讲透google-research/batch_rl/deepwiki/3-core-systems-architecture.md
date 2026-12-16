<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/batch_rl · page 3 Core Systems Architecture · fetched 2026-11-24 -->

# Core Systems Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [batch_rl/baselines/train.py](batch_rl/baselines/train.py)
- [batch_rl/fixed_replay/train.py](batch_rl/fixed_replay/train.py)
- [online/train.py](online/train.py)

</details>



## Purpose and Scope

This document provides an architectural overview of the three main operational pipelines in the batch_rl repository and how they interoperate. These pipelines enable the complete lifecycle of offline reinforcement learning research: collecting experience data, training agents on fixed datasets, and comparing with online baselines.

For detailed information about individual pipelines, see:
- Data collection specifics: [Data Collection Pipeline](#3.1)
- Offline training specifics: [Offline Training Pipeline](#3.2)
- Online training specifics: [Online Training Pipeline](#3.3)

For replay buffer implementations, see [Replay Buffer Infrastructure](#5).
For agent implementations, see [Agent Implementations](#6).

---

## Three Operational Modes

The batch_rl system supports three distinct operational modes, each with its own entry point, runner, and agent types:

| Mode | Entry Point | Runner | Primary Use Case |
|------|-------------|--------|------------------|
| **Data Collection** | `batch_rl/baselines/train.py` | `LoggedRunner` | Collecting replay datasets by running logged agents |
| **Offline Training** | `batch_rl/fixed_replay/train.py` | `FixedReplayRunner` | Training agents on pre-collected fixed replay data |
| **Online Training** | `online/train.py` | `Runner` (Dopamine) | Traditional online RL with live environment interaction |

All three modes share common infrastructure components (network architectures, environment interfaces, configuration system) while using specialized agents and replay buffers appropriate to their operational requirements.

**Sources:** [README.md:1-247](), [batch_rl/baselines/train.py:1-85](), [batch_rl/fixed_replay/train.py:1-95](), [online/train.py:1-86]()

---

## System Architecture Overview

```mermaid
graph TB
    subgraph DataCollection["Data Collection Mode"]
        BT["batch_rl/baselines/train.py<br/>main()"]
        BCA["create_agent()<br/>Returns LoggedDQNAgent<br/>or LoggedQuantileAgent"]
        LR["LoggedRunner<br/>(run_experiment.py)"]
        LA["Logged Agents<br/>LoggedDQNAgent<br/>LoggedQuantileAgent<br/>RandomAgent"]
        LRB["LoggedReplayBuffer<br/>OutOfGraphLoggedReplayBuffer"]
        
        BT -->|"calls"| BCA
        BCA -->|"instantiates"| LA
        BT -->|"creates"| LR
        LR -->|"orchestrates"| LA
        LA -->|"uses"| LRB
        LRB -->|"saves periodically"| DISK["Replay Logs<br/>replay_logs/ directory<br/>$checkpoint_*.gz files"]
    end
    
    subgraph OfflineTraining["Offline Training Mode"]
        DISK -->|"loads from"| FRB["FixedReplayBuffer<br/>_load_buffer_from_file()"]
        FT["batch_rl/fixed_replay/train.py<br/>main()"]
        FCA["create_agent()<br/>Returns FixedReplayDQNAgent<br/>FixedReplayRainbowAgent<br/>FixedReplayQuantileAgent<br/>FixedReplayMultiHeadDQNAgent"]
        FRU["FixedReplayRunner<br/>(run_experiment.py)"]
        FA["Fixed Replay Agents<br/>FixedReplayDQNAgent<br/>FixedReplayRainbowAgent<br/>FixedReplayQuantileAgent<br/>FixedReplayMultiHeadDQNAgent"]
        
        FT -->|"calls"| FCA
        FCA -->|"instantiates"| FA
        FT -->|"creates"| FRU
        FRU -->|"orchestrates"| FA
        FA -->|"samples from"| FRB
    end
    
    subgraph OnlineTraining["Online Training Mode"]
        OT["online/train.py<br/>main()"]
        OCA["create_agent()<br/>Returns DQNAgent<br/>RainbowAgent<br/>QuantileAgent<br/>MultiNetworkDQNAgent"]
        OR["Runner<br/>(Dopamine framework)"]
        OA["Online Agents<br/>DQNAgent<br/>RainbowAgent<br/>QuantileAgent<br/>MultiNetworkDQNAgent"]
        ORB["Standard Replay Buffers<br/>OutOfGraphReplayBuffer"]
        
        OT -->|"calls"| OCA
        OCA -->|"instantiates"| OA
        OT -->|"creates"| OR
        OR -->|"orchestrates"| OA
        OA -->|"uses"| ORB
    end
    
    subgraph SharedInfra["Shared Infrastructure"]
        ENV["atari_lib.create_atari_environment()"]
        NET["atari_helpers.py<br/>NatureDQNNetwork<br/>QuantileNetwork<br/>MultiHeadQNetwork<br/>MulitNetworkQNetwork"]
        GIN["Gin Configuration Files<br/>*.gin files in configs/"]
        
        LA -.->|"uses"| NET
        FA -.->|"uses"| NET
        OA -.->|"uses"| NET
        
        LR -.->|"interacts with"| ENV
        FRU -.->|"evaluates on"| ENV
        OR -.->|"interacts with"| ENV
        
        BT -.->|"loads"| GIN
        FT -.->|"loads"| GIN
        OT -.->|"loads"| GIN
    end
```

**System Architecture Overview**
This diagram shows the three operational modes with their concrete code entities. Each mode follows the same pattern: an entry point `train.py` calls a `create_agent()` factory function, instantiates a Runner subclass, and orchestrates training. The key difference is in the agent and buffer types: Data Collection uses `LoggedAgent` + `LoggedReplayBuffer` to write data to disk, Offline Training uses `FixedReplayAgent` + `FixedReplayBuffer` to read from disk, and Online Training uses standard Dopamine agents with in-memory buffers. All modes share network architectures, environments, and configuration infrastructure.

**Sources:** [batch_rl/baselines/train.py:44-85](), [batch_rl/fixed_replay/train.py:50-95](), [online/train.py:48-86]()

---

## Entry Point Pattern

All three modes follow a consistent entry point pattern in their respective `train.py` files:

```python
# Pattern used by all three train.py entry points
def main(unused_argv):
    tf.logging.set_verbosity(tf.logging.INFO)
    run_experiment.load_gin_configs(FLAGS.gin_files, FLAGS.gin_bindings)
    
    # Mode-specific setup (e.g., replay_log_dir, replay_data_dir)
    create_agent_fn = functools.partial(create_agent, ...)
    
    # Create appropriate runner
    runner = SomeRunner(FLAGS.base_dir, create_agent_fn)
    runner.run_experiment()
```

### Entry Point Comparison

| Pipeline | File | Gin Loading Function | Runner Class |
|----------|------|---------------------|--------------|
| Data Collection | `batch_rl/baselines/train.py` | `dopamine.discrete_domains.run_experiment.load_gin_configs` | `LoggedRunner` |
| Offline Training | `batch_rl/fixed_replay/train.py` | `dopamine.discrete_domains.run_experiment.load_gin_configs` | `FixedReplayRunner` |
| Online Training | `online/train.py` | `dopamine.discrete_domains.run_experiment.load_gin_configs` | `Runner` (from Dopamine) |

**Sources:** [batch_rl/baselines/train.py:70-80](), [batch_rl/fixed_replay/train.py:81-89](), [online/train.py:76-81]()

---

## Agent Factory Pattern

Each mode implements a `create_agent()` factory function that instantiates the appropriate agent type based on command-line flags:

```mermaid
graph TB
    subgraph BaselineFactory["batch_rl/baselines/train.py::create_agent()"]
        BCF_Input["Input: sess, environment,<br/>replay_log_dir, summary_writer"]
        BCF_Check{"FLAGS.agent_name"}
        BCF_DQN["LoggedDQNAgent<br/>(baselines/agents/dqn_agent.py)"]
        BCF_Q["LoggedQuantileAgent<br/>(baselines/agents/quantile_agent.py)"]
        BCF_R["RandomAgent<br/>(baselines/agents/random_agent.py)"]
        
        BCF_Input --> BCF_Check
        BCF_Check -->|"'dqn'"| BCF_DQN
        BCF_Check -->|"'quantile'"| BCF_Q
        BCF_Check -->|"'random'"| BCF_R
    end
    
    subgraph FixedFactory["batch_rl/fixed_replay/train.py::create_agent()"]
        FCF_Input["Input: sess, environment,<br/>replay_data_dir, summary_writer"]
        FCF_Check{"FLAGS.agent_name"}
        FCF_DQN["FixedReplayDQNAgent<br/>(fixed_replay/agents/dqn_agent.py)"]
        FCF_C51["FixedReplayRainbowAgent<br/>(fixed_replay/agents/rainbow_agent.py)"]
        FCF_Q["FixedReplayQuantileAgent<br/>(fixed_replay/agents/quantile_agent.py)"]
        FCF_MH["FixedReplayMultiHeadDQNAgent<br/>(fixed_replay/agents/multi_head_dqn_agent.py)"]
        
        FCF_Input --> FCF_Check
        FCF_Check -->|"'dqn'"| FCF_DQN
        FCF_Check -->|"'c51'"| FCF_C51
        FCF_Check -->|"'quantile'"| FCF_Q
        FCF_Check -->|"'multi_head_dqn'"| FCF_MH
    end
    
    subgraph OnlineFactory["online/train.py::create_agent()"]
        OCF_Input["Input: sess, environment,<br/>summary_writer"]
        OCF_Check{"FLAGS.agent_name"}
        OCF_DQN["DQNAgent<br/>(dopamine.agents.dqn)"]
        OCF_C51["RainbowAgent<br/>(dopamine.agents.rainbow)"]
        OCF_Q["QuantileAgent<br/>(multi_head/quantile_agent.py)"]
        OCF_REM["MultiNetworkDQNAgent<br/>(multi_head/multi_network_dqn_agent.py)"]
        
        OCF_Input --> OCF_Check
        OCF_Check -->|"'dqn'"| OCF_DQN
        OCF_Check -->|"'c51'"| OCF_C51
        OCF_Check -->|"'quantile'"| OCF_Q
        OCF_Check -->|"'rem'"| OCF_REM
    end
```

**Agent Factory Pattern**
Each mode's `create_agent()` function maps the `--agent_name` command-line flag to the appropriate agent class. The Data Collection mode supports logging variants (`LoggedDQNAgent`, `LoggedQuantileAgent`) plus a `RandomAgent` for baseline data collection. The Offline Training mode supports fixed replay variants designed for batch RL. The Online Training mode uses standard Dopamine agents or batch_rl's multi-network variants for online RL experiments.

**Sources:** [batch_rl/baselines/train.py:44-68](), [batch_rl/fixed_replay/train.py:50-77](), [online/train.py:48-74]()

---

## Runner Orchestration

```mermaid
graph LR
    subgraph RunnerTypes["Runner Class Hierarchy"]
        DR["Dopamine Runner<br/>(base class)"]
        LR["LoggedRunner<br/>baselines/run_experiment.py"]
        FRR["FixedReplayRunner<br/>fixed_replay/run_experiment.py"]
        
        DR -.->|"extends"| LR
        DR -.->|"extends"| FRR
    end
    
    subgraph RunnerLifecycle["Runner Lifecycle"]
        Init["__init__()<br/>- base_dir<br/>- create_agent_fn"]
        RunExp["run_experiment()<br/>Orchestrates training"]
        RunOne["_run_one_iteration()<br/>Single iteration"]
        RunTrain["_run_train_phase()"]
        RunEval["_run_eval_phase()"]
        
        Init --> RunExp
        RunExp -->|"loop"| RunOne
        RunOne --> RunTrain
        RunOne --> RunEval
    end
    
    subgraph SpecializedBehavior["Mode-Specific Behavior"]
        LR_Behavior["LoggedRunner:<br/>- Periodically saves replay data<br/>- Uses LoggedReplayBuffer"]
        FRR_Behavior["FixedReplayRunner:<br/>- Loads data at start<br/>- No environment interaction<br/>- Uses FixedReplayBuffer"]
        DR_Behavior["Dopamine Runner:<br/>- Standard online RL<br/>- Environment interaction<br/>- Standard replay buffer"]
        
        LR -.-> LR_Behavior
        FRR -.-> FRR_Behavior
        DR -.-> DR_Behavior
    end
```

**Runner Orchestration**
All runners inherit from Dopamine's base `Runner` class and follow its lifecycle pattern: initialization with a base directory and agent factory, then `run_experiment()` which loops through iterations of training and evaluation phases. `LoggedRunner` extends this to periodically save replay data during training. `FixedReplayRunner` modifies the pattern to skip environment interaction during training and only evaluate on the environment to measure performance.

**Sources:** [batch_rl/baselines/run_experiment.py](), [batch_rl/fixed_replay/run_experiment.py]()

---

## Data Flow Between Pipelines

The three pipelines form a data processing sequence where output from one becomes input to another:

```mermaid
graph LR
    subgraph Stage1["Stage 1: Data Collection"]
        S1_Start["Start:<br/>Random initialization"]
        S1_Agent["LoggedDQNAgent<br/>or LoggedQuantileAgent"]
        S1_Buffer["OutOfGraphLoggedReplayBuffer"]
        S1_Save["Periodic save to disk<br/>when buffer full"]
        S1_Output["Output:<br/>replay_logs/"]
        
        S1_Start --> S1_Agent
        S1_Agent --> S1_Buffer
        S1_Buffer --> S1_Save
        S1_Save --> S1_Output
    end
    
    subgraph Stage2["Stage 2: Offline Training"]
        S2_Input["Input:<br/>replay_logs/"]
        S2_Load["FixedReplayBuffer<br/>loads all checkpoints"]
        S2_Agent["FixedReplayDQNAgent<br/>or other fixed variants"]
        S2_Train["Training without<br/>environment interaction"]
        S2_Output["Output:<br/>Trained model checkpoints"]
        
        S2_Input --> S2_Load
        S2_Load --> S2_Agent
        S2_Agent --> S2_Train
        S2_Train --> S2_Output
    end
    
    subgraph Stage3["Stage 3: Evaluation/Comparison"]
        S3_Online["Online Training<br/>(for comparison)"]
        S3_Offline["Offline Models<br/>(from Stage 2)"]
        S3_Compare["Performance Comparison<br/>on Atari benchmarks"]
        
        S3_Online --> S3_Compare
        S3_Offline --> S3_Compare
    end
    
    S1_Output --> S2_Input
    S2_Output --> S3_Offline
    
    style S1_Output fill:#f9f9f9
    style S2_Input fill:#f9f9f9
```

**Data Flow Across Pipelines**
The typical research workflow starts with Data Collection (Stage 1), where logged agents save experiences to disk in the `replay_logs/` directory. These logs serve as input to Offline Training (Stage 2), where `FixedReplayBuffer` loads all checkpoints and trains agents without environment interaction. Finally, trained models are evaluated and compared against online baselines (Stage 3). This unidirectional flow enables reproducible offline RL research.

**Sources:** [README.md:44-74](), [batch_rl/baselines/train.py:74-79](), [batch_rl/fixed_replay/train.py:84-88]()

---

## Configuration System Integration

All three pipelines use Gin for configuration management, with mode-specific configuration directories:

| Pipeline | Config Directory | Example Configs | Gin Loading |
|----------|------------------|-----------------|-------------|
| Data Collection | `batch_rl/baselines/configs/` | `dqn.gin`, `quantile.gin` | [baselines/train.py:72]() |
| Offline Training | `batch_rl/fixed_replay/configs/` | `dqn.gin`, `rem.gin`, `rainbow.gin` | [fixed_replay/train.py:83]() |
| Online Training | `online/configs/` | `dqn.gin`, `c51.gin`, `rem.gin` | [online/train.py:78]() |

### Configuration Loading Flow

```mermaid
graph TB
    CLI["Command Line:<br/>--gin_files, --gin_bindings"]
    LoadGin["run_experiment.load_gin_configs()"]
    GinRegistry["Gin Registry<br/>(global configuration state)"]
    
    CLI --> LoadGin
    LoadGin --> GinRegistry
    
    subgraph ConfiguredComponents["Components Read from Gin"]
        AgentParams["Agent Parameters:<br/>learning_rate, gamma,<br/>epsilon, update_period"]
        EnvParams["Environment Parameters:<br/>game_name, sticky_actions"]
        RunnerParams["Runner Parameters:<br/>num_iterations,<br/>training_steps"]
        BufferParams["Buffer Parameters:<br/>replay_capacity,<br/>update_horizon"]
    end
    
    GinRegistry -.->|"configures"| AgentParams
    GinRegistry -.->|"configures"| EnvParams
    GinRegistry -.->|"configures"| RunnerParams
    GinRegistry -.->|"configures"| BufferParams
    
    subgraph Instantiation["Component Instantiation"]
        CreateAgent["create_agent()"]
        CreateRunner["Runner creation"]
        CreateEnv["Environment creation"]
        
        AgentParams -.-> CreateAgent
        RunnerParams -.-> CreateRunner
        EnvParams -.-> CreateEnv
        BufferParams -.-> CreateAgent
    end
```

**Configuration System Integration**
All three pipelines call `run_experiment.load_gin_configs()` early in their `main()` function to load Gin configuration files. This populates a global Gin registry that components read from during instantiation. The `--gin_files` flag specifies configuration files, while `--gin_bindings` allows command-line overrides. This declarative approach separates hyperparameters from code, enabling reproducible experiments and easy hyperparameter sweeps.

**Sources:** [batch_rl/baselines/train.py:70-79](), [batch_rl/fixed_replay/train.py:81-88](), [online/train.py:76-81](), [README.md:207-210]()

---

## Command-Line Interface

Each pipeline exposes a consistent command-line interface:

### Data Collection

```bash
python -um batch_rl.baselines.train \
  --base_dir=/tmp/batch_rl \
  --agent_name=dqn \
  --gin_files='batch_rl/baselines/configs/dqn.gin'
```

Required flags: `--base_dir`

**Sources:** [batch_rl/baselines/train.py:70-84]()

### Offline Training

```bash
python -um batch_rl.fixed_replay.train \
  --base_dir=/tmp/batch_rl \
  --replay_dir=$DATA_DIR/Pong/1 \
  --agent_name=dqn \
  --gin_files='batch_rl/fixed_replay/configs/dqn.gin'
```

Required flags: `--base_dir`, `--replay_dir`

Optional flags: `--init_checkpoint_dir` (for loading pre-trained weights)

**Sources:** [batch_rl/fixed_replay/train.py:81-94](), [README.md:179-205]()

### Online Training

```bash
python -um online.train \
  --base_dir=/tmp/batch_rl \
  --agent_name=dqn \
  --gin_files='online/configs/dqn.gin'
```

Required flags: `--base_dir`

**Sources:** [online/train.py:76-85]()

---

## Summary

The batch_rl system provides three coordinated operational pipelines that share common infrastructure while serving distinct purposes:

1. **Data Collection** ([baselines/train.py:1-85]()): Uses `LoggedRunner` and logged agent variants to save experiences to disk via `OutOfGraphLoggedReplayBuffer`

2. **Offline Training** ([fixed_replay/train.py:1-95]()): Uses `FixedReplayRunner` and fixed replay agent variants to train on pre-collected data loaded by `FixedReplayBuffer`

3. **Online Training** ([online/train.py:1-86]()): Uses standard Dopamine `Runner` with online agents for traditional RL

All pipelines follow the same structural pattern (entry point → gin config → agent factory → runner → orchestration) and share network architectures ([atari_helpers.py]()), environment interfaces ([atari_lib]()), and configuration infrastructure. This modular design enables reproducible offline RL research and fair comparisons between batch and online methods.

**Sources:** [README.md:1-247](), [batch_rl/baselines/train.py:1-85](), [batch_rl/fixed_replay/train.py:1-95](), [online/train.py:1-86]()

---

