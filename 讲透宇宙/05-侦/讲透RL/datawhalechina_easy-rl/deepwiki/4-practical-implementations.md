<!-- source: DeepWiki mcp.deepwiki.com · repo datawhalechina/easy-rl · page 4 Practical Implementations · fetched 2026-11-13 -->

# Practical Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [docs/chapter12/img/image-20200820174814084.png](docs/chapter12/img/image-20200820174814084.png)
- [docs/chapter12/img/moving_average_rewards-8929361.png](docs/chapter12/img/moving_average_rewards-8929361.png)
- [docs/chapter12/project3.md](docs/chapter12/project3.md)
- [docs/chapter3/project1.md](docs/chapter3/project1.md)
- [docs/chapter7/img/p1.png](docs/chapter7/img/p1.png)
- [docs/chapter7/img/p2.png](docs/chapter7/img/p2.png)
- [docs/chapter7/project2.md](docs/chapter7/project2.md)

</details>



This document provides an overview of the practical projects and code implementations available in the EasyRL repository. These projects serve as hands-on demonstrations of how to apply various reinforcement learning algorithms to classic control problems. For theoretical algorithm explanations, see [Reinforcement Learning Algorithms](#3).

Sources: [docs/chapter3/project1.md](), [docs/chapter7/project2.md](), [docs/chapter12/project3.md]()

## Project Overview and Structure

The EasyRL repository includes three main practical projects that demonstrate reinforcement learning algorithms applied to OpenAI Gym environments:

| Project | Environment | Algorithm | State Space | Action Space |
|---------|-------------|-----------|------------|--------------|
| CliffWalking | CliffWalking-v0 | Q-Learning | Discrete | Discrete |
| CartPole | CartPole-v0 | Deep Q-Network (DQN) | Continuous | Discrete |
| Pendulum | Pendulum-v0 | Policy-Based Methods (DDPG) | Continuous | Continuous |

These projects follow a consistent implementation structure:

```mermaid
graph TD
    A["Environment Setup"] --> B["Agent Initialization"]
    B --> C["Training Loop"]
    C --> D["Agent-Environment Interaction"]
    D --> E["State Observation"]
    E --> F["Action Selection"]
    F --> G["Environment Step"]
    G --> H["Reward Collection"]
    H --> I["Agent Learning/Update"]
    I --> D
    C --> J["Evaluation & Visualization"]
```

Title: Common Implementation Structure for RL Projects

Sources: [docs/chapter3/project1.md:25-57](), [docs/chapter7/project2.md:22-53](), [docs/chapter12/project3.md:21-52]()

## Project 1: CliffWalking (Q-Learning)

Project 1 implements Q-learning to solve the CliffWalking-v0 environment, demonstrating reinforcement learning for path planning problems.

### Environment Description

CliffWalking-v0 is a 4×12 grid world environment where the agent starts at the bottom-left corner and must navigate to the bottom-right corner goal while avoiding a cliff along the bottom edge:

```mermaid
graph LR
    subgraph "CliffWalking-v0 Environment"
        S["Start (0)"] --> P["Path (states 0-47)"]
        P --> G["Goal (47)"]
        C["Cliff Region"] -.-> R["Reward: -100"]
    end
```

Title: CliffWalking Environment Overview

- **State space**: 48 discrete states (0-47)
- **Action space**: 4 discrete actions (up, right, down, left)
- **Reward structure**:
  - -1 for each step
  - -100 for falling off the cliff
  - The episode terminates upon reaching the goal or falling
- **Optimal performance**: -13 reward per episode (minimum path length)

Sources: [docs/chapter3/project1.md:5-23]()

### Implementation Framework

The Q-learning implementation uses a tabular approach with the following structure:

```mermaid
graph TD
    subgraph "Q-Learning Implementation"
        Q["Q-Table"] --> EG["ε-greedy Policy"]
        EG --> A["Action Selection"]
        A --> R["Environment Response"]
        R --> U["Q-Value Update"]
        U --> Q
    end
```

Title: Q-Learning Algorithm Flow

The training interface follows this pattern:

```python
# Initialize environment and agent
env = gym.make("CliffWalking-v0")
env = CliffWalkingWapper(env)
agent = QLearning(state_dim=env.observation_space.n, 
                  action_dim=env.action_space.n,
                  learning_rate=cfg.policy_lr, gamma=cfg.gamma)

# Training loop
for i_ep in range(cfg.train_eps):
    state = env.reset()
    ep_reward = 0
    while True:
        action = agent.choose_action(state)  # ε-greedy policy
        next_state, reward, done, _ = env.step(action)
        agent.update(state, action, reward, next_state, done)
        state = next_state
        ep_reward += reward
        if done:
            break
    # Track rewards and metrics
```

Key implementation considerations:
- The `ε-greedy` policy balances exploration and exploitation
- Epsilon should decay over time to reduce exploration as learning progresses
- During evaluation, the agent uses greedy action selection (no exploration)

Sources: [docs/chapter3/project1.md:25-57](), [docs/chapter3/project1.md:68-73]()

## Project 2: CartPole (Deep Q-Network)

Project 2 implements Deep Q-Network (DQN) to solve the CartPole-v0 environment, demonstrating the extension of Q-learning to continuous state spaces using neural networks.

### Environment Description

CartPole-v0 is a classic control problem where a pole is attached to a cart that can move horizontally:

```mermaid
graph TD
    subgraph "CartPole-v0 Environment"
        CART["Cart"] --- POLE["Pole"]
        CART --> AL["Action: Left (0)"]
        CART --> AR["Action: Right (1)"]
        GOAL["Goal: Keep pole upright"]
    end
```

Title: CartPole Environment Overview

- **State space**: 4-dimensional continuous (cart position, cart velocity, pole angle, pole velocity)
- **Action space**: 2 discrete actions (push left or right)
- **Reward**: +1 for each time step the pole remains upright
- **Termination conditions**: Pole angle exceeds threshold, cart position exceeds bounds, or 200 steps completed
- **Optimal performance**: 200 reward per episode

Sources: [docs/chapter7/project2.md:5-11](), [docs/chapter7/img/p1.png]()

### Implementation Framework

DQN extends Q-learning by using neural networks to approximate the Q-function:

```mermaid
graph TD
    subgraph "DQN Architecture"
        S["State"] --> PN["Policy Network"]
        PN --> Q["Q-values"]
        
        M["Experience Memory"] --> B["Batch Sampling"]
        B --> T["Training"]
        
        TN["Target Network"] -.-> T
        T --> U["Update Policy Net"]
        U -.-> SU["Periodic Sync"]
        SU -.-> TN
    end
```

Title: DQN Component Interaction

The training interface follows this pattern:

```python
# Initialize environment and agent
env = gym.make('CartPole-v0')
n_states = env.observation_space.shape[0]
n_actions = env.action_space.n
agent = DQN(n_states, n_actions, ...)

# Training loop
for i_episode in range(cfg.max_episodes):
    state = env.reset()
    for i_step in range(cfg.max_steps):
        action = agent.select_action(state)
        next_state, reward, done, _ = env.step(action)
        agent.memory.push(state, action, reward, next_state, done)
        state = next_state
        agent.update()  # Update policy network
        if done:
            break
    
    # Update target network periodically
    if i_episode % cfg.target_update == 0:
        agent.target_net.load_state_dict(agent.policy_net.state_dict())
```

Key implementation considerations:
- Double DQN is recommended to reduce overestimation bias
- The target network stabilizes learning by providing consistent targets
- Experience replay breaks correlations between consecutive samples
- Target network update frequency is a critical hyperparameter

Sources: [docs/chapter7/project2.md:22-53](), [docs/chapter7/img/p1.png](), [docs/chapter7/img/p2.png]()

## Project 3: Pendulum (Policy-Based Methods)

Project 3 implements policy-based methods, particularly DDPG (Deep Deterministic Policy Gradient), for solving the Pendulum-v0 environment, demonstrating reinforcement learning for continuous action spaces.

### Environment Description

Pendulum-v0 involves controlling a pendulum to keep it upright, starting from a random position:

```mermaid
graph TD
    subgraph "Pendulum-v0 Environment"
        P["Pendulum"] 
        S["Random Start Position"] --> P
        P --> G["Goal: Upright Position"]
        P --> A["Continuous Action: -2 to 2"]
    end
```

Title: Pendulum Environment Overview

- **State space**: 3-dimensional continuous (sin(θ), cos(θ), angular velocity)
- **Action space**: 1-dimensional continuous (torque between -2 and 2)
- **Reward**: Ranges from -16.27 (worst) to 0 (best), based on position and velocity
- **Episode length**: Fixed number of steps

Sources: [docs/chapter12/project3.md:3-9](), [docs/chapter12/img/image-20200820174814084.png]()

### Implementation Framework

DDPG combines policy gradient and Q-learning approaches, making it suitable for continuous action spaces:

```mermaid
graph TD
    subgraph "DDPG Architecture"
        S["State"] --> AN["Actor Network"]
        AN --> A["Action"]
        A --> N["Exploration Noise"]
        N --> FA["Final Action"]
        
        S --> CN["Critic Network"]
        A --> CN
        CN --> Q["Q-value"]
        
        TAN["Target Actor"] -.-> AN
        TCN["Target Critic"] -.-> CN
    end
```

Title: DDPG Component Interaction

The training interface follows a similar pattern to DQN but with modifications for continuous actions:

```python
# Initialize environment and agent
env = gym.make('Pendulum-v0')
n_states = env.observation_space.shape[0]
agent = DDPG(n_states, ...)

# Training loop
for i_episode in range(cfg.max_episodes):
    state = env.reset()
    for i_step in range(cfg.max_steps):
        action = agent.select_action(state)  # Includes exploration noise
        next_state, reward, done, _ = env.step(action)
        agent.memory.push(state, action, reward, next_state, done)
        state = next_state
        agent.update()  # Update both actor and critic
        if done:
            break
```

Key implementation considerations:
- Action range normalization is crucial (tanh activation scaled to [-2, 2])
- Ornstein-Uhlenbeck noise is recommended for temporally correlated exploration
- Soft updates for target networks improve stability
- The action space being continuous requires specialized network architectures

Sources: [docs/chapter12/project3.md:21-52](), [docs/chapter12/project3.md:75-78]()

## Common Implementation Patterns

All three projects share several implementation patterns that form the foundation of practical reinforcement learning:

### Agent-Environment Interaction

```mermaid
graph LR
    subgraph "Core Interaction Loop"
        S["State"] --> A["Agent"]
        A --> AC["Action"]
        AC --> E["Environment"]
        E --> R["Reward"]
        E --> NS["Next State"]
        R --> A
        NS --> A
    end
```

Title: Agent-Environment Interaction Loop

### Training Monitoring and Visualization

Each project implements consistent performance tracking:

1. **Rewards per episode**: Raw rewards earned in each training episode
2. **Moving average rewards**: Smoothed metric using exponential averaging (e.g., `ma_rewards.append(0.9*ma_rewards[-1]+0.1*ep_reward)`)
3. **Steps per episode**: Number of steps completed before termination

```mermaid
graph TD
    subgraph "Performance Monitoring"
        TR["Training Results"] --> RP["Raw Rewards Plot"]
        TR --> MA["Moving Average Plot"]
        TR --> SP["Steps per Episode Plot"]
        
        EV["Evaluation Results"] --> ERP["Eval Rewards Plot"]
        EV --> EMA["Eval Moving Avg Plot"]
        EV --> ESP["Eval Steps Plot"]
    end
```

Title: Training and Evaluation Visualization Framework

Sources: [docs/chapter3/project1.md:47-56](), [docs/chapter7/project2.md:42-52](), [docs/chapter12/project3.md:41-51]()

## TensorBoard Integration

All projects support TensorBoard for advanced visualization and monitoring of training progress:

```python
# Example TensorBoard integration
from torch.utils.tensorboard import SummaryWriter
writer = SummaryWriter(log_dir)

# In training loop
writer.add_scalar("rewards", ep_reward, i_episode)
writer.add_scalar("ma_rewards", ma_rewards[-1], i_episode)
writer.add_scalar("steps", i_step, i_episode)
```

This provides an interactive dashboard for tracking metrics across training episodes and comparing different hyperparameter configurations.

Sources: [docs/chapter7/project2.md:73-75](), [docs/chapter12/project3.md:71-73]()

## Conclusion

The practical implementations in EasyRL provide a structured approach to applying reinforcement learning algorithms to classic control problems. These projects demonstrate the progression from tabular methods to deep learning approaches and from discrete to continuous action spaces, offering hands-on experience with the full reinforcement learning pipeline from environment setup to performance evaluation.

---

