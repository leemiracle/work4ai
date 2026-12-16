<!-- source: DeepWiki mcp.deepwiki.com · repo dennybritz/reinforcement-learning · page 2 Core Reinforcement Learning Concepts · fetched 2026-11-13 -->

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

