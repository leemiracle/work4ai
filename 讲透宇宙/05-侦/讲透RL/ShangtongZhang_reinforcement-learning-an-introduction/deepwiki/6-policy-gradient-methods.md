<!-- source: DeepWiki mcp.deepwiki.com · repo ShangtongZhang/reinforcement-learning-an-introduction · page 6 Policy Gradient Methods · fetched 2026-11-13 -->

# Policy Gradient Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter13/short_corridor.py](chapter13/short_corridor.py)
- [images/figure_12_10.png](images/figure_12_10.png)
- [images/figure_12_11.png](images/figure_12_11.png)
- [images/figure_13_1.png](images/figure_13_1.png)
- [images/figure_13_2.png](images/figure_13_2.png)

</details>



Policy Gradient Methods are a class of reinforcement learning algorithms that directly optimize the policy without necessarily maintaining a value function. Unlike value-based methods (such as Q-learning, covered in [Temporal Difference Learning](#3.3)), these methods parameterize the policy directly and update the parameters to maximize expected return. This page documents the implementation of policy gradient methods in the repository, specifically the REINFORCE algorithm (with and without baseline) applied to the Short Corridor problem from Sutton & Barto's textbook.

Sources: [chapter13/short_corridor.py]()

## The Short Corridor Environment

The Short Corridor environment is a simple 4-state Markov Decision Process (MDP) designed to demonstrate challenges for reinforcement learning algorithms. Its counterintuitive transition dynamics make it particularly difficult for value-based methods.

```mermaid
graph LR
    subgraph "Short Corridor Environment"
        S0["State 0"]
        S1["State 1"]
        S2["State 2"]
        S3["State 3/Terminal"]
        
        S0 -->|"Right"| S1
        S0 -->|"Left"| S0
        S1 -->|"Right"| S0
        S1 -->|"Left"| S2
        S2 -->|"Right"| S3
        S2 -->|"Left"| S1
    end
```

The environment has the following characteristics:
- 4 states (numbered 0-3), with state 3 being terminal
- 2 possible actions: left and right
- In states 0 and 2, actions behave normally (right moves to the next state, left to the previous)
- In state 1, actions have opposite effects (right moves back to state 0, left moves forward to state 2)
- Reward is -1 for each step until the terminal state is reached

This "switched action" dynamic in state 1 creates a challenge for value-based methods because it introduces local optima in the policy space.

The `ShortCorridor` class implements this environment with methods for resetting the environment and taking steps based on the chosen action.

Sources: [chapter13/short_corridor.py:26-58]()

## REINFORCE Algorithm

The REINFORCE algorithm is a Monte-Carlo Policy Gradient method that updates policy parameters based on complete episodes. It follows the gradient of the expected return with respect to the policy parameters.

```mermaid
flowchart TD
    subgraph "REINFORCE Algorithm Flow"
        Init["Initialize policy parameters θ"]
        GenEp["Generate episode using π_θ"]
        CalcG["Calculate returns G_t"]
        UpdateTheta["Update θ using \n θ ← θ + α·γ^t·G_t·∇ln π_θ(A_t|S_t)"]
        
        Init --> GenEp
        GenEp --> CalcG
        CalcG --> UpdateTheta
        UpdateTheta --> GenEp
    end
```

### Policy Parameterization

In this implementation, the policy is represented using a linear function approximation with a softmax output layer:

```mermaid
graph LR
    subgraph "Policy Parameterization in ReinforceAgent"
        X["Feature vector x"]
        Theta["Parameters θ"]
        Dot["θᵀx"] 
        H["h = θᵀx"]
        Softmax["Softmax"]
        P["π(a|s) = e^h_a / Σ e^h_i"]
        
        X --> Dot
        Theta --> Dot
        Dot --> H
        H --> Softmax
        Softmax --> P
    end
```

### Implementation Components

The `ReinforceAgent` class implements the REINFORCE algorithm with the following key components:

1. **Initialization**:
   - Parameters: `alpha` (learning rate) and `gamma` (discount factor)
   - `theta` initialized to `[-1.47, 1.47]` to correspond to left-epsilon greedy policy
   - Feature vector `x` is a 2×2 matrix representing binary indicators for actions

2. **Policy Computation**:
   - `get_pi()` computes action probabilities using softmax with minimum exploration
   - Ensures probability never falls below epsilon (0.05) to guarantee episode completion

3. **Action Selection**:
   - `choose_action()` samples from the policy distribution
   - Stores rewards and actions for later updates

4. **Parameter Updates**:
   - `episode_end()` performs updates after episode completion
   - Calculates returns (G) for each time step
   - Computes policy gradient and applies the update rule:
     ```
     θ ← θ + α · γ^t · G_t · ∇ln π_θ(A_t|S_t)
     ```

Sources: [chapter13/short_corridor.py:64-131](), [chapter13/short_corridor.py:164-185]()

## REINFORCE with Baseline

REINFORCE with Baseline is an extension that reduces the variance of policy gradient estimates by subtracting a baseline from the returns. The baseline is typically an estimate of the expected return.

```mermaid
flowchart TD
    subgraph "REINFORCE with Baseline Algorithm"
        Init["Initialize policy parameters θ and baseline w"]
        GenEp["Generate episode using π_θ"]
        CalcG["Calculate returns G_t"]
        UpdateW["Update baseline w using \n w ← w + α_w·γ^t·(G_t - w)"]
        UpdateTheta["Update θ using \n θ ← θ + α·γ^t·(G_t - w)·∇ln π_θ(A_t|S_t)"]
        
        Init --> GenEp
        GenEp --> CalcG
        CalcG --> UpdateW
        UpdateW --> UpdateTheta
        UpdateTheta --> GenEp
    end
```

### Implementation Details

The `ReinforceBaselineAgent` class extends `ReinforceAgent` with these key differences:

1. **Additional Parameters**:
   - `alpha_w`: learning rate for the baseline parameter
   - `w`: a scalar baseline parameter initialized to 0

2. **Baseline Updates**:
   - Updates the baseline parameter using:
     ```
     w ← w + α_w · γ^t · (G_t - w)
     ```

3. **Modified Policy Updates**:
   - Uses baseline-adjusted returns for policy updates:
     ```
     θ ← θ + α · γ^t · (G_t - w) · ∇ln π_θ(A_t|S_t)
     ```

The modified update rule in `episode_end()` maintains the same direction in expectation while reducing variance, which leads to more efficient learning.

Sources: [chapter13/short_corridor.py:132-162](), [chapter13/short_corridor.py:243-268]()

## Experimental Setup and Results

The implementation includes helper functions for running experiments and generating figures:

- `trial()`: Runs an agent for a specified number of episodes and records the total reward
- `example_13_1()`: Generates a plot showing the true value function for different policies
- `figure_13_1()`: Compares REINFORCE with different learning rates
- `figure_13_2()`: Compares REINFORCE with and without baseline

### Effect of Learning Rate

Figure 13.1 shows the performance of the REINFORCE algorithm with different learning rates:

```mermaid
graph TD
    subgraph "Learning Rate Comparison (figure_13_1)"
        Alpha2e3["α = 2e-3"]
        Alpha2e4["α = 2e-4"]
        Alpha2e5["α = 2e-5"]
        OptimalVal["Optimal value: -11.6"]
        
        Alpha2e3 -->|"fast but unstable"| Performance
        Alpha2e4 -->|"good balance"| Performance
        Alpha2e5 -->|"slow but stable"| Performance
        OptimalVal -->|"target"| Performance
        
        Performance["Performance over episodes"]
    end
```

The results demonstrate that:
- A high learning rate (α = 2e-3) leads to faster initial learning but more instability
- A medium learning rate (α = 2e-4) provides a good balance of speed and stability
- A low learning rate (α = 2e-5) learns more slowly but more consistently
- All rates eventually approach the theoretical optimal value of -11.6

Sources: [chapter13/short_corridor.py:215-241](), [images/figure_13_1.png]()

### REINFORCE vs REINFORCE with Baseline

Figure 13.2 compares the basic REINFORCE algorithm with the baseline variant:

```mermaid
graph TD
    subgraph "Baseline Comparison (figure_13_2)"
        WithoutBaseline["ReinforceAgent"]
        WithBaseline["ReinforceBaselineAgent"]
        OptimalVal["Optimal value: -11.6"]
        
        WithoutBaseline -->|"higher variance"| Performance
        WithBaseline -->|"lower variance"| Performance
        OptimalVal -->|"target"| Performance
        
        Performance["Performance over episodes"]
    end
```

Key findings from the comparison:
- REINFORCE with baseline (using `alpha = alpha*10` and `alpha_w = alpha*100`) learns faster and more consistently
- Both approaches eventually converge to near-optimal performance
- The baseline effectively reduces the variance of policy gradient estimates, enabling more efficient learning

Sources: [chapter13/short_corridor.py:243-268](), [images/figure_13_2.png]()

## Implementation Walkthrough

This diagram shows the relationships between the key classes and functions in the implementation:

```mermaid
classDiagram
    class ShortCorridor {
        +state
        +reset()
        +step(go_right)
    }
    
    class ReinforceAgent {
        +theta
        +alpha
        +gamma
        +x
        +rewards
        +actions
        +get_pi()
        +get_p_right()
        +choose_action(reward)
        +episode_end(last_reward)
    }
    
    class ReinforceBaselineAgent {
        +alpha_w
        +w
        +episode_end(last_reward)
    }
    
    class ExperimentFunctions {
        +trial(num_episodes, agent_generator)
        +example_13_1()
        +figure_13_1()
        +figure_13_2()
    }
    
    ReinforceBaselineAgent --|> ReinforceAgent : inherits
    ExperimentFunctions --> ShortCorridor : uses
    ExperimentFunctions --> ReinforceAgent : uses
    ExperimentFunctions --> ReinforceBaselineAgent : uses
    ReinforceAgent --> ShortCorridor : interacts with
```

The experiments follow this sequence:
1. Create an environment and agent
2. For each episode:
   - Reset the environment
   - Agent selects actions based on its policy
   - Environment returns rewards and state transitions
   - After episode completion, agent updates its parameters
3. Record the total reward for the episode
4. Plot the average reward across multiple trials

Sources: [chapter13/short_corridor.py:164-273]()

## Key Insights

The Short Corridor implementation demonstrates several important principles of policy gradient methods:

1. **Direct Policy Optimization**: By directly parameterizing and optimizing the policy, these methods can effectively handle environments where value-based methods struggle.

2. **Variance Reduction**: The baseline technique significantly improves learning efficiency by reducing the variance of gradient estimates without changing their expected value.

3. **Learning Rate Sensitivity**: Policy gradient methods are sensitive to the learning rate, requiring careful tuning for optimal performance.

4. **Exploration-Exploitation Balance**: The implementation uses a minimum probability (epsilon) to ensure sufficient exploration while allowing the policy to approach optimality.

The policy gradient approach is particularly valuable for problems with continuous action spaces or where stochastic policies are necessary - areas where value-based methods often face difficulties.

Sources: [chapter13/short_corridor.py]()

---

