<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/batch_rl · page 8 Configuration System · fetched 2026-11-24 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [batch_rl/baselines/train.py](batch_rl/baselines/train.py)
- [batch_rl/fixed_replay/train.py](batch_rl/fixed_replay/train.py)
- [online/configs/c51.gin](online/configs/c51.gin)
- [online/configs/dqn.gin](online/configs/dqn.gin)
- [online/configs/rem.gin](online/configs/rem.gin)
- [online/train.py](online/train.py)

</details>



## Purpose and Scope

This document covers the configuration system used throughout the batch_rl codebase. The system uses Google's Gin configuration framework to manage hyperparameters and experiment settings declaratively. This enables reproducible experiments and easy parameter sweeps without code modifications.

For information about specific agent parameters, see [Agent Implementations](#6). For replay buffer parameters, see [Replay Buffer Infrastructure](#5). For complete configuration file listings, see [Configuration Files Reference](#8.1).

---

## Overview of Gin Configuration Framework

The batch_rl codebase uses **Gin-config** (https://github.com/google/gin-config) as its configuration management system. Gin provides a declarative approach to configuring Python functions and classes through external files and command-line overrides.

### Key Benefits

| Feature | Description |
|---------|-------------|
| **Declarative Configuration** | Specify parameters in `.gin` files separate from code |
| **Type Safety** | Parameters are bound to function/class signatures, preventing typos |
| **Composition** | Import and extend base configurations |
| **Command-Line Overrides** | Override any parameter via `--gin_bindings` flag |
| **Reproducibility** | Complete experiment specification in a single configuration file |

**Sources:** All train.py files, .gin configuration files

---

## Configuration Loading Flow

All three training pipelines (data collection, offline training, online training) follow the same configuration loading pattern:

```mermaid
graph TB
    CLI["Command-Line Arguments<br/>--gin_files<br/>--gin_bindings<br/>--base_dir<br/>--agent_name"]
    
    MAIN["main() function<br/>(train.py)"]
    
    LOAD["load_gin_configs()<br/>dopamine.discrete_domains.run_experiment"]
    
    GINREG["Gin Registry<br/>Binds parameters to<br/>Python classes/functions"]
    
    CREATE["create_agent()<br/>Factory function"]
    
    AGENT["Agent Instance<br/>Parameters from Gin"]
    
    RUNNER["Runner Instance<br/>Parameters from Gin"]
    
    ENV["Environment Instance<br/>Parameters from Gin"]
    
    CLI --> MAIN
    MAIN --> LOAD
    LOAD --> GINREG
    GINREG --> CREATE
    CREATE --> AGENT
    GINREG --> RUNNER
    GINREG --> ENV
    
    MAIN --> CREATE
    MAIN --> RUNNER
    
    LOAD -.->|"reads"| GFILE[".gin files"]
    LOAD -.->|"applies"| GBIND["gin_bindings list"]
```

### Loading Process

The configuration loading process occurs in three stages:

**Stage 1: Command-Line Parsing**
- [online/train.py:33-43]() defines flags for `--gin_files`, `--gin_bindings`, `--agent_name`, and `--base_dir`
- [batch_rl/fixed_replay/train.py:41-46]() additionally defines `--replay_dir` and `--init_checkpoint_dir` for fixed replay
- [batch_rl/baselines/train.py:40-41]() uses standard flags for data collection

**Stage 2: Gin Configuration Loading**
- [online/train.py:78]() calls `run_experiment.load_gin_configs(FLAGS.gin_files, FLAGS.gin_bindings)`
- [batch_rl/fixed_replay/train.py:83]() and [batch_rl/baselines/train.py:72]() use the same pattern
- This function parses all `.gin` files and applies command-line overrides

**Stage 3: Instance Creation**
- Agent, runner, and environment instances are created after Gin configuration is loaded
- Gin automatically injects configured parameters into constructors via the `@gin.configurable` decorator
- [online/train.py:48-73](), [batch_rl/fixed_replay/train.py:50-76](), [batch_rl/baselines/train.py:44-67]()

**Sources:** online/train.py, batch_rl/fixed_replay/train.py, batch_rl/baselines/train.py

---

## Configuration File Structure

Configuration files use Gin's declarative syntax to bind parameters to Python classes and functions.

### Basic Syntax

```
# Import statements - make Python modules available to Gin
import dopamine.agents.dqn.dqn_agent
import dopamine.discrete_domains.atari_lib

# Parameter binding - ClassName.parameter = value
DQNAgent.gamma = 0.99
DQNAgent.update_period = 4
DQNAgent.epsilon_train = 0.01

# Scoped bindings - applies to specific function calls
create_agent.agent_name = 'dqn'

# Object references - use @ClassName() to pass object instances
DQNAgent.optimizer = @tf.train.RMSPropOptimizer()
tf.train.RMSPropOptimizer.learning_rate = 0.00025
```

### Configuration File Locations

```mermaid
graph TB
    subgraph "Online Training Configs"
        ODQN["online/configs/dqn.gin<br/>Standard DQN"]
        OC51["online/configs/c51.gin<br/>Distributional DQN (C51)"]
        OREM["online/configs/rem.gin<br/>Random Ensemble Mixture"]
        OQUANT["online/configs/quantile.gin<br/>Quantile Regression DQN"]
    end
    
    subgraph "Fixed Replay Configs"
        FRDQN["batch_rl/fixed_replay/configs/dqn.gin<br/>Offline DQN"]
        FRRAIN["batch_rl/fixed_replay/configs/rainbow.gin<br/>Offline Rainbow"]
        FRREM["batch_rl/fixed_replay/configs/rem.gin<br/>Offline REM"]
        FRMH["batch_rl/fixed_replay/configs/multi_head_dqn.gin<br/>Offline Multi-Head"]
    end
    
    subgraph "Baseline Configs"
        BDQN["batch_rl/baselines/configs/dqn.gin<br/>Data Collection DQN"]
        BQUANT["batch_rl/baselines/configs/quantile.gin<br/>Data Collection Quantile"]
    end
    
    TRAIN["train.py --gin_files"]
    
    TRAIN -.->|"--gin_files online/configs/dqn.gin"| ODQN
    TRAIN -.->|"--gin_files batch_rl/fixed_replay/configs/dqn.gin"| FRDQN
    TRAIN -.->|"--gin_files batch_rl/baselines/configs/dqn.gin"| BDQN
```

**Sources:** online/configs/, batch_rl/fixed_replay/configs/, batch_rl/baselines/configs/

---

## Configurable Components

The configuration system manages four primary component categories:

### Agent Parameters

Agent parameters control the learning algorithm and neural network training.

```mermaid
graph LR
    subgraph "DQN Agent Configuration"
        GAMMA["DQNAgent.gamma<br/>Discount factor"]
        UPDATE_HOR["DQNAgent.update_horizon<br/>n-step return"]
        MIN_REPLAY["DQNAgent.min_replay_history<br/>Replay warmup"]
        UPDATE_PER["DQNAgent.update_period<br/>Steps between updates"]
        TARGET_PER["DQNAgent.target_update_period<br/>Target network sync"]
        EPS_TRAIN["DQNAgent.epsilon_train<br/>Training exploration"]
        EPS_EVAL["DQNAgent.epsilon_eval<br/>Evaluation exploration"]
        EPS_DECAY["DQNAgent.epsilon_decay_period<br/>Epsilon annealing"]
        OPT["DQNAgent.optimizer<br/>@tf.train.RMSPropOptimizer()"]
        DEVICE["DQNAgent.tf_device<br/>'/gpu:0' or '/cpu:*'"]
    end
    
    subgraph "Optimizer Configuration"
        LR["tf.train.RMSPropOptimizer.learning_rate"]
        DECAY["tf.train.RMSPropOptimizer.decay"]
        MOM["tf.train.RMSPropOptimizer.momentum"]
        EPS["tf.train.RMSPropOptimizer.epsilon"]
    end
    
    OPT --> LR
    OPT --> DECAY
    OPT --> MOM
    OPT --> EPS
```

**Example: DQN Configuration** [online/configs/dqn.gin:8-23]()

| Parameter | Value | Description |
|-----------|-------|-------------|
| `gamma` | 0.99 | Discount factor for future rewards |
| `update_horizon` | 1 | Number of steps for n-step returns |
| `min_replay_history` | 20000 | Steps before training begins |
| `update_period` | 4 | Train every 4 agent steps |
| `target_update_period` | 8000 | Sync target network every 8000 steps |
| `epsilon_train` | 0.01 | ε-greedy exploration during training |
| `epsilon_eval` | 0.001 | ε-greedy exploration during evaluation |
| `epsilon_decay_period` | 250000 | Steps to decay epsilon |
| `tf_device` | '/gpu:0' | TensorFlow device placement |

**Example: REM Configuration** [online/configs/rem.gin:7-19]()

Additional parameters for multi-network agents:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `num_networks` | 4 | Number of Q-networks in ensemble |
| `transform_strategy` | 'STOCHASTIC' | Random convex combination (REM) |
| `use_deep_exploration` | True | Exploration based on ensemble variance |

**Sources:** online/configs/dqn.gin:8-23, online/configs/rem.gin:7-19, online/configs/c51.gin:10-22

---

### Environment Parameters

Environment parameters configure the Atari game and preprocessing.

```mermaid
graph TB
    subgraph "Environment Configuration"
        CREATE["atari_lib.create_atari_environment"]
        
        GAME["game_name<br/>'Pong', 'Breakout', etc."]
        STICKY["sticky_actions<br/>True/False"]
        
        CREATE --> GAME
        CREATE --> STICKY
    end
    
    subgraph "Common Settings"
        GAME_VAL["'Pong'<br/>Default game"]
        STICKY_VAL["True<br/>0.25 probability<br/>(Machado et al., 2017)"]
    end
    
    GAME -.-> GAME_VAL
    STICKY -.-> STICKY_VAL
```

**Example Configuration** [online/configs/dqn.gin:25-27]()

```
atari_lib.create_atari_environment.game_name = 'Pong'
atari_lib.create_atari_environment.sticky_actions = True
```

The `sticky_actions` parameter implements the "sticky action" variant from Machado et al. (2017), where actions repeat with 0.25 probability for more realistic stochasticity.

**Sources:** online/configs/dqn.gin:25-27, online/configs/c51.gin:27-29, online/configs/rem.gin:24-26

---

### Runner Parameters

Runner parameters control the training and evaluation schedule.

```mermaid
graph TB
    subgraph "Runner Configuration"
        RUNNER["Runner"]
        
        NUM_ITER["num_iterations<br/>Number of train/eval cycles"]
        TRAIN_STEPS["training_steps<br/>Steps per training iteration"]
        EVAL_STEPS["evaluation_steps<br/>Steps per evaluation"]
        MAX_STEPS["max_steps_per_episode<br/>Episode truncation"]
        
        RUNNER --> NUM_ITER
        RUNNER --> TRAIN_STEPS
        RUNNER --> EVAL_STEPS
        RUNNER --> MAX_STEPS
    end
    
    subgraph "Standard Values"
        ITER_VAL["200<br/>iterations"]
        TRAIN_VAL["250000<br/>agent steps"]
        EVAL_VAL["125000<br/>agent steps"]
        MAX_VAL["27000<br/>agent steps"]
    end
    
    NUM_ITER -.-> ITER_VAL
    TRAIN_STEPS -.-> TRAIN_VAL
    EVAL_STEPS -.-> EVAL_VAL
    MAX_STEPS -.-> MAX_VAL
```

**Example Configuration** [online/configs/dqn.gin:29-32]()

| Parameter | Value | Description |
|-----------|-------|-------------|
| `num_iterations` | 200 | Total training/evaluation cycles |
| `training_steps` | 250000 | Agent steps per training phase |
| `evaluation_steps` | 125000 | Agent steps per evaluation phase |
| `max_steps_per_episode` | 27000 | Maximum steps before episode truncation |

**Sources:** online/configs/dqn.gin:29-32, online/configs/c51.gin:31-34, online/configs/rem.gin:27-30

---

### Replay Buffer Parameters

Replay buffer parameters control memory capacity and batch sampling.

```mermaid
graph TB
    subgraph "Standard Replay Buffer"
        WRB["WrappedReplayBuffer"]
        
        CAP1["replay_capacity<br/>1000000"]
        BATCH1["batch_size<br/>32"]
        
        WRB --> CAP1
        WRB --> BATCH1
    end
    
    subgraph "Prioritized Replay Buffer"
        WPRB["WrappedPrioritizedReplayBuffer"]
        
        CAP2["replay_capacity<br/>1000000"]
        BATCH2["batch_size<br/>32"]
        
        WPRB --> CAP2
        WPRB --> BATCH2
    end
    
    subgraph "Usage"
        DQN["DQN, REM<br/>Use standard buffer"]
        C51["C51, Rainbow<br/>Use prioritized buffer"]
    end
    
    WRB -.-> DQN
    WPRB -.-> C51
```

**Example: Standard Buffer** [online/configs/dqn.gin:34-35]()

```
WrappedReplayBuffer.replay_capacity = 1000000
WrappedReplayBuffer.batch_size = 32
```

**Example: Prioritized Buffer** [online/configs/c51.gin:36-37]()

```
WrappedPrioritizedReplayBuffer.replay_capacity = 1000000
WrappedPrioritizedReplayBuffer.batch_size = 32
```

**Sources:** online/configs/dqn.gin:34-35, online/configs/c51.gin:36-37, online/configs/rem.gin:32-33

---

## Command-Line Overrides

Gin supports command-line overrides via the `--gin_bindings` flag, enabling parameter changes without modifying configuration files.

### Override Syntax

```bash
# Override a single parameter
python -um batch_rl.fixed_replay.train \
  --gin_files=batch_rl/fixed_replay/configs/dqn.gin \
  --gin_bindings="DQNAgent.gamma=0.95"

# Override multiple parameters
python -um batch_rl.fixed_replay.train \
  --gin_files=batch_rl/fixed_replay/configs/dqn.gin \
  --gin_bindings="DQNAgent.gamma=0.95" \
  --gin_bindings="DQNAgent.epsilon_train=0.05" \
  --gin_bindings="atari_lib.create_atari_environment.game_name='Breakout'"
```

### Priority Order

Configuration values are resolved in the following priority order (highest to lowest):

1. **Command-line bindings** (`--gin_bindings`)
2. **Configuration files** (`.gin` files, in order specified)
3. **Default values** (in Python function/class definitions)

```mermaid
graph TB
    subgraph "Configuration Resolution"
        DEF["Default Values<br/>@gin.configurable<br/>def func(param=default)"]
        
        GIN["Configuration Files<br/>.gin files<br/>func.param = value"]
        
        CLI["Command-Line Overrides<br/>--gin_bindings<br/>'func.param=override'"]
        
        FINAL["Final Parameter Value"]
        
        DEF -->|"Lowest priority"| FINAL
        GIN -->|"Medium priority"| FINAL
        CLI -->|"Highest priority"| FINAL
    end
    
    style CLI fill:#f9f9f9
    style FINAL fill:#f9f9f9
```

### Common Override Patterns

| Use Case | Command |
|----------|---------|
| Change game | `--gin_bindings="atari_lib.create_atari_environment.game_name='Breakout'"` |
| Adjust learning rate | `--gin_bindings="tf.train.AdamOptimizer.learning_rate=0.0001"` |
| Change discount factor | `--gin_bindings="DQNAgent.gamma=0.95"` |
| Modify batch size | `--gin_bindings="WrappedReplayBuffer.batch_size=64"` |
| Change exploration | `--gin_bindings="DQNAgent.epsilon_train=0.05"` |

**Sources:** All train.py files, Gin framework documentation

---

## Configuration Binding Flow

The following diagram shows how Gin bindings are applied to Python code:

```mermaid
graph TB
    subgraph "Python Code"
        DEC["@gin.configurable<br/>decorator"]
        
        CLASS["class DQNAgent:<br/>def __init__(self,<br/>  gamma=0.99,<br/>  epsilon_train=0.01,<br/>  optimizer=None)"]
        
        DEC --> CLASS
    end
    
    subgraph "Gin Configuration"
        GINFILE[".gin file:<br/>DQNAgent.gamma = 0.95<br/>DQNAgent.epsilon_train = 0.05<br/>DQNAgent.optimizer = @AdamOptimizer()"]
        
        GINBIND["--gin_bindings:<br/>'DQNAgent.gamma=0.90'"]
    end
    
    subgraph "Gin Registry"
        REG["Gin Parameter Registry"]
        
        GINFILE --> REG
        GINBIND --> REG
    end
    
    subgraph "Runtime"
        INST["DQNAgent() instantiation"]
        
        FINAL["gamma=0.90<br/>epsilon_train=0.05<br/>optimizer=AdamOptimizer()"]
    end
    
    CLASS -.->|"registered with"| REG
    REG --> INST
    INST --> FINAL
```

**Key Points:**

1. The `@gin.configurable` decorator registers classes/functions with Gin
2. `.gin` files and `--gin_bindings` populate the Gin parameter registry
3. When instances are created, Gin automatically injects configured parameters
4. Command-line bindings override file-based configurations

**Sources:** online/train.py:76-80, batch_rl/fixed_replay/train.py:81-88, batch_rl/baselines/train.py:70-79

---

## Multi-File Configuration Composition

Gin supports loading multiple configuration files, enabling configuration composition and reuse.

### Example: Base + Experiment Configuration

```bash
# Load base configuration, then override with experiment-specific config
python -um online.train \
  --gin_files=online/configs/base.gin \
  --gin_files=online/configs/dqn.gin \
  --base_dir=/tmp/experiments/dqn_pong
```

Files are processed in order, with later files overriding earlier ones.

### Example: Hyperparameter Sweep

```bash
# Sweep over different learning rates
for lr in 0.0001 0.00025 0.0005; do
  python -um online.train \
    --gin_files=online/configs/dqn.gin \
    --gin_bindings="tf.train.RMSPropOptimizer.learning_rate=$lr" \
    --base_dir=/tmp/sweep/dqn_lr_$lr
done
```

**Sources:** All train.py main() functions

---

## Agent Name Configuration

Each training script uses the `--agent_name` flag to select which agent to instantiate, while Gin configurations provide the agent's hyperparameters.

```mermaid
graph LR
    subgraph "Agent Selection"
        FLAG["--agent_name flag"]
        
        FACTORY["create_agent()<br/>factory function"]
        
        FLAG --> FACTORY
    end
    
    subgraph "Agent Mapping"
        DQN["'dqn'<br/>→ DQNAgent"]
        C51["'c51'<br/>→ RainbowAgent"]
        QUANT["'quantile'<br/>→ QuantileAgent"]
        REM["'rem'<br/>→ MultiNetworkDQNAgent"]
        
        FACTORY --> DQN
        FACTORY --> C51
        FACTORY --> QUANT
        FACTORY --> REM
    end
    
    subgraph "Gin Configuration"
        GINCONF["DQNAgent.gamma = 0.99<br/>DQNAgent.epsilon_train = 0.01<br/>..."]
        
        DQN -.->|"configured by"| GINCONF
    end
```

**Online Training Agent Names** [online/train.py:60-70]()

| `--agent_name` | Agent Class | Description |
|----------------|-------------|-------------|
| `'dqn'` | `dqn_agent.DQNAgent` | Standard DQN |
| `'c51'` | `rainbow_agent.RainbowAgent` | Distributional DQN (C51) |
| `'quantile'` | `quantile_agent.QuantileAgent` | Quantile Regression DQN |
| `'rem'` | `multi_network_dqn_agent.MultiNetworkDQNAgent` | Random Ensemble Mixture |

**Fixed Replay Agent Names** [batch_rl/fixed_replay/train.py:63-72]()

| `--agent_name` | Agent Class | Description |
|----------------|-------------|-------------|
| `'dqn'` | `dqn_agent.FixedReplayDQNAgent` | Offline DQN |
| `'c51'` | `rainbow_agent.FixedReplayRainbowAgent` | Offline C51 |
| `'quantile'` | `quantile_agent.FixedReplayQuantileAgent` | Offline Quantile |
| `'multi_head_dqn'` | `multi_head_dqn_agent.FixedReplayMultiHeadDQNAgent` | Offline Multi-Head |

**Baseline Agent Names** [batch_rl/baselines/train.py:57-64]()

| `--agent_name` | Agent Class | Description |
|----------------|-------------|-------------|
| `'dqn'` | `dqn_agent.LoggedDQNAgent` | Data collection DQN |
| `'quantile'` | `quantile_agent.LoggedQuantileAgent` | Data collection Quantile |
| `'random'` | `random_agent.RandomAgent` | Random policy baseline |

**Sources:** online/train.py:48-73, batch_rl/fixed_replay/train.py:50-76, batch_rl/baselines/train.py:44-67

---

## Complete Configuration Example

The following example demonstrates a complete training command with all configuration components:

```bash
python -um batch_rl.fixed_replay.train \
  --agent_name='dqn' \
  --gin_files='batch_rl/fixed_replay/configs/dqn.gin' \
  --gin_bindings='atari_lib.create_atari_environment.game_name="Breakout"' \
  --gin_bindings='DQNAgent.gamma=0.95' \
  --gin_bindings='FixedReplayDQNAgent.replay_capacity=500000' \
  --base_dir='/tmp/batch_rl/breakout/dqn' \
  --replay_dir='/path/to/replay_logs'
```

This command:
1. Selects the `FixedReplayDQNAgent` via `--agent_name='dqn'`
2. Loads base configuration from `batch_rl/fixed_replay/configs/dqn.gin`
3. Overrides the game to Breakout
4. Overrides the discount factor to 0.95
5. Overrides the replay capacity to 500,000
6. Saves results to `/tmp/batch_rl/breakout/dqn`
7. Loads replay data from `/path/to/replay_logs`

**Sources:** batch_rl/fixed_replay/train.py:81-94

---

## Summary

The configuration system provides a flexible, reproducible approach to experiment management through:

1. **Gin Framework Integration** - Declarative parameter binding to Python classes
2. **Hierarchical Configuration** - File-based configs with command-line overrides
3. **Component Coverage** - Configures agents, environments, runners, and buffers
4. **Composition Support** - Multiple configuration files can be composed
5. **Type Safety** - Parameters are validated against function signatures

For specific configuration file details and parameter listings, see [Configuration Files Reference](#8.1).

**Sources:** All train.py files, all .gin configuration files

---

