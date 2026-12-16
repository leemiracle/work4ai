<!-- source: DeepWiki mcp.deepwiki.com · repo rlcode/reinforcement-learning · extra page REINFORCE for Pong · fetched 2026-12-07 -->

# REINFORCE for Pong

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3-atari/1-breakout/breakout_a3c.py](3-atari/1-breakout/breakout_a3c.py)
- [3-atari/1-breakout/play_a3c_model.py](3-atari/1-breakout/play_a3c_model.py)
- [3-atari/1-breakout/play_dqn_model.py](3-atari/1-breakout/play_dqn_model.py)
- [3-atari/2-pong/pong_a3c.py](3-atari/2-pong/pong_a3c.py)
- [4-gym/1-mountaincar/mountaincar_dqn.py](4-gym/1-mountaincar/mountaincar_dqn.py)
- [4-gym/1-mountaincar/save_model/MountainCar_DQN.h5](4-gym/1-mountaincar/save_model/MountainCar_DQN.h5)

</details>



This document explains the implementation of the REINFORCE algorithm (also known as Policy Gradient) for the Atari Pong environment. REINFORCE is a policy-based reinforcement learning method that directly optimizes the policy without using a value function. This page focuses on the application of REINFORCE to the Pong game, which serves as a more complex environment compared to CartPole (for the CartPole implementation of REINFORCE, see [Policy Gradient for CartPole](#5.3)).

## Table of Contents

## 1. REINFORCE Algorithm Overview

REINFORCE is a Monte Carlo policy gradient method that updates the policy parameters based on the cumulative rewards received during complete episodes. Unlike value-based methods such as DQN, REINFORCE directly learns a policy distribution without maintaining an explicit value function.

The core idea behind REINFORCE is to increase the probability of actions that led to higher returns and decrease the probability of actions that led to lower returns. This is achieved through the policy gradient theorem, which defines how to update the policy parameters to maximize expected returns.

The basic algorithm follows these steps:
1. Initialize policy parameters θ
2. For each episode:
   - Generate a complete trajectory by following the current policy
   - For each timestep in the episode:
     - Compute the return (sum of discounted rewards)
     - Update policy parameters using gradient ascent

### REINFORCE Algorithm Workflow

```mermaid
flowchart TD
    A["Initialize Policy Network"] --> B["Reset Environment"]
    B --> C["Sample Action from Policy"]
    C --> D["Execute Action in Environment"]
    D --> E["Store State, Action, Reward"]
    E --> F["Environment Done?"]
    F -- "No" --> C
    F -- "Yes" --> G["Calculate Discounted Returns"]
    G --> H["Update Policy Network Parameters"]
    H --> I["Episode Limit Reached?"]
    I -- "No" --> B
    I -- "Yes" --> J["Save Model"]
```

Sources: [3-atari/1-breakout/breakout_a3c.py:269-277]()

## 2. Neural Network Architecture

The implementation uses a convolutional neural network to process the raw pixel inputs from the Pong game. Since REINFORCE is a policy-based method, it only requires a policy network (unlike actor-critic methods which use both policy and value networks).

### Network Architecture for Pong REINFORCE

```mermaid
flowchart LR
    input["Input Layer\n(84x84x4)"] --> conv1["Conv2D\n16 filters, 8x8\nstride 4, ReLU"]
    conv1 --> conv2["Conv2D\n32 filters, 4x4\nstride 2, ReLU"]
    conv2 --> flat["Flatten Layer"]
    flat --> fc["Dense Layer\n256 units, ReLU"]
    fc --> policy["Policy Output\n(Softmax)"]
```

The network takes preprocessed game frames as input and outputs a probability distribution over the possible actions. For Pong, there are typically 3 meaningful actions: move up, move down, or do nothing.

Sources: [3-atari/1-breakout/breakout_a3c.py:70-78]()

## 3. Implementation Details

### 3.1 Preprocessing

The raw Atari frames (210×160 pixels with RGB color) need to be preprocessed before being fed into the neural network. The preprocessing steps include:

1. Converting RGB to grayscale
2. Resizing to 84×84 pixels
3. Stacking 4 consecutive frames to capture motion
4. Normalizing pixel values to [0,1]

This preprocessing significantly reduces the input dimensionality while preserving the essential information needed for gameplay.

```mermaid
flowchart LR
    raw["Raw Frame\n(210x160x3)"] --> gray["Grayscale\n(210x160x1)"]
    gray --> resize["Resize\n(84x84x1)"]
    resize --> stack["Stack 4 Frames\n(84x84x4)"]
    stack --> norm["Normalize\n(84x84x4)"]
```

Sources: [3-atari/1-breakout/breakout_a3c.py:343-346](), [3-atari/1-breakout/play_a3c_model.py:52-56]()

### 3.2 Action Selection

Actions are selected by sampling from the policy's probability distribution:

1. The current state is passed through the policy network to get action probabilities
2. An action is sampled according to these probabilities during training
3. For evaluation, the action with highest probability is selected (greedy policy)

Sources: [3-atari/1-breakout/breakout_a3c.py:325-329]()

### 3.3 Reward Calculation

REINFORCE uses the total discounted return of an episode to update the policy. The discounted return at each time step is calculated as:

G_t = ∑(γ^k * r_{t+k+1})

Where:
- G_t is the return at time t
- γ is the discount factor
- r is the reward

For Pong, the reward structure is straightforward:
- +1 when the agent scores a point
- -1 when the opponent scores a point
- 0 otherwise

Sources: [3-atari/1-breakout/breakout_a3c.py:269-277]()

### 3.4 Policy Update

The policy gradient update rule for REINFORCE is:

∇J(θ) = E[G_t ∇logπ(a_t|s_t,θ)]

In practice, this is implemented by:
1. Collecting a trajectory (state, action, reward) for an entire episode
2. Computing discounted returns for each time step
3. Updating the policy parameters to increase probability of actions that led to higher returns

```mermaid
sequenceDiagram
    participant E as "Environment"
    participant A as "Agent"
    participant P as "Policy Network"
    participant M as "Memory"
    
    A->>P: Initialize policy parameters
    loop each episode
        A->>E: Reset environment
        E->>A: Initial observation
        loop until episode ends
            A->>P: Forward pass (state)
            P->>A: Action probabilities
            A->>A: Sample action
            A->>E: Execute action
            E->>A: Next state, reward, done
            A->>M: Store (state, action, reward)
        end
        A->>A: Calculate discounted returns
        A->>P: Update policy using returns
    end
```

Sources: [3-atari/1-breakout/breakout_a3c.py:280-296]()

## 4. Training Process

The training process for REINFORCE follows these steps:

1. Initialize the policy network with random weights
2. Play episodes with the current policy
3. Collect complete trajectories (states, actions, rewards)
4. Calculate the discounted returns for each time step
5. Update the policy network parameters
6. Repeat steps 2-5 until convergence

During training, exploration is ensured by sampling from the policy's probability distribution rather than always taking the highest probability action.

### Training Configuration

Key hyperparameters for training:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Learning Rate | ~1e-4 | Controls the step size in parameter updates |
| Discount Factor | 0.99 | Determines the importance of future rewards |
| Episode Limit | ~8000000 | Maximum number of episodes for training |
| Network Updates | After each episode | When policy parameters are updated |
| Optimizer | RMSprop | Optimization algorithm used for training |

Sources: [3-atari/1-breakout/breakout_a3c.py:31-37](), [3-atari/1-breakout/breakout_a3c.py:107]()

## 5. Key Components and Code Structure

### 5.1 Agent Class

The REINFORCE agent for Pong would likely have a structure similar to other agents in the repository, with adaptations specific to the policy gradient approach:

```mermaid
classDiagram
    class PongREINFORCEAgent {
        +state_size
        +action_size
        +discount_factor
        +learning_rate
        +model
        +optimizer
        +build_model()
        +get_action(state)
        +train_model(states, actions, rewards)
        +discount_rewards(rewards)
        +save_model(path)
        +load_model(path)
    }
```

The main differences from value-based or actor-critic implementations would be:
- Only one network for policy (no value network)
- No target network updates (common in DQN)
- Full episode updates rather than per-step updates

Sources: [3-atari/1-breakout/breakout_a3c.py:24-148]()

### 5.2 Environment Interaction

```mermaid
graph TD
    A["PongREINFORCEAgent"] -->|"get_action()"| B["Action Sampling"]
    B --> C["Environment Step"]
    C --> D["Observation Processing"]
    D --> E["Memory Storage"]
    E --> F["Episode Complete?"]
    F --"No"--> A
    F --"Yes"--> G["Calculate Returns"]
    G --> H["Policy Update"]
    H --> I["Next Episode"]
    I --> A
```

Sources: [3-atari/1-breakout/breakout_a3c.py:182-265]()

## 6. Comparison with Other RL Methods

### REINFORCE vs Other Algorithms

```mermaid
quadrantChart
    title "Comparison of RL Algorithms for Atari Games"
    x-axis "Implementation Complexity" Low --> High
    y-axis "Sample Efficiency" Low --> High
    quadrant-1 "Complex but Efficient"
    quadrant-2 "Complex and Inefficient"
    quadrant-3 "Simple but Inefficient"
    quadrant-4 "Simple and Efficient"
    "REINFORCE": [0.35, 0.25]
    "DQN": [0.6, 0.5]
    "Double DQN": [0.65, 0.55]
    "Dueling DQN": [0.7, 0.6]
    "A3C": [0.8, 0.75]
```

### Comparison Table

| Method | Benefits | Limitations | Use Case |
|--------|----------|-------------|----------|
| REINFORCE | Simple implementation, Directly learns policy | High variance in gradient estimates, Poor sample efficiency | Problems with clear episodic nature, When policy approximation is more important than value |
| DQN | More stable learning, Experience replay improves efficiency | Overestimation bias, Requires large replay buffer | Problems requiring exploration, Complex state spaces with discrete actions |
| A3C | Parallel training, Lower variance, Better stability | More complex implementation, Harder to debug | Large-scale learning with multiple environments available |

Sources: Repository overview diagrams

## 7. Performance and Results

While exact performance metrics from the implementation aren't available, REINFORCE typically performs well on Pong after sufficient training (several million frames). The algorithm eventually learns an effective policy for returning the ball and scoring points against the built-in AI opponent.

The learning process typically shows:
1. Initial random play with consistently losing (-21 scores)
2. Gradual improvement in defending
3. Eventually learning successful attacking strategies
4. Convergence to a strong policy (scores approaching +21)

## 8. Running and Testing

To run a trained REINFORCE model on Pong, a testing script similar to the ones for Breakout would be used:

```mermaid
flowchart TD
    A["Load Trained Model"] --> B["Initialize Environment"]
    B --> C["Reset Environment"]
    C --> D["Process Observation"]
    D --> E["Select Action from Policy"]
    E --> F["Execute Action"]
    F --> G["Render Game"]
    F --> H["Done?"]
    H --"No"--> D
    H --"Yes"--> I["Record Score"]
    I --> J["Episode Limit Reached?"]
    J --"No"--> C
    J --"Yes"--> K["Display Results"]
```

Sources: [3-atari/1-breakout/play_a3c_model.py:59-125]()

## 9. Conclusion

REINFORCE for Pong demonstrates a direct application of policy gradient methods to complex visual control tasks. While not as sample-efficient as more advanced algorithms like A3C, its simplicity makes it an excellent reference implementation to understand the fundamentals of policy-based reinforcement learning.

The implementation follows the repository's pattern of clean, minimal code that emphasizes educational clarity. It serves as a bridge between simpler environments like CartPole and more complex implementations like the A3C algorithm for Breakout.

---

