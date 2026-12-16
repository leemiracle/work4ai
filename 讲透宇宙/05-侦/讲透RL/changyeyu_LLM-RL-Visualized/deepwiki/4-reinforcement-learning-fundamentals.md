<!-- source: DeepWiki mcp.deepwiki.com · repo changyeyu/LLM-RL-Visualized · page 4 Reinforcement Learning Fundamentals · fetched 2026-12-07 -->

# Reinforcement Learning Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive introduction to reinforcement learning (RL) concepts, theoretical foundations, and the fundamental principles that underpin modern RL applications in large language models. It establishes the conceptual framework necessary for understanding alignment training methods and advanced optimization techniques.

For specific RL training methods like RLHF and DPO, see [Alignment Training (RLHF and DPO)](#3.2). For advanced RL techniques including multi-agent systems and hierarchical methods, see [Advanced RL Topics](#5). For detailed coverage of value-based and policy-based methods, see [RL Foundations and Theory](#4.1), [Value-Based Methods](#4.2), and [Policy-Based Methods and Actor-Critic](#4.3).

## What is Reinforcement Learning

Reinforcement Learning is a machine learning paradigm where an agent learns to make decisions by interacting with an environment to maximize cumulative reward. Unlike supervised learning, which learns from labeled examples, or unsupervised learning, which finds patterns in data, RL learns through trial and error using feedback from actions taken in the environment.

### RL vs Other Learning Paradigms

| Learning Paradigm | Data Type | Learning Signal | Goal |
|------------------|-----------|----------------|------|
| Supervised Learning | Labeled input-output pairs | Ground truth labels | Minimize prediction error |
| Unsupervised Learning | Unlabeled data | Data structure/patterns | Discover hidden patterns |
| Reinforcement Learning | Sequential state-action pairs | Delayed rewards | Maximize cumulative reward |

The key distinguishing features of RL include:
- **Sequential decision making**: Actions affect future states and rewards
- **Delayed consequences**: Rewards may come long after the actions that caused them
- **Exploration vs exploitation**: Balancing trying new actions vs using known good actions
- **Credit assignment**: Determining which actions were responsible for outcomes

Sources: General RL theory and learning paradigm classifications

## Core RL Components and Framework

### Essential RL Components

**RL Framework Architecture**
```mermaid
graph TB
    Agent["Agent<br/>(Policy π, Value Function V)"] 
    Environment["Environment<br/>(State Space S, Action Space A)"]
    State["State st<br/>(Current Environment State)"]
    Action["Action at<br/>(Agent Decision)"]
    Reward["Reward rt+1<br/>(Environment Feedback)"]
    NextState["Next State st+1<br/>(Updated Environment)"]
    
    Agent --> Action
    Action --> Environment
    Environment --> Reward
    Environment --> NextState
    NextState --> State
    State --> Agent
    Reward --> Agent
    
    subgraph "Learning Loop"
        State
        Action  
        Reward
        NextState
    end
```

### Key RL Terminology

| Component | Symbol | Description |
|-----------|--------|-------------|
| **Agent** | - | The learner/decision maker |
| **Environment** | - | Everything the agent interacts with |
| **State** | `s ∈ S` | Current situation/observation |
| **Action** | `a ∈ A` | Choice made by agent |
| **Reward** | `r ∈ ℝ` | Scalar feedback signal |
| **Policy** | `π(a\|s)` | Agent's behavior function |
| **Value Function** | `V(s)`, `Q(s,a)` | Expected future reward |
| **Episode** | - | Complete sequence from start to terminal state |

### The Agent-Environment Interface

The fundamental RL interaction follows this cycle:
1. Agent observes current state `st`
2. Agent selects action `at` according to policy `π(at|st)`
3. Environment responds with reward `rt+1` and new state `st+1`
4. Agent updates its policy based on experience `(st, at, rt+1, st+1)`

Sources: Standard RL framework definitions and agent-environment interaction protocols

## Markov Decision Processes (MDPs)

The mathematical foundation of RL is the Markov Decision Process, which provides the formal framework for modeling sequential decision-making problems.

### MDP Definition

An MDP is defined by the tuple `(S, A, P, R, γ)`:

| Component | Description | Mathematical Definition |
|-----------|-------------|------------------------|
| **S** | State space | Set of all possible states |
| **A** | Action space | Set of all possible actions |  
| **P** | Transition dynamics | `P(s'|s,a)` - probability of transitioning to state `s'` given state `s` and action `a` |
| **R** | Reward function | `R(s,a,s')` - expected reward for transition |
| **γ** | Discount factor | `γ ∈ [0,1]` - importance of future rewards |

### Markov Property

The Markov property states that the future depends only on the current state, not on the history:

```
P(st+1 = s' | st, at, st-1, at-1, ..., s0, a0) = P(st+1 = s' | st, at)
```

This property enables efficient computation and learning algorithms.

**MDP State Transition Diagram**
```mermaid
graph LR
    S0["State s0"] --> S1["State s1"]
    S1 --> S2["State s2"] 
    S2 --> S3["State s3"]
    S1 --> S1
    S2 --> S1
    
    S0 -.-> A01["Action a01<br/>Reward r01<br/>P(s1|s0,a01)"]
    S1 -.-> A12["Action a12<br/>Reward r12<br/>P(s2|s1,a12)"]
    S2 -.-> A23["Action a23<br/>Reward r23<br/>P(s3|s2,a23)"]
    
    A01 -.-> S1
    A12 -.-> S2  
    A23 -.-> S3
```

### Returns and Value Functions

**Return (G)**: The cumulative discounted reward from time step t:
```
Gt = rt+1 + γ*rt+2 + γ²*rt+3 + ... = Σ(k=0 to ∞) γᵏ*rt+k+1
```

**State Value Function (V)**: Expected return starting from state s:
```
Vπ(s) = E[Gt | st = s, π]
```

**Action Value Function (Q)**: Expected return starting from state s, taking action a:
```
Qπ(s,a) = E[Gt | st = s, at = a, π]
```

Sources: MDP theory, Markov property definitions, and value function mathematics

## Learning Paradigms in RL

### Model-Free vs Model-Based Learning

**Learning Paradigm Comparison**
```mermaid
graph TB
    RL["Reinforcement Learning Methods"]
    
    RL --> ModelFree["Model-Free<br/>(Direct Policy/Value Learning)"]
    RL --> ModelBased["Model-Based<br/>(Learn Environment Model)"]
    
    ModelFree --> ValueBased["Value-Based<br/>Q-Learning, DQN"]
    ModelFree --> PolicyBased["Policy-Based<br/>REINFORCE, Actor-Critic"]
    ModelFree --> ActorCritic["Actor-Critic<br/>PPO, TRPO, SAC"]
    
    ModelBased --> Planning["Planning Methods<br/>MCTS, Dyna-Q"]
    ModelBased --> ModelLearning["Model Learning<br/>Forward Models, World Models"]
    
    subgraph "LLM Applications"
        RLHF["RLHF<br/>(Actor-Critic)"]
        DPO["DPO<br/>(Direct Optimization)"]
        GRPO["GRPO<br/>(Group Policy Optimization)"]
    end
    
    ActorCritic --> RLHF
    PolicyBased --> DPO
    ActorCritic --> GRPO
```

### On-Policy vs Off-Policy Learning

| Learning Type | Description | Examples | Advantages |
|---------------|-------------|----------|------------|
| **On-Policy** | Learn from data generated by current policy | REINFORCE, PPO, TRPO | Stable, policy-specific |
| **Off-Policy** | Learn from data generated by any policy | Q-learning, DQN, SAC | Sample efficient, reuse data |

### Exploration Strategies

Effective RL requires balancing exploration (trying new actions) with exploitation (using known good actions):

| Strategy | Method | Use Case |
|----------|--------|----------|
| **ε-greedy** | Random action with probability ε | Simple discrete actions |
| **Softmax** | Temperature-based action probabilities | Continuous action spaces |
| **Upper Confidence Bound** | Optimistic action selection | Bandit problems |
| **Curiosity-driven** | Intrinsic motivation rewards | Sparse reward environments |

Sources: RL learning paradigm classifications, exploration-exploitation strategies

## Relationship to Large Language Models

### RL in LLM Training Pipeline

**LLM-RL Integration Architecture**
```mermaid
graph TB
    PreTrain["Pre-training<br/>(Unsupervised Language Modeling)"]
    SFT["Supervised Fine-Tuning<br/>(Instruction Following)"]
    
    PreTrain --> SFT
    SFT --> RLPhase["RL Alignment Phase"]
    
    subgraph "RL Alignment Methods"
        RLHF_Method["RLHF<br/>(Actor-Critic Framework)"]
        DPO_Method["DPO<br/>(Direct Preference Optimization)"] 
        GRPO_Method["GRPO<br/>(Group Relative Policy Optimization)"]
    end
    
    RLPhase --> RLHF_Method
    RLPhase --> DPO_Method  
    RLPhase --> GRPO_Method
    
    subgraph "RL Components in LLM Context"
        Agent_LLM["Agent: Language Model"]
        Environment_Human["Environment: Human Feedback"]
        State_Prompt["State: Input Prompt/Context"]
        Action_Generation["Action: Text Generation"]
        Reward_Human["Reward: Human Preference/Score"]
        Policy_LLM["Policy: Conditional Text Distribution π(token|context)"]
    end
    
    RLHF_Method --> Agent_LLM
    Agent_LLM --> Policy_LLM
```

### RL Concepts in LLM Context

| RL Concept | LLM Implementation | Mathematical Form |
|------------|-------------------|-------------------|
| **Agent** | Language model (GPT, LLaMA, etc.) | Neural network θ |
| **Environment** | Human evaluators or reward model | Feedback system |
| **State** | Input prompt + generated context | Token sequence s₁:t |
| **Action** | Next token generation | Token aₜ ∈ Vocabulary |
| **Policy** | Conditional token distribution | π(aₜ\|s₁:t) |
| **Reward** | Human preference score | r ∈ [-1, 1] or r ∈ [0, 1] |
| **Value Function** | Expected future reward for text | V(s₁:t) |

### Challenges in LLM-RL

1. **Large Action Spaces**: Vocabulary sizes of 30K-100K+ tokens
2. **Long Episodes**: Generated sequences can be hundreds of tokens
3. **Sparse Rewards**: Typically only terminal rewards (end of generation)
4. **Credit Assignment**: Determining which tokens contributed to final reward
5. **Distribution Shift**: Maintaining performance on original tasks

Sources: LLM training pipeline integration, RL applications in language modeling

## Mathematical Foundations

### Bellman Equations

The Bellman equations provide the fundamental recursive relationships in RL:

**Bellman Equation for State Values:**
```
Vπ(s) = Σₐ π(a|s) Σₛ' P(s'|s,a) [R(s,a,s') + γVπ(s')]
```

**Bellman Equation for Action Values:**
```
Qπ(s,a) = Σₛ' P(s'|s,a) [R(s,a,s') + γ Σₐ' π(a'|s') Qπ(s',a')]
```

**Bellman Optimality Equations:**
```
V*(s) = maxₐ Σₛ' P(s'|s,a) [R(s,a,s') + γV*(s')]
Q*(s,a) = Σₛ' P(s'|s,a) [R(s,a,s') + γ maxₐ' Q*(s',a')]
```

### Policy Gradient Theorem

For policy-based methods used in LLM alignment:

**Policy Gradient:**
```
∇θ J(θ) = E[∇θ log π(a|s) Qπ(s,a)]
```

Where:
- `J(θ)` is the expected return under policy `π_θ`
- `θ` are the policy parameters (neural network weights)
- `∇θ log π(a|s)` is the score function
- `Qπ(s,a)` is the action value function

### Convergence Guarantees

| Method Type | Convergence Condition | Convergence Target |
|-------------|----------------------|-------------------|
| **Value Iteration** | Contraction mapping | Optimal value function V* |
| **Policy Iteration** | Finite state/action spaces | Optimal policy π* |
| **Q-Learning** | Sufficient exploration + learning rate decay | Optimal Q-function Q* |
| **Policy Gradient** | Step size conditions | Local optimum of J(θ) |

Sources: Bellman equation derivations, policy gradient theorem, RL convergence theory

---

