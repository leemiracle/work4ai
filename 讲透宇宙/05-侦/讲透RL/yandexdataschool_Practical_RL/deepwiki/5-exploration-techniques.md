<!-- source: DeepWiki mcp.deepwiki.com · repo yandexdataschool/Practical_RL · page 5 Exploration Techniques · fetched 2026-12-07 -->

# Exploration Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [week03_model_free/README.md](week03_model_free/README.md)
- [week05_explore/README.md](week05_explore/README.md)
- [week05_explore/deep_see.png](week05_explore/deep_see.png)
- [week05_explore/q_learning_agent.py](week05_explore/q_learning_agent.py)
- [week05_explore/replay_buffer.py](week05_explore/replay_buffer.py)
- [week05_explore/week5.ipynb](week05_explore/week5.ipynb)
- [week07_seq2seq/README.md](week07_seq2seq/README.md)
- [week07_seq2seq/practice_tf.ipynb](week07_seq2seq/practice_tf.ipynb)
- [week07_seq2seq/practice_torch.ipynb](week07_seq2seq/practice_torch.ipynb)
- [week10_planning/README.md](week10_planning/README.md)

</details>



This page documents the exploration techniques implemented in the Practical RL codebase. Exploration techniques are strategies used in reinforcement learning to balance between exploiting current knowledge and exploring new possibilities. For information about value-based methods, see [Value Iteration and Q-Learning](#2.3), and for policy gradient methods, see [Policy Gradient Methods](#4).

## Overview of Exploration-Exploitation Dilemma

In reinforcement learning, an agent must balance two competing objectives:
- **Exploitation**: Using existing knowledge to maximize rewards
- **Exploration**: Gathering new information that might improve future decisions

Without adequate exploration, agents may get stuck in suboptimal solutions. Without enough exploitation, agents waste resources trying suboptimal actions when better ones are known.

```mermaid
flowchart TD
    A["Reinforcement Learning Agent"] --> B["Exploration-Exploitation Dilemma"]
    B --> C["Exploitation\n(Use what we know)"]
    B --> D["Exploration\n(Learn more)"]
    
    C --> E["Higher immediate reward"]
    D --> F["Better long-term policy"]
    
    G["Exploration Techniques"] --> H["Multi-Armed Bandits"]
    G --> I["MDP Exploration"]
    
    H --> J["Epsilon-Greedy"]
    H --> K["UCB"]
    H --> L["Thompson Sampling"]
    
    I --> M["Epsilon-Greedy Q-Learning"]
    I --> N["Reward Shaping"]
    I --> O["Curiosity-Driven"]
```

Sources: [week05_explore/week5.ipynb:153-191](). [week05_explore/README.md:1-31]()

## Multi-Armed Bandits

The multi-armed bandit problem represents a simplified scenario where an agent must repeatedly choose between different actions (arms) with unknown reward distributions. This serves as a fundamental testbed for exploration strategies.

### Bernoulli Bandit Environment

The codebase implements a `BernoulliBandit` class that simulates a bandit with arms that produce binary rewards (0 or 1) with unknown probabilities.

```mermaid
classDiagram
    class BernoulliBandit {
        -_probs: array
        +action_count(): int
        +pull(action): float
        +optimal_reward(): float
        +action_value(action): float
    }
    
    class AbstractAgent {
        +init_actions(n_actions)
        +get_action(): int
        +update(action, reward)
    }
    
    AbstractAgent <|-- RandomAgent
    AbstractAgent <|-- EpsilonGreedyAgent
    AbstractAgent <|-- UCBAgent
    AbstractAgent <|-- ThompsonSamplingAgent
    
    BernoulliBandit -- AbstractAgent : interacts with >
```

Sources: [week05_explore/week5.ipynb:194-226](). [week05_explore/week5.ipynb:227-267]()

### Epsilon-Greedy Strategy

The epsilon-greedy strategy balances exploration and exploitation by:
- With probability ε: Choose a random action (exploration)
- With probability 1-ε: Choose the best action according to current estimates (exploitation)

Implementation in the codebase:

```python
def get_action(self):
    if np.random.random() < self._epsilon:
        return np.random.randint(len(self._successes))  # Explore
    else:
        return np.argmax(self._successes / (self._successes + self._failures + 0.1))  # Exploit
```

Sources: [week05_explore/week5.ipynb:273-312](). [week05_explore/q_learning_agent.py:87-112]()

### UCB (Upper Confidence Bound)

UCB balances exploration and exploitation by selecting actions that maximize the sum of:
1. Current estimate of the action's value
2. A bonus that encourages exploration of less-frequent actions

The formula used is:
`UCB(a) = Q(a) + c * sqrt(log(t) / N(a))`

Where:
- Q(a) is the estimated value of action a
- t is the total number of actions taken so far
- N(a) is the number of times action a has been taken
- c is a parameter controlling exploration

Implementation in the codebase:

```python
def get_action(self):
    pulls = self._successes + self._failures + 0.1
    return np.argmax(self._successes / pulls + np.sqrt(2 * np.log(self._total_pulls + 0.1) / pulls))
```

Sources: [week05_explore/week5.ipynb:318-354]()

### Thompson Sampling

Thompson sampling takes a Bayesian approach to exploration by:
1. Maintaining a probability distribution over the possible reward probabilities for each action
2. Sampling from these distributions
3. Selecting the action with the highest sampled value

Implementation in the codebase:

```python
def get_action(self):
    return np.argmax(np.random.beta(self._successes + 1, self._failures + 1))
```

Sources: [week05_explore/week5.ipynb:360-394]()

### Performance Comparison

The codebase includes functionality to measure regret (the difference between rewards received by an optimal strategy and the actual strategy) to compare different exploration techniques.

```mermaid
graph LR
    A["Regret Comparison"] --> B["RandomAgent\n(High Regret)"]
    A --> C["EpsilonGreedyAgent\n(Medium-High Regret)"]
    A --> D["UCBAgent\n(Medium-Low Regret)"]
    A --> E["ThompsonSamplingAgent\n(Low Regret)"]
    
    F["Key Metrics"] --> G["Cumulative Regret"]
    F --> H["Average Reward"]
    F --> I["Best Arm Identification"]
```

Sources: [week05_explore/week5.ipynb:396-442](). [week05_explore/week5.ipynb:443-457]()

## Exploration in Markov Decision Processes (MDPs)

MDPs extend beyond simple bandits to sequential decision-making problems where actions affect both immediate rewards and future states.

### Epsilon-Greedy Q-Learning

The Q-learning agent in the codebase uses epsilon-greedy exploration to balance exploration and exploitation in MDPs:

```python
def get_action(self, state):
    possible_actions = self.get_legal_actions(state)
    
    if len(possible_actions) == 0:
        return None
        
    epsilon = self.epsilon
    
    if np.random.rand() < epsilon:
        return np.random.choice(possible_actions)  # Explore
    
    return self.get_best_action(state)  # Exploit
```

The agent updates Q-values using the standard Q-learning update rule:

```python
def update(self, state, action, reward, next_state, done):
    gamma = self.discount
    learning_rate = self.alpha
    
    q = reward + gamma * (1 - done) * self.get_value(next_state)
    q = (1 - learning_rate) * self.get_qvalue(state, action) + learning_rate * q
    
    self.set_qvalue(state, action, q)
```

Sources: [week05_explore/q_learning_agent.py:7-112](). [week05_explore/week5.ipynb:1152-1264]()

### Experience Replay

Experience replay improves learning efficiency by:
1. Storing transitions (state, action, reward, next_state, done) in a replay buffer
2. Sampling random batches from this buffer for training
3. Breaking correlations between sequential experiences

The `ReplayBuffer` class in the codebase implements this functionality:

```mermaid
classDiagram
    class ReplayBuffer {
        -_storage: list
        -_maxsize: int
        -_next_idx: int
        +add(obs_t, action, reward, obs_tp1, done)
        +sample(batch_size): tuple
    }
    
    class QLearningAgent {
        +update(state, action, reward, next_state, done)
    }
    
    QLearningAgent --> ReplayBuffer : uses >
```

Sources: [week05_explore/replay_buffer.py:1-75](). [week05_explore/week5.ipynb:1265-1308]()

### Reward Shaping

Reward shaping adds auxiliary rewards to guide exploration, particularly useful in sparse-reward environments. Common forms include:

1. **State visitation counts**:
   - Track how often each state is visited
   - Provide bonus rewards for less-visited states
   
2. **Novelty-based exploration**:
   - Measure the "novelty" of a state
   - Reward exploring novel states

Implementation typically involves modifying the reward function:

```python
def shaped_reward(original_reward, state, next_state):
    # Add exploration bonus based on state visitation counts
    exploration_bonus = 1.0 / sqrt(state_visit_counts[next_state] + 1)
    return original_reward + exploration_bonus
```

Sources: [week05_explore/week5.ipynb:1309-1378]()

### Curiosity-Driven Exploration

Curiosity-driven exploration generates intrinsic rewards based on an agent's ability to predict the consequences of its actions. The core idea is:

1. Train a model to predict state transitions
2. Use prediction errors as intrinsic rewards
3. Encourage the agent to seek experiences that its current knowledge cannot predict well

```mermaid
flowchart TD
    A["Agent"] --> B["Actions"]
    B --> C["Environment"]
    C --> D["External Reward"]
    C --> E["Next State"]
    
    E --> F["Prediction Model"]
    F --> G["Predicted Next State"]
    
    E -- "Compare" --> G
    H["Prediction Error"] --> I["Intrinsic Reward"]
    
    D --> J["Total Reward"]
    I --> J
    
    J --> A
```

Sources: [week05_explore/week5.ipynb:1379-1565]()

### Random Network Distillation

Random Network Distillation (RND) is a more advanced curiosity-driven exploration technique that:

1. Uses a fixed, randomly initialized target network to generate embeddings of states
2. Trains a predictor network to match these embeddings
3. Uses the prediction error as an intrinsic reward signal

This technique avoids some pitfalls of standard prediction-error approaches, like the "noisy TV problem" where agents get stuck watching unpredictable noise.

Sources: [week05_explore/week5.ipynb:1566-1622]()

## Applications and Advanced Techniques

### Exploration in Deep Reinforcement Learning

In deep RL, exploration techniques need to scale to high-dimensional state spaces:

1. **Parameter space noise**: Adding noise to the agent's parameters rather than actions
2. **Bootstrapped DQN**: Maintaining multiple value function heads to represent uncertainty
3. **Noisy Networks**: Adding noise to network parameters for state-dependent exploration

### Integration with Planning Algorithms

Exploration techniques can be integrated with planning algorithms like Monte Carlo Tree Search (MCTS):

```mermaid
flowchart TD
    A["Monte Carlo Tree Search"] --> B["Selection\n(UCB)"]
    B --> C["Expansion"]
    C --> D["Simulation"]
    D --> E["Backpropagation"]
    E --> B
    
    F["Exploration Parameters"] --> B
    F --> D
```

MCTS uses the UCB formula for tree exploration, balancing the exploitation of promising moves with the exploration of less-visited branches.

Sources: [week10_planning/README.md:1-27]()

### Exploration in Sequential Decision Problems

For sequence-to-sequence learning problems (like those in week07), exploration techniques help find optimal sequences:

1. **Self-critical sequence training**: Using the model's own outputs during training as a baseline
2. **Beam search with exploration**: Modifying beam search to include some randomness

Sources: [week07_seq2seq/practice_tf.ipynb:32-62](). [week07_seq2seq/practice_torch.ipynb:7-31]()

## Summary of Exploration Techniques

| Technique | Environment | Key Idea | Advantages | Disadvantages |
|-----------|-------------|----------|------------|--------------|
| Epsilon-Greedy | Bandits, MDPs | Random action with probability ε | Simple, effective | Uniform exploration regardless of uncertainty |
| UCB | Bandits | Optimism in the face of uncertainty | Provably efficient | Requires careful tuning of exploration constant |
| Thompson Sampling | Bandits | Bayesian posterior sampling | Natural uncertainty handling | Requires maintaining distributions |
| Count-based Exploration | MDPs | Reward novelty based on visit counts | Simple, intuitive | Struggles in large state spaces |
| Curiosity-driven | MDPs | Reward prediction errors | Works in sparse reward settings | Can focus on irrelevant details |
| RND | MDPs | Prediction error of random features | Robust to stochasticity | Computational overhead |
| Experience Replay | MDPs | Sample from past experiences | Breaks correlations | Memory intensive |

Sources: [week05_explore/README.md:1-31](). [week05_explore/week5.ipynb:153-191]()

---

