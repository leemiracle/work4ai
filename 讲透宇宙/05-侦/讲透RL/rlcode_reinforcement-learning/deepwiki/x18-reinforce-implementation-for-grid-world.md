<!-- source: DeepWiki mcp.deepwiki.com · repo rlcode/reinforcement-learning · extra page REINFORCE Implementation for Grid World · fetched 2026-12-07 -->

# REINFORCE Implementation for Grid World

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [1-grid-world/6-deep-sarsa/deep_sarsa_agent.py](1-grid-world/6-deep-sarsa/deep_sarsa_agent.py)
- [1-grid-world/6-deep-sarsa/environment.py](1-grid-world/6-deep-sarsa/environment.py)
- [1-grid-world/6-deep-sarsa/save_graph/deep_sarsa_trained.png](1-grid-world/6-deep-sarsa/save_graph/deep_sarsa_trained.png)
- [1-grid-world/6-deep-sarsa/save_model/deep_sarsa_trained.h5](1-grid-world/6-deep-sarsa/save_model/deep_sarsa_trained.h5)
- [1-grid-world/7-reinforce/environment.py](1-grid-world/7-reinforce/environment.py)
- [1-grid-world/7-reinforce/reinforce_agent.py](1-grid-world/7-reinforce/reinforce_agent.py)
- [1-grid-world/7-reinforce/save_graph/reinforce_trained.png](1-grid-world/7-reinforce/save_graph/reinforce_trained.png)

</details>



