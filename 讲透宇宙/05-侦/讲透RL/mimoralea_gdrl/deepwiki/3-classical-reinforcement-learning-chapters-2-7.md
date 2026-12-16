<!-- source: DeepWiki mcp.deepwiki.com · repo mimoralea/gdrl · page 3 Classical Reinforcement Learning (Chapters 2-7) · fetched 2026-11-13 -->

# Classical Reinforcement Learning (Chapters 2-7)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docker/Dockerfile](docker/Dockerfile)
- [notebooks/chapter_02/chapter-02.ipynb](notebooks/chapter_02/chapter-02.ipynb)
- [notebooks/chapter_03/chapter-03.ipynb](notebooks/chapter_03/chapter-03.ipynb)
- [notebooks/chapter_04/chapter-04.ipynb](notebooks/chapter_04/chapter-04.ipynb)
- [notebooks/chapter_05/chapter-05.ipynb](notebooks/chapter_05/chapter-05.ipynb)
- [notebooks/chapter_06/chapter-06.ipynb](notebooks/chapter_06/chapter-06.ipynb)
- [notebooks/chapter_07/chapter-07.ipynb](notebooks/chapter_07/chapter-07.ipynb)

</details>



## Purpose and Scope

This section covers the **tabular reinforcement learning** methods implemented in Chapters 2-7 of the repository. These chapters introduce fundamental RL algorithms that operate on discrete state and action spaces, where Q-values and policies can be stored in tables. The material progresses from basic MDP definitions through planning algorithms, exploration strategies, prediction methods, control algorithms, and efficiency improvements.

