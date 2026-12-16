<!-- source: DeepWiki mcp.deepwiki.com · repo yrlu/reinforcement_learning · page 5 Policy Gradient Methods · fetched 2026-12-07 -->

# Policy Gradient Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [policy_gradient/README.md](policy_gradient/README.md)
- [policy_gradient/reinforce_w_baseline.py](policy_gradient/reinforce_w_baseline.py)

</details>



## Purpose and Scope

This document covers the policy gradient method implementations in the reinforcement learning repository. The system provides two variants of the REINFORCE algorithm: vanilla REINFORCE and REINFORCE with baseline. Both implementations use neural network function approximation for policy learning in discrete action spaces, specifically targeting the CartPole-v0 environment.

For deep deterministic policy gradients in continuous action spaces, see [DDPG (Deep Deterministic Policy Gradient)](#4). For actor-critic methods with asynchronous training, see [A3C (Asynchronous Advantage Actor-Critic)](#2).

## Algorithm Overview

The policy gradient methods implement direct policy optimization through gradient ascent on the expected return. The system provides two core algorithms:

| Algorithm | File | Key Features |
|-----------|------|-------------|
| REINFORCE | `reinforce.py` | Vanilla policy gradient with Monte Carlo returns |
| REINFORCE with Baseline | `reinforce_w_baseline.py` | Policy gradient with value function baseline for variance reduction |

### Policy Gradient Algorithm Flow

```mermaid
flowchart TD
    A["Initialize PolicyGradientNNAgent"] --> B["Build Neural Network"]
    B --> C["Start Episode Collection"]
    C --> D["Get Action from Policy"]
    D --> E["Execute Action in Environment"]
    E --> F{"Episode Complete?"}
    F -->|No| D
    F -->|Yes| G["Calculate Returns"]
    G --> H["Update Policy Network"]
    H --> I["Calculate Loss Components"]
    I --> J["Backpropagate Gradients"]
    J --> K{"Training Complete?"}
    K -->|No| C
    K -->|Yes| L["Final Policy"]
    
    I --> I1["Policy Gradient Loss"]
    I --> I2["Value Function Loss (Baseline)"]
    I --> I3["L2 Regularization Loss"]
```

Sources: [policy_gradient/README.md:1-31](), [policy_gradient/reinforce_w_baseline.py:1-98]()

## Core Implementation Architecture

### PolicyGradientNNAgent Class Structure

The system centers around the `PolicyGradientNNAgent` class, which implements the REINFORCE with baseline algorithm:

```mermaid
classDiagram
    class PolicyGradientNNAgent {
        +lr: float
        +gamma: float
        +state_size: int
        +action_size: int
        +n_hidden_1: int
        +n_hidden_2: int
        +scope: str
        +total_steps: int
        
        +__init__(lr, gamma, state_size, action_size, n_hidden_1, n_hidden_2, scope)
        +_build_policy_net()
        +get_action(state, sess)
        +get_policy(state, sess)
        +learn(episode, sess, train_epoch)
    }
    
    class TensorFlowComponents {
        +state_input: placeholder
        +action: placeholder
        +target: placeholder
        +value: tensor
        +action_values: tensor
        +action_probs: tensor
        +value_loss: tensor
        +pg_loss: tensor
        +l2_loss: tensor
        +loss: tensor
        +train_op: optimizer
    }
    
    PolicyGradientNNAgent --> TensorFlowComponents : "builds"
```

Sources: [policy_gradient/reinforce_w_baseline.py:18-48]()

### Neural Network Architecture

The policy gradient implementation uses a shared neural network architecture for both policy and value functions:

```mermaid
graph TD
    A["state_input [None, state_size]"] --> B["layer_1: fc(state_input, n_hidden_1, relu)"]
    B --> C["layer_2: fc(layer_1, n_hidden_2, relu)"]
    C --> D["value: fc(layer_2, 1)"]
    C --> E["action_values: fc(layer_2, action_size)"]
    E --> F["action_probs: softmax(action_values)"]
    E --> G["action_value_pred: masked action probability"]
    
    D --> H["value_loss: MSE(target - value)"]
    G --> I["pg_loss: -log(action_prob) * (target - value)"]
    
    H --> J["Combined Loss"]
    I --> J
    K["l2_loss: L2 regularization"] --> J
    
    J --> L["AdamOptimizer.minimize()"]
```

Sources: [policy_gradient/reinforce_w_baseline.py:52-76]()

## Implementation Details

### Network Construction

The `_build_policy_net()` method constructs the neural network architecture:

- **Input Layer**: State input placeholder `[None, state_size]`
- **Hidden Layers**: Two fully connected layers with ReLU activation
- **Output Heads**: 
  - Value function: Single output neuron for state value estimation
  - Policy function: `action_size` outputs with softmax activation

The network uses shared representation learning where both policy and value functions benefit from common feature extraction in the hidden layers.

Sources: [policy_gradient/reinforce_w_baseline.py:52-76]()

### Loss Function Components

The training objective combines three loss components:

```mermaid
graph LR
    A["pg_loss"] --> D["Combined Loss"]
    B["value_loss"] --> D
    C["l2_loss"] --> D
    
    A1["Policy Gradient Loss"] --> A
    A2["-log(action_prob) * advantage"] --> A1
    
    B1["Value Function Loss"] --> B
    B2["MSE(target - predicted_value)"] --> B1
    
    C1["L2 Regularization"] --> C
    C2["0.002 * sum(weight_squares)"] --> C1
    
    D --> E["loss = pg_loss + 5*value_loss + 0.002*l2_loss"]
```

| Component | Weight | Formula | Purpose |
|-----------|--------|---------|---------|
| Policy Gradient | 1.0 | `-log(π(a|s)) * (G - V(s))` | Policy optimization |
| Value Function | 5.0 | `MSE(G - V(s))` | Baseline estimation |
| L2 Regularization | 0.002 | `Σ(w²)` | Prevent overfitting |

Sources: [policy_gradient/reinforce_w_baseline.py:69-72]()

### Action Selection and Policy Evaluation

The agent provides two key methods for policy interaction:

```mermaid
sequenceDiagram
    participant Agent as "PolicyGradientNNAgent"
    participant Network as "Neural Network"
    participant Env as "Environment"
    
    Agent->>Network: get_policy(state, sess)
    Network-->>Agent: action_probabilities
    Agent->>Agent: np.random.choice(actions, p=probabilities)
    Agent->>Env: execute_action(selected_action)
    Env-->>Agent: next_state, reward, done
```

- `get_policy()`: Returns probability distribution over actions [policy_gradient/reinforce_w_baseline.py:84-87]()
- `get_action()`: Samples action from policy distribution [policy_gradient/reinforce_w_baseline.py:78-81]()

Sources: [policy_gradient/reinforce_w_baseline.py:78-87]()

### Training Process

The `learn()` method implements the REINFORCE with baseline update:

1. **Return Calculation**: Computes discounted cumulative returns for each timestep
2. **Advantage Computation**: Uses `(G_t - V(s_t))` as advantage estimate
3. **Network Update**: Performs gradient descent on combined loss function

```python
# Monte Carlo return calculation
target = sum([self.gamma**i * r for i, (s, a, s1, r, d) in enumerate(episode[t:])])
```

The advantage function `(target - value)` serves as both the policy gradient weight and the value function target, enabling shared learning between policy and baseline.

Sources: [policy_gradient/reinforce_w_baseline.py:90-98]()

## Performance and Results

### CartPole-v0 Environment

The policy gradient implementation demonstrates successful learning on the CartPole-v0 environment:

- **REINFORCE**: Solved after 632 episodes
- **REINFORCE with Baseline**: Improved variance reduction and stability

The baseline version shows reduced variance in training due to the advantage estimation, though both methods achieve the solution threshold for CartPole-v0.

### Hyperparameter Configuration

| Parameter | Value | Description |
|-----------|-------|-------------|
| Learning Rate | 0.5 | Adam optimizer learning rate |
| Discount Factor | 0.99 | Reward discounting |
| Hidden Layer 1 | 20 neurons | First hidden layer size |
| Hidden Layer 2 | 20 neurons | Second hidden layer size |
| L2 Regularization | 0.002 | Weight decay coefficient |

Sources: [policy_gradient/README.md:1-31](), [policy_gradient/reinforce_w_baseline.py:21-27]()

---

