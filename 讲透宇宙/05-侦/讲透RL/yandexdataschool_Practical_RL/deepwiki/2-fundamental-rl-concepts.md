<!-- source: DeepWiki mcp.deepwiki.com · repo yandexdataschool/Practical_RL · page 2 Fundamental RL Concepts · fetched 2026-12-07 -->

# Fundamental RL Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [week01_intro/crossentropy_method.ipynb](week01_intro/crossentropy_method.ipynb)
- [week02_value_based/mdp.py](week02_value_based/mdp.py)
- [week02_value_based/seminar_vi.ipynb](week02_value_based/seminar_vi.ipynb)
- [week03_model_free/homework.ipynb](week03_model_free/homework.ipynb)
- [week04_[recap]_deep_learning/seminar_pytorch.ipynb](week04_[recap]_deep_learning/seminar_pytorch.ipynb)
- [week07_seq2seq/basic_model_tf.py](week07_seq2seq/basic_model_tf.py)
- [week07_seq2seq/basic_model_torch.py](week07_seq2seq/basic_model_torch.py)
- [week07_seq2seq/voc.py](week07_seq2seq/voc.py)
- [week08_pomdp/atari_util.py](week08_pomdp/atari_util.py)
- [week08_pomdp/env_pool.py](week08_pomdp/env_pool.py)
- [week10_planning/seminar_MCTS.ipynb](week10_planning/seminar_MCTS.ipynb)

</details>



