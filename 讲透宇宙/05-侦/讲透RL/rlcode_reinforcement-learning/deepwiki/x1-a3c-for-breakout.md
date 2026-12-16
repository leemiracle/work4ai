<!-- source: DeepWiki mcp.deepwiki.com · repo rlcode/reinforcement-learning · extra page A3C for Breakout · fetched 2026-12-07 -->

# A3C for Breakout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3-atari/1-breakout/breakout_a3c.py](3-atari/1-breakout/breakout_a3c.py)
- [3-atari/1-breakout/play_a3c_model.py](3-atari/1-breakout/play_a3c_model.py)
- [3-atari/1-breakout/play_dqn_model.py](3-atari/1-breakout/play_dqn_model.py)
- [3-atari/1-breakout/save_model/breakout_a3c_1_actor.h5](3-atari/1-breakout/save_model/breakout_a3c_1_actor.h5)
- [3-atari/1-breakout/save_model/breakout_a3c_1_critic.h5](3-atari/1-breakout/save_model/breakout_a3c_1_critic.h5)
- [3-atari/1-breakout/save_model/breakout_a3c_2_actor.h5](3-atari/1-breakout/save_model/breakout_a3c_2_actor.h5)
- [3-atari/1-breakout/save_model/breakout_a3c_2_critic.h5](3-atari/1-breakout/save_model/breakout_a3c_2_critic.h5)
- [3-atari/1-breakout/save_model/breakout_a3c_3_actor.h5](3-atari/1-breakout/save_model/breakout_a3c_3_actor.h5)
- [3-atari/1-breakout/save_model/breakout_a3c_3_critic.h5](3-atari/1-breakout/save_model/breakout_a3c_3_critic.h5)
- [3-atari/1-breakout/save_model/breakout_a3c_4_actor.h5](3-atari/1-breakout/save_model/breakout_a3c_4_actor.h5)
- [3-atari/1-breakout/save_model/breakout_a3c_4_critic.h5](3-atari/1-breakout/save_model/breakout_a3c_4_critic.h5)
- [3-atari/1-breakout/save_model/breakout_a3c_5_actor.h5](3-atari/1-breakout/save_model/breakout_a3c_5_actor.h5)
- [3-atari/2-pong/pong_a3c.py](3-atari/2-pong/pong_a3c.py)
- [4-gym/1-mountaincar/mountaincar_dqn.py](4-gym/1-mountaincar/mountaincar_dqn.py)
- [4-gym/1-mountaincar/save_model/MountainCar_DQN.h5](4-gym/1-mountaincar/save_model/MountainCar_DQN.h5)

</details>



