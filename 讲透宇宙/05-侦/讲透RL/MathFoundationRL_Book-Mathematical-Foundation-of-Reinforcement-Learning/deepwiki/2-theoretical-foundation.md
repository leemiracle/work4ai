<!-- source: DeepWiki mcp.deepwiki.com · repo MathFoundationRL/Book-Mathematical-Foundation-of-Reinforcement-Learning · page 2 Theoretical Foundation · fetched 2026-11-13 -->

# Theoretical Foundation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3 - Chapter 1 Basic Concepts.pdf](3 - Chapter 1 Basic Concepts.pdf)
- [3 - Chapter 2 State Values and Bellman Equation.pdf](3 - Chapter 2 State Values and Bellman Equation.pdf)
- [3 - Chapter 3 Optimal State Values and Bellman Optimality Equation.pdf](3 - Chapter 3 Optimal State Values and Bellman Optimality Equation.pdf)

</details>



## Purpose and Scope

This page provides a high-level overview of the mathematical foundation of reinforcement learning (RL) as presented in the first three chapters of the book. It introduces the Markov Decision Process (MDP) framework and the progression from basic definitions to the Bellman optimality equations. This theoretical core serves as the prerequisite for the [Learning Algorithms](#3) and [Implementations](#4) discussed in later sections.

## 2.1 Basic Concepts

The foundation of RL is built upon the interaction between an **Agent** and an **Environment**. This interaction is formalized using the Markov Decision Process (MDP) framework. Key elements include:

*   **State ($s \in S$):** A representation of the environment at a specific time.
*   **Action ($a \in A(s)$):** Choices available to the agent in a given state.
*   **Reward ($r$):** Numerical feedback received after an action.
*   **Policy ($\pi$):** The agent's strategy for choosing actions based on states, often denoted as $\pi(a|s)$.
*   **Return ($G_t$):** The total discounted reward an agent expects to accumulate from time $t$, defined as $G_t = R_{t+1} + \gamma R_{t+2} + \gamma^2 R_{t+3} + \dots$.

In the provided codebase, these concepts are concretely implemented within the Grid World environment. For example, states and actions are managed within the environment logic to simulate transitions.

For a detailed breakdown of these fundamental elements, see [Basic Concepts](#2.1).

**Sources:**
* [3 - Chapter 1 Basic Concepts.pdf:1-15]()

## 2.2 State Values and Bellman Equation

The **State-Value Function** $v_{\pi}(s)$ and **Action-Value Function** $q_{\pi}(s,a)$ quantify the "goodness" of states and state-action pairs under a specific policy $\pi$. The **Bellman Equation** provides a recursive definition for these values, decomposing the value of a state into the immediate reward plus the discounted value of the successor state.

The Bellman equation for $v_{\pi}(s)$ is expressed as:
$v_{\pi}(s) = \sum_{a} \pi(a|s) \sum_{s', r} p(s', r|s, a) [r + \gamma v_{\pi}(s')]$

This recursive relationship is the engine behind policy evaluation algorithms. In code, this is reflected in how value arrays are updated during iterations in scripts like `policy_iteration.py`.

For a deep dive into the derivation and meaning of these equations, see [State Values and Bellman Equation](#2.2).

**Sources:**
* [3 - Chapter 2 State Values and Bellman Equation.pdf:1-28]()

## 2.3 Optimal State Values and Bellman Optimality

The ultimate goal of RL is to find an **Optimal Policy** $\pi^*$ that maximizes the expected return. This leads to the **Bellman Optimality Equation (BOE)**. Unlike the basic Bellman equation, the BOE involves a `max` operator over actions:

$v_*(s) = \max_{a} \sum_{s', r} p(s', r|s, a) [r + \gamma v_*(s')]$

Solving the BOE is non-linear but can be achieved through iterative methods like Value Iteration. Solving the BOE allows an agent to determine the best possible action in any given state without needing to search through all possible future paths.

For details on optimality and solving the BOE, see [Optimal State Values and Bellman Optimality](#2.3).

**Sources:**
* [3 - Chapter 3 Optimal State Values and Bellman Optimality Equation.pdf:1-24]()

## Mathematical to Code Mapping

The following diagrams bridge the gap between the "Natural Language/Mathematical Space" and the "Code Entity Space" by showing how theoretical constructs map to specific classes and functions in the repository.

### Mapping MDP Components to Code
This diagram shows how the components of an MDP $(S, A, P, R, \gamma)$ are represented in the `GridWorld` environment implementation.

```mermaid
graph LR
    subgraph "Mathematical Space"
        S["State Space (S)"]
        A["Action Space (A)"]
        P["Transition Prob (P)"]
        R["Reward Function (R)"]
        Gamma["Discount Factor (γ)"]
    end

    subgraph "Code Entity Space (Python/MATLAB)"
        Grid["GridWorld Class"]
        Step["step() / transition()"]
        RewardAttr["reward_matrix / rewards"]
        StatesAttr["nS / nA / states"]
        Args["gamma (in arguments.py)"]
    end

    S --> StatesAttr
    A --> StatesAttr
    P --> Step
    R --> RewardAttr
    Gamma --> Args
    Args --> Grid
```
**Sources:**
* [3 - Chapter 1 Basic Concepts.pdf:1-10]()
* [3 - Chapter 2 State Values and Bellman Equation.pdf:20-25]()

### Mapping Value Functions to Algorithms
This diagram illustrates how the Bellman Equations are utilized by specific algorithm implementations in the codebase.

```mermaid
graph TD
    subgraph "Mathematical Equations"
        BE["Bellman Expectation Equation"]
        BOE["Bellman Optimality Equation (BOE)"]
    end

    subgraph "Code Implementations"
        PI["policy_iteration.py / PolicyIteration.m"]
        VI["value_iteration.py / ValueIteration.m"]
        Eval["evaluate_policy()"]
        Update["update_value_function()"]
    end

    BE -- "Basis for Evaluation" --> Eval
    BE -- "Used in" --> PI
    BOE -- "Basis for Optimization" --> Update
    BOE -- "Used in" --> VI
```
**Sources:**
* [3 - Chapter 2 State Values and Bellman Equation.pdf:20-28]()
* [3 - Chapter 3 Optimal State Values and Bellman Optimality Equation.pdf:15-24]()

## Theoretical Progression Summary

The book follows a structured progression of mathematical complexity:

| Level | Topic | Key Equation/Concept | Purpose |
| :--- | :--- | :--- | :--- |
| **1** | **Basic Concepts** | $G_t = \sum_{k=0}^{\infty} \gamma^k R_{t+k+1}$ | Define the goal (maximize return). |
| **2** | **Bellman Equation** | $v_{\pi}(s) = \mathbb{E}_{\pi}[R_{t+1} + \gamma v_{\pi}(S_{t+1}) | S_t = s]$ | Relate values of current and next states. |
| **3** | **Bellman Optimality** | $v_*(s) = \max_{\pi} v_{\pi}(s)$ | Define the limit of performance and optimal behavior. |

**Sources:**
* [3 - Chapter 1 Basic Concepts.pdf:1-15]()
* [3 - Chapter 2 State Values and Bellman Equation.pdf:1-10]()
* [3 - Chapter 3 Optimal State Values and Bellman Optimality Equation.pdf:1-10]()

---

