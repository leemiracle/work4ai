<!-- source: DeepWiki mcp.deepwiki.com · repo JuliaReinforcementLearning/ReinforcementLearning.jl · page 5 Policies and Learning · fetched 2026-12-07 -->

# Policies and Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ReinforcementLearningCore/src/core/stop_conditions.jl](src/ReinforcementLearningCore/src/core/stop_conditions.jl)
- [src/ReinforcementLearningCore/src/policies/learners/td_learner.jl](src/ReinforcementLearningCore/src/policies/learners/td_learner.jl)
- [src/ReinforcementLearningCore/src/policies/policies.jl](src/ReinforcementLearningCore/src/policies/policies.jl)
- [src/ReinforcementLearningCore/src/policies/q_based_policy.jl](src/ReinforcementLearningCore/src/policies/q_based_policy.jl)
- [src/ReinforcementLearningCore/test/core/core.jl](src/ReinforcementLearningCore/test/core/core.jl)
- [src/ReinforcementLearningCore/test/core/stop_conditions.jl](src/ReinforcementLearningCore/test/core/stop_conditions.jl)
- [src/ReinforcementLearningCore/test/policies/learners/abstract_learner.jl](src/ReinforcementLearningCore/test/policies/learners/abstract_learner.jl)
- [src/ReinforcementLearningCore/test/runtests.jl](src/ReinforcementLearningCore/test/runtests.jl)

</details>



This document covers the policy system and learning components in ReinforcementLearning.jl. It explains how policies make decisions, how learners update these decisions based on experience, and how these components work together during training. 

