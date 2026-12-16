<!-- source: DeepWiki mcp.deepwiki.com · repo MathFoundationRL/Book-Mathematical-Foundation-of-Reinforcement-Learning · page 6 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3 - Chapter 1 Basic Concepts.pdf](3 - Chapter 1 Basic Concepts.pdf)
- [3 - Chapter 10 Actor-Critic Methods.pdf](3 - Chapter 10 Actor-Critic Methods.pdf)
- [3 - Chapter 2 State Values and Bellman Equation.pdf](3 - Chapter 2 State Values and Bellman Equation.pdf)
- [3 - Chapter 3 Optimal State Values and Bellman Optimality Equation.pdf](3 - Chapter 3 Optimal State Values and Bellman Optimality Equation.pdf)
- [3 - Chapter 4 Value Iteration and Policy Iteration.pdf](3 - Chapter 4 Value Iteration and Policy Iteration.pdf)
- [3 - Chapter 5 Monte Carlo Methods.pdf](3 - Chapter 5 Monte Carlo Methods.pdf)
- [3 - Chapter 6 Stochastic Approximation.pdf](3 - Chapter 6 Stochastic Approximation.pdf)
- [3 - Chapter 7 Temporal-Difference Methods.pdf](3 - Chapter 7 Temporal-Difference Methods.pdf)
- [3 - Chapter 8 Value Function Methods.pdf](3 - Chapter 8 Value Function Methods.pdf)
- [3 - Chapter 9 Policy Gradient Methods.pdf](3 - Chapter 9 Policy Gradient Methods.pdf)
- [4 - Appendix.pdf](4 - Appendix.pdf)
- [Code for grid world/python_version/src/grid_world.py](Code for grid world/python_version/src/grid_world.py)
- [Readme.md](Readme.md)

</details>



This glossary defines technical terms, mathematical notation, and implementation-specific jargon used throughout the "Mathematical Foundation of Reinforcement Learning" codebase and textbook.

## Core RL Concepts

### Markov Decision Process (MDP)
The formal mathematical framework used to describe the RL problem. It is defined by the tuple $(S, A, R, P, \gamma)$.
*   **State ($S$):** The set of all possible situations in the environment [3 - Chapter 1 Basic Concepts.pdf:3-4]().
*   **Action ($A(s)$):** The set of possible moves available to the agent in state $s$ [3 - Chapter 1 Basic Concepts.pdf:3-4]().
*   **Reward ($R$):** A scalar value received after transitioning from one state to another [3 - Chapter 1 Basic Concepts.pdf:3-4]().
*   **Transition Probability ($P$):** The probability of moving to state $s'$ from $s$ given action $a$ [3 - Chapter 1 Basic Concepts.pdf:3-4]().
*   **Discount Factor ($\gamma$):** A value in $[0, 1)$ that determines the present value of future rewards [3 - Chapter 1 Basic Concepts.pdf:3-4]().
*   **Chapter Reference:** Chapter 1.
*   **Code Pointer:** `GridWorld` class initialization in `Code for grid world/python_version/src/grid_world.py`.

### Policy ($\pi$)
A mapping from states to probabilities of selecting each possible action.
*   **Deterministic Policy:** Maps a state to a single action [3 - Chapter 1 Basic Concepts.pdf:3-4]().
*   **Stochastic Policy:** Maps a state to a probability distribution over actions [3 - Chapter 1 Basic Concepts.pdf:3-4]().
*   **Code Pointer:** Represented in the Python implementation as a dictionary or matrix where keys are states and values are action distributions.

### Value Functions
*   **State-Value Function ($v_\pi(s)$):** The expected return starting from state $s$ and following policy $\pi$ [3 - Chapter 2 State Values and Bellman Equation.pdf:3-4]().
*   **Action-Value Function ($q_\pi(s, a)$):** The expected return starting from state $s$, taking action $a$, and thereafter following policy $\pi$ [3 - Chapter 2 State Values and Bellman Equation.pdf:75-75]().
*   **Optimal Value Function ($v^*(s)$):** The maximum state-value function over all possible policies [3 - Chapter 3 Optimal State Values and Bellman Optimality Equation.pdf:3-4]().
*   **Chapter Reference:** Chapters 2 and 3.

---

## Codebase Entities and Mappings

The following diagram bridges the gap between the mathematical definitions used in the book and the class/variable names found in the Python implementation.

### Natural Language to Code Entity Mapping
```mermaid
graph TD
    subgraph "Mathematical Space"
        M_S["State (s)"]
        M_A["Action (a)"]
        M_R["Reward (r)"]
        M_P["Transition (p)"]
        M_PI["Policy (π)"]
        M_G["Return (G_t)"]
    end

    subgraph "Code Entity Space (grid_world.py)"
        C_S["self.state (tuple)"]
        C_A["action (int/str)"]
        C_R["reward (float)"]
        C_P["self.transition_matrix"]
        C_PI["self.policy"]
        C_G["cumulative_reward"]
    end

    M_S -.-> C_S
    M_A -.-> C_A
    M_R -.-> C_R
    M_P -.-> C_P
    M_PI -.-> C_PI
    M_G -.-> C_G
```
**Sources:** [3 - Chapter 1 Basic Concepts.pdf:3-4](), [Code for grid world/python_version/src/grid_world.py]()

---

## Algorithm Glossary

### Bellman Equation
A recursive definition for value functions. It expresses the value of a state as the immediate reward plus the discounted value of the next state [3 - Chapter 2 State Values and Bellman Equation.pdf:3-4]().
*   **Matrix-Vector Form:** $v_\pi = r_\pi + \gamma P_\pi v_\pi$, allowing for a direct analytical solution $v_\pi = (I - \gamma P_\pi)^{-1} r_\pi$ [3 - Chapter 2 State Values and Bellman Equation.pdf:74-74]().

