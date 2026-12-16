<!-- source: DeepWiki mcp.deepwiki.com · repo MorvanZhou/Reinforcement-learning-with-tensorflow · extra page Prioritized Experience Replay DQN · fetched 2026-11-13 -->

# Prioritized Experience Replay DQN

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contents/5.2_Prioritized_Replay_DQN/RL_brain.py](contents/5.2_Prioritized_Replay_DQN/RL_brain.py)

</details>



## Purpose and Scope

This document details the Prioritized Experience Replay (PER) extension to Deep Q-Networks (DQN). PER enhances learning efficiency by sampling more important transitions more frequently, rather than uniformly sampling from the replay buffer. For information about the basic DQN implementation, see [Basic DQN](#2.2.1). For other DQN variants, see [Double DQN](#2.2.2) and [Dueling DQN](#2.2.3).

## Key Concepts

Prioritized Experience Replay addresses a key limitation in standard DQN: uniform sampling from the replay buffer treats all experiences equally, regardless of their informational value. PER instead prioritizes transitions with higher Temporal-Difference (TD) errors, which indicate experiences from which the agent can learn more effectively.

### Core Components

1. **Priority Assignment**: Transitions with higher TD errors receive higher sampling priority
2. **Importance Sampling**: Corrects the bias introduced by non-uniform sampling
3. **SumTree Data Structure**: Efficiently stores and samples transitions based on priority

Sources: [contents/5.2_Prioritized_Replay_DQN/RL_brain.py:2-4]()

## SumTree Data Structure

The SumTree is a specialized binary tree that efficiently stores priorities and enables proportional sampling based on those priorities.

### SumTree Diagram

```mermaid
graph TD
    subgraph "SumTree Structure"
        Root["Root Node: Total Priority Sum"] --> L1["Left Child"]
        Root --> R1["Right Child"]
        L1 --> L2["Left Grandchild"]
        L1 --> R2["Right Grandchild"]
        R1 --> L3["Left Grandchild"]
        R1 --> R3["Right Grandchild"]
        
        L2 --> P1["Priority Value 1"]
        R2 --> P2["Priority Value 2"]
        L3 --> P3["Priority Value 3"]
        R3 --> P4["Priority Value 4"]
    end
    
    subgraph "Data Storage"
        P1 -.- D1["Transition 1 (s,a,r,s')"]
        P2 -.- D2["Transition 2 (s,a,r,s')"]
        P3 -.- D3["Transition 3 (s,a,r,s')"]
        P4 -.- D4["Transition 4 (s,a,r,s')"]
    end
```

Sources: [contents/5.2_Prioritized_Replay_DQN/RL_brain.py:18-86]()

### Key SumTree Operations

1. **Add**: Adds a new transition with given priority
2. **Update**: Updates priority value and propagates changes up the tree
3. **Get Leaf**: Samples a transition based on a priority value between 0 and total priority

The implementation uses an array representation of the tree where:
- Parent nodes (index 0 to capacity-2) store sum of child priorities
- Leaf nodes (index capacity-1 to 2*capacity-2) store individual transition priorities
- Data array stores the actual transition tuples

Sources: [contents/5.2_Prioritized_Replay_DQN/RL_brain.py:36-82]()

## Memory Management with PER

The Memory class builds upon SumTree to implement the complete prioritized experience replay mechanism.

### Memory Architecture

```mermaid
graph TD
    subgraph "Memory Class"
        Store["store(transition)"] --> ST["SumTree.add()"]
        Sample["sample(batch_size)"] --> SG["SumTree.get_leaf()"]
        BatchUpdate["batch_update(indices, errors)"] --> SU["SumTree.update()"]
    end
    
    subgraph "Parameters"
        Alpha["alpha: Priority Exponent (0.6)"]
        Beta["beta: IS Weight Exponent (0.4→1.0)"]
        Epsilon["epsilon: Small Constant (0.01)"]
    end
    
    Sample --> ISW["Calculate Importance Sampling Weights"]
    BatchUpdate --> CP["Clip and Power Errors"]
    
    Alpha --> CP
    Beta --> ISW
    Epsilon --> CP
```

Sources: [contents/5.2_Prioritized_Replay_DQN/RL_brain.py:89-129]()

### Key Memory Parameters

- **epsilon (0.01)**: Small constant added to TD errors to ensure non-zero priority
- **alpha (0.6)**: Determines how much prioritization is used (0 = uniform, 1 = full prioritization)
- **beta (0.4 → 1.0)**: Controls importance sampling weight; starts low and increases to 1

Sources: [contents/5.2_Prioritized_Replay_DQN/RL_brain.py:94-98]()

## PER-DQN Implementation

The DQNPrioritizedReplay class integrates prioritized experience replay with the standard DQN algorithm.

### Architecture Diagram

```mermaid
graph TB
    subgraph "DQNPrioritizedReplay Class"
        Init["__init__()"] --> BuildNet["_build_net()"]
        Choose["choose_action()"] --> QEval["q_eval Network"]
        Store["store_transition()"] --> MemStore["Memory.store()"]
        Learn["learn()"] --> Sample["Memory.sample()"]
        Learn --> CalcTarget["Calculate Q-target"]
        Learn --> UpdateNet["Update Eval Network"]
        Learn --> UpdatePriorities["Memory.batch_update()"]
    end
    
    subgraph "Neural Networks"
        QEval --> Output["Action Values"]
        QNext["q_next Network"] --> NextValues["Next State Values"]
    end
    
    subgraph "Experience Management"
        Memory["Memory (SumTree)"] --> Transitions["Prioritized Transitions"]
        Transitions --> Sample
        UpdatePriorities --> Memory
    end
    
    Environment["Environment"] --> State["State"]
    State --> Choose
    Choose --> Action["Action"]
    Action --> Environment
    Environment --> Reward["Reward"]
    Environment --> NextState["Next State"]
    
    State --> Store
    Action --> Store
    Reward --> Store
    NextState --> Store
```

Sources: [contents/5.2_Prioritized_Replay_DQN/RL_brain.py:132-145](), [contents/5.2_Prioritized_Replay_DQN/RL_brain.py:184-223]()

### Algorithm Flow

1. **Initialization**:
   - Create evaluation and target networks
   - Initialize Memory with SumTree if prioritized=True
   - Set hyperparameters (alpha, beta, epsilon)

2. **Store Transition**:
   - New experiences are stored with maximum priority to ensure they're sampled at least once
   - For non-prioritized mode, transitions are stored in a circular buffer

3. **Action Selection**:
   - Epsilon-greedy policy based on Q-values from evaluation network

4. **Learning Process**:
   - Sample batch based on priorities (or randomly if non-prioritized)
   - Calculate importance sampling weights to correct bias
   - Compute TD targets and errors
   - Update network weights
   - Update transition priorities based on new TD errors

Sources: [contents/5.2_Prioritized_Replay_DQN/RL_brain.py:224-282]()

## Implementation Details

### Network Structure

The implementation uses two identical neural networks:
- **Evaluation Network**: Computes Q-values for current states
- **Target Network**: Provides stable Q-value targets for learning

Each network consists of:
- Input layer (state features)
- Hidden layer with 20 units and ReLU activation
- Output layer (Q-values for each action)

Sources: [contents/5.2_Prioritized_Replay_DQN/RL_brain.py:184-222]()

### Priority Update Mechanism

1. Calculate absolute TD errors: `|Q_target - Q_eval|`
2. Convert errors to priorities: `(error + epsilon)^alpha`
3. Update SumTree with new priorities
4. Propagate changes upward through the tree

This ensures that transitions with higher errors have higher sampling probability in future batches.

Sources: [contents/5.2_Prioritized_Replay_DQN/RL_brain.py:268-273]()

### Importance Sampling

To correct the bias introduced by non-uniform sampling:
1. Calculate sampling probabilities: `p(i) = priority(i) / sum(priorities)`
2. Compute importance-sampling weights: `w(i) = (N * p(i))^(-beta)`
3. Normalize weights by dividing by max weight
4. Use weights to scale TD errors in loss function

The beta parameter starts at 0.4 and gradually increases to 1.0, reducing bias over time.

Sources: [contents/5.2_Prioritized_Replay_DQN/RL_brain.py:109-121](), [contents/5.2_Prioritized_Replay_DQN/RL_brain.py:211-212]()

## Key Parameters and Configurations

| Parameter | Default Value | Purpose |
|-----------|--------------|---------|
| alpha | 0.6 | Controls degree of prioritization (higher = more prioritization) |
| beta | 0.4 → 1.0 | Controls importance sampling correction (increases during training) |
| epsilon | 0.01 | Prevents zero priority for transitions |
| memory_size | 10000 | Capacity of replay buffer |
| batch_size | 32 | Number of transitions sampled per learning step |
| replace_target_iter | 500 | Frequency of target network updates |

Sources: [contents/5.2_Prioritized_Replay_DQN/RL_brain.py:94-98](), [contents/5.2_Prioritized_Replay_DQN/RL_brain.py:133-147]()

## Advantages and Limitations

### Advantages
- More efficient learning by focusing on informative transitions
- Better performance with limited memory capacity
- Can learn rare but significant events more effectively

### Limitations
- More complex implementation than standard DQN
- Introduces bias that must be corrected with importance sampling
- Computationally more expensive due to priority calculations and tree operations
- Requires tuning of additional hyperparameters (alpha, beta)

Sources: [contents/5.2_Prioritized_Replay_DQN/RL_brain.py:2-4]()

## Integration with Other DQN Variants

Prioritized Experience Replay is complementary to other DQN improvements like Double DQN and Dueling DQN. They can be combined to create more advanced DQN variants. This implementation focuses on Prioritized Experience Replay alone, but the codebase provides separate implementations for other variants.

Sources: [contents/5.2_Prioritized_Replay_DQN/RL_brain.py:159-160]()

---

