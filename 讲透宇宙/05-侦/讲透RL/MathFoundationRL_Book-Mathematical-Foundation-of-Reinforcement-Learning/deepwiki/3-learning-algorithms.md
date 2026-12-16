<!-- source: DeepWiki mcp.deepwiki.com · repo MathFoundationRL/Book-Mathematical-Foundation-of-Reinforcement-Learning · page 3 Learning Algorithms · fetched 2026-11-13 -->

# Learning Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3 - Chapter 10 Actor-Critic Methods.pdf](3 - Chapter 10 Actor-Critic Methods.pdf)
- [3 - Chapter 4 Value Iteration and Policy Iteration.pdf](3 - Chapter 4 Value Iteration and Policy Iteration.pdf)
- [3 - Chapter 5 Monte Carlo Methods.pdf](3 - Chapter 5 Monte Carlo Methods.pdf)
- [3 - Chapter 6 Stochastic Approximation.pdf](3 - Chapter 6 Stochastic Approximation.pdf)
- [3 - Chapter 7 Temporal-Difference Methods.pdf](3 - Chapter 7 Temporal-Difference Methods.pdf)
- [3 - Chapter 8 Value Function Methods.pdf](3 - Chapter 8 Value Function Methods.pdf)
- [3 - Chapter 9 Policy Gradient Methods.pdf](3 - Chapter 9 Policy Gradient Methods.pdf)
- [4 - Appendix.pdf](4 - Appendix.pdf)

</details>



## Purpose and Scope

This document provides an overview of the reinforcement learning algorithms covered in the *Mathematical Foundation of Reinforcement Learning* book and codebase. It serves as a bridge between the theoretical foundations (such as the Bellman equations) and their practical implementations.

The algorithms are presented in a pedagogical progression: starting from **Dynamic Programming** (which requires a model), moving to **Monte Carlo** and **Temporal-Difference** methods (which are model-free), and culminating in **Policy Gradient** and **Actor-Critic** methods (which scale to continuous and high-dimensional spaces).

## Algorithm Taxonomy

Reinforcement learning algorithms are categorized by their reliance on models, their update frequency, and their optimization target.

```mermaid
graph TD
    subgraph "RL Algorithm Taxonomy"
        Model["Model-Based vs Model-Free"]
        Update["Update Target"]
        Policy["Policy Learning Approach"]
        
        Model --> ModelBased["Model-Based (DP)"]
        Model --> ModelFree["Model-Free"]
        
        Update --> MC["Episode-Based (Monte Carlo)"]
        Update --> TD["Step-Based (TD Methods)"]
        
        Policy --> ValueBased["Value-Based"]
        Policy --> PolicyBased["Policy-Based"]
        Policy --> Hybrid["Hybrid Methods"]
        
        ModelBased --> VI["Value Iteration"]
        ModelBased --> PI["Policy Iteration"]
        
        ModelFree --> MC
        ModelFree --> TD
        
        TD --> SARSA["SARSA (On-Policy)"]
        TD --> QL["Q-Learning (Off-Policy)"]
        
        ValueBased --> VI
        ValueBased --> PI
        ValueBased --> SARSA
        ValueBased --> QL
        
        PolicyBased --> PG["Policy Gradient"]
        
        Hybrid --> AC["Actor-Critic"]
    end
```

