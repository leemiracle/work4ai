<!-- source: DeepWiki mcp.deepwiki.com · repo instadeepai/og-marl · page 4 Training Systems · fetched 2026-12-07 -->

# Training Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/datasets.md](docs/datasets.md)
- [docs/html_from_dict.py](docs/html_from_dict.py)
- [docs/updates.md](docs/updates.md)
- [examples/download_dataset.py](examples/download_dataset.py)
- [mkdocs.yml](mkdocs.yml)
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
- [og_marl/wrapped_environments/gymnasium_mamujoco.py](og_marl/wrapped_environments/gymnasium_mamujoco.py)

</details>



## Purpose and Scope

This document provides an overview of OG-MARL's training system implementations across three deep learning frameworks: TensorFlow 2, JAX, and PyTorch. It covers the available algorithms in each framework, their shared architectural patterns, and guidance on framework selection. For detailed information on specific framework implementations, see [TensorFlow 2 Systems](#4.1), [JAX Systems](#4.2), and [PyTorch Systems](#4.3). For configuration details, see [Configuration with Hydra](#4.4). For step-by-step training procedures, see [Training Workflow](#4.5).

## Framework Overview

OG-MARL provides three parallel training system implementations, each with distinct characteristics and algorithm coverage:

| Framework | Maturity | Primary Use Case | JIT Compilation | Algorithms |
|-----------|----------|------------------|-----------------|------------|
| TensorFlow 2 | Most mature | General purpose, online/offline learning | Yes (`@tf.function`) | IDDPG, IQL, MADDPG, QMIX |
| JAX | State-of-the-art | High performance, many-agent coordination | Full (including replay sampling) | Oryx, BC, MAICQ |
| PyTorch | Baseline | Offline learning with conservative methods | No | IDDPG-BC, MADDPG-CQL |

**TensorFlow 2 Systems** offer the most comprehensive algorithm coverage with both discrete and continuous action space support. They are built on Sonnet and use `@tf.function(jit_compile=True)` decorators for performance optimization.

**JAX Systems** provide cutting-edge implementations with full JIT compilation, including tightly integrated replay buffer sampling through Flashbax. These systems achieve the highest throughput, particularly for many-agent scenarios.

**PyTorch Systems** focus on offline reinforcement learning with conservative training methods (Behavior Cloning, Conservative Q-Learning). They provide familiar PyTorch APIs for researchers already working in that ecosystem.

Sources: [README.md:172-173](), [og_marl/baselines/tf2_systems/online/base.py:26-196](), [og_marl/baselines/torch_systems/networks.py:1-229](), [docs/updates.md:1-36]()

## System Architecture

### Base System Pattern

All training systems follow a common architectural pattern with framework-specific base classes:

```mermaid
graph TB
    subgraph "TensorFlow 2 Framework"
        TF2Base["BaseOnlineSystem<br/>og_marl/baselines/tf2_systems/online/base.py"]
        TF2IDDPG["IDDPGSystem"]
        TF2IQL["IQLSystem"]
        TF2MADDPG["MADDPGSystem"]
        TF2QMIX["QMIXSystem"]
        
        TF2Base --> TF2IDDPG
        TF2Base --> TF2IQL
        TF2Base --> TF2MADDPG
        TF2Base --> TF2QMIX
    end
    
    subgraph "JAX Framework"
        JAXBase["JAX Base System"]
        JAXOryx["Oryx System"]
        JAXBC["BC System"]
        JAXMAICQ["MAICQ System"]
        
        JAXBase --> JAXOryx
        JAXBase --> JAXBC
        JAXBase --> JAXMAICQ
    end
    
    subgraph "PyTorch Framework"
        TorchBase["PyTorch Base System"]
        TorchIDDPG["IDDPG-BC System"]
        TorchMADDPG["MADDPG-CQL System"]
        
        TorchBase --> TorchIDDPG
        TorchBase --> TorchMADDPG
    end
    
    subgraph "Shared Infrastructure"
        Env["BaseEnvironment<br/>get_environment()"]
        Buffer["FlashbaxReplayBuffer"]
        Logger["BaseLogger<br/>WandbLogger"]
        Networks["Neural Networks<br/>Policies & Critics"]
    end
    
    TF2IDDPG --> Env
    TF2IDDPG --> Buffer
    TF2IDDPG --> Logger
    TF2IDDPG --> Networks
    
    JAXOryx --> Env
    JAXOryx --> Buffer
    JAXOryx --> Logger
    
    TorchIDDPG --> Env
    TorchIDDPG --> Buffer
    TorchIDDPG --> Logger
    TorchIDDPG --> Networks
```

