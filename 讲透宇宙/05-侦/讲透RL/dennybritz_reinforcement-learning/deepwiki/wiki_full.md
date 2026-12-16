# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Introduction/README.md](Introduction/README.md)
- [MDP/README.md](MDP/README.md)
- [README.md](README.md)

</details>



This page provides an introduction to the reinforcement learning repository at https://github.com/dennybritz/reinforcement-learning, explaining its purpose, structure, and the progression of algorithms implemented within it.

## Purpose and Scope

The repository serves as a comprehensive educational resource for reinforcement learning (RL), providing code implementations, exercises, and solutions that complement theoretical materials from:

- "Reinforcement Learning: An Introduction (2nd Edition)" by Sutton and Barto
- David Silver's Reinforcement Learning Course from UCL

It offers a hands-on approach to understanding RL concepts, beginning with foundational principles and progressively advancing to state-of-the-art deep reinforcement learning algorithms. The repository is designed to help learners bridge the gap between theory and practice through practical implementations.

For detailed information about the core RL concepts, see [Core Reinforcement Learning Concepts](#2).

Sources: [README.md:3-9]()

## Repository Structure

The repository is organized into folders, each corresponding to one or more chapters from the referenced textbook and/or lectures. Each section contains:

- Learning goals
- Brief concept summaries
- Implementation examples
- Exercises and solutions
- Links to relevant readings

The structure follows a logical progression through reinforcement learning concepts, from basic principles to advanced techniques.

```mermaid
graph TD
    root["dennybritz/reinforcement-learning"] --> intro["Introduction/"]
    root --> mdp["MDP/"]
    root --> dp["DP/"]
    root --> mc["MC/"]
    root --> td["TD/"]
    root --> fa["FA/"]
    root --> dqn["DQN/"]
    root --> pg["PolicyGradient/"]

    intro["Introduction/"] --> intro_readme["README.md<br>RL Basics & OpenAI Gym"]
    
    mdp["MDP/"] --> mdp_readme["README.md<br>Markov Decision Processes"]
    
    dp["DP/"] --> dp_pe["Policy Evaluation"]
    dp --> dp_pi["Policy Iteration"]
    dp --> dp_vi["Value Iteration"]
    
    mc["MC/"] --> mc_pred["MC Prediction"]
    mc --> mc_control_eg["MC Control with Epsilon-Greedy"]
    mc --> mc_control_is["Off-Policy MC with Importance Sampling"]
    
    td["TD/"] --> td_sarsa["SARSA (On-Policy)"]
    td --> td_qlearning["Q-Learning (Off-Policy)"]
    
    fa["FA/"] --> fa_linear["Q-Learning with Linear Function Approximation"]
    
    dqn["DQN/"] --> dqn_basic["Deep Q-Learning for Atari"]
    dqn --> dqn_double["Double DQN"]
    
    pg["PolicyGradient/"] --> pg_reinforce["REINFORCE with Baseline"]
    pg --> pg_actorcritic["Actor-Critic"]
    pg --> pg_continuous["Actor-Critic for Continuous Actions"]
    pg --> pg_a3c["Asynchronous Advantage Actor-Critic (A3C)"]
```

Sources: [README.md:13-24](), [README.md:27-46]()

## Algorithm Progression

The repository implements a progressive sequence of reinforcement learning algorithms, starting with fundamental concepts and building up to advanced deep learning approaches:

| Category | Algorithms | Environment Examples | Complexity |
|----------|-----------|---------------------|------------|
| Dynamic Programming | Policy Evaluation, Policy Iteration, Value Iteration | GridWorld | Basic, Model-based |
| Monte Carlo Methods | MC Prediction, MC Control | Blackjack | Model-free, Full episodes |
| Temporal Difference | SARSA, Q-Learning | CliffWalking | Model-free, Bootstrapping |
| Function Approximation | Q-Learning with Linear Function Approximation | MountainCar | Continuous state spaces |
| Deep Q-Networks | DQN, Double DQN | Atari Games | High-dimensional states |
| Policy Gradient | REINFORCE, Actor-Critic, A3C | CliffWalk, Continuous MountainCar | Discrete/continuous actions |

This progression reflects the historical development of reinforcement learning algorithms, from classical techniques to modern deep learning approaches.

```mermaid
flowchart LR
    subgraph "Algorithm Progression"
        direction LR
        DP["Dynamic Programming<br>(Model-based)"] --> MC["Monte Carlo Methods<br>(Model-free, Episode-based)"]
        MC --> TD["Temporal Difference<br>(Model-free, Step-based)"]
        TD --> FA["Function Approximation<br>(Continuous states)"]
        FA --> DQN["Deep Q-Networks<br>(High-dimensional states)"]
        TD --> PG["Policy Gradient Methods<br>(Direct policy optimization)"]
        PG --> AC["Actor-Critic<br>(Policy + Value learning)"]
        AC --> A3C["A3C<br>(Parallel actor-critics)"]
    end
```

Sources: [README.md:27-46]()

## Implementation Framework

All implementations in the repository use Python 3 as the primary programming language, with several key technologies:

```mermaid
graph TD
    subgraph "Core Framework Components"
        direction TB
        Python["Python 3"] --> |"Uses"| Gym["OpenAI Gym<br>Environment Interface"]
        Python --> |"Uses"| TF["TensorFlow<br>Neural Network Framework"]
        Python --> |"Uses"| NumPy["NumPy<br>Mathematical Operations"]
        Python --> |"Uses"| MatplotLib["Matplotlib<br>Visualization"]
        
        Gym --> |"Provides"| Environments["Environment Implementations<br>(GridWorld, Atari, etc.)"]
        TF --> |"Implements"| DQN_impl["DQN Components<br>(Q-Networks, Replay Memory)"]
        TF --> |"Implements"| PG_impl["Policy Gradient Components<br>(Policy/Value Networks)"]
    end
```

### Key Components in Advanced Implementations

For the more advanced algorithms like DQN and A3C, the repository implements several critical components:

1. **Deep Q-Networks (DQN)**:
   - Q-Network: Neural network that approximates the action-value function
   - Target Network: Stabilizes learning by providing fixed Q-value targets
   - Experience Replay: Stores and samples transitions to break correlations
   - State Preprocessing: Transforms raw environment observations

2. **Policy Gradient Methods**:
   - Policy Networks: Directly parameterize the policy function
   - Value Networks: Estimate state values to reduce variance
   - Advantage Calculations: Improve policy gradient estimates

Sources: [README.md:10]()

## Learning Resources

The repository serves not only as a code resource but also provides comprehensive links to educational materials:

### Included in Repository:
- Code implementations of key algorithms
- Jupyter notebooks with step-by-step explanations
- README files with concept summaries for each topic

### Referenced External Resources:
- Textbooks and course materials
- Video lectures and tutorials
- Research papers

For a complete overview of all implemented algorithms, see [Algorithms](#3).

Sources: [README.md:49-89]()

## Environment Integration

The repository integrates with OpenAI Gym, providing implementations across various environments:

```mermaid
graph TD
    subgraph "OpenAI Gym Environments"
        direction LR
        Gym["OpenAI Gym API"] --> Grid["GridWorld<br>(DP, Basic TD)"]
        Gym --> Cliff["CliffWalking<br>(SARSA, Q-Learning)"]
        Gym --> BJ["Blackjack<br>(Monte Carlo)"]
        Gym --> MC["MountainCar<br>(Function Approximation)"]
        Gym --> CMC["Continuous MountainCar<br>(Actor-Critic)"]
        Gym --> Atari["Atari Games<br>(DQN, A3C)"]
    end
    
    subgraph "Algorithm-Environment Mapping"
        direction TB
        Grid --> |"Used by"| DP_Algo["Policy/Value Iteration"]
        Cliff --> |"Used by"| TD_Algo["SARSA/Q-Learning"]
        BJ --> |"Used by"| MC_Algo["Monte Carlo Methods"]
        MC --> |"Used by"| FA_Algo["Linear Function Approximation"]
        CMC --> |"Used by"| PG_Algo["Actor-Critic (Continuous)"]
        Atari --> |"Used by"| DQN_Algo["DQN/Double DQN"]
        Atari --> |"Used by"| A3C_Algo["A3C"]
    end
```

This integration demonstrates how different algorithms are suited to different types of environments, from discrete to continuous and from low-dimensional to high-dimensional observation spaces.

Sources: [README.md:10](), [Introduction/README.md:9-13]()

## Summary

This repository provides a comprehensive and structured approach to learning reinforcement learning, from basic concepts to advanced algorithms. It combines theoretical explanations with practical implementations, following the progression of concepts in standard RL literature.

The implementations range from simple tabular methods to complex deep learning approaches, all within a consistent framework using Python, OpenAI Gym, and TensorFlow. Each algorithm is demonstrated on appropriate environments that showcase its capabilities and limitations.

For those looking to deepen their understanding of reinforcement learning through hands-on practice, this repository offers a valuable resource that complements theoretical materials with practical code examples.

Sources: [README.md:1-10]()

---

# Page: Core Reinforcement Learning Concepts

# Core Reinforcement Learning Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Introduction/README.md](Introduction/README.md)
- [MDP/README.md](MDP/README.md)

</details>



This page provides a comprehensive explanation of the fundamental concepts that form the theoretical foundation for all reinforcement learning (RL) algorithms implemented in this repository. It covers the agent-environment interaction model, Markov Decision Processes (MDPs), value functions, policy functions, and Bellman equations. For specific algorithm implementations, see [Algorithms](#3).

## Agent-Environment Interaction

The core framework of reinforcement learning involves an agent interacting with an environment over time:

```mermaid
flowchart LR
    A["Agent"] -- "Action (At)" --> E["Environment"]
    E -- "State (St+1)" --> A
    E -- "Reward (Rt+1)" --> A
```

In this interaction loop:

1. At each time step `t`, the agent receives a **state** `St` from the environment
2. Based on this state, the agent selects an **action** `At` according to its policy
3. The environment transitions to a new state `St+1` and emits a **reward** `Rt+1`
4. This process continues, generating a trajectory: S0, A0, R1, S1, A1, R2, S2, ...

The agent's objective is to maximize the total accumulated reward over time, known as the **return**:

```
Gt = Rt+1 + Rt+2 + Rt+3 + ... + RT
```

For infinite time horizons, a **discount factor** γ (where 0 ≤ γ ≤ 1) is introduced to ensure the sum converges:

```
Gt = Rt+1 + γRt+2 + γ²Rt+3 + ... = ∑k=0 γᵏRt+k+1
```

Sources: [Introduction/README.md:10-13]()

## Markov Decision Processes (MDPs)

Reinforcement learning problems are formally modeled as Markov Decision Processes (MDPs):

```mermaid
stateDiagram-v2
    s1: "State s"
    s2: "State s'"
    s3: "State s''"
    
    s1 --> s2: "Action a / Reward r\nProbability p(s',r|s,a)"
    s1 --> s3: "Action a / Reward r'\nProbability p(s'',r'|s,a)"
    s2 --> s1: "Action a' / Reward r''\nProbability p(s,r''|s',a')"
```

An MDP is defined by:
- A set of states `S`
- A set of actions `A`
- Transition probabilities `p(s',r|s,a)`: probability of transitioning to state `s'` and receiving reward `r` when taking action `a` in state `s`
- Discount factor `γ` ∈ [0,1]

The key characteristic of MDPs is the **Markov property**, which states that the future depends only on the current state, not on the history:

```
P(St+1 | St, At, St-1, At-1, ..., S0, A0) = P(St+1 | St, At)
```

This property allows us to make decisions based solely on the current state without needing to track history.

Sources: [MDP/README.md:15-16]()

## Value Functions and Policies

### Policies

A **policy** `π` defines the agent's behavior by mapping states to a probability distribution over actions:

- `π(a|s)`: probability of taking action `a` in state `s`
- For deterministic policies: `π(s) = a`

```mermaid
flowchart LR
    subgraph "Policy"
        S["State s"] --> P["π(a|s)"] --> A["Action Probabilities"]
        A --> A1["P(a1|s)"]
        A --> A2["P(a2|s)"]
        A --> A3["P(a3|s)"]
    end
```

### Value Functions

Value functions estimate how "good" it is for an agent to be in a particular state or to take a specific action in a state.

#### State-Value Function

The state-value function `Vπ(s)` is the expected return when starting in state `s` and following policy `π`:

```
Vπ(s) = Eπ[Gt | St = s] = Eπ[∑k=0 γᵏRt+k+1 | St = s]
```

#### Action-Value Function

The action-value function `Qπ(s,a)` is the expected return when starting from state `s`, taking action `a`, and thereafter following policy `π`:

```
Qπ(s,a) = Eπ[Gt | St = s, At = a] = Eπ[∑k=0 γᵏRt+k+1 | St = s, At = a]
```

```mermaid
flowchart TD
    subgraph "Value Functions"
        S["State s"] --> V["Value Function\nVπ(s)"]
        S --> Q["Action-Value Function"]
        A["Action a"] --> Q
        Q --> QV["Qπ(s,a)"]
    end
```

Sources: [MDP/README.md:17-18]()

## Bellman Equations

Bellman equations establish recursive relationships for value functions, expressing the value of a state in terms of the values of successor states.

### Bellman Expectation Equations

For the state-value function:

```
Vπ(s) = ∑a π(a|s) ∑s',r p(s',r|s,a)[r + γVπ(s')]
```

For the action-value function:

```
Qπ(s,a) = ∑s',r p(s',r|s,a)[r + γ ∑a' π(a'|s') Qπ(s',a')]
```

### Bellman Optimality Equations

The optimal value functions satisfy:

```
V*(s) = max_a ∑s',r p(s',r|s,a)[r + γV*(s')]
```

```
Q*(s,a) = ∑s',r p(s',r|s,a)[r + γ max_a' Q*(s',a')]
```

The following diagram illustrates the "backup" operation in Bellman equations:

```mermaid
graph TD
    S["State s"] --> A["Action a"]
    A --> S1["State s'1\nReward r1\nProb p1"]
    A --> S2["State s'2\nReward r2\nProb p2"]
    S1 --- V1["V(s'1)"]
    S2 --- V2["V(s'2)"]
```

### Optimal Policies

Value functions define an ordering over policies. A policy `π*` is optimal if:

```
Vπ*(s) ≥ Vπ(s) for all states s and all policies π
```

The optimal policy can be derived from the optimal action-value function:

```
π*(s) = argmax_a Q*(s,a)
```

Sources: [MDP/README.md:19-21]()

## Relationship to Implemented Algorithms

The concepts described on this page form the foundation for all reinforcement learning algorithms in the repository. Each algorithm addresses these concepts in different ways:

| Core Concept | Implementation Methods | Repository Section |
|--------------|------------------------|---------------------|
| MDP Solution (with known model) | Policy/Value Iteration | [Dynamic Programming](#3.1) |
| Value Estimation (without model) | Episode sampling | [Monte Carlo Methods](#3.2) |
| Bootstrapped Learning | SARSA, Q-Learning | [Temporal Difference Learning](#3.3) |
| Function Approximation | Linear approximators | [Function Approximation](#3.4) |
| Deep Value Approximation | Neural networks | [Deep Q-Networks](#3.5) |
| Direct Policy Optimization | Policy gradients | [Policy Gradient Methods](#3.6) |

```mermaid
flowchart TD
    MDP["Markov Decision Process"] --> DP["Dynamic Programming\n(Model-based)"]
    MDP --> MF["Model-free Methods"]
    MF --> MC["Monte Carlo\n(Complete episodes)"]
    MF --> TD["Temporal Difference\n(Bootstrapping)"]
    TD --> QL["Q-Learning\n(Off-policy)"]
    TD --> SARSA["SARSA\n(On-policy)"]
    MF --> FA["Function Approximation"]
    FA --> DQN["Deep Q-Network"]
    FA --> PG["Policy Gradient Methods"]
    PG --> AC["Actor-Critic"]
    AC --> A3C["Asynchronous Advantage\nActor-Critic (A3C)"]
```

Understanding these fundamental concepts provides the theoretical framework necessary for comprehending the algorithms implemented throughout this repository.

Sources: [MDP/README.md:14-22](), [Introduction/README.md:10-13]()

---

# Page: Algorithms

# Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DP/README.md](DP/README.md)
- [DQN/README.md](DQN/README.md)
- [FA/README.md](FA/README.md)
- [MC/README.md](MC/README.md)
- [PolicyGradient/README.md](PolicyGradient/README.md)
- [README.md](README.md)
- [TD/README.md](TD/README.md)

</details>



This page provides an overview of the reinforcement learning (RL) algorithms implemented in the repository, from basic model-based approaches to advanced deep learning methods. It describes the progression and relationships between different algorithm families and serves as a high-level guide to the repository's algorithm implementations.

For detailed explanations of core reinforcement learning concepts including Markov Decision Processes, see [Core Reinforcement Learning Concepts](#2).

## Algorithm Progression

The repository implements a progressive series of reinforcement learning algorithms, each building upon concepts from previous approaches:

```mermaid
graph TD
    MDP["Markov Decision Processes"] --> DP["Dynamic Programming"]
    MDP --> ModelFree["Model-Free Methods"]
    
    DP --> PE["Policy Evaluation"]
    DP --> PI["Policy Iteration"] 
    DP --> VI["Value Iteration"]
    
    ModelFree --> MC["Monte Carlo Methods"]
    ModelFree --> TD["Temporal Difference"]
    
    MC --> MCPred["MC Prediction"]
    MC --> MCControl["MC Control (ε-greedy)"]
    MC --> MCOffPolicy["MC Off-Policy Control"]
    
    TD --> SARSA["SARSA (On-Policy)"]
    TD --> QL["Q-Learning (Off-Policy)"]
    
    QL --> FA["Function Approximation"]
    FA --> LinearFA["Linear Function Approximation"]
    LinearFA --> DQN["Deep Q-Network (DQN)"]
    
    DQN --> DDQN["Double DQN"]
    
    ModelFree --> PG["Policy Gradient Methods"]
    PG --> REINFORCE["REINFORCE with Baseline"]
    PG --> AC["Actor-Critic"]
    AC --> A3C["Asynchronous Advantage Actor-Critic"]
```

Sources: [README.md:13-25]()

## Algorithm Taxonomy

The following diagram categorizes the implemented algorithms by their key characteristics:

```mermaid
graph TD
    RL["Reinforcement Learning Algorithms"] --> ModelBased["Model-Based"]
    RL --> ModelFree["Model-Free"]
    
    ModelBased --> DP["Dynamic Programming"]
    
    ModelFree --> ValueBased["Value-Based"]
    ModelFree --> PolicyBased["Policy-Based"]
    
    ValueBased --> MCValue["Monte Carlo Methods"]
    ValueBased --> TDValue["Temporal Difference"]
    ValueBased --> FAValue["Function Approximation"]
    
    TDValue --> OnPolicy["On-Policy: SARSA"]
    TDValue --> OffPolicy["Off-Policy: Q-Learning"]
    
    FAValue --> LinearFA["Linear: Q with FA"]
    FAValue --> DeepFA["Deep: DQN, Double DQN"]
    
    PolicyBased --> DirectPG["Direct: REINFORCE"]
    PolicyBased --> ActorCritic["Actor-Critic Methods"]
    
    ActorCritic --> DiscreteAC["Discrete Action Spaces"]
    ActorCritic --> ContinuousAC["Continuous Action Spaces"]
    ActorCritic --> A3C["Asynchronous Methods (A3C)"]
```

Sources: [README.md:26-47](), [TD/README.md:1-25](), [PolicyGradient/README.md:15-28]()

## Implemented Algorithms

The repository contains implementations of the following key algorithms:

| Category | Algorithm | Implementation | Environment |
|----------|-----------|----------------|------------|
| **Dynamic Programming** | Policy Evaluation | [DP/Policy Evaluation Solution.ipynb]() | GridWorld |
| | Policy Iteration | [DP/Policy Iteration Solution.ipynb]() | GridWorld |
| | Value Iteration | [DP/Value Iteration Solution.ipynb]() | GridWorld |
| **Monte Carlo** | MC Prediction | [MC/MC Prediction Solution.ipynb]() | Blackjack |
| | MC Control (ε-greedy) | [MC/MC Control with Epsilon-Greedy Policies Solution.ipynb]() | Blackjack |
| | Off-Policy MC Control | [MC/Off-Policy MC Control with Weighted Importance Sampling Solution.ipynb]() | Blackjack |
| **Temporal Difference** | SARSA | [TD/SARSA Solution.ipynb]() | Windy GridWorld |
| | Q-Learning | [TD/Q-Learning Solution.ipynb]() | Cliff Walking |
| **Function Approximation** | Q-Learning with Linear FA | [FA/Q-Learning with Value Function Approximation Solution.ipynb]() | Mountain Car |
| **Deep Q-Learning** | DQN | [DQN/Deep Q Learning Solution.ipynb]() | Atari Games |
| | Double DQN | [DQN/Double DQN Solution.ipynb]() | Atari Games |
| **Policy Gradient** | REINFORCE with Baseline | [PolicyGradient/CliffWalk REINFORCE with Baseline Solution.ipynb]() | Cliff Walking |
| | Actor-Critic with Baseline | [PolicyGradient/CliffWalk Actor Critic Solution.ipynb]() | Cliff Walking |
| | Actor-Critic for Continuous Actions | [PolicyGradient/Continuous MountainCar Actor Critic Solution.ipynb]() | Mountain Car |
| | Asynchronous Advantage Actor-Critic (A3C) | [PolicyGradient/a3c/]() | Atari Games |

Sources: [README.md:27-46]()

## Algorithm-Environment Relationships

Different algorithms are designed to work with specific environments based on their complexity and characteristics:

```mermaid
graph LR
    subgraph "Environments"
        Grid["GridWorld"]
        BJ["Blackjack"]
        Windy["Windy GridWorld"]
        Cliff["Cliff Walking"]
        Mountain["Mountain Car"]
        Atari["Atari Games"]
    end
    
    subgraph "Algorithms"
        DP["Dynamic Programming"]
        MC["Monte Carlo Methods"]
        SARSA["SARSA"]
        QL["Q-Learning"]
        FA["Function Approximation"]
        DQN["Deep Q-Network"]
        DDQN["Double DQN"]
        REINFORCE["REINFORCE"]
        AC["Actor-Critic"]
        A3C["A3C"]
    end
    
    Grid --> DP
    BJ --> MC
    Windy --> SARSA
    Cliff --> QL
    Cliff --> REINFORCE
    Cliff --> AC
    Mountain --> FA
    Mountain --> AC
    Atari --> DQN
    Atari --> DDQN
    Atari --> A3C
```

Sources: [DP/README.md:34-50](), [MC/README.md:39-49](), [TD/README.md:43-50](), [FA/README.md:37-42](), [DQN/README.md:42-49](), [PolicyGradient/README.md:50-64]()

## Model-Based Methods: Dynamic Programming

Dynamic Programming (DP) methods assume perfect knowledge of the environment's Markov Decision Process (MDP) model. They use full backups based on the Bellman equations to iteratively improve value functions and policies.

### Key Characteristics

- Requires complete model of the environment (transition probabilities and rewards)
- Bootstraps from future state estimates
- Computationally intensive for large state spaces
- Provides foundation for more advanced methods

### DP Algorithms

1. **Policy Evaluation**: Calculates the state-value function V(s) for a given policy
2. **Policy Improvement**: Updates policy to act greedily with respect to current value function
3. **Policy Iteration**: Alternates between policy evaluation and policy improvement
4. **Value Iteration**: Combines policy evaluation and improvement in a single update step

Sources: [DP/README.md:1-21]()

## Model-Free Prediction & Control: Monte Carlo Methods

Monte Carlo (MC) methods learn directly from complete episodes of experience without requiring a model of the environment's dynamics. They estimate value functions by averaging returns from complete episodes.

### Key Characteristics

- No model required (model-free)
- Works with episodic tasks (requires episodes to terminate)
- Updates only at the end of episodes
- High variance but unbiased estimates
- Simple conceptually and easy to implement

### MC Algorithms

1. **MC Prediction**: Estimates state-value function by averaging returns
2. **MC Control with ε-greedy policies**: On-policy control method
3. **MC Off-Policy Control with Importance Sampling**: Learns optimal policy while following exploratory policy

Sources: [MC/README.md:1-22]()

## Model-Free Prediction & Control: Temporal Difference Learning

Temporal Difference (TD) learning combines ideas from Monte Carlo and Dynamic Programming. Like MC, TD learns directly from experience without a model. Like DP, TD bootstraps from future state value estimates.

### Key Characteristics

- No model required (model-free)
- Can learn from incomplete episodes (online learning)
- Updates at each step (not just at episode end)
- Lower variance than MC but introduces bias
- More efficient than MC in non-stationary environments

### TD Algorithms

1. **SARSA (On-Policy TD Control)**: Updates using the action actually taken under current policy
2. **Q-Learning (Off-Policy TD Control)**: Updates using the maximum value regardless of action taken

Sources: [TD/README.md:1-24]()

## Function Approximation

Function approximation methods extend RL to large or continuous state spaces by replacing the tabular value function with a parameterized function approximator.

### Key Characteristics

- Generalizes across similar states
- Handles large or continuous state spaces
- Uses supervised learning techniques to update value function
- Can use various function approximators (linear, neural networks, etc.)
- May suffer from instability and divergence issues

### Function Approximation Algorithms

1. **Q-Learning with Linear Function Approximation**: Uses feature vectors and linear combination for function approximation

Sources: [FA/README.md:1-20]()

## Deep Q-Networks (DQN)

Deep Q-Networks combine Q-learning with deep neural networks as function approximators, allowing RL to handle high-dimensional observation spaces.

### Key Characteristics

- Uses deep neural networks as function approximators
- Employs experience replay to break correlations between samples
- Uses target networks to reduce instability during training
- Can learn directly from raw pixels
- Capable of human-level performance on Atari games

### DQN Algorithms

1. **Deep Q-Network (DQN)**: Uses experience replay and target network to stabilize learning
2. **Double DQN**: Addresses overestimation bias in Q-learning by decoupling action selection and evaluation

Sources: [DQN/README.md:1-18]()

## Policy Gradient Methods

Policy Gradient methods directly parameterize and optimize the policy without relying on a value function. They're particularly useful for continuous action spaces and stochastic policies.

### Key Characteristics

- Directly optimizes policy parameters
- Works well in continuous action spaces
- Naturally handles stochastic policies
- Can leverage state-dependent baselines to reduce variance
- Compatible with function approximation

### Policy Gradient Algorithms

1. **REINFORCE with Baseline**: Monte Carlo policy gradient with a baseline to reduce variance
2. **Actor-Critic**: Combines policy gradient (actor) with value function estimation (critic)
3. **Actor-Critic for Continuous Action Spaces**: Extends actor-critic to continuous actions
4. **Asynchronous Advantage Actor-Critic (A3C)**: Parallel actor-critic implementation using multiple agents

Sources: [PolicyGradient/README.md:1-28]()

## Code Structure and Implementation

The repository organizes algorithms into directories by family, with each algorithm implemented as a Jupyter notebook:

```mermaid
graph TD
    Repo["Repository Root"] --> DP["DP/"]
    Repo --> MC["MC/"]
    Repo --> TD["TD/"]
    Repo --> FA["FA/"]
    Repo --> DQN["DQN/"]
    Repo --> PG["PolicyGradient/"]
    
    DP --> DPFiles["Policy Evaluation.ipynb
                    Policy Iteration.ipynb
                    Value Iteration.ipynb"]
    
    MC --> MCFiles["MC Prediction.ipynb
                    MC Control with Epsilon-Greedy Policies.ipynb
                    Off-Policy MC Control with Weighted Importance Sampling.ipynb"]
    
    TD --> TDFiles["SARSA.ipynb
                    Q-Learning.ipynb"]
    
    FA --> FAFiles["Q-Learning with Value Function Approximation.ipynb"]
    
    DQN --> DQNFiles["Deep Q Learning.ipynb
                      Double DQN.ipynb"]
    
    PG --> PGFiles["CliffWalk REINFORCE with Baseline.ipynb
                    CliffWalk Actor Critic.ipynb
                    Continuous MountainCar Actor Critic.ipynb
                    a3c/"]
```

Sources: [README.md:13-25](), [README.md:27-46]()

## Key Algorithm Components

The following diagram shows the essential components of each algorithm family and how they are implemented:

```mermaid
graph TD
    DP["Dynamic Programming"] --> DPComp["Components:
    - State value function (V)
    - Policy function (π)
    - Bellman update operations
    - Policy improvement step"]
    
    MC["Monte Carlo Methods"] --> MCComp["Components:
    - Episode generation
    - Return calculation
    - Value function updates
    - Epsilon-greedy exploration
    - Importance sampling (off-policy)"]
    
    TD["Temporal Difference"] --> TDComp["Components:
    - TD target calculation
    - TD error computation
    - Action-value function (Q)
    - Epsilon-greedy policy
    - SARSA vs Q-Learning updates"]
    
    FA["Function Approximation"] --> FAComp["Components:
    - Feature representation
    - Linear approximator
    - Gradient descent updates
    - Experience management"]
    
    DQN["Deep Q-Network"] --> DQNComp["Components:
    - Convolutional neural network
    - Experience replay buffer
    - Target network
    - Epsilon-greedy policy
    - Double Q-learning (for DDQN)"]
    
    PG["Policy Gradient"] --> PGComp["Components:
    - Policy network
    - Value network (for Actor-Critic)
    - Advantage calculation
    - Policy gradient updates
    - Parallel agents (for A3C)"]
```

Sources: [DP/README.md:11-21](), [MC/README.md:14-22](), [TD/README.md:14-25](), [FA/README.md:11-20](), [DQN/README.md:11-18](), [PolicyGradient/README.md:15-28]()

## Algorithm Performance Characteristics

Different algorithms have different strengths and weaknesses regarding various performance metrics:

| Algorithm | Sample Efficiency | Computational Efficiency | Function Approximation | Continuous Actions | Stability |
|-----------|-------------------|--------------------------|------------------------|-------------------|-----------|
| **Dynamic Programming** | N/A (requires model) | Low (full sweeps) | No | No | Stable |
| **Monte Carlo** | Low | Medium | Compatible | Compatible | Stable |
| **SARSA/Q-Learning** | Medium | High | Compatible | No | Stable (tabular) |
| **DQN/Double DQN** | Medium | Low | Yes (deep networks) | No | Requires stabilization |
| **REINFORCE** | Low | Medium | Compatible | Yes | Stable but high variance |
| **Actor-Critic** | Medium | Medium | Compatible | Yes | Moderate stability |
| **A3C** | High | High (parallel) | Yes (deep networks) | Yes | More stable than basic methods |

Sources: [DP/README.md:11-21](), [MC/README.md:14-22](), [TD/README.md:14-25](), [FA/README.md:11-20](), [DQN/README.md:11-18](), [PolicyGradient/README.md:15-28]()

## Conclusion

This repository implements a comprehensive progression of reinforcement learning algorithms, from foundational approaches like Dynamic Programming to advanced methods like Asynchronous Advantage Actor-Critic (A3C). Each algorithm builds upon concepts from previous approaches, providing a structured learning path through the field of reinforcement learning.

For specific details on each algorithm family, please see the following pages:
- [Dynamic Programming](#3.1)
- [Monte Carlo Methods](#3.2)
- [Temporal Difference Learning](#3.3)
- [Function Approximation](#3.4)
- [Deep Q-Networks](#3.5)
- [Policy Gradient Methods](#3.6)

Sources: [README.md:1-10](), [README.md:26-47]()

---

# Page: Dynamic Programming

# Dynamic Programming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DP/Gamblers Problem Solution.ipynb](DP/Gamblers Problem Solution.ipynb)
- [DP/Gamblers Problem.ipynb](DP/Gamblers Problem.ipynb)
- [DP/Policy Evaluation Solution.ipynb](DP/Policy Evaluation Solution.ipynb)
- [DP/Policy Iteration Solution.ipynb](DP/Policy Iteration Solution.ipynb)
- [DP/README.md](DP/README.md)
- [DP/Value Iteration Solution.ipynb](DP/Value Iteration Solution.ipynb)

</details>



Dynamic Programming (DP) is a model-based approach to solving reinforcement learning problems. This page covers the key DP algorithms implemented in the repository including policy evaluation, policy improvement, policy iteration, and value iteration. These methods assume a perfect model of the environment's Markov Decision Process (MDP) and serve as foundational concepts for more advanced reinforcement learning techniques.

For more advanced model-free approaches, see [Monte Carlo Methods](#3.2) and [Temporal Difference Learning](#3.3).

## Overview of Dynamic Programming

Dynamic Programming refers to a collection of algorithms that can compute optimal policies given a perfect model of the environment as a Markov Decision Process. While the perfect model assumption limits practical applications, DP provides the theoretical foundation for many reinforcement learning methods.

The core idea behind DP methods is to use value functions to organize and structure the search for good policies. By breaking down complex problems into simpler subproblems (through Bellman equations), DP methods iteratively improve estimates of the value function.

```mermaid
flowchart TD
    A["Dynamic Programming"] --> B["Policy Evaluation"]
    A --> C["Policy Improvement"]
    B --> D["Policy Iteration"]
    C --> D
    A --> E["Value Iteration"]
    D --> F["Optimal Policy"]
    E --> F
```

Sources: [DP/README.md:12-20]()

## Key Components of DP Methods

### Full Backups

In DP, we use "full backups" to update value estimates. Unlike sample backups (used in Monte Carlo and TD learning), full backups consider all possible next states and actions by using the complete probability distributions provided by the model.

```mermaid
flowchart LR
    S["Current State"]
    A1["Action 1"]
    A2["Action 2"]
    S1["Next State 1"]
    S2["Next State 2"]
    S3["Next State 3"]
    S4["Next State 4"]
    
    S --> A1
    S --> A2
    A1 --> S1
    A1 --> S2
    A2 --> S3
    A2 --> S4
    
    S1 --> R1["Reward + γV(S1)"]
    S2 --> R2["Reward + γV(S2)"]
    S3 --> R3["Reward + γV(S3)"]
    S4 --> R4["Reward + γV(S4)"]
    
    R1 --> V["New V(S)"]
    R2 --> V
    R3 --> V
    R4 --> V
```

Sources: [DP/README.md:14-15]()

### Bootstrapping

DP methods bootstrap: they update estimates based on other estimates. For example, they update the value of a state based on the estimated values of successor states, rather than waiting to observe the actual returns.

Sources: [DP/README.md:20]()

## Core DP Algorithms

### Policy Evaluation

Policy evaluation calculates the state-value function V(s) for a given policy. It answers the question: "How good is this policy?"

#### Algorithm

1. Initialize V(s) arbitrarily (typically to zeros)
2. Repeat:
   - For each state s:
     - Update V(s) using the Bellman equation:
       V(s) = Σₐ π(a|s) Σₛ′,ᵣ p(s′,r|s,a)[r + γV(s′)]
   - Until changes in V are small

#### Implementation in Python

The implementation of policy evaluation in this repository uses the GridWorld environment. The key function `policy_eval` takes a policy, environment, discount factor, and convergence threshold (theta) as parameters.

```mermaid
flowchart TD
    A["Initialize V(s) = 0 for all states"] --> B["Delta = 0"]
    B --> C["For each state s"]
    C --> D["v = 0"]
    D --> E["For each action a with probability π(a|s)"]
    E --> F["For each possible next state s'"]
    F --> G["Calculate v += π(a|s) * p(s'|s,a) * (r + γ*V(s'))"]
    G --> H{"More actions?"}
    H -- "Yes" --> E
    H -- "No" --> I["delta = max(delta, |v - V(s)|)"]
    I --> J["V(s) = v"]
    J --> K{"More states?"}
    K -- "Yes" --> C
    K -- "No" --> L{"delta < theta?"}
    L -- "No" --> B
    L -- "Yes" --> M["Return V"]
```

In the implementation, the update rule at each iteration applies the Bellman equation, which is the core of all dynamic programming algorithms:

[DP/Policy Evaluation Solution.ipynb:58-64]()

Sources: [DP/Policy Evaluation Solution.ipynb:33-70]()

### Policy Improvement

Policy improvement uses the value function from policy evaluation to create a better policy. It involves selecting actions greedily with respect to the current value function.

#### Algorithm

1. For each state s:
   - Calculate action values: Q(s,a) = Σₛ′,ᵣ p(s′,r|s,a)[r + γV(s′)]
   - Select the best action: π'(s) = argmax_a Q(s,a)
2. If π' = π, stop; otherwise π ← π' and continue

The implementation uses a helper function `one_step_lookahead` to calculate the expected return for each action in a given state:

[DP/Policy Iteration Solution.ipynb:98-113]()

Sources: [DP/Policy Iteration Solution.ipynb:79-142]()

### Policy Iteration

Policy iteration combines policy evaluation and policy improvement in an iterative process:

1. Start with an arbitrary policy π
2. Policy Evaluation: Calculate V^π
3. Policy Improvement: Generate a better policy π' based on V^π
4. If π' = π, stop; otherwise, π ← π' and go to step 2

```mermaid
flowchart TD
    A["Initial Policy π"] --> B["Policy Evaluation: Compute V^π"]
    B --> C["Policy Improvement: π'(s) = argmax_a Σ p(s',r|s,a)[r + γV^π(s')]"]
    C --> D{"Is π' = π?"}
    D -- "No" --> E["π ← π'"]
    E --> B
    D -- "Yes" --> F["Return optimal policy π*"]
```

The `policy_improvement` function implements this algorithm, alternating between evaluating the current policy and updating it until convergence:

[DP/Policy Iteration Solution.ipynb:79-142]()

A key insight in the implementation is that policy stability is checked after each state update. If any state's optimal action has changed, the policy is not yet stable:

[DP/Policy Iteration Solution.ipynb:126-138]()

Sources: [DP/Policy Iteration Solution.ipynb:79-142]()

### Value Iteration

Value iteration combines policy evaluation and improvement into a single update step, which can converge more quickly than policy iteration.

#### Algorithm

1. Initialize V(s) arbitrarily
2. Repeat:
   - For each state s:
     - V(s) ← max_a Σₛ′,ᵣ p(s′,r|s,a)[r + γV(s′)]
   - Until changes in V are small
3. Extract policy: π(s) = argmax_a Σₛ′,ᵣ p(s′,r|s,a)[r + γV(s′)]

```mermaid
flowchart TD
    A["Initialize V(s) arbitrarily"] --> B["For each state s"]
    B --> C["Calculate action values for all actions"]
    C --> D["V(s) = max_a(action values)"]
    D --> E{"More states?"}
    E -- "Yes" --> B
    E -- "No" --> F{"Convergence?"}
    F -- "No" --> B
    F -- "Yes" --> G["Extract policy from V"]
    G --> H["Return optimal policy π*"]
```

The value iteration implementation in the repository combines the evaluation and improvement steps:

[DP/Value Iteration Solution.ipynb:66-80]()

After convergence, it extracts the deterministic optimal policy:

[DP/Value Iteration Solution.ipynb:82-91]()

Sources: [DP/Value Iteration Solution.ipynb:33-92]()

## Comparison of Policy Iteration and Value Iteration

```mermaid
graph LR
    subgraph "Policy Iteration"
        A1["Policy Evaluation"] --> B1["Policy Improvement"]
        B1 --> C1{"Convergence?"}
        C1 -- No --> A1
        C1 -- Yes --> D1["Optimal Policy"]
    end
    
    subgraph "Value Iteration"
        A2["Value Update"] --> B2{"Convergence?"}
        B2 -- No --> A2
        B2 -- Yes --> C2["Extract Policy"]
        C2 --> D2["Optimal Policy"]
    end
```

| Algorithm | Characteristics | When to Use |
|-----------|-----------------|-------------|
| Policy Iteration | Separate evaluation and improvement steps; Can be more computationally intensive | When evaluation is inexpensive |
| Value Iteration | Combines evaluation and improvement; Often faster | When full policy evaluation would be wasteful |

Sources: [DP/README.md:16-18](), [DP/Value Iteration Solution.ipynb:33-92](), [DP/Policy Iteration Solution.ipynb:79-142]()

## Generalized Policy Iteration

Generalized Policy Iteration (GPI) is the general idea of alternating policy evaluation and policy improvement, independent of the specific mechanisms used to achieve them. Both policy iteration and value iteration are instances of GPI.

```mermaid
flowchart TD
    A["Policy π"] --> B["Evaluation"]
    B --> C["Value Function V^π"]
    C --> D["Improvement"]
    D --> E["Better Policy π'"]
    E --> B
```

The interplay between evaluation and improvement drives the process toward an optimal policy: evaluation makes the value function consistent with the current policy, while improvement makes the policy greedy with respect to the current value function.

Sources: [DP/README.md:19]()

## Implementation Example: Gambler's Problem

The Gambler's Problem (Example 4.3 in Sutton & Barto's book) demonstrates value iteration in a simple gambling scenario.

### Problem Description

- A gambler bets on coin flips with probability p_h of heads
- If heads, gambler wins the amount staked; if tails, loses the stake
- Game ends when gambler reaches $100 or loses everything
- The gambler must decide how much to stake on each flip
- Goal: Find the optimal policy that maximizes probability of reaching $100

### State and Action Space

- States: Gambler's capital s ∈ {1, 2, ..., 99}
- Actions: Stakes a ∈ {0, 1, ..., min(s, 100-s)}
- Reward: +1 when reaching goal, 0 otherwise

### Implementation

The value iteration solution to this problem is implemented in the repository. The core algorithm is similar to the standard value iteration but tailored to the specific problem structure:

[DP/Gamblers Problem Solution.ipynb:61-123]()

What makes this problem interesting is examining the resulting optimal policy and value function:

```mermaid
graph TD
    subgraph "Gambler's Problem"
        A["Initialize V(s)=0 for all states"]
        B["For each s ∈ {1,2,...,99}"]
        C["For each possible stake a"]
        D["Calculate value of stake"]
        E["V(s) = max value across stakes"]
        F["Extract optimal policy"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> B
        B --> F
    end
```

The value function represents the probability of winning from each state, and the optimal policy shows the optimal stake at each capital level.

Sources: [DP/Gamblers Problem Solution.ipynb:9-23](), [DP/Gamblers Problem Solution.ipynb:61-123]()

## Limitations of Dynamic Programming

While powerful, DP methods have important limitations:

1. **Perfect Model Requirement**: DP methods require complete knowledge of the environment's dynamics (transition probabilities and rewards), which is often unavailable in real-world problems.

2. **Computational Complexity**: The "curse of dimensionality" makes DP impractical for large state spaces, as it requires iterating through all states.

3. **Memory Requirements**: Storing value functions and policies for large state spaces can be prohibitive.

These limitations motivate the development of sample-based methods like Monte Carlo and Temporal Difference learning, which don't require a complete model and can handle larger state spaces.

```mermaid
flowchart LR
    A["Dynamic Programming"] -- "Remove model requirement" --> B["Sample-based methods"]
    B --> C["Monte Carlo Methods"]
    B --> D["Temporal Difference Learning"]
    D --> E["Q-Learning"]
    D --> F["SARSA"]
```

Sources: [DP/README.md:13]()

## Implementation Structure

The repository implements dynamic programming algorithms using the GridWorld environment from the OpenAI Gym framework. The code structure follows the theoretical algorithms closely:

```mermaid
graph TD
    subgraph "Environment"
        E["GridworldEnv"]
    end
    
    subgraph "Dynamic Programming Algorithms"
        PE["policy_eval()"]
        PI["policy_improvement()"]
        VI["value_iteration()"]
    end
    
    subgraph "Applications"
        GP["Gambler's Problem"]
    end
    
    E -- "Provides transition model" --> PE
    E -- "Provides transition model" --> PI
    E -- "Provides transition model" --> VI
    PE -- "Used by" --> PI
    VI -- "Applied to" --> GP
```

Sources: [DP/Policy Evaluation Solution.ipynb:14-15](), [DP/Policy Iteration Solution.ipynb:14](), [DP/Value Iteration Solution.ipynb:14]()

## Summary

Dynamic Programming provides powerful methods for finding optimal policies in reinforcement learning problems when a perfect model of the environment is available. The key algorithms—policy evaluation, policy improvement, policy iteration, and value iteration—form the foundation for understanding more advanced reinforcement learning techniques.

While DP methods have limitations in practical applications due to their model requirements and computational demands, they establish important theoretical concepts like value functions, Bellman equations, and the principle of optimality that extend to all reinforcement learning approaches.

---

# Page: Monte Carlo Methods

# Monte Carlo Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MC/Blackjack Playground.ipynb](MC/Blackjack Playground.ipynb)
- [MC/README.md](MC/README.md)
- [lib/envs/blackjack.py](lib/envs/blackjack.py)

</details>



## Purpose and Scope

This document covers Monte Carlo (MC) methods for model-free reinforcement learning prediction and control. Monte Carlo methods learn directly from complete episodes of experience without requiring a model of the environment's dynamics. This page focuses on the implementation and application of Monte Carlo methods within the codebase, particularly using the Blackjack environment as a testbed.

For related methods like Dynamic Programming (model-based approaches), see [Dynamic Programming](#3.1), and for Temporal Difference Learning (which combines elements of MC and DP), see [Temporal Difference Learning](#3.3).

Sources: [MC/README.md:1-23]()

## Theoretical Background

### Monte Carlo Methods Overview

Monte Carlo methods are characterized by:
1. Learning from complete episodes of experience
2. Updating value estimates only at the end of episodes
3. High variance but unbiased estimation
4. No requirement for a model of the environment

Unlike Dynamic Programming methods which require complete knowledge of environment dynamics, Monte Carlo methods can learn directly from interaction with the environment. This makes them particularly useful in scenarios where the transition model is unknown.

```mermaid
graph TD
    subgraph "Reinforcement Learning Algorithms"
        RL_ALGOS["RL Algorithms"] --> MODEL_BASED["Model-Based Methods"]
        RL_ALGOS --> MODEL_FREE["Model-Free Methods"]
        
        MODEL_BASED --> DP["Dynamic Programming"]
        MODEL_FREE --> MC["Monte Carlo Methods"]
        MODEL_FREE --> TD["Temporal Difference Learning"]
        
        MC --> MC_PRED["MC Prediction"]
        MC --> MC_CTRL["MC Control"]
        
        MC_CTRL --> ON_POLICY["On-Policy Control<br>(Epsilon-Greedy)"]
        MC_CTRL --> OFF_POLICY["Off-Policy Control<br>(Importance Sampling)"]
    end
```

Sources: [MC/README.md:16-17]()

### Monte Carlo Prediction

Monte Carlo prediction estimates the value function (either state-value V(s) or action-value Q(s,a)) by averaging returns observed after visiting a state. The procedure follows these steps:

1. Generate complete episodes by following a fixed policy
2. For each state (or state-action pair) in the episode, calculate the return (total reward from that point onwards)
3. Update the value estimate by averaging all returns observed for that state

There are two common variants:
- **First-visit MC**: Only considers the first occurrence of a state in an episode for updates
- **Every-visit MC**: Considers every occurrence of a state for updates

```mermaid
graph LR
    A["Policy π"] --> B["Generate Complete Episode"]
    B --> C["For Each State in Episode"]
    C --> D["Calculate Return G"]
    D --> E["Update Value Estimate<br>V(s) ← Average of Returns"]
    E --> F["Repeat for More Episodes"]
```

Sources: [MC/README.md:19]()

### Monte Carlo Control

Monte Carlo control aims to find the optimal policy through alternating between policy evaluation (as described above) and policy improvement. The challenge with Monte Carlo control is ensuring sufficient exploration of all states.

The solution is to use **epsilon-greedy policies**, which choose:
- The greedy action (highest estimated value) with probability 1-ε
- A random action with probability ε

This approach converges to the optimal epsilon-greedy policy.

```mermaid
graph TD
    A["Initialize Policy π and<br>Action-Value Function Q(s,a)"] --> B["Generate Episode<br>Following π"]
    B --> C["Policy Evaluation:<br>Update Q(s,a) Using Returns"]
    C --> D["Policy Improvement:<br>Update π to be ε-greedy with Respect to Q"]
    D --> B
```

Sources: [MC/README.md:20-21]()

### Off-Policy Learning

Off-policy learning aims to learn about one policy (the target policy) while following another (the behavior policy). This is achieved through **importance sampling**, which weights returns based on the relative probability of the trajectory under the target versus behavior policy.

For Monte Carlo methods, this allows learning about the optimal greedy policy while still following an exploratory policy to ensure sufficient state-space coverage.

**Weighted importance sampling** is typically used to reduce variance, where returns are weighted by the normalized importance sampling ratio.

Sources: [MC/README.md:22]()

## Implementation in the Codebase

### Blackjack Environment

The codebase uses the Blackjack environment as a testbed for Monte Carlo methods. Blackjack is a card game where:
- The goal is to get cards summing as close to 21 as possible without exceeding it
- Face cards (J,Q,K) are worth 10 points
- Aces can be worth either 1 or 11 points ("usable ace")
- The player plays against a dealer with fixed drawing rules

The environment is implemented in `lib/envs/blackjack.py` and provides:

| Component | Description |
|-----------|-------------|
| Observation Space | 3-tuple: (player score, dealer's showing card, usable ace) |
| Action Space | Discrete(2): 0=stick (stop taking cards), 1=hit (take another card) |
| Reward | +1 for winning, 0 for drawing, -1 for losing |

```mermaid
graph TD
    subgraph "BlackjackEnv Class"
        INIT["__init__()"] --> RESET["_reset():<br>Initialize game state"]
        RESET --> GET_OBS["_get_obs():<br>Return current observation"]
        STEP["_step(action):<br>Process player action"] --> GET_OBS
        STEP --> REWARD["Calculate Reward<br>and Done Flag"]
    end
    
    subgraph "Helper Functions"
        DRAW_CARD["draw_card()"] --> DRAW_HAND["draw_hand()"]
        SUM_HAND["sum_hand()"] --> SCORE["score()"]
        IS_BUST["is_bust()"] --> SCORE
        USABLE_ACE["usable_ace()"] --> SUM_HAND
    end
    
    RESET --> DRAW_HAND
    STEP --> DRAW_CARD
```

Sources: [lib/envs/blackjack.py:42-122](), [MC/Blackjack Playground.ipynb:1-30]()

### Monte Carlo Algorithms Implementation

The codebase implements three types of Monte Carlo algorithms:

1. **Monte Carlo Prediction**: Estimates the state-action values (Q) for a fixed policy
2. **On-policy Monte Carlo Control**: Finds the optimal epsilon-greedy policy
3. **Off-policy Monte Carlo Control**: Learns the optimal greedy policy while following an exploratory policy

#### Monte Carlo Prediction

The MC prediction implementation estimates Q(s,a) values by:
1. Generating episodes following a fixed policy
2. Tracking the first visit to each state-action pair
3. Calculating returns for each state-action pair
4. Updating Q-value estimates based on observed returns

```mermaid
graph TD
    subgraph "Monte Carlo Prediction"
        A["Initialize Q(s,a), Returns(s,a)<br>for all s ∈ S, a ∈ A"] --> B["Generate Episode<br>Following Fixed Policy"]
        B --> C["For Each (s,a) Pair<br>in Episode"]
        C --> D["Calculate Return G<br>from First Visit"]
        D --> E["Append G to Returns(s,a)"]
        E --> F["Update Q(s,a) =<br>Average(Returns(s,a))"]
        F --> G["More Episodes?"]
        G -- "Yes" --> B
        G -- "No" --> H["Return Q"]
    end
```

Sources: [MC/README.md:41-43]()

#### On-policy Monte Carlo Control

The on-policy MC control algorithm combines prediction with policy improvement:
1. Initialize an arbitrary policy (typically epsilon-greedy)
2. Generate episodes using this policy
3. Update Q-values for state-action pairs based on observed returns
4. Improve the policy by making it epsilon-greedy with respect to the updated Q-values
5. Repeat until convergence

Sources: [MC/README.md:44-46]()

#### Off-policy Monte Carlo Control

The off-policy MC control uses weighted importance sampling to learn from a different policy than the one being evaluated:
1. Maintain two policies: target (greedy) and behavior (exploratory)
2. Generate episodes using the behavior policy
3. Calculate the importance sampling ratio for each episode
4. Update Q-values using weighted returns
5. Improve the target policy based on updated Q-values

Sources: [MC/README.md:47-49]()

## Algorithm Comparison

The following table compares the key characteristics of the Monte Carlo methods implemented in the codebase:

| Feature | MC Prediction | On-policy MC Control | Off-policy MC Control |
|---------|---------------|----------------------|------------------------|
| Purpose | Value estimation | Policy optimization | Policy optimization |
| Policy Type | Fixed | Epsilon-greedy | Target: greedy, Behavior: exploratory |
| Update Method | Average returns | Average returns | Weighted importance sampling |
| Implementation | MC Prediction.ipynb | MC Control with Epsilon-Greedy Policies.ipynb | Off-Policy MC Control with Weighted Importance Sampling.ipynb |

Sources: [MC/README.md:41-49]()

## Monte Carlo Methods vs. Dynamic Programming

```mermaid
graph TB
    subgraph "Dynamic Programming"
        DP1["Requires Complete<br>Environment Model"] --> DP2["Updates Based on<br>Estimated Values"]
        DP2 --> DP3["Full State Space<br>Sweep on Each Iteration"]
        DP3 --> DP4["Bootstrapping<br>(Uses Value Estimates)"]
    end
    
    subgraph "Monte Carlo Methods"
        MC1["Model-Free<br>(Learn from Experience)"] --> MC2["Updates Based on<br>Actual Returns"]
        MC2 --> MC3["Sample Episodes<br>Instead of Full Sweeps"]
        MC3 --> MC4["No Bootstrapping<br>(Uses Only Real Experience)"]
    end
```

Sources: [MC/README.md:16-23]()

## Practical Example: Blackjack with Monte Carlo

The codebase provides a playground for testing Monte Carlo methods on the Blackjack environment. The following example shows how a simple strategy can be implemented:

```python
def strategy(observation):
    score, dealer_score, usable_ace = observation
    # Stick (action 0) if the score is > 20, hit (action 1) otherwise
    return 0 if score >= 20 else 1
```

This strategy is a simplistic policy that can be evaluated using Monte Carlo prediction, or improved upon using Monte Carlo control methods.

Sources: [MC/Blackjack Playground.ipynb:166-174]()

## Learning Resources

The implementation of Monte Carlo methods in this codebase is based on:
- Chapter 5 of "Reinforcement Learning: An Introduction" by Sutton and Barto
- David Silver's RL Course Lectures 4 and 5 on Model-Free Prediction and Control

These resources provide detailed theoretical background on the methods implemented here.

Sources: [MC/README.md:25-35]()

---

# Page: Temporal Difference Learning

# Temporal Difference Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TD/Q-Learning Solution.ipynb](TD/Q-Learning Solution.ipynb)
- [TD/Q-Learning.ipynb](TD/Q-Learning.ipynb)
- [TD/README.md](TD/README.md)

</details>



This document provides a detailed explanation of Temporal Difference (TD) Learning algorithms as implemented in this repository. TD methods combine ideas from Monte Carlo and Dynamic Programming approaches to produce powerful model-free reinforcement learning techniques. This page covers TD(0) for prediction, SARSA for on-policy control, and Q-Learning for off-policy control, along with implementation details and key concepts.

## What is Temporal Difference Learning?

Temporal Difference (TD) learning represents a fundamental class of reinforcement learning methods that combines ideas from Monte Carlo (MC) and Dynamic Programming (DP) approaches. Like Monte Carlo methods, TD learning is model-free and learns directly from experience. Like Dynamic Programming, TD methods bootstrap by updating estimates based on other learned estimates without waiting for final outcomes.

```mermaid
flowchart LR
    DP["Dynamic Programming"] -->|"Uses models\nBootstraps"| TD["Temporal Difference"]
    MC["Monte Carlo"] -->|"Model-free\nLearns from experience"| TD
    TD -->|"Foundation for"| SARSA["SARSA\n(On-policy TD Control)"]
    TD -->|"Foundation for"| QL["Q-Learning\n(Off-policy TD Control)"]
```

The key innovation of TD learning is its ability to learn directly from raw experience without requiring a model of the environment while updating estimates based on other learned estimates (bootstrapping). This makes TD methods particularly powerful for many reinforcement learning tasks.

Sources: [TD/README.md:15-24]()

## TD Learning Fundamentals

### TD Prediction (TD(0))

TD(0) is the simplest TD algorithm used for policy evaluation (prediction). It updates the value function after every time step, using the observed reward and the current estimate of the next state's value:

```
V(S) ← V(S) + α[R + γV(S') - V(S)]
```

Where:
- `V(S)` is the value of the current state
- `α` is the learning rate
- `R` is the immediate reward
- `γ` is the discount factor
- `V(S')` is the estimated value of the next state
- `R + γV(S') - V(S)` is the TD error

The TD error represents the difference between the current estimate of the state value and a better estimate based on the observed reward and the next state's value.

```mermaid
graph TD
    S["Current State (S)"] --> A["Action"]
    A --> R["Reward (R)"]
    R --> S2["Next State (S')"]
    
    S -->|"Current estimate"| VS["V(S)"]
    R -->|"Observed"| TDT["TD Target = R + γV(S')"]
    S2 -->|"Estimated value"| VS2["V(S')"]
    
    VS --> TDE["TD Error = TD Target - V(S)"]
    TDT --> TDE
    
    TDE --> Update["Update: V(S) ← V(S) + α × TD Error"]
    Update --> NewV["New V(S)"]
```

The key advantage of TD methods is they learn from each step rather than waiting for episode completion (like Monte Carlo) and don't require a complete model of the environment (like Dynamic Programming).

Sources: [TD/README.md:15-18]()

## SARSA: On-Policy TD Control

SARSA (State-Action-Reward-State-Action) is an on-policy TD control method. "On-policy" means it learns action values for the current policy being followed while improving this policy.

### SARSA Algorithm

1. Initialize Q(s,a) arbitrarily
2. For each episode:
   - Initialize state S
   - Choose action A from S using policy derived from Q (e.g., ε-greedy)
   - For each step of the episode:
     - Take action A, observe R, S'
     - Choose A' from S' using policy derived from Q
     - Update Q(S,A): Q(S,A) ← Q(S,A) + α[R + γQ(S',A') - Q(S,A)]
     - S ← S', A ← A'
   - Until S is terminal

The name SARSA comes from the quintuple (S, A, R, S', A') used for the update, as it involves the current state-action pair (S,A), the reward (R), and the next state-action pair (S',A').

```mermaid
graph LR
    S["State (S)"] --> A["Action (A)"]
    A --> R["Reward (R)"]
    R --> S1["Next State (S')"]
    S1 --> A1["Next Action (A')"]
    
    A -->|"Current value"| QSA["Q(S,A)"]
    R -->|"Immediate reward"| TD["TD Target"]
    A1 -->|"Next state-action value"| QS1A1["Q(S',A')"]
    
    QSA --> Update["Update:\nQ(S,A) ← Q(S,A) + α[R + γQ(S',A') - Q(S,A)]"]
    TD --> Update
    QS1A1 --> TD
```

The key aspect of SARSA is that it uses the action actually taken in the next state (A') for its update, making it an on-policy algorithm.

Sources: [TD/README.md:19-20]()

## Q-Learning: Off-Policy TD Control

Q-Learning is an off-policy TD control method. "Off-policy" means it learns about the optimal policy directly, regardless of the agent's actions.

### Q-Learning Algorithm

1. Initialize Q(s,a) arbitrarily
2. For each episode:
   - Initialize state S
   - For each step of the episode:
     - Choose action A from S using policy derived from Q (e.g., ε-greedy)
     - Take action A, observe R, S'
     - Update Q(S,A): Q(S,A) ← Q(S,A) + α[R + γ max<sub>a</sub> Q(S',a) - Q(S,A)]
     - S ← S'
   - Until S is terminal

```mermaid
graph LR
    S["State (S)"] --> A["Action (A)"]
    A --> R["Reward (R)"]
    R --> S1["Next State (S')"]
    
    A -->|"Current value"| QSA["Q(S,A)"]
    R -->|"Immediate reward"| TD["TD Target"]
    S1 -->|"Max value over all actions"| MaxQS1["max Q(S',a)"]
    
    QSA --> Update["Update:\nQ(S,A) ← Q(S,A) + α[R + γ max Q(S',a) - Q(S,A)]"]
    TD --> Update
    MaxQS1 --> TD
```

The key difference between Q-learning and SARSA is that Q-learning uses the maximum Q-value over all possible actions in the next state, rather than the Q-value of the action actually taken. This makes Q-learning an off-policy method, as it learns about the optimal policy regardless of the actions actually selected.

### Q-Learning Implementation

The implementation of Q-learning from the repository follows these steps:

1. Create an epsilon-greedy policy based on the current Q-function
2. For each episode:
   - Initialize the state
   - For each step in the episode:
     - Select an action using the epsilon-greedy policy
     - Take the action and observe reward and next state
     - Update the Q-value using the Q-learning update rule
     - Move to the next state

Let's examine the core Q-learning algorithm from the implementation:

The Q-learning function in the repository is defined with the following parameters:
- The environment
- Number of episodes to run
- Discount factor (gamma)
- Learning rate (alpha)
- Exploration rate (epsilon)

The policy creation function builds an epsilon-greedy policy from the Q-values:

```python
def make_epsilon_greedy_policy(Q, epsilon, nA):
    def policy_fn(observation):
        A = np.ones(nA, dtype=float) * epsilon / nA
        best_action = np.argmax(Q[observation])
        A[best_action] += (1.0 - epsilon)
        return A
    return policy_fn
```

The Q-learning update rule is implemented in the main function:

```python
# The Q-learning update rule
Q[state][action] += alpha * (reward + discount_factor * np.max(Q[next_state]) - Q[state][action])
```

Sources: [TD/Q-Learning.ipynb:74-112](), [TD/Q-Learning.ipynb:45-65]()

## Comparing SARSA and Q-Learning

One of the key differences between SARSA and Q-Learning is how they handle exploration and potential risks during learning.

```mermaid
graph TD
    subgraph "TD Control Algorithms"
        subgraph "SARSA (On-Policy)"
            ON1["Uses (S,A,R,S',A') quintuple"]
            ON2["Updates based on actual next action"]
            ON3["More conservative\nConsiders exploration effects"]
        end
        
        subgraph "Q-Learning (Off-Policy)"
            OFF1["Uses (S,A,R,S') tuple"]
            OFF2["Updates based on max Q-value in next state"]
            OFF3["More aggressive\nLearns optimal policy directly"]
        end
    end
    
    TD["Temporal Difference Learning"] --> SARSA
    TD --> QL["Q-Learning"]
    
    SARSA --> Update1["Q(S,A) ← Q(S,A) + α[R + γQ(S',A') - Q(S,A)]"]
    QL --> Update2["Q(S,A) ← Q(S,A) + α[R + γmax Q(S',a) - Q(S,A)]"]
```

### Key Distinctions

1. **Target Value Calculation**:
   - SARSA: Uses the Q-value of the action actually taken in the next state (Q(S',A'))
   - Q-Learning: Uses the maximum Q-value across all actions in the next state (max_a Q(S',a))

2. **Behavioral Characteristics**:
   - SARSA is more conservative as it considers the exploration policy when updating values
   - Q-Learning is more aggressive as it directly learns about the optimal policy regardless of the exploration

3. **Handling of Risky Paths**:
   - SARSA tends to avoid risky paths that might result in penalties during exploration
   - Q-Learning tends to find the optimal path assuming perfect execution, even if risky during learning

Sources: [TD/README.md:19-22]()

## Advanced TD Methods

### Double Q-Learning

Q-Learning suffers from a positive bias in estimating action values because it uses the maximum of estimated Q-values to estimate the maximum action value. Double Q-Learning addresses this by splitting the experience and using different Q functions for maximization and estimation.

### n-Step Methods

TD methods like TD(0), SARSA, and Q-Learning update based on a single time step (one-step TD). n-Step methods generalize this by looking ahead n steps before making an update. These methods form a spectrum:
- When n=1, we have one-step TD methods (TD(0), SARSA, Q-Learning)
- When n=∞, we approach Monte Carlo methods
- Values of n between these extremes offer a balance between bias and variance

```mermaid
graph LR
    subgraph "Reinforcement Learning Methods Spectrum"
        direction LR
        DP["Dynamic Programming\n(Full Model)"] --> ONETD["One-step TD\n(TD(0), SARSA, Q-Learning)"]
        ONETD --> NSTEP["n-Step TD Methods"]
        NSTEP --> MC["Monte Carlo\n(Full Episodes)"]
    end
    
    subgraph "Increasing n"
        direction LR
        Bias["Less Bias\nMore Variance"] --- Middle["Balance"] --- Variance["More Bias\nLess Variance"]
    end
```

### TD(λ) and Eligibility Traces

TD(λ) is an elegant way to blend multiple n-step returns using a parameter λ (0 ≤ λ ≤ 1). It can be implemented efficiently using eligibility traces, which keep track of which states have been visited recently and are eligible for updates.

Sources: [TD/README.md:22-24]()

## Summary of TD Learning

Temporal Difference Learning bridges Monte Carlo and Dynamic Programming approaches:

- **Like Monte Carlo**: Model-free, learns from experience
- **Like Dynamic Programming**: Updates estimates based on other estimates (bootstrapping)
- **Advantage over Monte Carlo**: Can learn from incomplete episodes, more efficient
- **Advantage over Dynamic Programming**: No need for a complete model of the environment

TD Learning forms the foundation for powerful algorithms like SARSA and Q-Learning, which have been successfully applied to a wide range of reinforcement learning problems.

The repository includes implementations of both SARSA and Q-Learning, along with environments to test these algorithms (Cliff Walking and Windy Gridworld).

Sources: [TD/README.md:15-24](), [TD/README.md:42-50]()

---

# Page: Function Approximation

# Function Approximation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FA/Q-Learning with Value Function Approximation Solution.ipynb](FA/Q-Learning with Value Function Approximation Solution.ipynb)
- [FA/Q-Learning with Value Function Approximation.ipynb](FA/Q-Learning with Value Function Approximation.ipynb)
- [FA/README.md](FA/README.md)

</details>



This page explains how function approximation techniques are used in reinforcement learning to replace table-based methods. Instead of storing individual value estimates for each state or state-action pair, function approximation enables generalization across states using parametric functions (like linear models or neural networks) to represent value functions.

Function approximation becomes essential when dealing with large or continuous state spaces where table-based methods would be impractical or impossible. This document focuses on applying function approximation techniques to Q-learning, with a practical implementation for the Mountain Car environment.

## Key Concepts and Motivation

Function approximation addresses several limitations of table-based methods in reinforcement learning:

- **Memory Efficiency**: Instead of storing values for every state-action pair, we learn a compact parametric representation
- **Generalization**: Allows learning from one state to inform estimates for similar states
- **Continuous Spaces**: Handles environments with continuous states without discretization
- **Data Efficiency**: Requires fewer samples to learn good policies by leveraging generalization

When the state space is large or continuous, using a lookup table becomes impractical or impossible. Function approximation provides a way to generalize across states by learning a function that predicts values based on state features.

```mermaid
flowchart LR
    A["Tabular Methods"]
    B["Function Approximation"]
    
    A --> B
    
    subgraph "Tabular Approach"
        A1["Unique Value for Each State"]
        A2["No Generalization"]
        A3["Memory: O(|S|×|A|)"]
    end
    
    subgraph "Function Approximation"
        B1["Parametric Function"]
        B2["Generalization to Unseen States"]
        B3["Memory: O(parameters)"]
    end
    
    A --> A1
    A --> A2
    A --> A3
    B --> B1
    B --> B2
    B --> B3
```

Sources: [FA/README.md:12-19]()

## Function Approximation in Reinforcement Learning

In function approximation for reinforcement learning, we treat value estimation as a supervised learning problem:

1. The target is the TD or MC return (label)
2. The current state/action is the input
3. The function approximator tries to predict the expected return

A key difference from standard supervised learning is that our targets also depend on the function estimator itself, but we ignore this dependency during updates. This is why these methods are called "semi-gradient" methods.

### Challenges in Function Approximation for RL

Function approximation with reinforcement learning presents unique challenges:

- **Non-stationarity**: The target values change as policies improve
- **Non-iid data**: Samples are correlated in time (sequential states)
- **Bootstrapping**: Current estimates depend on other estimates
- **Continuous action spaces**: Many methods assume discrete actions

Few convergence guarantees exist for control problems, especially with non-linear function approximators. Despite this, they often work well in practice with appropriate techniques.

Sources: [FA/README.md:12-19](), [FA/Q-Learning with Value Function Approximation Solution.ipynb:27-141]()

## Implementation Architecture

The implementation of function approximation for Q-learning involves several key components:

```mermaid
flowchart TB
    subgraph "Feature Extraction"
        FE1["State Normalization"]
        FE2["RBF Feature Transform"]
    end
    
    subgraph "Q-Value Estimation"
        QE1["Separate Model per Action"]
        QE2["SGDRegressor (Linear Model)"]
    end
    
    subgraph "Action Selection"
        AS1["Q-Value Predictions"]
        AS2["Epsilon-Greedy Policy"]
    end
    
    subgraph "Learning"
        L1["TD Target Computation"]
        L2["Model Update (Semi-Gradient)"]
    end
    
    State["Raw State"] --> FE1
    FE1 --> FE2
    FE2 --> QE1
    QE1 --> QE2
    QE2 --> AS1
    AS1 --> AS2
    AS2 --> Action["Action"]
    Action --> Reward["Reward"]
    Reward --> L1
    L1 --> L2
    L2 --> QE1
```

Sources: [FA/Q-Learning with Value Function Approximation Solution.ipynb:65-141]()

## Feature Extraction

Feature extraction transforms raw state observations into a feature representation suitable for function approximation. In the implementation, feature extraction consists of:

1. **Normalization**: Standardize input features to zero mean and unit variance
2. **RBF Transformation**: Apply radial basis function kernels to create non-linear features

The implementation uses sklearn's StandardScaler for normalization and a FeatureUnion of RBFSamplers with different gamma values to cover different parts of the state space.

```mermaid
flowchart LR
    S["Raw State"] --> N["Normalize (StandardScaler)"]
    N --> R1["RBFSampler (gamma=5.0)"]
    N --> R2["RBFSampler (gamma=2.0)"]
    N --> R3["RBFSampler (gamma=1.0)"]
    N --> R4["RBFSampler (gamma=0.5)"]
    R1 --> F["Feature Union"]
    R2 --> F
    R3 --> F
    R4 --> F
    F --> FF["Final Feature Vector"]
```

Sources: [FA/Q-Learning with Value Function Approximation Solution.ipynb:65-80]()

## Value Function Estimator

The Estimator class implements the function approximation for Q-values. Key elements include:

1. **Multiple Models**: One regression model for each action in the environment
2. **Feature Transformation**: Methods to convert states to feature vectors
3. **Prediction**: Methods to predict Q-values for a state (or state-action pair)
4. **Updates**: Methods to update the model based on new experiences

The implementation uses SGDRegressor from scikit-learn with constant learning rate as the base function approximator.

```mermaid
classDiagram
    class Estimator {
        +models: List[SGDRegressor]
        +featurize_state(state): feature_vector
        +predict(state, action): q_value
        +predict(state): q_values
        +update(state, action, target): void
    }
    
    class SGDRegressor {
        +partial_fit(X, y): void
        +predict(X): prediction
    }
    
    Estimator --> "n" SGDRegressor : has
```

Sources: [FA/Q-Learning with Value Function Approximation Solution.ipynb:83-141]()

## Q-Learning with Function Approximation

The Q-learning algorithm with function approximation follows a similar structure to the tabular version, with key differences in how Q-values are stored and updated:

```mermaid
flowchart TB
    Start["Initialize Function Approximator"] --> Loop["For each episode:"]
    Loop --> Reset["Reset Environment"]
    Reset --> ActionSelection["Select Action (Epsilon-Greedy)"]
    ActionSelection --> Step["Take Action, Observe Reward, Next State"]
    Step --> ComputeTarget["Compute TD Target: 
    r + γ·max Q(s', a')"]
    ComputeTarget --> Update["Update Function Approximator 
    with (s, a, target)"]
    Update --> Terminal{"Terminal 
    State?"}
    Terminal -->|"No"| ActionSelection
    Terminal -->|"Yes"| EpisodeEnd["End of Episode"]
    EpisodeEnd --> Loop
```

The key difference from tabular Q-learning is in how the Q-values are updated. Instead of directly updating a lookup table, we use the function approximator to predict and update Q-values based on features of the state.

The update process is a semi-gradient update, where we compute a TD target and then update the function approximator to better predict this target:

1. Compute target: y = r + γ·max(Q(s', a'))
2. Update approximator: θ = θ + α(y - Q(s,a))∇Q(s,a)

Sources: [FA/Q-Learning with Value Function Approximation Solution.ipynb:144-257](), [FA/README.md:14-19]()

## Stabilization Techniques

Two important techniques for stabilizing learning with function approximation:

### Experience Replay

Store experiences as a dataset and apply random mini-batch updates:
1. Store (state, action, reward, next_state) tuples
2. Randomly sample batches for updates
3. Applies SGD to the dataset

This breaks correlation between consecutive samples and makes learning more like supervised learning.

### Fixed Targets

Temporarily fix the target network parameters when computing TD targets:
1. Keep a separate target network for computing TD targets
2. Update the target network periodically
3. Reduces moving target problem in bootstrapping

Sources: [FA/README.md:15-19]()

## Mountain Car Implementation

The implementation applies Q-learning with function approximation to the Mountain Car problem from OpenAI Gym.

### Mountain Car Environment

- **Goal**: Drive an underpowered car up a steep hill
- **State**: Position and velocity of the car
- **Actions**: Push left, no push, push right
- **Reward**: -1 per time step until goal reached

The challenge is that the car cannot directly climb the hill due to gravity - it must build momentum by oscillating in the valley.

### Implementation Details

The Mountain Car implementation includes:

1. Feature extraction using RBF features
2. Function approximation with linear models (SGDRegressor)
3. Q-learning with epsilon-greedy exploration
4. Semi-gradient updates for learning

Key code components:

- Feature extraction with RBF kernels and standardization
- Estimator class for Q-function approximation
- Q-learning algorithm with function approximation
- Epsilon-greedy policy based on approximated Q-values

Sources: [FA/Q-Learning with Value Function Approximation Solution.ipynb:1-304]()

## Function Approximation Pipeline

The full pipeline for Q-learning with function approximation:

```mermaid
flowchart TB
    S["State"] --> FE["Feature Extraction"]
    FE --> QFA["Q-Function Approximator"]
    QFA --> QV["Q-Values"]
    QV --> PS["Policy (e.g., Epsilon-Greedy)"]
    PS --> A["Action"]
    A --> ENV["Environment"]
    ENV --> R["Reward"]
    ENV --> NS["Next State"]
    R --> TD["TD Target Computation"]
    NS --> FE2["Feature Extraction"]
    FE2 --> QFA2["Q-Function Approximator"]
    QFA2 --> QV2["Next State Q-Values"]
    QV2 --> TD
    TD --> UP["Update Function Approximator"]
    UP --> QFA
```

Sources: [FA/Q-Learning with Value Function Approximation Solution.ipynb:83-257]()

## Implementation Example

The repository contains a complete implementation of Q-learning with function approximation applied to the Mountain Car problem. The key components are:

1. **Environment Setup**: Mountain Car from OpenAI Gym
2. **Feature Extraction**: StandardScaler + RBF features
3. **Function Approximator**: Collection of SGDRegressors (one per action)
4. **Learning Algorithm**: Q-Learning with function approximation

This implementation demonstrates how to effectively apply function approximation to reinforcement learning problems with continuous state spaces.

The implementation handles continuous states from the Mountain Car environment by transforming them into feature vectors using RBF kernels. These feature vectors are then used by linear models to approximate the Q-values for each action. The algorithm uses these approximated Q-values for both decision-making and learning.

Sources: [FA/Q-Learning with Value Function Approximation Solution.ipynb:1-304]()

## Further Considerations

### Continuous Action Spaces

Most value-based methods like Q-learning assume discrete action spaces, as they require finding the maximum Q-value over all actions. Handling continuous action spaces often requires different approaches:

- Policy gradient methods
- Actor-critic architectures
- Discretizing the action space (with limitations)

### Convergence Properties

Function approximation in reinforcement learning has fewer theoretical guarantees than tabular methods:

- Linear function approximation with certain conditions can converge
- Non-linear approximators (like neural networks) have almost no convergence guarantees
- In practice, techniques like experience replay and fixed targets help stabilize learning

### Average Reward Formulation

For non-episodic (continuing) tasks, discounting may not be appropriate. The average reward formulation provides an alternative approach:

- Instead of discounted returns, optimize average reward per time step
- More appropriate for continuing tasks without natural termination
- Requires different update rules than discounted formulations

Sources: [FA/README.md:14-20]()

---

# Page: Deep Q-Networks

# Deep Q-Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DQN/.gitignore](DQN/.gitignore)
- [DQN/Deep Q Learning Solution.ipynb](DQN/Deep Q Learning Solution.ipynb)
- [DQN/Deep Q Learning.ipynb](DQN/Deep Q Learning.ipynb)
- [DQN/Double DQN Solution.ipynb](DQN/Double DQN Solution.ipynb)
- [DQN/README.md](DQN/README.md)
- [DQN/dqn.py](DQN/dqn.py)

</details>



## Purpose and Scope

This document provides a comprehensive explanation of the Deep Q-Network (DQN) implementation within this reinforcement learning repository. It covers the architecture, training process, and key techniques that enable DQN to effectively learn to play Atari games. For information about Double DQN, which extends the basic DQN algorithm, see section [3.5.1](#3.5.1).

## Overview

Deep Q-Networks combine traditional Q-learning with deep neural networks to approximate the Q-function in environments with high-dimensional state spaces, such as Atari games. DQN overcomes the instability issues of using neural networks in reinforcement learning through two key innovations: experience replay and a target network.

Sources: [DQN/README.md:13-19]()

## System Architecture

### DQN Component Architecture

```mermaid
flowchart TB
    subgraph "DQN System Components"
        SP["StateProcessor"]
        QE["q_estimator (Estimator)"]
        TE["target_estimator (Estimator)"]
        RM["Replay Memory"]
        EP["Epsilon-Greedy Policy"]
    end

    subgraph "Environment"
        ENV["OpenAI Gym (Breakout-v0)"]
    end

    subgraph "Training Process"
        DQL["deep_q_learning function"]
    end

    ENV -- "RGB State (210x160x3)" --> SP
    SP -- "Processed State (84x84x4)" --> QE
    SP -- "Processed State (84x84x4)" --> DQL
    QE -- "Q-Values" --> EP
    EP -- "Action Selection" --> ENV
    ENV -- "Reward, Next State, Done" --> DQL
    DQL -- "Store Transitions" --> RM
    RM -- "Sample Minibatch" --> DQL
    DQL -- "Update Parameters" --> QE
    QE -- "Copy Parameters" --> TE
    TE -- "Target Q-Values" --> DQL
```

Sources: [DQN/dqn.py:21-44](), [DQN/dqn.py:46-148](), [DQN/dqn.py:194-385]()

### Neural Network Architecture

```mermaid
flowchart TB
    subgraph "Q-Network Architecture"
        direction TB
        INPUT["Input Layer (84x84x4)"] 
        CONV1["Conv Layer 1: 32 filters, 8x8, stride 4"] 
        CONV2["Conv Layer 2: 64 filters, 4x4, stride 2"] 
        CONV3["Conv Layer 3: 64 filters, 3x3, stride 1"] 
        FC1["Fully Connected: 512 units"] 
        OUTPUT["Output Layer: 4 units (actions)"]
        
        INPUT --> CONV1
        CONV1 --> CONV2
        CONV2 --> CONV3
        CONV3 --> FC1
        FC1 --> OUTPUT
    end
```

Sources: [DQN/dqn.py:81-92]()

## Core Components

### StateProcessor

The `StateProcessor` class transforms raw Atari RGB images into a format suitable for the neural network:

1. Converts RGB images to grayscale
2. Crops the image to focus on the game area
3. Resizes to 84x84 pixels
4. Stacks 4 consecutive frames to capture motion

```python
# Input: 210x160x3 RGB image
# Output: 84x84 grayscale image
```

Sources: [DQN/dqn.py:21-44]()

### Estimator (Q-Network)

The `Estimator` class implements the neural network that approximates the Q-function:

- Identical architecture used for both Q-Network and Target Network
- Convolutional layers process visual input
- Outputs Q-values for each possible action
- Loss function: Mean squared error between predicted Q-values and targets
- Optimizer: RMSProp with parameters from original DQN paper

| Component | Description |
|-----------|-------------|
| Input | 4 stacked 84x84 grayscale frames |
| Preprocessing | Normalization (divide by 255) |
| Convolutional Layers | 3 layers with ReLU activation |
| Fully Connected Layers | 512 units followed by output layer |
| Output | Q-values for each valid action (0-3) |
| Loss Function | Squared difference between predicted and target Q-values |
| Optimizer | RMSProp (learning rate=0.00025, decay=0.99) |

Sources: [DQN/dqn.py:46-148]()

### Experience Replay

The experience replay mechanism stores transitions (state, action, reward, next_state, done) in a replay memory buffer:

- Fixed-size buffer (default: 500,000 transitions)
- Random sampling of minibatches during training
- Breaks correlation between consecutive samples
- Improves data efficiency and stability

Sources: [DQN/dqn.py:242-242](), [DQN/dqn.py:341-345](), [DQN/dqn.py:352-366]()

### Target Network

A separate target network is used to compute TD targets:

- Identical architecture to Q-Network
- Parameters periodically copied from Q-Network
- Stabilizes training by keeping target values fixed between updates
- Default update frequency: every 10,000 steps

Sources: [DQN/dqn.py:150-169](), [DQN/dqn.py:325-327]()

## Training Process

### DQN Algorithm Flow

```mermaid
sequenceDiagram
    participant Agent
    participant Environment
    participant ReplayMemory
    participant QNetwork
    participant TargetNetwork
    
    Agent->>Environment: Initialize environment
    Agent->>ReplayMemory: Initialize replay memory
    Agent->>QNetwork: Initialize Q network
    Agent->>TargetNetwork: Initialize target network
    
    loop For each episode
        Environment->>Agent: Provide initial state s
        loop For each step t
            Agent->>QNetwork: Get Q-values Q(s,·;θ)
            Agent->>Agent: Select action a using ε-greedy policy
            Agent->>Environment: Execute action a
            Environment->>Agent: Return reward r, next state s'
            Agent->>ReplayMemory: Store transition (s,a,r,s',done)
            
            alt Every update step
                ReplayMemory->>Agent: Sample random minibatch
                Agent->>TargetNetwork: Compute target values (r + γ·max Q(s',a';θ⁻))
                Agent->>QNetwork: Update Q-network parameters θ
            end
            
            alt Every C steps
                Agent->>TargetNetwork: Update target network θ⁻ ← θ
            end
            
            Agent->>Agent: s ← s'
        end
    end
```

Sources: [DQN/dqn.py:194-385]()

### Epsilon-Greedy Exploration

The implementation uses an epsilon-greedy policy for action selection:

- Starts with high exploration (ε = 1.0)
- Gradually decreases to a minimum value (ε = 0.1)
- Linear decay over 500,000 steps

Sources: [DQN/dqn.py:172-191](), [DQN/dqn.py:269-269](), [DQN/dqn.py:334-339]()

### Training Loop Details

The main training loop in `deep_q_learning` function handles:

1. State preprocessing
2. Action selection using epsilon-greedy policy
3. Environment interaction
4. Storing transitions in replay memory
5. Sampling minibatches for training
6. Updating the Q-network
7. Periodically updating the target network
8. Checkpointing and logging statistics

Key hyperparameters:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| replay_memory_size | 500,000 | Maximum size of replay buffer |
| replay_memory_init_size | 50,000 | Initial random experiences to collect |
| update_target_estimator_every | 10,000 | Steps between target network updates |
| discount_factor | 0.99 | Reward discount factor (gamma) |
| epsilon_start | 1.0 | Initial exploration rate |
| epsilon_end | 0.1 | Final exploration rate |
| epsilon_decay_steps | 500,000 | Steps to decay epsilon over |
| batch_size | 32 | Training batch size |

Sources: [DQN/dqn.py:194-239](), [DQN/dqn.py:302-385](), [DQN/dqn.py:404-419]()

## Implementation Details

### State Preprocessing Pipeline

```mermaid
flowchart LR
    RAW["Raw RGB State
    (210x160x3)"] --> GRAY["Grayscale
    Conversion"]
    GRAY --> CROP["Crop to Game Area
    (remove score region)"]
    CROP --> RESIZE["Resize to 84x84"]
    RESIZE --> STACK["Stack 4 Frames
    (84x84x4)"]
```

Sources: [DQN/dqn.py:21-44](), [DQN/dqn.py:280-280]()

### Q-Network Update Mechanism

For each training update:

1. Sample random minibatch of transitions from replay memory
2. Compute TD targets using target network:
   - For non-terminal states: r + γ · max Q(s', a'; θ⁻)
   - For terminal states: r
3. Update Q-network by minimizing MSE loss between predicted Q-values and targets
4. Track loss and statistics for monitoring

Sources: [DQN/dqn.py:352-366](), [DQN/dqn.py:130-153]()

### Data Flow During Training

```mermaid
flowchart TD
    ATARI["Atari Environment
    (Breakout-v0)"] --> |"s: RGB (210x160x3)"| PREPROC["StateProcessor"]
    PREPROC --> |"Processed s (84x84)"| STACK["Frame Stacking (84x84x4)"]
    STACK --> QNET["Q-Network"]
    QNET --> |"Q(s,a) values"| POLICY["Epsilon-Greedy Policy"]
    POLICY --> |"action a"| ATARI
    ATARI --> |"reward r, next state s'"| TRANSITION["Transition (s,a,r,s',done)"]
    TRANSITION --> MEMORY["Replay Memory"]
    MEMORY --> |"minibatch"| TD["TD Target Calculation"]
    TD --> |"(s,a,target)"| TRAIN["Q-Network Training"]
    TNET["Target Network"] --> TD
    QNET --> |"Copy every 10,000 steps"| TNET
```

Sources: [DQN/dqn.py:312-370]()

## Performance and Usage

### Initialization and Main Loop

The implementation initializes the required components and runs the DQN algorithm:

```python
# Initialize networks and processor
q_estimator = Estimator(scope="q", summaries_dir=experiment_dir)
target_estimator = Estimator(scope="target_q")
state_processor = StateProcessor()

# Run DQN training
with tf.Session() as sess:
    sess.run(tf.global_variables_initializer())
    deep_q_learning(sess, env, q_estimator, target_estimator, state_processor, ...)
```

Sources: [DQN/dqn.py:397-402](), [DQN/dqn.py:404-419]()

### Monitoring and Visualization

The implementation includes features for monitoring training progress:

- TensorFlow summaries for visualization in TensorBoard
- Tracking of episode rewards and lengths
- Periodic video recording of agent performance
- Checkpoint saving for model persistence

Sources: [DQN/dqn.py:106-112](), [DQN/dqn.py:155-162](), [DQN/dqn.py:296-301](), [DQN/dqn.py:373-382]()

## Conclusion

The DQN implementation in this repository follows the architecture and techniques described in the original DeepMind paper. It successfully combines deep neural networks with Q-learning through experience replay and target networks to stabilize training. The implementation allows for training agents that can learn to play Atari games like Breakout directly from pixel inputs.

For an extension of this algorithm that addresses overestimation bias, see the Double DQN implementation in section [3.5.1](#3.5.1).

Sources: [DQN/README.md:13-19](), [DQN/Double DQN Solution.ipynb:427-433]()

---

# Page: Double DQN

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

# Page: Policy Gradient Methods

# Policy Gradient Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PolicyGradient/CliffWalk Actor Critic Solution.ipynb](PolicyGradient/CliffWalk Actor Critic Solution.ipynb)
- [PolicyGradient/CliffWalk REINFORCE with Baseline Solution.ipynb](PolicyGradient/CliffWalk REINFORCE with Baseline Solution.ipynb)
- [PolicyGradient/Continuous MountainCar Actor Critic Solution.ipynb](PolicyGradient/Continuous MountainCar Actor Critic Solution.ipynb)
- [PolicyGradient/README.md](PolicyGradient/README.md)

</details>



This page explains policy gradient methods in the reinforcement learning codebase. Policy gradient methods directly optimize the policy function rather than deriving a policy from a value function. This approach is particularly useful for continuous action spaces and stochastic environments.

For value-based methods like Q-learning and SARSA, see [Temporal Difference Learning](#3.3), and for function approximation methods, see [Function Approximation](#3.4).

## Introduction to Policy Gradient Methods

Policy gradient methods represent a fundamentally different approach compared to the value-based methods covered previously in this wiki. Instead of parameterizing the value function and performing greedy policy improvement, policy gradient methods directly parameterize the policy π(a|s;θ) and perform gradient descent to optimize the policy parameters θ.

The core idea is to adjust the policy parameters in the direction of greater expected reward, using gradient ascent on a policy score function J(θ).

```mermaid
graph TB
    classDef component fill:#f5f5f5,stroke:#333
    
    A["Policy Gradient Methods"] --> B["Policy Parameters θ"]
    A --> C["Policy Score Function J(θ)"]
    A --> D["Policy π(a|s;θ)"]
    
    B --> E["Update Rule: θ ← θ + α∇J(θ)"]
    C --> E
    D --> F["Sample Actions: a ~ π(·|s;θ)"]
    
    E --> G["Improved Policy"]
    F --> H["Environment Interaction"]
    
    H --> C
```

Sources: [PolicyGradient/README.md:15-20]()

### Key Advantages

1. **Direct policy optimization**: By directly parameterizing the policy, we can optimize it without maintaining a separate value function.
2. **Continuous action spaces**: Policy gradients naturally handle continuous action spaces by outputting distribution parameters.
3. **Stochastic policies**: They can learn stochastic policies, which can be important in some environments.
4. **Simpler representation**: Sometimes the policy can be easier to represent than the value function.

## Policy Gradient Theory

### Policy Score Function

Policy gradient methods aim to maximize a policy score function J(θ), which measures how good the policy is. Common choices include:
- Average reward per time step
- Average episode reward
- Discounted reward

### Policy Gradient Theorem

The most important theoretical result in policy gradient methods is the policy gradient theorem, which provides a way to compute the gradient of the policy score function:

```
∇J(θ) = E[∇log(π(s,a;θ)) · Q(s,a)]
```

This means we can update our policy by moving in the direction that increases the probability of actions that lead to higher returns.

```mermaid
graph LR
    classDef component fill:#f5f5f5,stroke:#333
    
    A["Policy Gradient Theorem"] --> B["∇J(θ) = E[∇log(π(s,a;θ)) · Q(s,a)]"]
    
    B --> C["Action Selection: a ~ π(·|s;θ)"]
    B --> D["Policy Update: θ ← θ + α∇log(π(s,a;θ)) · Q(s,a)"]
    
    C --> E["Environment Interaction"]
    E --> F["Receive Reward"]
    F --> D
```

Sources: [PolicyGradient/README.md:18-20]()

## REINFORCE Algorithm

REINFORCE (Monte Carlo Policy Gradient) is the most basic policy gradient algorithm. It uses complete episode returns as an estimate of Q(s,a).

### Algorithm Overview

1. Initialize policy parameters θ
2. For each episode:
   - Generate an episode s₀,a₀,r₁,...,sₙ₋₁,aₙ₋₁,rₙ following π(·|·;θ)
   - For each step t in the episode:
     - Calculate return Gₜ
     - Update policy parameters: θ ← θ + α∇log(π(aₜ|sₜ;θ)) · Gₜ

### REINFORCE with Baseline

The basic REINFORCE algorithm can suffer from high variance. Adding a baseline can help reduce variance without changing the expected gradient:

```
∇J(θ) = E[∇log(π(s,a;θ)) · (Q(s,a) - V(s))]
```

In practice, this is implemented by maintaining a separate value function approximator for V(s) and using the difference between the return and the value estimate as the advantage.

```mermaid
graph TB
    classDef component fill:#f5f5f5,stroke:#333
    
    A["REINFORCE with Baseline"] --> B["Policy Estimator π(a|s;θ)"]
    A --> C["Value Estimator V(s;w)"]
    
    B --> D["Sample Action: a ~ π(·|s;θ)"]
    D --> E["Environment Interaction"]
    E --> F["Observe Reward r and Next State s'"]
    
    F --> G["Calculate Return Gt"]
    G --> H["Calculate Advantage: A = Gt - V(s;w)"]
    C --> H
    
    H --> I["Update Policy: θ ← θ + α∇log(π(a|s;θ)) · A"]
    H --> J["Update Value Function: w ← w + β(Gt - V(s;w))∇V(s;w)"]
```

Sources: [PolicyGradient/README.md:21-22](), [PolicyGradient/CliffWalk REINFORCE with Baseline Solution.ipynb:139-207]()

### Implementation Details

In the repository, REINFORCE with baseline is implemented for discrete action spaces (CliffWalking environment). The key components are:

1. **PolicyEstimator**: Outputs action probabilities for discrete actions
   ```python
   def predict(self, state, sess=None):
       sess = sess or tf.get_default_session()
       return sess.run(self.action_probs, { self.state: state })
   ```

2. **ValueEstimator**: Predicts state values
   ```python
   def predict(self, state, sess=None):
       sess = sess or tf.get_default_session()
       return sess.run(self.value_estimate, { self.state: state })
   ```

3. **REINFORCE function**: The main algorithm implementation
   ```python
   def reinforce(env, estimator_policy, estimator_value, num_episodes, discount_factor=1.0):
       # Generate episodes
       # For each step in episode:
       #   Calculate return
       #   Calculate baseline/advantage
       #   Update policy and value functions
   ```

Sources: [PolicyGradient/CliffWalk REINFORCE with Baseline Solution.ipynb:48-207]()

## Actor-Critic Methods

Actor-Critic methods combine policy-based and value-based approaches. Instead of waiting until the end of an episode as in REINFORCE, Actor-Critic methods bootstrap at each step using value function estimates.

### Algorithm Overview

1. Initialize policy parameters θ and value function parameters w
2. For each episode:
   - Initialize state s
   - For each step t in the episode:
     - Select action a ~ π(·|s;θ)
     - Execute action a, observe reward r and next state s'
     - Calculate TD error: δ = r + γV(s';w) - V(s;w)
     - Update policy parameters: θ ← θ + α∇log(π(a|s;θ)) · δ
     - Update value parameters: w ← w + β·δ·∇V(s;w)
     - s ← s'

The TD error δ serves as an estimate of the advantage function A(s,a) = Q(s,a) - V(s).

```mermaid
graph TB
    classDef component fill:#f5f5f5,stroke:#333
    
    A["Actor-Critic Algorithm"] --> B["Actor (Policy Network) π(a|s;θ)"]
    A --> C["Critic (Value Network) V(s;w)"]
    
    B --> D["Sample Action: a ~ π(·|s;θ)"]
    D --> E["Environment Interaction"]
    E --> F["Observe Reward r and Next State s'"]
    
    F --> G["Calculate TD Error: δ = r + γV(s';w) - V(s;w)"]
    C --> G
    
    G --> H["Update Policy: θ ← θ + α∇log(π(a|s;θ)) · δ"]
    G --> I["Update Value Function: w ← w + βδ∇V(s;w)"]
    
    H --> B
    I --> C
```

Sources: [PolicyGradient/README.md:23-24]()

### Continuous Action Spaces

One of the significant advantages of policy gradient methods is their ability to handle continuous action spaces. The repository implements an Actor-Critic algorithm for the Continuous MountainCar environment.

In the continuous case, the policy network outputs parameters of a probability distribution (e.g., mean and standard deviation of a Gaussian distribution) rather than discrete action probabilities.

```mermaid
graph TB
    classDef component fill:#f5f5f5,stroke:#333
    
    A["Continuous Actor-Critic"] --> B["PolicyEstimator (Actor)"]
    A --> C["ValueEstimator (Critic)"]
    
    B --> D["Output Mean μ and Sigma σ of Normal Distribution"]
    D --> E["Sample Action: a ~ N(μ,σ)"]
    E --> F["Environment Interaction"]
    
    F --> G["Calculate TD Target: r + γV(s')"]
    C --> G
    G --> H["Calculate TD Error: δ = TD Target - V(s)"]
    
    H --> I["Update Policy with TD Error as Advantage"]
    H --> J["Update Value Function"]
```

Sources: [PolicyGradient/Continuous MountainCar Actor Critic Solution.ipynb:123-174, 228-296]()

### Implementation Details

For continuous action spaces, the policy network outputs the mean and standard deviation of a normal distribution:

```python
self.mu = tf.squeeze(self.mu)
self.sigma = tf.squeeze(self.sigma)
self.sigma = tf.nn.softplus(self.sigma) + 1e-5
self.normal_dist = tf.contrib.distributions.Normal(self.mu, self.sigma)
self.action = self.normal_dist._sample_n(1)
```

The loss function includes both the policy gradient loss and an entropy term to encourage exploration:

```python
self.loss = -self.normal_dist.log_prob(self.action) * self.target
self.loss -= 1e-1 * self.normal_dist.entropy()
```

The Actor-Critic algorithm then uses TD errors to update both networks:

```python
# Calculate TD Target
value_next = estimator_value.predict(next_state)
td_target = reward + discount_factor * value_next
td_error = td_target - estimator_value.predict(state)
            
# Update the value estimator
estimator_value.update(state, td_target)
            
# Update the policy estimator
# using the td error as our advantage estimate
estimator_policy.update(state, td_error, action)
```

Sources: [PolicyGradient/Continuous MountainCar Actor Critic Solution.ipynb:123-174, 228-296]()

## Advanced Policy Gradient Methods

The repository also mentions more advanced policy gradient methods, though full implementations may not be provided:

### Deterministic Policy Gradients (DPG)

Useful for high-dimensional continuous action spaces where stochastic policy gradients are expensive to compute. The idea is to update the policy in the direction of the gradient of the action-value function.

### Deep Deterministic Policy Gradients (DDPG)

Applies techniques from Deep Q-Networks to Deterministic Policy Gradients, combining the strengths of both approaches.

### Asynchronous Advantage Actor-Critic (A3C)

Instead of using an experience replay buffer as in DQN, A3C uses multiple agents on different threads to explore the state space and make decorrelated updates to the actor and critic networks.

Sources: [PolicyGradient/README.md:24-28]()

## Implementation Overview

### Core Components

1. **Policy Estimator**: Outputs action probabilities (discrete case) or distribution parameters (continuous case)
2. **Value Estimator**: Predicts state values
3. **REINFORCE/Actor-Critic algorithms**: Main implementation of the learning algorithms

### Code Structure

```mermaid
flowchart TD
    classDef component fill:#f5f5f5,stroke:#333
    
    A["Policy Gradient Methods"] --> B["REINFORCE with Baseline"]
    A --> C["Actor-Critic Methods"]
    
    B --> D["PolicyEstimator Class"]
    B --> E["ValueEstimator Class"]
    B --> F["reinforce() Function"]
    
    C --> G["PolicyEstimator Class"]
    C --> H["ValueEstimator Class"]
    C --> I["actor_critic() Function"]
    
    D --> J["predict() Method"]
    D --> K["update() Method"]
    
    E --> L["predict() Method"]
    E --> M["update() Method"]
    
    G --> N["Normal Distribution Parameters"]
    G --> O["Action Sampling"]
    
    I --> P["TD Error Calculation"]
    I --> Q["Policy and Value Updates"]
```

Sources: [PolicyGradient/CliffWalk REINFORCE with Baseline Solution.ipynb:48-207](), [PolicyGradient/Continuous MountainCar Actor Critic Solution.ipynb:123-296]()

## Conclusion

Policy Gradient Methods represent a powerful class of reinforcement learning algorithms that directly optimize the policy function. They have several advantages over value-based methods, particularly for continuous action spaces and stochastic environments.

The key implementations in this repository include:
1. REINFORCE with Baseline for discrete action spaces (CliffWalking environment)
2. Actor-Critic for continuous action spaces (MountainCar environment)

These implementations demonstrate the core concepts of policy gradient methods and provide a foundation for understanding more advanced algorithms like DDPG and A3C.

---

# Page: Actor-Critic Methods

# Actor-Critic Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PolicyGradient/CliffWalk Actor Critic Solution.ipynb](PolicyGradient/CliffWalk Actor Critic Solution.ipynb)
- [PolicyGradient/CliffWalk REINFORCE with Baseline Solution.ipynb](PolicyGradient/CliffWalk REINFORCE with Baseline Solution.ipynb)
- [PolicyGradient/Continuous MountainCar Actor Critic Solution.ipynb](PolicyGradient/Continuous MountainCar Actor Critic Solution.ipynb)
- [PolicyGradient/README.md](PolicyGradient/README.md)

</details>



This page explains Actor-Critic (AC) methods as implemented in this reinforcement learning repository. Actor-Critic algorithms combine the advantages of both policy-based and value-based methods by simultaneously learning an action-selection policy (the actor) and a value function (the critic). This document covers both discrete and continuous action space implementations.

For information about general Policy Gradient methods, see [Policy Gradient Methods](#3.6), and for the advanced A3C implementation, see [Asynchronous Advantage Actor-Critic (A3C)](#3.6.2).

## Overview of Actor-Critic Methods

Actor-Critic methods belong to the family of policy gradient algorithms, but enhance them by incorporating a value function approximator (the critic) that helps evaluate the quality of actions selected by the policy (the actor). This approach reduces variance in policy updates while maintaining reasonable bias, resulting in more stable learning.

```mermaid
graph TD
    A["Policy Gradient Methods"] --> B["REINFORCE"]
    A --> C["Actor-Critic Methods"]
    C --> D["AC for Discrete Actions"]
    C --> E["AC for Continuous Actions"]
    C --> F["Asynchronous Advantage Actor-Critic (A3C)"]
    
    classDef default stroke:#333,stroke-width:1px
```

**Actor-Critic Architecture and Workflow**

Sources: [PolicyGradient/README.md:15-28](), [PolicyGradient/Continuous MountainCar Actor Critic Solution.ipynb:123-217](), [PolicyGradient/CliffWalk Actor Critic Solution.ipynb:47-129]()

## Core Components

Actor-Critic algorithms consist of two main components:

1. **Actor**: Learns a policy π(a|s) that maps states to actions or action probabilities
2. **Critic**: Evaluates the actor's policy by learning a value function V(s) or action-value function Q(s,a)

```mermaid
graph TB
    subgraph "Actor-Critic Architecture"
        E["Environment"] --> S["State s"]
        S --> A["Actor π(a|s)"]
        S --> C["Critic V(s)"]
        A --> AC["Action a"]
        AC --> E
        E --> R["Reward r"]
        R --> C
        R --> TD["TD-Error δ = r + γV(s') - V(s)"]
        C --> TD
        TD --> A
    end
    
    classDef default stroke:#333,stroke-width:1px
```

### Advantage Estimation

A key concept in Actor-Critic methods is the advantage function, which measures how much better an action is compared to the average action in a state:

A(s,a) = Q(s,a) - V(s)

In practice, the TD-error is often used as an unbiased sample of the advantage function:

δ = r + γV(s') - V(s)

This TD-error is used to update both the actor and critic networks.

Sources: [PolicyGradient/README.md:20-24](), [PolicyGradient/Continuous MountainCar Actor Critic Solution.ipynb:274-284]()

## Implementation for Discrete Action Spaces

The implementation for discrete action spaces uses tabular or neural network function approximators to represent both the policy and value functions.

```mermaid
graph TB
    subgraph "Discrete Action Space Implementation"
        S["State s"] --> PE["PolicyEstimator\nOutputs: Action Probabilities"]
        S --> VE["ValueEstimator\nOutputs: State Value V(s)"]
        PE --> A["Action a ~ π(a|s)"]
        A --> E["Environment"]
        E --> R["Reward r"]
        E --> NS["Next State s'"]
        NS --> VE2["Value V(s')"]
        R --> TD["TD-Error\nδ = r + γV(s') - V(s)"]
        VE --> TD
        VE2 --> TD
        TD --> VU["Value Update\nTarget = r + γV(s')"]
        TD --> PU["Policy Update\nUsing TD-Error as Advantage"]
    end
    
    classDef default stroke:#333,stroke-width:1px
```

### Policy Estimator

The `PolicyEstimator` class implements a policy network that outputs action probabilities given a state:

```python
class PolicyEstimator():
    def __init__(self, learning_rate=0.01, scope="policy_estimator"):
        # Build a neural network that takes a state and outputs action probabilities
        # Define loss function and training operation
        
    def predict(self, state, sess=None):
        # Return action probabilities for a state
        
    def update(self, state, target, action, sess=None):
        # Update policy network with TD-error as advantage
```

### Value Estimator

The `ValueEstimator` class implements a value network that estimates the state-value function:

```python
class ValueEstimator():
    def __init__(self, learning_rate=0.1, scope="value_estimator"):
        # Build a neural network that takes a state and outputs value estimate
        # Define loss function and training operation
        
    def predict(self, state, sess=None):
        # Return value estimate for a state
        
    def update(self, state, target, sess=None):
        # Update value network with TD target
```

### The Actor-Critic Algorithm

The main algorithm ties together the policy and value estimators:

```python
def actor_critic(env, estimator_policy, estimator_value, num_episodes, discount_factor=1.0):
    for i_episode in range(num_episodes):
        state = env.reset()
        
        for t in itertools.count():
            # Take a step
            action = estimator_policy.predict(state)
            next_state, reward, done, _ = env.step(action)
            
            # Calculate TD Target and TD Error
            value_next = estimator_value.predict(next_state)
            td_target = reward + discount_factor * value_next
            td_error = td_target - estimator_value.predict(state)
            
            # Update the value estimator
            estimator_value.update(state, td_target)
            
            # Update the policy estimator
            # using the td error as our advantage estimate
            estimator_policy.update(state, td_error, action)
            
            if done:
                break
                
            state = next_state
```

Sources: [PolicyGradient/CliffWalk Actor Critic Solution.ipynb:47-129](), [PolicyGradient/CliffWalk Actor Critic Solution.ipynb:139-207]()

## Implementation for Continuous Action Spaces

For continuous action spaces, the policy network outputs parameters of a probability distribution (typically a Gaussian) over actions rather than discrete probabilities.

```mermaid
graph TB
    subgraph "Continuous Action Space Implementation"
        S["State s"] --> F["Feature Extraction\nRBF Featurization"]
        F --> PE["PolicyEstimator\nOutputs: μ and σ for Normal Distribution"]
        F --> VE["ValueEstimator\nOutputs: State Value V(s)"]
        PE --> ND["Normal Distribution\nN(μ, σ)"]
        ND --> A["Action a ~ N(μ, σ)"]
        A --> E["Environment"]
        E --> R["Reward r"]
        E --> NS["Next State s'"]
        NS --> VE2["Value V(s')"]
        R --> TD["TD-Error\nδ = r + γV(s') - V(s)"]
        VE --> TD
        VE2 --> TD
        TD --> VU["Value Update\nTarget = r + γV(s')"]
        TD --> PU["Policy Update\nUsing TD-Error as Advantage"]
    end
    
    classDef default stroke:#333,stroke-width:1px
```

### Feature Extraction

For complex continuous state spaces like MountainCar, the implementation uses Radial Basis Function (RBF) kernels to transform the raw state into feature vectors:

```python
# Feature extraction
observation_examples = np.array([env.observation_space.sample() for x in range(10000)])
scaler = sklearn.preprocessing.StandardScaler()
featurizer = sklearn.pipeline.FeatureUnion([
    ("rbf1", RBFSampler(gamma=5.0, n_components=100)),
    ("rbf2", RBFSampler(gamma=2.0, n_components=100)),
    ("rbf3", RBFSampler(gamma=1.0, n_components=100)),
    ("rbf4", RBFSampler(gamma=0.5, n_components=100))
])
```

### Policy Estimator for Continuous Actions

The policy estimator for continuous actions outputs the mean (μ) and standard deviation (σ) of a normal distribution:

```python
class PolicyEstimator():
    def __init__(self, learning_rate=0.01, scope="policy_estimator"):
        # Build networks for the mean (μ) and standard deviation (σ)
        self.mu = tf.contrib.layers.fully_connected(
            inputs=tf.expand_dims(self.state, 0),
            num_outputs=1,
            activation_fn=None)
        self.sigma = tf.contrib.layers.fully_connected(
            inputs=tf.expand_dims(self.state, 0),
            num_outputs=1,
            activation_fn=None)
        self.sigma = tf.nn.softplus(self.sigma) + 1e-5
        self.normal_dist = tf.contrib.distributions.Normal(self.mu, self.sigma)
        self.action = self.normal_dist._sample_n(1)
        
        # Loss and training op
        self.loss = -self.normal_dist.log_prob(self.action) * self.target
        # Add cross entropy cost to encourage exploration
        self.loss -= 1e-1 * self.normal_dist.entropy()
```

### Actor-Critic Algorithm

The actor-critic algorithm for continuous action spaces follows the same pattern as for discrete spaces, but with continuous actions sampled from the normal distribution:

```python
def actor_critic(env, estimator_policy, estimator_value, num_episodes, discount_factor=1.0):
    for i_episode in range(num_episodes):
        state = env.reset()
        
        for t in itertools.count():
            # Take a step with continuous action
            action = estimator_policy.predict(state)
            next_state, reward, done, _ = env.step(action)
            
            # Calculate TD Target and TD Error
            value_next = estimator_value.predict(next_state)
            td_target = reward + discount_factor * value_next
            td_error = td_target - estimator_value.predict(state)
            
            # Update the value estimator
            estimator_value.update(state, td_target)
            
            # Update the policy estimator using td error as advantage
            estimator_policy.update(state, td_error, action)
            
            if done:
                break
                
            state = next_state
```

Sources: [PolicyGradient/Continuous MountainCar Actor Critic Solution.ipynb:81-95](), [PolicyGradient/Continuous MountainCar Actor Critic Solution.ipynb:123-217](), [PolicyGradient/Continuous MountainCar Actor Critic Solution.ipynb:228-296]()

## Comparison with Other Methods

Actor-Critic methods combine the strengths of both policy-based and value-based approaches:

| Method | Characteristics | Advantages | Disadvantages |
|--------|----------------|------------|---------------|
| **Pure Policy Gradient (REINFORCE)** | Uses Monte Carlo returns to update policy | No bias in policy gradient estimates | High variance, sample inefficient |
| **Value-based (Q-Learning)** | Learns state-action values | More sample efficient | Cannot handle continuous action spaces directly |
| **Actor-Critic** | Learns both policy and value function | Reduces variance while maintaining reasonable bias, handles continuous actions | More complex to implement |
| **A3C** | Asynchronous version of Actor-Critic | Parallel training, more stable | Requires multiple workers/threads |

### Key Advantages of Actor-Critic Methods

1. **Reduced Variance**: By using TD learning instead of Monte Carlo returns, variance in updates is reduced
2. **Online Updates**: Can update after each step rather than waiting for episode completion
3. **Continuous Actions**: Natural extension to continuous action spaces
4. **Sample Efficiency**: Generally more sample efficient than pure policy gradient methods

Sources: [PolicyGradient/README.md:15-28]()

## Implementation Details

Both discrete and continuous implementations use TensorFlow for building the neural networks. The key differences are:

1. **Output Representation**:
   - Discrete: Action probabilities through softmax
   - Continuous: Mean and standard deviation of a normal distribution

2. **Action Selection**:
   - Discrete: Sample from categorical distribution
   - Continuous: Sample from normal distribution

3. **Loss Function**:
   - Discrete: -log(π(a|s)) * advantage
   - Continuous: -log_prob(action) * advantage, with added entropy term

4. **Environment**:
   - Discrete: CliffWalking (grid world)
   - Continuous: MountainCar-Continuous

Sources: [PolicyGradient/CliffWalk Actor Critic Solution.ipynb:47-86](), [PolicyGradient/Continuous MountainCar Actor Critic Solution.ipynb:123-172]()

## Code Integration Diagram

The following diagram shows how the Actor-Critic implementation integrates with the broader reinforcement learning framework in this repository:

```mermaid
graph TD
    subgraph "Repository Structure"
        RL["Reinforcement Learning Repository"]
        RL --> PG["PolicyGradient Package"]
        PG --> REINF["REINFORCE Implementation"]
        PG --> AC["Actor-Critic Implementation"]
        AC --> DAC["Discrete Action\nCliffWalk Actor Critic"]
        AC --> CAC["Continuous Action\nMountainCar Actor Critic"]
        PG --> A3C["A3C Implementation"]
    end
    
    subgraph "Actor-Critic Components"
        ACModule["Actor-Critic Implementation"]
        ACModule --> PE["PolicyEstimator Class"]
        ACModule --> VE["ValueEstimator Class"]
        ACModule --> ACFunc["actor_critic() Function"]
        PE --> PRED_P["predict() Method"]
        PE --> UPD_P["update() Method"]
        VE --> PRED_V["predict() Method"]
        VE --> UPD_V["update() Method"]
        ACFunc --> LOOP_E["Episode Loop"]
        LOOP_E --> LOOP_S["Step Loop"]
        LOOP_S --> PRED_A["Predict Action"]
        LOOP_S --> CALC_TD["Calculate TD-Error"]
        LOOP_S --> UPD_V_CALL["Update Value"]
        LOOP_S --> UPD_P_CALL["Update Policy"]
    end
    
    DAC --> ACModule
    CAC --> ACModule
    
    classDef default stroke:#333,stroke-width:1px
```

Sources: [PolicyGradient/README.md:3-27](), [PolicyGradient/CliffWalk Actor Critic Solution.ipynb:47-207](), [PolicyGradient/Continuous MountainCar Actor Critic Solution.ipynb:123-296]()

## Summary

Actor-Critic methods represent a powerful hybrid approach in reinforcement learning by combining policy-based and value-based learning. The implementation in this repository provides examples for both discrete action spaces (CliffWalk environment) and continuous action spaces (MountainCar-Continuous environment). 

The key innovation of Actor-Critic methods is using the critic (value function) to provide a more informed baseline for policy updates, which helps reduce variance in the learning process while still allowing direct policy optimization. This approach forms the foundation for more advanced algorithms like A3C, which builds on these concepts by adding parallel training of multiple actor-critic agents.

Sources: [PolicyGradient/README.md:15-28](), [PolicyGradient/CliffWalk Actor Critic Solution.ipynb](), [PolicyGradient/Continuous MountainCar Actor Critic Solution.ipynb]()

---

# Page: Asynchronous Advantage Actor-Critic (A3C)

# Asynchronous Advantage Actor-Critic (A3C)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PolicyGradient/a3c/README.md](PolicyGradient/a3c/README.md)
- [PolicyGradient/a3c/estimators.py](PolicyGradient/a3c/estimators.py)
- [PolicyGradient/a3c/policy_monitor.py](PolicyGradient/a3c/policy_monitor.py)
- [PolicyGradient/a3c/train.py](PolicyGradient/a3c/train.py)
- [PolicyGradient/a3c/worker.py](PolicyGradient/a3c/worker.py)

</details>



This document provides a technical overview of the Asynchronous Advantage Actor-Critic (A3C) implementation in the reinforcement learning repository. A3C is an advanced policy gradient method that uses multiple parallel actors to efficiently update a shared policy network. For more basic policy gradient methods, see [Actor-Critic Methods](#3.6.1).

## Overview of A3C

A3C is a policy gradient algorithm introduced by DeepMind in 2016 that addresses two major challenges in deep reinforcement learning: training efficiency and stability. It achieves this by:

1. Running multiple parallel agent instances (workers) that interact with their own copies of the environment
2. Using workers to asynchronously update a global policy network
3. Calculating advantage values to reduce variance in policy updates
4. Employing a shared neural network architecture with separate policy and value outputs

The asynchronous nature of the algorithm eliminates the need for experience replay, making it more memory-efficient than Deep Q-Networks while providing more stable training.

```mermaid
flowchart TD
    subgraph "A3C Architecture"
        GlobalNetworks["Global Networks"] --> Worker1["Worker 1"]
        GlobalNetworks --> Worker2["Worker 2"]
        GlobalNetworks --> WorkerN["Worker N..."]
        
        Worker1 -->|"Update"| GlobalNetworks
        Worker2 -->|"Update"| GlobalNetworks
        WorkerN -->|"Update"| GlobalNetworks
        
        subgraph "Worker Components"
            LocalPolicyNet["Local Policy Network"]
            LocalValueNet["Local Value Network"]
            Environment["Environment"]
        end
        
        GlobalNetworks -->|"Copy Parameters"| LocalPolicyNet & LocalValueNet
        LocalPolicyNet -->|"Select Actions"| Environment
        Environment -->|"States, Rewards"| LocalPolicyNet & LocalValueNet
    end
```

Sources: [PolicyGradient/a3c/README.md](), [PolicyGradient/a3c/train.py:73-103](), [PolicyGradient/a3c/worker.py:53-66]()

## Implementation Components

The A3C implementation consists of several key components:

1. **Estimators (Neural Networks)**: Policy and value function approximators
2. **Workers**: Parallel actors that collect experience and update the global networks
3. **Training Coordinator**: Manages worker threads and global step counting
4. **Policy Monitor**: Evaluates the current policy periodically

```mermaid
classDiagram
    class PolicyEstimator {
        +states
        +targets
        +actions
        +logits
        +probs
        +entropy
        +losses
        +loss
        +train_op
    }
    
    class ValueEstimator {
        +states
        +targets
        +logits
        +losses
        +loss
        +train_op
    }
    
    class Worker {
        +name
        +env
        +policy_net
        +value_net
        +global_counter
        +run(sess, coord, t_max)
        +run_n_steps(n, sess)
        +update(transitions, sess)
    }
    
    class PolicyMonitor {
        +env
        +policy_net
        +eval_once(sess)
        +continuous_eval(eval_every, sess, coord)
    }
    
    Worker --> PolicyEstimator: has local
    Worker --> ValueEstimator: has local
    Worker ..> "Global PolicyEstimator": updates
    Worker ..> "Global ValueEstimator": updates
    PolicyMonitor ..> "Global PolicyEstimator": evaluates
```

Sources: [PolicyGradient/a3c/estimators.py:36-107](), [PolicyGradient/a3c/estimators.py:109-171](), [PolicyGradient/a3c/worker.py:53-94](), [PolicyGradient/a3c/policy_monitor.py:25-43]()

## Neural Network Architecture

The implementation uses a convolutional neural network architecture suitable for processing Atari game frames:

```mermaid
flowchart TD
    Input["Input State\n(84x84x4)"] --> Normalize["Normalize\n(Divide by 255)"]
    Normalize --> SharedNetwork["Shared Network"]
    
    subgraph "SharedNetwork"
        Conv1["Conv1\n16 filters, 8x8, stride 4\nReLU"] --> 
        Conv2["Conv2\n32 filters, 4x4, stride 2\nReLU"] --> 
        FC["Fully Connected\n256 units\nReLU"]
    end
    
    SharedNetwork --> PolicyHead["Policy Head\nFully Connected Layer\nOutputs: num_actions"]
    SharedNetwork --> ValueHead["Value Head\nFully Connected Layer\nOutputs: 1"]
    
    PolicyHead --> SoftmaxOutput["Softmax\nAction Probabilities"]
    ValueHead --> ValueOutput["State Value"]
```

Sources: [PolicyGradient/a3c/estimators.py:4-34](), [PolicyGradient/a3c/estimators.py:36-107](), [PolicyGradient/a3c/estimators.py:109-171]()

## Key Classes and Functions

### PolicyEstimator

The `PolicyEstimator` class approximates the policy function by providing action probabilities for a given state.

Key components:
- Input: Game state (84x84x4 frames)
- Output: Probability distribution over valid actions
- Loss: Policy gradient loss with entropy regularization
- Optimizer: RMSProp (learning rate: 0.00025)

```
PolicyEstimator(num_outputs, reuse=False, trainable=True)
```

Sources: [PolicyGradient/a3c/estimators.py:36-107]()

### ValueEstimator

The `ValueEstimator` class approximates the value function for a given state.

Key components:
- Input: Game state (84x84x4 frames)
- Output: Estimated state value
- Loss: Mean squared error between predicted and target values
- Optimizer: RMSProp (learning rate: 0.00025)

```
ValueEstimator(reuse=False, trainable=True)
```

Sources: [PolicyGradient/a3c/estimators.py:109-171]()

### Worker

The `Worker` class represents an A3C worker thread that runs episodes locally and updates the global shared networks.

Key functions:
- `run`: Main worker loop that collects experience and updates global networks
- `run_n_steps`: Runs n steps in the environment, collecting transitions
- `update`: Updates global policy and value networks using collected experience

```
Worker(name, env, policy_net, value_net, global_counter, discount_factor=0.99, summary_writer=None, max_global_steps=None)
```

Sources: [PolicyGradient/a3c/worker.py:53-94](), [PolicyGradient/a3c/worker.py:95-117](), [PolicyGradient/a3c/worker.py:128-153](), [PolicyGradient/a3c/worker.py:155-209]()

## Training Process

The training process involves multiple workers operating in parallel, each with its own environment instance:

```mermaid
sequenceDiagram
    participant Worker
    participant LocalNets as "Local Policy/Value Nets"
    participant GlobalNets as "Global Policy/Value Nets"
    participant Env as "Environment"
    
    loop Until max_global_steps
        Worker->>GlobalNets: Copy parameters to local nets
        
        loop t_max steps or until episode ends
            Worker->>LocalNets: Get action probabilities
            Worker->>Env: Take action
            Env->>Worker: Return next_state, reward, done
            Worker->>Worker: Store transition
        end
        
        Worker->>Worker: Calculate advantages and value targets
        Worker->>GlobalNets: Apply gradients to update global nets
    end
```

The main training flow:

1. Create global policy and value networks
2. Create multiple worker threads, each with its own environment and local networks
3. Workers collect experience for `t_max` steps (or until episode end)
4. Calculate advantages and value targets for each transition
5. Update global networks with computed gradients
6. Repeat until reaching `max_global_steps`

Sources: [PolicyGradient/a3c/train.py:71-139](), [PolicyGradient/a3c/worker.py:95-117](), [PolicyGradient/a3c/worker.py:155-209]()

## Advantage Calculation and Network Updates

The A3C algorithm uses advantage estimation to reduce variance in policy updates:

1. Collect transitions (state, action, reward, next_state, done) for n steps
2. Bootstrap the value from the last state if the episode is not done
3. Calculate discounted returns (R) for each state
4. Compute advantage A = R - V(s) for each state
5. Update the policy network to maximize action probability weighted by advantage
6. Update the value network to minimize the squared error between predicted values and returns

This implementation adds entropy regularization (0.01 * entropy) to encourage exploration.

Sources: [PolicyGradient/a3c/worker.py:155-209]()

## Specific Implementation Details

### Parameter Sharing and Synchronization

The implementation uses a parameter sharing mechanism between global and local networks:

- Global networks maintain the true parameters updated by all workers
- Each worker has local policy and value networks that are copied from global networks
- Local networks collect gradients based on experience
- These gradients are applied to the global networks asynchronously
- Parameter copying is done at the beginning of each iteration

```python
# Create copy operations (from worker.py)
self.copy_params_op = make_copy_params_op(
  tf.contrib.slim.get_variables(scope="global", collection=tf.GraphKeys.TRAINABLE_VARIABLES),
  tf.contrib.slim.get_variables(scope=self.name+'/', collection=tf.GraphKeys.TRAINABLE_VARIABLES))

# Create training operations
self.vnet_train_op = make_train_op(self.value_net, self.global_value_net)
self.pnet_train_op = make_train_op(self.policy_net, self.global_policy_net)
```

Sources: [PolicyGradient/a3c/worker.py:86-91](), [PolicyGradient/a3c/worker.py:24-38](), [PolicyGradient/a3c/worker.py:39-50]()

### Parallelism Management

The implementation uses TensorFlow's threading mechanism for parallelism:

- A coordinator manages all worker threads
- The number of worker threads is set to the number of CPU cores by default
- Each worker operates independently on its own copy of the environment
- The global networks are placed on the CPU to allow easy sharing

```python
# Set the number of workers
NUM_WORKERS = multiprocessing.cpu_count()
if FLAGS.parallelism:
  NUM_WORKERS = FLAGS.parallelism

# Create worker threads
worker_threads = []
for worker in workers:
  worker_fn = lambda worker=worker: worker.run(sess, coord, FLAGS.t_max)
  t = threading.Thread(target=worker_fn)
  t.start()
  worker_threads.append(t)
```

Sources: [PolicyGradient/a3c/train.py:54-57](), [PolicyGradient/a3c/train.py:125-135]()

## Policy Evaluation

The implementation includes a `PolicyMonitor` that periodically evaluates the current policy:

- Runs complete episodes using the current policy
- Records total reward and episode length
- Saves these metrics to TensorBoard
- Optionally saves checkpoint files
- Creates videos of evaluation episodes

This allows tracking the learning progress over time.

Sources: [PolicyGradient/a3c/train.py:109-113](), [PolicyGradient/a3c/train.py:134-135](), [PolicyGradient/a3c/policy_monitor.py:67-98](), [PolicyGradient/a3c/policy_monitor.py:100-110]()

## Running the A3C Implementation

The implementation can be run with the following command:

```bash
./train.py --model_dir /tmp/a3c --env Breakout-v0 --t_max 5 --eval_every 300 --parallelism 8
```

Key parameters:
- `model_dir`: Directory to write TensorBoard summaries and videos
- `env`: Name of the Gym Atari environment
- `t_max`: Number of steps before performing a network update
- `eval_every`: Evaluate the policy every N seconds
- `parallelism`: Number of worker threads to run

Progress can be monitored using TensorBoard:

```bash
tensorboard --logdir=/tmp/a3c
```

Sources: [PolicyGradient/a3c/README.md:3-13](), [PolicyGradient/a3c/train.py:27-33]()

## Summary

The A3C implementation in this repository follows the architecture outlined in the original paper, with several key components:

1. Shared convolutional neural network for state processing
2. Separate policy and value function outputs
3. Multiple asynchronous worker threads collecting experience
4. Advantage calculation for variance reduction
5. Entropy regularization for exploration
6. Policy evaluation for monitoring progress

The implementation demonstrates how parallelism can be used to accelerate and stabilize reinforcement learning by removing the need for experience replay and allowing multiple agents to explore different parts of the environment simultaneously.

---

# Page: Environments

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DQN/Breakout Playground.ipynb](DQN/Breakout Playground.ipynb)
- [MC/Blackjack Playground.ipynb](MC/Blackjack Playground.ipynb)
- [README.md](README.md)
- [lib/atari/helpers.py](lib/atari/helpers.py)
- [lib/atari/state_processor.py](lib/atari/state_processor.py)
- [lib/envs/blackjack.py](lib/envs/blackjack.py)
- [lib/envs/discrete.py](lib/envs/discrete.py)
- [lib/envs/gridworld.py](lib/envs/gridworld.py)

</details>



This page provides a technical overview of the reinforcement learning environments used throughout the repository. Environments define the problem space for RL algorithms, specifying states, actions, transition dynamics, and rewards. For information about the algorithms that use these environments, see [Algorithms](#3).

## Environment Interface

All environments in this repository follow the OpenAI Gym interface, which provides a standardized way for agents to interact with environments. This interface consists of several key methods and properties:

```mermaid
flowchart TD
    subgraph "Environment Interface"
        RESET["env.reset()"] -->|"returns"| STATE["Initial State"]
        STATE -->|"input to"| AGENT["Agent Policy"]
        AGENT -->|"selects"| ACTION["Action"]
        ACTION -->|"input to"| STEP["env.step(action)"]
        STEP -->|"returns"| NEXT["State, Reward, Done, Info"]
        NEXT -->|"updates"| AGENT
        RENDER["env.render()"] -->|"visualizes"| ENV["Current Environment State"]
    end
```

Key components:
- `reset()`: Initializes the environment and returns the initial state
- `step(action)`: Takes an action and returns (next_state, reward, done, info)
- `render()`: Creates a visual representation of the current state
- `observation_space`: Defines the structure of observations/states
- `action_space`: Defines the structure of possible actions

Sources: [README.md:10-10]()

## Discrete Environments

The repository includes a base class for environments with discrete state and action spaces in `lib/envs/discrete.py`.

```mermaid
flowchart TD
    subgraph "DiscreteEnv Class"
        INIT["__init__(nS, nA, P, isd)"] --> SEED["seed()"]
        SEED --> RESET["reset()"]
        RESET --> STEP["step(a)"]
    end
    
    subgraph "Key Properties"
        NS["nS: number of states"]
        NA["nA: number of actions"]
        P["P: transition probabilities"]
        ISD["isd: initial state distribution"]
    end
    
    NS --> INIT
    NA --> INIT
    P --> INIT
    ISD --> INIT
```

The `DiscreteEnv` class implements:
- `P[s][a]`: A nested dictionary where `P[s][a]` contains a list of tuples `(probability, nextstate, reward, done)`
- `isd`: Initial state distribution as a vector of probabilities
- Methods for sampling from distributions and transitioning between states

Sources: [lib/envs/discrete.py:1-51]()

## GridWorld Environment

GridWorld is a classic tabular environment from Sutton's RL book where an agent navigates a grid to reach a terminal state.

```mermaid
flowchart TD
    subgraph "GridworldEnv Class Structure"
        INIT["__init__(shape=[4,4])"] -->|"initializes"| P["P[s][a] transition matrix"]
        INIT -->|"initializes"| ISD["isd (initial state distribution)"]
        RENDER["_render(mode='human')"] -->|"displays"| GRID["Grid visualization"]
    end
    
    subgraph "Grid Rendering Example"
        T1["T (Terminal)"] --- O1["o (Empty)"]
        O1 --- O2["o (Empty)"]
        O2 --- X["x (Agent)"]
        X --- O3["o (Empty)"]
        O3 --- T2["T (Terminal)"]
    end
    
    subgraph "Action Constants"
        UP["UP = 0"]
        RIGHT["RIGHT = 1"]
        DOWN["DOWN = 2"]
        LEFT["LEFT = 3"]
    end
    
    DiscreteEnv -->|"parent class"| GridworldEnv
```

Key features:
- Configurable grid dimensions (default 4x4)
- Two terminal states at the top-left and bottom-right corners
- Actions in four directions (UP, RIGHT, DOWN, LEFT)
- Reward of -1 for each step until reaching a terminal state
- Actions that would move off the grid leave the agent in place
- Used primarily for demonstrating Dynamic Programming algorithms that require a known model

Sources: [lib/envs/gridworld.py:12-126]()

## Blackjack Environment

The Blackjack environment simulates the card game blackjack, based on Example 5.1 from Sutton & Barto's book.

```mermaid
flowchart TD
    subgraph "BlackjackEnv Class Structure"
        INIT["__init__(natural=False)"] -->|"defines"| SPACES["observation_space & action_space"]
        STEP["_step(action)"] -->|"processes"| HIT["hit: add card to player"]
        STEP -->|"processes"| STICK["stick: play out dealer's hand"]
        GETOBS["_get_obs()"] -->|"returns"| TUPLE["(player_sum, dealer_card, usable_ace)"]
        RESET["_reset()"] -->|"initializes"| DEAL["player & dealer hands"]
    end
    
    subgraph "Helper Functions"
        DRAWCARD["draw_card(np_random)"] -->|"returns"| CARD["random card (1-10)"]
        SUMHAND["sum_hand(hand)"] -->|"calculates"| TOTAL["hand total (with ace rules)"]
        ISBUST["is_bust(hand)"] -->|"checks if"| OVER["sum > 21"]
    end
    
    subgraph "Actions"
        STICK["STICK = 0"]
        HIT["HIT = 1"]
    end
    
    gym.Env -->|"parent class"| BlackjackEnv
```

Key features:
- Infinite deck (cards drawn with replacement)
- State represented as (player sum, dealer showing card, usable ace flag)
- Two actions: hit (draw a card) or stick (end turn)
- Rewards: +1 for winning, 0 for draw, -1 for losing
- Optional 1.5x reward for natural blackjack
- Used primarily for demonstrating Monte Carlo methods

Sources: [lib/envs/blackjack.py:1-122](), [MC/Blackjack Playground.ipynb:1-218]()

## Atari Environments

The repository uses Atari game environments from OpenAI Gym, with Breakout being the primary example for deep RL implementations.

```mermaid
flowchart TD
    subgraph "Atari Environment Pipeline"
        ENV["gym.make('Breakout-v0')"] -->|"wrapped by"| WRAP["AtariEnvWrapper"]
        WRAP -->|"processed by"| PROC["StateProcessor"]
        PROC -->|"stacked with"| STACK["Frame Stacking Functions"]
    end
    
    subgraph "StateProcessor"
        RGB["input_state (210x160x3)"] -->|"rgb_to_grayscale"| GRAY["grayscale"]
        GRAY -->|"crop_to_bounding_box"| CROP["crop (160x160x1)"]
        CROP -->|"resize_images"| RESIZE["resize (84x84x1)"]
        RESIZE -->|"squeeze"| FINAL["final (84x84)"]
    end
    
    subgraph "Frame Stacking"
        INITIAL["atari_make_initial_state()"] -->|"stacks same frame 4x"| INITSTATE["Initial state (84x84x4)"]
        NEXT["atari_make_next_state()"] -->|"slides window, adds new frame"| NEXTSTATE["Next state (84x84x4)"]
    end
    
    subgraph "AtariEnvWrapper"
        STEPWRAP["step() override"] -->|"implements"| LIFE["End episode on life loss"]
        STEPWRAP -->|"implements"| CLIP["Clip rewards to [-1,1]"]
    end
```

Key components:
- Raw observations are RGB images (210x160x3)
- `StateProcessor` (in `lib/atari/state_processor.py`): TensorFlow-based image preprocessing
- `AtariEnvWrapper` (in `lib/atari/helpers.py`): Modifies environment behavior
- Frame stacking functions to create a history of observations
- Action space for Breakout consists of 6 actions: 'NOOP', 'FIRE', 'RIGHT', 'LEFT', 'RIGHTFIRE', 'LEFTFIRE'
- Used for Deep Q-Network (DQN) and Double DQN implementations

Sources: [lib/atari/state_processor.py:1-28](), [lib/atari/helpers.py:1-31](), [DQN/Breakout Playground.ipynb:1-146]()

## Environment-Algorithm Mapping

The repository demonstrates a progression of algorithms matched to appropriate environments based on their complexity.

```mermaid
flowchart LR
    subgraph "Environments"
        GRID["GridworldEnv"]
        BJ["BlackjackEnv"]
        CLIFF["CliffWalking"]
        MC["MountainCar"]
        ATARI["Atari Games"]
    end
    
    subgraph "Algorithms"
        DP["Dynamic Programming"]
        MCMETHOD["Monte Carlo Methods"]
        TD["Temporal Difference Learning"]
        FA["Function Approximation"]
        DQN["Deep Q-Network"]
        PG["Policy Gradient Methods"]
        A3C["Asynchronous Advantage Actor-Critic"]
    end
    
    GRID -->|"used with"| DP
    BJ -->|"used with"| MCMETHOD
    CLIFF -->|"used with"| TD
    MC -->|"used with"| FA
    MC -->|"used with"| PG
    ATARI -->|"used with"| DQN
    ATARI -->|"used with"| A3C
```

Environment requirements increase with algorithm complexity:
- Tabular methods (Dynamic Programming, basic Monte Carlo) use small, discrete environments
- Function approximation methods use environments with larger or continuous state spaces
- Deep RL methods use environments with high-dimensional observations (images)

This progression provides a structured approach to learning reinforcement learning concepts from basic to advanced.

Sources: [README.md:13-46]()

## Environment Properties

| Environment | State Space | Action Space | Rewards | Terminal Conditions | Model Known? | Primary Algorithm Use |
|-------------|-------------|--------------|---------|---------------------|--------------|----------------------|
| GridWorld | Discrete (position) | Discrete (4 directions) | -1 per step | Reaching terminal state | Yes | Dynamic Programming |
| Blackjack | Discrete (player sum, dealer card, usable ace) | Discrete (hit/stick) | +1 win, 0 draw, -1 lose | Game end | No | Monte Carlo Methods |
| CliffWalking | Discrete (position) | Discrete (4 directions) | -1 per step, -100 for cliff | Reaching goal or cliff | No | SARSA, Q-Learning |
| MountainCar | Continuous (position, velocity) | Discrete/Continuous | -1 per step | Reaching goal | No | Function Approximation, Policy Gradient |
| Atari Games | Image pixels (high-dimensional) | Discrete (game controls) | Game score | Game over, life loss | No | DQN, Double DQN, A3C |

Sources: [README.md:27-46]()

## Environment Wrappers

The repository includes environment wrappers that modify the behavior of standard environments for specific algorithm needs.

```mermaid
flowchart TD
    subgraph "Wrapper Structure"
        BASE["Base Environment"] -->|"wrapped by"| WRAPPER["Environment Wrapper"]
        WRAPPER -->|"modified interface"| AGENT["RL Agent"]
    end
    
    subgraph "AtariEnvWrapper"
        ATARIENV["Atari Environment"] -->|"wrapped by"| AEW["AtariEnvWrapper"]
        AEW -->|"modifies"| STEP["step() method"]
        STEP -->|"implements"| LIFETTERM["Episode termination on life loss"]
        STEP -->|"implements"| CLIPR["Reward clipping to [-1,1]"]
    end
```

Key wrappers:
- `AtariEnvWrapper` in `lib/atari/helpers.py`: Modifies Atari environments to:
  - End episodes when a life is lost (converting to episodic tasks)
  - Clip rewards to [-1,1] range (stabilizing learning)
  - Act as a proxy for all other methods of the wrapped environment

Wrappers are an important tool for standardizing environments across different algorithms and implementing common modifications required for stable learning.

Sources: [lib/atari/helpers.py:3-25]()

---

# Page: GridWorld

# GridWorld

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DP/Policy Evaluation Solution.ipynb](DP/Policy Evaluation Solution.ipynb)
- [lib/envs/discrete.py](lib/envs/discrete.py)
- [lib/envs/gridworld.py](lib/envs/gridworld.py)

</details>



## Overview

GridWorld is a fundamental environment used for testing and demonstrating basic reinforcement learning algorithms in this repository. It implements the grid world example from Sutton and Barto's "Reinforcement Learning: An Introduction" book (Chapter 4) and serves as an ideal testbed for algorithms like Dynamic Programming, Monte Carlo methods, and basic Temporal Difference learning. For more advanced environments, see [Atari Games](#4.2).

Sources: [lib/envs/gridworld.py:12-86]()

## Environment Description

GridWorld is a rectangular grid environment where an agent must navigate from its current position to one of two terminal states. The default implementation is a 4×4 grid with terminal states in the top-left (0,0) and bottom-right (3,3) corners. The agent receives a reward of -1 for each step taken until reaching a terminal state.

```mermaid
graph TD
    subgraph "4x4 GridWorld Layout"
        T1["Terminal State (0,0)"]
        A1["State (0,1)"]
        A2["State (0,2)"]
        A3["State (0,3)"]
        
        B0["State (1,0)"]
        B1["State (1,1)"]
        B2["State (1,2)"]
        B3["State (1,3)"]
        
        C0["State (2,0)"]
        C1["State (2,1)"]
        C2["State (2,2)"]
        C3["State (2,3)"]
        
        D0["State (3,0)"]
        D1["State (3,1)"]
        D2["State (3,2)"]
        T2["Terminal State (3,3)"]
        
        T1 --- A1 --- A2 --- A3
        |      |      |      |
        B0 --- B1 --- B2 --- B3
        |      |      |      |
        C0 --- C1 --- C2 --- C3
        |      |      |      |
        D0 --- D1 --- D2 --- T2
    end
```

Sources: [lib/envs/gridworld.py:13-30](), [lib/envs/gridworld.py:88-126]()

### Key Features

- **State Space**: A grid with `shape[0] × shape[1]` cells (default 4×4)
- **Action Space**: Four discrete actions (UP=0, RIGHT=1, DOWN=2, LEFT=3)
- **Transitions**: Deterministic movements in the chosen direction
- **Rewards**: -1 per step until reaching a terminal state
- **Terminal States**: Located at positions (0,0) and (n-1,n-1) for an n×n grid

Sources: [lib/envs/gridworld.py:7-10](), [lib/envs/gridworld.py:34-86]()

## Implementation Details

### Class Architecture

The GridWorld environment is implemented as the `GridworldEnv` class, which inherits from `DiscreteEnv` - a base class for environments with discrete state and action spaces.

```mermaid
classDiagram
    class DiscreteEnv {
        +nS: int
        +nA: int
        +P: dict
        +isd: array
        +step(action)
        +reset()
        +seed(seed)
    }
    
    class GridworldEnv {
        +shape: list
        +P: dict
        +_render(mode, close)
        +__init__(shape)
    }
    
    DiscreteEnv <|-- GridworldEnv
```

Sources: [lib/envs/gridworld.py:12-12](), [lib/envs/discrete.py:7-52]()

### State Representation

States in GridWorld are represented as integers from 0 to nS-1 (where nS is the total number of states). The mapping between 2D grid positions and state numbers follows row-major order:

| Grid Position | State Number | Formula |
|---------------|--------------|---------|
| (0,0)         | 0            | 0 × width + 0 |
| (0,1)         | 1            | 0 × width + 1 |
| ...           | ...          | ... |
| (i,j)         | s            | i × width + j |
| ...           | ...          | ... |
| (height-1, width-1) | nS-1   | (height-1) × width + (width-1) |

Sources: [lib/envs/gridworld.py:46-47]()

### Transition Dynamics

The transition dynamics of GridWorld are deterministic and defined in the `P` dictionary, which maps each state-action pair to a list of possible next states, rewards, and termination flags.

```python
# Structure of P dictionary:
# P[state][action] = [(probability, next_state, reward, is_done)]
```

For the GridWorld environment:
1. Terminal states transition to themselves regardless of action
2. Actions that would move the agent off the grid leave the agent in the current state
3. All transitions have probability 1.0 (deterministic)
4. Rewards are -1 for non-terminal states and 0 for terminal states

Sources: [lib/envs/gridworld.py:54-75]()

## Usage Example

The GridWorld environment is typically used to demonstrate basic reinforcement learning algorithms, particularly for Dynamic Programming methods like Policy Evaluation, Policy Improvement, and Value Iteration.

Here's a simplified usage example for Policy Evaluation:

```python
# Import the environment
from lib.envs.gridworld import GridworldEnv

# Create a 4x4 GridWorld
env = GridworldEnv()

# Create a random policy (equal probability for all actions)
random_policy = np.ones([env.nS, env.nA]) / env.nA

# Evaluate the policy to get state values
v = policy_eval(random_policy, env)

# Reshape to visualize values in grid format
print(v.reshape(env.shape))
```

The resulting value function for a random policy shows the expected return (sum of rewards) from each state:

```
[[  0.         -13.99993529 -19.99990698 -21.99989761]
 [-13.99993529 -17.9999206  -19.99991379 -19.99991477]
 [-19.99990698 -19.99991379 -17.99992725 -13.99994569]
 [-21.99989761 -19.99991477 -13.99994569   0.        ]]
```

This shows that states closer to terminal states have higher values (less negative) than states further away.

Sources: [DP/Policy Evaluation Solution.ipynb:15-25](), [DP/Policy Evaluation Solution.ipynb:107-114]()

## Interaction Model

The following diagram shows how agents interact with the GridWorld environment:

```mermaid
sequenceDiagram
    participant Agent
    participant GridworldEnv as "GridworldEnv"
    
    Agent->>GridworldEnv: Create environment (shape)
    GridworldEnv->>GridworldEnv: Initialize P dictionary with transition dynamics
    GridworldEnv->>Agent: Return environment instance
    
    Agent->>GridworldEnv: reset()
    GridworldEnv->>GridworldEnv: Sample initial state from uniform distribution
    GridworldEnv->>Agent: Return initial state
    
    loop Until terminal state
        Agent->>GridworldEnv: step(action)
        GridworldEnv->>GridworldEnv: Determine next state, reward, done
        GridworldEnv->>Agent: Return (next_state, reward, done, info)
        
        Agent->>GridworldEnv: _render() (optional)
        GridworldEnv->>Agent: Display current grid state
    end
```

Sources: [lib/envs/gridworld.py:32-86](), [lib/envs/discrete.py:40-51]()

## Visualization

The GridWorld environment includes a rendering function that displays the current state of the grid. The rendering shows:
- Terminal states marked as 'T'
- The agent's current position marked as 'x'
- Empty cells marked as 'o'

Example visualization of a 4×4 GridWorld:
```
T  o  o  o
o  x  o  o
o  o  o  o
o  o  o  T
```

Sources: [lib/envs/gridworld.py:88-126]()

## Applications in Reinforcement Learning

GridWorld serves as a foundational environment for understanding and implementing various reinforcement learning algorithms in this repository:

1. **Dynamic Programming**:
   - Policy Evaluation: Computing the value function for a given policy
   - Policy Iteration: Finding the optimal policy through iterative evaluation and improvement
   - Value Iteration: Directly computing the optimal value function

2. **Model-Free Methods**:
   - Monte Carlo methods: Learning from complete episodes
   - Temporal Difference learning: Learning from partial episodes (SARSA, Q-Learning)

3. **Function Approximation**:
   - Using linear or non-linear function approximators for larger grids

Due to its simplicity and well-defined transition dynamics, GridWorld is particularly useful for illustrating the core concepts of Markov Decision Processes and reinforcement learning algorithms.

Sources: [lib/envs/gridworld.py:13-29]()

---

# Page: Atari Games

# Atari Games

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DQN/Breakout Playground.ipynb](DQN/Breakout Playground.ipynb)
- [DQN/dqn.py](DQN/dqn.py)
- [lib/atari/helpers.py](lib/atari/helpers.py)
- [lib/atari/state_processor.py](lib/atari/state_processor.py)

</details>



This document provides a technical overview of how Atari game environments are used within the reinforcement learning codebase. It describes the observation and action spaces, state preprocessing techniques, and how these environments are integrated with deep reinforcement learning algorithms like DQN.

For information about the DQN algorithm implementation details, see [Deep Q-Networks](#3.5).

## Observation and Action Space

Atari games in this codebase are accessed through the OpenAI Gym interface. Breakout is the primary Atari game used for demonstration:

| Property | Value | Description |
|----------|-------|-------------|
| Observation Space | (210, 160, 3) | RGB image frame of the game |
| Action Space | 6 discrete actions | NOOP, FIRE, RIGHT, LEFT, RIGHTFIRE, LEFTFIRE |
| Reward | Game score increments | Positive rewards for breaking bricks |
| Episode Termination | Loss of all lives | Game over condition |

In the actual implementation, only 4 of the 6 available actions are used:

```python
# Atari Actions: 0 (noop), 1 (fire), 2 (left) and 3 (right) are valid actions
VALID_ACTIONS = [0, 1, 2, 3]
```

Sources: [DQN/Breakout Playground.ipynb:74-76](), [DQN/dqn.py:18-19]()

## State Preprocessing

Raw Atari frames require preprocessing before they can be effectively used by deep learning algorithms. The `StateProcessor` class implements this pipeline:

**Atari Frame Preprocessing Pipeline**
```mermaid
flowchart LR
    A["Raw Frame (210x160x3)"] --> B["RGB to Grayscale"]
    B --> C["Crop (Remove score area)"]
    C --> D["Resize to 84x84"]
    D --> E["Stack 4 frames"]
    E --> F["Final State (84x84x4)"]
```

The preprocessing stages, implemented in `StateProcessor`, include:

1. **Grayscale Conversion**: Reduces color channels from 3 to 1
2. **Cropping**: Removes irrelevant areas (score display, game boundaries)
3. **Resizing**: Standardizes the image to 84x84 pixels
4. **Frame Stacking**: Combines 4 consecutive frames to capture motion information

The implementation uses TensorFlow operations for efficient preprocessing:

```python
def __init__(self):
    # Build the Tensorflow graph
    with tf.variable_scope("state_processor"):
        self.input_state = tf.placeholder(shape=[210, 160, 3], dtype=tf.uint8)
        self.output = tf.image.rgb_to_grayscale(self.input_state)
        self.output = tf.image.crop_to_bounding_box(self.output, 34, 0, 160, 160)
        self.output = tf.image.resize_images(
            self.output, [84, 84], method=tf.image.ResizeMethod.NEAREST_NEIGHBOR)
        self.output = tf.squeeze(self.output)
```

Sources: [DQN/dqn.py:21-44](), [lib/atari/state_processor.py:1-28]()

## Atari Environment Wrapper

The base Atari environments from OpenAI Gym are wrapped in `AtariEnvWrapper` to provide additional functionality:

**AtariEnvWrapper Functionality**
```mermaid
flowchart TD
    A["OpenAI Gym Environment"] --> B["AtariEnvWrapper"]
    B -- "Modifies" --> C["Episode Termination"]
    B -- "Implements" --> D["Reward Clipping"]
    C -- "Life loss = episode end" --> E["More frequent training signals"]
    D -- "Limits to [-1,1]" --> F["Training stability"]
```

Key features of the wrapper:

1. **Life-based Termination**: Ends episodes when a life is lost, creating more frequent training signals
2. **Reward Clipping**: Restricts rewards to the range [-1, 1] to improve training stability

```python
def step(self, *args, **kwargs):
    lives_before = self.env.ale.lives()
    next_state, reward, done, info = self.env.step(*args, **kwargs)
    lives_after = self.env.ale.lives()

    # End the episode when a life is lost
    if lives_before > lives_after:
        done = True

    # Clip rewards to [-1,1]
    reward = max(min(reward, 1), -1)

    return next_state, reward, done, info
```

Sources: [lib/atari/helpers.py:3-25]()

## DQN-Atari Integration Architecture

The following diagram illustrates how Atari game environments are integrated with the DQN algorithm:

**DQN Architecture with Atari Environment**
```mermaid
flowchart TD
    A["AtariEnvWrapper"] -- "Raw frames" --> B["StateProcessor"]
    B -- "Processed states (84x84x4)" --> C["Q-Estimator"]
    C -- "Q-values" --> D["epsilon_greedy_policy"]
    D -- "Selected action" --> A
    E["Target_Estimator"] <-- "Parameter copy every N steps" --> C
    F["Replay Memory"] -- "Experience batch" --> C
    A -- "Transitions\n(s, a, r, s')" --> F
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
```

This architecture incorporates several key components:

1. **Environment Wrapper** (`AtariEnvWrapper`): Modifies the base Atari environment
2. **State Processor** (`StateProcessor`): Handles image preprocessing
3. **Q-Network Estimator** (`Estimator`): CNN architecture that estimates action values
4. **Target Network** (`target_estimator`): Copy of Q-Network for stable training
5. **Replay Memory**: Buffer storing experience transitions
6. **Epsilon-Greedy Policy**: Balance between exploration and exploitation

Sources: [DQN/dqn.py:194-385](), [DQN/dqn.py:172-191]()

## Q-Network Architecture

The neural network architecture used for estimating Q-values from Atari frames:

**CNN Architecture for Q-Value Estimation**
```mermaid
flowchart TD
    A["Input Layer (84x84x4)"] --> B["Conv1: 32 filters, 8x8, stride 4"]
    B --> C["Conv2: 64 filters, 4x4, stride 2"]
    C --> D["Conv3: 64 filters, 3x3, stride 1"]
    D --> E["Flatten"]
    E --> F["FC: 512 units"]
    F --> G["Output: Action values (4)"]
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
    style G fill:#f5f5f5,stroke:#333
```

This architecture is implemented in the `_build_model` method of the `Estimator` class:

```python
def _build_model(self):
    # Placeholders for input
    self.X_pl = tf.placeholder(shape=[None, 84, 84, 4], dtype=tf.uint8, name="X")
    # ... other placeholders ...
    
    X = tf.to_float(self.X_pl) / 255.0
    
    # Three convolutional layers
    conv1 = tf.contrib.layers.conv2d(X, 32, 8, 4, activation_fn=tf.nn.relu)
    conv2 = tf.contrib.layers.conv2d(conv1, 64, 4, 2, activation_fn=tf.nn.relu)
    conv3 = tf.contrib.layers.conv2d(conv2, 64, 3, 1, activation_fn=tf.nn.relu)
    
    # Fully connected layers
    flattened = tf.contrib.layers.flatten(conv3)
    fc1 = tf.contrib.layers.fully_connected(flattened, 512)
    self.predictions = tf.contrib.layers.fully_connected(fc1, len(VALID_ACTIONS))
    
    # ... loss calculation and optimization ...
```

Sources: [DQN/dqn.py:65-112]()

## Training Process

The `deep_q_learning` function implements the DQN algorithm for Atari games:

**DQN Training Process**
```mermaid
flowchart TD
    A["Initialize Networks\nand Replay Memory"] --> B["Execute action\naccording to ε-greedy policy"]
    B --> C["Process observation\nand store transition"]
    C --> D["Sample batch\nfrom replay memory"]
    D --> E["Calculate target values\n(reward + γ·max Q')"]
    E --> F["Update Q-Network\nvia gradient descent"]
    F --> G["Periodically copy\nparameters to target network"]
    G --> B
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
    style G fill:#f5f5f5,stroke:#333
```

Key training parameters include:

| Parameter | Default Value | Description |
|-----------|--------------|-------------|
| `replay_memory_size` | 500,000 | Maximum size of experience replay buffer |
| `replay_memory_init_size` | 50,000 | Initial experience before training starts |
| `update_target_estimator_every` | 10,000 | Steps between target network updates |
| `discount_factor` | 0.99 | Gamma parameter for future reward discounting |
| `epsilon_start` | 1.0 | Initial exploration rate |
| `epsilon_end` | 0.1 | Final exploration rate |
| `epsilon_decay_steps` | 500,000 | Steps over which to decay epsilon |
| `batch_size` | 32 | Number of transitions to sample for updates |

Sources: [DQN/dqn.py:194-385]()

## Utility Functions

The codebase includes several utility functions for managing Atari states:

1. **Frame stacking functions**:
   ```python
   def atari_make_initial_state(state):
       return np.stack([state] * 4, axis=2)
   
   def atari_make_next_state(state, next_state):
       return np.append(state[:,:,1:], np.expand_dims(next_state, 2), axis=2)
   ```

2. **Model parameter copying**: Ensures stable training by periodically updating the target network
   ```python
   def copy_model_parameters(sess, estimator1, estimator2):
       # Copy parameters from estimator1 to estimator2
   ```

Sources: [lib/atari/helpers.py:27-31](), [DQN/dqn.py:150-169]()

## Conclusion

The Atari games implementation in this codebase follows best practices for deep reinforcement learning:

1. **Efficient preprocessing** of high-dimensional visual input
2. **Frame stacking** to capture temporal information
3. **Reward clipping** and **experience replay** for stable training
4. **CNN architecture** specialized for visual game states
5. **Target network** updates for consistent learning targets

These techniques enable the DQN algorithm to learn directly from pixels without manual feature engineering, allowing it to master complex Atari games like Breakout.

Sources: [DQN/dqn.py:1-423](), [lib/atari/helpers.py:1-31](), [lib/atari/state_processor.py:1-28]()

---

# Page: Implementation Framework

# Implementation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DQN/dqn.py](DQN/dqn.py)
- [PolicyGradient/a3c/estimators.py](PolicyGradient/a3c/estimators.py)
- [README.md](README.md)

</details>



This document provides an overview of the technical foundation used to implement reinforcement learning algorithms in the repository. It focuses on the common framework components that enable algorithm implementation, environment interaction, neural network architecture, and training processes.

For details about specific neural network architectures, see [Neural Network Architectures](#5.1).

## Framework Overview

The implementation framework combines several key technologies to create a flexible system for reinforcement learning experimentation:

1. **Python 3** as the core programming language
2. **OpenAI Gym** for standardized reinforcement learning environments
3. **TensorFlow** for neural network implementation and training
4. **NumPy** for numerical operations and data handling

```mermaid
flowchart TD
    subgraph "Core Framework Components"
        GYM["OpenAI Gym"] --> ENV["Environment Interface"]
        ENV --> SP["State Processor"]
        SP --> NN["Neural Network Estimators"]
        NN --> ALG["Learning Algorithms"]
        ALG --> POL["Policy Execution"]
        POL --> ENV
    end
```

Sources: [README.md:9-10]()

## Core Components

### Environment Interface

The repository uses OpenAI Gym to provide a consistent interface for different reinforcement learning environments, from simple GridWorld to complex Atari games.

```mermaid
flowchart LR
    subgraph "Environment Examples"
        GRID["GridWorld"] 
        BJ["Blackjack"]
        CLIFF["CliffWalking"]
        MOUNTAIN["MountainCar"]
        ATARI["Atari Games"]
    end
    
    subgraph "OpenAI Gym Interface"
        RESET["env.reset()"] --> STATE["Initial State"]
        STEP["env.step(action)"] --> NEXT["Next State"]
        STEP --> REW["Reward"]
        STEP --> DONE["Done Signal"]
    end
```

Sources: [README.md:10](), [DQN/dqn.py:16-19]()

### State Processing

The `StateProcessor` class transforms raw environment observations into a format suitable for neural network processing. For image-based environments like Atari, this includes:

1. Converting RGB images to grayscale
2. Cropping and resizing images to 84x84 pixels
3. Stacking multiple frames to capture temporal information

```mermaid
flowchart TD
    RAW["Raw Observation\n(210x160x3 RGB)"] --> GRAY["Grayscale Conversion"]
    GRAY --> CROP["Crop Image\n(Remove Scoreboard)"]
    CROP --> RESIZE["Resize to 84x84"]
    RESIZE --> STACK["Stack 4 Frames\n(84x84x4)"]
    STACK --> NN["Neural Network Input"]
```

Sources: [DQN/dqn.py:21-44]()

### Neural Network Estimators

The framework includes several estimator classes that implement neural networks for different algorithms:

1. **Estimator (DQN)**: Implements both Q-Network and Target Network with the same architecture
2. **PolicyEstimator**: Models the policy function (action probabilities)
3. **ValueEstimator**: Models the value function

```mermaid
flowchart TD
    subgraph "DQN"
        Q_EST["Q-Estimator"] --> Q_PRED["Action Q-Values"]
        TARGET["Target Estimator"] --> TD_TARGET["TD Targets"]
    end
    
    subgraph "A3C"
        SHARED["Shared Network"] --> POLICY["PolicyEstimator"]
        SHARED --> VALUE["ValueEstimator"]
        POLICY --> ACTION_PROBS["Action Probabilities"]
        VALUE --> STATE_VALUE["State Value"]
    end
```

Sources: [DQN/dqn.py:46-148](), [PolicyGradient/a3c/estimators.py:4-171]()

### Training Utilities

The framework provides utility functions that support the training process:

1. `copy_model_parameters`: Copies weights between networks (used for target network updates)
2. `make_epsilon_greedy_policy`: Creates exploration policies
3. Replay memory implementation for experience replay

```mermaid
flowchart LR
    subgraph "Training Utilities"
        COPY["copy_model_parameters()"]
        POLICY["make_epsilon_greedy_policy()"]
        REPLAY["Replay Memory"]
        SUMMARY["TensorBoard Summary"]
    end
    
    COPY --> TARGET["Target Network Update"]
    POLICY --> EXPLORE["Exploration/Exploitation"]
    REPLAY --> BATCH["Batch Sampling"]
    SUMMARY --> MONITOR["Training Monitoring"]
```

Sources: [DQN/dqn.py:150-191](), [DQN/dqn.py:239-246]()

## Integration Architectures

### DQN Implementation Architecture

The Deep Q-Network implementation combines all components into a comprehensive learning system:

```mermaid
flowchart TD
    ENV["env (Atari)"] --> |"Raw Frames"| SP["StateProcessor"]
    SP --> |"Processed State\n(84x84x4)"| QNET["Q-Estimator"]
    SP --> |"Processed State\n(84x84x4)"| TNET["Target-Estimator"]
    
    QNET --> |"Q-Values"| POLICY["Epsilon-Greedy Policy"]
    POLICY --> |"Action"| ENV
    
    ENV --> |"Reward"| MEM["Replay Memory"]
    SP --> |"Next State"| MEM
    
    MEM --> |"(s,a,r,s',done)\nBatches"| UPDATE["Q-Network Update"]
    UPDATE --> QNET
    
    QNET --> |"Every N steps"| COPY["copy_model_parameters()"]
    COPY --> TNET
    
    TNET --> |"Target Q-Values"| UPDATE
```

Sources: [DQN/dqn.py:194-385]()

### A3C Implementation Architecture

The Asynchronous Advantage Actor-Critic implementation uses a different architecture with shared parameters and multiple worker threads:

```mermaid
flowchart TD
    subgraph "Worker Thread"
        ENV["Local Environment"] --> |"Observation"| SP["StateProcessor"]
        SP --> |"Processed State"| SHARED["build_shared_network()"]
        SHARED --> POLICY["PolicyEstimator"]
        SHARED --> VALUE["ValueEstimator"]
        
        POLICY --> |"Action Probabilities"| ACTION["Action Selection"]
        ACTION --> ENV
        
        ENV --> |"Reward"| ADV["Advantage Calculation"]
        VALUE --> |"State Value"| ADV
        
        ADV --> PUPDATE["Policy Update"]
        ADV --> VUPDATE["Value Update"]
        
        PUPDATE --> POLICY
        VUPDATE --> VALUE
    end
    
    subgraph "Global Network"
        GLOBAL["Global Policy/Value Networks"]
    end
    
    PUPDATE --> |"Gradient Updates"| GLOBAL
    VUPDATE --> |"Gradient Updates"| GLOBAL
    GLOBAL --> |"Parameter Sync"| SHARED
```

Sources: [PolicyGradient/a3c/estimators.py:4-171]()

## Neural Network Architecture

The framework uses convolutional neural networks for processing image-based observations:

```mermaid
flowchart LR
    subgraph "DQN Network Architecture"
        INPUT["Input\n84x84x4"] --> CONV1["Conv1\n32 filters, 8x8, stride 4"]
        CONV1 --> CONV2["Conv2\n64 filters, 4x4, stride 2"]
        CONV2 --> CONV3["Conv3\n64 filters, 3x3, stride 1"]
        CONV3 --> FLAT["Flatten"]
        FLAT --> FC["Fully Connected\n512 units"]
        FC --> OUT["Output Layer\nAction Values"]
    end
```

Sources: [DQN/dqn.py:65-92]()

```mermaid
flowchart LR
    subgraph "A3C Shared Network"
        INPUT["Input\n84x84x4"] --> CONV1["Conv1\n16 filters, 8x8, stride 4"]
        CONV1 --> CONV2["Conv2\n32 filters, 4x4, stride 2"]
        CONV2 --> FLAT["Flatten"]
        FLAT --> FC["Fully Connected\n256 units"]
    end
```

Sources: [PolicyGradient/a3c/estimators.py:4-34]()

## TensorFlow Integration

The framework leverages several TensorFlow features:

1. **Graph Construction**: Building neural network architectures with layers and operations
2. **Variable Scopes**: Organizing network parameters with named scopes
3. **Optimization**: RMSProp optimizer for neural network training
4. **TensorBoard Integration**: Recording summaries for monitoring training progress
5. **Checkpointing**: Saving and loading model parameters

```mermaid
flowchart TD
    subgraph "TensorFlow Integration"
        VARS["tf.Variable"] --> NET["Neural Network Construction"]
        SCOPE["tf.variable_scope"] --> PARAM_SHARE["Parameter Sharing/Organization"]
        OPT["tf.train.RMSPropOptimizer"] --> TRAIN["Network Training"]
        SUMMARY["tf.summary"] --> TB["TensorBoard Visualization"]
        SAVER["tf.train.Saver"] --> CKPT["Model Checkpointing"]
    end
```

Sources: [DQN/dqn.py:8-13](), [DQN/dqn.py:56-63](), [DQN/dqn.py:103-112](), [DQN/dqn.py:259-264]()

## Key Parameters and Constants

The framework allows configuration of various hyperparameters that control algorithm behavior:

| Parameter | Description | Typical Value | Used In |
|-----------|-------------|---------------|---------|
| `replay_memory_size` | Maximum size of experience replay buffer | 500,000 | DQN |
| `replay_memory_init_size` | Initial experiences before learning starts | 50,000 | DQN |
| `update_target_estimator_every` | Steps between target network updates | 10,000 | DQN |
| `discount_factor` | Reward discount factor (gamma) | 0.99 | All algorithms |
| `epsilon_start` | Initial exploration rate | 1.0 | DQN, SARSA |
| `epsilon_end` | Final exploration rate | 0.1 | DQN, SARSA |
| `epsilon_decay_steps` | Steps to decay epsilon | 500,000 | DQN |
| `batch_size` | Training batch size | 32 | DQN |

Sources: [DQN/dqn.py:194-237](), [DQN/dqn.py:402-419]()

## Environment Preprocessing

The framework standardizes environment observation processing to ensure consistent input to neural networks:

```mermaid
flowchart TD
    ENV["Environment Observation"] --> PROC["StateProcessor.process()"]
    PROC --> NORM["Normalize (divide by 255)"]
    NORM --> NETWORK["Neural Network Input"]
```

Sources: [DQN/dqn.py:21-44](), [DQN/dqn.py:78](), [PolicyGradient/a3c/estimators.py:61]()

## Summary

The implementation framework provides a comprehensive foundation for implementing and experimenting with reinforcement learning algorithms. It handles the complexity of environment interaction, state processing, neural network construction, and training procedures, allowing the focus to remain on algorithm design and improvement.

The modular design enables:
1. Consistent implementation across different algorithms
2. Easy extension to new environments and neural network architectures
3. Comprehensive monitoring of training progress
4. Separation of concerns between different components

This framework supports the full spectrum of algorithms in the repository, from basic dynamic programming to advanced deep reinforcement learning methods like DQN and A3C.

Sources: [README.md:9-10](), [README.md:26-46]()

---

# Page: Neural Network Architectures

# Neural Network Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DQN/dqn.py](DQN/dqn.py)
- [PolicyGradient/a3c/estimators.py](PolicyGradient/a3c/estimators.py)

</details>



This page provides a detailed explanation of the neural network architectures used in the reinforcement learning algorithms implemented in this repository. We focus on the deep learning models used for function approximation in DQN (Deep Q-Network) and Policy Gradient methods, particularly A3C (Asynchronous Advantage Actor-Critic).

For information about the overall algorithm implementations, see [Algorithms](#3).

## Overview of Neural Network Architectures

The repository implements two primary neural network architectures:

1. **DQN Architecture**: Used in Deep Q-Learning to approximate the Q-value function
2. **A3C Architecture**: Used in policy gradient methods with a shared network and separate policy and value networks

These architectures process game states (primarily image frames from Atari games) to either estimate action values or policy probabilities.

## DQN Architecture

### Network Structure

The DQN architecture follows the design described in the original DeepMind paper, consisting of convolutional layers for feature extraction followed by fully connected layers for Q-value estimation.

```mermaid
flowchart LR
    subgraph "DQN Neural Network Architecture"
        direction TB
        Input["Input State\n(84x84x4)"] --> Conv1["Conv1\n32 filters, 8x8\nstride 4, ReLU"]
        Conv1 --> Conv2["Conv2\n64 filters, 4x4\nstride 2, ReLU"]
        Conv2 --> Conv3["Conv3\n64 filters, 3x3\nstride 1, ReLU"]
        Conv3 --> Flatten["Flatten Layer"]
        Flatten --> FC1["Fully Connected\n512 units"]
        FC1 --> Output["Output Layer\n(Q-values for each action)"]
    end
```

Sources: [DQN/dqn.py:65-92]()

### Implementation in Code

The DQN architecture is implemented in the `Estimator` class in the DQN module. The model is built in the `_build_model` method:

- Input: State representation as 4 stacked 84×84 grayscale frames
- Preprocessing: Scales pixel values from [0-255] to [0-1]
- Three convolutional layers with ReLU activations
- Fully connected layer with 512 units
- Output layer with one unit per valid action (Q-values)

```mermaid
classDiagram
    class Estimator {
        scope: string
        summary_writer
        X_pl: placeholder
        y_pl: placeholder
        actions_pl: placeholder
        predictions
        losses
        loss
        optimizer: RMSPropOptimizer
        train_op
        _build_model()
        predict(sess, s)
        update(sess, s, a, y)
    }
```

Sources: [DQN/dqn.py:46-148]()

### Training Process

The DQN architecture uses:

1. **Two identical networks**: Q-network and Target network
2. **Experience replay**: Batches of transitions sampled from replay memory
3. **Loss function**: Mean squared error between predicted Q-values and target values
4. **Optimizer**: RMSProp (learning rate: 0.00025, decay: 0.99, epsilon: 1e-6)

The target network parameters are periodically copied from the Q-network to stabilize training.

Sources: [DQN/dqn.py:101-104](), [DQN/dqn.py:150-169]()

## A3C Architecture

### Overview

The A3C architecture consists of three main components:

1. **Shared Network**: Common convolutional layers that extract features from input states
2. **Policy Network**: Outputs action probabilities (policy)
3. **Value Network**: Outputs state value estimates

This design allows the network to share feature extraction while having specialized outputs for policy and value functions.

```mermaid
flowchart TB
    subgraph "A3C Neural Network Architecture"
        direction TB
        Input["Input State\n(84x84x4)"] --> SharedNet["Shared Network"]
        
        subgraph "Shared Network"
            direction TB
            Conv1["Conv1\n16 filters, 8x8\nstride 4, ReLU"]
            Conv2["Conv2\n32 filters, 4x4\nstride 2, ReLU"]
            FC1["Fully Connected\n256 units"]
            Conv1 --> Conv2
            Conv2 --> FC1
        end
        
        SharedNet --> PolicyNet["Policy Network"]
        SharedNet --> ValueNet["Value Network"]
        
        subgraph "Policy Network"
            direction TB
            PolicyFC["Fully Connected\nnum_actions outputs"]
            Softmax["Softmax\n(Action Probabilities)"]
            PolicyFC --> Softmax
        end
        
        subgraph "Value Network"
            direction TB
            ValueFC["Fully Connected\n1 output"]
            Value["State Value"]
            ValueFC --> Value
        end
    end
```

Sources: [PolicyGradient/a3c/estimators.py:4-34](), [PolicyGradient/a3c/estimators.py:36-107](), [PolicyGradient/a3c/estimators.py:109-171]()

### Shared Network

The shared network extracts visual features from the input state:

- Input: 4 stacked 84×84 grayscale frames
- Preprocessing: Scales pixel values from [0-255] to [0-1]
- First convolutional layer: 16 filters, 8×8 kernel, stride 4, ReLU activation
- Second convolutional layer: 32 filters, 4×4 kernel, stride 2, ReLU activation
- Fully connected layer: 256 units

This shared representation is then fed into both the policy and value networks.

Sources: [PolicyGradient/a3c/estimators.py:4-34]()

### Policy Network

The policy network takes the shared representation and outputs action probabilities:

- Input: Output from the shared network (256 units)
- Fully connected layer: Outputs equal to number of possible actions
- Softmax activation: Converts logits to action probabilities
- Additional entropy calculation: Encourages exploration

The policy network is implemented in the `PolicyEstimator` class and uses a loss function that incorporates both the policy gradient objective and an entropy term.

```mermaid
classDiagram
    class PolicyEstimator {
        num_outputs: int
        states: placeholder
        targets: placeholder
        actions: placeholder
        logits
        probs
        predictions
        entropy
        entropy_mean
        picked_action_probs
        losses
        loss
        optimizer: RMSPropOptimizer
        grads_and_vars
        train_op
    }
```

Sources: [PolicyGradient/a3c/estimators.py:36-107]()

### Value Network

The value network estimates the value function:

- Input: Output from the shared network (256 units)
- Fully connected layer: Single output (state value)
- Loss function: Mean squared error between predicted value and target value

The value network is implemented in the `ValueEstimator` class.

```mermaid
classDiagram
    class ValueEstimator {
        states: placeholder
        targets: placeholder
        logits
        losses
        loss
        predictions
        optimizer: RMSPropOptimizer
        grads_and_vars
        train_op
    }
```

Sources: [PolicyGradient/a3c/estimators.py:109-171]()

## Implementation Details

### State Preprocessing

Both architectures include preprocessing steps for raw game frames:

1. **DQN**: Uses `StateProcessor` class to:
   - Convert RGB to grayscale
   - Crop to relevant game area
   - Resize to 84×84 pixels
   - Stack 4 consecutive frames as input

2. **A3C**: Similar preprocessing with:
   - Input normalization (dividing by 255.0)
   - Frame stacking (4 frames)

Sources: [DQN/dqn.py:21-44]()

### Optimization Details

Both architectures use similar optimization strategies:

1. **Optimizer**: RMSProp with:
   - Learning rate: 0.00025
   - Decay: 0.99
   - Epsilon: 1e-6

2. **Loss Functions**:
   - DQN: Mean squared error between predicted Q-values and target values
   - Policy Network: Negative log probability of selected actions multiplied by advantage plus entropy bonus
   - Value Network: Mean squared error between predicted value and target value

3. **Training Stabilization**:
   - DQN: Uses target network and experience replay
   - A3C: Uses parallel actor-learners and shared model parameters

Sources: [DQN/dqn.py:101-104](), [PolicyGradient/a3c/estimators.py:95-96](), [PolicyGradient/a3c/estimators.py:161-162]()

## Comparison of Network Architectures

| Feature | DQN | A3C |
|---------|-----|-----|
| Input | 84×84×4 (4 grayscale frames) | 84×84×4 (4 grayscale frames) |
| Conv Layers | 3 layers (32-64-64 filters) | 2 layers (16-32 filters) |
| FC Layers | 512 units | 256 units shared |
| Output | Q-values for each action | Policy probabilities + State value |
| Training | Experience replay | Parallel actor-learners |
| Optimizer | RMSProp | RMSProp |
| Loss | MSE | Policy gradient + Entropy + MSE |

The A3C architecture is generally more lightweight than DQN, with fewer convolutional filters and a smaller fully connected layer. This design allows for faster training across multiple parallel workers.