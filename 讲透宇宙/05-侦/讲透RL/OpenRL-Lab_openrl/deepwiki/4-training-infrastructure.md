<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRL-Lab/openrl · page 4 Training Infrastructure · fetched 2026-11-13 -->

# Training Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cartpole/callbacks.yaml](examples/cartpole/callbacks.yaml)
- [openrl/algorithms/ppo.py](openrl/algorithms/ppo.py)
- [openrl/buffers/replay_data.py](openrl/buffers/replay_data.py)
- [openrl/modules/utils/util.py](openrl/modules/utils/util.py)
- [openrl/runners/common/rl_agent.py](openrl/runners/common/rl_agent.py)
- [openrl/utils/callbacks/__init__.py](openrl/utils/callbacks/__init__.py)
- [openrl/utils/callbacks/callbacks.py](openrl/utils/callbacks/callbacks.py)
- [openrl/utils/callbacks/callbacks_factory.py](openrl/utils/callbacks/callbacks_factory.py)
- [openrl/utils/callbacks/eval_callback.py](openrl/utils/callbacks/eval_callback.py)
- [openrl/utils/callbacks/processbar_callback.py](openrl/utils/callbacks/processbar_callback.py)
- [openrl/utils/callbacks/stop_callback.py](openrl/utils/callbacks/stop_callback.py)
- [tests/test_buffer/test_generator.py](tests/test_buffer/test_generator.py)
- [tests/test_buffer/test_offpolicy_generator.py](tests/test_buffer/test_offpolicy_generator.py)

</details>