Sources: [og_marl/baselines/tf2_systems/online/base.py:26-46](), [og_marl/baselines/tf2_systems/online/iddpg.py:47](), [og_marl/baselines/tf2_systems/online/iql.py:47](), [og_marl/baselines/tf2_systems/online/maddpg.py:47](), [og_marl/baselines/tf2_systems/online/qmix.py:48]()

### Core System Interface

The `BaseOnlineSystem` class defines the standard interface all TensorFlow 2 systems implement:

```mermaid
classDiagram
    class BaseOnlineSystem {
        +environment: BaseEnvironment
        +evaluation_environment: BaseEnvironment
        +logger: BaseLogger
        +env_steps_before_train: int
        +train_period: int
        +evaluate(num_eval_episodes) Dict
        +train(replay_buffer, environment_steps, evaluation_every, num_eval_episodes) None
        +reset() None
        +select_actions(observations, legal_actions, explore) Dict
        +train_step(experience) Dict
    }
    
    class IDDPGSystem {
        +policy_network: DeepRNN
        +target_policy_network: DeepRNN
        +critic_network_1: StateAndActionCritic
        +critic_network_2: StateAndActionCritic
        +target_critic_network_1: StateAndActionCritic
        +target_critic_network_2: StateAndActionCritic
        +rnn_states: Dict
        +_tf_select_actions() Tuple
        +_tf_train_step() Dict
    }
    
    class IQLSystem {
        +q_network: DeepRNN
        +target_q_network: DeepRNN
        +rnn_states: Dict
        +_tf_select_actions() Tuple
        +_tf_train_step() Dict
    }
    
    class MADDPGSystem {
        +policy_network: DeepRNN
        +target_policy_network: DeepRNN
        +critic_network_1: StateAndJointActionCritic
        +critic_network_2: StateAndJointActionCritic
        +_tf_select_actions() Tuple
        +_tf_train_step() Dict
    }
    
    class QMIXSystem {
        +q_network: DeepRNN
        +target_q_network: DeepRNN
        +mixer: QMixer
        +target_mixer: QMixer
        +mixing() Tuple
        +_tf_train_step() Dict
    }
    
    BaseOnlineSystem <|-- IDDPGSystem
    BaseOnlineSystem <|-- IQLSystem
    BaseOnlineSystem <|-- MADDPGSystem
    BaseOnlineSystem <|-- QMIXSystem
```

Sources: [og_marl/baselines/tf2_systems/online/base.py:26-196](), [og_marl/baselines/tf2_systems/online/iddpg.py:47-291](), [og_marl/baselines/tf2_systems/online/iql.py:47-259](), [og_marl/baselines/tf2_systems/online/maddpg.py:47-290](), [og_marl/baselines/tf2_systems/online/qmix.py:48-295]()

### Training Loop Architecture

The training loop follows a consistent pattern across all systems:

