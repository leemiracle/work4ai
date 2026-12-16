<!-- source: DeepWiki mcp.deepwiki.com · repo yrlu/reinforcement_learning · page 6 Classical Reinforcement Learning · fetched 2026-12-07 -->

# Classical Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DP/policy_iteration.py](DP/policy_iteration.py)
- [DP/value_iteration.py](DP/value_iteration.py)

</details>



## Purpose and Scope

This document covers the classical reinforcement learning methods implemented in the repository, specifically dynamic programming algorithms that require complete knowledge of the environment's Markov Decision Process (MDP). These traditional methods form the theoretical foundation for modern reinforcement learning but differ from the deep learning approaches covered in other sections.

For deep reinforcement learning methods using neural networks, see [A3C (Asynchronous Advantage Actor-Critic)](#2), [DQN (Deep Q-Networks)](#3), [DDPG (Deep Deterministic Policy Gradient)](#4), and [Policy Gradient Methods](#5). For implementation utilities shared across all algorithms, see [Shared Infrastructure](#7).

## Classical vs Modern RL Architecture

The classical RL implementations follow a fundamentally different architecture from the deep RL methods, as they operate directly on discrete state spaces with known transition probabilities rather than learning from experience.

```mermaid
graph TB
    subgraph "Classical RL (Model-Based)"
        MDP["MDP Definition"] --> States["Discrete State Space"]
        MDP --> Actions["Action Space"] 
        MDP --> Transitions["Known P(s'|s,a)"]
        MDP --> Rewards["Known R(s,a,s')"]
        
        States --> PolicyIteration["PolicyIterationAgent"]
        Actions --> PolicyIteration
        Transitions --> PolicyIteration
        Rewards --> PolicyIteration
        
        States --> ValueIteration["ValueIterationAgent"]
        Actions --> ValueIteration
        Transitions --> ValueIteration
        Rewards --> ValueIteration
    end
    
    subgraph "Modern Deep RL (Model-Free)"
        Environment["OpenAI Gym Environment"] --> Experience["Experience Sampling"]
        Experience --> NeuralNets["Neural Network Approximation"]
        NeuralNets --> Learning["Experience-Based Learning"]
    end
    
    PolicyIteration --> OptimalPolicy["Exact Optimal Policy"]
    ValueIteration --> OptimalValues["Exact Optimal Values"]
    
    Learning --> ApproximatePolicy["Approximate Policy/Values"]
```

*Classical RL Architecture vs Modern Deep RL*

Sources: [DP/policy_iteration.py:1-84](), [DP/value_iteration.py:1-153]()

## Dynamic Programming Foundation

Dynamic programming methods solve MDPs by iteratively improving value estimates or policies using the Bellman equations. Both implementations share a common structure requiring an MDP interface that provides:

| MDP Interface Method | Purpose | Used By |
|---------------------|---------|---------|
| `get_states()` | Returns all states in the MDP | Both agents |
| `get_actions(s)` | Returns available actions for state s | Both agents |
| `get_transition_states_and_probs(s, a)` | Returns transition probabilities P(s'\|s,a) | Both agents |
| `get_reward_sas(s, a, s1)` | Returns reward R(s,a,s') | Both agents |
| `is_terminal(s)` | Checks if state is terminal | Both agents |

```mermaid
graph LR
    MDP["MDP Interface"] --> PI["PolicyIterationAgent"]
    MDP --> VI["ValueIterationAgent"]
    
    PI --> PolicyEval["Policy Evaluation"]
    PI --> PolicyImprove["Policy Improvement"]
    PolicyEval --> PolicyImprove
    PolicyImprove --> PolicyEval
    
    VI --> ValueUpdate["Value Updates"]
    ValueUpdate --> ValueUpdate
    
    PolicyImprove --> OptimalPolicy["get_optimal_policy()"]
    ValueUpdate --> OptimalValues["get_values()"]
    ValueUpdate --> OptimalAction["get_action()"]
```

*Dynamic Programming Algorithm Structure*

Sources: [DP/policy_iteration.py:15-36](), [DP/value_iteration.py:15-33]()

## Policy Iteration Implementation

The `PolicyIterationAgent` class implements the policy iteration algorithm through alternating policy evaluation and policy improvement steps.

### Core Algorithm Structure

```mermaid
flowchart TD
    Init["Initialize Policy π₀ and Values V₀"] --> PolicyEval["Policy Evaluation"]
    PolicyEval --> EvalLoop["for s in states:"]
    EvalLoop --> EvalUpdate["V(s) = Σ P(s'|s,π(s)) * (R(s,π(s),s') + γV(s'))"]
    EvalUpdate --> EvalCheck{Converged?}
    EvalCheck -->|No| EvalLoop
    EvalCheck -->|Yes| PolicyImprove["Policy Improvement"]
    
    PolicyImprove --> ImproveLoop["for s in states:"]
    ImproveLoop --> ImproveUpdate["π(s) = argmax_a Σ P(s'|s,a) * (R(s,a,s') + γV(s'))"]
    ImproveUpdate --> ImproveCheck{Policy Changed?}
    ImproveCheck -->|Yes| PolicyEval
    ImproveCheck -->|No| Optimal["Optimal Policy Found"]
```

*Policy Iteration Algorithm Flow*

### Key Implementation Details

The policy evaluation step updates values using the current policy [DP/policy_iteration.py:48-49]():
```python
self.values[s] = sum([P_s1_s_a * (self.mdp.get_reward_sas(s, policy_tmp[s], s1) + self.gamma * values_tmp[s1]) 
                      for s1, P_s1_s_a in self.mdp.get_transition_states_and_probs(s, policy_tmp[s])])
```

The policy improvement step selects the greedy action [DP/policy_iteration.py:52-56]():
```python
actions = mdp.get_actions(s)
v_a = [sum([P_s1_s_a * (self.mdp.get_reward_sas(s, policy_tmp[s], s1) + self.gamma * values_tmp[s1]) 
      for s1, P_s1_s_a in self.mdp.get_transition_states_and_probs(s, a)]) 
      for a in actions]
self.policy[s] = actions[v_a.index(max(v_a))]
```

### Public Interface

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `get_values()` | `dict{state: value}` | Returns computed state values |
| `get_optimal_policy()` | `dict{state: [(action, prob)]}` | Returns optimal policy distribution |
| `get_action(state)` | `action` | Returns optimal action for given state |

Sources: [DP/policy_iteration.py:13-84]()

## Value Iteration Implementation

The `ValueIterationAgent` class implements value iteration by directly updating value estimates using the Bellman optimality equation.

### Core Algorithm Structure

```mermaid
flowchart TD
    Init["Initialize Values V₀(s) = 0"] --> ValueLoop["for iteration in range(iterations):"]
    ValueLoop --> StateLoop["for s in states:"]
    StateLoop --> ActionLoop["for a in actions(s):"]
    ActionLoop --> QValue["Q(s,a) = Σ P(s'|s,a) * (R(s,a,s') + γV(s'))"]
    QValue --> MaxQ["V(s) = max_a Q(s,a)"]
    MaxQ --> NextState{More states?}
    NextState -->|Yes| StateLoop
    NextState -->|No| NextIteration{More iterations?}
    NextIteration -->|Yes| ValueLoop
    NextIteration -->|No| Complete["Values Converged"]
```

*Value Iteration Algorithm Flow*

### Bellman Optimality Update

The core value update implements the Bellman optimality equation [DP/value_iteration.py:43-51]():
```python
actions = mdp.get_actions(s)
v_s = []
for a in actions:
    P_s1sa = mdp.get_transition_states_and_probs(s, a)
    v_s.append(sum([P_s1sa[s1_id][1] * (mdp.get_reward(s) + gamma * \
               values_tmp[P_s1sa[s1_id][0]]) for s1_id in range(len(P_s1sa))]))
self.values[s] = max(v_s)
```

### Extended Functionality

The `ValueIterationAgent` provides additional methods beyond basic value iteration:

| Method | Parameters | Purpose |
|--------|------------|---------|
| `get_q_values(state, action)` | `state, action` | Computes Q-value for state-action pair |
| `eval_policy_dist(policy)` | `policy` | Evaluates given policy distribution |
| `get_action_dist(state)` | `state` | Returns action probability distribution |

The action distribution method uses exponential transformation for positive probabilities [DP/value_iteration.py:127-133]():
```python
v_a = [sum([s1_p * (self.mdp.get_reward_sas(state, a, s1) + self.gamma * self.values[s1])
            for s1, s1_p in self.mdp.get_transition_states_and_probs(state, a)])
       for a in actions]
v_a = [math.exp(v) for v in v_a]
return [(actions[i], v_a[i] / sum(v_a)) for i in range(len(actions))]
```

Sources: [DP/value_iteration.py:13-153]()

## Algorithm Comparison

```mermaid
graph TB
    subgraph "PolicyIterationAgent"
        PIInit["π₀, V₀"] --> PIEval["Policy Evaluation: V^π"]
        PIEval --> PIImprove["Policy Improvement: π'"]
        PIImprove --> PICheck{π' = π?}
        PICheck -->|No| PIEval
        PICheck -->|Yes| PIOptimal["Optimal π*, V*"]
    end
    
    subgraph "ValueIterationAgent"
        VIInit["V₀"] --> VIUpdate["Value Update: V_{k+1}"]
        VIUpdate --> VICheck{Converged?}
        VICheck -->|No| VIUpdate
        VICheck -->|Yes| VIExtract["Extract π* from V*"]
        VIExtract --> VIOptimal["Optimal π*, V*"]
    end
    
    subgraph "Characteristics"
        PIChar["• Two-step process<br/>• Explicit policy<br/>• Faster convergence"]
        VIChar["• Single-step process<br/>• Value-focused<br/>• Simpler implementation"]
    end
    
    PIOptimal --> PIChar
    VIOptimal --> VIChar
```

*Policy Iteration vs Value Iteration Comparison*

| Aspect | Policy Iteration | Value Iteration |
|--------|------------------|-----------------|
| **Convergence** | Typically faster | May require more iterations |
| **Memory** | Stores policy + values | Stores only values |
| **Computation per iteration** | Policy evaluation + improvement | Single value update |
| **Implementation complexity** | More complex (two phases) | Simpler (single phase) |

## Integration with Repository Architecture

The classical RL methods serve as educational baselines and theoretical foundations for the repository's deep RL implementations:

```mermaid
graph TD
    subgraph "Classical Methods (DP/)"
        PI["PolicyIterationAgent"]
        VI["ValueIterationAgent"]
    end
    
    subgraph "Modern Methods"
        A3C["A3C Actor-Critic"]
        DQN["Deep Q-Networks"]
        PolicyGrad["Policy Gradients"]
    end
    
    subgraph "Theoretical Connections"
        BellmanEq["Bellman Equations"]
        PolicyOpt["Policy Optimization"]
        ValueFunc["Value Functions"]
    end
    
    PI --> BellmanEq
    VI --> BellmanEq
    BellmanEq --> DQN
    
    PI --> PolicyOpt
    PolicyOpt --> A3C
    PolicyOpt --> PolicyGrad
    
    VI --> ValueFunc
    ValueFunc --> DQN
    ValueFunc --> A3C
```

*Classical RL Foundation for Modern Methods*

The classical implementations provide exact solutions for small, discrete MDPs, while the deep RL methods approximate solutions for large, continuous, or partially observable environments using neural networks and experience sampling.

Sources: [DP/policy_iteration.py:1-84](), [DP/value_iteration.py:1-153]()

---

