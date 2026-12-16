<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/DI-engine · page 6 Training Pipelines · fetched 2026-11-13 -->

# Training Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ding/entry/__init__.py](ding/entry/__init__.py)
- [ding/entry/serial_entry.py](ding/entry/serial_entry.py)
- [ding/entry/serial_entry_onpolicy.py](ding/entry/serial_entry_onpolicy.py)
- [ding/entry/tests/test_serial_entry.py](ding/entry/tests/test_serial_entry.py)
- [ding/entry/tests/test_serial_entry_algo.py](ding/entry/tests/test_serial_entry_algo.py)
- [ding/model/template/__init__.py](ding/model/template/__init__.py)
- [ding/policy/__init__.py](ding/policy/__init__.py)
- [ding/policy/command_mode_policy_instance.py](ding/policy/command_mode_policy_instance.py)
- [ding/reward_model/__init__.py](ding/reward_model/__init__.py)
- [ding/rl_utils/__init__.py](ding/rl_utils/__init__.py)
- [ding/worker/collector/battle_interaction_serial_evaluator.py](ding/worker/collector/battle_interaction_serial_evaluator.py)
- [ding/worker/collector/battle_sample_serial_collector.py](ding/worker/collector/battle_sample_serial_collector.py)
- [ding/worker/collector/interaction_serial_evaluator.py](ding/worker/collector/interaction_serial_evaluator.py)
- [ding/worker/collector/sample_serial_collector.py](ding/worker/collector/sample_serial_collector.py)
- [dizoo/atari/config/serial/pong/pong_dqn_ddp_config.py](dizoo/atari/config/serial/pong/pong_dqn_ddp_config.py)
- [dizoo/atari/config/serial/pong/pong_ppo_config.py](dizoo/atari/config/serial/pong/pong_ppo_config.py)
- [dizoo/atari/config/serial/pong/pong_ppo_ddp_config.py](dizoo/atari/config/serial/pong/pong_ppo_ddp_config.py)
- [dizoo/atari/example/atari_dqn_ddp.py](dizoo/atari/example/atari_dqn_ddp.py)
- [dizoo/atari/example/atari_ppo.py](dizoo/atari/example/atari_ppo.py)
- [dizoo/atari/example/atari_ppo_ddp.py](dizoo/atari/example/atari_ppo_ddp.py)
- [dizoo/classic_control/cartpole/config/cartpole_dqn_ddp_config.py](dizoo/classic_control/cartpole/config/cartpole_dqn_ddp_config.py)
- [dizoo/classic_control/cartpole/config/cartpole_ppo_ddp_config.py](dizoo/classic_control/cartpole/config/cartpole_ppo_ddp_config.py)

</details>



## Overview

Training Pipelines in DI-engine orchestrate the reinforcement learning (RL) training process by coordinating interactions between policies, environments, data collection, and learning components. They provide standardized workflows for different types of RL algorithms (off-policy, on-policy, offline, etc.) while abstracting away common implementation details.