```mermaid
sequenceDiagram
    participant Main as "Main Script"
    participant System as "Training System"
    participant Env as "Environment"
    participant Buffer as "FlashbaxReplayBuffer"
    participant Logger as "Logger"
    
    Main->>System: train(buffer, environment_steps)
    loop For each environment step
        System->>Env: reset() [if episode ended]
        System->>System: select_actions(observations, explore=True)
        System->>Env: step(actions)
        System->>Buffer: add(observations, actions, rewards, terminals, truncations, infos)
        
        alt Training step (every train_period steps)
            System->>Buffer: sample()
            Buffer-->>System: experience batch
            System->>System: train_step(experience)
            System->>Logger: write(logs)
        end
        
        alt Evaluation step (every evaluation_every steps)
            System->>System: evaluate(num_eval_episodes)
            System->>Logger: write(eval_logs)
        end
    end
```

Sources: [og_marl/baselines/tf2_systems/online/base.py:85-183]()

## Algorithm Implementations

### TensorFlow 2 Algorithms

The TF2 systems implement four core multi-agent algorithms:

**Independent DDPG (IDDPG)** - Continuous action spaces
- File: [og_marl/baselines/tf2_systems/online/iddpg.py]()
- Class: `IDDPGSystem` at line 47
- Networks: Shared `DeepRNN` policy, dual `StateAndActionCritic` critics
- Features: Target networks with soft updates, exploration noise, RNN hidden state management

**Independent Q-Learning (IQL)** - Discrete action spaces
- File: [og_marl/baselines/tf2_systems/online/iql.py]()
- Class: `IQLSystem` at line 47
- Networks: Shared `DeepRNN` Q-network
- Features: Epsilon-greedy exploration with decay, double Q-learning, legal action masking

**Multi-Agent DDPG (MADDPG)** - Continuous action spaces with centralized critics
- File: [og_marl/baselines/tf2_systems/online/maddpg.py]()
- Class: `MADDPGSystem` at line 47
- Networks: Shared `DeepRNN` policy, `StateAndJointActionCritic` critics conditioned on joint actions
- Features: Centralized training with decentralized execution (CTDE), random exploration warmup

**QMIX** - Discrete action spaces with value decomposition
- File: [og_marl/baselines/tf2_systems/online/qmix.py]()
- Class: `QMIXSystem` at line 48
- Networks: Shared `DeepRNN` Q-network, `QMixer` for value function factorization
- Features: Monotonic value mixing, hypernetwork-based mixing weights

Sources: [og_marl/baselines/tf2_systems/online/iddpg.py:47-291](), [og_marl/baselines/tf2_systems/online/iql.py:47-259](), [og_marl/baselines/tf2_systems/online/maddpg.py:47-290](), [og_marl/baselines/tf2_systems/online/qmix.py:48-295]()

### JAX Algorithms

JAX systems focus on state-of-the-art offline and many-agent methods:

**Oryx** - Scalable sequence model for many-agent coordination
- Supports both discrete and continuous action spaces
- Discrete: [og_marl/baselines/jax_systems/offline/discrete_oryx.py]()
- Continuous: [og_marl/baselines/jax_systems/offline/cont_oryx.py]()
- Features: Full JIT compilation, efficient many-agent scaling

**Behavior Cloning (BC)** - Imitation learning baseline
- File: [og_marl/baselines/jax_systems/offline/bc.py]() (inferred)
- Pure supervised learning from offline datasets

**MAICQ** - Multi-Agent Implicit Credit Assignment with Q-learning
- File: [og_marl/baselines/jax_systems/offline/maicq.py]() (inferred)
- Offline MARL with implicit credit assignment

Sources: [README.md:72-92]()

### PyTorch Algorithms

PyTorch systems provide offline learning variants with conservative training:

**IDDPG-BC** - Independent DDPG with Behavior Cloning regularization
- File: [og_marl/baselines/torch_systems/offline/iddpg_bc.py]() (inferred)
- Config: [og_marl/baselines/torch_systems/offline/configs/iddpg_bc.yaml]()
- Networks: `DeepRNNPolicy` for continuous actions
- Features: BC regularization via `bc_alpha` parameter to prevent distribution shift