### Dynamic Programming (DP)
Methods that require a perfect model of the environment ($P$ and $R$ are known).
*   **Value Iteration:** Repeatedly applying the Bellman optimality backup to find $v^*$ [3 - Chapter 4 Value Iteration and Policy Iteration.pdf:80-80]().
*   **Policy Iteration:** Alternating between Policy Evaluation and Policy Improvement [3 - Chapter 4 Value Iteration and Policy Iteration.pdf:81-81]().
*   **Truncated Policy Iteration:** A variation where policy evaluation is stopped early to save computation [3 - Chapter 4 Value Iteration and Policy Iteration.pdf:82-82]().

### Temporal-Difference (TD) Learning
A model-free approach that learns from incomplete episodes by updating estimates based on other learned estimates (bootstrapping) [3 - Chapter 7 Temporal-Difference Methods.pdf:3-4]().
*   **TD(0):** Updates the state value using the TD error: $v(S_t) \leftarrow v(S_t) + \alpha [R_{t+1} + \gamma v(S_{t+1}) - v(S_t)]$.
*   **Sarsa:** On-policy TD control ($S_t, A_t, R_{t+1}, S_{t+1}, A_{t+1}$).
*   **Q-Learning:** Off-policy TD control using the maximum possible value of the next state [3 - Chapter 7 Temporal-Difference Methods.pdf:3-4]().

### Stochastic Approximation
A family of iterative methods for finding roots of functions or optimizing objectives when only noisy observations are available [3 - Chapter 6 Stochastic Approximation.pdf:3-4]().
*   **Robbins-Monro (RM) Algorithm:** Provides the conditions on step sizes $\alpha_k$ (e.g., $\sum \alpha_k = \infty, \sum \alpha_k^2 < \infty$) for convergence [3 - Chapter 6 Stochastic Approximation.pdf:3-4]().

---

## System Data Flow

This diagram illustrates how data flows through a typical implementation of an RL agent interacting with the `GridWorld` environment.

### Data Flow Diagram
```mermaid
sequenceDiagram
    participant A as RL_Algorithm (src/grid_world.py)
    participant E as GridWorld_Env
    
    Note over A,E: Setup via arguments.py
    A->>E: reset()
    E-->>A: initial_state (self.state)
    
    loop Step Loop
        A->>A: policy_lookup(state)
        A->>E: step(action)
        E->>E: update_internal_state()
        E-->>A: next_state, reward, done
        Note right of A: Update Value/Policy (Chapters 4-10)
        A->>A: compute_td_error()
        A->>A: backprop_or_table_update()
    end
```
**Sources:** [Code for grid world/python_version/src/grid_world.py](), [3 - Chapter 7 Temporal-Difference Methods.pdf:3-4]()

---

## Abbreviations and Jargon

| Term | Full Name | Definition | Chapter |
| :--- | :--- | :--- | :--- |
| **MDP** | Markov Decision Process | The mathematical framework for RL [3 - Chapter 1 Basic Concepts.pdf:3-4](). | 1 |
| **BOE** | Bellman Optimality Equation | The equation $v = \max_a \sum p(s',r\|s,a)[r + \gamma v(s')]$ [3 - Chapter 3 Optimal State Values and Bellman Optimality Equation.pdf:3-4](). | 3 |
| **GPI** | Generalized Policy Iteration | The general concept of interacting policy evaluation and improvement [3 - Chapter 4 Value Iteration and Policy Iteration.pdf:3-4](). | 4 |
| **MC** | Monte Carlo | Methods that learn from raw experience without a model [3 - Chapter 5 Monte Carlo Methods.pdf:3-4](). | 5 |
| **RM** | Robbins-Monro | A stochastic approximation algorithm for root finding [3 - Chapter 6 Stochastic Approximation.pdf:3-4](). | 6 |
| **TD** | Temporal Difference | Learning based on the difference between successive estimates [3 - Chapter 7 Temporal-Difference Methods.pdf:3-4](). | 7 |
| **DQN** | Deep Q-Network | Q-learning using a deep neural network as a function approximator [3 - Chapter 8 Value Function Methods.pdf:3-4](). | 8 |
| **PG** | Policy Gradient | Methods that optimize the policy directly via gradient ascent [3 - Chapter 9 Policy Gradient Methods.pdf:3-4](). | 9 |
| **AC** | Actor-Critic | Methods that use an "Actor" (policy) and a "Critic" (value function) [3 - Chapter 10 Actor-Critic Methods.pdf:3-4](). | 10 |

**Sources:**
*   [3 - Chapter 1 Basic Concepts.pdf:3-4]()
*   [3 - Chapter 2 State Values and Bellman Equation.pdf:3-4]()
*   [3 - Chapter 3 Optimal State Values and Bellman Optimality Equation.pdf:3-4]()
*   [3 - Chapter 4 Value Iteration and Policy Iteration.pdf:3-4]()
*   [3 - Chapter 5 Monte Carlo Methods.pdf:3-4]()
*   [3 - Chapter 6 Stochastic Approximation.pdf:3-4]()
*   [3 - Chapter 7 Temporal-Difference Methods.pdf:3-4]()
*   [3 - Chapter 8 Value Function Methods.pdf:3-4]()
*   [3 - Chapter 9 Policy Gradient Methods.pdf:3-4]()
*   [3 - Chapter 10 Actor-Critic Methods.pdf:3-4]()
*   [Code for grid world/python_version/src/grid_world.py]()