For information about the Agent wrapper architecture, see [Agent Architecture](#5.1). For details on specific learner implementations, see [Learners and Approximators](#5.3). For multi-agent scenarios, see [Multi-Agent Support](#5.4).

## Policy System Overview

The policy system in ReinforcementLearning.jl is built around a hierarchy of abstract interfaces that enable modular composition of decision-making components. At its core, the system separates the concerns of action selection (policies), value estimation (learners), and exploration (explorers).

### Core Policy Architecture

```mermaid
graph TB
    subgraph "Policy Interfaces"
        AbstractPolicy["AbstractPolicy<br/>Base interface for all policies"]
    end
    
    subgraph "Policy Implementations"
        QBasedPolicy["QBasedPolicy<br/>Q-value based decision making"]
        RandomPolicy["RandomPolicy<br/>Random action selection"]
        Agent["Agent<br/>Learning wrapper with trajectory"]
    end
    
    subgraph "Learning Components"
        AbstractLearner["AbstractLearner<br/>Value function estimation"]
        TDLearner["TDLearner<br/>Temporal difference learning"]
        TabularApproximator["TabularApproximator<br/>Tabular value storage"]
    end
    
    subgraph "Exploration Components"
        AbstractExplorer["AbstractExplorer<br/>Action selection strategy"]
    end
    
    subgraph "Training Control"
        AbstractStopCondition["AbstractStopCondition<br/>Training termination logic"]
        StopAfterNSteps["StopAfterNSteps"]
        StopAfterNEpisodes["StopAfterNEpisodes"]
        StopAfterNoImprovement["StopAfterNoImprovement"]
    end
    
    AbstractPolicy --> QBasedPolicy
    AbstractPolicy --> RandomPolicy
    AbstractPolicy --> Agent
    
    QBasedPolicy --> AbstractLearner
    QBasedPolicy --> AbstractExplorer
    AbstractLearner --> TDLearner
    TDLearner --> TabularApproximator
    
    AbstractStopCondition --> StopAfterNSteps
    AbstractStopCondition --> StopAfterNEpisodes
    AbstractStopCondition --> StopAfterNoImprovement
```

Sources: [src/ReinforcementLearningCore/src/policies/q_based_policy.jl:1-50](), [src/ReinforcementLearningCore/src/policies/learners/td_learner.jl:1-93](), [src/ReinforcementLearningCore/src/core/stop_conditions.jl:1-225]()

## Q-based Policy Implementation

The `QBasedPolicy` struct represents the most common type of reinforcement learning policy, which makes decisions based on estimated Q-values (action-values). It demonstrates the compositional design by wrapping separate learner and explorer components.

### QBasedPolicy Structure and Interaction

```mermaid
sequenceDiagram
    participant Env as "Environment"
    participant QPolicy as "QBasedPolicy"
    participant Learner as "AbstractLearner"
    participant Explorer as "AbstractExplorer"
    participant Approximator as "TabularApproximator"
    
    Note over QPolicy: Action Selection
    Env->>QPolicy: plan!(policy, env)
    QPolicy->>Learner: forward(learner, env)
    Learner->>Approximator: forward(approximator, state)
    Approximator-->>Learner: Q-values
    Learner-->>QPolicy: Q-values
    QPolicy->>Explorer: plan!(explorer, learner, env)
    Explorer-->>QPolicy: selected action
    QPolicy-->>Env: action
    
    Note over QPolicy: Learning Update
    Env->>QPolicy: optimise!(policy, stage, trajectory)
    QPolicy->>Learner: optimise!(learner, stage, trajectory)
    Learner->>Approximator: bellman_update!(...)
    Note over Approximator: Q-values updated
```

The `QBasedPolicy` delegates action selection to its explorer component while learning updates are handled by its learner component. This separation allows for flexible combination of different exploration strategies with different learning algorithms.

Sources: [src/ReinforcementLearningCore/src/policies/q_based_policy.jl:13-49]()

## Learning Components

Learning components implement the core algorithms that update policies based on experience. The system uses the `AbstractLearner` interface to standardize how different learning algorithms interact with policies and environments.

### Temporal Difference Learning

The `TDLearner` implements temporal difference methods, specifically Q-learning for state-action value estimation. It maintains hyperparameters and delegates value storage to approximator components.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `TDLearner` | TD learning algorithm | `optimise!`, `forward` |
| `TabularApproximator` | Value function storage | `forward`, internal model access |
| `bellman_update!` | Q-value update logic | Core Q-learning update |

```mermaid
graph LR
    subgraph "TDLearner Components"
        TDL["TDLearner<br/>γ: discount factor<br/>α: learning rate<br/>n: n-step parameter"]
        TA["TabularApproximator<br/>model: value table"]
    end
    
    subgraph "Learning Process"
        Experience["Experience Tuple<br/>(s, a, r, s', terminal)"]
        BellmanUpdate["bellman_update!<br/>Q(s,a) += α[r + γ max Q(s') - Q(s,a)]"]
    end
    
    TDL --> TA
    Experience --> BellmanUpdate
    BellmanUpdate --> TA
    
    subgraph "Optimization Stages"
        PostActStage["PostActStage<br/>SARS updates"]
    end
    
    PostActStage --> BellmanUpdate
```

Sources: [src/ReinforcementLearningCore/src/policies/learners/td_learner.jl:21-93]()

## Training Control with Stop Conditions

Stop conditions provide flexible control over training duration and termination criteria. They implement the `AbstractStopCondition` interface and are checked during experiment execution.

### Stop Condition Types

| Stop Condition | Purpose | Key Parameters |
|----------------|---------|----------------|
| `StopAfterNSteps` | Limit by step count | `step`: maximum steps |
| `StopAfterNEpisodes` | Limit by episode count | `episode`: maximum episodes |
| `StopAfterNoImprovement` | Early stopping based on performance | `fn`: metric function, `patience`: tolerance |
| `StopAfterNSeconds` | Time-based termination | `budget`: time limit |
| `StopIfAny` / `StopIfAll` | Composite conditions | Multiple sub-conditions |

### Stop Condition Evaluation Flow

```mermaid
graph TD
    subgraph "Stop Condition Evaluation"
        CheckFunc["check!(condition, policy, env)"]
        
        subgraph "Step-based"
            StepCheck["StopAfterNSteps<br/>cur >= step"]
        end
        
        subgraph "Episode-based"
            EpisodeCheck["StopAfterNEpisodes<br/>is_terminated(env) → cur++<br/>cur >= episode"]
        end
        
        subgraph "Performance-based"
            PerfCheck["StopAfterNoImprovement<br/>fn() → metric<br/>metric ≤ peak + δ → counter++<br/>counter > patience"]
        end
        
        subgraph "Composite"
            AnyCheck["StopIfAny<br/>any(check!(...))"]
            AllCheck["StopIfAll<br/>all(check!(...))"]
        end
    end
    
    CheckFunc --> StepCheck
    CheckFunc --> EpisodeCheck
    CheckFunc --> PerfCheck
    CheckFunc --> AnyCheck
    CheckFunc --> AllCheck
```

The `check!` function is called during experiment execution to determine whether training should continue. Different stop conditions monitor different aspects of the training process.

Sources: [src/ReinforcementLearningCore/src/core/stop_conditions.jl:7-225](), [src/ReinforcementLearningCore/test/core/stop_conditions.jl:1-84]()

## Policy-Learning Integration

The integration between policies and learning components follows a standardized interface that enables loose coupling and composability. The key integration points are action planning and experience-based optimization.

### Integration Patterns

1. **Action Planning**: Policies use `plan!` to select actions, delegating to learners for value estimation and explorers for action selection
2. **Learning Updates**: Policies forward `optimise!` calls to their learners, which update value functions based on experience
3. **Flux Integration**: Components support automatic differentiation through `Flux.@layer` annotations

The `QBasedPolicy` exemplifies this integration by composing a learner and explorer while remaining agnostic to their specific implementations.

Sources: [src/ReinforcementLearningCore/src/policies/q_based_policy.jl:28-49](), [src/ReinforcementLearningCore/test/policies/learners/abstract_learner.jl:1-75]()

---

