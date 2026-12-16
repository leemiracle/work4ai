<!-- source: DeepWiki mcp.deepwiki.com · repo andri27-ts/Reinforcement-Learning · extra page DQN Variants · fetched 2026-12-07 -->

# DQN Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Week3/README.md](Week3/README.md)
- [Week3/imgs/DQN_variations.png](Week3/imgs/DQN_variations.png)
- [Week3/imgs/Dueling_img.png](Week3/imgs/Dueling_img.png)
- [Week3/imgs/double_Qlearning_formula.png](Week3/imgs/double_Qlearning_formula.png)
- [Week3/imgs/multistep_formula.png](Week3/imgs/multistep_formula.png)
- [Week3/imgs/noisenet_formula.png](Week3/imgs/noisenet_formula.png)

</details>



This page documents the variants of Deep Q-Network (DQN) implemented in the codebase, focusing on Double Q-learning, Dueling Networks, Noisy Nets, and Multi-step Learning approaches. These variants address different limitations of the original DQN algorithm and are applied to the Atari Pong environment. For basic DQN implementation details, see [DQN Components](#2.2.1).

## Overview of DQN Variants

While the basic DQN algorithm was groundbreaking for reinforcement learning with high-dimensional inputs, it has several limitations. The variants implemented in this repository address these limitations:

| Variant | Main Purpose | Key Innovation |
|---------|--------------|----------------|
| Double DQN | Reduce overestimation bias | Decouples action selection and evaluation |
| Dueling Networks | Better value estimation | Separates state value and action advantage functions |
| Noisy Nets | Improve exploration | Replaces ε-greedy with parametric noise in network weights |
| Multi-step Learning | Faster value propagation | Uses n-step returns instead of single-step returns |

```mermaid
flowchart TD
    subgraph "DQN Architecture Family"
        DQN["Base DQN"] --> DoubleDQN["Double DQN"]
        DQN --> DuelingDQN["Dueling Networks"]
        DQN --> NoisyNets["Noisy Nets"]
        DQN --> MultiStep["Multi-step Learning"]
        
        DoubleDQN --> Rainbow["Rainbow DQN"]
        DuelingDQN --> Rainbow
        NoisyNets --> Rainbow
        MultiStep --> Rainbow
    end
```

Sources: [Week3/README.md:1-11]()

## Implementation Architecture

The implementation of these variants is distributed across several files in the codebase:

```mermaid
flowchart TD
    Main["main.py\nDQN_HYPERPARAMS"] --> Agent["agents.py\nAgent class"]
    Main --> Environment["Atari Pong Environment"]
    
    Agent --> CentralControl["central_control.py\nCentralControl class"]
    Agent --> ReplayBuffer["buffers.py\nReplayBuffer class"]
    
    CentralControl --> Networks["neural_net.py\nDQN, DuelingDQN, NoisyLinear"]
    
    Environment --> AtariWrappers["atari_wrappers.py\nEnvironment Wrappers"]
    
    subgraph "Variant Enablement"
        Main -->|"double_DQN: True"| DoubleDQN["Double DQN"]
        Main -->|"dueling: True"| DuelingNet["Dueling Networks"]
        Main -->|"noisy_net: True"| NoisyNet["Noisy Nets"]
        Main -->|"n_multi_step: 2"| MultiStep["Multi-step Learning"]
    end
```

Sources: [Week3/README.md:85-92]()

## Double DQN

### Purpose and Theory

Double DQN addresses the overestimation bias in the original DQN algorithm. Standard Q-learning uses the same maximum operation for both action selection and evaluation, which can lead to overoptimistic value estimates, especially in noisy environments.

The formula for Double DQN:

![Double Q-learning formula](Week3/imgs/double_Qlearning_formula.png)

Double DQN decouples the selection of actions from their evaluation by:
1. Using the online network to select the action (argmax)
2. Using the target network to evaluate the action

### Implementation

In the implementation, Double DQN is integrated through the `calculate_loss` method in the `CentralControl` class. When enabled, it uses a different formula to calculate target Q-values:

```
# Standard DQN
Q_target = reward + gamma * max(Q_target_network(next_state))

# Double DQN  
best_action = argmax(Q_online_network(next_state))
Q_target = reward + gamma * Q_target_network(next_state, best_action)
```

### Usage

To enable Double DQN, set the following in the hyperparameters:

```python
DQN_HYPERPARAMS = {
    'double_DQN': True,
    # other parameters...
}
```

Sources: [Week3/README.md:15-27]()

## Dueling Networks

### Purpose and Theory

Dueling Networks separate the estimation of state value function V(s) and the advantage function A(s,a). This separation allows the network to learn which states are valuable without having to learn the effect of each action for each state, which is particularly useful in states where actions don't affect the environment significantly.

The architecture looks like this:

![Dueling Network architecture](Week3/imgs/Dueling_img.png)

### Implementation

Dueling Networks are implemented in the `neural_net.py` file through the `DuelingDQN` class. The network architecture splits into two streams after the convolutional layers:
1. A state value stream V(s)
2. An advantage stream A(s,a)

These streams are then combined to form the Q-value:

```
Q(s,a) = V(s) + (A(s,a) - mean(A(s,.)))
```

By subtracting the mean of the advantage function, the network ensures that the advantage function values only provide relative comparisons between actions.

### Usage

To enable Dueling Networks, set the following in the hyperparameters:

```python
DQN_HYPERPARAMS = {
    'dueling': True,
    # other parameters...
}
```

Sources: [Week3/README.md:31-44]()

## Noisy Networks

### Purpose and Theory

Noisy Networks address the limitation of the ε-greedy exploration strategy, which uses a fixed probability of random action that doesn't adapt to the agent's knowledge. Noisy Nets introduce parametric noise to the network weights, allowing the agent to learn a state-dependent exploration strategy.

The formula for a noisy linear layer:

![NoisyNet formula](Week3/imgs/noisenet_formula.png)

### Implementation

Noisy Networks are implemented in the `neural_net.py` file through the `NoisyLinear` class, which replaces standard linear layers. When enabled, the DQN or DuelingDQN network uses these noisy layers instead of regular linear layers.

Key features of the implementation:
- Each weight is represented as a deterministic value plus a noise component
- The noise is state-dependent, allowing more exploration in unfamiliar states
- The noise parameters are learned through backpropagation
- Epsilon-greedy exploration is disabled when using Noisy Nets

### Usage

To enable Noisy Networks, set the following in the hyperparameters:

```python
DQN_HYPERPARAMS = {
    'noisy_net': True,
    # other parameters...
}
```

Sources: [Week3/README.md:48-60]()

## Multi-step Learning

### Purpose and Theory

Multi-step learning accelerates value propagation by using n-step returns instead of single-step returns. This is particularly valuable in environments with sparse rewards, as it allows reward information to propagate faster through the value function.

The formula for the n-step return:

![Multi-step formula](Week3/imgs/multistep_formula.png)

### Implementation

Multi-step learning is implemented through:
1. The `ReplayBuffer` class in `buffers.py` - stores and samples n-step transitions
2. The `calculate_loss` method in `CentralControl` class - uses n-step returns for updates

The implementation uses a forward-view multi-step approach similar to TD(λ), but with a fixed number of steps.

### Usage

To enable Multi-step learning, set the following in the hyperparameters:

```python
DQN_HYPERPARAMS = {
    'n_multi_step': 2,  # or 3 for three-step learning
    # other parameters...
}
```

Sources: [Week3/README.md:64-77]()

## Experimental Results

The repository includes experimental results comparing the performance of different DQN variants on the Atari Pong environment. The evaluation metrics used are the mean rewards over the last 10 games and the last 40 games.

Key findings from the experiments:

- The 2-step DQN outperformed the basic DQN, showing that multi-step learning helps
- The 2-step Dueling DQN performed slightly worse than the 2-step DQN in the specific experiment
- All variants learned the game well after only about 120 training games

![DQN Variants Performance](Week3/imgs/DQN_variations.png)

The authors note that while 2-step Dueling DQN showed lower performance in this specific test, the original Dueling DQN paper reported better results across a wider range of games. This highlights the importance of testing variants across multiple environments before drawing conclusions.

```mermaid
flowchart LR
    subgraph "Performance Comparison"
        BasicDQN["Basic DQN"] -->|"Medium Performance"| Performance1["~15 score"]
        TwoStepDQN["2-step DQN"] -->|"Best Performance"| Performance2["~17 score"]
        TwoStepDuelingDQN["2-step Dueling DQN"] -->|"Good Performance"| Performance3["~14 score"]
    end
```

Sources: [Week3/README.md:95-106]()

## Combining DQN Variants

One of the strengths of these implementations is that multiple variants can be combined to create more powerful agents. The combinations can potentially address multiple limitations of the basic DQN algorithm simultaneously.

For example, to create a sophisticated agent that combines Double DQN, Dueling Networks, and 2-step learning:

```python
DQN_HYPERPARAMS = {
    'double_DQN': True,   # Reduce overestimation bias
    'dueling': True,      # Better value estimation
    'n_multi_step': 2,    # Faster value propagation
    # other parameters...
}
```

These combinations form the foundation for the Rainbow DQN algorithm, which combines all these improvements (along with Prioritized Experience Replay and Distributional RL) into a state-of-the-art DQN agent.

Sources: [Week3/README.md:9-11](), [Week3/README.md:20-27](), [Week3/README.md:38-44](), [Week3/README.md:56-60](), [Week3/README.md:71-77]()

---

