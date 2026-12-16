<!-- source: DeepWiki mcp.deepwiki.com · repo datawhalechina/easy-rl · page 2 Reinforcement Learning Fundamentals · fetched 2026-11-13 -->

# Reinforcement Learning Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/chapter1/RL_example.py](docs/chapter1/RL_example.py)
- [docs/chapter1/chapter1.md](docs/chapter1/chapter1.md)
- [docs/chapter2/chapter2.md](docs/chapter2/chapter2.md)
- [docs/chapter2/chapter2_questions&keywords.md](docs/chapter2/chapter2_questions&keywords.md)
- [docs/chapter3/chapter3.md](docs/chapter3/chapter3.md)
- [docs/chapter4/chapter4.md](docs/chapter4/chapter4.md)
- [docs/chapter5/chapter5.md](docs/chapter5/chapter5.md)
- [docs/chapter6/chapter6.md](docs/chapter6/chapter6.md)
- [docs/chapter7/chapter7.md](docs/chapter7/chapter7.md)

</details>



This wiki page covers the core fundamentals of reinforcement learning (RL), including the basic concepts, mathematical frameworks, and key principles that underpin more advanced algorithms. For specific algorithm implementations, see [Reinforcement Learning Algorithms](#3) or the individual algorithm pages for [Tabular Methods](#3.1), [Deep Q-Networks](#3.2), [Policy Gradient Methods](#3.3), and [Actor-Critic Methods](#3.4).

## What is Reinforcement Learning?

Reinforcement learning is a type of machine learning where an agent learns to make decisions by interacting with an environment. The agent takes actions in an environment, receives rewards or penalties based on those actions, and adjusts its behavior to maximize cumulative rewards over time.

```mermaid
graph LR
    A["Agent"] --> |"Action (a)"| B["Environment"]
    B --> |"State (s)"| A
    B --> |"Reward (r)"| A
```

**Key distinctions from other machine learning paradigms:**

- Unlike supervised learning, RL doesn't require labeled training data
- RL deals with sequential decision-making rather than one-time predictions
- Feedback is often delayed (not immediate after each action)
- The agent must balance exploration (trying new actions) with exploitation (taking known good actions)

Sources: [docs/chapter1/chapter1.md:3-42](docs/chapter1/chapter1.md)

## Core Components of the RL Framework

```mermaid
graph TD
    subgraph "RL Framework"
        Agent["Agent (π)"] 
        Environment["Environment"]
        Reward["Reward Function (R)"]
        
        Agent -->|"Action (at)"| Environment
        Environment -->|"State (st+1)"| Agent
        Environment -->|"Reward (rt+1)"| Agent
        Reward -.->|"Defines"| Environment
    end
```

### Agent

The agent is the decision-maker or learner. It:
- Observes the current state of the environment
- Chooses and executes actions based on its policy
- Receives rewards and new state information
- Updates its policy or value estimates to improve future performance

### Environment

The environment:
- Receives actions from the agent
- Transitions to new states based on the current state and action
- Provides rewards and observations to the agent

### State and Observation

- **State (s)**: Complete description of the world with no hidden information
- **Observation (o)**: Partial description of the state, may omit information
- **History**: The sequence of observations, actions, and rewards up to time t: `H_t = {o₁, a₁, r₁, ..., o_t, a_t, r_t}`

### Rewards and Return

- **Reward (r)**: Scalar feedback signal indicating the immediate value of the agent's action
- **Return (G)**: Total accumulated reward, often discounted: `G_t = r_{t+1} + γr_{t+2} + γ²r_{t+3} + ...`
- **Discount factor (γ)**: Value between 0 and 1 that reduces the importance of future rewards

### Policy

- The agent's behavior strategy
- Maps states to actions (or probability distributions over actions)
- Can be deterministic: `a = π(s)`
- Or stochastic: `π(a|s) = P(a_t = a | s_t = s)`

Sources: [docs/chapter1/chapter1.md:139-172](docs/chapter1/chapter1.md), [docs/chapter1/chapter1.md:221-248](docs/chapter1/chapter1.md)

## Value Functions

Value functions estimate how good it is for an agent to be in a particular state or to take a specific action in a given state.

```mermaid
graph TD
    subgraph "Value Functions"
        StateValue["State-Value Function V(s)"]
        ActionValue["Action-Value Function Q(s,a)"]
        
        StateValue -->|"Estimates expected\nreturn from state s"| Return
        ActionValue -->|"Estimates expected\nreturn from taking\naction a in state s"| Return
        
        Return["Expected Return G_t"]
    end
```

### State-Value Function

The state-value function `V_π(s)` represents the expected return when starting in state `s` and following policy `π`:

```
V_π(s) = E_π[G_t | s_t = s]
```

### Action-Value Function (Q-Function)

The action-value function `Q_π(s,a)` represents the expected return when taking action `a` in state `s` and then following policy `π`:

```
Q_π(s,a) = E_π[G_t | s_t = s, a_t = a]
```

### Relationship Between Value Functions

The relationship between state-value and action-value functions:

```
V_π(s) = Σ_a π(a|s)Q_π(s,a)
```

Value functions enable the agent to evaluate which states are more valuable to reach and which actions are better to take in different situations.

Sources: [docs/chapter1/chapter1.md:249-260](docs/chapter1/chapter1.md), [docs/chapter2/chapter2.md:69-84](docs/chapter2/chapter2.md)

## The Markov Property and Decision Processes

The Markov property states that the future depends only on the present, not on the past. Mathematically:

```
P(s_{t+1} | s_t, a_t, s_{t-1}, a_{t-1}...) = P(s_{t+1} | s_t, a_t)
```

This property is fundamental to reinforcement learning as it allows us to make decisions based solely on the current state.

```mermaid
flowchart LR
    MP["Markov Process (MP)"]-->MRP["Markov Reward Process (MRP)"]
    MRP-->MDP["Markov Decision Process (MDP)"]
    
    MP-->|"Adds transition\nprobabilities"| States
    MRP-->|"Adds reward\nfunction"| MP
    MDP-->|"Adds actions &\ndecision making"| MRP
    
    States["States (S)"]
```

### Markov Process (MP)

A Markov Process (or Markov Chain) consists of:
- A set of states S
- A transition probability matrix P

### Markov Reward Process (MRP)

A Markov Reward Process adds a reward function to the Markov Process:
- States S
- Transition probability matrix P
- Reward function R(s)
- Discount factor γ

### Markov Decision Process (MDP)

A Markov Decision Process adds actions and decision making to the MRP:
- States S
- Actions A
- Transition probability matrix P(s'|s,a)
- Reward function R(s,a)
- Discount factor γ

MDPs provide the mathematical framework for most reinforcement learning problems.

Sources: [docs/chapter2/chapter2.md:11-45](docs/chapter2/chapter2.md), [docs/chapter2/chapter2.md:62-107](docs/chapter2/chapter2.md), [docs/chapter2/chapter2.md:293-321](docs/chapter2/chapter2.md)

## Bellman Equations

Bellman equations are fundamental recursive relationships that define value functions in terms of expected immediate rewards and the value of future states.

### Bellman Expectation Equation for State-Value Function

```
V_π(s) = E_π[r_{t+1} + γV_π(s_{t+1}) | s_t = s]
```

Or in expanded form:

```
V_π(s) = Σ_a π(a|s)[R(s,a) + γΣ_{s'} P(s'|s,a)V_π(s')]
```

### Bellman Expectation Equation for Action-Value Function

```
Q_π(s,a) = E_π[r_{t+1} + γQ_π(s_{t+1},a_{t+1}) | s_t = s, a_t = a]
```

Or in expanded form:

```
Q_π(s,a) = R(s,a) + γΣ_{s'} P(s'|s,a)Σ_{a'} π(a'|s')Q_π(s',a')
```

### Bellman Optimality Equations

The Bellman optimality equations describe the value functions of the optimal policy:

```
V*(s) = max_a[R(s,a) + γΣ_{s'} P(s'|s,a)V*(s')]
```

```
Q*(s,a) = R(s,a) + γΣ_{s'} P(s'|s,a)max_{a'} Q*(s',a')
```

Bellman equations are crucial for deriving reinforcement learning algorithms like value iteration, policy iteration, Q-learning, and others.

Sources: [docs/chapter2/chapter2.md:110-196](docs/chapter2/chapter2.md), [docs/chapter2/chapter2.md:360-399](docs/chapter2/chapter2.md)

## Types of Reinforcement Learning Agents

Reinforcement learning agents can be categorized based on what they learn and how they make decisions:

```mermaid
graph TD
    RL_Agents["RL Agent Types"]
    
    RL_Agents --> ValueBased["Value-Based Agents"]
    RL_Agents --> PolicyBased["Policy-Based Agents"]
    RL_Agents --> ActorCritic["Actor-Critic Agents"]
    
    RL_Agents --> ModelBased["Model-Based Agents"]
    RL_Agents --> ModelFree["Model-Free Agents"]
    
    ValueBased -->|"Learn action-value\nfunction Q(s,a)"| QTable["Q-Table/Q-Network"]
    PolicyBased -->|"Learn policy\nπ(a|s) directly"| PolicyNetwork["Policy Network"]
    ActorCritic -->|"Learn both policy\nand value function"| AC["Actor (Policy) +\nCritic (Value)"]
    
    ModelBased -->|"Learn environment\ndynamics"| Model["Transition Model\nP(s'|s,a)"]
    ModelFree -->|"Learn from\nexperience only"| NoModel["No Explicit Model"]
```

### Value-Based vs Policy-Based vs Actor-Critic

- **Value-Based Agents**: Learn a value function and derive a policy from it
  - Example: Q-learning, DQN
  - Implicit policy: `π(s) = argmax_a Q(s,a)`

- **Policy-Based Agents**: Learn the policy directly without a value function
  - Example: REINFORCE, Policy Gradient methods
  - Learn parameters θ to maximize expected return under policy πθ

- **Actor-Critic Agents**: Combine both approaches
  - Actor: Policy network that selects actions
  - Critic: Value function that evaluates actions
  - Example: A2C, PPO, DDPG

### Model-Based vs Model-Free

- **Model-Based Agents**: Learn or use a model of the environment
  - Advantages: Data-efficient, can plan ahead
  - Disadvantages: Model errors can propagate, complex to implement

- **Model-Free Agents**: Learn directly from experience without modeling the environment
  - Advantages: Simpler, more general, no model bias
  - Disadvantages: Less sample-efficient, cannot plan

Sources: [docs/chapter1/chapter1.md:311-362](docs/chapter1/chapter1.md)

## Reinforcement Learning Approaches

There are several fundamental approaches to solving reinforcement learning problems:

### Policy Evaluation (Prediction)

Calculates the value function for a given policy π.

```
V_π(s) ← Σ_a π(a|s)[R(s,a) + γΣ_{s'} P(s'|s,a)V_π(s')]
```

### Policy Improvement

Improves the policy based on the value function.

```
π'(s) = argmax_a[R(s,a) + γΣ_{s'} P(s'|s,a)V_π(s')]
```

### Policy Iteration

1. Policy evaluation: Compute V_π for current policy π
2. Policy improvement: Generate improved policy π'
3. Repeat until convergence

### Value Iteration

Directly computes the optimal value function without explicitly maintaining a policy.

```
V(s) ← max_a[R(s,a) + γΣ_{s'} P(s'|s,a)V(s')]
```

Sources: [docs/chapter2/chapter2.md:522-549](docs/chapter2/chapter2.md), [docs/chapter2/chapter2.md:558-618](docs/chapter2/chapter2.md)

## Learning Methods

### Dynamic Programming

Dynamic programming (DP) methods solve RL problems by breaking them down into subproblems and using the Bellman equations for systematic computation of value functions.

Requirements:
- Complete knowledge of the environment (model-based)
- Finite state and action spaces
- Computation cost increases with state space size

### Monte Carlo Methods

Monte Carlo (MC) methods learn from complete episodes of experience:
- No prior knowledge of environment dynamics required (model-free)
- Only works for episodic tasks with terminating sequences
- Updates are made after complete episodes
- Simple conceptually: average returns for state-action pairs

### Temporal Difference Learning

Temporal Difference (TD) methods combine ideas from DP and MC:
- Model-free: learns from experience
- Bootstraps: updates estimates based on other estimates
- Works for continuing (non-terminating) tasks
- Updates are made at each step (online learning)
- More sample-efficient than Monte Carlo methods

```mermaid
graph LR
    DP["Dynamic Programming"] -->|"Needs model,\nBootstraps"| Bootstrap["Bootstrapping"]
    MC["Monte Carlo"] -->|"Model-free,\nSampling"| Sampling["Sampling"]
    TD["Temporal Difference"] -->|"Model-free,\nBootstraps"| Both["Sampling &\nBootstrapping"]
    
    Bootstrap --- Both
    Sampling --- Both
```

### TD(λ) and n-step Methods

TD methods can be generalized:
- TD(0): Updates based on the next state only
- TD(1): Equivalent to Monte Carlo
- TD(λ): Weighted average of n-step returns
- n-step TD: Uses returns from n steps into the future

Sources: [docs/chapter3/chapter3.md:250-362](docs/chapter3/chapter3.md)

## Exploration vs Exploitation

One of the fundamental challenges in reinforcement learning is the exploration-exploitation dilemma.

- **Exploitation**: Using the current best-known strategy to maximize reward
- **Exploration**: Trying new actions to potentially discover better strategies

```mermaid
graph TD
    Dilemma["Exploration-Exploitation\nDilemma"]
    
    Dilemma --> Exploration["Exploration"]
    Dilemma --> Exploitation["Exploitation"]
    
    Exploration -->|"Tries new actions"| NewInfo["New Information"]
    Exploitation -->|"Uses known best actions"| Reward["Immediate Reward"]
    
    NewInfo -->|"May lead to"| BetterLong["Better Long-Term Strategy"]
    Reward -->|"Maximizes"| ShortTerm["Short-Term Return"]
    
    BetterLong -.->|"Eventually improves"| ShortTerm
```

### Common Exploration Strategies

1. **ε-greedy**: Choose the best-known action with probability 1-ε, and a random action with probability ε
2. **Boltzmann Exploration**: Select actions with probabilities based on their estimated values
3. **Optimistic Initialization**: Initialize value estimates optimistically to encourage exploration
4. **Upper Confidence Bound (UCB)**: Select actions based on their value and uncertainty
5. **Thompson Sampling**: Select actions based on randomly sampled estimates of their values

The balance between exploration and exploitation typically changes over time, with more exploration early and more exploitation later as the agent learns.

Sources: [docs/chapter1/chapter1.md:383-409](docs/chapter1/chapter1.md)

## Applications of Reinforcement Learning

Reinforcement learning has been successfully applied to a wide range of domains:

- **Games**: Chess, Go, Poker, video games (Atari, StarCraft)
- **Robotics**: Robot navigation, manipulation, locomotion
- **Control systems**: Industrial automation, resource management
- **Recommendation systems**: Content recommendation, ad placement
- **Finance**: Portfolio management, trading strategies
- **Healthcare**: Treatment recommendation, drug discovery
- **Energy management**: Power grid optimization, HVAC control
- **Autonomous vehicles**: Navigation, path planning

Notable successful applications include:

- DeepMind's AlphaGo beating world champion Lee Sedol in Go
- OpenAI's Dota 2 bot defeating professional players
- Robotics applications like Boston Dynamics' walking robots
- Autonomous helicopter flight control
- Data center cooling optimization

Sources: [docs/chapter1/chapter1.md:145-159](docs/chapter1/chapter1.md)

## Reinforcement Learning Implementation Environments

When implementing reinforcement learning algorithms, several standard environments and tools are commonly used for development and testing:

### OpenAI Gym

OpenAI Gym provides a standard API for reinforcement learning environments:

```python
import gym
env = gym.make("CartPole-v0")  # Create environment
observation = env.reset()      # Reset environment and get initial state
for _ in range(1000):
    env.render()               # Display the environment
    action = env.action_space.sample()  # Sample a random action
    observation, reward, done, info = env.step(action)  # Take action
    if done:
        observation = env.reset()  # Reset if episode is done
env.close()                    # Close the environment
```

Components of a Gym environment:
- `observation_space`: Defines the structure of observations
- `action_space`: Defines the structure of actions
- `reset()`: Resets the environment to an initial state
- `step(action)`: Takes an action and returns next observation, reward, done flag, and info

### Common RL Environment Types

1. **Classic Control Problems**:
   - CartPole-v0: Balance a pole on a moving cart
   - MountainCar-v0: Drive a car up a mountain
   - Acrobot-v1: Swing a two-link pendulum

2. **Atari Games**:
   - PongDeterministic-v4
   - BreakoutDeterministic-v4
   - SpaceInvadersDeterministic-v4

3. **Continuous Control**:
   - MuJoCo environments (Hopper, Walker, Ant)
   - PyBullet environments

4. **Custom Environments**:
   - Can be created by implementing the Gym interface

Sources: [docs/chapter1/chapter1.md:419-489](docs/chapter1/chapter1.md), [docs/chapter1/chapter1.md:489-636](docs/chapter1/chapter1.md)

## Summary

Reinforcement learning is a powerful paradigm for training agents to make sequential decisions. Key concepts include:

1. The agent-environment interaction loop
2. Markov decision processes as the mathematical framework
3. Value functions and policies for decision making
4. Bellman equations for relating current and future values
5. Various learning approaches (DP, MC, TD)
6. The exploration-exploitation dilemma
7. Different types of RL agents (value-based, policy-based, model-based, model-free)

The fundamentals covered in this page serve as the foundation for the more sophisticated algorithms discussed in the subsequent algorithm-specific pages.

Sources: [docs/chapter1/chapter1.md:641-658](docs/chapter1/chapter1.md)

---