The Training Infrastructure in OpenRL provides the foundation for reinforcement learning agent training. This page documents the core components that facilitate agent training, including the callback system, replay buffers, and drivers. For information about specific reinforcement learning algorithms like PPO or DQN, see [Agents and Algorithms](#3).

## Overview

The training infrastructure in OpenRL serves as the backbone that coordinates all training activities. It handles environment interactions, collects and processes experience data, manages training state, and provides hooks for monitoring and customizing the training process.

```mermaid
flowchart TD
    subgraph "Training Infrastructure"
        direction TB
        Callbacks["Callback System"] --> |"monitors"| Train["Agent Training Process"]
        ReplayBuffers["Replay Buffers"] --> |"provides data to"| Alg["Training Algorithms"]
        Drivers["Drivers"] --> |"interact with"| Env["Environments"]
        Drivers --> |"collect data for"| ReplayBuffers
        Train --> |"uses"| Drivers
        Train --> |"updates"| Alg
        Alg --> |"updates"| NeuralNets["Neural Networks"]
    end
    
    Agent["Agent Class"] --> |"orchestrates"| Train
```

Sources: [openrl/runners/common/rl_agent.py:98-104](), [openrl/buffers/replay_data.py](), [openrl/algorithms/ppo.py]()

## Agent Training Process

The training process is orchestrated by the `train` method in agent classes (e.g., `RLAgent`). The method sets up the training environment, initializes callbacks, and then iteratively collects data and updates the policy according to the algorithm's logic.

```mermaid
sequenceDiagram
    participant User
    participant Agent
    participant Driver
    participant Environment
    participant Buffer
    participant Algorithm
    
    User->>Agent: train(total_time_steps)
    Agent->>Agent: _setup_train(callbacks)
    loop Until total_time_steps
        Agent->>Driver: collect experiences
        Driver->>Environment: step(actions)
        Environment->>Driver: observations, rewards, dones
        Driver->>Buffer: add experiences
        Agent->>Buffer: compute_returns
        Agent->>Algorithm: train(buffer)
        Algorithm->>Agent: updated policy
        Agent->>Callbacks: on_step()
    end
    Agent->>Callbacks: on_training_end()
```

Sources: [openrl/runners/common/rl_agent.py:99-104]()

## Callback System

The callback system provides hooks for monitoring and customizing the training process. Callbacks can be invoked at various stages of training, such as when training starts, at each step, or when training ends.

### Callback Architecture

```mermaid
classDiagram
    BaseCallback <|-- EventCallback
    BaseCallback <|-- CallbackList
    BaseCallback <|-- ConvertCallback
    EventCallback <|-- EvalCallback
    EventCallback <|-- EveryNTimesteps
    BaseCallback <|-- ProgressBarCallback
    BaseCallback <|-- CheckpointCallback
    BaseCallback <|-- StopTrainingOnRewardThreshold
    BaseCallback <|-- StopTrainingOnMaxEpisodes
    BaseCallback <|-- StopTrainingOnNoModelImprovement
    
    class BaseCallback {
        +agent
        +training_env
        +n_calls
        +num_time_steps
        +init_callback(agent)
        +on_training_start(locals, globals)
        +on_step()
        +on_training_end()
    }
    
    class EventCallback {
        +callback
        +_on_event()
    }
    
    class CallbackList {
        +callbacks
        +stop_logic
    }
```

Sources: [openrl/utils/callbacks/callbacks.py:14-258](), [openrl/utils/callbacks/callbacks_factory.py:14-68](), [openrl/utils/callbacks/eval_callback.py:53-285](), [openrl/utils/callbacks/stop_callback.py:23-154]()

### Available Callbacks

OpenRL provides several built-in callbacks:

| Callback | Purpose |
|----------|---------|
| `ProgressBarCallback` | Displays a progress bar during training |
| `CheckpointCallback` | Saves models at regular intervals |
| `EvalCallback` | Evaluates the agent periodically during training |
| `StopTrainingOnRewardThreshold` | Stops when a reward threshold is reached |
| `StopTrainingOnMaxEpisodes` | Stops after a maximum number of episodes |
| `StopTrainingOnNoModelImprovement` | Stops when no improvement is seen |
| `EveryNTimesteps` | Triggers other callbacks every N timesteps |

Sources: [openrl/utils/callbacks/callbacks_factory.py:14-23](), [openrl/utils/callbacks/processbar_callback.py:35-66](), [openrl/utils/callbacks/eval_callback.py:53-285](), [openrl/utils/callbacks/stop_callback.py:23-154]()

### Example Configuration

Callbacks are typically configured through YAML files. Here's an example callback configuration:

```yaml
callbacks:
  - id: "ProgressBarCallback"
  - id: "StopTrainingOnMaxEpisodes"
    args: {
      "max_episodes": 25,
      "verbose": 1,
    }
  - id: "CheckpointCallback"
    args: {
        "save_freq": 500,
        "save_path": "./results/checkpoints/",
        "name_prefix": "ppo",
        "save_replay_buffer": true,
        "verbose": 2,
    }
```

This configuration sets up three callbacks: a progress bar, a stop condition based on maximum episodes, and periodic checkpointing.

Sources: [examples/cartpole/callbacks.yaml:1-64]()

### Callback Initialization

Callbacks are initialized and managed by the agent during the `_setup_train` method:

```mermaid
flowchart TD
    setup["_setup_train()"] --> init["_init_callback()"]
    init --> convert["Convert list of callbacks to CallbackList"]
    init --> progressbar["Add ProgressBarCallback if enabled"]
    init --> config["Add callbacks from configuration"]
    init --> callback.init["callback.init_callback(agent)"]
```

Sources: [openrl/runners/common/rl_agent.py:106-136](), [openrl/runners/common/rl_agent.py:137-164]()

## Replay Buffers

Replay buffers are responsible for storing and managing experience data during training. The main implementation is in the `ReplayData` class.

### Data Structure

The replay buffer stores various types of data:

- Observations (for both policy and critic)
- Actions and action log probabilities
- Rewards
- Value predictions
- Masks (for episode termination)
- RNN states (if using recurrent policies)

```mermaid
classDiagram
    class ReplayData {
        +critic_obs
        +policy_obs
        +actions
        +action_log_probs
        +rewards
        +value_preds
        +returns
        +masks
        +rnn_states
        +rnn_states_critic
        +active_masks
        +step
        +insert()
        +compute_returns()
        +feed_forward_generator()
        +recurrent_generator_v3()
    }
```

Sources: [openrl/buffers/replay_data.py:40-805]()

### Advantage Computation

The replay buffer can compute advantages and returns, which are essential for policy gradient algorithms like PPO:

```mermaid
flowchart LR
    subgraph "compute_returns"
        start["Start"] --> gae{"Use GAE?"}
        gae -->|"Yes"| compute_gae["Compute GAE"]
        gae -->|"No"| compute_returns["Compute Returns"]
        compute_gae --> end["End"]
        compute_returns --> end
    end
```

The Generalized Advantage Estimation (GAE) method provides a way to balance bias and variance in advantage estimation.

Sources: [openrl/buffers/replay_data.py:320-423](), [openrl/algorithms/ppo.py:383-409]()

### Data Generators

The buffer provides several data generators for different training scenarios:

1. `feed_forward_generator`: For standard feed-forward policies
2. `recurrent_generator_v3`: For recurrent policies
3. `naive_recurrent_generator`: For simpler recurrent architectures

These generators enable efficient mini-batch training by sampling from the collected experiences.

Sources: [openrl/buffers/replay_data.py:553-647](), [openrl/buffers/replay_data.py:425-551](), [openrl/algorithms/ppo.py:363-382]()

## Algorithm Integration

The training infrastructure seamlessly integrates with different reinforcement learning algorithms. Here's an example of integration with the PPO algorithm:

```mermaid
flowchart TD
    Buffer["Replay Buffer"] -->|"data generator"| PPO["PPO Algorithm"]
    PPO -->|"ppo_update()"| Model["Neural Network Model"]
    PPO -->|"cal_value_loss()"| ValueLoss["Value Loss Computation"]
    PPO -->|"prepare_loss()"| Loss["Policy & Value Losses"]
    Loss --> Backward["Backpropagation"]
    Backward --> Optimizer["Optimizer Step"]
```

The PPO algorithm uses the data from the replay buffer, computes policy and value losses, and updates the neural network model accordingly.

Sources: [openrl/algorithms/ppo.py:383-457](), [openrl/algorithms/ppo.py:46-176]()

## Test Infrastructure for Training Components

OpenRL provides comprehensive tests for the training infrastructure components to ensure their proper functioning:

```mermaid
flowchart LR
    TestGenerator["test_generator.py"] -->|"tests"| ReplayBuffer["Replay Buffer Generators"]
    TestOffPolicy["test_offpolicy_generator.py"] -->|"tests"| OffPolicyBuffer["Off-Policy Buffer"]
```

These tests verify the functionality of various buffer generators under different configurations.

Sources: [tests/test_buffer/test_generator.py:28-98](), [tests/test_buffer/test_offpolicy_generator.py:28-82]()

## Creating Custom Training Components

OpenRL's training infrastructure is designed to be extensible. Users can create custom callbacks, replay buffers, or even entire training algorithms by extending the base classes provided by the framework.

### Creating a Custom Callback

To create a custom callback, users need to inherit from `BaseCallback` and implement the `_on_step` method:

```python
from openrl.utils.callbacks.callbacks import BaseCallback

class MyCustomCallback(BaseCallback):
    def __init__(self, verbose=0):
        super().__init__(verbose)
        # Initialize your custom attributes here
        
    def _on_step(self) -> bool:
        # Implement your callback logic here
        # Return False to stop training, True to continue
        return True
```

Sources: [openrl/utils/callbacks/callbacks.py:14-132](), [openrl/utils/callbacks/callbacks_factory.py:26-67]()

## Conclusion

The training infrastructure in OpenRL provides a robust and flexible foundation for reinforcement learning experiments. It offers a comprehensive callback system for monitoring and customizing the training process, efficient replay buffers for experience management, and seamless integration with various reinforcement learning algorithms.

---

