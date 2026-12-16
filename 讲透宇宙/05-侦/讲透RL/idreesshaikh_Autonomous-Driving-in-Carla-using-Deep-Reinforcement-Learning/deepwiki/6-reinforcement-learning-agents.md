<!-- source: DeepWiki mcp.deepwiki.com · repo idreesshaikh/Autonomous-Driving-in-Carla-using-Deep-Reinforcement-Learning · page 6 Reinforcement Learning Agents · fetched 2026-12-07 -->

# Reinforcement Learning Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [networks/off_policy/ddqn/agent.py](networks/off_policy/ddqn/agent.py)
- [networks/off_policy/ddqn/dueling_dqn.py](networks/off_policy/ddqn/dueling_dqn.py)
- [networks/off_policy/replay_buffer.py](networks/off_policy/replay_buffer.py)
- [networks/on_policy/ppo/agent.py](networks/on_policy/ppo/agent.py)

</details>



This page provides an overview of the reinforcement learning (RL) agents implemented in this autonomous driving system. We'll examine the architecture and implementation of both the continuous and discrete control agents, their components, and how they interact with the CARLA environment. For detailed information about the specific implementations of PPO and DDQN, see [PPO Implementation](#6.1) and [DDQN Implementation](#6.2) respectively.

## Overview

The system implements two different reinforcement learning algorithms for autonomous driving:

1. **Proximal Policy Optimization (PPO)** - For continuous action spaces
2. **Dueling Deep Q-Network (DDQN)** - For discrete action spaces

Each agent is designed to learn optimal driving behaviors through interactions with the CARLA environment, using preprocessed visual inputs from the VAE encoder to make driving decisions.

```mermaid
graph TD
    subgraph "RL Agents Architecture Overview"
        CarlaEnv[("CARLA Environment")]
        
        subgraph "Agent Selection"
            ActionType{"Action Type?"}
            ActionType -->|"Continuous (steering, throttle)"| PPO
            ActionType -->|"Discrete (predefined actions)"| DDQN
        end
        
        subgraph "PPO Components"
            PPO["PPOAgent Class"] --> ActorCritic["ActorCritic Network"]
            PPO --> PPOBuffer["Buffer Class"]
        end
        
        subgraph "DDQN Components"
            DDQN["DQNAgent Class"] --> DuelingDQN["DuelingDQnetwork Class"]
            DDQN --> ReplayBuffer["ReplayBuffer Class"]
        end
        
        VAE["Variational Autoencoder"] --> PPO
        VAE --> DDQN
        
        PPO --> CarlaEnv
        DDQN --> CarlaEnv
    end
```

Sources: [networks/on_policy/ppo/agent.py:28-52](), [networks/off_policy/ddqn/agent.py:9-24]()

## Agent Components

Both reinforcement learning implementations consist of multiple components that work together to enable learning and decision-making:

```mermaid
classDiagram
    class PPOAgent {
        +Buffer memory
        +ActorCritic policy
        +ActorCritic old_policy
        +get_action()
        +learn()
        +save()
        +load()
    }
    
    class Buffer {
        +observation[]
        +actions[]
        +log_probs[]
        +rewards[]
        +dones[]
        +clear()
    }
    
    class DQNAgent {
        +ReplayBuffer replay_buffer
        +DuelingDQnetwork q_network_eval
        +DuelingDQnetwork q_network_target
        +get_action()
        +learn()
        +save_model()
        +load_model()
    }
    
    class ReplayBuffer {
        +state_memory
        +new_state_memory
        +action_memory
        +reward_memory
        +terminal_memory
        +save_transition()
        +sample_buffer()
    }
    
    class DuelingDQnetwork {
        +Linear1
        +V (value stream)
        +A (advantage stream)
        +forward()
        +save_checkpoint()
        +load_checkpoint()
    }
    
    PPOAgent --> Buffer: contains
    DQNAgent --> ReplayBuffer: contains
    DQNAgent --> DuelingDQnetwork: contains 2 instances
```

Sources: [networks/on_policy/ppo/agent.py:12-26](), [networks/on_policy/ppo/agent.py:28-52](), [networks/off_policy/ddqn/agent.py:9-24](), [networks/off_policy/replay_buffer.py:7-43](), [networks/off_policy/ddqn/dueling_dqn.py:8-42]()

## PPO Agent

The Proximal Policy Optimization agent is designed for continuous control tasks, allowing precise management of steering and throttle. PPO is an on-policy algorithm that directly learns a policy (mapping from states to actions).

### Architecture

The PPO implementation consists of:

1. **PPOAgent class** - Main class that handles agent interactions and learning
2. **Buffer class** - Stores trajectories for on-policy learning
3. **ActorCritic network** - Neural network that outputs both action distributions and value estimates

### Key Features

- Maintains two policy networks: current policy and old policy
- Uses a clipped objective function to prevent too large policy updates
- Employs action standard deviation decay to balance exploration and exploitation
- Stores complete trajectories in memory for on-policy updates

### Data Flow

```mermaid
sequenceDiagram
    participant Env as "CARLA Environment"
    participant VAE as "VAE Encoder"
    participant Agent as "PPOAgent"
    participant Buffer as "Memory Buffer"
    participant ActorCritic as "ActorCritic Network"
    
    Env->>VAE: Raw observation
    VAE->>Agent: Encoded state
    Agent->>ActorCritic: Forward encoded state
    ActorCritic->>Agent: Action distribution
    Agent->>Buffer: Store (state, action, log_prob)
    Agent->>Env: Execute action
    Env->>Agent: Reward, next state, done
    Agent->>Buffer: Store reward, done
    
    loop For each update iteration
        Agent->>Buffer: Get stored trajectories
        Agent->>ActorCritic: Update policy
        Agent->>ActorCritic: Copy updated weights to old policy
    end
    
    Agent->>Buffer: Clear memory
```

