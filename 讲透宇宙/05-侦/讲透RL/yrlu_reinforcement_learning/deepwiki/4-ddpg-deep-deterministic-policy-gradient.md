<!-- source: DeepWiki mcp.deepwiki.com · repo yrlu/reinforcement_learning · page 4 DDPG (Deep Deterministic Policy Gradient) · fetched 2026-12-07 -->

# DDPG (Deep Deterministic Policy Gradient)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ddpg/README.md](ddpg/README.md)
- [ddpg/actor.py](ddpg/actor.py)
- [ddpg/critic.py](ddpg/critic.py)
- [ddpg/imgs/ddpg_plot.png](ddpg/imgs/ddpg_plot.png)
- [ddpg/pendulum_ddpg.py](ddpg/pendulum_ddpg.py)

</details>



## Purpose and Scope

This document covers the DDPG (Deep Deterministic Policy Gradient) implementation in the reinforcement learning repository, specifically designed for continuous control tasks. DDPG combines the actor-critic approach with experience replay and target networks to enable stable learning in continuous action spaces. The implementation is tested on the Pendulum-v0 environment from OpenAI Gym.

For discrete action space algorithms, see [DQN](#3). For other actor-critic methods with discrete actions, see [A3C](#2). For basic policy gradient methods, see [Policy Gradient Methods](#5).

## Algorithm Overview

DDPG extends the Deep Q-Network (DQN) approach to continuous action spaces by using an actor-critic architecture. The algorithm maintains four neural networks: an online actor, a target actor, an online critic, and a target critic. It uses experience replay for sample efficiency and soft target updates for training stability.

```mermaid
graph TB
    subgraph "DDPG Core Components"
        A[ActorNetwork] --> B["action_values (π(s))"]
        C[CriticNetwork] --> D["q_value Q(s,a)"]
        E[OUProcess] --> F["exploration_noise"]
        G[ExpReplay] --> H["experience_buffer"]
    end
    
    subgraph "Target Networks"
        A_T[actor_target] --> B_T["action_values_target"]
        C_T[critic_target] --> D_T["q_value_target"] 
    end
    
    subgraph "Training Process"
        I["current_state"] --> A
        B --> J["selected_action"]
        F --> K["noisy_action"]
        J --> L["environment_step"]
        K --> L
        L --> M["next_state, reward"]
        M --> G
        G --> N["batch_sampling"]
        N --> O["actor_critic_update"]
    end
    
    A --> A_T
    C --> C_T
    O --> P["soft_target_update"]
    P --> A_T
    P --> C_T
```

Sources: [ddpg/README.md:1-14](), [ddpg/pendulum_ddpg.py:58-104]()

## Core Network Architectures

### Actor Network Implementation

The `ActorNetwork` class implements a deterministic policy that maps states to continuous actions. It uses a three-layer fully connected architecture with ReLU activations and tanh output to bound actions.

```mermaid
graph LR
    subgraph "ActorNetwork Class Structure"
        A["input_s [None, state_size]"] --> B["fc1 (400 units, ReLU)"]
        B --> C["fc2 (300 units, ReLU)"]
        C --> D["out (action_size, tanh)"]
        D --> E["action_values"]
    end
    
    subgraph "Target Network"
        A_T["input_s_target"] --> B_T["fc1_target"]
        B_T --> C_T["fc2_target"] 
        C_T --> D_T["out_target"]
        D_T --> E_T["action_values_target"]
    end
    
    subgraph "Training Components"
        F["action_gradients"] --> G["actor_gradients"]
        G --> H["optimize (Adam)"]
        I["update_target_op"] --> J["soft_update (τ=0.001)"]
    end
```

| Method | Purpose | Parameters |
|--------|---------|------------|
| `get_action()` | Execute policy | `state, sess` |
| `get_action_target()` | Target network policy | `state, sess` |
| `train()` | Update actor parameters | `state, action_gradients, sess` |
| `update_target()` | Soft target update | `sess` |

Sources: [ddpg/actor.py:16-67]()

### Critic Network Implementation

The `CriticNetwork` class implements the Q-function approximator that estimates action-values for state-action pairs. It concatenates state and action inputs after the first hidden layer.

```mermaid
graph LR
    subgraph "CriticNetwork Architecture"
        A["input_s [None, state_size]"] --> B["fc1 (400 units, ReLU)"]
        C["action [None, action_size]"] --> D["concat(fc1, action)"]
        B --> D
        D --> E["fc2 (300 units, ReLU)"]
        E --> F["out (1 unit, linear)"]
        F --> G["q_value"]
    end
    
    subgraph "Loss Components"
        H["target"] --> I["MSE_loss"]
        G --> I
        J["l2_regularization"] --> K["total_loss"]
        I --> K
    end
    
    subgraph "Gradients"
        G --> L["action_gradients ∂Q/∂a"]
        L --> M["actor_training"]
    end
```

Sources: [ddpg/critic.py:15-77]()

## Training Pipeline

The DDPG training process integrates all components through the main training loop in `pendulum_ddpg.py`. The system alternates between environment interaction and network updates.

```mermaid
flowchart TD
    A["env.reset()"] --> B["current_state"]
    B --> C{"Evaluation Episode?"}
    C -->|Yes| D["agent.get_action()"]
    C -->|No| E["agent.get_action_noise()"]
    D --> F["env.step(action)"]
    E --> F
    F --> G["next_state, reward, done"]
    G --> H["agent.add_step()"]
    H --> I["agent.learn_batch()"]
    I --> J{"Episode Done?"}
    J -->|No| K["current_state = next_state"]
    K --> C
    J -->|Yes| L["summarize(cum_reward)"]
    L --> M{"More Episodes?"}
    M -->|Yes| A
    M -->|No| N["Training Complete"]
    
    subgraph "DDPG Learning Components"
        O[ExpReplay] --> P["sample_batch()"]
        Q[ActorNetwork] --> R["policy_update"]
        S[CriticNetwork] --> T["value_update"]
        U[OUProcess] --> V["exploration_noise"]
    end
    
    I --> O
    I --> Q
    I --> S
    E --> U
```

Sources: [ddpg/pendulum_ddpg.py:58-89]()

## Hyperparameters and Configuration

The DDPG implementation uses carefully tuned hyperparameters for the Pendulum-v0 environment:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `ACTOR_LEARNING_RATE` | 0.0001 | Actor network learning rate |
| `CRITIC_LEARNING_RATE` | 0.001 | Critic network learning rate |
| `GAMMA` | 0.99 | Discount factor |
| `TAU` | 0.001 | Soft target update rate |
| `MEM_SIZE` | 1,000,000 | Experience replay buffer size |
| `BATCH_SIZE` | 64 | Training batch size |
| `MAX_STEPS` | 200 | Maximum steps per episode |

The networks use identical architectures with 400 and 300 hidden units respectively, initialized using variance scaling for hidden layers and uniform initialization for output layers.

Sources: [ddpg/pendulum_ddpg.py:35-48]()

## Experience Replay Integration

DDPG leverages the `ExpReplay` class from the shared infrastructure to store and sample experiences. The replay buffer stores transitions as `Step` objects containing state, action, next state, reward, and done flag.

```mermaid
graph TB
    subgraph "Experience Collection"
        A["Environment Step"] --> B["Step(cur_state, action, next_state, reward, done)"]
        B --> C["agent.add_step()"]
        C --> D["ExpReplay.add_step()"]
    end
    
    subgraph "Batch Learning"
        E["agent.learn_batch()"] --> F["ExpReplay.get_batch()"]
        F --> G["Random Sample (batch_size=64)"]
        G --> H["Critic Training"]
        G --> I["Actor Training"]
    end
    
    subgraph "Buffer Management"
        J["MEM_SIZE=1M"] --> K["Circular Buffer"]
        L["start_mem=10K"] --> M["Initial Fill"]
        N["kth=-1"] --> O["Most Recent"]
    end
    
    D --> K
    M --> F
```

Sources: [ddpg/pendulum_ddpg.py:97](), [ddpg/pendulum_ddpg.py:77-82]()

## Noise Process for Exploration

The implementation uses an Ornstein-Uhlenbeck (OU) process for structured exploration in continuous action spaces. The `OUProcess` class generates temporally correlated noise that encourages exploration while maintaining action coherence.

```mermaid
graph LR
    subgraph "Exploration Strategy"
        A["OUProcess(ACTION_SIZE)"] --> B["Temporal Correlation"]
        B --> C["agent.get_action_noise()"]
        C --> D["π(s) + ε_t"]
        D --> E["Bounded Action"]
    end
    
    subgraph "Noise Decay"
        F["rate = (NUM_EPISODES-i)/NUM_EPISODES"] --> G["Decaying Exploration"]
        G --> H["Less Noise Over Time"]
    end
    
    subgraph "Evaluation Mode"
        I["(i % EVALUATE_EVERY) == 0"] --> J["agent.get_action()"]
        J --> K["No Noise Added"]
    end
    
    C --> F
    A --> I
```

The noise decay mechanism reduces exploration over training episodes, with periodic evaluation episodes that use the deterministic policy without noise.

Sources: [ddpg/pendulum_ddpg.py:96](), [ddpg/pendulum_ddpg.py:70-73]()

## Target Network Updates

Both actor and critic networks maintain target versions that are updated using soft updates with parameter `tau=0.001`. This provides training stability by using slowly changing target values.

```mermaid
graph TD
    subgraph "Soft Target Updates"
        A["θ_target = τ * θ + (1-τ) * θ_target"]
        B["Actor Target Update"] --> C["actor_variables_target"]
        D["Critic Target Update"] --> E["critic_variables_target"]
    end
    
    subgraph "Update Frequency"
        F["Every Training Step"] --> G["update_target()"]
        G --> B
        G --> D
    end
    
    subgraph "Target Usage"
        H["Target Actor"] --> I["Next Action a'"]
        J["Target Critic"] --> K["Target Q-Value"]
        I --> K
        K --> L["TD Target = r + γ*Q'(s',a')"]
    end
```

Sources: [ddpg/actor.py:33-34](), [ddpg/critic.py:34]()

---