**MADDPG-CQL** - Multi-Agent DDPG with Conservative Q-Learning
- File: [og_marl/baselines/torch_systems/offline/maddpg_cql.py]() (inferred)
- Config: [og_marl/baselines/tf2_systems/offline/configs/maddpg_cql.yaml]()
- Networks: `StateAndJointActionCritic` for joint action conditioning
- Features: CQL penalty via `cql_weight` to prevent overestimation, OOD action sampling

Sources: [README.md:172-173](), [og_marl/baselines/torch_systems/offline/configs/iddpg_bc.yaml:1-25](), [og_marl/baselines/tf2_systems/offline/configs/maddpg_cql.yaml:1-27]()

## Network Architectures

### TensorFlow 2 Networks

TF2 systems use Sonnet modules with consistent architectural patterns:

**Policy Networks** - `snt.DeepRNN` with GRU layers
```
Linear(linear_layer_dim) -> ReLU -> GRU(recurrent_layer_dim) -> ReLU -> Linear(num_actions) -> Tanh (continuous) or None (discrete)
```

**Critic Networks** - Framework-specific implementations:
- `StateAndActionCritic`: Conditions on state and individual actions, outputs per-agent Q-values
- `StateAndJointActionCritic`: Conditions on state and joint action from all agents (MADDPG)
- `QMixer`: Hypernetwork-based value mixing for QMIX

Sources: [og_marl/baselines/tf2_systems/networks.py:83-124](), [og_marl/baselines/tf2_systems/networks.py:10-81](), [og_marl/baselines/tf2_systems/networks.py:126-218]()

### PyTorch Networks

PyTorch networks mirror TF2 architectures with framework-specific implementations:

**DeepRNN** - Q-network for discrete actions
- File: [og_marl/baselines/torch_systems/networks.py:19-51]()
- Architecture: `Linear -> ReLU -> GRU -> ReLU -> Linear`

**DeepRNNPolicy** - Policy network for continuous actions
- File: [og_marl/baselines/torch_systems/networks.py:54-86]()
- Architecture: `Linear -> ReLU -> GRU -> ReLU -> Linear -> Tanh`

**StateAndActionCritic** - Individual action conditioning
- File: [og_marl/baselines/torch_systems/networks.py:89-130]()

**StateAndJointActionCritic** - Joint action conditioning with gradient stopping
- File: [og_marl/baselines/torch_systems/networks.py:133-228]()
- Method: `make_joint_action()` constructs counterfactual joint actions

Sources: [og_marl/baselines/torch_systems/networks.py:1-229]()

## Configuration System

### Hydra Configuration Structure

All systems use Hydra for hierarchical configuration management with three main sections:

**Task Configuration** - Specifies environment and dataset
```yaml
task:
  source: og_marl          # Dataset source (og_marl, cfcql, omiga, omar, alberdice)
  env: gymnasium_mamujoco  # Environment type
  scenario: 2halfcheetah   # Specific scenario
  dataset: Replay          # Quality level (Good, Medium, Poor, Replay, Expert)
```

**Replay Configuration** - Buffer parameters
```yaml
replay:
  sequence_length: 20      # Length of sampled sequences
  sample_period: 1         # Sampling interval
  max_size: 10000          # Maximum buffer size (optional)
  store_to_vault: True     # Whether to save collected data
```

**System Configuration** - Algorithm hyperparameters
```yaml
system:
  linear_layer_dim: 64
  recurrent_layer_dim: 64
  discount: 0.99
  target_update_rate: 0.005
  critic_learning_rate: 3e-4
  policy_learning_rate: 3e-4
  add_agent_id_to_obs: True
```

Sources: [og_marl/baselines/tf2_systems/online/configs/maddpg.yaml:1-28](), [og_marl/baselines/torch_systems/offline/configs/iddpg_bc.yaml:1-25](), [og_marl/baselines/tf2_systems/offline/configs/maddpg_cql.yaml:1-27]()