Sources: [networks/on_policy/ppo/agent.py:28-148]()

## DDQN Agent

The Dueling Deep Q-Network agent is designed for discrete action spaces, where the vehicle chooses from predefined actions. DDQN is an off-policy algorithm that learns a value function to determine the best action.

### Architecture

The DDQN implementation consists of:

1. **DQNAgent class** - Main class that manages action selection and learning
2. **ReplayBuffer class** - Stores experiences for off-policy learning
3. **DuelingDQnetwork class** - Neural network with separate value and advantage streams

### Key Features

- Employs dueling architecture with separate value and advantage streams
- Uses epsilon-greedy exploration strategy with decaying epsilon
- Maintains two networks: evaluation and target networks
- Periodically copies weights from evaluation to target network
- Stores transitions in replay buffer for experience replay

### Data Flow

```mermaid
sequenceDiagram
    participant Env as "CARLA Environment"
    participant VAE as "VAE Encoder"
    participant Agent as "DQNAgent"
    participant EvalNet as "Evaluation Network"
    participant TargetNet as "Target Network"
    participant Buffer as "Replay Buffer"
    
    Env->>VAE: Raw observation
    VAE->>Agent: Encoded state
    
    alt Exploration (random action)
        Agent->>Agent: Select random action with probability ε
    else Exploitation
        Agent->>EvalNet: Forward encoded state
        EvalNet->>Agent: Q-values
        Agent->>Agent: Select action with highest Q-value
    end
    
    Agent->>Env: Execute action
    Env->>Agent: Reward, next state, done
    Agent->>Buffer: Store (state, action, reward, next_state, done)
    
    loop Every learning step
        Agent->>Buffer: Sample batch of transitions
        Agent->>EvalNet: Compute current Q-values
        Agent->>TargetNet: Compute target Q-values
        Agent->>EvalNet: Update weights via backpropagation
    end
    
    loop Every REPLACE_NETWORK steps
        Agent->>TargetNet: Copy weights from evaluation network
    end
```

Sources: [networks/off_policy/ddqn/agent.py:9-81](), [networks/off_policy/replay_buffer.py:7-43](), [networks/off_policy/ddqn/dueling_dqn.py:8-42]()

## Agent Integration with Environment

Both agents are designed to work with the encoded state representation from the Variational Autoencoder. This integration allows the agents to process high-dimensional image data in a compact latent space representation.

```mermaid
graph TD
    subgraph "Agent Integration"
        CarlaEnv["CARLA Environment"] -->|"Raw Sensory Data"| VAE["Variational Autoencoder"]
        VAE -->|"Encoded State"| Agent["RL Agent (PPO/DDQN)"]
        Agent -->|"Action"| CarlaEnv
        CarlaEnv -->|"Reward, Next State"| Agent
        
        subgraph "State Processing"
            RawInput["Camera Image"] -->|"Encoding"| LatentVector["Latent Vector"]
            SpeedInfo["Vehicle Speed"] --> StateVector["Combined State Vector"]
            LatentVector --> StateVector
        end
        
        subgraph "Action Processing"
            Agent -->|"PPO: Continuous"| ContinuousAction["Steering, Throttle"]
            Agent -->|"DDQN: Discrete"| DiscreteAction["Predefined Actions"]
        end
    end
```

Sources: [networks/on_policy/ppo/agent.py:39-46](), [networks/off_policy/ddqn/agent.py:15-23]()

## Key Differences Between Agents

| Feature | PPO Agent | DDQN Agent |
|---------|----------|------------|
| Action Space | Continuous (steering, throttle) | Discrete (predefined actions) |
| Algorithm Type | On-policy | Off-policy |
| Memory Structure | Trajectory Buffer | Replay Buffer with random sampling |
| Network Architecture | Actor-Critic with shared features | Dueling network with value and advantage streams |
| Exploration Strategy | Action standard deviation | Epsilon-greedy with decay |
| Update Mechanism | Multiple iterations on collected trajectories | Single update per step with target network |

Sources: [networks/on_policy/ppo/agent.py:28-148](), [networks/off_policy/ddqn/agent.py:9-81]()

## Saving and Loading Models

Both agents provide mechanisms to save and load trained models, allowing for continued training and deployment of pretrained policies:

### PPO Agent

```python
# Saving a model
agent.save()  # Saves to checkpoint directory with incrementing number

# Loading a model
agent.load()  # Loads the latest checkpoint
```

Sources: [networks/on_policy/ppo/agent.py:132-148]()

### DDQN Agent

```python
# Saving a model
agent.save_model()  # Saves both evaluation and target networks

# Loading a model
agent.load_model()  # Loads both networks from checkpoints
```

Sources: [networks/off_policy/ddqn/agent.py:44-50](), [networks/off_policy/ddqn/dueling_dqn.py:37-41]()

## Common Hyperparameters

Both agents utilize several hyperparameters defined in the parameters.py file:

- **GAMMA** - Discount factor for future rewards
- **LEARNING_RATE** - Learning rate for optimization
- **BATCH_SIZE** - Batch size for training
- **MEMORY_SIZE** - Size of memory/buffer for storing experiences
- **EPSILON** - Initial exploration rate (DDQN)
- **EPSILON_DECAY** - Rate of exploration decay (DDQN)
- **POLICY_CLIP** - Clipping parameter for PPO

These parameters can be adjusted to optimize agent performance for different driving scenarios.

Sources: [networks/on_policy/ppo/agent.py:34-37](), [networks/off_policy/ddqn/agent.py:12-16]()

---

