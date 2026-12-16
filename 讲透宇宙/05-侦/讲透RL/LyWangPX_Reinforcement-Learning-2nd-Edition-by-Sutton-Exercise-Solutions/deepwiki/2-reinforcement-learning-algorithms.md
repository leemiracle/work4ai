<!-- source: DeepWiki mcp.deepwiki.com · repo LyWangPX/Reinforcement-Learning-2nd-Edition-by-Sutton-Exercise-Solutions · page 2 Reinforcement Learning Algorithms · fetched 2026-12-07 -->

# Reinforcement Learning Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chapter 6/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_6_rx.pdf](Chapter 6/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_6_rx.pdf)
- [Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb](Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb)
- [Chapter 8/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_8_rx.pdf](Chapter 8/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_8_rx.pdf)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides an overview of the key reinforcement learning algorithms implemented in this repository. These implementations correspond to the algorithms presented in Sutton & Barto's "Reinforcement Learning: An Introduction" (2nd Edition) and serve as practical examples to accompany the theoretical solutions provided in the repository.

For information about repository structure and organization, see [Overview](#1). For implementation case studies with detailed code analysis, see [Implementation Case Studies](#3).

## Algorithm Taxonomy

Reinforcement learning algorithms can be broadly categorized along several dimensions. The algorithms implemented in this repository cover a range of these categories:

```mermaid
flowchart TD
    subgraph "Reinforcement Learning Algorithms"
        RL["Reinforcement Learning Algorithms"]
        
        ModelFree["Model-Free Methods"]
        ModelBased["Model-Based Methods"]
        
        ValueBased["Value-Based Methods"]
        PolicyBased["Policy-Based Methods"]
        
        OnPolicy["On-Policy Methods"]
        OffPolicy["Off-Policy Methods"]
        
        RL --- ModelFree
        RL --- ModelBased
        RL --- ValueBased
        RL --- PolicyBased
        
        ValueBased --- TD["Temporal Difference Learning"]
        ValueBased --- DP["Dynamic Programming"]
        ValueBased --- MC["Monte Carlo Methods"]
        
        TD --- OnPolicy
        TD --- OffPolicy
        
        OnPolicy --- SARSA["SARSA"]
        OnPolicy --- ExpSARSA["Expected SARSA"]
        
        OffPolicy --- QLearning["Q-Learning"]
        
        ModelBased --- Planning["Planning Methods"]
        
        Planning --- DynaQ["Dyna-Q"]
        Planning --- DynaQPlus["Dyna-Q+"]
        
        MAB["Multi-Armed Bandits"] --- RL
        
        ET["Eligibility Traces"] --- RL
        ET --- SARSALambda["SARSA(λ)"]
        ET --- QLambda["Q(λ)"]
        ET --- TrueOnline["True Online TD(λ)"]
        
        classDef implemented fill:#fff,stroke:#333,stroke-width:2px
        class SARSA,QLearning,DynaQ,DynaQPlus,MAB,TD,DP,ExpSARSA,SARSALambda,QLambda implemented
    end
```

Sources: README.md, Chapter 6/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_6_rx.pdf, Chapter 8/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_8_rx.pdf

## Key Algorithm Categories

### Multi-Armed Bandits (Chapter 2)

Multi-armed bandits represent the simplest form of the reinforcement learning problem, where an agent must choose between k different actions (arms), each with unknown reward distributions.

#### Key Implementations:

- Epsilon-greedy action selection strategies
- Non-stationary problems with random walk reward distributions
- Action value estimation with various step-size parameters
- Optimistic initial values for exploration

```mermaid
flowchart LR
    subgraph "Multi-Armed Bandit Algorithms"
        MAB["Multi-Armed Bandit Problem"]
        
        MAB --> ActionSelection["Action Selection Strategies"]
        MAB --> Estimation["Value Estimation Methods"]
        
        ActionSelection --> EpsGreedy["Epsilon-Greedy"]
        ActionSelection --> UCB["Upper Confidence Bound"]
        ActionSelection --> GradientBandit["Gradient Bandit"]
        
        Estimation --> SampleAverage["Sample Average"]
        Estimation --> StepSize["Constant Step-Size"]
        Estimation --> NonStationary["Non-Stationary Tracking"]
        
        SampleAverage --> Init["Initial Value Selection"]
        Init --> Optimistic["Optimistic Initial Values"]
        Init --> Realistic["Realistic Initial Values"]
    end
```

Sources: README.md

### Dynamic Programming (Chapter 4)

Dynamic programming algorithms solve the reinforcement learning problem by iteratively improving value functions when a complete model of the environment is available.

#### Key Implementations:

- Policy evaluation (computing state values for a given policy)
- Policy improvement (greedifying a policy based on value function)
- Policy iteration (alternating between evaluation and improvement)
- Value iteration (combining evaluation and improvement into one operation)
- Applications to classic problems (car rental, gambler's problem)

```mermaid
flowchart TD
    subgraph "Dynamic Programming Methods"
        DP["Dynamic Programming"]
        
        DP --> PE["Policy Evaluation"]
        DP --> PI["Policy Improvement"]
        
        PE --> PolicyIter["Policy Iteration"]
        
        PI --> PolicyIter
        PI --> ValueIter["Value Iteration"]
        
        PolicyIter --> Problems["Applications"]
        ValueIter --> Problems
        
        Problems --> Gambler["Gambler's Problem"]
        Problems --> CarRental["Car Rental Problem"]
        Problems --> GridWorld["Grid World"]
    end
```

Sources: README.md

### Temporal Difference Learning (Chapter 6)

Temporal Difference (TD) learning methods combine ideas from Monte Carlo and Dynamic Programming to learn directly from experience without requiring a model of the environment.

#### Key Implementations:

- SARSA (on-policy TD control)
- Q-Learning (off-policy TD control)
- Expected SARSA
- n-step methods
- Windy Gridworld environment

```mermaid
flowchart TD
    subgraph "Temporal Difference Learning"
        TD["Temporal Difference Learning"]
        
        TD --> SARSA["SARSA (On-Policy)"]
        TD --> QLearning["Q-Learning (Off-Policy)"]
        TD --> ExpSARSA["Expected SARSA"]
        
        SARSA --> WindyGrid["Windy Gridworld"]
        QLearning --> WindyGrid
        ExpSARSA --> WindyGrid
        
        WindyGrid --> ActionSpaces["Action Space Variations"]
        ActionSpaces --> FourActions["4 Actions"]
        ActionSpaces --> EightActions["8 Actions"]
        ActionSpaces --> NineActions["9 Actions (King's Moves + Stay)"]
        
        WindyGrid --> WindTypes["Wind Types"]
        WindTypes --> DeterministicWind["Deterministic Wind"]
        WindTypes --> StochasticWind["Stochastic Wind"]
    end
```

Sources: Chapter 6/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_6_rx.pdf, README.md

### Planning and Learning with Models (Chapter 8)

These methods combine learning from experience with planning using a learned model of the environment.

#### Key Implementations:

- Dyna-Q (integrating planning, acting, and learning)
- Dyna-Q+ (adding exploration bonuses for changing environments)

```mermaid
flowchart TD
    subgraph "Planning and Learning"
        Planning["Planning and Learning"]
        
        Planning --> DynaQ["Dyna-Q"]
        Planning --> DynaQPlus["Dyna-Q+"]
        
        DynaQ --> Components["Components"]
        DynaQPlus --> Components
        
        Components --> DirectRL["Direct RL"]
        Components --> ModelLearning["Model Learning"]
        Components --> PlanningComp["Planning"]
        
        DynaQPlus --> ExplorationBonus["Exploration Bonus"]
        
        ExplorationBonus --> NonStationary["Non-Stationary Environments"]
        ExplorationBonus --> BlockingMaze["Blocking/Shortcut Maze"]
    end
```

Sources: Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb, Chapter 8/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_8_rx.pdf, README.md

### Eligibility Traces (Chapter 12)

Eligibility traces provide a way to bridge between TD and Monte Carlo methods, allowing for more efficient credit assignment over sequences of states.

#### Key Implementations:

- SARSA(λ)
- Q(λ)
- True Online TD(λ)

## Algorithm Implementations

### Dyna-Q and Dyna-Q+

The Dyna-Q algorithm combines direct reinforcement learning (like Q-learning) with planning using a learned model of the environment. Dyna-Q+ extends this with an exploration bonus to handle changing environments.

```mermaid
flowchart TD
    subgraph "Dyna-Q Implementation"
        DynaQAlgo["DynaQ Class"]
        
        DynaQAlgo --> init["__init__\nInitialize parameters"]
        DynaQAlgo --> greedy["greedy\nGreedy action selection"]
        DynaQAlgo --> epsGreedy["eps_greedy\nEpsilon-greedy action selection"]
        DynaQAlgo --> update["update\nUpdate Q-values"]
        DynaQAlgo --> modelUpdate["model_update\nUpdate environment model"]
        DynaQAlgo --> planning["planning\nPerform planning steps"]
        
        init --> params["alpha, gamma, epsilon, planning_n"]
        
        modelUpdate --> modelStore["model[state,action] = reward, next_state"]
        
        planning --> randomSample["Sample random (state, action) from model"]
        planning --> simulate["Simulate transition using model"]
        planning --> qUpdate["Update Q-values with simulated experience"]
        
        subgraph "DynaQ+ Extensions"
            DynaQPlusAlgo["DynaQPlus Class"]
            DynaQPlusAlgo --> taoDictInit["Initialize tau dictionary"]
            DynaQPlusAlgo --> epsGreedyPlus["Update tau values on action selection"]
            DynaQPlusAlgo --> bonus["bonus\nCalculate exploration bonus"]
            DynaQPlusAlgo --> planningPlus["Add exploration bonus to rewards"]
            
            bonus --> kSqrtTau["k * sqrt(tau[state,action])"]
        end
    end
```

Sources: Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb

#### Core DynaQ Algorithm

The DynaQ algorithm is implemented in the `DynaQ` class [Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb:93-138]():

1. **Direct RL**: Updates Q-values based on actual experiences
2. **Model Learning**: Builds a model of the environment by recording transitions
3. **Planning**: Uses the model to simulate experiences and update Q-values

```
Algorithm: Dyna-Q
1. Initialize Q(s,a) and Model(s,a) for all s ∈ S and a ∈ A
2. Loop forever:
   a. S ← current state
   b. A ← ε-greedy(S, Q)
   c. Take action A, observe reward R and next state S'
   d. Q(S,A) ← Q(S,A) + α[R + γ·max_a Q(S',a) - Q(S,A)]
   e. Model(S,A) ← R, S'
   f. Repeat n times:
      i. S_model ← random previously observed state
      ii. A_model ← random action previously taken in S_model
      iii. R, S' ← Model(S_model, A_model)
      iv. Q(S_model,A_model) ← Q(S_model,A_model) + α[R + γ·max_a Q(S',a) - Q(S_model,A_model)]
```

Key components of the implementation:

- The `model` is stored as a defaultdict with keys of `(state, action)` tuples and values of `(reward, next_state)` tuples
- Planning is performed by sampling random state-action pairs from the model and updating Q-values as if they were real experiences
- The `greedy` method handles the selection of actions with maximum Q-value, with random tie-breaking
- The `eps_greedy` method implements epsilon-greedy exploration

#### DynaQ+ Extension

The DynaQ+ algorithm extends DynaQ with an exploration bonus that encourages visiting states that haven't been visited recently. It is implemented in the `DynaQPlus` class [Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb:152-215]():

```
Extension for DynaQ+:
- Track τ(s,a): time since each state-action pair was last tried
- Add exploration bonus to rewards during planning: R + κ·√τ(s,a)
```

Key additions in DynaQ+:

- The `tao_dict` keeps track of how many time steps have passed since each state-action pair was last tried
- The `bonus` method calculates the exploration bonus based on the square root of the time elapsed
- During planning, the exploration bonus is added to the reward before updating Q-values

### Temporal Difference Learning Algorithms

#### SARSA (On-Policy TD Control)

SARSA (State-Action-Reward-State-Action) is an on-policy TD control algorithm that learns action-value functions.

```
Algorithm: SARSA
1. Initialize Q(s,a) arbitrarily for all s ∈ S, a ∈ A
2. For each episode:
   a. Initialize S
   b. Choose A from S using policy derived from Q (e.g., ε-greedy)
   c. For each step of episode:
      i. Take action A, observe R, S'
      ii. Choose A' from S' using policy derived from Q (e.g., ε-greedy)
      iii. Q(S,A) ← Q(S,A) + α[R + γQ(S',A') - Q(S,A)]
      iv. S ← S'; A ← A'
```

#### Q-Learning (Off-Policy TD Control)

Q-Learning is an off-policy TD control algorithm that learns the optimal action-value function independently of the policy being followed.

```
Algorithm: Q-Learning
1. Initialize Q(s,a) arbitrarily for all s ∈ S, a ∈ A
2. For each episode:
   a. Initialize S
   b. For each step of episode:
      i. Choose A from S using policy derived from Q (e.g., ε-greedy)
      ii. Take action A, observe R, S'
      iii. Q(S,A) ← Q(S,A) + α[R + γ·max_a Q(S',a) - Q(S,A)]
      iv. S ← S'
```

#### Expected SARSA

Expected SARSA is a variant of SARSA that uses the expected value of the next state-action pair instead of the sample.

```
Algorithm: Expected SARSA
1. Initialize Q(s,a) arbitrarily for all s ∈ S, a ∈ A
2. For each episode:
   a. Initialize S
   b. Choose A from S using policy derived from Q (e.g., ε-greedy)
   c. For each step of episode:
      i. Take action A, observe R, S'
      ii. Q(S,A) ← Q(S,A) + α[R + γ·∑_a π(a|S')·Q(S',a) - Q(S,A)]
      iii. Choose A' from S' using policy derived from Q (e.g., ε-greedy)
      iv. S ← S'; A ← A'
```

Sources: Chapter 6/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_6_rx.pdf

## Algorithm Comparison

The following table summarizes key characteristics of the major reinforcement learning algorithms implemented in this repository:

| Algorithm | Type | Model Required | Update Type | Policy | Key Feature |
|-----------|------|---------------|-------------|--------|-------------|
| Multi-Armed Bandits | Simple RL | No | Direct | Various | Exploration-exploitation tradeoff |
| Dynamic Programming | Value-based | Yes | Full Sweep | Derived | Requires complete model |
| SARSA | TD Control | No | Online | On-policy | Updates using actual next action |
| Q-Learning | TD Control | No | Online | Off-policy | Updates using max next action |
| Expected SARSA | TD Control | No | Online | Off-policy | Updates using expected next action |
| Dyna-Q | Planning + TD | Learned | Mixed | Off-policy | Combines direct RL with planning |
| Dyna-Q+ | Planning + TD | Learned | Mixed | Off-policy | Adds exploration bonus for changing environments |
| SARSA(λ) | TD + Eligibility Traces | No | Online | On-policy | Multi-step returns with eligibility traces |
| Q(λ) | TD + Eligibility Traces | No | Online | Off-policy | Multi-step returns with eligibility traces |

Sources: README.md, Chapter 6/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_6_rx.pdf, Chapter 8/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_8_rx.pdf

## Algorithm Selection Guide

Choosing the appropriate reinforcement learning algorithm depends on several factors:

```mermaid
flowchart TD
    start["Algorithm Selection"]
    
    start --> modelQ["Do you have a model of the environment?"]
    modelQ -->|"Yes"| dpQ["Is the model accurate and manageable?"]
    modelQ -->|"No"| modelLearningQ["Do you want to learn a model?"]
    
    dpQ -->|"Yes"| DP["Use Dynamic Programming"]
    dpQ -->|"No"| modelLearningQ
    
    modelLearningQ -->|"Yes"| dynaQ["Use Dyna-Q/Dyna-Q+"]
    modelLearningQ -->|"No"| policyQ["Are you concerned with following a specific policy?"]
    
    policyQ -->|"Yes"| onPolicyQ["On-policy learning with SARSA"]
    policyQ -->|"No"| offPolicyQ["Off-policy learning with Q-Learning"]
    
    onPolicyQ --> speedQ["Need faster learning?"]
    offPolicyQ --> speedQ
    
    speedQ -->|"Yes"| tracesQ["Use eligibility traces:\nSARSA(λ) or Q(λ)"]
    speedQ -->|"No"| regularTD["Standard TD methods"]
    
    subgraph "Environment Characteristics"
        nonStationaryQ["Is the environment non-stationary?"]
        nonStationaryQ -->|"Yes"| adaptiveAlgo["Consider adaptive methods:\n- Constant step size\n- Dyna-Q+"]
        nonStationaryQ -->|"No"| standardAlgo["Standard methods work well"]
    end
```

Sources: README.md, Chapter 6/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_6_rx.pdf, Chapter 8/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_8_rx.pdf

## Implementation Details

To understand the specific implementation of these algorithms in code, refer to the following files:

1. **Dyna-Q and Dyna-Q+**: [Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb]()
2. **Temporal Difference Learning**: Chapter 6 implementations
3. **Dynamic Programming**: Chapter 4 implementations
4. **Multi-Armed Bandits**: Chapter 2 implementations
5. **Eligibility Traces**: Chapter 12 implementations

For a deeper analysis of specific implementations, see [Implementation Case Studies](#3).

Sources: README.md

---

