<!-- source: DeepWiki mcp.deepwiki.com · repo datamllab/rlcard · page 4 Reinforcement Learning Agents · fetched 2026-11-13 -->

# Reinforcement Learning Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [rlcard/agents/cfr_agent.py](rlcard/agents/cfr_agent.py)
- [rlcard/agents/dqn_agent.py](rlcard/agents/dqn_agent.py)
- [rlcard/agents/nfsp_agent.py](rlcard/agents/nfsp_agent.py)
- [rlcard/agents/random_agent.py](rlcard/agents/random_agent.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/agents/test_cfr.py](tests/agents/test_cfr.py)
- [tests/agents/test_nfsp.py](tests/agents/test_nfsp.py)

</details>



This document provides a comprehensive overview of the reinforcement learning agents implemented in the RLCard framework. These agents serve as the decision-making components that interact with card game environments and learn optimal policies through various reinforcement learning algorithms.

For information about game implementations, see [Game Implementations](#3). For details on environment systems, see [Environment System](#2).

## Overview of Agent Architecture

RLCard provides several reinforcement learning agents with a common interface for interacting with game environments. Each agent type implements different learning algorithms suited for various types of card games.

```mermaid
classDiagram
    class Agent {
        +step(state)
        +eval_step(state)
        +feed(ts)
    }
    
    class DQNAgent {
        -q_estimator
        -target_estimator
        -memory
        +update_target_network()
        +train()
    }
    
    class NFSPAgent {
        -rl_agent
        -policy_network
        -reservoir_buffer
        +train_sl()
        +sample_episode_policy()
    }
    
    class CFRAgent {
        -policy
        -regrets
        -average_policy
        +train()
        +update_policy()
        +traverse_tree()
    }
    
    class RandomAgent {
        +step(state)
        +eval_step(state)
    }
    
    Agent <|-- DQNAgent
    Agent <|-- NFSPAgent
    Agent <|-- CFRAgent
    Agent <|-- RandomAgent
```

Sources: [rlcard/agents/dqn_agent.py:41-283](). [rlcard/agents/nfsp_agent.py:36-375](). [rlcard/agents/cfr_agent.py:9-221](). [rlcard/agents/random_agent.py:4-47]().

## Common Agent Interface

All agents in RLCard implement a common interface to ensure they can be easily interchanged in different environments:

```mermaid
flowchart LR
    subgraph "Agent Interface"
        step["step(state)"] --> action["Return action"]
        eval_step["eval_step(state)"] --> action_info["Return action & info"]
        feed["feed(transition)"] --> store["Store experience & train"]
    end
    
    subgraph "Agent-Environment Interaction"
        env["Environment"] --> |"state"| agent["Agent"]
        agent --> |"action"| env
        env --> |"transition (state, action, reward, next_state, done)"| agent
    end
```

Sources: [rlcard/agents/dqn_agent.py:142-195](). [rlcard/agents/nfsp_agent.py:167-213](). [rlcard/agents/cfr_agent.py:146-162](). [rlcard/agents/random_agent.py:17-47]().

### Key Interface Methods

1. **step(state)**: Takes the current game state and returns an action to be executed in the environment. Used during training.
   
2. **eval_step(state)**: Similar to `step()` but used during evaluation. Returns both an action and additional information (like action probabilities).
   
3. **feed(ts)**: Processes a transition (state, action, reward, next state, done) to learn and improve the policy.

## DQN Agent

The Deep Q-Network (DQN) agent uses neural networks to approximate the Q-function, which estimates the expected future rewards for different actions in a given state.

### Architecture

```mermaid
flowchart TD
    subgraph "DQNAgent"
        direction TB
        state["Game State"] --> extract["Extract Features"]
        extract --> qnet["Q Network"]
        qnet --> qvals["Q-Values"]
        qvals --> mask["Mask illegal actions"]
        mask --> select["Action Selection"]
        select --> action["Action"]
        
        transition["Transition"] --> memory["Replay Memory"]
        memory --> sample["Sample Batch"]
        sample --> train["Calculate Target"]
        train --> loss["Update Q Network"]
        
        update["update_target_network()"] --> copy["Copy weights to Target"]
    end
```

Sources: [rlcard/agents/dqn_agent.py:41-195](). [rlcard/agents/dqn_agent.py:333-456]().

### Key Components

1. **Q-Network (`EstimatorNetwork`)**: Neural network that approximates Q-values for state-action pairs.
   
2. **Target Network**: A copy of the Q-Network used to stabilize training by providing consistent targets.
   
3. **Replay Memory**: Stores transitions (state, action, reward, next_state, done) for experience replay.
   
4. **Epsilon-greedy Policy**: Balances exploration and exploitation by selecting random actions with probability epsilon.

### Training Process

1. **Experience Collection**: The agent interacts with the environment and stores transitions in replay memory.
   
2. **Batch Learning**: Periodically samples batches from replay memory to update the Q-network.
   
3. **Target Calculation**: Uses the target network to compute target Q-values for stable learning.
   
4. **Network Update**: Updates the Q-network to minimize the difference between predicted and target Q-values.
   
5. **Target Network Update**: Periodically copies the Q-network weights to the target network.

### Implementation Details

The DQN agent is implemented with PyTorch and supports customizable hyperparameters:

```
DQNAgent(
    replay_memory_size=20000,
    replay_memory_init_size=100,
    update_target_estimator_every=1000,
    discount_factor=0.99,
    epsilon_start=1.0,
    epsilon_end=0.1,
    epsilon_decay_steps=20000,
    batch_size=32,
    num_actions=2,
    state_shape=None,
    train_every=1,
    mlp_layers=None,
    learning_rate=0.00005
)
```

Sources: [rlcard/agents/dqn_agent.py:46-89]().

## NFSP Agent

The Neural Fictitious Self-Play (NFSP) agent is designed for approximating Nash equilibria in two-player zero-sum games. It combines reinforcement learning with supervised learning.

### Architecture

```mermaid
flowchart TD
    subgraph "NFSPAgent"
        direction TB
        state["Game State"] --> mode["Mode Selection"]
        mode -->|"Best Response"| rl["RL Agent (DQN)"]
        mode -->|"Average Policy"| sl["Policy Network"]
        
        rl --> action1["Action"]
        sl --> probs["Action Probabilities"]
        probs --> sample["Sample Action"]
        sample --> action2["Action"]
        
        exp["Experience"] --> rlmem["RL Memory"]
        exp --> slmem["Reservoir Buffer"]
        
        rlmem --> rltrain["Train RL Agent"]
        slmem --> sltrain["Train Policy Network"]
    end
```

Sources: [rlcard/agents/nfsp_agent.py:36-301](). [rlcard/agents/nfsp_agent.py:377-452]().

### Key Components

1. **RL Agent**: A DQN agent that learns a best-response policy against the opponent's average policy.
   
2. **Policy Network**: A neural network that approximates the average policy through supervised learning.
   
3. **Reservoir Buffer**: Stores state-action pairs for training the average policy using reservoir sampling.
   
4. **Anticipatory Parameter**: Controls how often the agent plays according to its best response vs. average policy.

### Training Process

1. **Mode Selection**: Before each episode, the agent decides whether to use its best response policy or average policy based on the anticipatory parameter.
   
2. **Experience Collection**: 
   - When using best response: the agent collects experiences for both RL and supervised learning.
   - When using average policy: the agent follows its current average policy.
   
3. **Policy Updates**:
   - The RL component is updated using DQN.
   - The average policy is updated through supervised learning on the reservoir buffer.

### Implementation Details

```
NFSPAgent(
    num_actions=4,
    state_shape=None,
    hidden_layers_sizes=None,
    reservoir_buffer_capacity=20000,
    anticipatory_param=0.1,
    batch_size=256,
    train_every=1,
    rl_learning_rate=0.1,
    sl_learning_rate=0.005,
    min_buffer_size_to_learn=100,
    q_replay_memory_size=20000,
    q_replay_memory_init_size=100,
    q_update_target_estimator_every=1000,
    q_discount_factor=0.99,
    q_epsilon_start=0.06,
    q_epsilon_end=0,
    q_epsilon_decay_steps=int(1e6),
    q_batch_size=32,
    q_train_every=1,
    q_mlp_layers=None,
    evaluate_with='average_policy'
)
```

Sources: [rlcard/agents/nfsp_agent.py:44-68]().

## CFR Agent

The Counterfactual Regret Minimization (CFR) agent is a self-play algorithm for computing approximate Nash equilibria in imperfect information games, especially effective for poker variants.

### Architecture

```mermaid
flowchart TD
    subgraph "CFRAgent"
        direction TB
        init["Initialize"] --> regrets["Regrets Dictionary"]
        init --> policy["Policy Dictionary"]
        init --> avgpolicy["Average Policy Dictionary"]
        
        train["train()"] --> traverse["traverse_tree()"]
        traverse --> update["update_policy()"]
        
        traverse --> cfreq["Calculate Counterfactual Regret"]
        cfreq --> updateregret["Update Regrets"]
        updateregret --> regrets
        
        update --> matching["Regret Matching"]
        matching --> policy
        
        eval["eval_step()"] --> getprobs["Get Action Probabilities"]
        getprobs --> act["Select Action"]
    end
```

Sources: [rlcard/agents/cfr_agent.py:9-221]().

### Key Components

1. **Regrets Dictionary**: Maps game states to action regrets (how much the agent regrets not taking alternative actions).
   
2. **Policy Dictionary**: Maps game states to action probabilities.
   
3. **Average Policy Dictionary**: Maps game states to averaged action probabilities across iterations.

### Training Process

1. **Tree Traversal**: For each player, the agent traverses the game tree using chance sampling.
   
2. **Regret Calculation**: Computes counterfactual regrets for each decision point.
   
3. **Policy Update**: Updates the current policy using regret matching.
   
4. **Average Policy**: Maintains a running average of policies for convergence to Nash equilibrium.

### Implementation Details

The CFR agent uses dictionaries to store regrets and policies, with game states represented as strings for efficient lookup:

```python
self.policy = collections.defaultdict(list)  # Current policy
self.average_policy = collections.defaultdict(np.array)  # Average policy
self.regrets = collections.defaultdict(np.array)  # Accumulated regrets
```

Sources: [rlcard/agents/cfr_agent.py:23-28]().

## Random Agent

The Random Agent provides a simple baseline by selecting actions uniformly at random from the available legal actions.

### Implementation

```mermaid
flowchart LR
    subgraph "RandomAgent"
        state["Game State"] --> legal["Extract Legal Actions"]
        legal --> random["Random Selection"]
        random --> action["Action"]
    end
```

Sources: [rlcard/agents/random_agent.py:4-47]().

### Key Features

1. **Simplicity**: The random agent requires minimal setup and serves as a baseline for evaluating other agents.
   
2. **Legal Actions**: Only selects from legal actions in the current state.
   
3. **Uniform Distribution**: All legal actions have equal probability of being selected.

```python
def step(state):
    return np.random.choice(list(state['legal_actions'].keys()))
```

Sources: [rlcard/agents/random_agent.py:17-27]().

## Agent Comparison

The following table summarizes the key characteristics of the different agent types:

| Agent Type | Algorithm | Learning Type | Suitable Games | Key Features |
|------------|-----------|---------------|----------------|--------------|
| DQN        | Deep Q-Network | Value-based RL | Games with limited action spaces | Function approximation, experience replay |
| NFSP       | Neural Fictitious Self-Play | Combined RL and SL | Two-player zero-sum games | Approximates Nash equilibrium |
| CFR        | Counterfactual Regret Minimization | Self-play | Imperfect information games | No function approximation, provable convergence |
| Random     | Random Selection | N/A | Any game (baseline) | Simple, uniform action selection |

## Agent-Environment Interaction Flow

This diagram illustrates how agents interact with game environments in the RLCard framework:

```mermaid
sequenceDiagram
    participant Client as Training Loop
    participant Env as RLCard Environment
    participant Agent as RL Agent
    
    Client->>Agent: Create agent(s)
    Client->>Env: env.set_agents([agents])
    Client->>Env: env.reset()
    
    loop Training Episodes
        Env->>Agent: agent.step(state)
        Agent-->>Env: action
        Env->>Env: env.step(action)
        Env->>Agent: agent.feed(transition)
        Agent->>Agent: Update policy
    end
    
    loop Evaluation Episodes
        Env->>Agent: agent.eval_step(state)
        Agent-->>Env: action, info
        Env->>Env: env.step(action)
    end
```

Sources: [rlcard/agents/dqn_agent.py:127-141](). [rlcard/agents/nfsp_agent.py:155-166](). [rlcard/agents/cfr_agent.py:32-45]().

## Conclusion

RLCard provides a collection of reinforcement learning agents that can be used to train and evaluate policies for various card games. The common interface allows for easy experimentation and comparison between different algorithms. Each agent type has strengths and weaknesses that make it suitable for different types of card games and research questions.

For more details on specific agent implementations, see the dedicated pages: [DQN Agent](#4.1), [NFSP Agent](#4.2), [CFR Agent](#4.3), [Rule-based Agents](#4.4), and [Random Agent](#4.5).

---