For deep RL methods that use neural network function approximation, see [Deep Reinforcement Learning (Chapters 8-12)](#4). For environment setup and dependencies required to run these notebooks, see [Environment Setup](#2).

**Sources:** [README.md:28-107](), [notebooks/chapter_02/chapter-02.ipynb:1-10](), [notebooks/chapter_03/chapter-03.ipynb:1-10]()

---

## Conceptual Progression

The classical RL chapters follow a pedagogical sequence that builds from foundational concepts to advanced techniques:

```mermaid
graph TD
    Ch2["Chapter 2: MDP Foundations<br/>Environments & State Spaces"]
    Ch3["Chapter 3: Planning Methods<br/>policy_evaluation, policy_improvement<br/>Policy Iteration, Value Iteration"]
    Ch4["Chapter 4: Exploration Strategies<br/>epsilon_greedy, optimistic_initialization<br/>UCB, Bayesian"]
    Ch5["Chapter 5: Prediction<br/>Monte Carlo, TD, n-step TD, TD(λ)"]
    Ch6["Chapter 6: Control<br/>MC Control, SARSA, Q-Learning<br/>Double Q-Learning"]
    Ch7["Chapter 7: Efficiency<br/>SARSA(λ), Q(λ)<br/>Dyna-Q, Trajectory Sampling"]
    
    Ch2 -->|"Define P dictionary<br/>(transition dynamics)"| Ch3
    Ch2 -->|"Bandit problems"| Ch4
    Ch3 -->|"Iterative evaluation"| Ch5
    Ch4 -->|"Action selection"| Ch5
    Ch5 -->|"Value estimation"| Ch6
    Ch6 -->|"Policy optimization"| Ch7
    
    Ch3 -.->|"Model-based<br/>(P known)"| Planning[Planning Branch]
    Ch5 -.->|"Model-free<br/>(P unknown)"| Learning[Learning Branch]
    Ch6 -.-> Learning
    Ch7 -.-> Learning
```

**Key Decision Points:**
- **Planning vs Learning**: Chapters 2-3 assume full knowledge of environment dynamics `P`, while Chapters 5-7 learn from experience
- **Prediction vs Control**: Chapter 5 focuses on policy evaluation (prediction), while Chapter 6 optimizes policies (control)
- **On-policy vs Off-policy**: SARSA (on-policy) learns about the policy being executed, Q-Learning (off-policy) learns about the optimal policy regardless of behavior

**Sources:** [README.md:48-107](), Diagram 2 and Diagram 4 from high-level architecture

---

## MDP Representation: The P Dictionary

All environments in Chapters 2-7 use a consistent **MDP representation** through the `P` dictionary structure:

```mermaid
graph LR
    P["P: Dict[state, Dict[action, List[Tuple]]]"]
    P --> State["state: int"]
    State --> Action["action: int"]
    Action --> Transitions["List of (prob, next_state, reward, done)"]
    Transitions --> T1["(0.8, 2, 1.0, True)"]
    Transitions --> T2["(0.2, 0, 0.0, True)"]
```

**Structure:**
- `P[s][a]` returns a list of possible transitions from state `s` taking action `a`
- Each tuple contains: `(probability, next_state, reward, done)`
- `done` is a boolean indicating terminal states

**Example from BanditSlipperyWalk:**
```python
P = {
    1: {
        0: [(0.8, 0, 0.0, True), (0.2, 2, 1.0, True)],
        1: [(0.8, 2, 1.0, True), (0.2, 0, 0.0, True)]
    }
}
```

This means: From state 1, action 0 moves to state 0 with 80% probability (reward=0) or state 2 with 20% probability (reward=1).

**Sources:** [notebooks/chapter_02/chapter-02.ipynb:31-103](), [notebooks/chapter_03/chapter-03.ipynb:8-10]()

---

## Chapter 2: MDP Foundations

### Environment Suite

Chapter 2 introduces several educational environments with increasing complexity:

| Environment | States | Stochastic | Description |
|------------|--------|-----------|-------------|
| **BanditWalk** | 3 (1 non-terminal) | No | Single decision: left→lose, right→win |
| **BanditSlipperyWalk** | 3 (1 non-terminal) | Yes (80% success) | Stochastic version of BanditWalk |
| **WalkThree** | 5 (3 non-terminal) | No | Linear walk: T-1-2-3-T |
| **SlipperyWalkThree** | 5 (3 non-terminal) | Yes (50% forward, 33% stay, 17% back) | Multi-step stochastic walk |
| **SlipperyWalkFive** | 7 (5 non-terminal) | Yes | Longer version for policy evaluation |
| **RandomWalk** | 7 (5 non-terminal) | Stochastic | Classic random walk problem |
| **FrozenLake** | 16 (4x4 grid) | Yes (33% intended, 33% each perpendicular) | Gridworld navigation |
| **Gridworld-v0** | 12 (3x4 grid) | No | Russell & Norvig's AIMA gridworld |

**Common Characteristics:**
- All use the `P` dictionary format
- Terminal states are absorbing (all actions loop back to self)
- Most have sparse rewards (only at goal states)
- Action spaces are discrete: 2 actions for walks (LEFT=0, RIGHT=1), 4 for grids (LEFT=0, DOWN=1, RIGHT=2, UP=3)

**Sources:** [notebooks/chapter_02/chapter-02.ipynb:31-297](), [README.md:48-58]()

---

## Chapter 3: Planning Methods

### Core Algorithms

When the environment dynamics `P` are **fully known**, planning algorithms can compute optimal policies without interaction:

```mermaid
graph TB
    subgraph "Policy Iteration"
        PE1["policy_evaluation(pi, P, gamma, theta)"]
        PI1["policy_improvement(V, P, gamma)"]
        PE1 -->|"Returns V"| PI1
        PI1 -->|"Returns new_pi"| PE1
        PI1 --> Converge{Policy<br/>changed?}
        Converge -->|No| Optimal1["Optimal Policy π*"]
        Converge -->|Yes| PE1
    end
    
    subgraph "Value Iteration"
        VI["Iterate: V[s] = max_a Σ P[s][a] * (r + γ*V[s'])"]
        VI --> VIConverge{"|V - prev_V|<br/>< theta?"}
        VIConverge -->|No| VI
        VIConverge -->|Yes| Extract["pi = argmax_a Q(s,a)"]
        Extract --> Optimal2["Optimal Policy π*"]
    end
    
    Init[/"Known P, gamma, theta"/] --> PE1
    Init --> VI
```

### policy_evaluation Function

Iteratively computes the state-value function `V` for a given policy `pi`:

**Implementation:** [notebooks/chapter_03/chapter-03.ipynb:175-189]()

```python
def policy_evaluation(pi, P, gamma=1.0, theta=1e-10):
    prev_V = np.zeros(len(P), dtype=np.float64)
    while True:
        V = np.zeros(len(P), dtype=np.float64)
        for s in range(len(P)):
            for prob, next_state, reward, done in P[s][pi(s)]:
                V[s] += prob * (reward + gamma * prev_V[next_state] * (not done))
        if np.max(np.abs(prev_V - V)) < theta:
            break
        prev_V = V.copy()
    return V
```

**Key Details:**
- Uses Bellman expectation equation: `V(s) = Σ P(s'|s,π(s)) [r + γV(s')]`
- Converges when maximum change across all states < `theta`
- The `(not done)` term zeros out bootstrapping from terminal states

### policy_improvement Function

Generates a greedy policy with respect to current value function:

**Implementation:** [notebooks/chapter_03/chapter-03.ipynb:220-231]()

```python
def policy_improvement(V, P, gamma=1.0):
    Q = np.zeros((len(P), len(P[0])), dtype=np.float64)
    for s in range(len(P)):
        for a in range(len(P[s])):
            for prob, next_state, reward, done in P[s][a]:
                Q[s][a] += prob * (reward + gamma * V[next_state] * (not done))
    new_pi = lambda s: {s:a for s, a in enumerate(np.argmax(Q, axis=1))}[s]
    return new_pi
```

**Process:**
1. Compute action-value function `Q(s,a)` for all state-action pairs
2. Return greedy policy: `π(s) = argmax_a Q(s,a)`

### value_iteration Function

Combines evaluation and improvement in a single sweep (used across multiple chapters):

**Implementation:** [notebooks/chapter_07/chapter-07.ipynb:65-77]()

```python
def value_iteration(P, gamma=1.0, theta=1e-10):
    V = np.zeros(len(P), dtype=np.float64)
    while True:
        Q = np.zeros((len(P), len(P[0])), dtype=np.float64)
        for s in range(len(P)):
            for a in range(len(P[s])):
                for prob, next_state, reward, done in P[s][a]:
                    Q[s][a] += prob * (reward + gamma * V[next_state] * (not done))
        if np.max(np.abs(V - np.max(Q, axis=1))) < theta:
            break
        V = np.max(Q, axis=1)
    pi = lambda s: {s:a for s, a in enumerate(np.argmax(Q, axis=1))}[s]
    return Q, V, pi
```

**Efficiency:** Value iteration typically converges faster than policy iteration because it updates values more aggressively.

**Sources:** [notebooks/chapter_03/chapter-03.ipynb:175-299](), [README.md:59-66](), [notebooks/chapter_07/chapter-07.ipynb:65-77]()

---

## Chapter 4: Exploration Strategies

### The Exploration-Exploitation Dilemma

Multi-armed bandit problems (single-state MDPs) highlight the fundamental tradeoff:

```mermaid
graph LR
    Agent[Agent] -->|"Select action"| Bandit["Bandit Environment<br/>(BanditTwoArmedUniform)"]
    Bandit -->|"Return reward"| Agent
    
    Agent --> Explore["Exploration:<br/>Try different actions<br/>to learn Q(a)"]
    Agent --> Exploit["Exploitation:<br/>Choose argmax Q(a)<br/>to maximize reward"]
    
    Explore -.->|Conflict| Exploit
```

### Strategy Implementations

| Strategy | Function | Key Parameters | Behavior |
|----------|----------|----------------|----------|
| **Pure Exploration** | `pure_exploration` | None | Random action every step |
| **Pure Exploitation** | `pure_exploitation` | None | Always `argmax Q` |
| **ε-Greedy** | `epsilon_greedy` | `epsilon` | Random with prob ε, else greedy |
| **Linear Decay ε-Greedy** | `lin_dec_epsilon_greedy` | `init_epsilon`, `min_epsilon`, `decay_ratio` | Linear ε decay over episodes |
| **Exponential Decay ε-Greedy** | `exp_dec_epsilon_greedy` | `init_epsilon`, `min_epsilon`, `decay_ratio` | Exponential ε decay |
| **Optimistic Initialization** | `optimistic_initialization` | `optimistic_estimate`, `initial_count` | Initialize Q(a) > true values to encourage exploration |

**ε-Greedy Implementation:** [notebooks/chapter_04/chapter-04.ipynb:133-161]()

```python
def epsilon_greedy(env, epsilon=0.01, n_episodes=1000):
    Q = np.zeros((env.action_space.n), dtype=np.float64)
    N = np.zeros((env.action_space.n), dtype=np.int)
    # ...
    for e in range(n_episodes):
        if np.random.uniform() > epsilon:
            action = np.argmax(Q)
        else:
            action = np.random.randint(len(Q))
        # ... update Q[action] with incremental mean
```

**Update Rule:** All strategies use incremental mean updates:
```
Q[a] = Q[a] + (reward - Q[a]) / N[a]
```
where `N[a]` counts visits to action `a`.

**Sources:** [notebooks/chapter_04/chapter-04.ipynb:66-283](), [README.md:67-79]()

---

## Chapter 5: Prediction Methods

### Monte Carlo vs Temporal Difference

Prediction methods estimate the value function `V(s)` under a given policy without knowing `P`:

```mermaid
graph TB
    subgraph "Monte Carlo Methods"
        MCStart[Episode Start] --> MCStep["Execute policy until termination"]
        MCStep --> MCReturn["Compute total return G"]
        MCReturn --> MCUpdate["Update V(s) using G"]
        MCUpdate --> MCVariant{Variant}
        MCVariant -->|"First-visit"| MCFV["Update only first<br/>occurrence of each state"]
        MCVariant -->|"Every-visit"| MCEV["Update every<br/>occurrence"]
    end
    
    subgraph "Temporal Difference Methods"
        TDStart[Step] --> TDObserve["Observe (s, r, s')"]
        TDObserve --> TDUpdate["V(s) += α[r + γV(s') - V(s)]"]
        TDUpdate --> TDVariant{Variant}
        TDVariant -->|"TD(0)"| TD0["1-step bootstrapping"]
        TDVariant -->|"n-step TD"| TDN["n-step return:<br/>G = r₁ + γr₂ + ... + γⁿV(sₙ)"]
        TDVariant -->|"TD(λ)"| TDL["Eligibility traces:<br/>blend all n-step returns"]
    end
```

**Key Differences:**

| Aspect | Monte Carlo | Temporal Difference |
|--------|-------------|---------------------|
| **Update Timing** | End of episode | Every step |
| **Bootstrapping** | No (uses complete returns) | Yes (uses value estimates) |
| **Bias/Variance** | Unbiased, high variance | Biased (early), low variance |
| **Episodic Requirement** | Yes | No (can handle continuing tasks) |

### Prediction Algorithm Implementations

**TD(0) Learning:**

The fundamental temporal difference update uses immediate reward plus bootstrapped next-state value:

**Implementation Pattern:** [notebooks/chapter_05/chapter-05.ipynb:284-414]()

```python
# TD(0) core update (simplified)
for episode in range(n_episodes):
    state = env.reset()
    while not done:
        action = pi(state)
        next_state, reward, done, _ = env.step(action)
        
        # TD target: r + γV(s')
        td_target = reward + gamma * V[next_state] * (not done)
        td_error = td_target - V[state]
        V[state] += alpha * td_error
        
        state = next_state
```

**TD(λ) with Eligibility Traces:**

Eligibility traces enable efficient credit assignment by blending n-step returns:

**Implementation:** [notebooks/chapter_05/chapter-05.ipynb:665-767]()

```python
def td_lambda(pi, env, gamma, init_alpha, min_alpha, alpha_decay_ratio, 
              lambda_param, n_episodes):
    V = np.zeros(nS, dtype=np.float64)
    E = np.zeros(nS, dtype=np.float64)  # Eligibility traces
    
    for episode in range(n_episodes):
        E.fill(0)  # Reset traces at episode start
        state = env.reset()
        
        while not done:
            action = pi(state)
            next_state, reward, done, _ = env.step(action)
            
            td_error = reward + gamma * V[next_state] * (not done) - V[state]
            E[state] += 1  # Accumulating traces
            
            V += alpha * td_error * E  # Update all states
            E *= gamma * lambda_param  # Decay traces
            
            state = next_state
```

**Trace Parameters:**
- `lambda_param = 0`: Reduces to TD(0)
- `lambda_param = 1`: Approaches Monte Carlo
- `0 < lambda_param < 1`: Trades off bias and variance

**Sources:** [notebooks/chapter_05/chapter-05.ipynb:284-767](), [README.md:80-88]()

---

## Chapter 6: Control Methods

### From Prediction to Control

Control algorithms extend prediction to **policy optimization** by alternating between policy evaluation and improvement:

```mermaid
graph TB
    subgraph "On-Policy: SARSA"
        S1["Execute action from π"]
        S2["Observe (s, a, r, s', a')"]
        S3["Q(s,a) += α[r + γQ(s',a') - Q(s,a)]"]
        S4["Improve π from Q<br/>(ε-greedy)"]
        S1 --> S2 --> S3 --> S4 --> S1
        S4 -.->|"Updates same<br/>policy used to<br/>generate data"| S1
    end
    
    subgraph "Off-Policy: Q-Learning"
        Q1["Execute action from π<br/>(e.g., ε-greedy)"]
        Q2["Observe (s, a, r, s')"]
        Q3["Q(s,a) += α[r + γ max Q(s',a') - Q(s,a)]"]
        Q4["Improve π from Q<br/>(ε-greedy)"]
        Q1 --> Q2 --> Q3 --> Q4 --> Q1
        Q3 -.->|"Uses max Q(s',·)<br/>not actual a'"| Q3
    end
    
    Init[/"Initialize Q, π"/] --> S1
    Init --> Q1
```

### Algorithm Comparison

| Algorithm | Type | Update Rule | Key Feature |
|-----------|------|-------------|-------------|
| **MC Control** | On-policy | `Q(s,a) += α[G - Q(s,a)]` | Uses complete episode returns |
| **SARSA** | On-policy | `Q(s,a) += α[r + γQ(s',a') - Q(s,a)]` | Learns about policy being executed |
| **Q-Learning** | Off-policy | `Q(s,a) += α[r + γ max_a' Q(s',a') - Q(s,a)]` | Learns optimal Q regardless of behavior |
| **Double Q-Learning** | Off-policy | Uses two Q-tables to reduce overestimation | Addresses maximization bias |

### SARSA Implementation

**State-Action-Reward-State-Action** learning:

**Implementation:** [notebooks/chapter_06/chapter-06.ipynb:478-601]()

```python
def sarsa(env, gamma, init_alpha, min_alpha, alpha_decay_ratio, 
          init_epsilon, min_epsilon, epsilon_decay_ratio, n_episodes):
    Q = np.zeros((nS, nA), dtype=np.float64)
    
    for e in range(n_episodes):
        state = env.reset()
        action = e_greedy_action(state, Q, epsilon)
        
        while not done:
            next_state, reward, done, _ = env.step(action)
            next_action = e_greedy_action(next_state, Q, epsilon)
            
            # SARSA update: uses actual next action
            td_target = reward + gamma * Q[next_state, next_action] * (not done)
            td_error = td_target - Q[state, action]
            Q[state, action] += alpha * td_error
            
            state = next_state
            action = next_action
```

### Q-Learning Implementation

Off-policy TD control using greedy action selection in the update:

**Implementation:** [notebooks/chapter_06/chapter-06.ipynb:684-794]()

```python
def q_learning(env, gamma, init_alpha, min_alpha, alpha_decay_ratio, 
               init_epsilon, min_epsilon, epsilon_decay_ratio, n_episodes):
    Q = np.zeros((nS, nA), dtype=np.float64)
    
    for e in range(n_episodes):
        state = env.reset()
        
        while not done:
            action = e_greedy_action(state, Q, epsilon)
            next_state, reward, done, _ = env.step(action)
            
            # Q-Learning update: uses max over next actions
            td_target = reward + gamma * np.max(Q[next_state]) * (not done)
            td_error = td_target - Q[state, action]
            Q[state, action] += alpha * td_error
            
            state = next_state
```

**Critical Difference:** SARSA uses `Q[next_state, next_action]` while Q-Learning uses `max Q[next_state]`, making Q-Learning learn about the optimal policy independent of the behavior policy.

**Sources:** [notebooks/chapter_06/chapter-06.ipynb:478-963](), [README.md:89-97]()

---

## Chapter 7: Efficiency Improvements

### Advanced Techniques

Chapter 7 combines concepts from previous chapters to accelerate learning:

```mermaid
graph TB
    subgraph "Eligibility Traces"
        ET["Eligibility Traces<br/>(from Ch5)"]
        SARSAL["SARSA(λ)<br/>sarsa_lambda()"]
        QL["Q(λ)<br/>q_lambda()"]
        ET --> SARSAL
        ET --> QL
        
        SARSAL --> Replace["Replacing traces:<br/>E(s,a) = 1"]
        SARSAL --> Accum["Accumulating traces:<br/>E(s,a) += 1"]
        QL --> Replace
        QL --> Accum
    end
    
    subgraph "Model-Based Methods"
        Model["Learn model T(s,a,s')<br/>from experience"]
        Planning["Planning:<br/>Sample from model"]
        Model --> Planning
        
        Planning --> DynaQ["Dyna-Q:<br/>Uniform sampling"]
        Planning --> TrajSamp["Trajectory Sampling:<br/>On-policy sampling"]
    end
    
    Learning["Direct RL<br/>(Q-Learning)"] --> DynaQ
    DynaQ -->|"Alternate:<br/>1. Real step<br/>2. n planning steps"| Hybrid["Hybrid Learning"]
```

### SARSA(λ) Implementation

Extends SARSA with eligibility traces for multi-step credit assignment:

**Implementation:** [notebooks/chapter_07/chapter-07.ipynb:597-763]()

```python
def sarsa_lambda(env, gamma, init_alpha, min_alpha, alpha_decay_ratio, 
                 init_epsilon, min_epsilon, epsilon_decay_ratio, 
                 lambda_param, replacing_traces, n_episodes):
    Q = np.zeros((nS, nA), dtype=np.float64)
    E = np.zeros((nS, nA), dtype=np.float64)
    
    for e in range(n_episodes):
        E.fill(0)  # Reset traces
        state, action = env.reset(), e_greedy_action(...)
        
        while not done:
            next_state, reward, done, _ = env.step(action)
            next_action = e_greedy_action(next_state, Q, epsilon)
            
            td_error = reward + gamma * Q[next_state, next_action] * (not done) - Q[state, action]
            
            if replacing_traces:
                E[state, action] = 1  # Reset trace
            else:
                E[state, action] += 1  # Accumulate trace
            
            Q += alpha * td_error * E  # Update all Q-values
            E *= gamma * lambda_param  # Decay all traces
            
            state, action = next_state, next_action
```

**Trace Types:**
- **Replacing:** `E(s,a) = 1` when (s,a) visited, prevents overweighting loops
- **Accumulating:** `E(s,a) += 1` when (s,a) visited, counts visit frequency

### Dyna-Q: Integrated Planning and Learning

Combines direct RL with model-based planning:

**Implementation:** [notebooks/chapter_07/chapter-07.ipynb:1068-1250]()

```python
def dyna_q(env, gamma, init_alpha, min_alpha, alpha_decay_ratio, 
           init_epsilon, min_epsilon, epsilon_decay_ratio, 
           n_planning_updates, n_episodes):
    Q = np.zeros((nS, nA), dtype=np.float64)
    model = {}  # Dictionary storing (s,a) -> (r, s')
    
    for e in range(n_episodes):
        state = env.reset()
        
        while not done:
            # Direct RL step
            action = e_greedy_action(state, Q, epsilon)
            next_state, reward, done, _ = env.step(action)
            
            # Update Q from real experience
            td_target = reward + gamma * np.max(Q[next_state]) * (not done)
            Q[state, action] += alpha * (td_target - Q[state, action])
            
            # Update model
            if state not in model:
                model[state] = {}
            model[state][action] = (reward, next_state)
            
            # Planning: n updates from model
            for _ in range(n_planning_updates):
                s = random.choice(list(model.keys()))
                a = random.choice(list(model[s].keys()))
                r, sp = model[s][a]
                Q[s, a] += alpha * (r + gamma * np.max(Q[sp]) - Q[s, a])
            
            state = next_state
```

**Key Idea:** For each real environment step, perform `n_planning_updates` simulated steps using the learned model, dramatically improving sample efficiency.

**Trajectory Sampling:** An alternative planning strategy that samples state-action pairs on-policy from the current policy, rather than uniformly (Dyna-Q).

**Sources:** [notebooks/chapter_07/chapter-07.ipynb:597-1353](), [README.md:98-107]()

---

## Shared Utility Functions

All chapters 3-7 share common utility functions for evaluation and visualization:

### Core Utilities

**Function** | **Purpose** | **File** | **Lines**
---|---|---|---
`value_iteration` | Compute optimal policy from `P` | chapter_07/chapter-07.ipynb | 65-77
`policy_evaluation` | Iteratively evaluate policy | chapter_05/chapter-05.ipynb | 62-72
`print_policy` | Display policy with action symbols | chapter_03/chapter-03.ipynb | 39-50
`print_state_value_function` | Display V(s) grid | chapter_03/chapter-03.ipynb | 58-68
`print_action_value_function` | Display Q(s,a) table | chapter_03/chapter-03.ipynb | 76-88
`probability_success` | Measure goal-reaching rate | chapter_03/chapter-03.ipynb | 97-107
`mean_return` | Measure average episode return | chapter_03/chapter-03.ipynb | 115-126
`rmse` | Compute root mean squared error | chapter_05/chapter-05.ipynb | 176-177
`moving_average` | Smooth metric curves | chapter_06/chapter-06.ipynb | 210-213
`decay_schedule` | Generate hyperparameter schedules | chapter_05/chapter-05.ipynb | 268-276
`plot_value_function` | Visualize V convergence | chapter_05/chapter-05.ipynb | 186-233

### Decay Schedule Function

Used extensively for learning rate (`alpha`) and exploration (`epsilon`) annealing:

**Implementation:** [notebooks/chapter_05/chapter-05.ipynb:268-276]()

```python
def decay_schedule(init_value, min_value, decay_ratio, max_steps, 
                   log_start=-2, log_base=10):
    decay_steps = int(max_steps * decay_ratio)
    rem_steps = max_steps - decay_steps
    values = np.logspace(log_start, 0, decay_steps, base=log_base, endpoint=True)[::-1]
    values = (values - values.min()) / (values.max() - values.min())
    values = (init_value - min_value) * values + min_value
    values = np.pad(values, (0, rem_steps), 'edge')
    return values
```

**Parameters:**
- `init_value`: Starting value (e.g., α=0.5, ε=1.0)
- `min_value`: Minimum value (e.g., α=0.01, ε=0.01)
- `decay_ratio`: Fraction of episodes for decay (e.g., 0.5 means decay over first half)
- Returns array of length `max_steps` with logarithmic decay followed by constant `min_value`

**Sources:** [notebooks/chapter_03/chapter-03.ipynb:39-126](), [notebooks/chapter_05/chapter-05.ipynb:62-276](), [notebooks/chapter_06/chapter-06.ipynb:210-213](), [notebooks/chapter_07/chapter-07.ipynb:65-77]()

---

## Algorithm Taxonomy

### Classification by Learning Type

```mermaid
graph TB
    Classical["Classical RL<br/>(Tabular Methods)"]
    
    Classical --> ModelKnown{Model<br/>Known?}
    
    ModelKnown -->|Yes| Planning["Planning<br/>(Ch 3)"]
    ModelKnown -->|No| Learning["Learning from Experience<br/>(Ch 5-7)"]
    
    Planning --> PI["Policy Iteration<br/>policy_evaluation + policy_improvement"]
    Planning --> VI["Value Iteration<br/>value_iteration()"]
    
    Learning --> Task{Task Type}
    
    Task -->|Prediction| Pred["Chapter 5"]
    Task -->|Control| Ctrl["Chapter 6-7"]
    
    Pred --> MC["Monte Carlo<br/>first-visit, every-visit"]
    Pred --> TD["TD Methods<br/>TD(0), n-step TD, TD(λ)"]
    
    Ctrl --> Policy{Policy<br/>Type}
    
    Policy -->|On-Policy| OnPol["SARSA<br/>SARSA(λ)"]
    Policy -->|Off-Policy| OffPol["Q-Learning<br/>Q(λ)<br/>Double Q-Learning"]
    
    Ctrl --> ModelLearned["Model-Based<br/>(Ch 7)"]
    ModelLearned --> DynaQ["Dyna-Q<br/>Trajectory Sampling"]
```

### Hyperparameters Across Algorithms

**Common Parameters:**

| Parameter | Symbol | Typical Range | Purpose |
|-----------|--------|---------------|---------|
| **Discount Factor** | `gamma` | 0.9-0.99 | Weight future rewards |
| **Learning Rate** | `alpha` | 0.01-0.5 (decaying) | Step size for updates |
| **Exploration Rate** | `epsilon` | 0.01-1.0 (decaying) | Probability of random action |
| **Trace Decay** | `lambda_param` | 0.0-1.0 | Eligibility trace decay rate |
| **Convergence Threshold** | `theta` | 1e-10 | Planning convergence criteria |
| **Planning Steps** | `n_planning_updates` | 5-50 | Dyna-Q planning iterations per real step |

**Typical Decay Schedules:**
- `alpha`: `init_alpha=0.5`, `min_alpha=0.01`, `decay_ratio=0.5`
- `epsilon`: `init_epsilon=1.0`, `min_epsilon=0.01`, `decay_ratio=0.5`

**Sources:** [notebooks/chapter_06/chapter-06.ipynb:302-312](), [notebooks/chapter_07/chapter-07.ipynb:450-460]()

---

## Evaluation Workflow

### Standard Evaluation Pattern

All control algorithms follow this training and evaluation pattern:

```mermaid
graph LR
    Train["Training Loop<br/>(n_episodes)"]
    TrackPI["Track Policy<br/>pi_track[]"]
    TrackV["Track Values<br/>V_track[]"]
    
    Train --> TrackPI
    Train --> TrackV
    
    TrackPI --> Metrics["get_metrics_from_tracks()"]
    TrackV --> RMSE["rmse(V_track[-1], V_true)"]
    
    Metrics --> Success["success_rate_ma"]
    Metrics --> Return["mean_return_ma"]
    Metrics --> Regret["mean_regret_ma"]
    
    Success --> Plot["Plot Learning Curves"]
    Return --> Plot
    Regret --> Plot
    RMSE --> Plot
```

**Key Evaluation Functions:**

1. **`get_policy_metrics(env, gamma, pi, goal_state, optimal_Q, n_episodes, max_steps)`**
   - Rolls out policy for `n_episodes`
   - Returns: success rate, mean return, mean regret
   - Implementation: [notebooks/chapter_06/chapter-06.ipynb:143-166]()

2. **`get_metrics_from_tracks(env, gamma, goal_state, optimal_Q, pi_track, coverage)`**
   - Evaluates subset of policies from `pi_track` (for efficiency)
   - Applies moving average smoothing
   - Returns time series of metrics
   - Implementation: [notebooks/chapter_06/chapter-06.ipynb:174-192]()

3. **`rmse(x, y, dp)`**
   - Compares estimated values to true values
   - Lower RMSE = better approximation
   - Implementation: [notebooks/chapter_06/chapter-06.ipynb:200-201]()

**Sources:** [notebooks/chapter_06/chapter-06.ipynb:143-213](), [notebooks/chapter_07/chapter-07.ipynb:175-193]()

---

## Key Insights from Classical RL

### Fundamental Tradeoffs

1. **Planning vs Learning**
   - Planning requires model knowledge but is sample-efficient
   - Learning is model-free but requires many environment interactions
   - Dyna-Q bridges these by learning a model and using it for planning

2. **Bias-Variance in Prediction**
   - Monte Carlo: unbiased but high variance (complete returns)
   - TD(0): biased initially but low variance (bootstrapping)
   - TD(λ): interpolates between MC (λ=1) and TD(0) (λ=0)

3. **On-Policy vs Off-Policy**
   - On-policy (SARSA): safer, learns about policy being executed
   - Off-policy (Q-Learning): more aggressive, learns optimal policy directly
   - Off-policy enables experience replay and learning from demonstrations

4. **Exploration Strategies**
   - ε-greedy: simple but suboptimal
   - Decay schedules: balance exploration early, exploitation late
   - Optimistic initialization: natural exploration through optimism

### Limitations of Tabular Methods

These chapters assume:
- **Discrete state/action spaces**: Can enumerate all states
- **Moderate size**: Tables fit in memory (e.g., FrozenLake has only 16 states)
- **Full observability**: Agent knows exact state

For large/continuous spaces, see [Deep Reinforcement Learning](#4) which uses neural networks for function approximation.

**Sources:** README.md, All chapter notebooks (conceptual analysis)

---

## Summary Table: Algorithm Coverage by Chapter

| Chapter | Algorithms | Key Concepts | Environment Interaction |
|---------|-----------|--------------|------------------------|
| **2** | None (definitions only) | MDPs, `P` dictionary, states, actions, rewards, transitions | N/A |
| **3** | `policy_evaluation`, `policy_improvement`, Policy Iteration, `value_iteration` | Planning, Bellman equations, convergence | No interaction (uses `P`) |
| **4** | `epsilon_greedy`, `optimistic_initialization`, UCB, Bayesian | Exploration-exploitation, regret, bandit problems | Bandits (single state) |
| **5** | Monte Carlo, `td_0`, `n_step_td`, `td_lambda` | Prediction, bootstrapping, eligibility traces | Multi-state MDPs |
| **6** | `mc_control`, `sarsa`, `q_learning`, `double_q_learning` | Control, on/off-policy, greedy policy improvement | Multi-state MDPs |
| **7** | `sarsa_lambda`, `q_lambda`, `dyna_q`, Trajectory Sampling | Eligibility traces in control, model-based RL, planning | Multi-state MDPs with model learning |

**Sources:** [README.md:48-107]()

---