1.  **Model-Based vs. Model-Free**: Model-based methods (Dynamic Programming) require knowledge of state transition probabilities $p(s'|s,a)$ and reward models [3 - Chapter 4 Value Iteration and Policy Iteration.pdf:5-6](). Model-free methods learn directly from experience samples.
2.  **Update Target**: Monte Carlo methods learn from complete episodes by averaging returns [3 - Chapter 5 Monte Carlo Methods.pdf:3-4](). Temporal Difference (TD) methods learn from individual steps using bootstrapping [3 - Chapter 7 Temporal-Difference Methods.pdf:3-4]().
3.  **Policy Learning**: Value-based methods derive policies from value functions ($V$ or $Q$). Policy-based methods optimize a parameterized policy $\pi(a|s, \theta)$ directly using the Policy Gradient Theorem [3 - Chapter 9 Policy Gradient Methods.pdf:19-20]().

Sources: [3 - Chapter 4 Value Iteration and Policy Iteration.pdf:1-6](), [3 - Chapter 5 Monte Carlo Methods.pdf:1-4](), [3 - Chapter 7 Temporal-Difference Methods.pdf:1-4](), [3 - Chapter 9 Policy Gradient Methods.pdf:19-20]()

## Algorithm Progression and Relationships

The book structure follows a logical path where each chapter introduces a concept that solves a limitation of the previous one.

```mermaid
graph LR
    subgraph "Algorithm Progression"
        DP["Dynamic Programming (Ch 4)"]
        MC["Monte Carlo (Ch 5)"]
        SA["Stochastic Approx (Ch 6)"]
        TD["Temporal Difference (Ch 7)"]
        VF["Function Approx (Ch 8)"]
        PG["Policy Gradient (Ch 9)"]
        AC["Actor-Critic (Ch 10)"]
        
        DP --> MC
        MC --> SA
        SA --> TD
        TD --> VF
        VF --> PG
        PG --> AC
    end
```

### From Theory to Code: Entity Mapping

The following diagram maps the mathematical concepts discussed in the text to the software entities found in the repository's implementations.

```mermaid
graph TD
    subgraph "Natural Language / Math Space"
        B_OPT["Bellman Optimality Equation"]
        STOCH_APP["Robbins-Monro Algorithm"]
        POLICY_GRAD["Policy Gradient Theorem"]
    end

    subgraph "Code Entity Space (Python/MATLAB)"
        GW_CLASS["GridWorld (grid_world.py)"]
        ARGS["arguments.py (hyperparameters)"]
        MAT_ENTRY["main_example.m (MATLAB Entry)"]
    end

    B_OPT -.->|Iteratively Solved in| GW_CLASS
    STOCH_APP -.->|Underpins Learning Rates in| ARGS
    POLICY_GRAD -.->|Basis for Actor in| GW_CLASS
```

Sources: [3 - Chapter 4 Value Iteration and Policy Iteration.pdf:15-16](), [3 - Chapter 6 Stochastic Approximation.pdf:19-21](), [3 - Chapter 9 Policy Gradient Methods.pdf:19-20]()

## Core Algorithm Classes

### 3.1 Value Iteration and Policy Iteration
These are **Dynamic Programming (DP)** methods. They solve the Bellman Optimality Equation iteratively when the model (state transitions and rewards) is known [3 - Chapter 4 Value Iteration and Policy Iteration.pdf:3-4]().
*   **Policy Iteration**: Iterates between Policy Evaluation and Policy Improvement [3 - Chapter 4 Value Iteration and Policy Iteration.pdf:8-9]().
*   **Value Iteration**: A truncated version where evaluation is stopped after one sweep to find the optimal value $v^*$ [3 - Chapter 4 Value Iteration and Policy Iteration.pdf:11-12]().
For details, see [Value Iteration and Policy Iteration](#3.1).

### 3.2 Monte Carlo Methods
Model-free methods that estimate $q_\pi(s,a)$ by averaging returns from multiple completed episodes [3 - Chapter 5 Monte Carlo Methods.pdf:3-4]().
*   **MC Basic**: The simplest form using the Law of Large Numbers.
*   **MC Exploring Starts**: Ensures all state-action pairs are visited to guarantee convergence [3 - Chapter 5 Monte Carlo Methods.pdf:13-14]().
For details, see [Monte Carlo Methods](#3.2).

### 3.3 Stochastic Approximation
The mathematical backbone for modern RL. It explains how to find roots of functions or optimize values when only noisy samples are available, such as the **Robbins-Monro algorithm** [3 - Chapter 6 Stochastic Approximation.pdf:19-21](). This justifies why TD learning and Stochastic Gradient Descent (SGD) work.
For details, see [Stochastic Approximation](#3.3).

### 3.4 Temporal-Difference Methods
TD methods learn by "bootstrapping"—updating a guess based on another guess [3 - Chapter 7 Temporal-Difference Methods.pdf:3-4]().
*   **Sarsa**: On-policy learning updating $Q(s,a)$ [3 - Chapter 7 Temporal-Difference Methods.pdf:11-12]().
*   **Q-learning**: Off-policy learning that targets the optimal value function directly [3 - Chapter 7 Temporal-Difference Methods.pdf:14-15]().
For details, see [Temporal-Difference Methods](#3.4).

### 3.5 Value Function Methods
Extends TD learning to large state spaces using **Function Approximation** (like Deep Neural Networks in DQN) [3 - Chapter 8 Value Function Methods.pdf:3-4](). It introduces techniques like Experience Replay to stabilize learning in deep RL [3 - Chapter 8 Value Function Methods.pdf:31-32]().
For details, see [Value Function Methods](#3.5).

### 3.6 Policy Gradient Methods
Directly parameterize the policy $\pi(a|s, \theta)$ and use gradient ascent to maximize the expected return $J(\theta)$ [3 - Chapter 9 Policy Gradient Methods.pdf:19-20](). This includes the **REINFORCE** algorithm.
For details, see [Policy Gradient Methods](#3.6).

### 3.7 Actor-Critic Methods
A hybrid approach where the **Actor** (policy) decides actions and the **Critic** (value function) evaluates them [3 - Chapter 10 Actor-Critic Methods.pdf:3-4](). This architecture reduces the high variance of pure policy gradient methods using the **Advantage** function [3 - Chapter 10 Actor-Critic Methods.pdf:19-20]().
For details, see [Actor-Critic Methods](#3.7).

## Comparison of Learning Algorithms

| Algorithm Class | Model Required | Update Frequency | Optimization Target | Sample Efficiency |
| :--- | :--- | :--- | :--- | :--- |
| **Dynamic Programming** | Yes | Sweep | $V(s)$ or $Q(s,a)$ | High |
| **Monte Carlo** | No | Episode | $Q(s,a)$ | Low |
| **Temporal-Difference** | No | Step | $Q(s,a)$ | Medium |
| **Policy Gradient** | No | Episode/Step | $\pi(a|s, \theta)$ | Low |
| **Actor-Critic** | No | Step | $\pi$ and $V/Q$ | Medium |

## Implementation Bridge

The repository provides a `GridWorld` environment to test these algorithms. The Python implementation is more exhaustive, covering deep learning variants, while the MATLAB implementation provides a clear view of foundational matrix-based DP and RL.

```mermaid
graph LR
    subgraph "Code Components"
        GW_PY["grid_world.py"]
        ARG_PY["arguments.py"]
        MAT_MAIN["main_example.m"]
    end

    subgraph "Algorithm Logic"
        DP_LOGIC["Value/Policy Iteration"]
        TD_LOGIC["Q-Learning / Sarsa"]
        AC_LOGIC["Actor-Critic / PG"]
    end

    DP_LOGIC --> GW_PY
    DP_LOGIC --> MAT_MAIN
    TD_LOGIC --> GW_PY
    AC_LOGIC --> GW_PY
    ARG_PY --> TD_LOGIC
    ARG_PY --> AC_LOGIC
```

Sources: [3 - Chapter 4 Value Iteration and Policy Iteration.pdf:19-20](), [3 - Chapter 8 Value Function Methods.pdf:31-32](), [3 - Chapter 10 Actor-Critic Methods.pdf:19-20]()

---