This page provides an overview of core reinforcement learning (RL) concepts implemented in the Practical_RL repository. It covers the mathematical foundations and algorithmic approaches that form the basis of more advanced RL techniques. For information about deep reinforcement learning implementations, see [Deep Q-Networks](#3); for policy gradient methods, see [Policy Gradient Methods](#4); and for exploration techniques, see [Exploration Techniques](#5).

## Reinforcement Learning Framework

Reinforcement learning is a computational approach to learning from interaction with an environment. In this framework, an agent takes actions in an environment, receives observations and rewards, and learns to optimize its behavior to maximize cumulative reward over time.

```mermaid
flowchart LR
    subgraph "Reinforcement Learning Framework"
    A["Agent"] -->|"Action a<sub>t</sub>"|B["Environment"]
    B -->|"State s<sub>t+1</sub>, Reward r<sub>t+1</sub>"|A
    end
```

Sources: [week01_intro/crossentropy_method.ipynb:8-11](), [week03_model_free/homework.ipynb:197-203]()

## Markov Decision Processes (MDPs)

Markov Decision Processes provide the formal mathematical framework for most RL problems. An MDP is defined by:

- A set of states S
- A set of actions A
- Transition probabilities P(s'|s,a)
- Reward function R(s,a,s')
- Discount factor γ ∈ [0,1]

The goal in an MDP is to find a policy π that maximizes the expected cumulative discounted reward.

```mermaid
classDiagram
    class MDP {
        +transition_probs: dict
        +rewards: dict
        +initial_state: state
        +get_all_states()
        +get_possible_actions(state)
        +get_next_states(state, action)
        +get_reward(state, action, next_state)
        +get_transition_prob(state, action, next_state)
        +is_terminal(state)
        +reset()
        +step(action)
    }
    class FrozenLakeEnv {
        +MAPS: dict
        +desc: array
        +slip_chance: float
    }
    
    FrozenLakeEnv --|> MDP
```

Sources: [week02_value_based/seminar_vi.ipynb:7-13](), [week02_value_based/mdp.py:15-138]()

The MDP implementation in the codebase provides methods to:
- Query states and available actions
- Determine transition probabilities
- Calculate rewards
- Check if states are terminal
- Reset the environment
- Take steps in the environment

### Example: Creating an MDP

```python
transition_probs = {
    's0': {
        'a0': {'s0': 0.5, 's2': 0.5},
        'a1': {'s2': 1}
    },
    's1': {
        'a0': {'s0': 0.7, 's1': 0.1, 's2': 0.2},
        'a1': {'s1': 0.95, 's2': 0.05}
    },
    's2': {
        'a0': {'s0': 0.4, 's2': 0.6},
        'a1': {'s0': 0.3, 's1': 0.3, 's2': 0.4}
    }
}
rewards = {
    's1': {'a0': {'s0': +5}},
    's2': {'a1': {'s0': -1}}
}

from mdp import MDP
mdp = MDP(transition_probs, rewards, initial_state='s0')
```

Sources: [week02_value_based/seminar_vi.ipynb:50-70]()

## Value-Based Methods

Value-based methods in RL focus on estimating the value of states or state-action pairs to derive optimal policies.

### Value Iteration

Value Iteration is a dynamic programming algorithm that computes the optimal value function by iteratively applying the Bellman optimality equation:

V(s) = max_a [ ∑_s' P(s'|s,a) * (R(s,a,s') + γ * V(s')) ]

```mermaid
flowchart TD
    A["Initialize V(s)=0 for all states"] --> B["For each state s"]
    B --> C["For each action a from s"]
    C --> D["Calculate Q(s,a) = ∑ P(s'|s,a) * [R(s,a,s') + γ*V(s')]"]
    D --> E["V(s) = max_a Q(s,a)"]
    E --> F["Check if V changed significantly"]
    F -- "Yes" --> B
    F -- "No" --> G["Extract policy π(s) = argmax_a Q(s,a)"]
```

Sources: [week02_value_based/seminar_vi.ipynb:365-402](), [week02_value_based/seminar_vi.ipynb:620-641]()

Value Iteration Implementation:

```python
def value_iteration(mdp, state_values=None, gamma=0.9, num_iter=1000, min_difference=1e-5):
    state_values = state_values or {s: 0 for s in mdp.get_all_states()}
    for i in range(num_iter):
        new_state_values = {
            s: get_new_state_value(mdp, state_values, s, gamma) 
            for s in mdp.get_all_states()
        }
        
        diff = max(abs(new_state_values[s] - state_values[s]) 
                   for s in mdp.get_all_states())
        
        state_values = new_state_values
        if diff < min_difference:
            break
            
    return state_values
```

Sources: [week02_value_based/seminar_vi.ipynb:620-641]()

### Q-Learning

Q-Learning is a model-free algorithm that learns the action-value function Q(s,a) directly from interactions with the environment. It updates Q-values using the formula:

Q(s,a) := (1 - α) * Q(s,a) + α * (r + γ * max_a' Q(s',a'))

```mermaid
flowchart LR
    subgraph "Q-Learning Algorithm"
    A["Observe state s"] --> B["Select action a<br>(ε-greedy)"]
    B --> C["Take action a,<br>observe r, s'"]
    C --> D["Update Q(s,a) using<br>observed reward"]
    D --> A
    end
```

Sources: [week03_model_free/homework.ipynb:197-203](), [week03_model_free/homework.ipynb:219-341]()

Key Q-Learning implementation components:

```python
class QLearningAgent:
    def __init__(self, alpha, epsilon, discount, env):
        self.env = env
        self._qvalues = defaultdict(lambda: defaultdict(lambda: 0))
        self.alpha = alpha  # learning rate
        self.epsilon = epsilon  # exploration rate
        self.discount = discount  # discount factor
    
    def get_value(self, state):
        # V(s) = max_a Q(s,a)
        possible_actions = self.get_legal_actions(state)
        if len(possible_actions) == 0:
            return 0.0
        return max([self.get_qvalue(state, a) for a in possible_actions])
    
    def update(self, state, action, reward, next_state):
        # Q(s,a) := (1-alpha) * Q(s,a) + alpha * (r + gamma * V(s'))
        gamma = self.discount
        learning_rate = self.alpha
        new_q_value = (1-learning_rate) * self.get_qvalue(state, action) + \
                      learning_rate * (reward + gamma * self.get_value(next_state))
        self.set_qvalue(state, action, new_q_value)
```

Sources: [week03_model_free/homework.ipynb:219-294]()

## Policy-Based Methods

Policy-based methods directly optimize the policy without explicitly computing value functions.

### Cross-Entropy Method

The Cross-Entropy Method (CEM) is a simple policy optimization algorithm that:
1. Samples trajectories using the current policy
2. Selects elite trajectories (those with highest rewards)
3. Updates the policy based on actions from elite trajectories

```mermaid
flowchart TD
    A["Initialize policy (random)"] --> B["Generate N episodes<br>using current policy"]
    B --> C["Select elite episodes<br>(top percentile by reward)"]
    C --> D["Update policy based<br>on elite episodes"]
    D --> E["Check convergence"]
    E -- "Not converged" --> B
    E -- "Converged" --> F["Return optimized policy"]
```

Sources: [week01_intro/crossentropy_method.ipynb:217-222](), [week01_intro/crossentropy_method.ipynb:311-332]()

CEM implementation highlights:

```python
# Select elite trajectories
def select_elites(states_batch, actions_batch, rewards_batch, percentile):
    reward_threshold = np.percentile(rewards_batch, percentile)
    elite_indices = [i for i in range(len(rewards_batch)) if rewards_batch[i] >= reward_threshold]
    elite_states = [state for i in elite_indices for state in states_batch[i]]
    elite_actions = [action for i in elite_indices for action in actions_batch[i]]
    return elite_states, elite_actions

# Update policy based on elite trajectories
def get_new_policy(elite_states, elite_actions):
    new_policy = np.zeros([n_states, n_actions])
    
    # Count state-action occurrences
    for state, action in zip(elite_states, elite_actions):
        new_policy[state][action] += 1
    
    # Normalize
    for s in range(n_states):
        if sum(new_policy[s]) == 0:
            new_policy[s] = np.ones(n_actions) / n_actions
        else:
            new_policy[s] /= sum(new_policy[s])
    
    return new_policy
```

Sources: [week01_intro/crossentropy_method.ipynb:228-300](), [week01_intro/crossentropy_method.ipynb:311-369]()

## Monte Carlo Tree Search (MCTS)

Monte Carlo Tree Search is a planning algorithm that builds a search tree incrementally by performing random simulations to estimate state values.

```mermaid
flowchart TD
    A["Root Node (Current State)"] --> B["Selection<br>Choose child based on UCB"]
    B --> C["Expansion<br>Add new nodes to tree"]
    C --> D["Simulation<br>Random rollout to terminal state"]
    D --> E["Backpropagation<br>Update node statistics"]
    E --> B
```

Sources: [week10_planning/seminar_MCTS.ipynb:13-62]()

MCTS consists of four main steps:

1. **Selection**: Starting from the root, select nodes using a tree policy (typically UCB1) until reaching a leaf node.
   ```
   UCB1 = Q(s,a) + C_p * sqrt(2 * log(N) / n_a)
   ```
   where Q(s,a) is the estimated value, N is the parent visit count, n_a is the action visit count, and C_p is an exploration parameter.

2. **Expansion**: Add one or more child nodes to the tree.

3. **Simulation**: Perform a rollout from the expanded node using a default policy until reaching a terminal state.

4. **Backpropagation**: Update the statistics (visit counts and values) for all nodes in the traversed path.

Sources: [week10_planning/seminar_MCTS.ipynb:13-62](), [week10_planning/seminar_MCTS.ipynb:286-415]()

## Relationship Between RL Concepts

The following diagram illustrates the relationship between the fundamental RL concepts covered in this repository:

```mermaid
graph TD
    MDP["Markov Decision Process"] --> VB["Value-Based Methods"]
    MDP --> PB["Policy-Based Methods"]
    MDP --> MB["Model-Based Methods"]
    
    VB --> VI["Value Iteration<br>week02_value_based"]
    VB --> QL["Q-Learning<br>week03_model_free"]
    
    PB --> CEM["Cross-Entropy Method<br>week01_intro"]
    
    MB --> MCTS["Monte Carlo Tree Search<br>week10_planning"]
    
    VI -.-> DQN["Deep Q-Networks<br>week04+"]
    QL -.-> DQN
    CEM -.-> PG["Policy Gradient Methods<br>week04+"]
    
    classDef implemented stroke:#333,stroke-width:2px;
    classDef advanced stroke-dasharray: 5 5;
    
    class MDP,VI,QL,CEM,MCTS implemented;
    class DQN,PG advanced;
```

Sources: [All provided files]()

## Code Implementation Structure

This diagram shows how the fundamental RL concepts are organized in the codebase:

```mermaid
classDiagram
    class MDP {
        +transition_probs: dict
        +rewards: dict
        +get_all_states()
        +get_possible_actions(state)
        +step(action)
    }
    
    class QLearningAgent {
        +_qvalues: defaultdict
        +alpha: float
        +epsilon: float
        +discount: float
        +get_value(state)
        +update(state, action, reward, next_state)
        +get_best_action(state)
        +get_action(state)
    }
    
    class CrossEntropyMethod {
        +policy: numpy.ndarray
        +initialize_policy()
        +generate_session()
        +select_elites()
        +get_new_policy()
    }
    
    class MCTS {
        +root: MCTSNode
        +search(state, n_iters)
        +select_leaf()
        +expand_node(node, state)
        +simulate(state)
        +backpropagate(node, value)
    }
    
    MDP --> QLearningAgent: environment for
    MDP --> CrossEntropyMethod: environment for
    MDP --> MCTS: environment for
```

Sources: [week02_value_based/mdp.py:15-138](), [week03_model_free/homework.ipynb:219-341](), [week01_intro/crossentropy_method.ipynb:228-369](), [week10_planning/seminar_MCTS.ipynb:286-415]()

## Mathematical Foundation

The table below summarizes the key mathematical components of the fundamental RL algorithms:

| Algorithm | Key Equation | Update Rule |
|-----------|-------------|-------------|
| Value Iteration | V(s) = max_a ∑_s' P(s'\|s,a) * (R(s,a,s') + γ * V(s')) | Iteratively apply Bellman optimality equation |
| Q-Learning | Q(s,a) = (1-α) * Q(s,a) + α * (r + γ * max_a' Q(s',a')) | Sample-based temporal difference learning |
| Cross-Entropy Method | π(a\|s) = count(s,a) / ∑_a' count(s,a') | Update based on elite trajectories |
| MCTS (UCB1) | a* = argmax_a (Q(s,a) + C_p * sqrt(2 * log(N) / n_a)) | Tree search with Monte Carlo evaluation |

Sources: [week02_value_based/seminar_vi.ipynb:365-402](), [week03_model_free/homework.ipynb:279-294](), [week01_intro/crossentropy_method.ipynb:311-332](), [week10_planning/seminar_MCTS.ipynb:13-62]()

## Conclusion

These fundamental RL concepts form the building blocks for more advanced reinforcement learning algorithms. The repository implements these concepts in a way that makes them accessible for learning and experimentation, while serving as a foundation for more complex approaches involving function approximation, deep learning, and advanced exploration techniques.

---

