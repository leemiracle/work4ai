<!-- source: DeepWiki mcp.deepwiki.com · repo JuliaReinforcementLearning/ReinforcementLearning.jl · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [.codecov.yml](.codecov.yml)
- [CITATION.bib](CITATION.bib)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
- [docs/src/How_to_write_a_customized_environment.md](docs/src/How_to_write_a_customized_environment.md)
- [docs/src/tutorial.md](docs/src/tutorial.md)
- [src/ReinforcementLearning.jl](src/ReinforcementLearning.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/StockTradingEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/StockTradingEnv.jl)

</details>



This document provides an overview of ReinforcementLearning.jl, a comprehensive reinforcement learning framework for Julia. This page covers the framework's modular architecture, core design principles, and how the different packages work together to enable reinforcement learning research and experimentation.

For detailed information about specific interfaces, see [Core Interfaces and Abstractions](#2). For guidance on running experiments, see [Experiment Framework](#3). For information about available environments, see [Environments](#4).

## Purpose and Design Principles

ReinforcementLearning.jl is designed as a meta-package that orchestrates several specialized sub-packages to provide a complete reinforcement learning ecosystem. The framework adheres to three core design principles:

- **Reusability and extensibility**: Provides elaborately designed components and interfaces to help users implement new algorithms
- **Easy experimentation**: Makes it easy for new users to run benchmark experiments, compare different algorithms, evaluate and diagnose agents  
- **Reproducibility**: Facilitates reproducibility from traditional tabular methods to modern deep reinforcement learning algorithms

Sources: [README.md:25-36]()

## Modular Package Architecture

ReinforcementLearning.jl follows a hierarchical modular architecture where specialized packages provide different layers of functionality.

### Package Dependency Structure

```mermaid
graph TB
    subgraph "Meta Package"
        RL["ReinforcementLearning.jl"]
    end
    
    subgraph "Core Framework"
        RLBase["ReinforcementLearningBase"]
        RLCore["ReinforcementLearningCore"] 
        RLEnvs["ReinforcementLearningEnvironments"]
    end
    
    subgraph "Extended Framework"
        RLZoo["ReinforcementLearningZoo"]
        DistRL["DistributedReinforcementLearning"]
        RLExp["ReinforcementLearningExperiments"]
        RLIntro["ReinforcementLearningAnIntroduction"]
    end
    
    RL --> RLBase
    RL --> RLCore
    RL --> RLEnvs
    
    RLCore --> RLBase
    RLEnvs --> RLBase
    
    RLZoo --> RLCore
    DistRL --> RLZoo
    RLExp --> RL
    RLIntro --> RL
```

**Package Dependency Structure**

The meta-package simply re-exports the three core packages through the `@reexport` macro, providing a unified interface while maintaining clean separation of concerns.

Sources: [README.md:99-137](), [src/ReinforcementLearning.jl:6-11]()

### Core Package Responsibilities

| Package | Responsibility | Key Components |
|---------|---------------|----------------|
| `ReinforcementLearningBase` | Abstract interfaces and traits | `AbstractEnv`, `AbstractPolicy`, trait system |
| `ReinforcementLearningCore` | Core RL logic and implementations | Policies, hooks, learners, experiment orchestration |
| `ReinforcementLearningEnvironments` | Environment ecosystem | Built-in environments, third-party integrations |

Sources: [README.md:108-120]()

## Core Experiment Workflow

The framework centers around a standardized experiment workflow that combines four essential components through the `run` function.

### Experiment Components

```mermaid
graph TB
    subgraph "Experiment Orchestration"
        run["run()"]
        exp["Experiment"]
    end
    
    subgraph "Core Components"
        policy["AbstractPolicy"]
        env["AbstractEnv"] 
        stop["AbstractStopCondition"]
        hook["AbstractHook"]
    end
    
    subgraph "Policy Implementations"
        random["RandomPolicy"]
        qbased["QBasedPolicy"]
        agent["Agent"]
    end
    
    subgraph "Environment Types"
        cartpole["CartPoleEnv"]
        randomwalk["RandomWalk1D"]
        custom["Custom Environments"]
    end
    
    subgraph "Stop Conditions"
        steps["StopAfterNSteps"]
        episodes["StopAfterNEpisodes"]
    end
    
    subgraph "Data Collection"
        reward["TotalRewardPerEpisode"]
        custom_hook["Custom Hooks"]
    end
    
    run --> exp
    exp --> policy
    exp --> env
    exp --> stop
    exp --> hook
    
    policy --> random
    policy --> qbased
    policy --> agent
    
    env --> cartpole
    env --> randomwalk
    env --> custom
    
    stop --> steps
    stop --> episodes
    
    hook --> reward
    hook --> custom_hook
```

**Core Experiment Execution Flow**

The basic experiment pattern combines these four components:

```julia
run(
    RandomPolicy(),           # Policy: Decision maker
    CartPoleEnv(),           # Environment: Problem definition  
    StopAfterNSteps(1_000),  # Stop Condition: Termination criteria
    TotalRewardPerEpisode()  # Hook: Data collection
)
```

Sources: [README.md:40-77](), [docs/src/tutorial.md:47-53]()

## Key Abstractions and Interfaces

The framework defines a comprehensive set of abstract interfaces that enable extensibility while ensuring interoperability between components.

### Interface Hierarchy

```mermaid
graph TB
    subgraph "Environment Interfaces"
        AbstractEnv["AbstractEnv"]
        StateStyle["StateStyle"]
        ActionStyle["ActionStyle"] 
        RewardStyle["RewardStyle"]
        NumAgentStyle["NumAgentStyle"]
    end
    
    subgraph "Policy Interfaces"  
        AbstractPolicy["AbstractPolicy"]
        QBasedPolicy["QBasedPolicy"]
        Agent["Agent"]
        RandomPolicy["RandomPolicy"]
    end
    
    subgraph "Learning Components"
        AbstractLearner["AbstractLearner"]
        TDLearner["TDLearner"]
        AbstractApproximator["AbstractApproximator"]
        TabularQApproximator["TabularQApproximator"]
    end
    
    subgraph "Control Components"
        AbstractStopCondition["AbstractStopCondition"]
        AbstractHook["AbstractHook"]
        AbstractExplorer["AbstractExplorer"]
    end
    
    AbstractPolicy --> QBasedPolicy
    AbstractPolicy --> Agent
    AbstractPolicy --> RandomPolicy
    
    QBasedPolicy --> AbstractLearner
    QBasedPolicy --> AbstractExplorer
    
    AbstractLearner --> TDLearner
    TDLearner --> AbstractApproximator
    AbstractApproximator --> TabularQApproximator
```

**Core Interface Hierarchy**

### Essential Environment Interface

For custom environments, developers must implement these minimal interfaces:

- `action_space(env)` - Available actions
- `state(env)` - Current state observation  
- `state_space(env)` - Possible states
- `reward(env)` - Current reward signal
- `is_terminated(env)` - Episode termination status
- `reset!(env)` - Reset to initial state
- `act!(env, action)` - Execute action and update environment

Sources: [docs/src/How_to_write_a_customized_environment.md:20-28]()

## Agent Learning Architecture

The framework distinguishes between **actor** mode (static action generation) and **learner** mode (policy improvement during interaction).

### Actor vs Learner Modes

```mermaid
graph LR
    subgraph "Actor Mode"
        PolicyActor["Policy"] --> ActionActor["Static Actions"]
    end
    
    subgraph "Learner Mode"  
        Agent["Agent"] --> Trajectory["Trajectory Storage"]
        Agent --> Policy["Wrapped Policy"]
        Policy --> Learning["Policy Updates"]
        Trajectory --> Learning
    end
    
    subgraph "Trajectory Components"
        SARTS["SARTS Traces"]
        Sampler["Sampler"]
        Controller["Controller"]
    end
    
    Trajectory --> SARTS
    Trajectory --> Sampler  
    Trajectory --> Controller
```

**Agent Learning Architecture**

The `Agent` wrapper enables learning by:
- Storing experience in `Trajectory` objects with SARTS (State-Action-Reward-Terminal-State) traces
- Providing policy updates during environment interaction
- Managing experience replay and sampling strategies

Sources: [docs/src/tutorial.md:89-118]()

## Environment Ecosystem

The framework supports a rich ecosystem of environments through both built-in implementations and dynamic loading of third-party packages.

### Environment Integration Strategy

| Integration Type | Examples | Loading Method |
|-----------------|----------|----------------|
| Built-in | `CartPoleEnv`, `RandomWalk1D`, `TicTacToeEnv` | Direct import |
| Third-party Julia | `ArcadeLearningEnvironment` | `@require` macro |
| Python-based | OpenAI Gym, PettingZoo | PyCall bridge |
| Game theory | OpenSpiel | Conditional loading |

The dynamic loading system minimizes dependencies while maximizing environment coverage through conditional imports via the `@require` macro.

Sources: [README.md:62-66](), [src/ReinforcementLearningEnvironments/src/environments/examples/StockTradingEnv.jl:1-2]()

## Getting Started

The framework provides a simple entry point for new users:

```julia
julia> ] add ReinforcementLearning
julia> using ReinforcementLearning

julia> run(
           RandomPolicy(),
           CartPoleEnv(), 
           StopAfterNSteps(1_000),
           TotalRewardPerEpisode()
       )
```

This basic example demonstrates all four core components working together in a complete reinforcement learning experiment.

Sources: [README.md:40-51]()

---

