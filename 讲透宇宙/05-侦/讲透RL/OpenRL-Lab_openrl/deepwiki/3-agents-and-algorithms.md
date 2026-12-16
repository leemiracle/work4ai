<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRL-Lab/openrl · page 3 Agents and Algorithms · fetched 2026-11-13 -->

# Agents and Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cartpole/callbacks.yaml](examples/cartpole/callbacks.yaml)
- [openrl/drivers/onpolicy_driver.py](openrl/drivers/onpolicy_driver.py)
- [openrl/drivers/rl_driver.py](openrl/drivers/rl_driver.py)
- [openrl/modules/common/ppo_net.py](openrl/modules/common/ppo_net.py)
- [openrl/runners/common/ppo_agent.py](openrl/runners/common/ppo_agent.py)
- [openrl/runners/common/rl_agent.py](openrl/runners/common/rl_agent.py)
- [openrl/utils/callbacks/__init__.py](openrl/utils/callbacks/__init__.py)
- [openrl/utils/callbacks/callbacks.py](openrl/utils/callbacks/callbacks.py)
- [openrl/utils/callbacks/callbacks_factory.py](openrl/utils/callbacks/callbacks_factory.py)
- [openrl/utils/callbacks/eval_callback.py](openrl/utils/callbacks/eval_callback.py)
- [openrl/utils/callbacks/processbar_callback.py](openrl/utils/callbacks/processbar_callback.py)
- [openrl/utils/callbacks/stop_callback.py](openrl/utils/callbacks/stop_callback.py)

</details>



