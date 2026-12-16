<!-- source: DeepWiki mcp.deepwiki.com · repo sjtu-marl/malib · page 5 Algorithm Library · fetched 2026-11-13 -->

# Algorithm Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [docs/imgs/architecture3.png](docs/imgs/architecture3.png)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/api/malib.rl.coma.rst](docs/source/api/malib.rl.coma.rst)
- [docs/source/api/malib.rl.rst](docs/source/api/malib.rl.rst)
- [docs/source/api/malib.rollout.envs.pettingzoo.rst](docs/source/api/malib.rollout.envs.pettingzoo.rst)
- [docs/source/api/malib.rollout.envs.sc2.rst](docs/source/api/malib.rollout.envs.sc2.rst)
- [docs/source/api/malib.utils.rst](docs/source/api/malib.utils.rst)
- [examples/run_gym.py](examples/run_gym.py)
- [malib/rl/common/policy.py](malib/rl/common/policy.py)

</details>



This page documents the algorithm library located in the `malib.rl` package, which provides a collection of reinforcement learning algorithms for both single-agent and multi-agent learning. The library includes value-based methods, policy gradient methods, actor-critic methods, and multi-agent specific algorithms.

For information about how these algorithms are integrated into training workflows, see [Training Infrastructure](#3). For details on how policies are managed and sampled during training, see [Strategy Specifications](#2.3). For algorithm-specific implementations, see [Value-Based Algorithms](#5.1), [Policy Gradient Algorithms](#5.2), and [Multi-Agent Algorithms](#5.3).

---

## Overview

The MALib algorithm library is organized around a modular architecture with two primary base classes: `Policy` and `Trainer`. All algorithms in the library inherit from these common abstractions, ensuring consistent interfaces across different learning methods. The library currently provides 11 different RL algorithms spanning multiple paradigms:

| Algorithm | Type | Full Name | Key Characteristics |
|-----------|------|-----------|---------------------|
| DQN | Value-Based | Deep Q-Network | Off-policy, discrete actions, experience replay |
| QMIX | Value-Based | Q-Mixing Network | Multi-agent value factorization |
| PG | Policy Gradient | Policy Gradient | On-policy, basic policy optimization |
| A2C | Policy Gradient | Advantage Actor-Critic | Synchronous advantage estimation |
| PPO | Policy Gradient | Proximal Policy Optimization | Clipped objective, stable updates |
| SAC | Actor-Critic | Soft Actor-Critic | Off-policy, maximum entropy, continuous actions |
| Discrete SAC | Actor-Critic | Discrete Soft Actor-Critic | SAC adapted for discrete action spaces |
| MADDPG | Actor-Critic | Multi-Agent DDPG | Centralized training, decentralized execution |
| COMA | Multi-Agent | Counterfactual Multi-Agent | Counterfactual baselines |
| MAPPO | Multi-Agent | Multi-Agent PPO | PPO with multi-agent coordination |
| Random | Utility | Random Policy | Baseline policy for testing |

Sources: [docs/source/api/malib.rl.rst:1-27](), [examples/run_gym.py:32-77]()

---

## Library Architecture

### Base Class Hierarchy

```mermaid
graph TB
    subgraph "Base Classes (malib.rl.common)"
        Policy["Policy<br/>(policy.py)"]
        Trainer["Trainer<br/>(trainer.py)"]
    end
    
    subgraph "Value-Based (malib.rl)"
        DQNPolicy["DQNPolicy<br/>(dqn/policy.py)"]
        DQNTrainer["DQNTrainer<br/>(dqn/trainer.py)"]
        QMIXPolicy["QMIXPolicy<br/>(qmix/policy.py)"]
        QMIXTrainer["QMIXTrainer<br/>(qmix/trainer.py)"]
    end
    
    subgraph "Policy Gradient (malib.rl)"
        PGPolicy["PGPolicy<br/>(pg/policy.py)"]
        PGTrainer["PGTrainer<br/>(pg/trainer.py)"]
        A2CPolicy["A2CPolicy<br/>(a2c/policy.py)"]
        A2CTrainer["A2CTrainer<br/>(a2c/trainer.py)"]
        PPOPolicy["PPOPolicy<br/>(ppo/policy.py)"]
        PPOTrainer["PPOTrainer<br/>(ppo/trainer.py)"]
    end
    
    subgraph "Actor-Critic (malib.rl)"
        SACPolicy["SACPolicy<br/>(sac/policy.py)"]
        SACTrainer["SACTrainer<br/>(sac/trainer.py)"]
        DSACPolicy["DiscreteSACPolicy<br/>(discrete_sac/policy.py)"]
        DSACTrainer["DiscreteSACTrainer<br/>(discrete_sac/trainer.py)"]
        MADDPGPolicy["MADDPGPolicy<br/>(maddpg/policy.py)"]
        MADDPGTrainer["MADDPGTrainer<br/>(maddpg/trainer.py)"]
    end
    
    subgraph "Multi-Agent (malib.rl)"
        COMAPolicy["COMAPolicy<br/>(coma/policy.py)"]
        COMATrainer["COMATrainer<br/>(coma/trainer.py)"]
        MAPPOPolicy["MAPPOPolicy<br/>(mappo/policy.py)"]
        MAPPOTrainer["MAPPOTrainer<br/>(mappo/trainer.py)"]
    end
    
    Policy --> DQNPolicy
    Trainer --> DQNTrainer
    Policy --> QMIXPolicy
    Trainer --> QMIXTrainer
    
    Policy --> PGPolicy
    Trainer --> PGTrainer
    Policy --> A2CPolicy
    Trainer --> A2CTrainer
    Policy --> PPOPolicy
    Trainer --> PPOTrainer
    
    Policy --> SACPolicy
    Trainer --> SACTrainer
    Policy --> DSACPolicy
    Trainer --> DSACTrainer
    Policy --> MADDPGPolicy
    Trainer --> MADDPGTrainer
    
    Policy --> COMAPolicy
    Trainer --> COMATrainer
    Policy --> MAPPOPolicy
    Trainer --> MAPPOTrainer
```

Sources: [docs/source/api/malib.rl.rst:1-27](), [malib/rl/common/policy.py:1-330]()

---

## Common Base Classes

### Policy Base Class

The `Policy` class defined in [malib/rl/common/policy.py:63-330]() serves as the abstract base for all policy implementations. It provides core functionality for observation preprocessing, action distribution handling, state management, and device management.

**Key Components:**

| Component | Type | Purpose |
|-----------|------|---------|
| `_observation_space` | `gym.spaces.Space` | Defines observation structure |
| `_action_space` | `gym.spaces.Space` | Defines action structure |
| `_preprocessor` | `Preprocessor` | Transforms observations |
| `_state_handler_dict` | `Dict[str, Any]` | Manages registered state components |
| `_registered_networks` | `Dict[str, nn.Module]` | Tracks neural network modules |
| `dist_fn` | `Distribution` | Action distribution function |

**Core Methods:**

```mermaid
graph LR
    subgraph "Policy Interface (malib.rl.common.policy.Policy)"
        compute_action["compute_action()<br/>Abstract method"]
        register_state["register_state()<br/>Register components"]
        state_dict["state_dict()<br/>Serialize state"]
        load_state_dict["load_state_dict()<br/>Deserialize state"]
        to_device["to()<br/>Move to device"]
        parameters["parameters()<br/>Get trainable params"]
    end
    
    subgraph "State Management"
        register_state --> state_dict
        state_dict --> load_state_dict
    end
    
    subgraph "Device Management"
        to_device --> parameters
    end
```

**State Registration Pattern:**

The `register_state()` method at [malib/rl/common/policy.py:175-208]() allows policies to register components for serialization:

- Neural networks (`torch.nn.Module`) are tracked in `_registered_networks`
- Non-module objects are wrapped in `SimpleObject` for state management
- Enables consistent `state_dict()` and `load_state_dict()` interfaces

**Action Space Handling:**

The policy automatically detects action space type at [malib/rl/common/policy.py:86-95]():
- `spaces.Discrete` → `self.action_type = "discrete"`
- `spaces.Box` → `self.action_type = "continuous"`
- Creates appropriate distribution function via `make_proba_distribution()`

Sources: [malib/rl/common/policy.py:63-330]()

---

### Trainer Base Class

While the `Policy` class handles inference and action selection, the `Trainer` class (referenced in algorithm modules) manages the training loop. Each algorithm implements a specific trainer that:

- Consumes batches from the `OfflineDataset` backend service
- Computes loss functions specific to the algorithm
- Updates policy parameters through gradient descent
- Tracks training metrics and statistics

**Training Flow:**

```mermaid
sequenceDiagram
    participant Agent as IndependentAgent
    participant Trainer as AlgorithmTrainer
    participant Policy as AlgorithmPolicy
    participant DS as OfflineDataset
    participant PS as ParameterServer
    
    Agent->>DS: start_consumer_pipe()
    loop Training Loop
        Trainer->>DS: Request batch
        DS-->>Trainer: Training data
        Trainer->>Policy: Compute loss
        Policy-->>Trainer: Loss values
        Trainer->>Trainer: Backward pass
        Trainer->>Policy: Update parameters
        Trainer->>PS: Push weights
    end
    Agent->>DS: end_consumer_pipe()
```

Sources: [malib/rl/common/policy.py:1-330]()

---

## Algorithm Configuration

Algorithms are configured through a standardized dictionary structure that specifies the policy class, trainer class, model configuration, and custom settings.

### Configuration Structure

```python
algorithms = {
    "algorithm_name": (
        PolicyClass,      # Policy implementation
        TrainerClass,     # Trainer implementation
        model_config,     # Neural network architecture config
        custom_config     # Algorithm-specific hyperparameters
    )
}
```

**Example: DQN Configuration**

From [examples/run_gym.py:69-77]():

```python
algorithms = {
    "default": (
        DQNPolicy,
        DQNTrainer,
        {},  # Use default model architecture
        {"use_cuda": args.use_cuda}
    )
}
```

### Configuration Parameters

| Parameter | Purpose | Example Values |
|-----------|---------|----------------|
| `PolicyClass` | Policy implementation class | `DQNPolicy`, `PPOPolicy`, `MAPPOPolicy` |
| `TrainerClass` | Trainer implementation class | `DQNTrainer`, `PPOTrainer`, `MAPPOTrainer` |
| `model_config` | Network architecture settings | `{"hidden_sizes": [256, 256]}` |
| `custom_config` | Algorithm-specific settings | `{"use_cuda": True, "use_sde": False}` |

**Trainer Configuration:**

From [examples/run_gym.py:44-52]():

```python
trainer_config = {
    "total_timesteps": int(1e6),
    "use_cuda": args.use_cuda,
    # Additional training parameters...
}

training_config = {
    "type": IndependentAgent,
    "trainer_config": trainer_config,
    "custom_config": {},
}
```

Sources: [examples/run_gym.py:36-99]()

---

## Integration with Framework

### Algorithm Instantiation Flow

```mermaid
graph TB
    Scenario["MARLScenario<br/>algorithms Dict"]
    AgentIF["AgentInterface<br/>_init_policy()"]
    StrategySpec["StrategySpec<br/>policy_cls()"]
    PolicyInst["Policy Instance<br/>compute_action()"]
    TrainerInst["Trainer Instance<br/>step()"]
    
    Scenario -->|"algorithms config"| AgentIF
    AgentIF -->|"create_spec()"| StrategySpec
    StrategySpec -->|"instantiate"| PolicyInst
    AgentIF -->|"instantiate"| TrainerInst
    
    TrainerInst -.->|"updates"| PolicyInst
```

**Instantiation Steps:**

1. **Scenario Definition**: User specifies `algorithms` dict in `MARLScenario`
2. **Agent Creation**: `IndependentAgent` receives algorithm configuration
3. **Strategy Spec**: `StrategySpec` is created to manage policy instances
4. **Policy Creation**: Policy class instantiated with observation/action spaces
5. **Trainer Creation**: Trainer class instantiated with policy reference

### Device Management

Policies support flexible device placement via the `to()` method at [malib/rl/common/policy.py:259-304]():

- Automatically detects CUDA availability from `custom_config["use_cuda"]`
- Moves all registered networks to specified device
- Supports both in-place updates and copy-based device transfer
- Handles CPU ↔ GPU transitions seamlessly

**Device Transfer:**

```python
# Move policy to GPU (in-place)
policy.to("cuda", use_copy=False)

# Create CPU copy of GPU policy
cpu_policy = policy.to("cpu", use_copy=True)
```

Sources: [malib/rl/common/policy.py:259-304](), [examples/run_gym.py:36-99]()

---

## Preprocessor Integration

All policies inherit observation preprocessing capabilities through the `_preprocessor` attribute initialized at [malib/rl/common/policy.py:75-78]().

### Preprocessor Creation

```mermaid
graph LR
    ObsSpace["observation_space<br/>(gym.Space)"]
    GetPreproc["get_preprocessor()<br/>(utils/preprocessor)"]
    PreprocCls["Preprocessor Class"]
    PreprocInst["Preprocessor Instance"]
    
    ObsSpace --> GetPreproc
    GetPreproc --> PreprocCls
    PreprocCls --> PreprocInst
    
    PreprocInst -->|"transform()"| FlatObs["Flattened<br/>Observation"]
```

**Preprocessing Modes:**

| Mode | Purpose | Output Shape |
|------|---------|--------------|
| `"flatten"` | Flatten structured observations | 1D tensor |
| `"dict"` | Preserve dictionary structure | Dict of tensors |
| `"image"` | CNN-compatible image preprocessing | (C, H, W) tensor |

The preprocessing mode is specified in `custom_config["preprocess_mode"]` during policy initialization.

Sources: [malib/rl/common/policy.py:75-78]()

---

## Action Distribution

Policies use the `dist_fn` attribute (initialized at [malib/rl/common/policy.py:98-102]()) to create action distributions appropriate for the action space.

### Distribution Types

```mermaid
graph TB
    ActionSpace["action_space"]
    DistFactory["make_proba_distribution()"]
    
    ActionSpace --> DistFactory
    
    DistFactory --> Discrete["DiagGaussianDistribution<br/>(spaces.Discrete)"]
    DistFactory --> Box["DiagGaussianDistribution<br/>(spaces.Box)"]
    DistFactory --> MultiDiscrete["MultiCategoricalDistribution<br/>(spaces.MultiDiscrete)"]
    DistFactory --> MultiBinary["BernoulliDistribution<br/>(spaces.MultiBinary)"]
    
    Discrete -->|"sample()"| DiscreteAction["Discrete Actions"]
    Box -->|"sample()"| ContinuousAction["Continuous Actions"]
    MultiDiscrete -->|"sample()"| MultiAction["Multi-Discrete Actions"]
    MultiBinary -->|"sample()"| BinaryAction["Binary Actions"]
```

**Distribution Configuration:**

- `use_sde`: Enable State-Dependent Exploration for continuous actions
- `dist_kwargs`: Additional distribution-specific parameters (e.g., log_std bounds)

Distributions are created via `make_proba_distribution()` from `malib.common.distributions`.

Sources: [malib/rl/common/policy.py:98-102]()

---

## State Serialization

The policy state management system supports saving and loading model checkpoints through a unified interface.

### State Handler Dictionary

```mermaid
graph TB
    Policy["Policy"]
    StateDict["_state_handler_dict"]
    
    Actor["actor<br/>(nn.Module)"]
    Critic["critic<br/>(nn.Module)"]
    TargetActor["target_actor<br/>(nn.Module)"]
    Counter["global_step<br/>(SimpleObject)"]
    
    Policy --> StateDict
    StateDict --> Actor
    StateDict --> Critic
    StateDict --> TargetActor
    StateDict --> Counter
    
    Actor -->|"state_dict()"| ActorWeights["Actor Weights"]
    Critic -->|"state_dict()"| CriticWeights["Critic Weights"]
    TargetActor -->|"state_dict()"| TargetWeights["Target Weights"]
    Counter -->|"state_dict()"| CounterValue["Step Count"]
```

**Serialization Methods:**

| Method | Purpose | Usage |
|--------|---------|-------|
| `register_state(obj, name)` | Register component for serialization | Called in `__init__` |
| `state_dict()` | Export all registered states | Called by `save()` |
| `load_state_dict(dict)` | Import states from dict | Called by `load()` |
| `save(path, global_step)` | Save checkpoint to disk | Training checkpoints |
| `load(path)` | Load checkpoint from disk | Restore training |

The `SimpleObject` wrapper at [malib/rl/common/policy.py:38-56]() allows non-module objects (e.g., integers, floats) to be included in state serialization using the same interface as `torch.nn.Module`.

Sources: [malib/rl/common/policy.py:38-56](), [malib/rl/common/policy.py:148-250]()

---

## Parameter Management

Policies expose trainable parameters through the `parameters()` method at [malib/rl/common/policy.py:306-312]() for optimizer integration.

### Parameter Access

```mermaid
graph LR
    Policy["Policy"]
    RegisteredNets["_registered_networks"]
    
    Policy --> RegisteredNets
    
    RegisteredNets --> ActorParams["actor.parameters()"]
    RegisteredNets --> CriticParams["critic.parameters()"]
    
    ActorParams --> Optimizer["Optimizer<br/>(Adam, SGD, etc.)"]
    CriticParams --> Optimizer
    
    Optimizer -->|"step()"| UpdatedParams["Updated Parameters"]
    UpdatedParams -->|"update_parameters()"| Policy
```

**Parameter Synchronization:**

The `update_parameters()` method at [malib/rl/common/policy.py:314-324]() enables distributed parameter synchronization:

1. Retrieve parameters from `ParameterServer`
2. Call `update_parameters(parameter_dict)`
3. Copy parameter data into local networks

This mechanism supports the distributed training architecture where multiple workers update a centralized parameter server.

Sources: [malib/rl/common/policy.py:306-324]()

---

## Algorithm Categories

The library organizes algorithms into four main categories based on their learning paradigm and use case:

### Category Overview

| Category | Algorithms | Common Characteristics |
|----------|-----------|------------------------|
| **Value-Based** | DQN, QMIX | Off-policy, value function approximation, discrete actions |
| **Policy Gradient** | PG, A2C, PPO | On-policy, direct policy optimization, continuous/discrete |
| **Actor-Critic** | SAC, Discrete SAC, MADDPG | Hybrid approach, separate actor/critic networks |
| **Multi-Agent** | COMA, MAPPO | Multi-agent coordination, centralized training |

For detailed documentation of each algorithm category:
- Value-based methods: See [Value-Based Algorithms](#5.1)
- Policy gradient methods: See [Policy Gradient Algorithms](#5.2)
- Multi-agent methods: See [Multi-Agent Algorithms](#5.3)

Sources: [docs/source/api/malib.rl.rst:1-27]()

---

## Usage Example

Below is a complete example showing how to configure and use an algorithm from the library:

```python
from malib.agent import IndependentAgent
from malib.scenarios.marl_scenario import MARLScenario
from malib.rl.dqn import DQNPolicy, DQNTrainer, DEFAULT_CONFIG

# Configure trainer
trainer_config = DEFAULT_CONFIG["training_config"].copy()
trainer_config["total_timesteps"] = int(1e6)
trainer_config["use_cuda"] = True

# Configure training agent
training_config = {
    "type": IndependentAgent,
    "trainer_config": trainer_config,
    "custom_config": {},
}

# Define algorithm mapping
algorithms = {
    "default": (
        DQNPolicy,          # Policy class
        DQNTrainer,         # Trainer class
        {},                 # Model config (default)
        {"use_cuda": True}  # Custom config
    )
}

# Create scenario
scenario = MARLScenario(
    name="my_experiment",
    algorithms=algorithms,
    training_config=training_config,
    # ... other configuration
)
```

This configuration pattern applies to all algorithms in the library. Simply replace `DQNPolicy` and `DQNTrainer` with the desired algorithm classes.

Sources: [examples/run_gym.py:36-99]()

---

## Dependencies

The algorithm library relies on the following dependencies:

| Dependency | Version | Purpose |
|-----------|---------|---------|
| `torch` | - | Neural network implementation |
| `gym` | 0.23.0 | Environment interface, action/observation spaces |
| `ray` | 1.13.0 | Distributed execution |
| `tensorboard` | - | Training metrics logging |

Additional algorithm-specific dependencies are documented in their respective sections ([#5.1](#5.1), [#5.2](#5.2), [#5.3](#5.3)).

Sources: [docs/requirements.txt:1-27]()

---