This page documents the implementation of the Asynchronous Advantage Actor-Critic (A3C) algorithm for the Atari Breakout game in the reinforcement learning repository. A3C is an advanced policy gradient method that utilizes multiple parallel agents to efficiently learn optimal policies. For information about other Breakout implementations like DQN, Double DQN, or Dueling DQN, see [Breakout DQN Variants](#6.1).

## Introduction to A3C

A3C is a state-of-the-art reinforcement learning algorithm developed by Google DeepMind that combines several key concepts:

- **Asynchronous**: Multiple agents interact with their own copies of the environment in parallel
- **Advantage**: Uses advantage function (A = Q(s,a) - V(s)) to reduce variance in policy updates
- **Actor-Critic**: Combines policy-based (actor) and value-based (critic) methods

The algorithm achieves superior performance by leveraging parallelization and reducing the correlation between experiences.

Sources: [3-atari/1-breakout/breakout_a3c.py:23-24](). [3-atari/1-breakout/breakout_a3c.py:35-37]()

## System Architecture

The implementation consists of a global agent that maintains the shared model parameters and multiple worker agents running in parallel threads.

### High-level Architecture Diagram

```mermaid
flowchart TD
    subgraph "Global Agent"
        GA["A3CAgent Class"]
        GA_AM["Global Actor Model"]
        GA_CM["Global Critic Model"]
        GA_OPT["Optimizers"]
    end
    
    subgraph "Worker Agents"
        A1["Agent Thread 1"]
        A2["Agent Thread 2"]
        A3["Agent Thread ..."]
        A8["Agent Thread 8"]
        
        A1_E["Environment"]
        A1_AM["Local Actor"]
        A1_CM["Local Critic"]
        
        A1 --> A1_E
        A1 --> A1_AM
        A1 --> A1_CM
    end
    
    GA --> A1
    GA --> A2
    GA --> A3
    GA --> A8
    
    A1 --> GA
    A2 --> GA
    A3 --> GA
    A8 --> GA
```

Sources: [3-atari/1-breakout/breakout_a3c.py:25-51](), [3-atari/1-breakout/breakout_a3c.py:151-153]()

### Component Relationships

```mermaid
classDiagram
    class A3CAgent {
        +actor
        +critic
        +optimizer
        +build_model()
        +actor_optimizer()
        +critic_optimizer()
        +train()
        +save_model()
        +load_model()
    }
    
    class Agent {
        +local_actor
        +local_critic
        +build_localmodel()
        +update_localmodel()
        +run()
        +get_action()
        +memory()
        +discount_rewards()
        +train_model()
    }
    
    class Environment {
        +step()
        +reset()
    }
    
    A3CAgent --> Agent : creates
    Agent --> Environment : interacts with
    Agent --> A3CAgent : updates
```

Sources: [3-atari/1-breakout/breakout_a3c.py:25-148](), [3-atari/1-breakout/breakout_a3c.py:151-338]()

## Implementation Details

### A3CAgent Class

The A3CAgent class serves as the global agent that coordinates training and maintains shared model parameters.

Key components:
- Global actor and critic networks
- Optimizer functions for both networks
- TensorBoard summary setup for monitoring training

```
A3CAgent
├── State size: (84, 84, 4)
├── Action size: 3
├── Discount factor: 0.99
├── No-op steps: 30
├── Learning rates: 2.5e-4 
├── Number of threads: 8
├── Models
│   ├── Actor (policy network)
│   └── Critic (value network)
└── Optimizer functions
```

Sources: [3-atari/1-breakout/breakout_a3c.py:25-51](), [3-atari/1-breakout/breakout_a3c.py:66-88]()

### Agent Class

The Agent class represents worker agents that interact with the environment in separate threads.

Key responsibilities:
- Running in separate threads
- Maintaining local copies of actor and critic models
- Interacting with the environment
- Gathering experience
- Computing gradients
- Updating the global model

Each agent:
1. Creates local copies of the actor and critic models
2. Interacts with its own instance of the Breakout environment
3. Collects experiences (states, actions, rewards)
4. Periodically computes gradients and updates the global models

Sources: [3-atari/1-breakout/breakout_a3c.py:151-338]()

### Neural Network Architecture

Both actor and critic networks share most layers but have different output layers:

```mermaid
flowchart TD
    Input["Input (84×84×4)"] --> Conv1["Conv2D(16, 8×8, stride=4)"]
    Conv1 --> Conv2["Conv2D(32, 4×4, stride=2)"]
    Conv2 --> Flatten["Flatten"]
    Flatten --> FC["Dense(256)"]
    
    FC --> PolicyOut["Policy Output
    Dense(3, softmax)"]
    
    FC --> ValueOut["Value Output
    Dense(1, linear)"]
    
    style Input fill:white
    style Conv1 fill:white
    style Conv2 fill:white
    style Flatten fill:white
    style FC fill:white
    style PolicyOut fill:white
    style ValueOut fill:white
```

Sources: [3-atari/1-breakout/breakout_a3c.py:70-87](), [3-atari/1-breakout/breakout_a3c.py:298-317]()

### Training Process

The training process follows these steps:

```mermaid
sequenceDiagram
    participant GA as Global Agent
    participant Agent as Worker Agent
    participant Env as Environment
    
    GA->>Agent: Create with shared models
    activate Agent
    
    loop Until max episodes
        Agent->>Agent: Initialize local models
        Agent->>Env: Reset environment
        
        loop Until episode end or t_max steps
            Agent->>Env: Take action
            Env->>Agent: Return next state, reward, done
            Agent->>Agent: Store experience
        end
        
        Agent->>Agent: Calculate discounted rewards
        Agent->>Agent: Calculate advantages
        Agent->>GA: Update global models
        Agent->>Agent: Update local models
    end
    
    deactivate Agent
```

Key aspects of the training process:
- Each agent runs for a maximum of `t_max` (20) steps or until episode end
- Agents compute discounted rewards and advantages
- Agents update the global models asynchronously
- Local models are synchronized with the global models after each update

Sources: [3-atari/1-breakout/breakout_a3c.py:52-64](), [3-atari/1-breakout/breakout_a3c.py:174-265](), [3-atari/1-breakout/breakout_a3c.py:280-296]()

## Key Functions in Detail

### Action Selection

The `get_action` method selects actions based on the policy network's output:

```python
def get_action(self, history):
    history = np.float32(history / 255.)
    policy = self.local_actor.predict(history)[0]
    action_index = np.random.choice(self.action_size, 1, p=policy)[0]
    return action_index, policy
```

Actions are sampled from the probability distribution output by the policy network, enabling exploration.

Sources: [3-atari/1-breakout/breakout_a3c.py:325-329]()

### Reward Discounting

The `discount_rewards` method calculates discounted returns for each time step:

```python
def discount_rewards(self, rewards, done):
    discounted_rewards = np.zeros_like(rewards)
    running_add = 0
    if not done:
        running_add = self.critic.predict(np.float32(self.states[-1] / 255.))[0]
    for t in reversed(range(0, len(rewards))):
        running_add = running_add * self.discount_factor + rewards[t]
        discounted_rewards[t] = running_add
    return discounted_rewards
```

This implements the standard return calculation in reinforcement learning with bootstrapping from the critic's value estimate when an episode doesn't terminate.

Sources: [3-atari/1-breakout/breakout_a3c.py:269-277]()

### Model Update

The `train_model` method computes advantages and updates both actor and critic networks:

```python
def train_model(self, done):
    discounted_rewards = self.discount_rewards(self.rewards, done)
    
    states = np.float32(states / 255.)
    
    values = self.critic.predict(states)
    values = np.reshape(values, len(values))
    
    advantages = discounted_rewards - values
    
    self.optimizer[0]([states, self.actions, advantages])
    self.optimizer[1]([states, discounted_rewards])
    self.states, self.actions, self.rewards = [], [], []
```

This is where the advantage function is calculated (discounted rewards minus value estimates) and used to update the policy network.

Sources: [3-atari/1-breakout/breakout_a3c.py:280-296]()

## Preprocessing Pipeline

The implementation includes preprocessing steps to convert raw Atari frames into a format suitable for the neural network:

```mermaid
flowchart LR
    RO["Raw Observation
    (210×160×3)"] --> MF["Max of 2 Frames"]
    MF --> GC["Grayscale Conversion"]
    GC --> RS["Resize to 84×84"]
    RS --> SC["Scale to 0-255 uint8"]
    SC --> SH["Stack 4 Frames"]
    SH --> NM["Normalize (divide by 255)"]
    
    style RO fill:white
    style MF fill:white
    style GC fill:white
    style RS fill:white
    style SC fill:white
    style SH fill:white
    style NM fill:white
```

The preprocessing:
1. Takes the maximum pixel value between current and previous frame (reduces flickering)
2. Converts the image to grayscale
3. Resizes to 84×84 pixels
4. Stacks 4 consecutive frames to capture motion
5. Normalizes pixel values to [0, 1] range for neural network input

Sources: [3-atari/1-breakout/breakout_a3c.py:341-346](), [3-atari/1-breakout/breakout_a3c.py:198-200]()

## Performance Considerations

The A3C implementation includes several techniques to improve performance:

1. **Asynchronous updates**: Multiple agents update the global network asynchronously, increasing learning efficiency
2. **Frame skipping**: The environment "BreakoutDeterministic-v4" inherently skips 4 frames between each action
3. **No-op starts**: Random number of no-operations at episode start for better exploration
4. **Reward clipping**: Rewards are clipped to range [-1, 1] to improve stability
5. **Dead handling**: Special logic to handle agent "deaths" (losing a life)
6. **Entropy bonus**: Added to the loss function to encourage exploration

Sources: [3-atari/1-breakout/breakout_a3c.py:16-21](), [3-atari/1-breakout/breakout_a3c.py:103-106](), [3-atari/1-breakout/breakout_a3c.py:191-195](), [3-atari/1-breakout/breakout_a3c.py:232]()

## Running and Testing

To train an A3C agent on Breakout:

1. The main script creates a global A3CAgent
2. The agent spawns 8 worker threads
3. Each worker interacts with its own Breakout environment
4. The model is saved periodically during training

For testing a trained model, the `play_a3c_model.py` script can be used to visualize the agent's performance.

Sources: [3-atari/1-breakout/breakout_a3c.py:349-351](), [3-atari/1-breakout/play_a3c_model.py:59-125]()

---

