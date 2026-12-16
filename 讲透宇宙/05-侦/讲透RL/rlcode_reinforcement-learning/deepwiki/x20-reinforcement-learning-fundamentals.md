<!-- source: DeepWiki mcp.deepwiki.com · repo rlcode/reinforcement-learning · extra page Reinforcement Learning Fundamentals · fetched 2026-12-07 -->

# Reinforcement Learning Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [1-grid-world/1-policy-iteration/environment.py](1-grid-world/1-policy-iteration/environment.py)
- [1-grid-world/1-policy-iteration/policy_iteration.py](1-grid-world/1-policy-iteration/policy_iteration.py)
- [1-grid-world/2-value-iteration/environment.py](1-grid-world/2-value-iteration/environment.py)
- [1-grid-world/2-value-iteration/value_iteration.py](1-grid-world/2-value-iteration/value_iteration.py)
- [1-grid-world/3-monte-carlo/environment.py](1-grid-world/3-monte-carlo/environment.py)
- [1-grid-world/3-monte-carlo/mc_agent.py](1-grid-world/3-monte-carlo/mc_agent.py)
- [1-grid-world/4-sarsa/.python-version](1-grid-world/4-sarsa/.python-version)
- [1-grid-world/4-sarsa/environment.py](1-grid-world/4-sarsa/environment.py)
- [1-grid-world/4-sarsa/sarsa_agent.py](1-grid-world/4-sarsa/sarsa_agent.py)
- [1-grid-world/5-q-learning/.python-version](1-grid-world/5-q-learning/.python-version)
- [1-grid-world/5-q-learning/environment.py](1-grid-world/5-q-learning/environment.py)
- [1-grid-world/5-q-learning/q_learning_agent.py](1-grid-world/5-q-learning/q_learning_agent.py)
- [1-grid-world/README.md](1-grid-world/README.md)
- [2-cartpole/4-actor-critic/save_graph/cartpole_a2c.png](2-cartpole/4-actor-critic/save_graph/cartpole_a2c.png)
- [2-cartpole/4-actor-critic/save_model/cartpole_actor.h5](2-cartpole/4-actor-critic/save_model/cartpole_actor.h5)
- [2-cartpole/4-actor-critic/save_model/cartpole_critic.h5](2-cartpole/4-actor-critic/save_model/cartpole_critic.h5)
- [README.md](README.md)
- [images/Reinforcement-Learning.png](images/Reinforcement-Learning.png)
- [requirements.txt](requirements.txt)

</details>



This page provides an overview of the essential concepts, terminology, and algorithms of reinforcement learning as implemented in this repository. It serves as a foundational reference for understanding the various reinforcement learning algorithms demonstrated across the different environments in the codebase.

