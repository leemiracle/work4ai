<!-- source: DeepWiki mcp.deepwiki.com · repo instadeepai/og-marl · page 5 Core Components · fetched 2026-12-07 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [og_marl/baselines/tf2_systems/networks.py](og_marl/baselines/tf2_systems/networks.py)
- [og_marl/baselines/tf2_systems/offline/configs/maddpg_cql.yaml](og_marl/baselines/tf2_systems/offline/configs/maddpg_cql.yaml)
- [og_marl/baselines/tf2_systems/online/base.py](og_marl/baselines/tf2_systems/online/base.py)
- [og_marl/baselines/tf2_systems/online/configs/maddpg.yaml](og_marl/baselines/tf2_systems/online/configs/maddpg.yaml)
- [og_marl/baselines/tf2_systems/online/iddpg.py](og_marl/baselines/tf2_systems/online/iddpg.py)
- [og_marl/baselines/tf2_systems/online/iql.py](og_marl/baselines/tf2_systems/online/iql.py)
- [og_marl/baselines/tf2_systems/online/maddpg.py](og_marl/baselines/tf2_systems/online/maddpg.py)
- [og_marl/baselines/tf2_systems/online/qmix.py](og_marl/baselines/tf2_systems/online/qmix.py)
- [og_marl/baselines/torch_systems/networks.py](og_marl/baselines/torch_systems/networks.py)
- [og_marl/baselines/torch_systems/offline/configs/iddpg_bc.yaml](og_marl/baselines/torch_systems/offline/configs/iddpg_bc.yaml)
- [og_marl/loggers.py](og_marl/loggers.py)
- [og_marl/replay_buffers.py](og_marl/replay_buffers.py)
- [og_marl/wrapped_environments/gymnasium_mamujoco.py](og_marl/wrapped_environments/gymnasium_mamujoco.py)

</details>



This page provides an overview of the shared infrastructure components used across all training systems in OG-MARL. These components form the foundation that enables consistent training workflows regardless of the underlying framework (TensorFlow 2, JAX, or PyTorch).