This document provides a technical overview of the REINFORCE algorithm implementation for the Grid World environment. REINFORCE is a policy gradient method that directly learns a policy without explicitly modeling a value function. For an overview of other reinforcement learning methods implemented for Grid World, see [Grid World Environment](#4).

## Algorithm Overview

REINFORCE (REward Increment = Nonnegative Factor × Offset Reinforcement × Characteristic Eligibility) is a Monte Carlo policy gradient method. Unlike value-based methods such as Q-learning or SARSA (see [SARSA Implementation](#4.2) and [Q-Learning Implementation](#4.3)), REINFORCE directly optimizes the policy without maintaining a value function.

```mermaid
flowchart LR
    subgraph "REINFORCE Algorithm Flow"
        A["Initialize Policy Network"] --> B["Sample Episode"]
        B --> C["Calculate Discounted Rewards"]
        C --> D["Update Policy Network"]
        D --> E["Repeat B-D until Convergence"]
    end
```

Sources: [1-grid-world/7-reinforce/reinforce_agent.py:13-90]()

## Grid World Environment

The Grid World environment is a 5×5 grid with:
- An agent (rectangle) that starts at position (0,0)
- Obstacles (triangles) at positions (0,1), (1,2), and (2,3)
- A goal (circle) at position (4,4)
- Obstacles move horizontally at every other step

```mermaid
graph TD
    subgraph "Grid World Environment"
        A["5x5 Grid"] --> B["Agent: Rectangle at (0,0)"]
        A --> C["Goal: Circle at (4,4)"]
        A --> D["Moving Obstacles: Triangles"]
        E["Actions: up(0)/down(1)/right(2)/left(3)/stay(4)"]
        F["Rewards: Goal(+1), Obstacle(-1), Step(-0.1)"]
    end
```

Sources: [1-grid-world/7-reinforce/environment.py:13-239]()

## Implementation Architecture

### Policy Network

The REINFORCE implementation uses a neural network to approximate the policy function. Unlike value-based methods like Deep SARSA (see [Deep SARSA Implementation](#4.4)), which output Q-values, this policy network directly outputs action probabilities.

```mermaid
graph LR
    subgraph "ReinforceAgent Policy Network"
        I["Input: State (15 dimensions)"] --> H1["Hidden Layer 1: Dense(24, ReLU)"]
        H1 --> H2["Hidden Layer 2: Dense(24, ReLU)"]
        H2 --> O["Output: Action Probabilities (5 dimensions, Softmax)"]
    end
```

Sources: [1-grid-world/7-reinforce/reinforce_agent.py:33-39]()

### Agent Architecture 

The `ReinforceAgent` class integrates the policy network with mechanisms for collecting experiences and updating the policy. The agent maintains lists of states, actions, and rewards for episode-based updates.

```mermaid
classDiagram
    class ReinforceAgent {
        +action_space: List
        +action_size: int
        +state_size: int
        +discount_factor: float
        +learning_rate: float
        +model: Sequential
        +optimizer: Function
        +states: List
        +actions: List
        +rewards: List
        +build_model(): Sequential
        +optimizer(): Function
        +get_action(state): int
        +discount_rewards(rewards): ndarray
        +append_sample(state, action, reward): void
        +train_model(): void
    }
```

Sources: [1-grid-world/7-reinforce/reinforce_agent.py:14-89]()

## Core Components

### State Representation

The state is a 15-dimensional vector containing relative positions and properties of the obstacles and goal with respect to the agent's position.

| Index | Description |
|-------|-------------|
| 0-13  | Relative positions and properties of obstacles and goal |
| 14    | Direction information of obstacles |

Sources: [1-grid-world/7-reinforce/environment.py:154-174]()

### Policy Definition

The policy is defined as a probability distribution over actions, represented by a neural network with a softmax output layer.

```mermaid
flowchart LR
    subgraph "Action Selection Process"
        S["State"] --> PN["Policy Network"]
        PN --> AP["Action Probabilities"]
        AP --> AS["Stochastic Action Selection"]
    end
```

Sources: [1-grid-world/7-reinforce/reinforce_agent.py:60-63]()

### Custom Loss Function

REINFORCE uses a custom loss function based on policy gradients, which is implemented using Keras backend operations:

1. The cross-entropy between the policy output and actual action is calculated
2. This cross-entropy is weighted by the discounted rewards
3. The negative sum of this product forms the loss to be minimized

```mermaid
flowchart LR
    subgraph "REINFORCE Loss Calculation"
        AP["Action Probabilities"] --> CE["Cross Entropy with Actual Actions"]
        DR["Discounted Rewards"] --> W["Weight Cross Entropy"]
        CE --> W
        W --> L["Loss = -Sum(Weighted Cross Entropy)"]
    end
```

Sources: [1-grid-world/7-reinforce/reinforce_agent.py:42-58]()

### Discounted Rewards Calculation

A key aspect of REINFORCE is calculating the discounted future rewards for each timestep in an episode:

1. Start with a running sum of 0
2. Iterate through rewards in reverse order
3. For each timestep, update: running_sum = reward + discount_factor * running_sum
4. Store this value as the discounted reward for that timestep

This process converts immediate rewards into expected future returns, providing a way to evaluate the quality of actions.

```mermaid
flowchart TD
    subgraph "discount_rewards Function"
        Start["Start at last timestep"] --> Loop["For each timestep t (reversed)"]
        Loop --> Update["running_add = reward_t + discount_factor * running_add"]
        Update --> Store["Store running_add as discounted_reward_t"]
        Store --> Check["More timesteps?"]
        Check -->|Yes| Loop
        Check -->|No| End["Return all discounted rewards"]
    end
```

Sources: [1-grid-world/7-reinforce/reinforce_agent.py:65-72]()

### Policy Network Update

The policy network is updated at the end of each episode using the following steps:

1. Calculate discounted rewards for the episode
2. Normalize the discounted rewards (subtract mean, divide by standard deviation)
3. Update the policy network using the custom optimizer with:
   - States experienced during the episode
   - Actions taken
   - Normalized discounted rewards

```mermaid
flowchart LR
    subgraph "train_model Function"
        DR["Calculate Discounted Rewards"] --> N["Normalize Rewards"]
        N --> U["Update Policy Network"]
        U --> C["Clear Episode Memory"]
    end
```

Sources: [1-grid-world/7-reinforce/reinforce_agent.py:82-89]()

## Training Process

The training process consists of multiple episodes where the agent:
1. Resets the environment
2. Takes actions based on the current policy
3. Collects state-action-reward tuples
4. Updates the policy at the end of each episode
5. Saves the model and training curve periodically

```mermaid
flowchart TD
    subgraph "Training Loop"
        Init["Initialize agent"] --> Reset["Reset environment"]
        Reset --> Action["Get action from policy"]
        Action --> Step["Take step in environment"]
        Step --> Store["Store state, action, reward"]
        Step --> Check["Episode done?"]
        Check -->|No| Action
        Check -->|Yes| Update["Update policy network"]
        Update --> Plot["Log progress"]
        Plot --> SaveCheck["Save checkpoint?"]
        SaveCheck -->|Yes| Save["Save model"]
        SaveCheck -->|No| NextEp["Next episode"]
        Save --> NextEp
        NextEp --> Reset
    end
```

Sources: [1-grid-world/7-reinforce/reinforce_agent.py:92-129]()

## Implementation Details

### Key Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| state_size | 15 | Dimension of the state vector |
| action_size | 5 | Number of possible actions (up, down, right, left, stay) |
| discount_factor | 0.99 | Discount factor for future rewards |
| learning_rate | 0.001 | Learning rate for the Adam optimizer |
| episodes | 2500 | Total number of training episodes |

Sources: [1-grid-world/7-reinforce/reinforce_agent.py:10-23]()

### Action Selection

Actions are selected stochastically according to the probability distribution output by the policy network:

```python
def get_action(self, state):
    policy = self.model.predict(state)[0]
    return np.random.choice(self.action_size, 1, p=policy)[0]
```

This stochastic selection is crucial for exploration in policy gradient methods, allowing the agent to try different actions and learn from their outcomes.

Sources: [1-grid-world/7-reinforce/reinforce_agent.py:60-63]()

### Episode Memory Management

The agent maintains episode-specific memory of states, actions, and rewards:

```mermaid
flowchart LR
    subgraph "Episode Memory Management"
        S["append_sample()"] --> SS["Store State"]
        S --> SA["Store Action"]
        S --> SR["Store Reward"]
        T["train_model()"] --> U["Use Memory for Update"]
        T --> C["Clear Memory"]
    end
```

Sources: [1-grid-world/7-reinforce/reinforce_agent.py:74-89]()

## Comparison with Other Methods

REINFORCE differs from value-based methods in several key aspects:

| Aspect | REINFORCE | Value-based Methods (Q-learning, SARSA) |
|--------|-----------|----------------------------------------|
| What is learned | Policy function | Value function |
| Output | Action probabilities | Q-values for each action |
| Update mechanism | Episode-based | Step-based (can be episodic) |
| Exploration | Stochastic policy | ε-greedy or similar strategies |
| Memory usage | Stores entire episodes | Can learn online |

Sources: [1-grid-world/7-reinforce/reinforce_agent.py:13-90](), [1-grid-world/6-deep-sarsa/deep_sarsa_agent.py:13-75]()

## Code Integration

The REINFORCE implementation integrates with the Grid World environment and leverages Keras for neural network functionality:

```mermaid
flowchart TD
    subgraph "Code Integration"
        Env["Environment Class (environment.py)"] --> Agent["ReinforceAgent Class (reinforce_agent.py)"]
        Keras["Keras Neural Network"] --> Agent
        Agent --> Main["Main Training Loop (reinforce_agent.py:92-129)"]
    end
```

Sources: [1-grid-world/7-reinforce/reinforce_agent.py:1-129](), [1-grid-world/7-reinforce/environment.py:1-239]()

## Conclusion

The REINFORCE implementation for Grid World demonstrates how policy gradient methods can be applied to discrete action spaces. By directly learning a policy function that outputs a probability distribution over actions, REINFORCE avoids the need for maintaining a separate value function. This approach has the advantage of being able to learn stochastic policies naturally, which can be beneficial in partially observable environments or environments with adversarial elements.

---