For specific algorithm implementations in Grid World, see [Grid World Environment](#4).
For more advanced deep reinforcement learning approaches, see [CartPole Environment](#5) and [Atari Environments](#6).

## Basic Reinforcement Learning Concepts

Reinforcement learning is a machine learning paradigm where an agent learns to make decisions by interacting with an environment. The agent performs actions, receives rewards, and adjusts its behavior to maximize cumulative rewards over time.

The fundamental components include:

| Component | Description |
|-----------|-------------|
| **Agent** | The decision-maker learning from interaction |
| **Environment** | The system with which the agent interacts |
| **State (s)** | The current situation or configuration of the environment |
| **Action (a)** | The choices available to the agent in each state |
| **Reward (r)** | Feedback signal indicating action quality |
| **Policy (π)** | Strategy for selecting actions given states |
| **Value Function (V or Q)** | Estimation of future rewards |
| **Model** | Agent's representation of how the environment works |

### The Agent-Environment Interaction Cycle

```mermaid
flowchart LR
    Agent --> |"Action (a)"| Environment
    Environment --> |"State (s)"| Agent
    Environment --> |"Reward (r)"| Agent
```

Sources: [1-grid-world/4-sarsa/environment.py](1-grid-world/4-sarsa/environment.py), [1-grid-world/5-q-learning/environment.py](1-grid-world/5-q-learning/environment.py)

## Markov Decision Process Framework

Reinforcement learning problems are typically formalized as Markov Decision Processes (MDPs), which provide a mathematical framework for decision-making where:

- The future state depends only on the current state and action, not on the history (Markov property)
- The agent's goal is to maximize the expected cumulative discounted reward

### MDP Components in Code

```mermaid
classDiagram
    class MDP{
        +States
        +Actions
        +TransitionProbabilities
        +RewardFunction
        +DiscountFactor
    }
    
    class Environment{
        +get_all_states()
        +state_after_action(state, action)
        +get_reward(state, action)
        +step(action)
    }
    
    class Policy{
        +get_action(state)
    }
    
    class ValueFunction{
        +get_value(state)
        +update(state, value)
    }
    
    MDP --> Environment: implements
    Environment --> Policy: informs
    Environment --> ValueFunction: evaluates
```

Sources: [1-grid-world/1-policy-iteration/environment.py:208-245](1-grid-world/1-policy-iteration/environment.py:208-245), [1-grid-world/2-value-iteration/environment.py:224-261](1-grid-world/2-value-iteration/environment.py:224-261)

## Value-Based Methods

Value-based methods estimate the expected cumulative reward for being in a state (state-value function V(s)) or for taking an action in a given state (action-value function Q(s,a)).

### Dynamic Programming

Dynamic programming methods require complete knowledge of the environment's dynamics:

1. **Policy Iteration**: Alternates between policy evaluation and policy improvement
2. **Value Iteration**: Directly computes the optimal value function

#### Policy Iteration Implementation

```mermaid
flowchart TD
    Start --> Initialize["Initialize policy and value table"]
    Initialize --> Evaluate["Policy Evaluation: 
                             Compute value function for current policy"]
    Evaluate --> Improve["Policy Improvement:
                          Update policy to be greedy with respect to value function"]
    Improve --> Converged{"Policy 
                           stable?"}
    Converged -->|No| Evaluate
    Converged -->|Yes| End
```

Sources: [1-grid-world/1-policy-iteration/policy_iteration.py:18-76](1-grid-world/1-policy-iteration/policy_iteration.py:18-76)

#### Value Iteration Implementation

```mermaid
flowchart TD
    Start --> Initialize["Initialize value table"]
    Initialize --> UpdateValue["Update value function using Bellman optimality equation"]
    UpdateValue --> Converged{"Values
                               converged?"}
    Converged -->|No| UpdateValue
    Converged -->|Yes| ExtractPolicy["Extract optimal policy"]
    ExtractPolicy --> End
```

Sources: [1-grid-world/2-value-iteration/value_iteration.py:12-27](1-grid-world/2-value-iteration/value_iteration.py:12-27), [1-grid-world/2-value-iteration/value_iteration.py:31-54](1-grid-world/2-value-iteration/value_iteration.py:31-54)

### Monte Carlo Methods

Monte Carlo methods learn from complete episodes of experience without requiring prior knowledge of environment dynamics:

- Estimate values by averaging returns from completed episodes
- Only applicable to episodic tasks (ones that eventually terminate)

```mermaid
flowchart TD
    Start --> Initialize["Initialize Q-table and policy"]
    Initialize --> GenerateEpisode["Generate an episode using policy"]
    GenerateEpisode --> ProcessEpisode["For each state in episode, 
                                        update Q-value based on returns"]
    ProcessEpisode --> ImprovePolicy["Improve policy based on updated Q-values"]
    ImprovePolicy --> Converged{"Converged?"}
    Converged -->|No| GenerateEpisode
    Converged -->|Yes| End
```

Sources: [1-grid-world/3-monte-carlo/mc_agent.py:19-35](1-grid-world/3-monte-carlo/mc_agent.py:19-35)

### Temporal-Difference Learning

Temporal-Difference (TD) methods learn from incomplete episodes by bootstrapping:

#### SARSA (On-Policy TD Control)

SARSA is an on-policy method that learns from transitions (s, a, r, s', a').

```mermaid
flowchart LR
    State["Current State (s)"] --> Action["Current Action (a)"]
    Action --> Reward["Reward (r)"]
    Reward --> NextState["Next State (s')"]
    NextState --> NextAction["Next Action (a')"]
    
    Reward -- "Q(s,a) ← Q(s,a) + α[r + γQ(s',a') - Q(s,a)]" --> Update["Update Q-value"]
```

Sources: [1-grid-world/4-sarsa/sarsa_agent.py:17-22](1-grid-world/4-sarsa/sarsa_agent.py:17-22)

#### Q-Learning (Off-Policy TD Control)

Q-Learning is an off-policy method that learns from transitions (s, a, r, s').

```mermaid
flowchart LR
    State["Current State (s)"] --> Action["Current Action (a)"]
    Action --> Reward["Reward (r)"]
    Reward --> NextState["Next State (s')"]
    
    Reward -- "Q(s,a) ← Q(s,a) + α[r + γ·max_a' Q(s',a') - Q(s,a)]" --> Update["Update Q-value"]
```

Sources: [1-grid-world/5-q-learning/q_learning_agent.py:16-20](1-grid-world/5-q-learning/q_learning_agent.py:16-20)

## Algorithm Taxonomy

Reinforcement learning algorithms can be categorized along multiple dimensions:

```mermaid
graph TD
    RL["Reinforcement Learning"] --> ModelBased["Model-Based Methods"]
    RL --> ModelFree["Model-Free Methods"]
    
    ModelBased --> PI["Policy Iteration"]
    ModelBased --> VI["Value Iteration"]
    
    ModelFree --> MC["Monte Carlo Methods"]
    ModelFree --> TD["Temporal Difference Methods"]
    
    TD --> SARSA["SARSA (On-Policy)"]
    TD --> QLearning["Q-Learning (Off-Policy)"]
    TD --> DeepQL["Deep Q-Learning"]
    
    ModelFree --> PG["Policy Gradient Methods"]
    PG --> REINFORCE["REINFORCE"]
    PG --> ActorCritic["Actor-Critic Methods"]
    ActorCritic --> A2C["Advantage Actor-Critic"]
    ActorCritic --> A3C["Asynchronous Advantage Actor-Critic"]
```

Sources: [README.md:28-46](README.md:28-46)

## Exploration vs. Exploitation

A central challenge in reinforcement learning is balancing exploration (trying new actions to discover better strategies) with exploitation (using known information to maximize reward).

### Epsilon-Greedy Strategy

The epsilon-greedy approach is commonly used to balance exploration and exploitation:

- With probability ε (epsilon), choose a random action (exploration)
- With probability 1-ε, choose the best known action (exploitation)

```mermaid
flowchart TD
    Start --> RandomValue["Generate random value between 0 and 1"]
    RandomValue --> Compare{"Value < ε?"}
    Compare -->|Yes| Explore["Select random action (Exploration)"]
    Compare -->|No| Exploit["Select best action based on Q-values (Exploitation)"]
    Explore --> ReturnAction["Return Selected Action"]
    Exploit --> ReturnAction
```

Sources: [1-grid-world/4-sarsa/sarsa_agent.py:26-34](1-grid-world/4-sarsa/sarsa_agent.py:26-34), [1-grid-world/5-q-learning/q_learning_agent.py:24-32](1-grid-world/5-q-learning/q_learning_agent.py:24-32)

## Function Approximation and Deep RL

For complex environments with large state spaces, tabular methods become impractical. Function approximation, especially with neural networks, allows reinforcement learning to scale:

- **Deep Q-Networks (DQN)**: Neural networks approximate the Q-function
- **Policy Gradient Methods**: Neural networks directly output action probabilities
- **Actor-Critic Methods**: Combine policy gradients and value function approximation

```mermaid
flowchart TD
    subgraph "Value-Based Methods"
        Input1["State"] --> QNetwork["Q-Network"]
        QNetwork --> QValues["Q-Values for each action"]
        QValues --> ActionSelection["Action Selection (e.g., ε-greedy)"]
    end
    
    subgraph "Policy-Based Methods"
        Input2["State"] --> PolicyNetwork["Policy Network"]
        PolicyNetwork --> ActionProbabilities["Action Probabilities"]
        ActionProbabilities --> SampleAction["Sample Action"]
    end
    
    subgraph "Actor-Critic Methods"
        Input3["State"] --> Actor["Actor Network"]
        Input3 --> Critic["Critic Network"]
        Actor --> PolicyOutput["Policy (Action Probabilities)"]
        Critic --> ValueEstimate["Value Estimate"]
        PolicyOutput --> ActorCriticAction["Action Selection"]
        ValueEstimate --> AdvantageEstimation["Advantage Estimation"]
        AdvantageEstimation --> UpdateActor["Update Actor"]
    end
```

Sources: [README.md:40-46](README.md:40-46)

## Code Connections: Algorithms to Implementation

The following diagram shows how theoretical RL components map to code entities in the repository:

```mermaid
flowchart TD
    subgraph "Theoretical Components"
        Agent["Agent"] --> Policy["Policy π(a|s)"]
        Agent --> ValueFunction["Value Function V(s) or Q(s,a)"]
        Environment["Environment"] --> TransitionFunction["Transition Function P(s'|s,a)"]
        Environment --> RewardFunction["Reward Function R(s,a,s')"]
    end
    
    subgraph "Code Implementation"
        SARSAAgent["SARSAgent class"] --> GetAction["get_action method"]
        SARSAAgent --> Learn["learn method"]
        SARSAAgent --> QTable["q_table (defaultdict)"]
        
        QLearningAgent["QLearningAgent class"] --> GetActionQL["get_action method"]
        QLearningAgent --> LearnQL["learn method"]
        QLearningAgent --> QTableQL["q_table (defaultdict)"]
        
        EnvClass["Env class"] --> Step["step method"]
        EnvClass --> GetReward["get_reward method"]
        EnvClass --> Reset["reset method"]
    end
    
    Agent -.-> SARSAAgent
    Agent -.-> QLearningAgent
    Policy -.-> GetAction
    Policy -.-> GetActionQL
    ValueFunction -.-> QTable
    ValueFunction -.-> QTableQL
    Environment -.-> EnvClass
    TransitionFunction -.-> Step
    RewardFunction -.-> GetReward
```

Sources: [1-grid-world/4-sarsa/sarsa_agent.py](1-grid-world/4-sarsa/sarsa_agent.py), [1-grid-world/5-q-learning/q_learning_agent.py](1-grid-world/5-q-learning/q_learning_agent.py), [1-grid-world/4-sarsa/environment.py](1-grid-world/4-sarsa/environment.py)

## Core RL Algorithm Implementation Details

This section details the specific implementation of key algorithms in this repository.

### SARSA Implementation

```mermaid
flowchart TD
    subgraph "SARSA Implementation"
        InitSARSA["Initialize Q-table (defaultdict)"] --> EpsilonGreedySARSA["Epsilon-greedy action selection"]
        EpsilonGreedySARSA --> SARSAUpdate["SARSA update rule:
                                          Q(s,a) ← Q(s,a) + α[r + γQ(s',a') - Q(s,a)]"]
    end
    
    subgraph "SARSAgent Class"
        SARSAConstructor["__init__: Initialize parameters"] --> SARSALearnMethod["learn: Update Q-values with tuple <s,a,r,s',a'>"]
        SARSAConstructor --> SARSAGetActionMethod["get_action: Select action using epsilon-greedy"]
        SARSAConstructor --> ArgMaxMethod["arg_max: Select action with highest value"]
    end
```

Sources: [1-grid-world/4-sarsa/sarsa_agent.py:8-47](1-grid-world/4-sarsa/sarsa_agent.py:8-47)

### Q-Learning Implementation

```mermaid
flowchart TD
    subgraph "Q-Learning Implementation"
        InitQL["Initialize Q-table (defaultdict)"] --> EpsilonGreedyQL["Epsilon-greedy action selection"]
        EpsilonGreedyQL --> QLUpdate["Q-Learning update rule:
                                    Q(s,a) ← Q(s,a) + α[r + γ·max_a' Q(s',a') - Q(s,a)]"]
    end
    
    subgraph "QLearningAgent Class"
        QLConstructor["__init__: Initialize parameters"] --> QLLearnMethod["learn: Update Q-values with tuple <s,a,r,s'>"]
        QLConstructor --> QLGetActionMethod["get_action: Select action using epsilon-greedy"]
        QLConstructor --> ArgMaxMethodQL["arg_max: Select action with highest value"]
    end
```

Sources: [1-grid-world/5-q-learning/q_learning_agent.py:6-45](1-grid-world/5-q-learning/q_learning_agent.py:6-45)

### Monte Carlo Implementation

```mermaid
flowchart TD
    subgraph "Monte Carlo Implementation"
        InitMC["Initialize value table"] --> GenerateEpisode["Generate complete episode"]
        GenerateEpisode --> SaveSamples["Save samples (state, reward, done)"]
        SaveSamples --> ProcessEpisode["Process episode backward to calculate returns"]
        ProcessEpisode --> UpdateValues["Update value function for visited states"]
    end
    
    subgraph "MCAgent Class"
        MCConstructor["__init__: Initialize parameters"] --> SaveSampleMethod["save_sample: Store episode data"]
        MCConstructor --> UpdateMethod["update: Calculate returns and update values"]
        MCConstructor --> GetActionMethod["get_action: Epsilon-greedy policy"]
    end
```

Sources: [1-grid-world/3-monte-carlo/mc_agent.py:8-84](1-grid-world/3-monte-carlo/mc_agent.py:8-84)

## State Representation and Environment Design

The repository provides different environment implementations for testing and demonstrating reinforcement learning algorithms.

### Grid World Environment

The Grid World environment is a 2D grid where:
- The agent (rectangle) needs to reach a goal (circle)
- The agent must avoid obstacles (triangles)
- The agent receives positive reward for reaching the goal
- The agent receives negative reward for hitting obstacles

```mermaid
classDiagram
    class Env{
        +action_space
        +n_actions
        +shapes
        +canvas
        +reset()
        +step(action)
        +render()
    }
    
    class State{
        +coordinates [x, y]
    }
    
    class Action{
        +0: up
        +1: down
        +2: left
        +3: right
    }
    
    class Reward{
        +100: reach goal
        +-100: hit obstacle
        +0: otherwise
    }
    
    Env --> State: contains
    Env --> Action: accepts
    Env --> Reward: provides
```

Sources: [1-grid-world/4-sarsa/environment.py:13-142](1-grid-world/4-sarsa/environment.py:13-142), [1-grid-world/5-q-learning/environment.py:13-148](1-grid-world/5-q-learning/environment.py:13-148)

## Conclusion

This page has provided an overview of the fundamental concepts and algorithms in reinforcement learning as implemented in this repository. The codebase follows a progressive approach, starting with basic tabular methods in simple environments and advancing to deep reinforcement learning approaches in more complex settings.

Understanding these fundamentals is essential for following the more advanced implementations in the CartPole, Atari, and Gym environments covered in other sections of this wiki.

Sources: [README.md:28-56](README.md:28-56), [1-grid-world/README.md:1-40](1-grid-world/README.md:1-40)

---