### Running Training Systems

Systems are executed via command-line with Hydra configuration overrides:

```bash
# TensorFlow 2 - Online IQL on SMAC
python og_marl/baselines/tf2_systems/online/iql.py \
    task.source=og_marl task.env=smac_v1 task.scenario=3m

# TensorFlow 2 - Offline IQL+CQL
python og_marl/baselines/tf2_systems/offline/iql_cql.py \
    task.source=og_marl task.env=smac_v1 task.scenario=3m task.dataset=Good

# JAX - Oryx on discrete environments
python og_marl/baselines/jax_systems/offline/discrete_oryx.py \
    system.source=og_marl system.env_name=smac_v1 system.scenario=3m system.dataset=Good

# JAX - Oryx on continuous environments
python og_marl/baselines/jax_systems/offline/cont_oryx.py \
    system.source=omiga system.env_name=mamujoco system.scenario=6halfcheetah system.dataset=Expert
```

Configuration hierarchy: Default YAML → Command-line overrides → Runtime modifications

Sources: [README.md:66-81](), [og_marl/baselines/tf2_systems/online/iddpg.py:293-332](), [og_marl/baselines/tf2_systems/online/iql.py:261-300]()

## Shared Infrastructure Integration

### Environment Integration

Systems access environments through the factory pattern defined in [Environments](#3):

```python
from og_marl.environments import get_environment

env = get_environment(
    cfg["task"]["source"],    # e.g., "og_marl"
    cfg["task"]["env"],       # e.g., "smac_v1"
    cfg["task"]["scenario"],  # e.g., "3m"
    seed=cfg["seed"]
)
```

All systems interact with environments through the `BaseEnvironment` interface:
- `reset()` → Returns initial observations and info dict
- `step(actions)` → Returns observations, rewards, terminals, truncations, info
- Environment provides: `agents`, `num_actions`, `observation_shape`, `state_shape`

Sources: [og_marl/baselines/tf2_systems/online/iddpg.py:299-304](), [og_marl/baselines/tf2_systems/online/iql.py:267-272](), [og_marl/baselines/tf2_systems/online/maddpg.py:299-305]()

### Replay Buffer Integration

All frameworks use `FlashbaxReplayBuffer` for experience storage and sampling:

```python
from og_marl.replay_buffers import FlashbaxReplayBuffer

buffer = FlashbaxReplayBuffer(
    sequence_length=cfg["replay"]["sequence_length"],
    sample_period=cfg["replay"]["sample_period"],
    seed=cfg["seed"],
    store_to_vault=cfg["replay"]["store_to_vault"],
    vault_name=f"recorded_data/{cfg['task']['env']}/{cfg['task']['scenario']}.vlt"
)

# Add experience
buffer.add(observations, actions, rewards, terminals, truncations, infos)

# Sample batch
experience = buffer.sample()
```

For offline training, buffers are populated from vaults using `populate_from_vault()`. See [Replay Buffers](#5.1) for details.

Sources: [og_marl/baselines/tf2_systems/online/iddpg.py:306-312](), [og_marl/baselines/tf2_systems/online/iql.py:274-280](), [og_marl/baselines/tf2_systems/online/maddpg.py:307-314]()

### Logging Integration

Systems use the `BaseLogger` interface with `WandbLogger` as the primary implementation:

```python
from og_marl.loggers import WandbLogger

wandb_config = {
    "system": cfg["system_name"],
    "seed": cfg["seed"],
    "environment_steps": cfg["environment_steps"],
    **cfg["task"],
    **cfg["replay"],
    **cfg["system"],
}
logger = WandbLogger(project=cfg["wandb_project"], config=wandb_config)

# Write logs
logger.write({
    "critic_loss": critic_loss,
    "policy_loss": policy_loss,
    "mean_q_values": mean_q_values,
})
```

For evaluation results in standardized format, see [Logging System](#5.2).

Sources: [og_marl/baselines/tf2_systems/online/iddpg.py:314-322](), [og_marl/baselines/tf2_systems/online/iql.py:282-290](), [og_marl/baselines/tf2_systems/online/maddpg.py:316-324]()

## Framework Selection Guide

### When to Use TensorFlow 2

**Best for:**
- General-purpose online and offline RL research
- Mature, well-tested baseline implementations
- Environments requiring both discrete and continuous action support
- Projects requiring the widest algorithm coverage (IDDPG, IQL, MADDPG, QMIX)

**Considerations:**
- Moderate training speed with JIT compilation
- Extensive algorithm variants available in both `online/` and `offline/` directories
- Strong community support and debugging tools

### When to Use JAX

**Best for:**
- Maximum training throughput requirements
- Many-agent coordination scenarios (Oryx specialization)
- Research requiring tight integration between learning and sampling
- Fully JIT-compiled training pipelines

**Considerations:**
- Steepest learning curve for JAX ecosystem
- Fewer baseline algorithms available
- Highest performance for large-scale experiments
- Full integration with Flashbax for accelerated replay

**Performance comparison** (from [docs/updates.md:16-26]()):
- JAX systems achieve ~3-5x speedup over TF2 systems for equivalent algorithms
- Fully jitted training + sampling pipeline eliminates Python overhead
- Particularly effective for scenarios with large agent counts

### When to Use PyTorch

**Best for:**
- Offline RL research with conservative training methods
- Researchers already familiar with PyTorch ecosystem
- Experimenting with CQL and BC variants
- Projects requiring easy integration with other PyTorch models

**Considerations:**
- No JIT compilation (slower than TF2 and JAX)
- Limited to offline learning scenarios
- Fewer algorithms available (IDDPG-BC, MADDPG-CQL)
- Standard PyTorch debugging workflow

Sources: [docs/updates.md:1-36](), [README.md:172-173]()

## System Execution Flow

### Complete Training Pipeline

```mermaid
graph LR
    subgraph "1. Initialization"
        Config["Hydra Config<br/>*.yaml"]
        EnvFactory["get_environment()"]
        BufferInit["FlashbaxReplayBuffer"]
        LoggerInit["WandbLogger"]
        SystemInit["System Constructor<br/>e.g., IDDPGSystem()"]
    end
    
    subgraph "2. Data Loading (Offline Only)"
        VaultLoad["populate_from_vault()"]
        Dataset["Flashbax Vault<br/>*.vlt"]
    end
    
    subgraph "3. Training Loop"
        EnvStep["environment.step()"]
        BufferAdd["buffer.add()"]
        BufferSample["buffer.sample()"]
        TrainStep["system.train_step()"]
        LogWrite["logger.write()"]
    end
    
    subgraph "4. Evaluation"
        Evaluate["system.evaluate()"]
        EvalLog["logger.write(eval_logs)"]
    end
    
    Config --> EnvFactory
    Config --> BufferInit
    Config --> LoggerInit
    Config --> SystemInit
    
    Dataset --> VaultLoad
    VaultLoad --> BufferInit
    
    SystemInit --> EnvStep
    EnvStep --> BufferAdd
    BufferAdd --> BufferSample
    BufferSample --> TrainStep
    TrainStep --> LogWrite
    
    TrainStep --> Evaluate
    Evaluate --> EvalLog
```

Sources: [og_marl/baselines/tf2_systems/online/iddpg.py:293-332](), [og_marl/baselines/tf2_systems/online/base.py:85-183]()

### Algorithm-Specific Training Step

Each algorithm implements `train_step()` with framework-specific optimizations:

**TensorFlow 2 Pattern** (with JIT compilation):
```python
@tf.function(jit_compile=True)
def _tf_train_step(self, experience: Dict[str, Any]) -> Dict[str, Numeric]:
    # 1. Unpack batch and cast types
    observations = tf.cast(experience["observations"], "float32")
    actions = tf.cast(experience["actions"], "float32")
    # ...
    
    # 2. Preprocess sequences (time-major, concat agent IDs, etc.)
    observations = switch_two_leading_dims(observations)
    if self.add_agent_id_to_obs:
        observations = batch_concat_agent_id_to_obs(observations)
    
    # 3. Unroll RNNs for target and online networks
    target_actions = unroll_rnn(self.target_policy_network, observations, resets)
    
    # 4. Compute loss within GradientTape
    with tf.GradientTape(persistent=True) as tape:
        critic_loss = ...
        policy_loss = ...
    
    # 5. Apply gradients
    gradients = tape.gradient(critic_loss, variables)
    self.optimizer.apply(gradients, variables)
    
    # 6. Update target networks
    # Soft or hard target updates
    
    return {"critic_loss": critic_loss, "policy_loss": policy_loss}
```

Sources: [og_marl/baselines/tf2_systems/online/iddpg.py:163-290](), [og_marl/baselines/tf2_systems/online/maddpg.py:168-290]()

## Key Implementation Details

### Recurrent State Management

Systems with RNN-based networks maintain hidden states across environment steps:

```python
# Initialize at system creation and episode reset
self.rnn_states = {
    agent: self.policy_network.initial_state(1) 
    for agent in self.environment.agents
}

# Update during action selection
def select_actions(self, observations, legal_actions, explore):
    actions, next_rnn_states = self._tf_select_actions(
        observations, self.rnn_states, explore
    )
    self.rnn_states = next_rnn_states  # Critical: persist for next step
    return actions
```

The recurrent states are **not** used during training from replay buffer - sequences are unrolled from initial zero states using `unroll_rnn()` utility with reset masking.

Sources: [og_marl/baselines/tf2_systems/online/iddpg.py:109-118](), [og_marl/baselines/tf2_systems/online/iddpg.py:121-131](), [og_marl/baselines/tf2_systems/online/iql.py:97-112]()

### Agent ID Concatenation

Most systems support optional agent ID concatenation to observations for parameter sharing:

```python
if self.add_agent_id_to_obs:
    # During action selection
    agent_observation = concat_agent_id_to_obs(
        agent_observation, agent_index, num_agents
    )
    
    # During training on batches
    observations = batch_concat_agent_id_to_obs(observations)
```

This one-hot encoding enables shared network weights while maintaining agent-specific behavior. Controlled by `add_agent_id_to_obs` configuration parameter.

Sources: [og_marl/baselines/tf2_systems/online/iddpg.py:141-144](), [og_marl/baselines/tf2_systems/online/iddpg.py:183]()

### Target Network Updates

Systems use two update strategies:

**Soft Updates** (DDPG variants):
```python
tau = self.target_update_rate  # e.g., 0.005
for src, dest in zip(online_variables, target_variables):
    dest.assign(dest * (1.0 - tau) + src * tau)
```

**Hard Updates** (Q-learning variants):
```python
if self.train_step_ctr % self.target_update_period == 0:
    for src, dest in zip(online_variables, target_variables):
        dest.assign(src)
```

Sources: [og_marl/baselines/tf2_systems/online/iddpg.py:277-279](), [og_marl/baselines/tf2_systems/online/iql.py:250-253]()

### Legal Action Masking

Discrete action systems support legal action masking for partially observable environments:

```python
# Mask illegal actions with large negative values
q_values = tf.where(legal_actions == 1, q_values, -np.inf)
action = tf.argmax(q_values, axis=-1)

# For exploration, sample only from legal actions
agent_log_probs = tf.math.log(legal_actions / tf.reduce_sum(legal_actions))
action = tf.random.categorical(logits=agent_log_probs, num_samples=1)[0]
```

Sources: [og_marl/baselines/tf2_systems/online/iql.py:143-150](), [og_marl/baselines/tf2_systems/online/qmix.py:149-156]()

---