For detailed information on specific components, see:
- Replay buffer implementation and usage: [Replay Buffers](#5.1)
- Logging infrastructure and marl-eval format: [Logging System](#5.2)
- Framework-specific network architectures: [Neural Network Architectures](#5.3)

For information on the training systems that use these components, see [Training Systems](#4).

## Purpose and Scope

Core components provide framework-agnostic infrastructure for:

| Component | Purpose | Framework Dependency |
|-----------|---------|---------------------|
| **Replay Buffers** | Experience storage and sampling for training | Framework-agnostic (JAX-based) |
| **Logging System** | Experiment tracking and result reporting | Framework-agnostic |
| **Neural Networks** | Policy and critic architectures | Framework-specific implementations |

These components enable code reuse across training systems and provide consistent interfaces for common operations like experience replay, metric logging, and network construction.

## System Architecture

The following diagram shows how core components integrate with training systems:

```mermaid
graph TB
    subgraph "Training Systems Layer"
        TF2["TensorFlow 2 Systems<br/>(IDDPG, IQL, MADDPG, QMIX)"]
        JAX["JAX Systems<br/>(Oryx, BC, MAICQ)"]
        Torch["PyTorch Systems<br/>(IDDPG-BC, MADDPG-CQL)"]
    end
    
    subgraph "Core Components Layer"
        RB["FlashbaxReplayBuffer<br/>og_marl/replay_buffers.py"]
        BaseLog["BaseLogger"]
        TermLog["TerminalLogger"]
        WandbLog["WandbLogger"]
        JsonLog["JsonWriter"]
        
        BaseLog --> TermLog
        BaseLog --> WandbLog
        BaseLog --> JsonLog
    end
    
    subgraph "Framework-Specific Networks"
        TF2Net["TF2 Networks<br/>StateAndActionCritic<br/>StateAndJointActionCritic<br/>QMixer"]
        TorchNet["PyTorch Networks<br/>DeepRNN<br/>DeepRNNPolicy<br/>StateAndActionCritic"]
        JAXNet["JAX Networks<br/>(System-specific)"]
    end
    
    subgraph "External Dependencies"
        Flashbax["Flashbax Library<br/>JAX-native replay"]
        Vault["Vault Storage<br/>Dataset files"]
        Wandb["Weights & Biases API"]
    end
    
    TF2 --> RB
    JAX --> RB
    Torch --> RB
    
    TF2 --> BaseLog
    JAX --> BaseLog
    Torch --> BaseLog
    
    TF2 --> TF2Net
    Torch --> TorchNet
    JAX --> JAXNet
    
    RB --> Flashbax
    RB --> Vault
    WandbLog --> Wandb
    
    TermLog -.->|"writes to"| Console["Terminal Output"]
    JsonLog -.->|"writes to"| Files["JSON Files"]
```

Sources: [og_marl/replay_buffers.py:1-146](), [og_marl/loggers.py:1-184](), [og_marl/baselines/tf2_systems/networks.py:1-261](), [og_marl/baselines/torch_systems/networks.py:1-229]()

## Component Overview

### FlashbaxReplayBuffer

The `FlashbaxReplayBuffer` class provides a unified interface for experience storage and sampling across all training systems. It is implemented using the Flashbax library, which offers JAX-native, JIT-compiled replay buffer operations.

**Key Features:**

| Feature | Description | Code Reference |
|---------|-------------|----------------|
| JAX-native | Uses Flashbax trajectory buffer | [og_marl/replay_buffers.py:52-59]() |
| JIT-compiled | Sampling and addition are JIT-compiled | [og_marl/replay_buffers.py:61-62]() |
| Vault integration | Can populate from and write to Flashbax vaults | [og_marl/replay_buffers.py:120-146]() |
| Sequence sampling | Samples sequences of experiences for RNN training | [og_marl/replay_buffers.py:32-40]() |

### Logging System

The logging infrastructure supports multiple backends for experiment tracking and result reporting. All loggers inherit from `BaseLogger` and implement a common `write()` interface.

**Available Loggers:**

| Logger Class | Purpose | Output Format | Code Reference |
|--------------|---------|---------------|----------------|
| `TerminalLogger` | Console output for debugging | Human-readable text | [og_marl/loggers.py:33-52]() |
| `WandbLogger` | Cloud experiment tracking | Weights & Biases dashboard | [og_marl/loggers.py:54-86]() |
| `JsonWriter` | Standardized result reporting | marl-eval JSON format | [og_marl/loggers.py:88-184]() |

### Neural Network Architectures

Network architectures are implemented separately for each framework to leverage framework-specific optimizations and patterns. However, they share common design principles and interfaces.

**Network Types:**

- **Policy Networks**: Map observations to actions (discrete or continuous)
- **Critic Networks**: Estimate Q-values or state-action values
- **Mixer Networks**: Combine individual agent Q-values (QMIX)
- **Embedding Networks**: Process pixel observations (CNNs)

Sources: [og_marl/loggers.py:25-86](), [og_marl/replay_buffers.py:29-66]()

## Data Flow Architecture

The following diagram illustrates how data flows through core components during training:

```mermaid
flowchart TB
    subgraph "Environment Interaction"
        Env["Environment<br/>step()"]
        Obs["Observations"]
        Acts["Actions"]
        Rews["Rewards"]
        Terms["Terminals"]
    end
    
    subgraph "Replay Buffer Operations"
        AddFn["add()<br/>Adds timestep to buffer"]
        Buffer["FlashbaxReplayBuffer<br/>TrajectoryBufferState"]
        SampleFn["sample()<br/>JIT-compiled sampling"]
        Batch["Experience Batch<br/>(B, T, N, ...)"]
    end
    
    subgraph "Network Processing"
        Policy["Policy Network<br/>select_actions()"]
        Critic["Critic Network<br/>compute Q-values"]
        Loss["Loss Computation"]
    end
    
    subgraph "Training Updates"
        Gradients["Gradient Computation"]
        Optimizer["Optimizer.apply()"]
        TargetUpdate["Target Network Update"]
    end
    
    subgraph "Logging and Monitoring"
        Metrics["Training Metrics"]
        TermLog2["TerminalLogger"]
        WandbLog2["WandbLogger"]
        JsonLog2["JsonWriter"]
    end
    
    Env -->|"observations"| Policy
    Policy -->|"actions"| Env
    Env -->|"observations, actions, rewards, terminals, truncations, infos"| AddFn
    
    AddFn -->|"stores"| Buffer
    Buffer -->|"samples"| SampleFn
    SampleFn -->|"batch"| Batch
    
    Batch -->|"observations"| Policy
    Batch -->|"actions, states"| Critic
    Policy -->|"predicted actions"| Critic
    Critic -->|"Q-values"| Loss
    
    Loss --> Gradients
    Gradients --> Optimizer
    Optimizer -->|"updates"| Policy
    Optimizer -->|"updates"| Critic
    Optimizer --> TargetUpdate
    
    Loss -->|"metrics"| Metrics
    Metrics --> TermLog2
    Metrics --> WandbLog2
    Metrics --> JsonLog2
```

Sources: [og_marl/baselines/tf2_systems/online/base.py:85-172](), [og_marl/replay_buffers.py:67-119](), [og_marl/baselines/tf2_systems/online/iddpg.py:159-290]()

## Code Entity Mapping

The following diagram maps high-level concepts to specific code entities:

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        ReplayBuffer["Experience Replay"]
        Logging["Experiment Tracking"]
        Networks["Neural Networks"]
    end
    
    subgraph "Code Entities - Replay"
        RBClass["FlashbaxReplayBuffer"]
        AddMethod["add(observations, actions, rewards, ...)"]
        SampleMethod["sample() -> Experience"]
        PopulateMethod["populate_from_vault(source, env_name, ...)"]
        BufferState["TrajectoryBufferState"]
    end
    
    subgraph "Code Entities - Logging"
        BaseLogClass["BaseLogger"]
        WriteMethod["write(logs: Dict, force: bool)"]
        CloseMethod["close()"]
        TermClass["TerminalLogger"]
        WandbClass["WandbLogger"]
        JsonClass["JsonWriter"]
    end
    
    subgraph "Code Entities - Networks (TF2)"
        SACritic["StateAndActionCritic"]
        SJACritic["StateAndJointActionCritic"]
        QMix["QMixer"]
        CNN["CNNEmbeddingNetwork"]
    end
    
    subgraph "Code Entities - Networks (PyTorch)"
        DeepRNNClass["DeepRNN"]
        DeepRNNPol["DeepRNNPolicy"]
        TorchSACritic["StateAndActionCritic"]
        TorchSJACritic["StateAndJointActionCritic"]
    end
    
    ReplayBuffer --> RBClass
    RBClass --> AddMethod
    RBClass --> SampleMethod
    RBClass --> PopulateMethod
    RBClass --> BufferState
    
    Logging --> BaseLogClass
    BaseLogClass --> WriteMethod
    BaseLogClass --> CloseMethod
    BaseLogClass --> TermClass
    BaseLogClass --> WandbClass
    BaseLogClass --> JsonClass
    
    Networks --> SACritic
    Networks --> SJACritic
    Networks --> QMix
    Networks --> CNN
    Networks --> DeepRNNClass
    Networks --> DeepRNNPol
    Networks --> TorchSACritic
    Networks --> TorchSJACritic
```

Sources: [og_marl/replay_buffers.py:29-146](), [og_marl/loggers.py:25-184](), [og_marl/baselines/tf2_systems/networks.py:10-261](), [og_marl/baselines/torch_systems/networks.py:19-229]()

## Integration with Training Systems

### TensorFlow 2 Systems

TensorFlow 2 systems use core components as follows:

```mermaid
graph TB
    subgraph "TF2 System Initialization"
        IDDPGInit["IDDPGSystem.__init__()"]
        MADDPGInit["MADDPGSystem.__init__()"]
        IQLInit["IQLSystem.__init__()"]
        QMIXInit["QMIXSystem.__init__()"]
    end
    
    subgraph "Core Component Instantiation"
        BufferCreate["FlashbaxReplayBuffer<br/>(sequence_length, batch_size)"]
        LoggerCreate["WandbLogger<br/>(project, config)"]
    end
    
    subgraph "TF2 Network Creation"
        PolicyNet["snt.DeepRNN([Linear, GRU, ...])"]
        CriticNet["StateAndActionCritic()"]
        MixerNet["QMixer()"]
    end
    
    subgraph "Training Loop"
        TrainMethod["train(buffer, environment_steps)"]
        TrainStepMethod["train_step(experience)"]
        EvalMethod["evaluate(num_episodes)"]
    end
    
    IDDPGInit --> PolicyNet
    IDDPGInit --> CriticNet
    MADDPGInit --> PolicyNet
    MADDPGInit --> CriticNet
    IQLInit --> PolicyNet
    QMIXInit --> PolicyNet
    QMIXInit --> MixerNet
    
    TrainMethod --> BufferCreate
    TrainMethod --> LoggerCreate
    TrainMethod --> TrainStepMethod
    TrainMethod --> EvalMethod
    
    TrainStepMethod -->|"sample()"| BufferCreate
    EvalMethod -->|"write()"| LoggerCreate
```

**Example Instantiation (IDDPG):**

```python
# From training script
buffer = FlashbaxReplayBuffer(
    sequence_length=cfg["replay"]["sequence_length"],
    sample_period=cfg["replay"]["sample_period"],
    seed=cfg["seed"],
)

logger = WandbLogger(project=cfg["wandb_project"], config=wandb_config)

system = IDDPGSystem(env, eval_env, logger, **cfg["system"])
```

Sources: [og_marl/baselines/tf2_systems/online/iddpg.py:293-329](), [og_marl/baselines/tf2_systems/online/maddpg.py:293-334](), [og_marl/baselines/tf2_systems/online/iql.py:261-296](), [og_marl/baselines/tf2_systems/online/qmix.py:298-333]()

### PyTorch Systems

PyTorch systems follow a similar pattern with framework-specific network implementations:

```mermaid
graph TB
    subgraph "PyTorch Network Modules"
        DeepRNNMod["DeepRNN<br/>(Linear -> GRU -> Linear)"]
        PolicyMod["DeepRNNPolicy<br/>(with tanh activation)"]
        CriticMod["StateAndActionCritic<br/>(MLP critic)"]
        JointCriticMod["StateAndJointActionCritic<br/>(for MADDPG)"]
    end
    
    subgraph "Shared Core Components"
        SharedBuffer["FlashbaxReplayBuffer"]
        SharedLogger["WandbLogger / JsonWriter"]
    end
    
    subgraph "PyTorch-Specific Operations"
        TorchDevice["torch.device (cuda/cpu)"]
        TorchOptim["torch.optim.RMSprop"]
        TorchGrad["torch.GradientTape equivalent"]
    end
    
    DeepRNNMod --> SharedBuffer
    PolicyMod --> SharedBuffer
    CriticMod --> SharedBuffer
    JointCriticMod --> SharedBuffer
    
    DeepRNNMod --> SharedLogger
    PolicyMod --> SharedLogger
    
    DeepRNNMod --> TorchDevice
    PolicyMod --> TorchDevice
    CriticMod --> TorchDevice
    
    TorchOptim -->|"updates"| DeepRNNMod
    TorchOptim -->|"updates"| PolicyMod
    TorchOptim -->|"updates"| CriticMod
```

**Key Differences:**

| Aspect | TensorFlow 2 | PyTorch |
|--------|-------------|---------|
| Network base | `snt.Module`, `snt.DeepRNN` | `nn.Module`, custom `DeepRNN` |
| Recurrence | `snt.GRU` | `nn.GRU` |
| Device management | Automatic | Explicit `.to(device)` |
| Gradient computation | `tf.GradientTape` | `loss.backward()` |
| JIT compilation | `@tf.function(jit_compile=True)` | Not used |

Sources: [og_marl/baselines/torch_systems/networks.py:19-229](), [og_marl/baselines/tf2_systems/networks.py:1-261]()

## Replay Buffer Details

### Experience Structure

The replay buffer stores experiences with the following structure:

```mermaid
graph TB
    subgraph "Experience Dictionary"
        Obs["observations: (B, T, N, O)"]
        Acts["actions: (B, T, N, A)"]
        Rews["rewards: (B, T, N)"]
        Terms["terminals: (B, T, N)"]
        Truncs["truncations: (B, T, N)"]
        Infos["infos: Dict"]
    end
    
    subgraph "Info Fields"
        State["state: (B, T, S)"]
        Legals["legals: (B, T, N, A)"]
        Other["other env-specific fields"]
    end
    
    Infos --> State
    Infos --> Legals
    Infos --> Other
    
    subgraph "Dimensions"
        B["B = Batch size"]
        T["T = Sequence length"]
        N["N = Number of agents"]
        O["O = Observation dimension"]
        A["A = Action dimension"]
        S["S = State dimension"]
    end
```

### Buffer Operations

**Adding Experiences:**

The `add()` method accepts per-agent dictionaries and stacks them into arrays:

```python
# Input: per-agent dictionaries
observations = {"agent_0": obs_0, "agent_1": obs_1, ...}
actions = {"agent_0": act_0, "agent_1": act_1, ...}

# Internal: stacked arrays
stacked_obs = np.stack(list(observations.values()), axis=0)  # (N, O)
stacked_acts = np.stack(list(actions.values()), axis=0)      # (N, A)
```

**Sampling Experiences:**

The `sample()` method returns JIT-compiled batches:

```python
# sample() is JIT-compiled for performance
self._buffer_sample_fn = jax.jit(self._replay_buffer.sample)

# Returns Experience with batched sequences
batch = replay_buffer.sample()  # -> Experience Dict
```

**Loading from Vaults:**

The `populate_from_vault()` method loads pre-collected datasets:

```python
# Load dataset from vault
buffer.populate_from_vault(
    source="og_marl",
    env_name="smac_v1", 
    scenario_name="3m",
    dataset_name="Good",
    rel_dir="vaults"
)
```

Sources: [og_marl/replay_buffers.py:67-119](), [og_marl/replay_buffers.py:120-146]()

## Logging System Details

### Logger Hierarchy

```mermaid
classDiagram
    class BaseLogger {
        +write(logs: Dict, force: bool)
        +close()
    }
    
    class TerminalLogger {
        -_log_every: int
        -_last_log: float
        +write(logs: Dict, force: bool)
    }
    
    class WandbLogger {
        -_log_every: int
        -_last_log: float
        +write(logs: Dict, force: bool)
        +close()
    }
    
    class JsonWriter {
        -path: str
        -run_data: Dict
        +write(timestep: int, key: str, value: float, evaluation_step: int)
        +close()
    }
    
    BaseLogger <|-- TerminalLogger
    BaseLogger <|-- WandbLogger
    BaseLogger <|-- JsonWriter
```

### Logging Patterns

**During Training:**

```python
# Log training metrics
logs = {
    "critic_loss": critic_loss,
    "policy_loss": policy_loss,
    "mean_q_values": mean_q_values,
    "training_steps": self.training_step_ctr,
}
logger.write(logs)
```

**During Evaluation:**

```python
# Log evaluation metrics
eval_logs = {
    "evaluation/mean_episode_return": np.mean(returns),
    "evaluation/max_episode_return": np.max(returns),
    "evaluation/min_episode_return": np.min(returns),
}
logger.write(eval_logs, force=True)
```

**marl-eval Format:**

The `JsonWriter` follows the marl-eval format for standardized benchmarking:

```json
{
  "environment_name": {
    "task_name": {
      "algorithm_name": {
        "seed_0": {
          "step_0": {
            "step_count": 0,
            "episode_return": 10.5
          },
          "absolute_metrics": {
            "total_episodes": 100
          }
        }
      }
    }
  }
}
```

Sources: [og_marl/loggers.py:88-184](), [og_marl/baselines/tf2_systems/online/base.py:47-183]()

## Network Architecture Details

### Common Network Patterns

**Recurrent Policy Networks:**

Both TensorFlow and PyTorch implementations use GRU-based policies:

| Layer | TensorFlow 2 | PyTorch |
|-------|-------------|---------|
| Input | `snt.Linear(linear_layer_dim)` | `nn.Linear(input_dim, linear_layer_dim)` |
| Activation | `tf.nn.relu` | `F.relu` |
| Recurrent | `snt.GRU(recurrent_layer_dim)` | `nn.GRU(linear_layer_dim, recurrent_layer_dim)` |
| Activation | `tf.nn.relu` | `F.relu` |
| Output | `snt.Linear(num_actions)` | `nn.Linear(recurrent_layer_dim, output_dim)` |
| Final | `tf.nn.tanh` (continuous) | `torch.tanh` (continuous) |

**Critic Network Variants:**

```mermaid
graph TB
    subgraph "StateAndActionCritic"
        SAInput["Input: state + agent actions"]
        SAProcess["Linear -> ReLU -> Linear -> ReLU -> Linear"]
        SAOutput["Output: Q-value per agent"]
    end
    
    subgraph "StateAndJointActionCritic"
        SJAInput["Input: state + joint actions"]
        SJAMakeJoint["make_joint_action()"]
        SJAProcess["Linear -> ReLU -> Linear -> ReLU -> Linear"]
        SJAOutput["Output: Q-value per agent"]
    end
    
    subgraph "QMixer"
        QMInput["Input: agent Q-values + state"]
        QMHyper["Hypernetwork generates weights"]
        QMMix["Mix agent Q-values"]
        QMOutput["Output: global Q-value"]
    end
    
    SAInput --> SAProcess
    SAProcess --> SAOutput
    
    SJAInput --> SJAMakeJoint
    SJAMakeJoint --> SJAProcess
    SJAProcess --> SJAOutput
    
    QMInput --> QMHyper
    QMHyper --> QMMix
    QMMix --> QMOutput
```

**Agent ID Concatenation:**

Many networks optionally concatenate agent IDs to observations:

```python
# TensorFlow implementation
def concat_agent_id_to_obs(observation, agent_id, num_agents):
    agent_id_one_hot = tf.one_hot(agent_id, num_agents)
    return tf.concat([observation, agent_id_one_hot], axis=-1)

# Usage in network
if self.add_agent_id_to_obs:
    agent_observation = concat_agent_id_to_obs(
        agent_observation, i, len(self.environment.agents)
    )
```

Sources: [og_marl/baselines/tf2_systems/networks.py:83-124](), [og_marl/baselines/tf2_systems/networks.py:10-81](), [og_marl/baselines/tf2_systems/networks.py:126-219](), [og_marl/baselines/torch_systems/networks.py:19-87](), [og_marl/baselines/torch_systems/networks.py:89-131]()

## Usage Examples

### Basic Training Setup

```python
# 1. Create environment
env = get_environment("og_marl", "smac_v1", "3m")

# 2. Create replay buffer
buffer = FlashbaxReplayBuffer(
    sequence_length=20,
    batch_size=32,
    sample_period=1,
    max_size=50_000,
)

# 3. Create logger
logger = WandbLogger(
    project="my-project",
    config={"algorithm": "IDDPG", "env": "3m"},
)

# 4. Create system with networks
system = IDDPGSystem(
    environment=env,
    evaluation_environment=eval_env,
    logger=logger,
    linear_layer_dim=64,
    recurrent_layer_dim=64,
)

# 5. Train
system.train(buffer, environment_steps=1_000_000)
```

### Offline Training from Dataset

```python
# 1. Create replay buffer
buffer = FlashbaxReplayBuffer(
    sequence_length=20,
    batch_size=32,
)

# 2. Load dataset from vault
buffer.populate_from_vault(
    source="og_marl",
    env_name="smac_v1",
    scenario_name="3m",
    dataset_name="Good",
)

# 3. Create logger with JSON output
logger = JsonWriter(
    path="results",
    algorithm_name="IDDPG_BC",
    task_name="3m",
    environment_name="smac_v1",
    seed=42,
)

# 4. Train offline
for step in range(training_steps):
    batch = buffer.sample()
    logs = system.train_step(batch)
    logger.write(step, "train/critic_loss", logs["critic_loss"])
```

### Multi-Logger Setup

```python
# Use multiple loggers simultaneously
terminal_logger = TerminalLogger(log_every=2)
wandb_logger = WandbLogger(project="og-marl", config=config)
json_logger = JsonWriter(
    path="results",
    algorithm_name="MADDPG",
    task_name="2halfcheetah", 
    environment_name="gymnasium_mamujoco",
    seed=42,
)

# Write to all loggers
def log_metrics(logs):
    terminal_logger.write(logs)
    wandb_logger.write(logs)
    for key, value in logs.items():
        json_logger.write(timestep, key, value)
```

Sources: [og_marl/baselines/tf2_systems/online/iddpg.py:293-329](), [og_marl/baselines/tf2_systems/online/base.py:85-183]()

## Summary

Core components provide the essential infrastructure for training multi-agent reinforcement learning systems in OG-MARL:

| Component | Key Classes | Framework Dependency | Primary Purpose |
|-----------|-------------|---------------------|-----------------|
| **Replay Buffer** | `FlashbaxReplayBuffer` | Framework-agnostic (JAX) | Experience storage and sampling |
| **Logging** | `BaseLogger`, `WandbLogger`, `JsonWriter` | Framework-agnostic | Experiment tracking and reporting |
| **Networks** | Framework-specific classes | TF2, PyTorch, JAX | Policy and value function approximation |

These components enable:
- **Code reuse** across different framework implementations
- **Consistent interfaces** for common operations
- **Performance optimization** through JIT compilation (replay buffer)
- **Standardized reporting** via marl-eval format (logging)
- **Flexible experimentation** with swappable components

For detailed documentation on each component, see the respective subsections: [Replay Buffers](#5.1), [Logging System](#5.2), and [Neural Network Architectures](#5.3).

---