This document focuses on the architecture and functionality of training pipelines within DI-engine. For information about specific policies, see [Policy System](#4), and for environment integration, see [Environment System](#3).

## Key Components

The training pipeline system consists of several key components that work together to implement the complete RL training loop:

```mermaid
flowchart TB
    subgraph "Training Pipeline Components"
        Commander["BaseSerialCommander"]
        Collector["SerialCollector"]
        Evaluator["InteractionSerialEvaluator"]
        Learner["BaseLearner"]
        Buffer["ReplayBuffer"]
        Policy["Policy(Command Mode)"]
        Env["EnvManager"]
    end

    Commander --> |"command"| Collector
    Commander --> |"command"| Evaluator
    Commander --> |"command"| Learner
    
    Collector --> |"collect data"| Buffer
    Buffer --> |"sample data"| Learner
    Collector <--> |"interact"| Env
    Evaluator <--> |"evaluate"| Env
    
    Learner --> |"update"| Policy
    Policy --> |"generate actions"| Collector
    Policy --> |"generate actions"| Evaluator
```

Sources: 
- [ding/entry/serial_entry.py:18-147](ding/entry/serial_entry.py)
- [ding/worker/collector/sample_serial_collector.py:15-226](ding/worker/collector/sample_serial_collector.py)
- [ding/worker/collector/interaction_serial_evaluator.py:13-184](ding/worker/collector/interaction_serial_evaluator.py)

### Component Descriptions

1. **Commander**: Coordinates the overall training process, providing commands to collectors, evaluators, and learners.

2. **Collector**: Interacts with environments to collect experience data by executing the current policy.

3. **Evaluator**: Periodically assesses policy performance in evaluation environments.

4. **Learner**: Updates the policy based on collected experience data.

5. **Replay Buffer**: Stores collected experiences for off-policy learning algorithms.

6. **Policy (Command Mode)**: RL algorithm implementation that generates actions and learns from experiences.

7. **Environment Manager**: Manages multiple environment instances for data collection and evaluation.

## Pipeline Types

DI-engine provides different types of pipelines tailored to specific RL paradigms:

### Serial Pipeline (Off-Policy)

The standard pipeline for off-policy algorithms (e.g., DQN, SAC, TD3) that use experience replay.

```mermaid
flowchart LR
    subgraph "Serial Pipeline (Off-Policy)"
        direction TB
        Start[("Start")]
        Config["Load Config"]
        Init["Initialize Components"]
        Loop["Main Loop"]
        End[("End")]
        
        subgraph "Main Loop"
            direction TB
            Command["Get Commander Settings"]
            Eval["Evaluate (if needed)"]
            Collect["Collect Experience"]
            Push["Push to Buffer"]
            Sample["Sample from Buffer"]
            Learn["Update Policy"]
            Check["Check Termination"]
        end
        
        Start --> Config --> Init --> Loop --> End
        Command --> Eval --> Collect --> Push --> Sample --> Learn --> Check
        Check -->|"continue"| Command
    end
```

Sources:
- [ding/entry/serial_entry.py:18-147](ding/entry/serial_entry.py)

### On-Policy Serial Pipeline

Specialized pipeline for on-policy algorithms (e.g., PPO, A2C) that learn directly from newly collected data.

```mermaid
flowchart LR
    subgraph "On-Policy Serial Pipeline"
        direction TB
        Start[("Start")]
        Config["Load Config"]
        Init["Initialize Components"]
        Loop["Main Loop"]
        End[("End")]
        
        subgraph "Main Loop"
            direction TB
            Command["Get Commander Settings"]
            Eval["Evaluate (if needed)"]
            Collect["Collect Experience"]
            Learn["Update Policy Directly"]
            Check["Check Termination"]
        end
        
        Start --> Config --> Init --> Loop --> End
        Command --> Eval --> Collect --> Learn --> Check
        Check -->|"continue"| Command
    end
```

Sources:
- [ding/entry/serial_entry_onpolicy.py:18-126](ding/entry/serial_entry_onpolicy.py)

### Offline Serial Pipeline

Pipeline for offline RL algorithms (e.g., CQL, TD3+BC) that learn from pre-collected datasets.

### Distributed Pipelines

Support for multi-GPU training using PyTorch's Distributed Data Parallel (DDP).

## Data Flow

The training pipeline orchestrates data flow between components during the reinforcement learning process:

```mermaid
sequenceDiagram
    participant Config as Configuration
    participant Env as Environment
    participant Policy as Policy
    participant Collector as Collector
    participant Buffer as Replay Buffer
    participant Learner as Learner
    participant Evaluator as Evaluator
    
    Config->>Env: Create & Configure
    Config->>Policy: Create & Configure
    Config->>Collector: Create & Configure
    Config->>Buffer: Create & Configure
    Config->>Learner: Create & Configure
    Config->>Evaluator: Create & Configure
    
    loop Main Training Loop
        Collector->>Env: Request observation
        Env->>Collector: Return observation
        Collector->>Policy: Forward observation
        Policy->>Collector: Return action
        Collector->>Env: Execute action
        Env->>Collector: Return next state, reward, done
        Collector->>Buffer: Store transition
        
        Buffer->>Learner: Sample batch
        Learner->>Policy: Update policy
        
        alt Evaluation Iteration
            Evaluator->>Env: Request observation
            Env->>Evaluator: Return observation
            Evaluator->>Policy: Forward observation
            Policy->>Evaluator: Return action
            Evaluator->>Env: Execute action
            Env->>Evaluator: Return next state, reward, done
        end
    end
```

Sources:
- [ding/entry/serial_entry.py:96-128](ding/entry/serial_entry.py)
- [ding/worker/collector/sample_serial_collector.py:224-324](ding/worker/collector/sample_serial_collector.py)
- [ding/worker/collector/interaction_serial_evaluator.py:184-322](ding/worker/collector/interaction_serial_evaluator.py)

## Command Mode Integration

Training pipelines in DI-engine use a command mode interface to standardize interactions with different policy types. This design allows the pipeline to work with various RL algorithms through a consistent interface.

```mermaid
classDiagram
    class BasePolicy {
        <<abstract>>
        +forward()
        +reset()
        +learn()
    }
    
    class CommandModePolicy {
        +collect_mode
        +eval_mode
        +learn_mode
        +_init_command()
        +_get_setting_collect()
        +_get_setting_learn()
        +_get_setting_eval()
    }
    
    class EpsCommandModePolicy {
        +epsilon_greedy
        +_init_command()
        +_get_setting_collect()
        +_get_setting_learn()
        +_get_setting_eval()
    }
    
    class DummyCommandModePolicy {
        +_init_command()
        +_get_setting_collect()
        +_get_setting_learn()
        +_get_setting_eval()
    }
    
    class AlgorithmPolicy {
        <<algorithm specific>>
        +forward()
        +process_transition()
        +get_train_sample()
        +learn()
    }
    
    class ConcreteCommandPolicy {
        <<registered policy>>
    }
    
    BasePolicy <|-- CommandModePolicy
    CommandModePolicy <|-- EpsCommandModePolicy
    CommandModePolicy <|-- DummyCommandModePolicy
    BasePolicy <|-- AlgorithmPolicy
    
    AlgorithmPolicy <|-- ConcreteCommandPolicy
    EpsCommandModePolicy <|-- ConcreteCommandPolicy
```

Sources:
- [ding/policy/command_mode_policy_instance.py:1-469](ding/policy/command_mode_policy_instance.py)
- [ding/entry/serial_entry.py:69-91](ding/entry/serial_entry.py)

## Pipeline Configuration and Usage

### Basic Configuration Structure

A typical pipeline configuration consists of environment settings, policy settings, and component-specific settings:

```python
config = dict(
    env=dict(
        collector_env_num=8,       # Number of collection environments
        evaluator_env_num=8,       # Number of evaluation environments
        n_evaluator_episode=8,     # Episodes per evaluation
        stop_value=20,             # Stopping criterion
        env_id='PongNoFrameskip-v4', # Environment ID
        frame_stack=4,             # Frame stacking for observations
    ),
    policy=dict(
        cuda=True,                 # Use GPU
        model=dict(...),           # Model architecture
        learn=dict(...),           # Learning parameters
        collect=dict(              # Collection parameters
            n_sample=3200,         # Samples per collection
            unroll_len=1,          # Trajectory unroll length
        ),
        eval=dict(...),            # Evaluation parameters
        other=dict(...),           # Additional parameters
    ),
)
```

Sources:
- [dizoo/atari/config/serial/pong/pong_ppo_config.py:3-52](dizoo/atari/config/serial/pong/pong_ppo_config.py)
- [dizoo/atari/config/serial/pong/pong_ppo_ddp_config.py:3-53](dizoo/atari/config/serial/pong/pong_ppo_ddp_config.py)

### Usage Example

Here's how to use the serial pipeline for training:

```python
from ding.entry import serial_pipeline
from your_config_file import main_config, create_config

# For off-policy algorithms (e.g., DQN, SAC)
serial_pipeline((main_config, create_config), seed=0)

# For on-policy algorithms (e.g., PPO, A2C)
from ding.entry import serial_pipeline_onpolicy
serial_pipeline_onpolicy((main_config, create_config), seed=0)
```

### Distributed Training

DI-engine supports distributed training using PyTorch DDP:

```python
from ding.utils import DDPContext
from ding.entry import serial_pipeline

with DDPContext():
    serial_pipeline((main_config, create_config), seed=0)
```

Sources:
- [dizoo/atari/config/serial/pong/pong_dqn_ddp_config.py:56-67](dizoo/atari/config/serial/pong/pong_dqn_ddp_config.py)
- [dizoo/atari/config/serial/pong/pong_ppo_ddp_config.py:66-76](dizoo/atari/config/serial/pong/pong_ppo_ddp_config.py)

## Collector and Evaluator Implementation

### Collector

The collector is responsible for gathering experience data through environment interactions:

| Collector Type | Description | Use Case |
|----------------|-------------|----------|
| `SampleSerialCollector` | Collects individual transitions | General off-policy algorithms |
| `EpisodeSerialCollector` | Collects complete episodes | Some on-policy algorithms |
| `BattleSampleSerialCollector` | Collects data from multi-agent environments | Multi-agent RL |

The collector's main operation is the `collect` method, which:
1. Gets observations from environments
2. Forwards observations to the policy to get actions
3. Executes actions in environments
4. Processes the resulting transitions
5. Returns collected data for training

Sources:
- [ding/worker/collector/sample_serial_collector.py:224-378](ding/worker/collector/sample_serial_collector.py)
- [ding/worker/collector/battle_sample_serial_collector.py:213-323](ding/worker/collector/battle_sample_serial_collector.py)

### Evaluator

The evaluator periodically assesses policy performance:

| Evaluator Type | Description | Use Case |
|----------------|-------------|----------|
| `InteractionSerialEvaluator` | Standard single-agent evaluator | Most RL tasks |
| `BattleInteractionSerialEvaluator` | Multi-agent evaluator | Multi-agent RL tasks |

The evaluator's main operation is the `eval` method, which:
1. Runs the policy for a specified number of episodes
2. Computes performance metrics
3. Logs results
4. Saves checkpoints of the best performing policy
5. Determines if the training should stop based on performance

Sources:
- [ding/worker/collector/interaction_serial_evaluator.py:184-325](ding/worker/collector/interaction_serial_evaluator.py)
- [ding/worker/collector/battle_interaction_serial_evaluator.py:171-277](ding/worker/collector/battle_interaction_serial_evaluator.py)

## Supported Algorithms

The pipeline system supports a wide range of reinforcement learning algorithms:

| Algorithm Type | Examples | Pipeline Type |
|----------------|----------|---------------|
| Value-Based | DQN, C51, QR-DQN, IQN, Rainbow | Serial Pipeline |
| Policy Gradient | PG, A2C | Serial Pipeline OnPolicy |
| Actor-Critic | PPO, IMPALA, ACER | Serial Pipeline OnPolicy |
| Off-Policy Actor-Critic | SAC, TD3, DDPG | Serial Pipeline |
| Multi-Agent | QMIX, WQMIX, COMA, ATOC | Serial Pipeline with specialized collectors/evaluators |
| Offline RL | CQL, TD3+BC, DT | Serial Pipeline Offline |

Sources:
- [ding/entry/tests/test_serial_entry.py:59-146](ding/entry/tests/test_serial_entry.py)
- [ding/entry/tests/test_serial_entry_algo.py:54-450](ding/entry/tests/test_serial_entry_algo.py)
- [ding/model/template/__init__.py:1-32](ding/model/template/__init__.py)
- [ding/policy/__init__.py:1-60](ding/policy/__init__.py)

## Conclusion

The Training Pipeline system in DI-engine provides a flexible and unified framework for implementing reinforcement learning algorithms. By standardizing the training workflow and component interactions, it allows researchers and practitioners to focus on algorithm development rather than infrastructure. The pipelines support a wide range of RL paradigms, from traditional off-policy and on-policy methods to offline RL and multi-agent systems, making DI-engine a versatile platform for reinforcement learning research and applications.

---