This document provides an overview of the reinforcement learning agents and algorithms available in the OpenRL framework. It explains the architecture of agents, their relationship with algorithms, and how they work together during the training process. For environment-related information, see [Environment System](#2), and for training infrastructure details, see [Training Infrastructure](#4).

## 1. Overview of Agent Architecture

In OpenRL, agents are high-level components that encapsulate the reinforcement learning process. They coordinate environment interactions, network updates, and training procedures. Each agent implements a specific algorithm and provides a consistent interface for training and inference.

```mermaid
classDiagram
    class BaseAgent {
        <<abstract>>
        +act()
        +train()
        +reset()
    }
    
    class RLAgent {
        +net: BaseNet
        +_env: Environment
        +_cfg: Config
        +save()
        +load()
        +set_env()
    }
    
    class PPOAgent {
        +train()
        +act()
    }
    
    class DQNAgent {
        +train()
        +act()
    }
    
    class VDNAgent {
        +train()
        +act()
    }
    
    BaseAgent <|-- RLAgent
    RLAgent <|-- PPOAgent
    RLAgent <|-- DQNAgent
    RLAgent <|-- VDNAgent
```

The agent hierarchy starts with a base agent class that defines the fundamental interface. The `RLAgent` class extends this with functionality common to all reinforcement learning agents, while specialized agents like `PPOAgent`, `DQNAgent`, and `VDNAgent` implement specific algorithms.

Sources: [openrl/runners/common/rl_agent.py:35-214](), [openrl/runners/common/ppo_agent.py:39-158]()

## 2. Agents and Neural Networks

Agents work with neural networks that implement the policy and/or value functions. Each agent type is associated with a specific network architecture suited for the corresponding algorithm.

```mermaid
flowchart TD
    subgraph "Agent"
        A["RLAgent"] --> B["PPOAgent"]
        A --> C["DQNAgent"]
        A --> D["VDNAgent"]
    end
    
    subgraph "Neural Network"
        E["BaseNet"] --> F["PPONet"]
        E --> G["QNetwork"]
        E --> H["VDNNetwork"]
    end
    
    subgraph "Module"
        I["BaseModule"] --> J["PPOModule"]
        I --> K["DQNModule"]
        I --> L["VDNModule"]
    end
    
    B --- F
    C --- G
    D --- H
    
    F --- J
    G --- K
    H --- L
```

Each agent contains a network component that handles the neural network operations. For example, the `PPOAgent` uses `PPONet`, which contains a `PPOModule` that implements the actual network architecture.

Sources: [openrl/runners/common/ppo_agent.py:40-62](), [openrl/modules/common/ppo_net.py:50-144]()

## 3. The Training Process

The training process involves interaction between the agent, algorithm, environment, and data buffer. The following diagram illustrates this process for the PPO algorithm:

```mermaid
sequenceDiagram
    participant Agent as "PPOAgent"
    participant Driver as "OnPolicyDriver"
    participant Env as "Environment"
    participant Buffer as "ReplayBuffer"
    participant Algorithm as "PPOAlgorithm"
    
    Agent->>Driver: run()
    Driver->>Env: reset()
    Env-->>Driver: initial observations
    Driver->>Buffer: init_buffer(observations)
    
    loop For each episode
        loop For each step in episode_length
            Driver->>Algorithm: get_actions(observations)
            Algorithm-->>Driver: actions, values, log_probs
            Driver->>Env: step(actions)
            Env-->>Driver: next_obs, rewards, dones, infos
            Driver->>Buffer: add2buffer(data)
        end
        
        Driver->>Algorithm: compute_returns()
        Driver->>Algorithm: train(buffer.data)
        Algorithm-->>Driver: train_infos
        Driver->>Buffer: after_update()
    end
    
    Driver-->>Agent: training complete
```

During training, the agent creates an appropriate driver (on-policy for PPO, off-policy for DQN/VDN), which handles the interaction loop between the environment and the algorithm. The driver collects experiences from the environment, stores them in a buffer, and periodically updates the policy using the algorithm.

Sources: [openrl/runners/common/ppo_agent.py:64-132](), [openrl/drivers/onpolicy_driver.py:32-279](), [openrl/drivers/rl_driver.py:27-180]()

## 4. Available Algorithms

OpenRL provides several reinforcement learning algorithms that can be used with appropriate agents:

| Algorithm | Description | Agent Type | Suitable Environments |
|-----------|-------------|------------|------------------------|
| PPO (Proximal Policy Optimization) | On-policy algorithm using a clipped surrogate objective function | PPOAgent | Continuous and discrete action spaces |
| DQN (Deep Q-Network) | Off-policy algorithm for value-based learning | DQNAgent | Discrete action spaces |
| VDN (Value Decomposition Network) | Multi-agent algorithm for cooperative tasks | VDNAgent | Multi-agent environments |

Each algorithm is implemented as a separate class that inherits from `BaseAlgorithm`. For detailed explanations of each algorithm, refer to the corresponding subpages: [PPO](#3.1), [DQN](#3.2), and [VDN](#3.3).

## 5. Using Callbacks with Agents

OpenRL provides a comprehensive callback system that allows you to monitor and control the training process. Callbacks can be used to implement features like model checkpointing, early stopping, and evaluation.

```mermaid
flowchart TD
    subgraph "Callback Hierarchy"
        A["BaseCallback"] --> B["EventCallback"]
        A --> C["CallbackList"]
        A --> D["ConvertCallback"]
        B --> E["EvalCallback"]
        B --> F["EveryNTimesteps"]
    end
    
    subgraph "Stopping Conditions"
        G["StopTrainingOnRewardThreshold"]
        H["StopTrainingOnMaxEpisodes"]
        I["StopTrainingOnNoModelImprovement"]
    end
    
    subgraph "Other Callbacks"
        J["CheckpointCallback"]
        K["ProgressBarCallback"]
    end
    
    E --- G
    E --- H
    E --- I
    F --- J
```

Callbacks are triggered at specific points during training, such as before/after steps, rollouts, or training. Multiple callbacks can be combined using `CallbackList` to create sophisticated monitoring and control logic.

Sources: [openrl/utils/callbacks/callbacks.py:14-309](), [openrl/utils/callbacks/callbacks_factory.py:1-68](), [openrl/utils/callbacks/eval_callback.py:53-285](), [openrl/utils/callbacks/stop_callback.py:23-154]()

### 5.1 Example Callback Configuration

Here's an example of how to configure callbacks in a YAML file:

```yaml
callbacks:
  - id: "ProgressBarCallback"
  - id: "StopTrainingOnMaxEpisodes"
    args: {
      "max_episodes": 25,
      "verbose": 1,
    }
  - id: "EvalCallback"
    args: {
      "eval_env": { "id": "CartPole-v1","env_num": 5 },
      "n_eval_episodes": 5,
      "eval_freq": 500,
      "log_path": "./results/eval_log_path",
      "best_model_save_path": "./results/best_model/",
      "deterministic": true,
      "render": false,
      "callbacks_on_new_best": [
        {
          id: "StopTrainingOnRewardThreshold",
          args: {
            "reward_threshold": 500,
            "verbose": 1,
          }
        }
      ]
    }
```

This configuration creates a progress bar, limits training to 25 episodes, and periodically evaluates the agent, stopping training if a reward threshold is reached.

Sources: [examples/cartpole/callbacks.yaml:1-64]()

## 6. Agent API Examples

### 6.1 Creating and Training a PPO Agent

```python
from openrl.envs.common import make
from openrl.modules.common import PPONet
from openrl.runners.common import PPOAgent

# Create environment
env = make("CartPole-v1", env_num=4)

# Create network
net = PPONet(env)

# Create agent
agent = PPOAgent(net, env)

# Train agent
agent.train(total_time_steps=10000)

# Save trained agent
agent.save("./trained_agent")
```

### 6.2 Using a Trained Agent for Inference

```python
from openrl.envs.common import make
from openrl.modules.common import PPONet
from openrl.runners.common import PPOAgent

# Create environment
env = make("CartPole-v1", env_num=1)

# Create network and agent
net = PPONet(env)
agent = PPOAgent(net, env)

# Load trained weights
agent.load("./trained_agent")

# Use agent for inference
obs = env.reset()
while True:
    action, _ = agent.act(obs, deterministic=True)
    obs, reward, done, info = env.step(action)
    if done:
        break
```

## 7. Advanced Features

### 7.1 RNN Support

OpenRL agents support recurrent neural networks for handling partially observable environments. The `PPONet` class demonstrates this with its handling of RNN states:

```python
# Reset RNN states when episodes end
def reset_rnn_states(rnn_states, episode_starts, env_num, agent_num, rnn_layers, hidden_size):
    episode_starts = np.repeat(copy.copy(episode_starts), agent_num)
    episode_starts = episode_starts[:, None, None]
    mask = 1 - episode_starts
    rnn_states *= mask
    return rnn_states
```

Sources: [openrl/modules/common/ppo_net.py:33-47](), [openrl/modules/common/ppo_net.py:112-119]()

### 7.2 Multi-Agent Support

OpenRL supports multi-agent environments through agents like `VDNAgent`. These agents can handle multiple agents cooperating or competing in the same environment, with specialized algorithms for multi-agent learning.

## 8. Summary

The Agents and Algorithms system is a core component of OpenRL, providing a flexible framework for implementing and experimenting with various reinforcement learning approaches. The modular design allows for easy extension with new algorithms while maintaining a consistent interface for training and inference.

---

