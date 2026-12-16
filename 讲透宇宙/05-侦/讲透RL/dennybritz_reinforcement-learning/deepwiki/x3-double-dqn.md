<!-- source: DeepWiki mcp.deepwiki.com · repo dennybritz/reinforcement-learning · extra page Double DQN · fetched 2026-11-13 -->

# Double DQN

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DQN/Double DQN Solution.ipynb](DQN/Double DQN Solution.ipynb)
- [DQN/README.md](DQN/README.md)

</details>



## Purpose and Scope

This document explains the Double Deep Q-Network (Double DQN) algorithm, an improvement over the standard Deep Q-Network (DQN) implementation. Double DQN addresses the overestimation bias problem inherent in Q-learning and standard DQN. For information about the basic DQN implementation, see [Deep Q-Networks](#3.5).

Sources: [DQN/README.md:17-18]()

## Overview of Double DQN

Double DQN is a refinement of the DQN algorithm that addresses a significant shortcoming: the tendency to overestimate Q-values. This overestimation occurs because standard DQN uses the same network for both selecting and evaluating actions, leading to a positive bias in value estimation that can harm learning performance.

```mermaid
flowchart LR
    subgraph "Standard DQN"
        A1["State s'"] --> B1["Q-Network"]
        B1 --> C1["max Q-value"]
        C1 --> D1["TD Target"]
    end
    
    subgraph "Double DQN"
        A2["State s'"] --> B2["Q-Network"]
        A2 --> C2["Target Network"]
        B2 --> D2["Action Selection"]
        D2 --> E2["argmax a'"]
        E2 --> F2["Value Estimation"]
        C2 --> F2
        F2 --> G2["TD Target"]
    end
```

Sources: [DQN/README.md:17-18](), [DQN/Double DQN Solution.ipynb:427-434]()

## The Overestimation Problem

In standard Q-learning and DQN, the TD target is calculated using:

Q(s,a) ← r + γ · max<sub>a'</sub> Q(s',a')

The max operation tends to select overestimated values, creating a positive bias. This is particularly problematic in environments with noisy or inaccurate rewards, where the agent might mistakenly favor suboptimal actions due to overestimated Q-values.

```mermaid
flowchart TD
    subgraph "Overestimation Process"
        A["Many Q-value estimates"] --> B["Some estimates are too high due to noise/approximation"]
        B --> C["max operation selects highest values"]
        C --> D["Systematic overestimation of value"]
        D --> E["Agent follows suboptimal policy"]
    end
```

Sources: [DQN/README.md:17-18]()

## Double DQN Solution

Double DQN decouples the action selection from the action evaluation using the two networks already available in DQN:

1. The online Q-network selects the best action
2. The target network evaluates that action

This effectively changes the TD target calculation to:

Q(s,a) ← r + γ · Q<sub>target</sub>(s', argmax<sub>a'</sub> Q<sub>online</sub>(s',a'))

```mermaid
flowchart LR
    A["Input State s'"] --> B["Q-Network"]
    A --> C["Target Network"]
    
    B --> D["Action Selection\nargmax a' Q(s',a')"]
    D --> E["Selected Action a'"]
    
    E --> F["Value Estimation\nQ_target(s',a')"]
    C --> F
    
    F --> G["TD Target\nr + γ · Q_target(s',a')"]
```

Sources: [DQN/Double DQN Solution.ipynb:427-434]()

## Implementation Details

The implementation of Double DQN in this repository requires only a small modification to the standard DQN algorithm. This change occurs during the calculation of the target Q-values for the TD update.

### Key Components

1. **Q-Estimator**: The online network that selects actions
2. **Target Estimator**: The target network that evaluates the selected actions
3. **Replay Memory**: Stores transitions for experience replay
4. **State Processor**: Processes raw environment observations

```mermaid
flowchart TD
    A["Environment\n(Atari Game)"] --> B["StateProcessor"]
    B --> C["Current State"]
    C --> D["Q-Estimator Network"]
    D --> E["Action Selection"]
    E --> A
    
    A --> F["Reward + Next State"]
    F --> G["Replay Memory"]
    G --> H["Sample Batch"]
    
    H --> I["Calculate TD Targets"]
    
    subgraph "Double DQN Logic"
        J["Q-Estimator"] --> K["Select Best Actions\n(argmax)"]
        L["Target Estimator"] --> M["Evaluate Selected Actions"]
        K --> M
    end
    
    I --> N["Update Q-Estimator"]
```

Sources: [DQN/Double DQN Solution.ipynb:87-166](), [DQN/Double DQN Solution.ipynb:474-476]()

### Double DQN Update Logic

The critical section implementing Double DQN is found in the `deep_q_learning` function:

```mermaid
flowchart TD
    A["Sample Batch from Replay Memory"] --> B["Predict Q-values for next states\nusing Q-Network"]
    B --> C["Find best actions using argmax"]
    C --> D["Predict Q-values for next states\nusing Target Network"]
    D --> E["Extract values for selected actions only"]
    E --> F["Calculate TD targets"]
    F --> G["Update Q-Network"]
```

The specific implementation difference is:

1. **Standard DQN**: Uses target network to find maximum Q-value directly
2. **Double DQN**: Uses online network to select action (argmax), then target network to evaluate it

Sources: [DQN/Double DQN Solution.ipynb:427-434]()

## Code Implementation

The Double DQN algorithm is implemented with just a few lines of code in the TD target calculation section:

```python
# This is where Double Q-Learning comes in!
q_values_next = q_estimator.predict(sess, next_states_batch)
best_actions = np.argmax(q_values_next, axis=1)  # Online network selects actions
q_values_next_target = target_estimator.predict(sess, next_states_batch)
targets_batch = reward_batch + np.invert(done_batch).astype(np.float32) * \
    discount_factor * q_values_next_target[np.arange(batch_size), best_actions]  # Target network evaluates
```

The key differences from standard DQN are:
1. Standard DQN would calculate max Q-values directly from target network
2. Double DQN uses a two-step process: select with Q-network, evaluate with target network

Sources: [DQN/Double DQN Solution.ipynb:427-434]()

## Training Process

The training process for Double DQN is nearly identical to standard DQN and follows these steps:

1. Initialize replay memory with random experiences
2. For each episode:
   - Reset environment and get initial state
   - For each time step:
     - Select action using epsilon-greedy policy
     - Execute action and observe reward and next state
     - Store transition in replay memory
     - Sample random batch from replay memory
     - Calculate Double DQN targets
     - Update Q-network with gradient descent
     - Periodically copy Q-network parameters to target network

The implementation uses TensorFlow for the neural networks and OpenAI Gym for the environment interface.

Sources: [DQN/Double DQN Solution.ipynb:266-457]()

## Usage in the Repository

Double DQN is demonstrated on the Atari Breakout environment. The implementation builds on the same infrastructure as standard DQN:

```mermaid
flowchart TD
    A["OpenAI Gym Environment"] --> B["StateProcessor"]
    B --> C["Double DQN Algorithm"]
    
    subgraph "Network Components"
        D["Q-Estimator"] 
        E["Target Estimator"]
    end
    
    C --> D
    C --> E
    
    D --> F["TensorFlow Session"]
    E --> F
    
    C --> G["Checkpoint Management"]
    C --> H["TensorBoard Monitoring"]
```

The example in the repository runs Double DQN with these parameters:
- Replay memory size: 500,000 transitions
- Initial replay memory population: 50,000 transitions
- Target network update frequency: Every 10,000 steps
- Discount factor: 0.99
- Epsilon annealing: 1.0 to 0.1 over 500,000 steps
- Batch size: 32

Sources: [DQN/Double DQN Solution.ipynb:482-500]()

## Benefits and Performance

Double DQN offers several advantages over standard DQN:

1. **More accurate value estimation**: Reduces overestimation bias
2. **Improved stability**: More consistent learning performance
3. **Better policies**: Less likely to get stuck in suboptimal behaviors
4. **Same computational cost**: Requires no additional networks beyond standard DQN

Research has shown that Double DQN can significantly improve performance on Atari games, often learning faster and achieving higher scores than standard DQN.

Sources: [DQN/README.md:17-18]()

## Summary

Double DQN is a simple yet effective enhancement to the standard DQN algorithm that addresses the overestimation bias problem. By using separate networks for action selection and action evaluation, Double DQN produces more accurate Q-value estimates, which leads to better policies. The implementation in this repository demonstrates how this improvement can be achieved with minimal changes to the standard DQN algorithm.

---

