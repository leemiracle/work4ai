# Page: Overview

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

# Page: Package Architecture

# Package Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/pipeline.yml](.buildkite/pipeline.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [NEWS.md](NEWS.md)
- [Project.toml](Project.toml)
- [src/ReinforcementLearningBase/Project.toml](src/ReinforcementLearningBase/Project.toml)
- [src/ReinforcementLearningCore/Project.toml](src/ReinforcementLearningCore/Project.toml)
- [src/ReinforcementLearningEnvironments/Project.toml](src/ReinforcementLearningEnvironments/Project.toml)
- [src/ReinforcementLearningFarm/Project.toml](src/ReinforcementLearningFarm/Project.toml)
- [src/ReinforcementLearningFarm/src/ReinforcementLearningFarm.jl](src/ReinforcementLearningFarm/src/ReinforcementLearningFarm.jl)
- [src/ReinforcementLearningFarm/src/algorithms/explorers/epsilon_speedy_explorer.jl](src/ReinforcementLearningFarm/src/algorithms/explorers/epsilon_speedy_explorer.jl)
- [src/ReinforcementLearningFarm/src/hooks/total_reward_per_last_n_episodes.jl](src/ReinforcementLearningFarm/src/hooks/total_reward_per_last_n_episodes.jl)
- [src/ReinforcementLearningFarm/test/runtests.jl](src/ReinforcementLearningFarm/test/runtests.jl)

</details>



This document describes the modular package architecture of ReinforcementLearning.jl, including the meta-package structure, core dependencies, and dynamic loading system. For information about specific interfaces and abstractions, see [Core Interfaces and Abstractions](#2). For details about environment integrations, see [Environments](#4).

## Meta-Package Structure

ReinforcementLearning.jl follows a **meta-package architecture** where the main package serves as a convenience wrapper that re-exports functionality from multiple specialized sub-packages. This design enables modular development, testing, and allows users to depend on only the components they need.

```mermaid
graph TD
    MetaPkg["ReinforcementLearning.jl<br/>Meta Package"]
    
    CorePkgs["Core Package Ecosystem"]
    RLBase["ReinforcementLearningBase<br/>Abstract Interfaces & Traits"]
    RLCore["ReinforcementLearningCore<br/>Policies, Learners, Hooks"]
    RLEnvs["ReinforcementLearningEnvironments<br/>Environment Ecosystem"]
    
    ExtendedPkgs["Extended Packages"]
    RLFarm["ReinforcementLearningFarm<br/>Stable Algorithm Implementations"]
    
    MetaPkg --> CorePkgs
    CorePkgs --> RLBase
    CorePkgs --> RLCore
    CorePkgs --> RLEnvs
    
    MetaPkg --> ExtendedPkgs
    ExtendedPkgs --> RLFarm
    
    RLCore --> RLBase
    RLEnvs --> RLBase
    RLEnvs --> RLCore
    RLFarm --> MetaPkg
```

**Meta-Package Dependency Structure**

The meta-package [Project.toml:6-10]() directly depends on three core packages and uses `Reexport.jl` to provide a unified interface:

| Package | Purpose | Key Exports |
|---------|---------|-------------|
| `ReinforcementLearningBase` | Foundation layer with abstract interfaces | `AbstractEnv`, `AbstractPolicy`, trait system |
| `ReinforcementLearningCore` | Core RL logic and implementations | `Agent`, `run`, hooks, learners |
| `ReinforcementLearningEnvironments` | Environment ecosystem | Built-in envs, wrappers, 3rd-party integrations |

**Sources:** [Project.toml:1-24](), [src/ReinforcementLearningBase/Project.toml:1-31](), [src/ReinforcementLearningCore/Project.toml:1-64](), [src/ReinforcementLearningEnvironments/Project.toml:1-61]()

## Core Package Dependencies

```mermaid
graph TB
    subgraph Foundation["Foundation Layer"]
        RLBase["ReinforcementLearningBase"]
        CommonRLInterface["CommonRLInterface"]
        CommonRLSpaces["CommonRLSpaces"]
        AbstractTrees["AbstractTrees"]
    end
    
    subgraph CoreLogic["Core Logic Layer"]
        RLCore["ReinforcementLearningCore"]
        Flux["Flux.jl"]
        Distributions["Distributions.jl"]
        GPUArrays["GPUArrays"]
        RLTrajectories["ReinforcementLearningTrajectories"]
    end
    
    subgraph EnvironmentLayer["Environment Layer"]
        RLEnvs["ReinforcementLearningEnvironments"]
        RequiresJL["Requires.jl"]
        MacroTools["MacroTools.jl"]
    end
    
    subgraph OptionalDeps["Optional Dependencies<br/>(Dynamic Loading)"]
        ALE["ArcadeLearningEnvironment"]
        PyCall["PyCall.jl"]
        OpenSpiel["OpenSpiel.jl"]
    end
    
    RLBase --> CommonRLInterface
    RLBase --> CommonRLSpaces
    RLBase --> AbstractTrees
    
    RLCore --> RLBase
    RLCore --> Flux
    RLCore --> Distributions
    RLCore --> GPUArrays
    RLCore --> RLTrajectories
    
    RLEnvs --> RLBase
    RLEnvs --> RLCore
    RLEnvs --> RequiresJL
    RLEnvs --> MacroTools
    
    RLEnvs -.->|"@require"| ALE
    RLEnvs -.->|"@require"| PyCall
    RLEnvs -.->|"@require"| OpenSpiel
```

**Package Responsibility Matrix**

| Layer | Package | Core Dependencies | Purpose |
|-------|---------|------------------|---------|
| Foundation | `ReinforcementLearningBase` | `CommonRLInterface`, `CommonRLSpaces` | Abstract interfaces, trait system |
| Core Logic | `ReinforcementLearningCore` | `Flux`, `Distributions`, `GPUArrays` | Policies, learners, neural networks |
| Environment | `ReinforcementLearningEnvironments` | `Requires.jl`, `MacroTools.jl` | Environment ecosystem with dynamic loading |

**Sources:** [src/ReinforcementLearningBase/Project.toml:6-14](), [src/ReinforcementLearningCore/Project.toml:5-22](), [src/ReinforcementLearningEnvironments/Project.toml:5-18]()

## Dynamic Loading Architecture

ReinforcementLearningEnvironments implements a sophisticated **dynamic loading system** using `Requires.jl` to minimize required dependencies while maximizing environment coverage. This allows the package to integrate with external libraries only when they are actually installed.

```mermaid
graph LR
    subgraph CoreEnvs["Built-in Environments"]
        CartPole["CartPole"]
        Pendulum["Pendulum"] 
        TicTacToe["TicTacToe"]
        Examples["Example Envs"]
    end
    
    subgraph DynamicLoading["Dynamic Loading System"]
        RequireMacro["@require Macro"]
        ConditionalImports["Conditional Imports"]
    end
    
    subgraph ExternalIntegrations["External Integrations"]
        Atari["Atari Games<br/>(ArcadeLearningEnvironment)"]
        Gym["OpenAI Gym<br/>(PyCall)"]
        PettingZoo["PettingZoo<br/>(PyCall)"]
        OpenSpielEnvs["OpenSpiel Games"]
    end
    
    CoreEnvs --> RequireMacro
    RequireMacro --> ConditionalImports
    ConditionalImports --> Atari
    ConditionalImports --> Gym
    ConditionalImports --> PettingZoo
    ConditionalImports --> OpenSpielEnvs
```

**Dynamic Dependency Management**

The [src/ReinforcementLearningEnvironments/Project.toml:32-44]() file lists external packages in the `[extras]` section rather than `[deps]`, making them optional. The `Requires.jl` macro system enables conditional loading:

- **ArcadeLearningEnvironment**: Loaded only when needed for Atari games
- **PyCall**: Loaded only when Python environments (Gym, PettingZoo) are used  
- **OpenSpiel**: Loaded only when game theory environments are needed

This approach keeps the base installation lightweight while supporting extensive environment ecosystems.

**Sources:** [src/ReinforcementLearningEnvironments/Project.toml:16-16](), [src/ReinforcementLearningEnvironments/Project.toml:32-44]()

## Development and Testing Workflow

The package architecture supports **independent development and testing** of each component, as evidenced by the CI/CD pipeline structure.

```mermaid
graph TD
    subgraph TestStrategy["Testing Strategy"]
        RLBaseTest["test-RLBase<br/>Independent Testing"]
        RLCoreTest["test-RLCore<br/>Depends on RLBase + RLEnvs"]
        RLEnvsTest["test-RLEnvs<br/>Depends on RLBase + RLCore"]
        RLFarmTest["test-RLFarm<br/>Depends on Meta Package"]
    end
    
    subgraph DevWorkflow["Development Workflow"]
        LocalDev["Pkg.develop(path=...)"]
        CoverageReport["Coverage Reports"]
        IntegrationTest["Integration Tests"]
    end
    
    RLBaseTest --> RLCoreTest
    RLCoreTest --> RLEnvsTest
    RLEnvsTest --> RLFarmTest
    
    LocalDev --> CoverageReport
    CoverageReport --> IntegrationTest
```

**CI Pipeline Architecture**

The [.github/workflows/ci.yml:18-199]() file demonstrates the dependency testing strategy:

1. **RLBase**: Tests in isolation [.github/workflows/ci.yml:48-54]()
2. **RLCore**: Develops RLBase, RLCore, and RLEnvs dependencies [.github/workflows/ci.yml:94-100]()
3. **RLEnvironments**: Tests with dynamic dependencies [.github/workflows/ci.yml:190-195]()
4. **RLFarm**: Tests against the full meta-package [.github/workflows/ci.yml:139-147]()

Each test job uses `Pkg.develop(path=...)` to ensure proper local dependency resolution during development.

**Sources:** [.github/workflows/ci.yml:18-199](), [.buildkite/pipeline.yml:4-61]()

## Version Compatibility Matrix

The package ecosystem maintains **strict version compatibility** through coordinated releases and compatibility constraints.

| Package | Current Version | Julia Requirement | Key Compatibility |
|---------|----------------|-------------------|-------------------|
| `ReinforcementLearning` | 0.11.0 | ≥1.6 | Coordinates sub-package versions |
| `ReinforcementLearningBase` | 0.13.1 | ≥1.3 | Foundation for all packages |
| `ReinforcementLearningCore` | 0.15.5 | ≥1.9 | Flux 0.14-0.16, Distributions 0.25 |
| `ReinforcementLearningEnvironments` | 0.9.1 | ≥1.6 | CommonRLInterface ^0.3.2 |
| `ReinforcementLearningFarm` | 0.0.3 | ≥1.9 | Uses meta-package 0.11 |

**Compatibility Constraints**

- The meta-package [Project.toml:12-16]() pins specific minor versions of sub-packages
- Core packages maintain compatibility with multiple Flux.jl versions [src/ReinforcementLearningCore/Project.toml:37-37]()
- Farm package depends on the meta-package rather than individual components [src/ReinforcementLearningFarm/Project.toml:12-19]()

**Sources:** [Project.toml:12-17](), [src/ReinforcementLearningBase/Project.toml:3-22](), [src/ReinforcementLearningCore/Project.toml:3-48](), [src/ReinforcementLearningEnvironments/Project.toml:3-30](), [src/ReinforcementLearningFarm/Project.toml:3-20]()

---

# Page: Algorithm Selection Guide

# Algorithm Selection Guide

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
- [src/ReinforcementLearningEnvironments/src/environments/examples/StockTradingEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/StockTradingEnv.jl)
- [src/ReinforcementLearningFarm/LICENSE](src/ReinforcementLearningFarm/LICENSE)
- [src/ReinforcementLearningFarm/README.md](src/ReinforcementLearningFarm/README.md)

</details>



## Purpose and Scope

This guide helps users navigate the extensive algorithm ecosystem in ReinforcementLearning.jl and select appropriate components for their specific reinforcement learning tasks. It covers algorithm categories, implementation locations, and selection criteria based on problem characteristics.

For information about implementing custom environments, see the [Creating Custom Environments](#4.4) page. For details about the core interfaces and abstractions, see [Core Interfaces and Abstractions](#2).

## Algorithm Ecosystem Overview

ReinforcementLearning.jl provides algorithms across multiple packages, each serving different maturity and use case requirements.

```mermaid
graph TB
    subgraph "Algorithm Sources"
        RLZoo["ReinforcementLearningZoo<br/>🦁 Experimental Algorithms<br/>- Latest research implementations<br/>- May require debugging"]
        RLFarm["ReinforcementLearningFarm<br/>🚜 Production-Ready Algorithms<br/>- Tested and domesticated<br/>- Stable implementations"]
        RLCore["ReinforcementLearningCore<br/>⚙️ Core Components<br/>- Basic policies<br/>- Fundamental learners"]
    end
    
    subgraph "Algorithm Categories"
        ValueBased["Value-Based Methods<br/>- QBasedPolicy<br/>- TDLearner<br/>- TabularQApproximator"]
        PolicyGrad["Policy Gradient Methods<br/>- ActorCritic networks<br/>- Policy optimization"]
        ModelBased["Model-Based Methods<br/>- Planning algorithms<br/>- Environment models"]
        MultiAgent["Multi-Agent Methods<br/>- MultiAgentPolicy<br/>- MultiAgentHook"]
    end
    
    subgraph "Selection Criteria"
        ProblemType["Problem Characteristics<br/>- Discrete vs Continuous<br/>- Single vs Multi-agent<br/>- Online vs Offline"]
        Experience["Experience Level<br/>- Beginner: RLCore + RLFarm<br/>- Advanced: RLZoo<br/>- Research: Custom implementations"]
        Performance["Performance Requirements<br/>- Stability vs Innovation<br/>- Speed vs Accuracy"]
    end
    
    RLCore --> ValueBased
    RLFarm --> ValueBased
    RLFarm --> PolicyGrad
    RLZoo --> PolicyGrad
    RLZoo --> ModelBased
    RLCore --> MultiAgent
    
    ProblemType --> ValueBased
    ProblemType --> PolicyGrad
    Experience --> RLFarm
    Performance --> RLCore
```

Sources: [README.md:97-138](), [src/ReinforcementLearningFarm/README.md:1-6]()

## Policy Selection Decision Tree

The policy is the core component that determines how actions are selected. Different policy types serve different algorithmic approaches and problem characteristics.

```mermaid
graph TD
    Start["Policy Selection"] --> ProblemQ["What type of problem?"]
    
    ProblemQ --> Discrete["Discrete Actions"]
    ProblemQ --> Continuous["Continuous Actions"]
    ProblemQ --> MultiA["Multi-Agent"]
    
    Discrete --> ValueQ["Value-based or Policy-based?"]
    ValueQ --> QBased["QBasedPolicy<br/>+ TDLearner<br/>+ EpsilonGreedyExplorer"]
    ValueQ --> PolicyB["Policy Gradient Methods<br/>+ ActorCritic networks"]
    
    Continuous --> ContinuousP["Policy Gradient Required<br/>+ GaussianNetwork<br/>+ ActorCritic"]
    
    MultiA --> MultiAgent["MultiAgentPolicy<br/>+ Individual agent policies<br/>+ MultiAgentHook"]
    
    QBased --> TabularQ["Small state space?"]
    TabularQ --> TabApprox["Yes: TabularQApproximator"]
    TabularQ --> FluxApprox["No: FluxApproximator"]
    
    Start --> Simple["Testing/Baseline"]
    Simple --> RandomP["RandomPolicy<br/>For benchmarking"]
```

Sources: [docs/src/tutorial.md:55-87](), [docs/src/How_to_write_a_customized_environment.md:151-162]()

## Learning Algorithm Categories

### Value-Based Learning

Best for discrete action spaces and when you need interpretable action-value estimates.

| Component | Implementation | Use Case |
|-----------|---------------|----------|
| `TabularQApproximator` | Exact Q-values | Small, discrete state/action spaces |
| `FluxApproximator` | Neural network Q-values | Large or continuous state spaces |
| `TDLearner` | Temporal difference learning | Online learning with immediate updates |

### Policy Gradient Methods

Required for continuous action spaces and when direct policy optimization is needed.

| Component | Implementation | Use Case |
|-----------|---------------|----------|
| `ActorCritic` | Combined value/policy learning | Continuous control tasks |
| `GaussianNetwork` | Continuous action output | Robotics, control systems |
| `CategoricalNetwork` | Discrete action probabilities | Discrete actions with policy gradients |

### Exploration Strategies

| Explorer | Behavior | Best For |
|----------|----------|----------|
| `EpsilonGreedyExplorer` | Random actions with probability ε | Simple discrete environments |
| `WeightedExplorer` | Probability-weighted selection | Policy gradient methods |
| Custom explorers | Problem-specific strategies | Complex exploration requirements |

Sources: [docs/src/tutorial.md:61-73](), [docs/src/How_to_write_a_customized_environment.md:151-180]()

## Environment-Driven Algorithm Selection

Different environment characteristics require different algorithmic approaches.

```mermaid
graph LR
    subgraph "Environment Traits"
        StateStyle["StateStyle<br/>- Observation<br/>- InternalState<br/>- InformationSet"]
        ActionStyle["ActionStyle<br/>- MINIMAL_ACTION_SET<br/>- FULL_ACTION_SET"]
        RewardStyle["RewardStyle<br/>- StepReward<br/>- TerminalReward"]
        NumAgent["NumAgentStyle<br/>- SingleAgent<br/>- MultiAgent"]
    end
    
    subgraph "Algorithm Implications"
        StateAlg["State Representation<br/>- Tabular: discrete states<br/>- Function approximation: complex states"]
        ActionAlg["Action Handling<br/>- Fixed action space: standard policies<br/>- Variable actions: legal_action_space_mask"]
        RewardAlg["Learning Updates<br/>- Step rewards: immediate updates<br/>- Terminal rewards: episode-end updates"]
        AgentAlg["Policy Architecture<br/>- Single: standard policies<br/>- Multi: MultiAgentPolicy"]
    end
    
    StateStyle --> StateAlg
    ActionStyle --> ActionAlg
    RewardStyle --> RewardAlg
    NumAgent --> AgentAlg
```

Sources: [docs/src/How_to_write_a_customized_environment.md:227-413]()

## Package Selection Strategy

Choose the right package based on your needs and experience level.

### ReinforcementLearningCore
**Use for**: Learning the framework, simple experiments, stable building blocks
- Basic policies: `RandomPolicy`, `QBasedPolicy`  
- Core learners: `TDLearner`
- Standard approximators: `TabularQApproximator`, `FluxApproximator`
- Essential hooks: `TotalRewardPerEpisode`, `StopAfterNEpisodes`

### ReinforcementLearningFarm  
**Use for**: Production systems, reliable implementations, tested algorithms
- Domesticated algorithms that have been thoroughly tested
- Compatible with ReinforcementLearning.jl v0.11+
- Reduced risk of bugs compared to experimental implementations

### ReinforcementLearningZoo
**Use for**: Research, cutting-edge algorithms, experimental features
- Latest research implementations
- Advanced algorithms not yet in stable packages
- May require debugging and experimentation

### Algorithm Maturity Pipeline

```mermaid
graph LR
    Research["Research Papers"] --> ZooImpl["ReinforcementLearningZoo<br/>Initial Implementation"]
    ZooImpl --> Testing["Testing & Validation"]
    Testing --> FarmStable["ReinforcementLearningFarm<br/>Domesticated Version"]
    FarmStable --> CoreIntegration["ReinforcementLearningCore<br/>Fundamental Components"]
    
    ZooImpl --> Experimental["Experimental Use"]
    FarmStable --> Production["Production Use"]
    CoreIntegration --> Educational["Educational Use"]
```

Sources: [src/ReinforcementLearningFarm/README.md:3-5](), [README.md:97-127]()

## Quick Start Decision Matrix

| Your Situation | Recommended Starting Point | Key Components |
|----------------|---------------------------|----------------|
| **Learning RL concepts** | `ReinforcementLearningCore` | `RandomPolicy`, `QBasedPolicy`, `TabularQApproximator` |
| **Simple discrete control** | Core + basic environments | `EpsilonGreedyExplorer`, `TDLearner` |
| **Continuous control** | Farm + neural networks | `ActorCritic`, `GaussianNetwork`, `FluxApproximator` |
| **Multi-agent systems** | Core + custom implementation | `MultiAgentPolicy`, `MultiAgentHook` |
| **Research/cutting-edge** | Zoo + custom extensions | Latest algorithm implementations |
| **Production systems** | Farm + thorough testing | Domesticated, stable algorithms |

## Implementation Template

For most users starting with discrete control problems:

```julia
# 1. Choose policy architecture
policy = QBasedPolicy(
    learner = TDLearner(
        TabularQApproximator(n_state=state_count, n_action=action_count),
        :SARS
    ),
    explorer = EpsilonGreedyExplorer(0.1)
)

# 2. Wrap in Agent for learning mode  
agent = Agent(policy=policy, trajectory=trajectory)

# 3. Run experiment
run(agent, environment, StopAfterNEpisodes(1000), TotalRewardPerEpisode())
```

Sources: [docs/src/tutorial.md:96-115](), [docs/src/How_to_write_a_customized_environment.md:126-129]()

---

# Page: Core Interfaces and Abstractions

# Core Interfaces and Abstractions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ReinforcementLearningBase/README.md](src/ReinforcementLearningBase/README.md)
- [src/ReinforcementLearningBase/src/CommonRLInterface.jl](src/ReinforcementLearningBase/src/CommonRLInterface.jl)
- [src/ReinforcementLearningBase/src/ReinforcementLearningBase.jl](src/ReinforcementLearningBase/src/ReinforcementLearningBase.jl)
- [src/ReinforcementLearningBase/src/base.jl](src/ReinforcementLearningBase/src/base.jl)
- [src/ReinforcementLearningBase/src/interface.jl](src/ReinforcementLearningBase/src/interface.jl)
- [src/ReinforcementLearningBase/test/runtests.jl](src/ReinforcementLearningBase/test/runtests.jl)

</details>



## Purpose and Scope

This document covers the foundational interfaces and abstractions that form the backbone of ReinforcementLearning.jl. It focuses on the two core abstract types - `AbstractPolicy` and `AbstractEnv` - and the comprehensive trait system that enables type-safe, extensible reinforcement learning implementations.

For detailed implementation guides on environments, see [Environment Interface](#2.1). For policy implementation specifics, see [Policy Interface](#2.2). For interoperability with external frameworks, see [CommonRL Interface Integration](#2.3).

## Core Abstractions Overview

ReinforcementLearning.jl is built around two fundamental abstractions that capture the essential components of any reinforcement learning system:

```mermaid
graph TB
    subgraph "Core Abstractions"
        AbstractPolicy["AbstractPolicy<br/>🤖 Decision Making"]
        AbstractEnv["AbstractEnv<br/>🌍 Environment"]
    end
    
    subgraph "Policy Interface Methods"
        plan_func["plan!(π, env) → action"]
        optimise_func["optimise!(π, experience)"]
        prob_func["prob(π, env) → Distribution"]
        priority_func["priority(π, experience)"]
    end
    
    subgraph "Environment Interface Methods"
        act_func["act!(env, action, player)"]
        state_func["state(env, style, player)"]
        reward_func["reward(env, player)"]
        reset_func["reset!(env)"]
        is_terminated_func["is_terminated(env)"]
    end
    
    subgraph "Trait System"
        NumAgentStyle["NumAgentStyle"]
        DynamicStyle["DynamicStyle"] 
        InformationStyle["InformationStyle"]
        ChanceStyle["ChanceStyle"]
        RewardStyle["RewardStyle"]
        UtilityStyle["UtilityStyle"]
        ActionStyle["ActionStyle"]
        StateStyle["StateStyle"]
        EpisodeStyle["EpisodeStyle"]
    end
    
    AbstractPolicy --> plan_func
    AbstractPolicy --> optimise_func
    AbstractPolicy --> prob_func
    AbstractPolicy --> priority_func
    
    AbstractEnv --> act_func
    AbstractEnv --> state_func
    AbstractEnv --> reward_func
    AbstractEnv --> reset_func
    AbstractEnv --> is_terminated_func
    
    AbstractEnv --> NumAgentStyle
    AbstractEnv --> DynamicStyle
    AbstractEnv --> InformationStyle
    AbstractEnv --> ChanceStyle
    AbstractEnv --> RewardStyle
    AbstractEnv --> UtilityStyle
    AbstractEnv --> ActionStyle
    AbstractEnv --> StateStyle
    AbstractEnv --> EpisodeStyle
```

**Sources:** [src/ReinforcementLearningBase/src/interface.jl:27-28](), [src/ReinforcementLearningBase/src/interface.jl:67](), [src/ReinforcementLearningBase/src/interface.jl:114-388]()

## AbstractPolicy Interface

The `AbstractPolicy` type defines the interface for all decision-making components in the framework. Policies encapsulate the logic for selecting actions given environmental states.

### Core Policy Methods

| Method | Purpose | Required |
|--------|---------|----------|
| `plan!(π, env)` | Primary action selection method | Yes |
| `optimise!(π, experience)` | Policy improvement from experience | Optional |
| `prob(π, env)` | Action probability distribution | Optional |
| `priority(π, experience)` | Experience prioritization | Optional |

The `plan!` method is the fundamental interface that takes an environment and returns an action. The policy may modify its internal state but must not modify the environment.

```mermaid
graph LR
    subgraph "Policy Execution Flow"
        env_state["env state"]
        plan_method["plan!(π, env)"]
        action_output["action"]
        
        env_state --> plan_method
        plan_method --> action_output
    end
    
    subgraph "Policy Learning Flow"
        experience["experience"]
        optimise_method["optimise!(π, experience)"]
        updated_policy["updated π"]
        
        experience --> optimise_method
        optimise_method --> updated_policy
    end
    
    subgraph "Policy Analysis Flow"
        env_for_prob["env state"]
        prob_method["prob(π, env)"]
        distribution["Distribution"]
        
        env_for_prob --> prob_method
        prob_method --> distribution
    end
```

**Sources:** [src/ReinforcementLearningBase/src/interface.jl:11-28](), [src/ReinforcementLearningBase/src/interface.jl:31-56]()

## AbstractEnv Interface  

The `AbstractEnv` type provides a unified interface for all reinforcement learning environments, supporting single-agent, multi-agent, and complex game-theoretic scenarios.

### Essential Environment Methods

| Method | Purpose | Multi-Agent Support |
|--------|---------|-------------------|
| `act!(env, action, player)` | Execute action in environment | Yes |
| `state(env, style, player)` | Get current state | Yes |
| `reward(env, player)` | Get reward signal | Yes |
| `reset!(env)` | Reset environment to initial state | No |
| `is_terminated(env)` | Check termination status | No |
| `current_player(env)` | Get active player | Yes |
| `legal_action_space(env, player)` | Get valid actions | Yes |

### Environment Lifecycle

```mermaid
graph TB
    subgraph "Environment Lifecycle"
        reset_state["reset!(env)"]
        initial_state["Initial State"]
        
        game_loop_start["Game Loop Start"]
        get_state["state(env, player)"]
        get_actions["legal_action_space(env, player)"]
        policy_action["Policy selects action"]
        act_step["act!(env, action, player)"]
        get_reward["reward(env, player)"]
        check_term["is_terminated(env)"]
        
        next_player_check{"Multi-agent?"}
        next_player_call["next_player!(env)"]
        
        terminated_check{"Terminated?"}
        
        reset_state --> initial_state
        initial_state --> game_loop_start
        game_loop_start --> get_state
        get_state --> get_actions
        get_actions --> policy_action
        policy_action --> act_step
        act_step --> get_reward
        get_reward --> check_term
        check_term --> next_player_check
        next_player_check -->|"Yes"| next_player_call
        next_player_check -->|"No"| terminated_check
        next_player_call --> terminated_check
        terminated_check -->|"No"| game_loop_start
        terminated_check -->|"Yes"| reset_state
    end
```

**Sources:** [src/ReinforcementLearningBase/src/interface.jl:435](), [src/ReinforcementLearningBase/src/interface.jl:519-532](), [src/ReinforcementLearningBase/src/interface.jl:569-582]()

## Trait System Architecture

The trait system provides a type-safe way to classify environments and enable specialized algorithm implementations. Each trait has specific constants and affects how environments behave.

### Agent Configuration Traits

| Trait | Values | Purpose |
|-------|--------|---------|
| `NumAgentStyle` | `SINGLE_AGENT`, `MultiAgent{N}` | Number of agents |
| `DynamicStyle` | `SEQUENTIAL`, `SIMULTANEOUS` | Turn-taking behavior |
| `InformationStyle` | `PERFECT_INFORMATION`, `IMPERFECT_INFORMATION` | State visibility |

### Game Mechanics Traits

| Trait | Values | Purpose |
|-------|--------|---------|
| `ChanceStyle` | `DETERMINISTIC`, `STOCHASTIC`, `EXPLICIT_STOCHASTIC`, `SAMPLED_STOCHASTIC` | Randomness handling |
| `RewardStyle` | `STEP_REWARD`, `TERMINAL_REWARD` | Reward timing |
| `UtilityStyle` | `ZERO_SUM`, `CONSTANT_SUM`, `GENERAL_SUM`, `IDENTICAL_UTILITY` | Reward relationships |

### Interface Configuration Traits

| Trait | Values | Purpose |
|-------|--------|---------|
| `ActionStyle` | `MINIMAL_ACTION_SET`, `FULL_ACTION_SET` | Action space completeness |
| `StateStyle` | `Observation{T}`, `InternalState{T}`, `InformationSet{T}`, `GoalState{T}` | State representations |
| `EpisodeStyle` | `Episodic`, `NeverEnding` | Episode termination |

```mermaid
graph TB
    subgraph "Trait Hierarchy"
        AbstractEnvStyle["AbstractEnvStyle"]
        
        AbstractNumAgentStyle["AbstractNumAgentStyle"]
        AbstractDynamicStyle["AbstractDynamicStyle"]
        AbstractInformationStyle["AbstractInformationStyle"]
        AbstractChanceStyle["AbstractChanceStyle"]
        AbstractRewardStyle["AbstractRewardStyle"]
        AbstractUtilityStyle["AbstractUtilityStyle"]
        AbstractActionStyle["AbstractActionStyle"]
        AbstractStateStyle["AbstractStateStyle"]
        AbstractEpisodeStyle["AbstractEpisodeStyle"]
        
        AbstractEnvStyle --> AbstractNumAgentStyle
        AbstractEnvStyle --> AbstractDynamicStyle
        AbstractEnvStyle --> AbstractInformationStyle
        AbstractEnvStyle --> AbstractChanceStyle
        AbstractEnvStyle --> AbstractRewardStyle
        AbstractEnvStyle --> AbstractUtilityStyle
        AbstractEnvStyle --> AbstractActionStyle
        AbstractStateStyle
        AbstractEpisodeStyle
    end
    
    subgraph "Concrete Trait Values"
        SingleAgent["SingleAgent"]
        MultiAgent_N["MultiAgent{N}"]
        Sequential["Sequential"]
        Simultaneous["Simultaneous"]
        PerfectInformation["PerfectInformation"]
        ImperfectInformation["ImperfectInformation"]
        Deterministic["Deterministic"]
        Stochastic["Stochastic"]
        StepReward["StepReward"]
        TerminalReward["TerminalReward"]
        ZeroSum["ZeroSum"]
        GeneralSum["GeneralSum"]
        MinimalActionSet["MinimalActionSet"]
        FullActionSet["FullActionSet"]
        Observation_T["Observation{T}"]
        InternalState_T["InternalState{T}"]
        Episodic["Episodic"]
        NeverEnding["NeverEnding"]
    end
    
    AbstractNumAgentStyle --> SingleAgent
    AbstractNumAgentStyle --> MultiAgent_N
    AbstractDynamicStyle --> Sequential
    AbstractDynamicStyle --> Simultaneous
    AbstractInformationStyle --> PerfectInformation
    AbstractInformationStyle --> ImperfectInformation
    AbstractChanceStyle --> Deterministic
    AbstractChanceStyle --> Stochastic
    AbstractRewardStyle --> StepReward
    AbstractRewardStyle --> TerminalReward
    AbstractUtilityStyle --> ZeroSum
    AbstractUtilityStyle --> GeneralSum
    AbstractActionStyle --> MinimalActionSet
    AbstractActionStyle --> FullActionSet
    AbstractStateStyle --> Observation_T
    AbstractStateStyle --> InternalState_T
    AbstractEpisodeStyle --> Episodic
    AbstractEpisodeStyle --> NeverEnding
```

**Sources:** [src/ReinforcementLearningBase/src/interface.jl:80-116](), [src/ReinforcementLearningBase/src/interface.jl:121-146](), [src/ReinforcementLearningBase/src/interface.jl:152-173](), [src/ReinforcementLearningBase/src/interface.jl:179-235](), [src/ReinforcementLearningBase/src/interface.jl:241-267](), [src/ReinforcementLearningBase/src/interface.jl:273-310](), [src/ReinforcementLearningBase/src/interface.jl:316-343](), [src/ReinforcementLearningBase/src/interface.jl:349-394](), [src/ReinforcementLearningBase/src/interface.jl:400-408]()

## Extensibility and Interface Design

The interface design follows several key principles that enable extensibility:

### Default Implementations

Many interface methods provide sensible defaults that can be overridden as needed:

- `NumAgentStyle(env)` defaults to `SINGLE_AGENT`
- `DynamicStyle(env)` defaults to `SEQUENTIAL`  
- `InformationStyle(env)` defaults to `IMPERFECT_INFORMATION`
- `StateStyle(env)` defaults to `Observation{Any}()`

### Multi-Agent Dispatch

The framework uses multiple dispatch to handle single-agent vs multi-agent scenarios seamlessly:

```mermaid
graph LR
    subgraph "Method Dispatch Pattern"
        base_method["reward(env::AbstractEnv, player=current_player(env))"]
        single_agent_impl["reward(env::AbstractEnv, ::DefaultPlayer)"]
        multi_agent_impl["reward(env::AbstractEnv, player::AbstractPlayer)"]
        
        base_method --> single_agent_impl
        base_method --> multi_agent_impl
    end
    
    subgraph "Player Types"
        DefaultPlayer["DefaultPlayer"]
        ChancePlayer["ChancePlayer"] 
        SimultaneousPlayer["SimultaneousPlayer"]
        Spectator["Spectator"]
        
        AbstractPlayer["AbstractPlayer"]
        AbstractPlayer --> DefaultPlayer
        AbstractPlayer --> ChancePlayer
        AbstractPlayer --> SimultaneousPlayer
    end
```

### Environment Testing Framework

The framework includes comprehensive testing utilities to validate interface implementations:

- `test_interfaces!(env)` - Validates core interface compliance
- `test_runnable!(env, n)` - Tests environment with random policies
- Copy semantics testing for reproducibility
- Multi-agent specific validation

**Sources:** [src/ReinforcementLearningBase/src/interface.jl:414-433](), [src/ReinforcementLearningBase/src/base.jl:77-200](), [src/ReinforcementLearningBase/src/base.jl:202-227]()

## Integration Points

### CommonRLInterface Compatibility

The framework provides bidirectional conversion with CommonRLInterface for ecosystem interoperability:

- `CommonRLEnv{T}` wraps `AbstractEnv` for CommonRL compatibility
- `RLBaseEnv{T}` wraps CommonRL environments for use in ReinforcementLearning.jl
- Automatic trait inference from CommonRL capabilities

### Environment Model Abstraction

The `AbstractEnvironmentModel` provides a foundation for model-based reinforcement learning approaches, supporting:

- Analytic gradient computation
- Sampling-based planning  
- Model-based data generation
- Value-equivalence prediction

**Sources:** [src/ReinforcementLearningBase/src/CommonRLInterface.jl:9-14](), [src/ReinforcementLearningBase/src/CommonRLInterface.jl:65-71](), [src/ReinforcementLearningBase/src/interface.jl:617-630]()

---

# Page: Environment Interface

# Environment Interface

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
- [src/ReinforcementLearningBase/src/base.jl](src/ReinforcementLearningBase/src/base.jl)
- [src/ReinforcementLearningBase/src/interface.jl](src/ReinforcementLearningBase/src/interface.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/StockTradingEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/StockTradingEnv.jl)

</details>



This document covers the `AbstractEnv` interface that defines how environments work in ReinforcementLearning.jl, including the trait system for classifying different types of environments and the methods required to implement custom environments. For information about built-in environments, see [Built-in Environments](#4.1). For policy interfaces, see [Policy Interface](#2.2).

## Overview

The `AbstractEnv` interface provides a unified way to represent reinforcement learning environments ranging from simple single-agent tasks to complex multi-agent games. The interface uses Julia's trait system to classify environments along multiple dimensions (number of agents, information availability, reward structure, etc.) while requiring implementation of core methods for state transitions, observations, and rewards.

Sources: [src/ReinforcementLearningBase/src/interface.jl:62-67](), [README.md:62-66]()

## Core AbstractEnv Interface

### Abstract Type Definition

```mermaid
graph TB
    AbstractEnv["AbstractEnv<br/>Base environment type"]
    
    subgraph "Core Methods"
        ActMethod["act!(env, action, player)"]
        StateMethod["state(env, style, player)"]
        RewardMethod["reward(env, player)"]
        TerminatedMethod["is_terminated(env)"]
        ResetMethod["reset!(env)"]
    end
    
    subgraph "Space Methods"
        ActionSpace["action_space(env, player)"]
        StateSpace["state_space(env, style, player)"]
        LegalActionSpace["legal_action_space(env, player)"]
    end
    
    subgraph "Multi-Agent Methods"
        CurrentPlayer["current_player(env)"]
        Players["players(env)"]
        ChancePlayer["chance_player(env)"]
    end
    
    AbstractEnv --> ActMethod
    AbstractEnv --> StateMethod
    AbstractEnv --> RewardMethod
    AbstractEnv --> TerminatedMethod
    AbstractEnv --> ResetMethod
    AbstractEnv --> ActionSpace
    AbstractEnv --> StateSpace
    AbstractEnv --> LegalActionSpace
    AbstractEnv --> CurrentPlayer
    AbstractEnv --> Players
    AbstractEnv --> ChancePlayer
```

The `AbstractEnv` type is defined as the root of all environment implementations. Each environment must implement the core methods shown above, with some methods having default implementations that delegate to simpler versions.

Sources: [src/ReinforcementLearningBase/src/interface.jl:67](), [src/ReinforcementLearningBase/src/interface.jl:435]()

### Environment Interaction Flow

```mermaid
sequenceDiagram
    participant Policy
    participant Env as "AbstractEnv"
    participant Player
    
    Policy->>Env: state(env)
    Env-->>Policy: current state
    Policy->>Env: action_space(env)
    Env-->>Policy: available actions
    Policy->>Env: act!(env, action)
    Env->>Env: update internal state
    Env->>Player: next_player!(env)
    Policy->>Env: reward(env)
    Env-->>Policy: reward value
    Policy->>Env: is_terminated(env)
    Env-->>Policy: termination status
```

Sources: [src/ReinforcementLearningBase/src/interface.jl:435](), [src/ReinforcementLearningBase/src/interface.jl:577](), [src/ReinforcementLearningBase/src/interface.jl:582]()

## Environment Trait System

The trait system classifies environments along multiple dimensions using type-level dispatch. Each trait has associated constants and functions that return trait values for specific environments.

### Trait Hierarchy

```mermaid
graph TB
    AbstractEnvStyle["AbstractEnvStyle<br/>Root trait type"]
    
    subgraph "Agent Classification"
        NumAgentStyle["AbstractNumAgentStyle"]
        SingleAgent["SingleAgent<br/>SINGLE_AGENT"]
        MultiAgent["MultiAgent{N}<br/>TWO_AGENT"]
    end
    
    subgraph "Temporal Dynamics"
        DynamicStyle["AbstractDynamicStyle"]
        Sequential["Sequential<br/>SEQUENTIAL"]
        Simultaneous["Simultaneous<br/>SIMULTANEOUS"]
    end
    
    subgraph "Information Access"
        InformationStyle["AbstractInformationStyle"]
        PerfectInformation["PerfectInformation<br/>PERFECT_INFORMATION"]
        ImperfectInformation["ImperfectInformation<br/>IMPERFECT_INFORMATION"]
    end
    
    subgraph "Randomness"
        ChanceStyle["AbstractChanceStyle"]
        Deterministic["Deterministic<br/>DETERMINISTIC"]
        Stochastic["Stochastic<br/>STOCHASTIC"]
        ExplicitStochastic["ExplicitStochastic<br/>EXPLICIT_STOCHASTIC"]
        SampledStochastic["SampledStochastic<br/>SAMPLED_STOCHASTIC"]
    end
    
    AbstractEnvStyle --> NumAgentStyle
    AbstractEnvStyle --> DynamicStyle  
    AbstractEnvStyle --> InformationStyle
    AbstractEnvStyle --> ChanceStyle
    
    NumAgentStyle --> SingleAgent
    NumAgentStyle --> MultiAgent
    DynamicStyle --> Sequential
    DynamicStyle --> Simultaneous
    InformationStyle --> PerfectInformation
    InformationStyle --> ImperfectInformation
    ChanceStyle --> Deterministic
    ChanceStyle --> Stochastic
    ChanceStyle --> ExplicitStochastic
    ChanceStyle --> SampledStochastic
```

Sources: [src/ReinforcementLearningBase/src/interface.jl:69-310]()

### Trait Reference Table

| Trait | Purpose | Possible Values | Default |
|-------|---------|-----------------|---------|
| `NumAgentStyle` | Number of agents | `SINGLE_AGENT`, `MultiAgent{N}` | `SINGLE_AGENT` |
| `DynamicStyle` | Turn-taking | `SEQUENTIAL`, `SIMULTANEOUS` | `SEQUENTIAL` |
| `InformationStyle` | Information visibility | `PERFECT_INFORMATION`, `IMPERFECT_INFORMATION` | `IMPERFECT_INFORMATION` |
| `ChanceStyle` | Randomness type | `DETERMINISTIC`, `STOCHASTIC`, `EXPLICIT_STOCHASTIC`, `SAMPLED_STOCHASTIC` | `STOCHASTIC` |
| `RewardStyle` | When rewards occur | `STEP_REWARD`, `TERMINAL_REWARD` | `STEP_REWARD` |
| `UtilityStyle` | Reward relationships | `ZERO_SUM`, `CONSTANT_SUM`, `GENERAL_SUM`, `IDENTICAL_UTILITY` | `GENERAL_SUM` |
| `ActionStyle` | Action validity | `MINIMAL_ACTION_SET`, `FULL_ACTION_SET` | `MINIMAL_ACTION_SET` |
| `StateStyle` | State representation | `Observation{T}`, `InternalState{T}`, `InformationSet{T}`, `GoalState{T}` | `Observation{Any}` |
| `EpisodeStyle` | Episode length | `Episodic`, `NeverEnding` | `Episodic` |

Sources: [src/ReinforcementLearningBase/src/interface.jl:114-408]()

## Required Implementation Methods

### Minimal Interface

Every custom environment must implement these core methods:

```julia
# Core interaction methods
RLBase.act!(env::YourEnv, action)
RLBase.state(env::YourEnv)
RLBase.reward(env::YourEnv) 
RLBase.is_terminated(env::YourEnv)
RLBase.reset!(env::YourEnv)

# Space definition methods  
RLBase.action_space(env::YourEnv)
RLBase.state_space(env::YourEnv)
```

Sources: [docs/src/How_to_write_a_customized_environment.md:20-28]()

### Multi-Agent Extensions

For multi-agent environments (`NumAgentStyle(env) isa MultiAgent`), additional methods are required:

```julia
# Player management
RLBase.players(env::YourEnv)
RLBase.current_player(env::YourEnv)

# Player-specific methods
RLBase.state(env::YourEnv, player::AbstractPlayer)
RLBase.reward(env::YourEnv, player::AbstractPlayer)
RLBase.action_space(env::YourEnv, player::AbstractPlayer)
```

Sources: [src/ReinforcementLearningBase/src/interface.jl:543-566](), [docs/src/How_to_write_a_customized_environment.md:344-361]()

### Full Action Set Environments

For environments with `ActionStyle(env) === FULL_ACTION_SET`, these methods must be implemented:

```julia
RLBase.legal_action_space(env::YourEnv, player=current_player(env))
RLBase.legal_action_space_mask(env::YourEnv, player=current_player(env))
```

Sources: [src/ReinforcementLearningBase/src/interface.jl:487-505]()

### Implementation Example Structure

```mermaid
graph TB
    YourEnv["YourEnv <: AbstractEnv"]
    
    subgraph "Required Fields"
        State["state::StateType"]
        Config["config_params"]
        RNG["rng::AbstractRNG"]
    end
    
    subgraph "Core Methods"
        Act["act!(env, action)"]
        GetState["state(env)"]
        GetReward["reward(env)"]
        IsTerminated["is_terminated(env)"]
        Reset["reset!(env)"]
    end
    
    subgraph "Space Methods"
        ActionSpaceImpl["action_space(env)"]
        StateSpaceImpl["state_space(env)"]
    end
    
    subgraph "Trait Methods"
        ChanceStyleImpl["ChanceStyle(::Type{YourEnv})"]
        ActionStyleImpl["ActionStyle(::Type{YourEnv})"]
        OtherTraits["Other traits..."]
    end
    
    YourEnv --> State
    YourEnv --> Config
    YourEnv --> RNG
    YourEnv --> Act
    YourEnv --> GetState
    YourEnv --> GetReward
    YourEnv --> IsTerminated
    YourEnv --> Reset
    YourEnv --> ActionSpaceImpl
    YourEnv --> StateSpaceImpl
    YourEnv --> ChanceStyleImpl
    YourEnv --> ActionStyleImpl
    YourEnv --> OtherTraits
```

Sources: [src/ReinforcementLearningEnvironments/src/environments/examples/StockTradingEnv.jl:19-93]()

## State Styles and Representations

### State Style System

The `StateStyle` trait allows environments to provide multiple representations of their state:

```julia
# Default state access
state(env)  # Uses DefaultStateStyle(env)

# Specific state style access
state(env, Observation{Array}())
state(env, InternalState{Dict}())
state(env, InformationSet{String}())
```

### State Style Definitions

- **`Observation{T}`**: What the agent observes (default)
- **`InternalState{T}`**: Complete internal environment state  
- **`InformationSet{T}`**: Game theory information sets
- **`GoalState{T}`**: Goal-oriented state representation

Sources: [src/ReinforcementLearningBase/src/interface.jl:349-394](), [docs/src/How_to_write_a_customized_environment.md:230-276]()

## Testing and Validation

### Test Interface Function

The `test_interfaces!` function validates that an environment correctly implements the required methods:

```julia
RLBase.test_interfaces!(env)
```

This function performs comprehensive checks including:
- Copy and equality semantics
- Single-agent interaction loops
- Multi-agent compatibility 
- Trait consistency
- State and action space validation

Sources: [src/ReinforcementLearningBase/src/base.jl:77-200]()

### Runnable Test Function

The `test_runnable!` function performs basic interaction testing:

```julia
RLBase.test_runnable!(env, n=1000; rng=Random.default_rng())
```

This executes random policy rollouts to ensure the environment can handle basic interaction patterns.

Sources: [src/ReinforcementLearningBase/src/base.jl:202-227]()

### Testing Workflow

```mermaid
graph LR
    CustomEnv["Custom Environment"]
    TestInterfaces["test_interfaces!(env)"]
    TestRunnable["test_runnable!(env)"]
    RandomPolicy["RandomPolicy test"]
    
    CustomEnv --> TestInterfaces
    TestInterfaces --> TestRunnable
    TestRunnable --> RandomPolicy
    
    TestInterfaces -.-> TraitValidation["Trait Consistency"]
    TestInterfaces -.-> CopySemantics["Copy/Equality Checks"]
    TestInterfaces -.-> MultiAgentChecks["Multi-Agent Validation"]
    
    TestRunnable -.-> BasicInteraction["Basic Interaction"]
    TestRunnable -.-> StateSpaceValidation["State Space Validation"]
```

Sources: [src/ReinforcementLearningBase/src/base.jl:77-227](), [docs/src/How_to_write_a_customized_environment.md:100-129]()

---

# Page: Policy Interface

# Policy Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ReinforcementLearningBase/src/base.jl](src/ReinforcementLearningBase/src/base.jl)
- [src/ReinforcementLearningBase/src/interface.jl](src/ReinforcementLearningBase/src/interface.jl)
- [src/ReinforcementLearningCore/src/policies/policies.jl](src/ReinforcementLearningCore/src/policies/policies.jl)

</details>



This document covers the `AbstractPolicy` interface and its core methods that define how policies interact with environments in ReinforcementLearning.jl. For specific policy implementations like `Agent` and `QBasedPolicy`, see [Agent Architecture](#5.1) and [Q-based Policies](#5.2). For multi-agent policy handling, see [Multi-Agent Support](#5.4).

## AbstractPolicy Interface

The `AbstractPolicy` is the foundational abstract type for all policies in the framework. A policy encapsulates the decision-making logic that determines what actions an agent should take given environmental observations.

```mermaid
graph TB
    subgraph "Policy Interface Layer"
        AbstractPolicy["AbstractPolicy<br/>🤖 Base Policy Type"]
        plan!["plan!(π, env)<br/>→ action"]
        optimise!["optimise!(π, experience)<br/>Learning Update"]
        prob1["prob(π, env)<br/>→ Distribution"]
        prob2["prob(π, env, action)<br/>→ Probability"]
        priority["priority(π, experience)<br/>→ Priority Score"]
    end
    
    subgraph "Core Policy Implementations"
        Agent["Agent<br/>🎯 Learning Wrapper"]
        QBasedPolicy["QBasedPolicy<br/>📊 Q-Value Based"]
        RandomPolicy["RandomPolicy<br/>🎲 Random Baseline"]
        MultiAgentPolicy["MultiAgentPolicy<br/>👥 Multi-Agent Coordinator"]
    end
    
    subgraph "Environment Interaction"
        AbstractEnv["AbstractEnv<br/>🌍 Environment Interface"]
        state["state(env)<br/>Current Observation"]
        act!["act!(env, action)<br/>Execute Action"]
    end
    
    AbstractPolicy --> plan!
    AbstractPolicy --> optimise!
    AbstractPolicy --> prob1
    AbstractPolicy --> prob2
    AbstractPolicy --> priority
    
    AbstractPolicy --> Agent
    AbstractPolicy --> QBasedPolicy
    AbstractPolicy --> RandomPolicy
    AbstractPolicy --> MultiAgentPolicy
    
    plan! --> AbstractEnv
    prob1 --> AbstractEnv
    prob2 --> AbstractEnv
    
    plan! -.-> act!
    state -.-> plan!
```

Sources: [src/ReinforcementLearningBase/src/interface.jl:7-56]()

## Core Policy Methods

### plan! Method

The `plan!` function is the primary method for action selection. It takes a policy and environment, returning the action the policy chooses.

```mermaid
graph LR
    subgraph "plan! Method Flow"
        env["env::AbstractEnv<br/>Current Environment State"]
        policy["π::AbstractPolicy<br/>Decision Maker"]
        plan!["plan!(π, env)"]
        action["action<br/>Selected Action"]
        
        env --> plan!
        policy --> plan!
        plan! --> action
    end
    
    subgraph "Environment State Access"
        state_access["state(env)<br/>Get Observation"]
        action_space["action_space(env)<br/>Available Actions"]
        legal_actions["legal_action_space(env)<br/>Valid Actions"]
        
        env --> state_access
        env --> action_space
        env --> legal_actions
    end
    
    subgraph "Policy Internal State"
        policy_state["Policy Internal State<br/>May be Modified"]
        warning["⚠️ Policy π may change<br/>but env should not"]
        
        plan! --> policy_state
        plan! --> warning
    end
    
    state_access -.-> plan!
    action_space -.-> plan!
    legal_actions -.-> plan!
```

The `plan!` method has important characteristics:
- The policy `π` may modify its internal state during planning
- The environment `env` should not be modified by the policy
- Takes the full environment rather than just state to enable access to action spaces and other environment properties

Sources: [src/ReinforcementLearningBase/src/interface.jl:10-28]()

### optimise! Method

The `optimise!` function handles policy learning and parameter updates based on experience.

| Method | Purpose | Input | Behavior |
|--------|---------|--------|----------|
| `optimise!(π, experience)` | Update policy parameters | Experience data or parameters | Modifies policy internals |

The experience parameter can contain various forms of learning data depending on the policy implementation.

Sources: [src/ReinforcementLearningBase/src/interface.jl:30-35]()

### prob Methods

The probability methods provide access to the policy's action distribution:

```mermaid
graph TB
    subgraph "Probability Methods"
        prob_dist["prob(π, env)<br/>→ Distribution<br/>Full Action Distribution"]
        prob_action["prob(π, env, action)<br/>→ Scalar<br/>Action Probability"]
        discrete_only["⚠️ Discrete Actions Only<br/>For prob(π, env, action)"]
    end
    
    subgraph "Use Cases"
        exploration["Exploration Strategies<br/>Sample from Distribution"]
        analysis["Policy Analysis<br/>Examine Action Preferences"]
        logging["Logging & Debugging<br/>Monitor Policy Behavior"]
    end
    
    prob_dist --> exploration
    prob_dist --> analysis
    prob_dist --> logging
    
    prob_action --> analysis
    prob_action --> logging
    
    discrete_only --> prob_action
```

Sources: [src/ReinforcementLearningBase/src/interface.jl:37-49]()

### priority Method

The `priority` function evaluates experience importance, typically used in offline learning scenarios:

```mermaid
graph LR
    subgraph "Priority Evaluation"
        experience["experience<br/>Training Data"]
        policy["π::AbstractPolicy<br/>Evaluator"]
        priority_fn["priority(π, experience)"]
        score["Priority Score<br/>Importance Metric"]
        
        experience --> priority_fn
        policy --> priority_fn
        priority_fn --> score
    end
    
    subgraph "Applications"
        replay_buffer["Prioritized Replay<br/>Sample Important Transitions"]
        offline_rl["Offline RL<br/>Weight Training Data"]
        curriculum["Curriculum Learning<br/>Order Training Examples"]
        
        score --> replay_buffer
        score --> offline_rl
        score --> curriculum
    end
```

Sources: [src/ReinforcementLearningBase/src/interface.jl:51-56]()

## Policy-Environment Interaction Pattern

The standard interaction pattern between policies and environments follows this cycle:

```mermaid
sequenceDiagram
    participant P as "π::AbstractPolicy"
    participant E as "env::AbstractEnv"
    participant A as "Action Execution"
    
    Note over E: Environment in current state
    E->>P: Environment state available
    P->>P: Access state(env), action_space(env)
    P->>P: Internal policy computation
    P->>E: plan!(π, env) → action
    Note over P: Policy internal state may change
    E->>A: act!(env, action)
    A->>E: Environment transitions
    Note over E: New state, reward available
    E->>P: reward(env) for learning
    P->>P: optimise!(π, experience)
    Note over P: Policy parameters updated
```

Key aspects of this interaction:
- Policies receive the full environment object, not just state
- Policies can query environment properties like action spaces
- The policy's internal state may be modified during `plan!`
- Learning updates happen separately via `optimise!`

Sources: [src/ReinforcementLearningBase/src/interface.jl:10-35]()

## Testing Policy Implementations

The framework provides testing utilities to verify policy implementations work correctly with the interface:

| Testing Function | Purpose | Key Checks |
|------------------|---------|------------|
| `test_interfaces!(env)` | Validate environment-policy interaction | Action validity, state consistency |
| `test_runnable!(env, n)` | Test extended execution | Random policy execution for n steps |

These functions help ensure custom policies properly implement the required interface methods and interact correctly with environments.

Sources: [src/ReinforcementLearningBase/src/base.jl:77-227]()

## Integration with Experiment Framework

Policies integrate with the experiment system through the `Experiment` struct and `run()` function. The policy interface enables:

- Automatic action selection during experiment execution
- Learning updates at appropriate training stages  
- Probability logging for analysis and debugging
- Multi-agent coordination when needed

For details on experiment orchestration, see [Running Experiments](#3.1).

Sources: [src/ReinforcementLearningBase/src/interface.jl:7-56](), [src/ReinforcementLearningCore/src/policies/policies.jl:1-6]()

---

# Page: CommonRL Interface Integration

# CommonRL Interface Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ReinforcementLearningBase/README.md](src/ReinforcementLearningBase/README.md)
- [src/ReinforcementLearningBase/src/CommonRLInterface.jl](src/ReinforcementLearningBase/src/CommonRLInterface.jl)
- [src/ReinforcementLearningBase/src/ReinforcementLearningBase.jl](src/ReinforcementLearningBase/src/ReinforcementLearningBase.jl)
- [src/ReinforcementLearningBase/test/runtests.jl](src/ReinforcementLearningBase/test/runtests.jl)

</details>



This document covers how ReinforcementLearning.jl integrates with the CommonRLInterface package to enable interoperability between different reinforcement learning frameworks in the Julia ecosystem. The integration provides bidirectional conversion between RL.jl's `AbstractEnv` interface and CommonRLInterface's `AbstractEnv` interface, allowing environments and algorithms from different packages to work together seamlessly.

For information about the core environment interface that this builds upon, see [Environment Interface](#2.1). For details about the policy interface that works with these converted environments, see [Policy Interface](#2.2).

## Integration Architecture

The CommonRL integration implements a wrapper-based bidirectional conversion system that allows environments to move between the ReinforcementLearning.jl ecosystem and the CommonRLInterface ecosystem without losing functionality.

```mermaid
graph TB
    subgraph "ReinforcementLearning.jl Ecosystem"
        RLEnv["AbstractEnv<br/>(RL.jl Interface)"]
        RLPolicy["AbstractPolicy<br/>(RL.jl Interface)"]
    end
    
    subgraph "CommonRLInterface Integration Layer"
        CommonRLEnv["CommonRLEnv<br/>(Wrapper)"]
        RLBaseEnv["RLBaseEnv<br/>(Wrapper)"]
        Convert1["convert(CRL.AbstractEnv, env)"]
        Convert2["convert(AbstractEnv, env)"]
    end
    
    subgraph "CommonRLInterface Ecosystem"
        CRLEnv["CRL.AbstractEnv<br/>(CommonRL Interface)"]
        CRLAgent["External Agents<br/>(Other Packages)"]
    end
    
    subgraph "Method Forwarding"
        StateMapping["State Style Mapping<br/>find_state_style()"]
        ActionMapping["Action Space Mapping"]
        RewardMapping["Reward Handling"]
    end
    
    RLEnv --> Convert1
    Convert1 --> CommonRLEnv
    CommonRLEnv --> CRLEnv
    
    CRLEnv --> Convert2
    Convert2 --> RLBaseEnv
    RLBaseEnv --> RLEnv
    
    CommonRLEnv --> StateMapping
    RLBaseEnv --> StateMapping
    CommonRLEnv --> ActionMapping
    RLBaseEnv --> ActionMapping
    CommonRLEnv --> RewardMapping
    RLBaseEnv --> RewardMapping
    
    RLPolicy --> RLBaseEnv
    CRLAgent --> CommonRLEnv
```

**Sources:** [src/ReinforcementLearningBase/src/CommonRLInterface.jl:1-112]()

## CommonRLEnv: RL.jl to CommonRLInterface

The `CommonRLEnv` wrapper adapts ReinforcementLearning.jl environments to work with the CommonRLInterface standard. This enables RL.jl environments to be used by algorithms and tools from other packages that implement the CommonRLInterface.

```mermaid
graph LR
    subgraph "RL.jl Environment Methods"
        reset_rl["reset!(env.env)"]
        action_space_rl["action_space(env.env)"]
        is_terminated_rl["is_terminated(env.env)"]
        act_rl["act!(env.env, a)"]
        reward_rl["reward(env.env)"]
        state_rl["state(env.env)"]
    end
    
    subgraph "CommonRLEnv Wrapper"
        wrapper["CommonRLEnv{T}<br/>where T<:AbstractEnv"]
        env_field["env::T"]
    end
    
    subgraph "CommonRLInterface Methods"
        reset_crl["CRL.reset!(env)"]
        actions_crl["CRL.actions(env)"]
        terminated_crl["CRL.terminated(env)"]
        act_crl["CRL.act!(env, a)"]
        observe_crl["CRL.observe(env)"]
        state_crl["CRL.state(env)"]
        valid_actions_crl["CRL.valid_actions(env)"]
        valid_action_mask_crl["CRL.valid_action_mask(env)"]
    end
    
    wrapper --> env_field
    
    reset_crl --> reset_rl
    actions_crl --> action_space_rl
    terminated_crl --> is_terminated_rl
    act_crl --> act_rl
    act_crl --> reward_rl
    observe_crl --> state_rl
    state_crl --> state_rl
    valid_actions_crl --> "legal_action_space(env.env)"
    valid_action_mask_crl --> "legal_action_space_mask(env.env)"
```

### Key Method Mappings

| CommonRLInterface Method | RL.jl Method | Purpose |
|--------------------------|--------------|---------|
| `CRL.reset!(env)` | `reset!(env.env)` | Environment reset |
| `CRL.actions(env)` | `action_space(env.env)` | Available actions |
| `CRL.terminated(env)` | `is_terminated(env.env)` | Terminal state check |
| `CRL.act!(env, a)` | `act!(env.env, a)` + `reward(env.env)` | Action execution with reward |
| `CRL.observe(env)` | `state(env.env)` | Current observation |
| `CRL.valid_actions(env)` | `legal_action_space(env.env)` | Legal actions |

**Sources:** [src/ReinforcementLearningBase/src/CommonRLInterface.jl:17-60]()

## RLBaseEnv: CommonRLInterface to RL.jl

The `RLBaseEnv` wrapper adapts CommonRLInterface environments to work with ReinforcementLearning.jl. This allows environments from other packages to be used seamlessly with RL.jl algorithms and policies.

```mermaid
graph TB
    subgraph "RLBaseEnv Structure"
        struct["RLBaseEnv{T,R}<br/>where T<:CRL.AbstractEnv"]
        env_field["env::T"]
        reward_field["r::R"]
    end
    
    subgraph "State Style Determination"
        state_style["StateStyle(env::RLBaseEnv)"]
        observation_check["CRL.provided(CRL.observe, env.env)"]
        internal_check["CRL.provided(CRL.state, env.env)"]
        observation_style["Observation{Any}()"]
        internal_style["InternalState{Any}()"]
    end
    
    subgraph "Method Implementations"
        state_obs["state(env, ::Observation)"]
        state_int["state(env, ::InternalState)"]
        action_space["action_space(env)"]
        reward["reward(env)"]
        is_terminated["is_terminated(env)"]
        reset["reset!(env)"]
        act["act!(env, a)"]
    end
    
    struct --> env_field
    struct --> reward_field
    
    state_style --> observation_check
    state_style --> internal_check
    observation_check --> observation_style
    internal_check --> internal_style
    
    state_obs --> "CRL.observe(env.env)"
    state_int --> "CRL.state(env.env)"
    action_space --> "CRL.actions(env.env)"
    reward --> reward_field
    is_terminated --> "CRL.terminated(env.env)"
    reset --> "CRL.reset!(env.env)"
    act --> "CRL.act!(env.env, a)"
```

### Dynamic State Style Detection

The `RLBaseEnv` wrapper uses a dynamic system to determine what state information is available from the wrapped CommonRLInterface environment:

- **Observation Support**: Checked via `CRL.provided(CRL.observe, env.env)`
- **Internal State Support**: Checked via `CRL.provided(CRL.state, env.env)`
- **State Style Tuple**: Dynamically constructed based on available state types

**Sources:** [src/ReinforcementLearningBase/src/CommonRLInterface.jl:65-96]()

## State Style Mapping System

The integration includes a sophisticated state style mapping system that dynamically determines how to handle state information between the two interface standards.

```mermaid
graph TD
    subgraph "State Style Discovery"
        find_func["find_state_style(env, s)"]
        state_style_call["StateStyle(env)"]
        tuple_search["find_state_style(ss::Tuple, s)"]
    end
    
    subgraph "State Style Types"
        observation["Observation{Any}()"]
        internal["InternalState{Any}()"]
        empty_tuple["Tuple{}()"]
    end
    
    subgraph "State Access Methods"
        observe["CRL.observe(env.env)"]
        state_method["CRL.state(env.env)"]
        provided_check["CRL.provided(method, env)"]
    end
    
    find_func --> state_style_call
    state_style_call --> tuple_search
    tuple_search --> observation
    tuple_search --> internal
    tuple_search --> empty_tuple
    
    observation --> observe
    internal --> state_method
    provided_check --> observe
    provided_check --> state_method
```

### State Style Resolution Process

1. **Query Environment**: Call `StateStyle(env)` to get supported state types
2. **Search Tuple**: Use `find_state_style(ss::Tuple, s)` to find matching state style
3. **Map to Methods**: Route to appropriate CommonRLInterface method based on found style
4. **Fallback Handling**: Return `nothing` if no matching state style is found

**Sources:** [src/ReinforcementLearningBase/src/CommonRLInterface.jl:26-45, 73-79]()

## Conversion Functions

The integration provides automatic conversion functions that enable seamless transitions between interface types:

```mermaid
graph LR
    subgraph "Automatic Conversions"
        convert1["convert(CRL.AbstractEnv, env::AbstractEnv)"]
        convert2["convert(AbstractEnv, env::CRL.AbstractEnv)"]
        convert3["convert(RLBaseEnv, env::CRL.AbstractEnv)"]
    end
    
    subgraph "Wrapper Creation"
        create1["CommonRLEnv(env)"]
        create2["RLBaseEnv(env, 0.0f0)"]
    end
    
    subgraph "Default Assumptions"
        float32["Float32 reward type"]
        zero_reward["Initial reward = 0.0f0"]
    end
    
    convert1 --> create1
    convert2 --> create2
    convert3 --> create2
    create2 --> float32
    create2 --> zero_reward
```

### Conversion Details

- **RL.jl → CommonRL**: `convert(CRL.AbstractEnv, env::AbstractEnv)` creates `CommonRLEnv(env)`
- **CommonRL → RL.jl**: `convert(AbstractEnv, env::CRL.AbstractEnv)` creates `RLBaseEnv(env, 0.0f0)`
- **Reward Type**: Assumes `Float32` for converted CommonRL environments
- **Initial Reward**: Sets to `0.0f0` since reward cannot be determined ahead of time

**Sources:** [src/ReinforcementLearningBase/src/CommonRLInterface.jl:13-15, 70-71]()

## Action Space Integration

The integration handles different action space concepts between the two interface standards:

| Feature | RL.jl Method | CommonRLInterface Method | Integration Logic |
|---------|--------------|--------------------------|-------------------|
| Action Space | `action_space(env)` | `CRL.actions(env)` | Direct mapping |
| Legal Actions | `legal_action_space(env)` | `CRL.valid_actions(env)` | Conditional support via `CRL.provided` |
| Action Mask | `legal_action_space_mask(env)` | `CRL.valid_action_mask(env)` | Conditional support via `CRL.provided` |
| Action Style | `ActionStyle(env)` | N/A | Determined by `CRL.provided` check |

### Action Style Determination

The `ActionStyle` for `RLBaseEnv` is dynamically determined:
- **FullActionSet**: If `CRL.provided(CRL.valid_actions, env.env)` returns `true`
- **MinimalActionSet**: If legal action querying is not supported

**Sources:** [src/ReinforcementLearningBase/src/CommonRLInterface.jl:51-57, 86-87, 93-94]()

## Multi-Agent Support

The integration includes support for multi-agent environments through player management:

- **Current Player**: `current_player(env::RLBaseEnv)` maps to `CRL.player(env.env)`
- **All Players**: `players(env::RLBaseEnv)` maps to `CRL.players(env.env)`
- **Player Transitions**: `next_player!(env)` provides extensibility for sequential games

**Sources:** [src/ReinforcementLearningBase/src/CommonRLInterface.jl:96-112]()

---

# Page: Experiment Framework

# Experiment Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [.codecov.yml](.codecov.yml)
- [CITATION.bib](CITATION.bib)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
- [docs/homepage/guide/index.md](docs/homepage/guide/index.md)
- [docs/src/How_to_use_hooks.md](docs/src/How_to_use_hooks.md)
- [docs/src/How_to_write_a_customized_environment.md](docs/src/How_to_write_a_customized_environment.md)
- [docs/src/non_episodic.md](docs/src/non_episodic.md)
- [docs/src/tutorial.md](docs/src/tutorial.md)
- [src/ReinforcementLearningCore/src/core/hooks.jl](src/ReinforcementLearningCore/src/core/hooks.jl)
- [src/ReinforcementLearningCore/src/core/run.jl](src/ReinforcementLearningCore/src/core/run.jl)
- [src/ReinforcementLearningCore/src/policies/agent/multi_agent.jl](src/ReinforcementLearningCore/src/policies/agent/multi_agent.jl)
- [src/ReinforcementLearningCore/src/policies/random_policy.jl](src/ReinforcementLearningCore/src/policies/random_policy.jl)
- [src/ReinforcementLearningCore/test/core/base.jl](src/ReinforcementLearningCore/test/core/base.jl)
- [src/ReinforcementLearningCore/test/core/hooks.jl](src/ReinforcementLearningCore/test/core/hooks.jl)
- [src/ReinforcementLearningCore/test/policies/multi_agent.jl](src/ReinforcementLearningCore/test/policies/multi_agent.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/StockTradingEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/StockTradingEnv.jl)

</details>



This document covers the experiment orchestration system in ReinforcementLearning.jl, which provides a declarative approach to running reinforcement learning experiments. The framework centers around the `run()` function and uses a stage-based execution model with hooks for data collection and custom logic injection.

For information about specific policies and learning algorithms, see [Policies and Learning](#5). For details about environments, see [Environments](#4). For hook-specific documentation, see [Hooks and Data Collection](#3.2).

## Core Components Overview

The experiment framework consists of four main components that work together:

```mermaid
graph TB
    subgraph "Core Experiment Components"
        Exp["Experiment"]
        Policy["AbstractPolicy"]
        Env["AbstractEnv"] 
        StopCond["AbstractStopCondition"]
        Hook["AbstractHook"]
    end
    
    subgraph "Execution Engine"
        Run["run()"]
        InternalRun["_run()"]
    end
    
    subgraph "Execution Stages"
        PreExp["PreExperimentStage()"]
        PreEpi["PreEpisodeStage()"]
        PreAct["PreActStage()"]
        PostAct["PostActStage()"]
        PostEpi["PostEpisodeStage()"]
        PostExp["PostExperimentStage()"]
    end
    
    Exp --> Policy
    Exp --> Env
    Exp --> StopCond
    Exp --> Hook
    
    Run --> InternalRun
    InternalRun --> PreExp
    PreExp --> PreEpi
    PreEpi --> PreAct
    PreAct --> PostAct
    PostAct --> PostEpi
    PostEpi --> PostExp
```

Sources: [src/ReinforcementLearningCore/src/core/run.jl:1-79](), [src/ReinforcementLearningCore/src/core/hooks.jl:18-31]()

## Experiment Struct

The `Experiment` struct serves as a container for all experiment components:

```mermaid
graph LR
    subgraph "Experiment Structure"
        ExpStruct["Experiment"]
        PolicyField["policy::AbstractPolicy"]
        EnvField["env::AbstractEnv"]
        StopField["stop_condition::AbstractStopCondition"]
        HookField["hook::AbstractHook"]
    end
    
    ExpStruct --> PolicyField
    ExpStruct --> EnvField  
    ExpStruct --> StopField
    ExpStruct --> HookField
    
    subgraph "Usage"
        RunExp["run(experiment)"]
        RunDirect["run(policy, env, stop_condition, hook)"]
    end
    
    ExpStruct --> RunExp
    PolicyField --> RunDirect
    EnvField --> RunDirect
    StopField --> RunDirect
    HookField --> RunDirect
```

The `Experiment` struct is defined as a simple container that enables both direct usage and component-based construction:

| Field | Type | Purpose |
|-------|------|---------|
| `policy` | `AbstractPolicy` | Decision-making component |
| `env` | `AbstractEnv` | Environment to interact with |
| `stop_condition` | `AbstractStopCondition` | Termination criteria |
| `hook` | `AbstractHook` | Data collection and custom logic |

Sources: [src/ReinforcementLearningCore/src/core/run.jl:3-13]()

## Execution Stages

The experiment framework uses a stage-based execution model that allows fine-grained control over when different operations occur:

```mermaid
graph TD
    subgraph "Experiment Lifecycle"
        Start["Experiment Start"]
        PreExpStage["PreExperimentStage()"]
        EpisodeLoop["Episode Loop"]
        PreEpiStage["PreEpisodeStage()"]
        StepLoop["Step Loop"]
        PreActStage["PreActStage()"]
        Plan["plan!(policy, env)"]
        Act["act!(env, action)"]
        PostActStage["PostActStage()"]
        CheckStop["check!(stop_condition)"]
        PostEpiStage["PostEpisodeStage()"]
        PostExpStage["PostExperimentStage()"]
        End["Experiment End"]
    end
    
    Start --> PreExpStage
    PreExpStage --> EpisodeLoop
    EpisodeLoop --> PreEpiStage
    PreEpiStage --> StepLoop
    StepLoop --> PreActStage
    PreActStage --> Plan
    Plan --> Act
    Act --> PostActStage
    PostActStage --> CheckStop
    CheckStop -->|"Continue"| PreActStage
    CheckStop -->|"Stop or Episode End"| PostEpiStage
    PostEpiStage -->|"Continue"| PreEpiStage
    PostEpiStage -->|"Stop"| PostExpStage
    PostExpStage --> End
```

Each stage serves a specific purpose in the execution flow:

| Stage | When Called | Purpose |
|-------|-------------|---------|
| `PreExperimentStage` | Once at experiment start | Initialize experiment-wide state |
| `PreEpisodeStage` | Start of each episode | Reset episode-specific state |
| `PreActStage` | Before each action | Prepare for action selection |
| `PostActStage` | After each action | Process action results |
| `PostEpisodeStage` | End of each episode | Finalize episode data |
| `PostExperimentStage` | Once at experiment end | Cleanup and final processing |

Sources: [src/ReinforcementLearningCore/src/core/run.jl:36-78](), [src/ReinforcementLearningCore/src/core/hooks.jl:50-55]()

## Hook System Integration

The hook system provides the mechanism for injecting custom logic at each execution stage:

```mermaid
graph TB
    subgraph "Hook Architecture"
        AbstractHookType["AbstractHook"]
        ComposedHookType["ComposedHook"]
        EmptyHookType["EmptyHook"]
        
        subgraph "Built-in Hooks"
            StepsHook["StepsPerEpisode"]
            RewardsHook["RewardsPerEpisode"] 
            TotalRewardHook["TotalRewardPerEpisode"]
            TimeHook["TimePerStep"]
            DoEveryNStepsHook["DoEveryNSteps"]
            DoEveryNEpisodesHook["DoEveryNEpisodes"]
        end
    end
    
    subgraph "Hook Execution"
        PushMethod["push!(hook, stage, policy, env)"]
        StageDispatch["Stage-based dispatch"]
    end
    
    AbstractHookType --> ComposedHookType
    AbstractHookType --> EmptyHookType
    AbstractHookType --> StepsHook
    AbstractHookType --> RewardsHook
    AbstractHookType --> TotalRewardHook
    AbstractHookType --> TimeHook
    AbstractHookType --> DoEveryNStepsHook
    AbstractHookType --> DoEveryNEpisodesHook
    
    ComposedHookType --> PushMethod
    PushMethod --> StageDispatch
```

Hooks are called at each stage using the `push!` method, allowing for flexible composition and custom behavior injection. The `ComposedHook` type enables combining multiple hooks using the `+` operator.

Sources: [src/ReinforcementLearningCore/src/core/hooks.jl:31-78](), [src/ReinforcementLearningCore/src/core/hooks.jl:82-308]()

## Multi-Agent Support

The experiment framework supports multi-agent environments through specialized execution paths:

```mermaid
graph TB
    subgraph "Multi-Agent Execution"
        MultiPolicy["MultiAgentPolicy"]
        MultiHook["MultiAgentHook"]
        PlayerTuple["PlayerTuple"]
        
        subgraph "Execution Modes"
            Sequential["Sequential"]
            Simultaneous["Simultaneous"]
        end
        
        subgraph "Player Management"
            CurrentPlayerIter["CurrentPlayerIterator"]
            NextPlayer["next_player!()"]
        end
    end
    
    MultiPolicy --> PlayerTuple
    MultiHook --> PlayerTuple
    MultiPolicy --> Sequential
    MultiPolicy --> Simultaneous
    Sequential --> CurrentPlayerIter
    CurrentPlayerIter --> NextPlayer
```

The framework automatically dispatches to appropriate execution modes based on the environment's `DynamicStyle` trait, handling both sequential turn-based games and simultaneous multi-agent scenarios.

Sources: [src/ReinforcementLearningCore/src/policies/agent/multi_agent.jl:92-201]()

## Reset Conditions

The framework supports flexible reset conditions beyond simple environment termination:

| Reset Condition | Purpose |
|-----------------|---------|
| `ResetIfEnvTerminated` | Default - reset when environment signals termination |
| `ResetAfterNSteps` | Reset after fixed number of steps (for non-episodic tasks) |
| Custom conditions | User-defined reset logic |

This separation allows proper handling of both episodic and continuing tasks without incorrectly bootstrapping terminal state values to zero.

Sources: [docs/src/non_episodic.md:1-47]()

## Example Usage Patterns

### Basic Experiment Setup

The framework supports both direct function calls and structured experiment objects:

```julia
# Direct function call
run(
    RandomPolicy(),
    CartPoleEnv(), 
    StopAfterNEpisodes(1000),
    TotalRewardPerEpisode()
)

# Using Experiment struct
experiment = Experiment(
    RandomPolicy(),
    CartPoleEnv(),
    StopAfterNEpisodes(1000), 
    TotalRewardPerEpisode()
)
run(experiment)
```

### Hook Composition

Multiple hooks can be combined using the `+` operator:

```julia
composed_hook = TotalRewardPerEpisode() + 
                StepsPerEpisode() + 
                DoEveryNSteps(n=100) do t, agent, env
                    println("Step $t completed")
                end
```

Sources: [README.md:40-51](), [src/ReinforcementLearningCore/test/core/base.jl:59-84]()

---

# Page: Running Experiments

# Running Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [.codecov.yml](.codecov.yml)
- [CITATION.bib](CITATION.bib)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
- [docs/homepage/guide/index.md](docs/homepage/guide/index.md)
- [docs/src/How_to_use_hooks.md](docs/src/How_to_use_hooks.md)
- [docs/src/How_to_write_a_customized_environment.md](docs/src/How_to_write_a_customized_environment.md)
- [docs/src/non_episodic.md](docs/src/non_episodic.md)
- [docs/src/tutorial.md](docs/src/tutorial.md)
- [src/ReinforcementLearningCore/src/core/hooks.jl](src/ReinforcementLearningCore/src/core/hooks.jl)
- [src/ReinforcementLearningCore/src/core/run.jl](src/ReinforcementLearningCore/src/core/run.jl)
- [src/ReinforcementLearningCore/src/policies/agent/multi_agent.jl](src/ReinforcementLearningCore/src/policies/agent/multi_agent.jl)
- [src/ReinforcementLearningCore/src/policies/random_policy.jl](src/ReinforcementLearningCore/src/policies/random_policy.jl)
- [src/ReinforcementLearningCore/test/core/base.jl](src/ReinforcementLearningCore/test/core/base.jl)
- [src/ReinforcementLearningCore/test/core/hooks.jl](src/ReinforcementLearningCore/test/core/hooks.jl)
- [src/ReinforcementLearningCore/test/policies/multi_agent.jl](src/ReinforcementLearningCore/test/policies/multi_agent.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/StockTradingEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/StockTradingEnv.jl)

</details>



This page covers how to set up and execute reinforcement learning experiments using the `run()` function and `Experiment` struct. It explains the core components needed for experiments and the execution lifecycle.

For detailed information about specific components, see [Policy Interface](#2.2), [Environment Interface](#2.1), [Hooks and Data Collection](#3.2), and [Stop Conditions](#3.3).

## Core Experiment Execution

ReinforcementLearning.jl provides two primary ways to execute experiments: the functional `run()` approach and the structured `Experiment` approach.

### Basic `run()` Function

The most common way to execute experiments is using the `run()` function with four core components:

```julia
run(policy, env, stop_condition, hook)
```

#### Experiment Components Mapping

```mermaid
graph TB
    subgraph "Experiment Components"
        Policy["AbstractPolicy<br/>🤖 Decision Making"]
        Env["AbstractEnv<br/>🌍 Environment"]
        Stop["AbstractStopCondition<br/>⏹️ Termination Logic"] 
        Hook["AbstractHook<br/>📊 Data Collection"]
    end
    
    subgraph "Code Entities"
        RandomPolicy["RandomPolicy"]
        QBasedPolicy["QBasedPolicy"]
        Agent["Agent"]
        CartPoleEnv["CartPoleEnv"]
        TicTacToeEnv["TicTacToeEnv"]
        StopAfterNSteps["StopAfterNSteps"]
        StopAfterNEpisodes["StopAfterNEpisodes"]
        TotalRewardPerEpisode["TotalRewardPerEpisode"]
        EmptyHook["EmptyHook"]
    end
    
    Policy --> RandomPolicy
    Policy --> QBasedPolicy  
    Policy --> Agent
    Env --> CartPoleEnv
    Env --> TicTacToeEnv
    Stop --> StopAfterNSteps
    Stop --> StopAfterNEpisodes
    Hook --> TotalRewardPerEpisode
    Hook --> EmptyHook
```

Sources: [src/ReinforcementLearningCore/src/core/run.jl:22-31](), [README.md:45-51]()

### The `Experiment` Struct

For more structured experiment management, use the `Experiment` struct:

```julia
experiment = Experiment(policy, env, stop_condition, hook)
run(experiment)
```

| Field | Type | Purpose |
|-------|------|---------|
| `policy` | `AbstractPolicy` | Decision-making component |
| `env` | `AbstractEnv` | Environment to interact with |
| `stop_condition` | `AbstractStopCondition` | Experiment termination logic |
| `hook` | `AbstractHook` | Data collection and monitoring |

Sources: [src/ReinforcementLearningCore/src/core/run.jl:8-13](), [src/ReinforcementLearningCore/test/core/base.jl:59-84]()

## Experiment Execution Lifecycle

The experiment execution follows a stage-based lifecycle with hooks called at specific points:

#### Execution Flow Diagram

```mermaid
graph TD
    Start["Experiment Start"] --> PreExp["PreExperimentStage"]
    PreExp --> EpisodeLoop{"Episode Loop"}
    
    EpisodeLoop --> Reset["reset!(env)"]
    Reset --> PreEpi["PreEpisodeStage"]
    PreEpi --> StepLoop{"Step Loop"}
    
    StepLoop --> PreAct["PreActStage"]
    PreAct --> Plan["plan!(policy, env)"]
    Plan --> Act["act!(env, action)"]
    Act --> PostAct["PostActStage"]
    
    PostAct --> StopCheck{"check!(stop_condition)"}
    StopCheck -->|Continue| ResetCheck{"check!(reset_condition)"}
    StopCheck -->|Stop| PostEpi["PostEpisodeStage"]
    
    ResetCheck -->|Continue Episode| PreAct
    ResetCheck -->|End Episode| PostEpi
    
    PostEpi --> EpisodeCheck{"Stop Condition Met?"}
    EpisodeCheck -->|No| EpisodeLoop
    EpisodeCheck -->|Yes| PostExp["PostExperimentStage"]
    PostExp --> End["Experiment End"]
```

Sources: [src/ReinforcementLearningCore/src/core/run.jl:36-78]()

### Stage Execution Details

Each stage triggers specific actions:

| Stage | Policy Actions | Hook Actions | Environment Actions |
|-------|---------------|--------------|-------------------|
| `PreExperimentStage` | Initialize policy | Setup data collection | - |
| `PreEpisodeStage` | Episode preparation | Episode start logging | Environment reset |
| `PreActStage` | Pre-action processing | Step start logging | - |
| `PostActStage` | Learn from experience | Record step data | - |
| `PostEpisodeStage` | Episode cleanup | Episode end logging | - |
| `PostExperimentStage` | Final optimization | Display results | - |

Sources: [src/ReinforcementLearningCore/src/core/run.jl:41-76](), [src/ReinforcementLearningCore/src/core/hooks.jl:18-30]()

## Reset Conditions

By default, experiments use `ResetIfEnvTerminated()` to determine when to reset the environment. You can specify custom reset conditions:

```julia
run(policy, env, stop_condition, hook, reset_condition)
```

| Reset Condition | Behavior |
|----------------|----------|
| `ResetIfEnvTerminated()` | Reset when `is_terminated(env)` returns `true` |
| `ResetAfterNSteps(n)` | Reset every `n` steps regardless of termination |

Sources: [src/ReinforcementLearningCore/src/core/run.jl:27](), [docs/src/non_episodic.md:10-12]()

## Multi-Agent Experiments

For multi-agent environments, use `MultiAgentPolicy` and `MultiAgentHook`:

#### Multi-Agent Execution Flow

```mermaid
graph LR
    subgraph "Multi-Agent Components"
        MAP["MultiAgentPolicy"]
        MAH["MultiAgentHook"] 
        ENV["Multi-Agent Environment"]
    end
    
    subgraph "Execution Types"
        SEQ["Sequential Execution"]
        SIM["Simultaneous Execution"]
    end
    
    subgraph "Stage Processing"
        CPI["CurrentPlayerIterator"]
        PLAN["plan!(policy, env, player)"]
        ACT["act!(env, actions)"]
    end
    
    MAP --> SEQ
    MAP --> SIM
    SEQ --> CPI
    SIM --> PLAN
    CPI --> PLAN
    PLAN --> ACT
    ENV --> SEQ
    ENV --> SIM
```

Sources: [src/ReinforcementLearningCore/src/policies/agent/multi_agent.jl:92-108](), [src/ReinforcementLearningCore/src/policies/agent/multi_agent.jl:121-172]()

## Common Experiment Patterns

### Basic Learning Agent

```julia
agent = Agent(
    policy = QBasedPolicy(learner=..., explorer=...),
    trajectory = Trajectory(...)
)
run(agent, env, StopAfterNSteps(10_000), TotalRewardPerEpisode())
```

Sources: [docs/src/tutorial.md:97-114](), [src/ReinforcementLearningCore/test/core/base.jl:7-18]()

### Evaluation During Training

```julia
run(
    agent,
    env, 
    StopAfterNSteps(100_000),
    DoEveryNSteps(1000) do t, agent, env
        # Evaluation logic here
        eval_hook = TotalRewardPerEpisode(is_display_on_exit=false)
        run(agent.policy, eval_env, StopAfterNEpisodes(10), eval_hook)
        println("Evaluation at step $t: $(mean(eval_hook.rewards))")
    end
)
```

Sources: [docs/src/How_to_use_hooks.md:96-120]()

### Experiment with Custom Reset

```julia
run(
    policy,
    env,
    StopAfterNEpisodes(100),
    hook,
    ResetAfterNSteps(1000)  # Reset every 1000 steps
)
```

Sources: [docs/src/non_episodic.md:10-12]()

## Error Handling and Validation

The experiment framework includes validation through the `check(policy, env)` function, which can be overridden for custom validation logic.

Sources: [src/ReinforcementLearningCore/src/core/run.jl:29](), [src/ReinforcementLearningCore/src/core/run.jl:34]()

---

# Page: Hooks and Data Collection

# Hooks and Data Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/homepage/guide/index.md](docs/homepage/guide/index.md)
- [docs/src/How_to_use_hooks.md](docs/src/How_to_use_hooks.md)
- [docs/src/non_episodic.md](docs/src/non_episodic.md)
- [src/ReinforcementLearningCore/src/core/hooks.jl](src/ReinforcementLearningCore/src/core/hooks.jl)
- [src/ReinforcementLearningCore/src/core/run.jl](src/ReinforcementLearningCore/src/core/run.jl)
- [src/ReinforcementLearningCore/src/policies/agent/multi_agent.jl](src/ReinforcementLearningCore/src/policies/agent/multi_agent.jl)
- [src/ReinforcementLearningCore/src/policies/random_policy.jl](src/ReinforcementLearningCore/src/policies/random_policy.jl)
- [src/ReinforcementLearningCore/test/core/base.jl](src/ReinforcementLearningCore/test/core/base.jl)
- [src/ReinforcementLearningCore/test/core/hooks.jl](src/ReinforcementLearningCore/test/core/hooks.jl)
- [src/ReinforcementLearningCore/test/policies/multi_agent.jl](src/ReinforcementLearningCore/test/policies/multi_agent.jl)

</details>



This document covers the hook system in ReinforcementLearning.jl, which provides a declarative way to collect metrics, inject custom logic, and monitor experiments during training. Hooks operate at different stages of the experiment lifecycle, allowing fine-grained control over data collection and experiment monitoring.

For information about running experiments and the overall experiment framework, see [Running Experiments](#3.1). For controlling when experiments terminate, see [Stop Conditions](#3.3).

## Hook System Architecture

The hook system is built around the `AbstractHook` interface, which defines a contract for objects that can be notified at different stages of experiment execution. Hooks can be composed together and are called automatically by the experiment runner.

**Hook System Class Hierarchy**
```mermaid
graph TB
    AbstractHook["AbstractHook<br/>Base Interface"]
    EmptyHook["EmptyHook<br/>No-op Implementation"]
    ComposedHook["ComposedHook<br/>Combines Multiple Hooks"]
    
    subgraph "Data Collection Hooks"
        StepsPerEpisode["StepsPerEpisode<br/>Count Steps"]
        RewardsPerEpisode["RewardsPerEpisode<br/>Store All Rewards"]
        TotalRewardPerEpisode["TotalRewardPerEpisode<br/>Episode Totals"]
        TimePerStep["TimePerStep<br/>Performance Timing"]
        BatchStepsPerEpisode["BatchStepsPerEpisode<br/>Batched Environments"]
    end
    
    subgraph "Execution Hooks"
        DoEveryNSteps["DoEveryNSteps<br/>Periodic Step Logic"]
        DoEveryNEpisodes["DoEveryNEpisodes<br/>Periodic Episode Logic"]
        DoOnExit["DoOnExit<br/>Cleanup Logic"]
    end
    
    subgraph "Multi-Agent Support"
        MultiAgentHook["MultiAgentHook<br/>Multi-Agent Wrapper"]
    end
    
    AbstractHook --> EmptyHook
    AbstractHook --> ComposedHook
    AbstractHook --> StepsPerEpisode
    AbstractHook --> RewardsPerEpisode
    AbstractHook --> TotalRewardPerEpisode
    AbstractHook --> TimePerStep
    AbstractHook --> BatchStepsPerEpisode
    AbstractHook --> DoEveryNSteps
    AbstractHook --> DoEveryNEpisodes
    AbstractHook --> DoOnExit
    AbstractHook --> MultiAgentHook
```

Sources: [src/ReinforcementLearningCore/src/core/hooks.jl:31-308](), [src/ReinforcementLearningCore/src/policies/agent/multi_agent.jl:48-54]()

The `AbstractHook` interface uses a `push!` method dispatch system where hooks receive notifications at different experiment stages. By default, all `push!` calls are no-ops, so custom hooks only need to implement the stages they care about.

## Hook Lifecycle and Stages

Hooks are called at six distinct stages during experiment execution, providing comprehensive coverage of the experiment lifecycle:

**Hook Integration with Experiment Execution**
```mermaid
graph TD
    Start["Experiment Start"]
    PreExp["PreExperimentStage<br/>push!(hook, PreExperimentStage(), policy, env)"]
    EpisodeLoop["Episode Loop"]
    PreEpi["PreEpisodeStage<br/>push!(hook, PreEpisodeStage(), policy, env)"]
    StepLoop["Step Loop"]
    PreAct["PreActStage<br/>push!(hook, PreActStage(), policy, env)"]
    Action["plan!(policy, env)<br/>act!(env, action)"]
    PostAct["PostActStage<br/>push!(hook, PostActStage(), policy, env)"]
    CheckStop{"Stop Condition<br/>check!(stop_condition, policy, env)"}
    PostEpi["PostEpisodeStage<br/>push!(hook, PostEpisodeStage(), policy, env)"]
    PostExp["PostExperimentStage<br/>push!(hook, PostExperimentStage(), policy, env)"]
    End["Experiment End"]
    
    Start --> PreExp
    PreExp --> EpisodeLoop
    EpisodeLoop --> PreEpi
    PreEpi --> StepLoop
    StepLoop --> PreAct
    PreAct --> Action
    Action --> PostAct
    PostAct --> CheckStop
    CheckStop -->|Continue| PreAct
    CheckStop -->|Episode End| PostEpi
    PostEpi -->|Continue| EpisodeLoop
    PostEpi -->|Experiment End| PostExp
    PostExp --> End
```

Sources: [src/ReinforcementLearningCore/src/core/run.jl:36-78](), [src/ReinforcementLearningCore/src/core/hooks.jl:18-30]()

| Stage | Purpose | Typical Use Cases |
|-------|---------|-------------------|
| `PreExperimentStage` | Initialize experiment-level state | Setup logging, initialize buffers |
| `PreEpisodeStage` | Reset episode-level state | Reset timers, episode counters |
| `PreActStage` | Before action selection | Pre-action logging, state analysis |
| `PostActStage` | After environment step | Data collection, reward recording |
| `PostEpisodeStage` | After episode completion | Episode statistics, model saving |
| `PostExperimentStage` | After experiment completion | Final reporting, cleanup |

## Built-in Hook Implementations

### Data Collection Hooks

The framework provides several built-in hooks for common data collection tasks:

| Hook Type | Purpose | Key Methods | Data Access |
|-----------|---------|-------------|-------------|
| `StepsPerEpisode` | Count steps per episode | `push!` at `PostActStage`, `PostEpisodeStage` | `hook.steps` |
| `RewardsPerEpisode` | Store all rewards | `push!` at `PreEpisodeStage`, `PostActStage` | `hook.rewards` |
| `TotalRewardPerEpisode` | Episode reward sums | `push!` at `PostActStage`, `PostEpisodeStage` | `hook.rewards` |
| `TimePerStep` | Performance timing | `push!` at `PostActStage` | `hook.times` |
| `BatchStepsPerEpisode` | Batched environment steps | `push!` at `PostActStage` | `hook.steps` |

Sources: [src/ReinforcementLearningCore/src/core/hooks.jl:89-240]()

### Execution Hooks

Execution hooks allow periodic execution of custom logic:

**Periodic Execution Pattern**
```mermaid
graph LR
    DoEveryNSteps["DoEveryNSteps{F}<br/>f::F, n::Int, t::Int"]
    DoEveryNEpisodes["DoEveryNEpisodes{S,F}<br/>f::F, n::Int, t::Int"]
    DoOnExit["DoOnExit{F}<br/>f::F"]
    
    Step["PostActStage"] --> DoEveryNSteps
    Episode["PreEpisodeStage<br/>PostEpisodeStage"] --> DoEveryNEpisodes  
    Experiment["PostExperimentStage"] --> DoOnExit
    
    DoEveryNSteps --> |"t % n == 0"| Execute1["f(t, agent, env)"]
    DoEveryNEpisodes --> |"t % n == 0"| Execute2["f(t, agent, env)"]
    DoOnExit --> Execute3["f(agent, env)"]
```

Sources: [src/ReinforcementLearningCore/src/core/hooks.jl:255-307]()

## Hook Composition

Hooks can be composed using the `+` operator, creating a `ComposedHook` that calls all component hooks at each stage:

```julia
# Combine multiple hooks
composed_hook = StepsPerEpisode() + TotalRewardPerEpisode() + TimePerStep()
```

**Hook Composition Mechanics**
```mermaid
graph TD
    Hook1["Hook1<br/>AbstractHook"]
    Hook2["Hook2<br/>AbstractHook"]
    Plus["+<br/>operator"]
    ComposedHook["ComposedHook{T}<br/>hooks::T"]
    
    Stage["AbstractStage"]
    Policy["AbstractPolicy"]
    Env["AbstractEnv"]
    
    Hook1 --> Plus
    Hook2 --> Plus
    Plus --> ComposedHook
    
    Stage --> Push["push!(composed_hook, stage, policy, env)"]
    Policy --> Push
    Env --> Push
    
    Push --> _push1["_push!(stage, policy, env, hook1, hook2, ...)"]
    _push1 --> Call1["push!(hook1, stage, policy, env)"]
    _push1 --> Call2["push!(hook2, stage, policy, env)"]
```

Sources: [src/ReinforcementLearningCore/src/core/hooks.jl:36-59]()

The composition system supports nested composition and efficient dispatch through the `_push!` function that recursively calls each component hook.

## Creating Custom Hooks

Custom hooks are created by subtyping `AbstractHook` and implementing the relevant `push!` methods:

```julia
# Example structure from documentation
mutable struct TimeCostPerEpisode <: AbstractHook
    t::UInt64
    time_costs::Vector{UInt64}
end

Base.push!(h::TimeCostPerEpisode, ::PreEpisodeStage, policy, env) = h.t = time_ns()
Base.push!(h::TimeCostPerEpisode, ::PostEpisodeStage, policy, env) = push!(h.time_costs, time_ns()-h.t)
```

**Custom Hook Implementation Pattern**
```mermaid
graph TB
    CustomHook["YourCustomHook <: AbstractHook"]
    
    subgraph "Required Implementations"
        PreAct["Base.push!(hook::YourCustomHook, ::PreActStage, agent, env)"]
        PostAct["Base.push!(hook::YourCustomHook, ::PostActStage, agent, env)"]
        PreEpi["Base.push!(hook::YourCustomHook, ::PreEpisodeStage, agent, env)"]
        PostEpi["Base.push!(hook::YourCustomHook, ::PostEpisodeStage, agent, env)"]
        PreExp["Base.push!(hook::YourCustomHook, ::PreExperimentStage, agent, env)"]
        PostExp["Base.push!(hook::YourCustomHook, ::PostExperimentStage, agent, env)"]
    end
    
    subgraph "Data Access"
        GetIndex["Base.getindex(hook::YourCustomHook)"]
    end
    
    CustomHook --> PreAct
    CustomHook --> PostAct
    CustomHook --> PreEpi
    CustomHook --> PostEpi
    CustomHook --> PreExp
    CustomHook --> PostExp
    CustomHook --> GetIndex
```

Sources: [docs/src/How_to_use_hooks.md:65-78](), [src/ReinforcementLearningCore/src/core/hooks.jl:18-30]()

By convention, custom hooks should implement `Base.getindex(hook::YourHook)` to provide access to collected data.

## Multi-Agent Hook Support

The framework provides specialized support for multi-agent environments through `MultiAgentHook`:

**Multi-Agent Hook Architecture**
```mermaid
graph TB
    MultiAgentHook["MultiAgentHook{players,T}<br/>hooks::PlayerTuple{players,T}"]
    PlayerTuple["PlayerTuple{N,T}<br/>data::NamedTuple{N,T}"]
    
    subgraph "Player-Specific Hooks"
        Hook1["Hook for Player(:Cross)"]
        Hook2["Hook for Player(:Nought)"]
        HookN["Hook for Player(N)"]
    end
    
    MultiAgentHook --> PlayerTuple
    PlayerTuple --> Hook1
    PlayerTuple --> Hook2
    PlayerTuple --> HookN
    
    subgraph "Multi-Agent Dispatch"
        MAStage["push!(multiagent_hook, stage, multiagent_policy, env)"]
        PlayerLoop["for player in players(env)"]
        PlayerPush["push!(hook[player], stage, policy[player], env, player)"]
    end
    
    MAStage --> PlayerLoop
    PlayerLoop --> PlayerPush
```

Sources: [src/ReinforcementLearningCore/src/policies/agent/multi_agent.jl:48-54](), [src/ReinforcementLearningCore/src/policies/agent/multi_agent.jl:246-250]()

Multi-agent hooks automatically distribute calls to player-specific hooks, allowing the same hook types to work seamlessly in both single-agent and multi-agent contexts. The `MultiAgentHook` uses a `PlayerTuple` structure to map players to their respective hooks.

## Hook Testing Framework

The framework includes comprehensive testing utilities for hooks:

**Hook Testing Utilities**
```mermaid
graph LR
    TestNoop["test_noop!(hook)<br/>Verify no unintended side effects"]
    TestRun["test_run!(hook)<br/>Execute full experiment run"]
    MockHook["MockHook <: AbstractHook<br/>Test helper"]
    
    TestFlow["Testing Flow"]
    
    TestFlow --> TestNoop
    TestFlow --> TestRun
    TestNoop --> MockHook
    
    TestNoop --> Stages["Test all stages:<br/>PreActStage, PostActStage,<br/>PreEpisodeStage, PostEpisodeStage,<br/>PreExperimentStage, PostExperimentStage"]
    
    TestRun --> FullRun["run(RandomPolicy(), RandomWalk1D(),<br/>StopAfterNEpisodes(100), hook)"]
```

Sources: [src/ReinforcementLearningCore/test/core/hooks.jl:1-195]()

The testing framework verifies that hooks don't have unintended side effects and work correctly in realistic experiment scenarios, supporting both single-agent and multi-agent testing modes.

---

# Page: Stop Conditions

# Stop Conditions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ReinforcementLearningCore/src/core/stop_conditions.jl](src/ReinforcementLearningCore/src/core/stop_conditions.jl)
- [src/ReinforcementLearningCore/src/policies/learners/td_learner.jl](src/ReinforcementLearningCore/src/policies/learners/td_learner.jl)
- [src/ReinforcementLearningCore/src/policies/q_based_policy.jl](src/ReinforcementLearningCore/src/policies/q_based_policy.jl)
- [src/ReinforcementLearningCore/test/core/core.jl](src/ReinforcementLearningCore/test/core/core.jl)
- [src/ReinforcementLearningCore/test/core/stop_conditions.jl](src/ReinforcementLearningCore/test/core/stop_conditions.jl)
- [src/ReinforcementLearningCore/test/policies/learners/abstract_learner.jl](src/ReinforcementLearningCore/test/policies/learners/abstract_learner.jl)
- [src/ReinforcementLearningCore/test/runtests.jl](src/ReinforcementLearningCore/test/runtests.jl)

</details>



Stop conditions control when experiments terminate and training stops. They provide flexible mechanisms for defining experiment duration based on step counts, episode counts, performance metrics, time budgets, or custom criteria. For information about setting up and running experiments, see [Running Experiments](#3.1).

## AbstractStopCondition Interface

All stop conditions inherit from `AbstractStopCondition` and implement the `check!` function that determines whether to terminate the experiment. The framework calls this function during experiment execution to evaluate termination criteria.

```mermaid
classDiagram
    class AbstractStopCondition {
        <<abstract>>
        +check!(condition, policy, env) Bool
    }
    
    class StopAfterNSteps {
        +step: Int
        +cur: Int 
        +progress: ProgressMeter
        +check!(condition, policy, env) Bool
    }
    
    class StopAfterNEpisodes {
        +episode: Int
        +cur: Int
        +progress: ProgressMeter  
        +check!(condition, policy, env) Bool
    }
    
    class StopIfEnvTerminated {
        +check!(condition, policy, env) Bool
    }
    
    class StopSignal {
        +is_stop: Ref{Bool}
        +check!(condition, policy, env) Bool
    }
    
    class StopAfterNoImprovement {
        +fn: Function
        +patience: Int
        +δ: Number
        +peak: Number
        +counter: Int
        +check!(condition, policy, env) Bool
    }
    
    class StopAfterNSeconds {
        +budget: Float64
        +deadline: Float64
        +check!(condition, policy, env) Bool
    }
    
    AbstractStopCondition <|-- StopAfterNSteps
    AbstractStopCondition <|-- StopAfterNEpisodes  
    AbstractStopCondition <|-- StopIfEnvTerminated
    AbstractStopCondition <|-- StopSignal
    AbstractStopCondition <|-- StopAfterNoImprovement
    AbstractStopCondition <|-- StopAfterNSeconds
```

Sources: [src/ReinforcementLearningCore/src/core/stop_conditions.jl:7-7](), [src/ReinforcementLearningCore/src/core/stop_conditions.jl:1-2]()

## Basic Stop Conditions

### StopAfterNSteps

`StopAfterNSteps` terminates experiments after a specified number of environment steps. It includes optional progress tracking using `ProgressMeter`.

| Parameter | Type | Description |
|-----------|------|-------------|
| `step` | Int | Total number of steps before stopping |
| `cur` | Int | Current step count (default: 1) |
| `is_show_progress` | Bool | Whether to display progress bar (default: true) |

The condition increments its counter on each `check!` call and returns `true` when `cur >= step`.

Sources: [src/ReinforcementLearningCore/src/core/stop_conditions.jl:44-76]()

### StopAfterNEpisodes

`StopAfterNEpisodes` terminates experiments after a specified number of episodes. It only increments the episode counter when `is_terminated(env)` returns `true`.

| Parameter | Type | Description |
|-----------|------|-------------|
| `episode` | Int | Total number of episodes before stopping |
| `cur` | Int | Current episode count (default: 0) |
| `is_show_progress` | Bool | Whether to display progress bar (default: true) |

Sources: [src/ReinforcementLearningCore/src/core/stop_conditions.jl:82-119]()

### StopIfEnvTerminated

`StopIfEnvTerminated` immediately stops when the environment reaches a terminal state. This is useful for single-episode experiments or when the environment itself defines the natural stopping point.

Sources: [src/ReinforcementLearningCore/src/core/stop_conditions.jl:173-180]()

### StopSignal

`StopSignal` provides manual control over experiment termination. It maintains a `Ref{Bool}` that can be set externally to stop the experiment.

```julia
stop_signal = StopSignal()
# During experiment: stop_signal[] = true to terminate
```

Sources: [src/ReinforcementLearningCore/src/core/stop_conditions.jl:186-200]()

## Composite Stop Conditions

Composite stop conditions combine multiple stop conditions using logical operations.

```mermaid
classDiagram
    class AbstractStopCondition {
        <<abstract>>
    }
    
    class StopIfAny {
        +stop_conditions: Tuple
        +check!(condition, policy, env) Bool
    }
    
    class StopIfAll {
        +stop_conditions: Tuple  
        +check!(condition, policy, env) Bool
    }
    
    AbstractStopCondition <|-- StopIfAny
    AbstractStopCondition <|-- StopIfAll
    
    StopIfAny --> "1..*" AbstractStopCondition : "any()"
    StopIfAll --> "1..*" AbstractStopCondition : "all()"
```

### StopIfAny

`StopIfAny` returns `true` when any of its constituent stop conditions evaluate to `true`. This implements OR logic for combining conditions.

```julia
stop_condition = StopIfAny(
    StopAfterNSteps(1000),
    StopAfterNSeconds(300.0)  
)
```

### StopIfAll

`StopIfAll` returns `true` only when all of its constituent stop conditions evaluate to `true`. This implements AND logic for combining conditions.

Sources: [src/ReinforcementLearningCore/src/core/stop_conditions.jl:13-38]()

## Advanced Stop Conditions

### StopAfterNoImprovement

`StopAfterNoImprovement` implements early stopping based on performance monitoring. It tracks a metric function and stops training when no improvement is observed for a specified patience period.

| Parameter | Type | Description |
|-----------|------|-------------|
| `fn` | Function | Function returning scalar performance metric (higher = better) |
| `patience` | Int | Number of checks without improvement before stopping |
| `δ` | Number | Minimum improvement threshold (default: 0.0) |

The condition maintains peak performance and a counter. It resets the counter when improvement exceeds the threshold `δ` and stops when the counter exceeds patience.

```julia
# Stop if reward hasn't improved for 100 episodes
stop_condition = StopAfterNoImprovement(
    () -> total_reward_per_episode.reward,
    100,  # patience
    0.01  # minimum improvement threshold
)
```

Sources: [src/ReinforcementLearningCore/src/core/stop_conditions.jl:121-167]()

### StopAfterNSeconds

`StopAfterNSeconds` provides time-based termination using a time budget. It calculates a deadline during reset and compares against current time during checks.

| Parameter | Type | Description |
|-----------|------|-------------|
| `budget` | Float64 | Time budget in seconds |
| `deadline` | Float64 | Calculated deadline (set during reset) |

The condition requires calling `reset!` before use to establish the deadline.

Sources: [src/ReinforcementLearningCore/src/core/stop_conditions.jl:202-224]()

## Integration with Experiment Framework

Stop conditions integrate into the experiment execution lifecycle through the `check!` function called during experiment stages. The framework evaluates stop conditions and terminates the experiment loop when any condition returns `true`.

```mermaid
sequenceDiagram
    participant "Experiment Loop" as Loop
    participant "Stop Condition" as Stop
    participant "Policy" as Policy  
    participant "Environment" as Env
    
    Loop->>Stop: "check!(condition, policy, env)"
    Stop->>Policy: "access policy state (if needed)"
    Stop->>Env: "is_terminated(env) (if needed)"
    Stop->>Stop: "evaluate termination logic"
    Stop-->>Loop: "true/false"
    
    alt condition returns true
        Loop->>Loop: "terminate experiment"
    else condition returns false  
        Loop->>Loop: "continue experiment"
    end
```

The `check!` function signature provides access to both the policy and environment, enabling stop conditions to base decisions on:
- Step/episode counts (maintained internally)
- Environment state (via `is_terminated(env)`) 
- Policy performance (via custom metric functions)
- External signals (via `StopSignal`)
- Time budgets (via system time)

Sources: [src/ReinforcementLearningCore/src/core/stop_conditions.jl:25-26](), [src/ReinforcementLearningCore/src/core/stop_conditions.jl:36-37](), [src/ReinforcementLearningCore/test/core/stop_conditions.jl:1-84]()

---

# Page: Environments

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/homepage/blog/a_practical_introduction_to_RL.jl/index.html](docs/homepage/blog/a_practical_introduction_to_RL.jl/index.html)
- [docs/homepage/blog/ospp_final_term_report_210370741/index.md](docs/homepage/blog/ospp_final_term_report_210370741/index.md)
- [src/ReinforcementLearningEnvironments/README.md](src/ReinforcementLearningEnvironments/README.md)
- [src/ReinforcementLearningEnvironments/src/ReinforcementLearningEnvironments.jl](src/ReinforcementLearningEnvironments/src/ReinforcementLearningEnvironments.jl)
- [src/ReinforcementLearningEnvironments/src/environments/3rd_party/AcrobotEnv.jl](src/ReinforcementLearningEnvironments/src/environments/3rd_party/AcrobotEnv.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/CartPoleEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/CartPoleEnv.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/GraphShortestPathEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/GraphShortestPathEnv.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/KuhnPokerEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/KuhnPokerEnv.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/MontyHallEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/MontyHallEnv.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/MountainCarEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/MountainCarEnv.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/MultiArmBanditsEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/MultiArmBanditsEnv.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/PendulumEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/PendulumEnv.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/TigerProblemEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/TigerProblemEnv.jl)
- [src/ReinforcementLearningEnvironments/src/plots.jl](src/ReinforcementLearningEnvironments/src/plots.jl)
- [src/ReinforcementLearningEnvironments/test/environments/examples/cart_pole.jl](src/ReinforcementLearningEnvironments/test/environments/examples/cart_pole.jl)
- [src/ReinforcementLearningEnvironments/test/runtests.jl](src/ReinforcementLearningEnvironments/test/runtests.jl)

</details>



This document covers the environment ecosystem in ReinforcementLearning.jl, including built-in environments, third-party integrations, and the dynamic loading architecture that enables broad environment support with minimal dependencies. For information about implementing custom environments, see [Creating Custom Environments](#4.4). For environment wrappers and transformations, see [Environment Wrappers](#4.3).

## Environment Ecosystem Architecture

The ReinforcementLearningEnvironments.jl package serves as a comprehensive hub for reinforcement learning environments, implementing a modular architecture that separates built-in environments from third-party integrations through a dynamic loading system.

```mermaid
graph TB
    subgraph "ReinforcementLearningEnvironments.jl"
        MainModule["ReinforcementLearningEnvironments.jl<br/>Main Module"]
        BuiltIn["environments/environments.jl<br/>Built-in Environment Registry"]
        Converters["converters.jl<br/>Environment Converters"]
    end
    
    subgraph "Built-in Environments"
        Classic["Classic Control<br/>CartPoleEnv, MountainCarEnv<br/>PendulumEnv"]
        Games["Game Environments<br/>KuhnPokerEnv, MontyHallEnv<br/>TigerProblemEnv"]
        Bandits["Bandit Problems<br/>MultiArmBanditsEnv"]
        Graphs["Graph Problems<br/>GraphShortestPathEnv"]
    end
    
    subgraph "Third-party Integrations"
        AtariInteg["atari.jl<br/>@require ArcadeLearningEnvironment"]
        GymInteg["gym.jl<br/>@require PyCall"]
        PettingZooInteg["pettingzoo.jl<br/>@require PyCall"] 
        OpenSpielInteg["open_spiel.jl<br/>@require OpenSpiel"]
        SnakeInteg["snake.jl<br/>@require SnakeGames"]
        AcrobotInteg["AcrobotEnv.jl<br/>@require OrdinaryDiffEq"]
    end
    
    subgraph "External Dependencies"
        ALE["ArcadeLearningEnvironment<br/>Atari Games"]
        PyCall["PyCall<br/>Python Bridge"]
        OpenSpiel["OpenSpiel<br/>Game Theory"]
        SnakeGames["SnakeGames<br/>Snake Variants"]
        DiffEq["OrdinaryDiffEq<br/>Differential Equations"]
    end
    
    MainModule --> BuiltIn
    MainModule --> Converters
    
    BuiltIn --> Classic
    BuiltIn --> Games  
    BuiltIn --> Bandits
    BuiltIn --> Graphs
    
    MainModule -.->|"@require"| AtariInteg
    MainModule -.->|"@require"| GymInteg
    MainModule -.->|"@require"| PettingZooInteg
    MainModule -.->|"@require"| OpenSpielInteg
    MainModule -.->|"@require"| SnakeInteg
    MainModule -.->|"@require"| AcrobotInteg
    
    AtariInteg --> ALE
    GymInteg --> PyCall
    PettingZooInteg --> PyCall
    OpenSpielInteg --> OpenSpiel
    SnakeInteg --> SnakeGames
    AcrobotInteg --> DiffEq
```

**Environment Ecosystem Architecture**

The architecture enables the package to provide a wide range of environments while maintaining minimal required dependencies. Built-in environments have no external dependencies, while third-party environments are loaded conditionally when their dependencies are available.

**Sources:** [src/ReinforcementLearningEnvironments/src/ReinforcementLearningEnvironments.jl:1-37](), [src/ReinforcementLearningEnvironments/src/environments/environments.jl:11]()

## Dynamic Loading System

The package uses Julia's `@require` macro to implement conditional dependency loading, allowing users to access third-party environments only when the necessary dependencies are installed.

```mermaid
graph LR
    subgraph "Package Initialization"
        Init["__init__() Function"]
        RequireChecks["@require Dependency Checks"]
    end
    
    subgraph "Conditional Loading"
        AtariCheck["@require ArcadeLearningEnvironment<br/>UUID: b7f77d8d-088d-5e02-8ac0-89aab2acc977"]
        PyCallCheck["@require PyCall<br/>UUID: 438e738f-606a-5dbb-bf0a-cddfbfd45ab0"]
        OpenSpielCheck["@require OpenSpiel<br/>UUID: ceb70bd2-fe3f-44f0-b81f-41608acaf2f2"]
        SnakeCheck["@require SnakeGames<br/>UUID: 34dccd9f-48d6-4445-aa0f-8c2e373b5429"]
        DiffEqCheck["@require OrdinaryDiffEq<br/>UUID: 1dea7af3-3e70-54e6-95c3-0bf5283fa5ed"]
        PlotsCheck["@require Plots<br/>UUID: 91a5bcdd-55d7-5caf-9e0b-520d859cae80"]
    end
    
    subgraph "Environment Files"
        AtariFile["environments/3rd_party/atari.jl"]
        GymFile["environments/3rd_party/gym.jl"]
        PettingZooFile["environments/3rd_party/pettingzoo.jl"]
        OpenSpielFile["environments/3rd_party/open_spiel.jl"]
        SnakeFile["environments/3rd_party/snake.jl"]
        AcrobotFile["environments/3rd_party/AcrobotEnv.jl"]
        PlotsFile["plots.jl"]
    end
    
    Init --> RequireChecks
    RequireChecks --> AtariCheck
    RequireChecks --> PyCallCheck
    RequireChecks --> OpenSpielCheck
    RequireChecks --> SnakeCheck
    RequireChecks --> DiffEqCheck
    RequireChecks --> PlotsCheck
    
    AtariCheck -.->|"if available"| AtariFile
    PyCallCheck -.->|"if available"| GymFile
    PyCallCheck -.->|"if available"| PettingZooFile
    OpenSpielCheck -.->|"if available"| OpenSpielFile
    SnakeCheck -.->|"if available"| SnakeFile
    DiffEqCheck -.->|"if available"| AcrobotFile
    PlotsCheck -.->|"if available"| PlotsFile
```

**Dynamic Loading System with @require Macro**

The dynamic loading mechanism ensures that:
- Core functionality works without any optional dependencies
- Third-party environments become available when dependencies are installed
- PyCall enables multiple Python-based environment libraries (Gym, PettingZoo)
- Plotting functionality is conditionally available

**Sources:** [src/ReinforcementLearningEnvironments/src/ReinforcementLearningEnvironments.jl:15-35]()

## Built-in Environments

ReinforcementLearningEnvironments.jl includes several built-in environments that require no external dependencies, covering classic control problems, game theory scenarios, and educational examples.

### Classic Control Environments

| Environment | Description | State Space | Action Space | Key Features |
|-------------|-------------|-------------|--------------|--------------|
| `CartPoleEnv` | Balance pole on moving cart | 4D continuous | Discrete (2) or Continuous | Configurable physics parameters |
| `MountainCarEnv` | Drive underpowered car up hill | 2D continuous | Discrete (3) or Continuous | Goal position and velocity constraints |
| `PendulumEnv` | Swing pendulum to upright position | 3D continuous | Discrete or Continuous | Torque limits and energy costs |

The `CartPoleEnv` implements the classic pole balancing problem with configurable parameters:

```mermaid
graph TB
    subgraph "CartPoleEnv Structure"
        CartPoleEnv["CartPoleEnv{T,ACT}"]
        Params["CartPoleEnvParams{T}<br/>gravity, masscart, masspole<br/>halflength, forcemag, dt<br/>thetathreshold, xthreshold<br/>max_steps"]
        State["state::Vector{T}<br/>[x, xdot, theta, thetadot]"]
        Action["action::ACT<br/>Int (discrete) or Float (continuous)"]
        Physics["_step! Function<br/>Physics simulation<br/>Termination checking"]
    end
    
    subgraph "Configuration Options"
        Discrete["Discrete Actions<br/>action ∈ {1, 2}<br/>mapped to {-1, 1} force"]
        Continuous["Continuous Actions<br/>action ∈ [-1, 1]<br/>direct force control"]
        Parameters["Configurable Parameters<br/>T=Float64, continuous=false<br/>gravity=9.8, dt=0.02<br/>Custom physics parameters"]
    end
    
    CartPoleEnv --> Params
    CartPoleEnv --> State
    CartPoleEnv --> Action
    Params --> Physics
    
    Action --> Discrete
    Action --> Continuous
    CartPoleEnv --> Parameters
```

**CartPoleEnv Architecture and Configuration**

**Sources:** [src/ReinforcementLearningEnvironments/src/environments/examples/CartPoleEnv.jl:1-141](), [src/ReinforcementLearningEnvironments/src/environments/examples/MountainCarEnv.jl:1-137](), [src/ReinforcementLearningEnvironments/src/environments/examples/PendulumEnv.jl:1-123]()

### Game Theory and Multi-Agent Environments

| Environment | Type | Players | Information | Key Concepts |
|-------------|------|---------|-------------|--------------|
| `KuhnPokerEnv` | Imperfect Information Game | 2 + Chance | Private cards | Sequential actions, bluffing |
| `MontyHallEnv` | Decision Problem | 1 | Full action set | Conditional probability |
| `TigerProblemEnv` | POMDP | 1 | Partial observation | Belief state, observation noise |
| `MultiArmBanditsEnv` | Bandit Problem | 1 | Minimal action set | Exploration vs exploitation |

The `KuhnPokerEnv` demonstrates implementation of games with chance players and imperfect information:

```mermaid
graph TB
    subgraph "KuhnPokerEnv Game Flow"
        Start["Game Start<br/>cards=[], actions=[]"]
        ChancePhase["Chance Player Phase<br/>Deal cards to players"]
        Player1["Player 1 Action<br/>pass or bet"]
        Player2["Player 2 Action<br/>pass or bet"]
        Resolution["Game Resolution<br/>Compare cards, calculate rewards"]
    end
    
    subgraph "Game State Components"
        Cards["cards::Vector{Symbol}<br/>[:J, :Q, :K] combinations"]
        Actions["actions::Vector{Symbol}<br/>[:pass, :bet] sequence"]
        Players["Players<br/>Player(1), Player(2)<br/>CHANCE_PLAYER"]
        Rewards["KUHN_POKER_REWARD_TABLE<br/>Terminal rewards based on<br/>cards and actions"]
    end
    
    subgraph "Information Structure"
        PrivateInfo["InformationSet{Tuple{Vararg{Symbol}}}<br/>Player sees own card + actions"]
        PublicInfo["Public State<br/>Action sequence visible"]
        ChanceInfo["Chance Player Info<br/>Cards dealt so far"]
    end
    
    Start --> ChancePhase
    ChancePhase --> Player1
    Player1 --> Player2
    Player2 --> Resolution
    
    ChancePhase --> Cards
    Player1 --> Actions
    Player2 --> Actions
    Resolution --> Rewards
    
    Cards --> PrivateInfo
    Actions --> PublicInfo
    Cards --> ChanceInfo
```

**KuhnPokerEnv Game Structure and Information Flow**

**Sources:** [src/ReinforcementLearningEnvironments/src/environments/examples/KuhnPokerEnv.jl:1-166](), [src/ReinforcementLearningEnvironments/src/environments/examples/MontyHallEnv.jl:1-117](), [src/ReinforcementLearningEnvironments/src/environments/examples/TigerProblemEnv.jl:1-78](), [src/ReinforcementLearningEnvironments/src/environments/examples/MultiArmBanditsEnv.jl:1-101]()

## Third-party Environment Integration

The package supports several major third-party environment libraries through conditional loading, enabling access to hundreds of environments when the appropriate dependencies are installed.

### Python Environment Libraries

| Integration | Environments | Requirements | Key Features |
|-------------|--------------|--------------|--------------|
| OpenAI Gym | 100+ environments | PyCall, Python gym | Classic RL benchmarks |
| PettingZoo | Multi-agent environments | PyCall, Python pettingzoo | Cooperative and competitive games |
| Atari | Arcade Learning Environment | ArcadeLearningEnvironment.jl | Classic Atari games |
| OpenSpiel | Game theory environments | OpenSpiel.jl | Strategic games, tournaments |

### Specialized Environment Packages

The package also integrates with Julia-specific environment packages:

- **SnakeGames.jl**: Snake game variants for testing navigation algorithms
- **OrdinaryDiffEq.jl**: Enables `AcrobotEnv` with continuous dynamics simulation

The `AcrobotEnv` demonstrates integration with differential equation solvers for complex dynamics:

```mermaid
graph TB
    subgraph "AcrobotEnv Integration"
        AcrobotEnv["AcrobotEnv{T}<br/>Double pendulum dynamics"]
        Params["AcrobotEnvParams{T}<br/>link_length_a, link_length_b<br/>link_mass_a, link_mass_b<br/>Physical parameters"]
        ODESystem["OrdinaryDiffEq Integration<br/>dsdt() governing equations<br/>RK4 solver"]
    end
    
    subgraph "Dynamic Loading"
        RequireCheck["@require OrdinaryDiffEq<br/>UUID: 1dea7af3-3e70-54e6-95c3-0bf5283fa5ed"]
        IncludeFile["include('environments/3rd_party/AcrobotEnv.jl')"]
        ODEProblem["ODEProblem(dsdt, s_augmented, (0.0, dt), env)"]
        Solver["solve(ode, RK4())"]
    end
    
    subgraph "Physics Simulation"
        StateVector["s_augmented = [theta1, theta2, dtheta1, dtheta2, torque]"]
        Dynamics["dsdt function<br/>Compute derivatives<br/>Handle constraints"]
        Integration["Numerical integration<br/>dt timestep<br/>Velocity bounds"]
    end
    
    AcrobotEnv --> Params
    AcrobotEnv --> ODESystem
    
    RequireCheck --> IncludeFile
    IncludeFile --> ODEProblem
    ODEProblem --> Solver
    
    ODESystem --> StateVector
    StateVector --> Dynamics
    Dynamics --> Integration
```

**AcrobotEnv Integration with OrdinaryDiffEq**

**Sources:** [src/ReinforcementLearningEnvironments/src/environments/3rd_party/AcrobotEnv.jl:1-226](), [src/ReinforcementLearningEnvironments/src/ReinforcementLearningEnvironments.jl:19-33]()

## Environment Interface and Traits

All environments in the ecosystem implement the `AbstractEnv` interface defined in ReinforcementLearningBase.jl, with trait functions that classify environment characteristics.

### Core Interface Methods

| Method | Purpose | Required/Optional |
|--------|---------|------------------|
| `act!(env, action)` | Execute action in environment | Required |
| `reset!(env)` | Reset environment to initial state | Required |
| `state(env, style, player)` | Get current state/observation | Required |
| `reward(env)` | Get current reward | Required |
| `is_terminated(env)` | Check if episode ended | Required |
| `action_space(env)` | Define valid actions | Required |
| `state_space(env)` | Define state space | Optional |

### Environment Trait System

Environments are classified using trait functions that describe their characteristics:

```mermaid
graph TB
    subgraph "Environment Traits"
        NumAgent["NumAgentStyle<br/>SINGLE_AGENT vs MultiAgent(n)"]
        Dynamic["DynamicStyle<br/>SEQUENTIAL vs SIMULTANEOUS"]
        ActionStyle["ActionStyle<br/>MINIMAL_ACTION_SET vs FULL_ACTION_SET"]
        InfoStyle["InformationStyle<br/>PERFECT_INFORMATION vs IMPERFECT_INFORMATION"]
        StateStyle["StateStyle<br/>Observation{T} vs InternalState{T}"]
        RewardStyle["RewardStyle<br/>STEP_REWARD vs TERMINAL_REWARD"]
        UtilityStyle["UtilityStyle<br/>ZERO_SUM vs GENERAL_SUM"]
        ChanceStyle["ChanceStyle<br/>DETERMINISTIC vs STOCHASTIC"]
    end
    
    subgraph "Example Classifications"
        CartPole["CartPoleEnv<br/>SINGLE_AGENT, SEQUENTIAL<br/>MINIMAL_ACTION_SET<br/>PERFECT_INFORMATION<br/>STEP_REWARD, DETERMINISTIC"]
        KuhnPoker["KuhnPokerEnv<br/>MultiAgent(2), SEQUENTIAL<br/>MINIMAL_ACTION_SET<br/>IMPERFECT_INFORMATION<br/>TERMINAL_REWARD, ZERO_SUM<br/>EXPLICIT_STOCHASTIC"]
        MontyHall["MontyHallEnv<br/>SINGLE_AGENT, SEQUENTIAL<br/>FULL_ACTION_SET<br/>IMPERFECT_INFORMATION<br/>TERMINAL_REWARD, STOCHASTIC"]
    end
    
    NumAgent --> CartPole
    Dynamic --> CartPole
    ActionStyle --> CartPole
    InfoStyle --> CartPole
    
    NumAgent --> KuhnPoker
    ActionStyle --> KuhnPoker
    InfoStyle --> KuhnPoker
    RewardStyle --> KuhnPoker
    
    ActionStyle --> MontyHall
    InfoStyle --> MontyHall
    ChanceStyle --> MontyHall
```

**Environment Trait Classification System**

The trait system enables algorithms to automatically adapt to different environment types and provides compile-time optimizations for environment-specific behaviors.

**Sources:** [src/ReinforcementLearningEnvironments/src/environments/examples/CartPoleEnv.jl:84-96](), [src/ReinforcementLearningEnvironments/src/environments/examples/KuhnPokerEnv.jl:158-166](), [src/ReinforcementLearningEnvironments/src/environments/examples/MontyHallEnv.jl:109-116]()

## Testing and Validation

The package includes comprehensive testing infrastructure to ensure environment implementations follow the standard interface and behave correctly.

### Test Infrastructure

| Test Type | Purpose | Implementation |
|-----------|---------|----------------|
| Interface Tests | Verify required methods | `RLBase.test_interfaces!(env)` |
| Runnable Tests | Check episode execution | `RLBase.test_runnable!(env)` |
| Integration Tests | Test third-party loading | Conditional test execution |
| Environment-Specific Tests | Validate domain logic | Custom test scenarios |

The testing system automatically validates that environments implement the required interface correctly and can execute complete episodes without errors.

**Sources:** [src/ReinforcementLearningEnvironments/test/environments/examples/cart_pole.jl:1-12](), [src/ReinforcementLearningEnvironments/test/runtests.jl:1-28]()

---

# Page: Built-in Environments

# Built-in Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/homepage/blog/a_practical_introduction_to_RL.jl/index.html](docs/homepage/blog/a_practical_introduction_to_RL.jl/index.html)
- [docs/homepage/blog/ospp_final_term_report_210370741/index.md](docs/homepage/blog/ospp_final_term_report_210370741/index.md)
- [src/ReinforcementLearningEnvironments/src/environments/3rd_party/AcrobotEnv.jl](src/ReinforcementLearningEnvironments/src/environments/3rd_party/AcrobotEnv.jl)
- [src/ReinforcementLearningEnvironments/src/environments/3rd_party/snake.jl](src/ReinforcementLearningEnvironments/src/environments/3rd_party/snake.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/CartPoleEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/CartPoleEnv.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/GraphShortestPathEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/GraphShortestPathEnv.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/KuhnPokerEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/KuhnPokerEnv.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/MontyHallEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/MontyHallEnv.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/MountainCarEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/MountainCarEnv.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/MultiArmBanditsEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/MultiArmBanditsEnv.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/PendulumEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/PendulumEnv.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/PigEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/PigEnv.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/RandomWalk1D.jl](src/ReinforcementLearningEnvironments/src/environments/examples/RandomWalk1D.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/RockPaperScissorsEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/RockPaperScissorsEnv.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/TicTacToeEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/TicTacToeEnv.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/TigerProblemEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/TigerProblemEnv.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/TinyHanabiEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/TinyHanabiEnv.jl)
- [src/ReinforcementLearningEnvironments/src/environments/wrappers/DefaultStateStyle.jl](src/ReinforcementLearningEnvironments/src/environments/wrappers/DefaultStateStyle.jl)
- [src/ReinforcementLearningEnvironments/src/plots.jl](src/ReinforcementLearningEnvironments/src/plots.jl)
- [src/ReinforcementLearningEnvironments/test/environments/examples/cart_pole.jl](src/ReinforcementLearningEnvironments/test/environments/examples/cart_pole.jl)
- [src/ReinforcementLearningEnvironments/test/environments/examples/rock_paper_scissors.jl](src/ReinforcementLearningEnvironments/test/environments/examples/rock_paper_scissors.jl)
- [src/ReinforcementLearningEnvironments/test/environments/examples/tic_tac_toe.jl](src/ReinforcementLearningEnvironments/test/environments/examples/tic_tac_toe.jl)
- [src/ReinforcementLearningEnvironments/test/environments/wrappers/wrappers.jl](src/ReinforcementLearningEnvironments/test/environments/wrappers/wrappers.jl)

</details>



This document covers the built-in environment implementations provided by ReinforcementLearningEnvironments.jl. These environments are ready-to-use implementations that demonstrate various types of reinforcement learning problems and serve as testing grounds for algorithms.

For information about integrating third-party environments like Atari or OpenAI Gym, see [Third-party Environment Integration](#4.2). For modifying environment behavior through wrappers, see [Environment Wrappers](#4.3). For implementing your own environments, see [Creating Custom Environments](#4.4).

## Environment Categories

The built-in environments are organized into several categories based on their problem domains and complexity:

```mermaid
graph TB
    subgraph "Built-in Environment Categories"
        CC["Classic Control<br/>🎮 Continuous/Discrete Control"]
        Games["Games<br/>🎯 Strategic Decision Making"]
        Educational["Educational<br/>📚 Learning Examples"]
        Specialized["Specialized<br/>⚙️ Research Problems"]
    end
    
    subgraph "Classic Control Environments"
        CartPole["CartPoleEnv<br/>🏗️ Balance Control"]
        MountainCar["MountainCarEnv<br/>⛰️ Energy Management"]
        Pendulum["PendulumEnv<br/>⚖️ Continuous Control"]
        Acrobot["AcrobotEnv<br/>🤸 Underactuated System"]
    end
    
    subgraph "Game Environments"
        TicTacToe["TicTacToeEnv<br/>❌⭕ Two-Player Game"]
        RPS["RockPaperScissorsEnv<br/>✂️ Simultaneous Game"]
        KuhnPoker["KuhnPokerEnv<br/>🃏 Imperfect Information"]
        TinyHanabi["TinyHanabiEnv<br/>🎆 Cooperative Game"]
        Pig["PigEnv<br/>🎲 Multi-Player Dice"]
    end
    
    subgraph "Educational Environments"
        MAB["MultiArmBanditsEnv<br/>🎰 One-Shot Decisions"]
        RandomWalk["RandomWalk1D<br/>🚶 Sequential Navigation"]
        Tiger["TigerProblemEnv<br/>🐅 POMDP Example"]
        MontyHall["MontyHallEnv<br/>🚪 Full Action Set"]
    end
    
    subgraph "Specialized Environments"
        GraphSP["GraphShortestPathEnv<br/>🗺️ Path Planning"]
    end
    
    CC --> CartPole
    CC --> MountainCar
    CC --> Pendulum
    CC --> Acrobot
    
    Games --> TicTacToe
    Games --> RPS
    Games --> KuhnPoker
    Games --> TinyHanabi
    Games --> Pig
    
    Educational --> MAB
    Educational --> RandomWalk
    Educational --> Tiger
    Educational --> MontyHall
    
    Specialized --> GraphSP
```

Sources: [src/ReinforcementLearningEnvironments/src/environments/examples/CartPoleEnv.jl:1-141](), [src/ReinforcementLearningEnvironments/src/environments/examples/TicTacToeEnv.jl:1-179](), [src/ReinforcementLearningEnvironments/src/environments/examples/MountainCarEnv.jl:1-137](), [src/ReinforcementLearningEnvironments/src/environments/examples/PendulumEnv.jl:1-123](), [src/ReinforcementLearningEnvironments/src/environments/examples/KuhnPokerEnv.jl:1-166]()

## Classic Control Environments

Classic control environments implement well-known continuous and discrete control problems that are standard benchmarks in reinforcement learning.

### CartPoleEnv

The `CartPoleEnv` implements the classic cart-pole balancing problem where an agent must balance a pole on a moving cart.

| Parameter | Default | Description |
|-----------|---------|-------------|
| `T` | `Float64` | Numeric type for state representation |
| `continuous` | `false` | Whether to use continuous or discrete actions |
| `gravity` | `9.8` | Gravitational acceleration |
| `masscart` | `1.0` | Mass of the cart |
| `masspole` | `0.1` | Mass of the pole |
| `max_steps` | `200` | Maximum episode length |

The environment supports both discrete actions (`1` or `2` for left/right force) and continuous actions (force values in `[-1.0, 1.0]`). The state consists of cart position, cart velocity, pole angle, and pole angular velocity.

```mermaid
graph LR
    subgraph "CartPoleEnv Implementation"
        Params["CartPoleEnvParams{T}<br/>📊 Physical Parameters"]
        State["state::Vector{T}<br/>📍 [x, ẋ, θ, θ̇]"]
        ActionDiscrete["action::Int<br/>🎮 Discrete: 1 or 2"]
        ActionContinuous["action::Float<br/>🎮 Continuous: [-1,1]"]
        
        Physics["_step!(env, force)<br/>⚙️ Physics Integration"]
        Termination["done: |x| > threshold<br/>⛔ Episode Termination"]
        
        Params --> State
        State --> Physics
        Physics --> Termination
        ActionDiscrete --> Physics
        ActionContinuous --> Physics
    end
```

Sources: [src/ReinforcementLearningEnvironments/src/environments/examples/CartPoleEnv.jl:3-46](), [src/ReinforcementLearningEnvironments/src/environments/examples/CartPoleEnv.jl:74-81](), [src/ReinforcementLearningEnvironments/src/environments/examples/CartPoleEnv.jl:118-140]()

### MountainCarEnv

The `MountainCarEnv` implements the mountain car problem where an underpowered car must build momentum to reach a goal on a hill.

```julia
# Create discrete mountain car
env = MountainCarEnv()

# Create continuous mountain car
env = ContinuousMountainCarEnv()
```

The environment features both discrete (3 actions: left, none, right) and continuous action variants. The continuous version uses different default parameters optimized for continuous control.

Sources: [src/ReinforcementLearningEnvironments/src/environments/examples/MountainCarEnv.jl:67-81](), [src/ReinforcementLearningEnvironments/src/environments/examples/MountainCarEnv.jl:83]()

### PendulumEnv

The `PendulumEnv` implements the classic inverted pendulum control problem with continuous or discrete torque control.

The environment can be configured for continuous control (torque in `[-2.0, 2.0]`) or discrete control with a specified number of action bins. The reward function penalizes large angles, high velocities, and large control inputs.

Sources: [src/ReinforcementLearningEnvironments/src/environments/examples/PendulumEnv.jl:41-66](), [src/ReinforcementLearningEnvironments/src/environments/examples/PendulumEnv.jl:100-118]()

## Game Environments

Game environments implement various strategic decision-making scenarios, including single-player puzzles, two-player competitive games, and multi-player cooperative scenarios.

### TicTacToeEnv

The `TicTacToeEnv` implements the classic tic-tac-toe game as a sequential, two-player, zero-sum game with perfect information.

```mermaid
graph TB
    subgraph "TicTacToeEnv Architecture"
        Board["board::BitArray{3}<br/>🎯 3×3×3 State Representation"]
        Players["Player(:Cross)<br/>Player(:Nought)<br/>👥 Two Players"]
        
        StateCache["TIC_TAC_TOE_STATE_INFO<br/>💾 Pre-computed Game Tree"]
        
        subgraph "State Representations"
            BitState["Observation{BitArray{3}}<br/>🔢 Raw Board State"]
            IntState["Observation{Int}<br/>🔤 Indexed State"]
            StringState["Observation{String}<br/>📝 Human Readable"]
        end
        
        LegalMoves["legal_action_space_mask<br/>✅ Valid Move Detection"]
        Termination["is_win(env, player)<br/>🏆 Victory Detection"]
        
        Board --> StateCache
        Board --> BitState
        Board --> IntState
        Board --> StringState
        Board --> LegalMoves
        Board --> Termination
    end
```

The environment uses a 3D BitArray where the first layer represents empty squares, the second layer represents X positions, and the third layer represents O positions. It pre-computes all possible game states for efficient state indexing.

Sources: [src/ReinforcementLearningEnvironments/src/environments/examples/TicTacToeEnv.jl:7-22](), [src/ReinforcementLearningEnvironments/src/environments/examples/TicTacToeEnv.jl:35-41](), [src/ReinforcementLearningEnvironments/src/environments/examples/TicTacToeEnv.jl:136-166]()

### RockPaperScissorsEnv

The `RockPaperScissorsEnv` implements the simultaneous two-player game where both players choose actions simultaneously.

The environment demonstrates the `SIMULTANEOUS` dynamic style where both players act at the same time. Actions are represented using emoji symbols: `'💎'` (rock), `'📃'` (paper), `'✂'` (scissors).

Sources: [src/ReinforcementLearningEnvironments/src/environments/examples/RockPaperScissorsEnv.jl:11-14](), [src/ReinforcementLearningEnvironments/src/environments/examples/RockPaperScissorsEnv.jl:24-29]()

### KuhnPokerEnv

The `KuhnPokerEnv` implements Kuhn Poker, a simplified poker variant that demonstrates imperfect information games with chance events.

The game features:
- 3 cards (Jack, Queen, King)
- 2 players with 2 actions each (pass, bet)
- Chance player deals cards
- Information sets hide opponents' cards

Sources: [src/ReinforcementLearningEnvironments/src/environments/examples/KuhnPokerEnv.jl:3-27](), [src/ReinforcementLearningEnvironments/src/environments/examples/KuhnPokerEnv.jl:64-82]()

## Educational Environments

Educational environments are designed to illustrate specific reinforcement learning concepts and serve as simple testing grounds for algorithms.

### MultiArmBanditsEnv

The `MultiArmBanditsEnv` implements the classic multi-armed bandit problem as a one-shot game.

```mermaid
graph LR
    subgraph "MultiArmBanditsEnv Flow"
        Start["Reset: is_terminated = false<br/>🔄 Game Start"]
        Action["act!(env, arm_index)<br/>🎰 Pull Arm"]
        Reward["reward = N(0,1) + true_values[arm]<br/>💰 Stochastic Reward"]
        Terminal["is_terminated = true<br/>⛔ Game Ends"]
        
        Start --> Action
        Action --> Reward
        Reward --> Terminal
    end
    
    subgraph "Bandit Structure"
        TrueValues["true_values::Vector{Float64}<br/>📊 True Arm Values"]
        NoiseReward["reward ~ N(true_value, 1)<br/>🎲 Noisy Observations"]
        
        TrueValues --> NoiseReward
    end
```

This environment demonstrates the exploration-exploitation tradeoff in a simplified setting where each episode consists of a single action.

Sources: [src/ReinforcementLearningEnvironments/src/environments/examples/MultiArmBanditsEnv.jl:3-26](), [src/ReinforcementLearningEnvironments/src/environments/examples/MultiArmBanditsEnv.jl:52-55]()

### TigerProblemEnv

The `TigerProblemEnv` demonstrates how to implement a Partially Observable Markov Decision Process (POMDP) with hidden state.

The environment features:
- Hidden state: tiger position (left or right door)
- Observable state: noisy observations when listening
- Actions: listen, open_left, open_right
- Information style: `IMPERFECT_INFORMATION`

Sources: [src/ReinforcementLearningEnvironments/src/environments/examples/TigerProblemEnv.jl:14-19](), [src/ReinforcementLearningEnvironments/src/environments/examples/TigerProblemEnv.jl:50-63]()

## Interface Implementation Patterns

All built-in environments implement the `AbstractEnv` interface and define appropriate trait methods to describe their characteristics.

```mermaid
graph TB
    subgraph "Environment Interface Implementation"
        AbstractEnv["AbstractEnv<br/>🏛️ Base Interface"]
        
        subgraph "Required Methods"
            ActionSpace["action_space(env)<br/>🎮 Valid Actions"]
            Act["act!(env, action)<br/>⚡ State Transition"]
            State["state(env, style, player)<br/>📊 Observation"]
            Reward["reward(env)<br/>💰 Reward Signal"]
            IsTerminated["is_terminated(env)<br/>⛔ Episode End"]
            Reset["reset!(env)<br/>🔄 Initialize Episode"]
        end
        
        subgraph "Trait Methods"
            NumAgent["NumAgentStyle(env)<br/>👥 Single/Multi Agent"]
            Dynamic["DynamicStyle(env)<br/>⏱️ Sequential/Simultaneous"]
            ActionStyle["ActionStyle(env)<br/>🎯 Minimal/Full Action Set"]
            Information["InformationStyle(env)<br/>👁️ Perfect/Imperfect Info"]
            StateStyle["StateStyle(env)<br/>📋 State Representation"]
            RewardStyle["RewardStyle(env)<br/>💎 Step/Terminal Reward"]
        end
        
        AbstractEnv --> ActionSpace
        AbstractEnv --> Act
        AbstractEnv --> State
        AbstractEnv --> Reward
        AbstractEnv --> IsTerminated
        AbstractEnv --> Reset
        
        AbstractEnv --> NumAgent
        AbstractEnv --> Dynamic
        AbstractEnv --> ActionStyle
        AbstractEnv --> Information
        AbstractEnv --> StateStyle
        AbstractEnv --> RewardStyle
    end
```

Sources: [src/ReinforcementLearningEnvironments/src/environments/examples/MultiArmBanditsEnv.jl:93-101](), [src/ReinforcementLearningEnvironments/src/environments/examples/TicTacToeEnv.jl:170-178](), [src/ReinforcementLearningEnvironments/src/environments/examples/KuhnPokerEnv.jl:158-165]()

### Common Implementation Patterns

Most built-in environments follow consistent patterns:

| Pattern | Description | Example |
|---------|-------------|---------|
| **Parameterized Types** | Use type parameters for numeric precision | `CartPoleEnv{T,ACT}`, `PendulumEnv{C,T}` |
| **Mutable Structs** | State can be modified by actions | All environments are `mutable struct` |
| **RNG Integration** | Support seeding for reproducibility | `Random.seed!(env, seed)` |
| **Parameter Structs** | Separate configuration from state | `CartPoleEnvParams{T}`, `MountainCarEnvParams{T}` |
| **Action Validation** | Assert valid actions in `act!` | `@assert a in action_space(env)` |

### Testing Integration

All built-in environments are designed to work with the testing framework:

```julia
RLBase.test_interfaces!(env)  # Verify interface compliance
RLBase.test_runnable!(env)    # Test with random policy
```

Sources: [src/ReinforcementLearningEnvironments/test/environments/examples/cart_pole.jl:3-5](), [src/ReinforcementLearningEnvironments/test/environments/examples/tic_tac_toe.jl:27-28](), [src/ReinforcementLearningEnvironments/test/environments/examples/rock_paper_scissors.jl:6-7]()

## Usage Examples

Built-in environments can be used directly with the experiment framework:

```julia
using ReinforcementLearning

# Create environment
env = CartPoleEnv(; continuous=false)

# Create policy  
policy = RandomPolicy(; rng=MersenneTwister(42))

# Run experiment
run(policy, env, StopAfterNEpisodes(100), TotalRewardPerEpisode())
```

For multi-agent environments like `TicTacToeEnv`, use the multi-agent interfaces:

```julia
env = TicTacToeEnv()
multiagent_policy = MultiAgentPolicy(PlayerTuple(
    Player(:Cross) => RandomPolicy(),
    Player(:Nought) => RandomPolicy()
))
```

Sources: [src/ReinforcementLearningEnvironments/test/environments/examples/tic_tac_toe.jl:17-20](), [src/ReinforcementLearningEnvironments/test/environments/wrappers/wrappers.jl:184-192]()

---

# Page: Third-party Environment Integration

# Third-party Environment Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ReinforcementLearningEnvironments/README.md](src/ReinforcementLearningEnvironments/README.md)
- [src/ReinforcementLearningEnvironments/src/ReinforcementLearningEnvironments.jl](src/ReinforcementLearningEnvironments/src/ReinforcementLearningEnvironments.jl)
- [src/ReinforcementLearningEnvironments/src/environments/non_interactive/non_interactive.jl](src/ReinforcementLearningEnvironments/src/environments/non_interactive/non_interactive.jl)
- [src/ReinforcementLearningEnvironments/src/environments/non_interactive/pendulum.jl](src/ReinforcementLearningEnvironments/src/environments/non_interactive/pendulum.jl)
- [src/ReinforcementLearningEnvironments/test/runtests.jl](src/ReinforcementLearningEnvironments/test/runtests.jl)

</details>



This document covers how ReinforcementLearning.jl integrates with external environment packages through its dynamic loading system. The framework provides seamless access to popular environment libraries like OpenAI Gym, Atari games, PettingZoo multi-agent environments, and game theory environments while maintaining minimal core dependencies.

For information about built-in environments, see [Built-in Environments](#4.1). For creating custom environments, see [Creating Custom Environments](#4.4).

## Dynamic Loading Architecture

ReinforcementLearning.jl uses Julia's `@require` macro to implement conditional loading of third-party environment integrations. This architecture ensures that users only pay the cost of dependencies they actually use, while still providing access to a rich ecosystem of environments.

### Integration System Overview

```mermaid
graph TB
    RLEnvs["ReinforcementLearningEnvironments.jl"]
    InitFunc["__init__() Function"]
    RequireMacro["@require Macro System"]
    
    subgraph "Conditional Integrations"
        ALE["ArcadeLearningEnvironment"]
        PyCall["PyCall"]
        OpenSpiel["OpenSpiel"] 
        SnakeGames["SnakeGames"]
        OrdinaryDiffEq["OrdinaryDiffEq"]
        Plots["Plots"]
    end
    
    subgraph "Integration Files"
        AtariFile["environments/3rd_party/atari.jl"]
        GymFile["environments/3rd_party/gym.jl"] 
        PettingZooFile["environments/3rd_party/pettingzoo.jl"]
        OpenSpielFile["environments/3rd_party/open_spiel.jl"]
        SnakeFile["environments/3rd_party/snake.jl"]
        AcrobotFile["environments/3rd_party/AcrobotEnv.jl"]
        PlotsFile["plots.jl"]
    end
    
    RLEnvs --> InitFunc
    InitFunc --> RequireMacro
    
    RequireMacro --> ALE
    RequireMacro --> PyCall
    RequireMacro --> OpenSpiel
    RequireMacro --> SnakeGames
    RequireMacro --> OrdinaryDiffEq
    RequireMacro --> Plots
    
    ALE --> AtariFile
    PyCall --> GymFile
    PyCall --> PettingZooFile
    OpenSpiel --> OpenSpielFile
    SnakeGames --> SnakeFile
    OrdinaryDiffEq --> AcrobotFile
    Plots --> PlotsFile
```

The dynamic loading system is implemented in the `__init__()` function, which executes when the package is loaded. Each `@require` statement monitors for the availability of a specific package and includes the corresponding integration file only when that package is present.

**Sources:** [src/ReinforcementLearningEnvironments/src/ReinforcementLearningEnvironments.jl:15-35]()

### Conditional Loading Implementation

| Package | UUID | Integration File | Purpose |
|---------|------|------------------|---------|
| `ArcadeLearningEnvironment` | `b7f77d8d-088d-5e02-8ac0-89aab2acc977` | `atari.jl` | Atari 2600 games |
| `PyCall` | `438e738f-606a-5dbb-bf0a-cddfbfd45ab0` | `gym.jl`, `pettingzoo.jl` | Python environment bridge |
| `OpenSpiel` | `ceb70bd2-fe3f-44f0-b81f-41608acaf2f2` | `open_spiel.jl` | Game theory environments |
| `SnakeGames` | `34dccd9f-48d6-4445-aa0f-8c2e373b5429` | `snake.jl` | Snake game variants |
| `OrdinaryDiffEq` | `1dea7af3-3e70-54e6-95c3-0bf5283fa5ed` | `AcrobotEnv.jl` | Differential equation environments |
| `Plots` | `91a5bcdd-55d7-5caf-9e0b-520d859cae80` | `plots.jl` | Visualization support |

**Sources:** [src/ReinforcementLearningEnvironments/src/ReinforcementLearningEnvironments.jl:16-34]()

## Supported Third-party Packages

### Atari Environments via ArcadeLearningEnvironment

The framework integrates with the Arcade Learning Environment (ALE) to provide access to classic Atari 2600 games. This integration enables training on environments like Breakout, Pong, and Space Invaders.

```mermaid
graph LR
    ALE["ArcadeLearningEnvironment.jl"]
    AtariIntegration["atari.jl Integration"]
    AtariEnvs["Atari Game Environments"]
    
    subgraph "Atari Games"
        Breakout["Breakout"]
        Pong["Pong"] 
        SpaceInvaders["Space Invaders"]
        Pacman["Pac-Man"]
        Others["60+ Other Games"]
    end
    
    ALE --> AtariIntegration
    AtariIntegration --> AtariEnvs
    AtariEnvs --> Breakout
    AtariEnvs --> Pong
    AtariEnvs --> SpaceInvaders
    AtariEnvs --> Pacman
    AtariEnvs --> Others
```

**Sources:** [src/ReinforcementLearningEnvironments/src/ReinforcementLearningEnvironments.jl:16-18]()

### Game Theory Environments via OpenSpiel

OpenSpiel integration provides access to a comprehensive library of games for multi-agent reinforcement learning and game theory research. This includes perfect and imperfect information games, simultaneous and turn-based games.

**Sources:** [src/ReinforcementLearningEnvironments/src/ReinforcementLearningEnvironments.jl:25-27]()

### Custom Game Environments

Additional game environments are supported through specialized packages:

- **SnakeGames**: Various snake game implementations for testing algorithms on grid-world environments
- **Specialized Environments**: Custom environments like AcrobotEnv using differential equation solvers

**Sources:** [src/ReinforcementLearningEnvironments/src/ReinforcementLearningEnvironments.jl:28-33]()

## Python Environment Integration via PyCall

The most extensive third-party integration comes through PyCall, which bridges Julia with Python's rich ecosystem of reinforcement learning environments.

### PyCall Bridge Architecture

```mermaid
graph TB
    subgraph "Julia Environment"
        RLEnvs["ReinforcementLearningEnvironments"]
        PyCallPkg["PyCall Package"]
        GymIntegration["gym.jl"]
        PettingZooIntegration["pettingzoo.jl"]
    end
    
    subgraph "Python Environment"
        PythonInterpreter["Python Interpreter"]
        Conda["Conda Environment"]
        
        subgraph "Python Packages"
            Gym["gym"]
            PettingZoo["pettingzoo"]
            NumPy["numpy"]
        end
    end
    
    subgraph "Environment Types"
        ClassicControl["Classic Control"]
        Atari["Atari Games"]
        MuJoCo["MuJoCo Physics"]
        MultiAgent["Multi-Agent Games"]
    end
    
    RLEnvs --> PyCallPkg
    PyCallPkg --> PythonInterpreter
    PythonInterpreter --> Conda
    Conda --> Gym
    Conda --> PettingZoo
    Conda --> NumPy
    
    PyCallPkg --> GymIntegration
    PyCallPkg --> PettingZooIntegration
    
    Gym --> ClassicControl
    Gym --> Atari
    Gym --> MuJoCo
    PettingZoo --> MultiAgent
```

**Sources:** [src/ReinforcementLearningEnvironments/src/ReinforcementLearningEnvironments.jl:19-24]()

### OpenAI Gym Integration

The `gym.jl` integration file provides seamless access to OpenAI Gym environments, including:

- **Classic Control**: CartPole, MountainCar, Acrobot, Pendulum
- **Atari**: All Atari games available through Gym's Atari wrapper
- **MuJoCo**: Continuous control tasks for robotics simulation
- **Custom Environments**: Any environment following the Gym interface

### PettingZoo Multi-Agent Integration

The `pettingzoo.jl` integration enables multi-agent reinforcement learning through PettingZoo environments:

- **Parallel Environments**: All agents act simultaneously
- **AEC Environments**: Agent-Environment-Cycle for turn-based games
- **Mixed Environments**: Combinations of cooperative and competitive agents

**Sources:** [src/ReinforcementLearningEnvironments/src/ReinforcementLearningEnvironments.jl:22-24]()

## Integration Implementation Details

### Testing Infrastructure

The testing infrastructure demonstrates the integration capabilities and ensures compatibility:

```mermaid
graph TB
    TestRunner["runtests.jl"]
    
    subgraph "Test Dependencies"
        ALE["ArcadeLearningEnvironment"]
        PyCall["PyCall"]
        OpenSpiel["OpenSpiel"]
        Conda["Conda"]
    end
    
    subgraph "Python Setup"
        CondaEnv["CONDA_JL_USE_MINIFORGE=1"]
        PythonInstall["Python Installation"]
        NumpyInstall["NumPy Installation"]
        GymInstall["Gym Installation via pip"]
    end
    
    subgraph "Test Execution"
        EnvTests["environments/environments.jl"]
    end
    
    TestRunner --> ALE
    TestRunner --> PyCall
    TestRunner --> OpenSpiel
    TestRunner --> Conda
    
    Conda --> CondaEnv
    Conda --> PythonInstall
    Conda --> NumpyInstall
    Conda --> GymInstall
    
    TestRunner --> EnvTests
```

The test setup automatically configures the Python environment using Conda, installs required packages, and enables pip interoperability for installing Gym.

**Sources:** [src/ReinforcementLearningEnvironments/test/runtests.jl:17-23]()

### Package Dependencies

The core module maintains minimal dependencies while providing hooks for extensive third-party integration:

- **Core Dependencies**: `ReinforcementLearningBase`, `ReinforcementLearningCore`, `Requires`, `Random`
- **Optional Dependencies**: Dynamically loaded through `@require` macros
- **Test Dependencies**: Additional packages for comprehensive testing

**Sources:** [src/ReinforcementLearningEnvironments/src/ReinforcementLearningEnvironments.jl:3-6]()

This architecture ensures that ReinforcementLearning.jl can integrate with virtually any environment ecosystem while maintaining a lightweight core that doesn't burden users with unnecessary dependencies.

---

# Page: Environment Wrappers

# Environment Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ReinforcementLearningEnvironments/src/environments/3rd_party/snake.jl](src/ReinforcementLearningEnvironments/src/environments/3rd_party/snake.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/PigEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/PigEnv.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/RandomWalk1D.jl](src/ReinforcementLearningEnvironments/src/environments/examples/RandomWalk1D.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/RockPaperScissorsEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/RockPaperScissorsEnv.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/TicTacToeEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/TicTacToeEnv.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/TinyHanabiEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/TinyHanabiEnv.jl)
- [src/ReinforcementLearningEnvironments/src/environments/wrappers/DefaultStateStyle.jl](src/ReinforcementLearningEnvironments/src/environments/wrappers/DefaultStateStyle.jl)
- [src/ReinforcementLearningEnvironments/test/environments/examples/rock_paper_scissors.jl](src/ReinforcementLearningEnvironments/test/environments/examples/rock_paper_scissors.jl)
- [src/ReinforcementLearningEnvironments/test/environments/examples/tic_tac_toe.jl](src/ReinforcementLearningEnvironments/test/environments/examples/tic_tac_toe.jl)
- [src/ReinforcementLearningEnvironments/test/environments/wrappers/wrappers.jl](src/ReinforcementLearningEnvironments/test/environments/wrappers/wrappers.jl)

</details>



Environment wrappers provide a modular way to modify environment behavior without changing the underlying environment implementation. They allow transformation of states, actions, rewards, and other environment properties through composition rather than inheritance.

For information about implementing custom environments from scratch, see [Creating Custom Environments](#4.4). For details about the base environment interface, see [Environment Interface](#2.1).

## Wrapper Architecture

Environment wrappers implement a decorator pattern where each wrapper extends `AbstractEnvWrapper` and wraps an existing environment while selectively overriding specific interface methods.

```mermaid
graph TB
    subgraph "Wrapper Chain"
        OriginalEnv["Original Environment<br/>CartPoleEnv, TicTacToeEnv, etc."]
        Wrapper1["StateTransformedEnv<br/>Transform state representation"]
        Wrapper2["ActionTransformedEnv<br/>Transform action space"]
        Wrapper3["RewardTransformedEnv<br/>Transform reward values"]
    end
    
    subgraph "Interface Methods"
        State["state()"]
        Action["act!()"]
        Reward["reward()"]
        Reset["reset!()"]
        Space["state_space(), action_space()"]
    end
    
    Client["Policy/Agent"] --> Wrapper3
    Wrapper3 --> Wrapper2
    Wrapper2 --> Wrapper1
    Wrapper1 --> OriginalEnv
    
    Wrapper3 --> Reward
    Wrapper2 --> Action
    Wrapper1 --> State
    OriginalEnv --> Reset
    OriginalEnv --> Space
    
    style OriginalEnv fill:#e3f2fd
    style Wrapper1 fill:#f3e5f5
    style Wrapper2 fill:#e8f5e8
    style Wrapper3 fill:#fff3e0
```

Sources: [src/ReinforcementLearningEnvironments/test/environments/wrappers/wrappers.jl:194-208](), [src/ReinforcementLearningEnvironments/src/environments/wrappers/DefaultStateStyle.jl:3-5]()

## Core Wrapper Types

### State Transformation Wrappers

#### DefaultStateStyleEnv

Changes the default state style returned by `DefaultStateStyle()` without modifying the underlying environment behavior.

```julia
# Override default state style to return Int observations
env_wrapped = DefaultStateStyleEnv{Observation{Int}()}(env)
```

**Key Methods:**
- `RLBase.DefaultStateStyle(::DefaultStateStyleEnv{S})` - Returns the specified state style
- `RLBase.state(env, ::Observation, ::DefaultPlayer)` - Delegates to wrapped environment with new style

Sources: [src/ReinforcementLearningEnvironments/src/environments/wrappers/DefaultStateStyle.jl:8-24]()

#### StateTransformedEnv

Transforms state values and state space through mapping functions.

```julia
# Transform boolean states to integers
env_wrapped = StateTransformedEnv(
    env;
    state_mapping = s -> s ? 1 : 2,
    state_space_mapping = _ -> Base.OneTo(2)
)
```

Sources: [src/ReinforcementLearningEnvironments/test/environments/wrappers/wrappers.jl:195-198]()

#### StateCachedEnv

Caches state computation to avoid repeated calculations when `state()` is called multiple times.

```julia
env_wrapped = StateCachedEnv(env)
# Multiple calls to state() return the same object
s1 = state(env_wrapped)
s2 = state(env_wrapped)
@assert s1 === s2  # Same object reference
```

Sources: [src/ReinforcementLearningEnvironments/test/environments/wrappers/wrappers.jl:84-98]()

### Action Transformation Wrappers

#### ActionTransformedEnv

Transforms action space and maps actions between different representations.

```julia
# Map from integer actions to environment's action space
env_wrapped = ActionTransformedEnv(
    env;
    action_space_mapping = x -> Base.OneTo(3),
    action_mapping = i -> action_space(env)[i]
)
```

**Parameters:**
- `action_space_mapping` - Function that transforms the action space
- `action_mapping` - Function that maps wrapper actions to environment actions

Sources: [src/ReinforcementLearningEnvironments/test/environments/wrappers/wrappers.jl:5-12](), [src/ReinforcementLearningEnvironments/test/environments/wrappers/wrappers.jl:200-201]()

### Reward Transformation Wrappers

#### RewardTransformedEnv

Applies a transformation function to reward values.

```julia
# Transform rewards to their sign (-1, 0, 1)
env_wrapped = RewardTransformedEnv(env; reward_mapping = x -> sign(x))
```

Sources: [src/ReinforcementLearningEnvironments/test/environments/wrappers/wrappers.jl:59-67]()

#### RewardOverriddenEnv

Completely overrides the reward calculation with a custom function.

```julia
# Custom reward function based on environment state
env_wrapped = RewardOverriddenEnv(env, e -> sign(reward(e)))
```

Sources: [src/ReinforcementLearningEnvironments/test/environments/wrappers/wrappers.jl:73-81]()

### Utility Wrappers

#### MaxTimeoutEnv

Adds automatic termination after a maximum number of steps.

```julia
# Terminate after 100 steps regardless of environment state
env_wrapped = MaxTimeoutEnv(env, 100)
```

**Behavior:**
- Tracks `current_t` step counter
- Forces termination when step limit reached
- Resets counter on `reset!()`

Sources: [src/ReinforcementLearningEnvironments/test/environments/wrappers/wrappers.jl:36-54]()

#### StochasticEnv

Adds controlled randomness through an explicit RNG parameter.

```julia
# Add deterministic randomness with seeded RNG
rng = StableRNG(123)
env_wrapped = StochasticEnv(env; rng=rng)
```

Sources: [src/ReinforcementLearningEnvironments/test/environments/wrappers/wrappers.jl:112-118]()

## Wrapper Composition

Wrappers can be chained to combine multiple transformations. The order of wrapping determines the sequence of transformations applied.

```mermaid
graph LR
    subgraph "Composition Example"
        Policy["Policy"] --> AW["ActionTransformedEnv"]
        AW --> SW["StateTransformedEnv"] 
        SW --> BaseEnv["LotteryEnv"]
    end
    
    subgraph "Data Flow"
        PolicyAction["Policy Action<br/>(Integer)"] --> ActionMap["action_mapping<br/>i -> action_space(env)[i]"]
        ActionMap --> EnvAction["Environment Action<br/>(LotteryAction)"]
        
        EnvState["Environment State<br/>(Boolean)"] --> StateMap["state_mapping<br/>s -> s ? 1 : 2"]
        StateMap --> PolicyState["Policy State<br/>(Integer)"]
    end
    
    PolicyAction --> AW
    EnvAction --> SW
    SW --> EnvState
    StateMap --> Policy
```

**Implementation Pattern:**
```julia
wrapped_env = ActionTransformedEnv(
    StateTransformedEnv(
        base_env;
        state_mapping = s -> s ? 1 : 2,
        state_space_mapping = _ -> Base.OneTo(2)
    );
    action_mapping = i -> action_space(base_env)[i],
    action_space_mapping = _ -> Base.OneTo(3)
)
```

Sources: [src/ReinforcementLearningEnvironments/test/environments/wrappers/wrappers.jl:194-202]()

## Creating Custom Wrappers

Custom wrappers should extend `AbstractEnvWrapper` and selectively override interface methods while delegating others to the wrapped environment.

```mermaid
graph TB
    subgraph "Custom Wrapper Pattern"
        CustomWrapper["CustomWrapper <: AbstractEnvWrapper"]
        WrappedEnv["env::AbstractEnv"]
        
        subgraph "Override Methods"
            OverrideMethod1["Custom behavior method"]
            OverrideMethod2["Modified interface method"]
        end
        
        subgraph "Delegate Methods"
            DelegateMethod1["Unchanged method -> env.method"]
            DelegateMethod2["Pass-through method -> env.method"]
        end
    end
    
    CustomWrapper --> WrappedEnv
    CustomWrapper --> OverrideMethod1
    CustomWrapper --> OverrideMethod2
    CustomWrapper --> DelegateMethod1
    CustomWrapper --> DelegateMethod2
```

**Example Structure:**
```julia
struct CustomWrapper{E} <: AbstractEnvWrapper
    env::E
    # Custom fields for wrapper state
end

# Override specific methods
RLBase.reward(wrapper::CustomWrapper) = custom_reward_logic(wrapper.env)

# Delegate unchanged methods
RLBase.state(wrapper::CustomWrapper, args...) = state(wrapper.env, args...)
RLBase.act!(wrapper::CustomWrapper, action) = act!(wrapper.env, action)
```

**Testing Integration:**
All wrappers should pass the standard environment interface tests:
- `RLBase.test_interfaces!(wrapped_env)`
- `RLBase.test_runnable!(wrapped_env)`

Sources: [src/ReinforcementLearningEnvironments/test/environments/wrappers/wrappers.jl:11-12](), [src/ReinforcementLearningEnvironments/src/environments/wrappers/DefaultStateStyle.jl:16-24]()

---

# Page: Creating Custom Environments

# Creating Custom Environments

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
- [src/ReinforcementLearningBase/src/base.jl](src/ReinforcementLearningBase/src/base.jl)
- [src/ReinforcementLearningBase/src/interface.jl](src/ReinforcementLearningBase/src/interface.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/StockTradingEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/StockTradingEnv.jl)

</details>



This document provides a comprehensive guide for implementing custom reinforcement learning environments that integrate seamlessly with the ReinforcementLearning.jl framework. It covers the minimal interface requirements, trait system, implementation patterns, and testing procedures.

For information about using built-in environments, see [Built-in Environments](#4.1). For details on environment wrappers and transformations, see [Environment Wrappers](#4.3). For third-party environment integration, see [Third-party Environment Integration](#4.2).

## Core Environment Interface

All custom environments must inherit from `AbstractEnv` and implement the core interface methods. The framework uses a trait-based system to categorize different types of environments and enable specialized algorithm implementations.

### AbstractEnv Interface Requirements

```mermaid
graph TB
    subgraph "Core Interface"
        AbstractEnv["AbstractEnv<br/>🏛️ Base Type"]
        
        subgraph "Required Methods"
            ActionSpace["action_space(env)<br/>📋 Available Actions"]
            State["state(env)<br/>📊 Current State"]
            StateSpace["state_space(env)<br/>🌐 State Domain"]
            Reward["reward(env)<br/>💰 Current Reward"]
            IsTerminated["is_terminated(env)<br/>⏹️ Episode End Check"]
            Reset["reset!(env)<br/>🔄 Initialize State"]
            Act["act!(env, action)<br/>⚡ Apply Action"]
        end
        
        subgraph "Optional Methods"
            Seed["seed!(env, seed)<br/>🌱 Set Random Seed"]
            Copy["copy(env)<br/>📄 Clone Environment"]
            Players["players(env)<br/>👥 Multi-Agent Support"]
            CurrentPlayer["current_player(env)<br/>🎯 Active Player"]
        end
    end
    
    subgraph "Trait System"
        NumAgentStyle["NumAgentStyle<br/>👤 Agent Count"]
        ActionStyle["ActionStyle<br/>🎮 Action Type"]
        StateStyle["StateStyle<br/>📈 State Type"]
        RewardStyle["RewardStyle<br/>💎 Reward Timing"]
        ChanceStyle["ChanceStyle<br/>🎲 Randomness"]
        UtilityStyle["UtilityStyle<br/>⚖️ Multi-Agent Utility"]
        InformationStyle["InformationStyle<br/>👁️ Information Access"]
        DynamicStyle["DynamicStyle<br/>⏰ Turn Structure"]
    end
    
    AbstractEnv --> ActionSpace
    AbstractEnv --> State
    AbstractEnv --> StateSpace
    AbstractEnv --> Reward
    AbstractEnv --> IsTerminated
    AbstractEnv --> Reset
    AbstractEnv --> Act
    AbstractEnv --> Seed
    AbstractEnv --> Copy
    AbstractEnv --> Players
    AbstractEnv --> CurrentPlayer
    
    AbstractEnv --> NumAgentStyle
    AbstractEnv --> ActionStyle
    AbstractEnv --> StateStyle
    AbstractEnv --> RewardStyle
    AbstractEnv --> ChanceStyle
    AbstractEnv --> UtilityStyle
    AbstractEnv --> InformationStyle
    AbstractEnv --> DynamicStyle
```

Sources: [src/ReinforcementLearningBase/src/interface.jl:67-631]()

### Minimal Required Methods

Every custom environment must implement these seven core methods:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `action_space(env)` | Define available actions | Action space (e.g., `Tuple`, `Vector`, custom type) |
| `state(env)` | Get current environment state | Any type (commonly `AbstractArray`) |
| `state_space(env)` | Define possible states | State space description |
| `reward(env)` | Get current reward | Numeric value |
| `is_terminated(env)` | Check if episode ended | `Bool` |
| `reset!(env)` | Initialize environment | `Nothing` (mutates `env`) |
| `act!(env, action)` | Apply action to environment | `Nothing` (mutates `env`) |

Sources: [docs/src/How_to_write_a_customized_environment.md:14-28]()

## Environment Trait System

The framework uses traits to categorize environments and enable algorithm-specific optimizations. Understanding these traits is essential for proper environment classification.

### Environment Trait Categories

```mermaid
graph TB
    subgraph "Agent Configuration"
        SingleAgent["SingleAgent<br/>👤 One Player"]
        MultiAgent["MultiAgent{N}<br/>👥 N Players"]
        TwoAgent["TWO_AGENT<br/>👫 Two Players"]
    end
    
    subgraph "Action Constraints"
        MinimalActionSet["MINIMAL_ACTION_SET<br/>✅ All Actions Valid"]
        FullActionSet["FULL_ACTION_SET<br/>⚠️ Some Actions Invalid"]
    end
    
    subgraph "Randomness Type"
        Deterministic["DETERMINISTIC<br/>🔒 No Randomness"]
        Stochastic["STOCHASTIC<br/>🎲 Random Elements"]
        ExplicitStochastic["EXPLICIT_STOCHASTIC<br/>📊 Known Probabilities"]
        SampledStochastic["SAMPLED_STOCHASTIC<br/>🎯 Unknown Probabilities"]
    end
    
    subgraph "Reward Timing"
        StepReward["STEP_REWARD<br/>⚡ Each Step"]
        TerminalReward["TERMINAL_REWARD<br/>🏁 Episode End"]
    end
    
    subgraph "State Information"
        Observation["Observation{T}<br/>👁️ Agent View"]
        InternalState["InternalState{T}<br/>🔍 Full State"]
        InformationSet["InformationSet{T}<br/>🧩 Game Theory"]
        GoalState["GoalState{T}<br/>🎯 Target State"]
    end
    
    subgraph "Multi-Agent Dynamics"
        Sequential["SEQUENTIAL<br/>⏭️ Turn-Based"]
        Simultaneous["SIMULTANEOUS<br/>⚡ All At Once"]
        PerfectInformation["PERFECT_INFORMATION<br/>📖 Full Visibility"]
        ImperfectInformation["IMPERFECT_INFORMATION<br/>🔒 Hidden Info"]
        ZeroSum["ZERO_SUM<br/>⚖️ Competitive"]
        GeneralSum["GENERAL_SUM<br/>🤝 General Case"]
    end
```

Sources: [src/ReinforcementLearningBase/src/interface.jl:76-311]()

## Step-by-Step Implementation Guide

### 1. Define Environment Structure

Create a mutable struct that inherits from `AbstractEnv`:

```julia
Base.@kwdef mutable struct YourCustomEnv <: AbstractEnv
    # State variables
    current_state::Vector{Float64} = zeros(4)
    step_count::Int = 0
    max_steps::Int = 1000
    
    # Environment parameters
    reward_value::Float64 = 1.0
    
    # Optional: random number generator
    rng::AbstractRNG = Random.default_rng()
end
```

### 2. Implement Core Interface Methods

Follow the pattern established in existing environments:

```julia
# Required methods
RLBase.action_space(env::YourCustomEnv) = 1:4  # or custom action space
RLBase.state(env::YourCustomEnv, ::Observation, ::DefaultPlayer) = env.current_state
RLBase.state_space(env::YourCustomEnv) = ArrayProductDomain(fill(-Inf..Inf, 4))
RLBase.reward(env::YourCustomEnv) = env.reward_value
RLBase.is_terminated(env::YourCustomEnv) = env.step_count >= env.max_steps
RLBase.reset!(env::YourCustomEnv) = (env.current_state .= 0; env.step_count = 0)

function RLBase.act!(env::YourCustomEnv, action)
    # Implement environment dynamics
    env.step_count += 1
    # Update env.current_state based on action
    # Calculate and store reward
end
```

Sources: [src/ReinforcementLearningEnvironments/src/environments/examples/StockTradingEnv.jl:95-146]()

### 3. Define Environment Traits

Specify trait methods to categorize your environment:

```julia
# Single agent environment (default)
RLBase.NumAgentStyle(::YourCustomEnv) = SINGLE_AGENT

# All actions always valid (default)
RLBase.ActionStyle(::YourCustomEnv) = MINIMAL_ACTION_SET

# Stochastic environment (default)
RLBase.ChanceStyle(::YourCustomEnv) = STOCHASTIC

# Reward at each step (default)
RLBase.RewardStyle(::YourCustomEnv) = STEP_REWARD

# Custom state style if needed
RLBase.StateStyle(::YourCustomEnv) = Observation{Vector{Float64}}()
```

Sources: [src/ReinforcementLearningBase/src/interface.jl:114-343]()

### 4. Handle Multi-Agent Environments (Optional)

For multi-agent environments, implement additional methods:

```julia
RLBase.NumAgentStyle(::YourMultiAgentEnv) = MultiAgent(2)
RLBase.players(env::YourMultiAgentEnv) = (:player1, :player2)
RLBase.current_player(env::YourMultiAgentEnv) = env.current_player
RLBase.state(env::YourMultiAgentEnv, player) = env.player_states[player]
RLBase.reward(env::YourMultiAgentEnv, player) = env.player_rewards[player]
```

Sources: [src/ReinforcementLearningBase/src/interface.jl:477-566]()

## Testing Your Environment

The framework provides comprehensive testing utilities to verify environment implementations.

### Environment Testing Workflow

```mermaid
graph LR
    subgraph "Testing Pipeline"
        Create["Create Environment<br/>📝 YourCustomEnv()"]
        BasicTest["Basic Interface Test<br/>🔍 test_interfaces!(env)"]
        RunTest["Runability Test<br/>🏃 test_runnable!(env)"]
        PolicyTest["Policy Integration<br/>🤖 RandomPolicy Test"]
        ExperimentTest["Full Experiment<br/>🧪 run() Function"]
    end
    
    subgraph "Test Components"
        CopyTest["Copy/Clone Test<br/>📄 Environment Cloning"]
        StateTest["State Consistency<br/>📊 State Space Validation"]
        ActionTest["Action Validity<br/>🎮 Action Space Validation"]
        RewardTest["Reward Calculation<br/>💰 Reward Consistency"]
        TerminationTest["Termination Logic<br/>⏹️ Episode Ending"]
    end
    
    Create --> BasicTest
    BasicTest --> RunTest
    RunTest --> PolicyTest
    PolicyTest --> ExperimentTest
    
    BasicTest --> CopyTest
    BasicTest --> StateTest
    BasicTest --> ActionTest
    BasicTest --> RewardTest
    BasicTest --> TerminationTest
```

Sources: [src/ReinforcementLearningBase/src/base.jl:73-227]()

### Running Tests

Use the built-in testing functions to validate your environment:

```julia
# Basic interface validation
env = YourCustomEnv()
RLBase.test_interfaces!(env)

# Test with random episodes
RLBase.test_runnable!(env, 1000)  # Run 1000 random actions

# Test with RandomPolicy
run(RandomPolicy(action_space(env)), env, StopAfterNEpisodes(10))

# Test with learning agents
policy = QBasedPolicy(
    learner = TDLearner(TabularQApproximator(n_state=10, n_action=4), :SARS),
    explorer = EpsilonGreedyExplorer(0.1)
)
run(policy, env, StopAfterNEpisodes(100), TotalRewardPerEpisode())
```

Sources: [src/ReinforcementLearningBase/src/base.jl:77-118](), [docs/src/How_to_write_a_customized_environment.md:102-142]()

## Environment Wrappers and Adaptation

When your environment's state or action representations don't match algorithm requirements, use wrappers for transformation.

### Common Wrapper Patterns

| Wrapper Type | Purpose | Usage |
|--------------|---------|-------|
| `StateTransformedEnv` | Transform state representation | Convert boolean states to integers |
| `ActionTransformedEnv` | Transform action representation | Map continuous to discrete actions |
| `RewardTransformedEnv` | Modify reward function | Scale or clip rewards |
| `DefaultStateStyleEnv` | Override state style | Change default state type |

Example wrapper usage:

```julia
# Transform boolean states to integers for tabular methods
wrapped_env = StateTransformedEnv(
    env;
    state_mapping = s -> s ? 1 : 2,
    state_space_mapping = _ -> Base.OneTo(2)
)

# Transform action indices to actual actions
wrapped_env = ActionTransformedEnv(
    wrapped_env;
    action_mapping = i -> action_space(env)[i],
    action_space_mapping = _ -> Base.OneTo(length(action_space(env)))
)
```

Sources: [docs/src/How_to_write_a_customized_environment.md:184-201]()

## Advanced Environment Features

### Custom Action Spaces

For complex action spaces, implement `Base.in` and `Random.rand`:

```julia
struct CustomActionSpace
    dimension::Int
end

function Base.in(action, space::CustomActionSpace)
    # Define validity check
    length(action) == space.dimension && all(x -> 0 ≤ x ≤ 1, action)
end

function Random.rand(rng::AbstractRNG, space::CustomActionSpace)
    # Define sampling method
    rand(rng, space.dimension)
end
```

Sources: [docs/src/How_to_write_a_customized_environment.md:315-332]()

### Chance Players and Explicit Stochasticity

For games with chance elements, implement probability distributions:

```julia
RLBase.ChanceStyle(::YourEnv) = EXPLICIT_STOCHASTIC
RLBase.chance_player(env::YourEnv) = CHANCE_PLAYER
RLBase.prob(env::YourEnv, ::ChancePlayer) = env.chance_probabilities
```

Sources: [src/ReinforcementLearningBase/src/interface.jl:195-222]()

### Environment Validation

The testing framework validates multiple aspects automatically:

- **State Space Consistency**: Verifies `state(env) ∈ state_space(env)`
- **Action Space Validity**: Ensures actions are in the defined action space
- **Reward Calculation**: Validates reward computation across episodes  
- **Termination Logic**: Checks proper episode ending conditions
- **Multi-Agent Support**: Tests player-specific state and reward access
- **Trait Consistency**: Validates trait implementations match behavior

Sources: [src/ReinforcementLearningBase/src/base.jl:120-197]()

---

# Page: Policies and Learning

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

# Page: Agent Architecture

# Agent Architecture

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
- [src/ReinforcementLearningCore/src/policies/policies.jl](src/ReinforcementLearningCore/src/policies/policies.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/StockTradingEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/StockTradingEnv.jl)

</details>



This document explains how the `Agent` wrapper works with policies and trajectories to enable learning in ReinforcementLearning.jl. The `Agent` serves as the bridge between stateless policy execution and stateful learning, managing experience collection and policy updates during environment interactions.

For information about specific policy implementations, see [Q-based Policies](#5.2). For details about learner and approximator components, see [Learners and Approximators](#5.3).

## Purpose and Core Concept

The `Agent` wrapper transforms policies from **actor mode** (stateless action generation) to **learner mode** (stateful learning with experience collection). This distinction is fundamental to the framework's architecture:

- **Actor Mode**: Policies generate actions based only on current state, with no learning or state persistence
- **Learner Mode**: Policies learn from experience, update parameters, and maintain internal state across interactions

## Agent Components

The `Agent` combines two primary components to enable learning:

```mermaid
graph TB
    subgraph "Agent Wrapper"
        A["Agent"]
        P["Policy Component"]
        T["Trajectory Component"]
    end
    
    subgraph "Policy Types"
        RP["RandomPolicy"]
        QP["QBasedPolicy"]
        CP["Custom Policies"]
    end
    
    subgraph "Trajectory Management"
        TR["Trajectory"]
        ET["ElasticArraySARTSTraces"]
        DS["DummySampler"]
        RC["InsertSampleRatioController"]
    end
    
    A --> P
    A --> T
    P --> RP
    P --> QP
    P --> CP
    T --> TR
    TR --> ET
    TR --> DS
    TR --> RC
```

**Agent Architecture Components**

| Component | Purpose | Description |
|-----------|---------|-------------|
| `Policy` | Action Generation | The underlying policy that decides actions |
| `Trajectory` | Experience Storage | Collects and manages SART traces for learning |

Sources: [docs/src/tutorial.md:96-115](), [docs/src/How_to_write_a_customized_environment.md:216-218]()

## Trajectory Structure

The trajectory component manages experience collection using structured traces:

```mermaid
graph LR
    subgraph "SART Traces"
        S["State (S)"]
        A["Action (A)"]
        R["Reward (R)"]
        T["Terminal (T)"]
    end
    
    subgraph "Trace Management"
        EAT["ElasticArraySARTSTraces"]
        SAM["DummySampler"]
        IRC["InsertSampleRatioController"]
    end
    
    S --> EAT
    A --> EAT
    R --> EAT
    T --> EAT
    EAT --> SAM
    EAT --> IRC
```

**SART Trace Components**

The trajectory stores four key pieces of information at each step:

- **State**: Environment state when action was taken
- **Action**: Action selected by the policy
- **Reward**: Reward received from environment
- **Terminal**: Whether the episode terminated

Sources: [docs/src/tutorial.md:100-109]()

## Actor vs Learner Mode Comparison

The distinction between actor and learner modes affects how policies interact with environments:

```mermaid
graph TB
    subgraph "Actor Mode (Stateless)"
        AM["Policy"]
        AE["Environment"]
        AM -->|"action"| AE
        AE -->|"state, reward"| AM
    end
    
    subgraph "Learner Mode (Stateful)"
        Agent["Agent Wrapper"]
        LM["Policy"]
        LE["Environment"]
        LT["Trajectory"]
        
        Agent --> LM
        Agent --> LT
        LM -->|"action"| LE
        LE -->|"state, reward"| Agent
        Agent -->|"SART"| LT
        LT -->|"experience"| LM
    end
```

**Mode Comparison**

| Aspect | Actor Mode | Learner Mode |
|--------|------------|--------------|
| State Persistence | None | Maintained in trajectory |
| Learning Updates | None | Based on collected experience |
| Memory Usage | Minimal | Scales with trajectory size |
| Use Case | Evaluation, testing | Training, optimization |

Sources: [docs/src/tutorial.md:89-95](), [docs/src/How_to_write_a_customized_environment.md:216-218]()

## Integration with Experiment Framework

The `Agent` integrates seamlessly with the experiment execution framework:

```mermaid
graph TB
    subgraph "Experiment Execution"
        Run["run() Function"]
        Exp["Experiment Setup"]
    end
    
    subgraph "Agent Integration"
        A["Agent"]
        P["Policy"]
        T["Trajectory"]
    end
    
    subgraph "Environment Interaction"
        Env["Environment"]
        Hook["Hooks"]
        Stop["Stop Conditions"]
    end
    
    Run --> Exp
    Exp --> A
    Exp --> Env
    Exp --> Hook
    Exp --> Stop
    A --> P
    A --> T
    A <-->|"act! / update!"| Env
```

**Execution Flow**

1. **Initialization**: Agent wraps policy and trajectory components
2. **Action Selection**: Policy generates action based on current state
3. **Environment Step**: Action applied to environment, returning new state and reward
4. **Experience Storage**: SART tuple stored in trajectory
5. **Learning Update**: Policy updated based on collected experience
6. **Cycle Repeat**: Process continues until stop condition met

Sources: [docs/src/tutorial.md:114-115](), [src/ReinforcementLearningCore/src/policies/policies.jl:1]()

## Trajectory Configuration

Different trajectory configurations support various learning algorithms:

| Configuration | Purpose | Key Components |
|---------------|---------|----------------|
| `ElasticArraySARTSTraces` | Standard experience replay | Resizable arrays for SART data |
| `DummySampler` | No sampling strategy | Direct experience access |
| `InsertSampleRatioController` | Memory management | Controls when to insert new experiences |

The trajectory type system supports:
- **Type-safe storage**: Each trace component has defined types (e.g., `Int64`, `Float64`, `Bool`)
- **Flexible sizing**: Empty tuples `()` indicate automatic sizing
- **Memory efficiency**: Elastic arrays resize as needed

Sources: [docs/src/tutorial.md:100-109]()

## Learning Lifecycle

The Agent manages the complete learning lifecycle through policy-trajectory interaction:

```mermaid
sequenceDiagram
    participant E as Environment
    participant A as Agent
    participant P as Policy
    participant T as Trajectory
    
    E->>A: initial state
    A->>P: state
    P->>A: action
    A->>E: action
    E->>A: next_state, reward, terminal
    A->>T: store SART
    T->>P: experience batch
    P->>P: update parameters
    
    Note over A,P: Cycle repeats until termination
```

**Update Mechanisms**

The learning process involves several update mechanisms:

1. **Experience Collection**: Every environment step generates a SART tuple
2. **Batch Processing**: Trajectory may accumulate multiple experiences before updates
3. **Parameter Updates**: Policy updates its parameters based on collected experience
4. **Exploration/Exploitation**: Policy balances exploration and exploitation during action selection

Sources: [docs/src/tutorial.md:96-115](), [docs/src/How_to_write_a_customized_environment.md:216-218]()

---

# Page: Q-based Policies

# Q-based Policies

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
- [src/ReinforcementLearningCore/src/core/stop_conditions.jl](src/ReinforcementLearningCore/src/core/stop_conditions.jl)
- [src/ReinforcementLearningCore/src/policies/learners/td_learner.jl](src/ReinforcementLearningCore/src/policies/learners/td_learner.jl)
- [src/ReinforcementLearningCore/src/policies/q_based_policy.jl](src/ReinforcementLearningCore/src/policies/q_based_policy.jl)
- [src/ReinforcementLearningCore/test/core/core.jl](src/ReinforcementLearningCore/test/core/core.jl)
- [src/ReinforcementLearningCore/test/core/stop_conditions.jl](src/ReinforcementLearningCore/test/core/stop_conditions.jl)
- [src/ReinforcementLearningCore/test/policies/learners/abstract_learner.jl](src/ReinforcementLearningCore/test/policies/learners/abstract_learner.jl)
- [src/ReinforcementLearningCore/test/runtests.jl](src/ReinforcementLearningCore/test/runtests.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/StockTradingEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/StockTradingEnv.jl)

</details>



This document covers the `QBasedPolicy` implementation in ReinforcementLearning.jl, which provides a policy framework that estimates Q-values (state-action values) to make decisions. Q-based policies are fundamental building blocks for value-based reinforcement learning algorithms like Q-learning and DQN.

For information about the broader Agent wrapper system, see [Agent Architecture](#5.1). For details about learners and approximators used within Q-based policies, see [Learners and Approximators](#5.3).

## Architecture Overview

The `QBasedPolicy` follows a modular design that separates value estimation from action selection. This separation enables flexible combinations of different learning algorithms with various exploration strategies.

```mermaid
graph TB
    subgraph "QBasedPolicy Structure"
        QPolicy["QBasedPolicy"]
        Learner["AbstractLearner<br/>estimates Q-values"]
        Explorer["AbstractExplorer<br/>selects actions"]
        
        QPolicy --> Learner
        QPolicy --> Explorer
    end
    
    subgraph "Learner Implementations"
        TDL["TDLearner"]
        TabApprox["TabularQApproximator"]
        FluxApprox["FluxApproximator"]
        
        TDL --> TabApprox
        TDL --> FluxApprox
    end
    
    subgraph "Explorer Implementations"
        EpsGreedy["EpsilonGreedyExplorer"]
        Greedy["GreedyExplorer"]
        Softmax["SoftmaxExplorer"]
    end
    
    subgraph "Environment Interface"
        Env["AbstractEnv"]
        State["state(env)"]
        ActionSpace["action_space(env)"]
        
        Env --> State
        Env --> ActionSpace
    end
    
    Learner --> TDL
    Explorer --> EpsGreedy
    Explorer --> Greedy
    Explorer --> Softmax
    
    QPolicy --> Env
    State --> Learner
    ActionSpace --> Explorer
```

Sources: [src/ReinforcementLearningCore/src/policies/q_based_policy.jl:1-50](), [src/ReinforcementLearningCore/src/policies/learners/td_learner.jl:1-93]()

## Core Components

### QBasedPolicy Structure

The `QBasedPolicy` struct contains two primary components that work together to implement value-based decision making:

```mermaid
graph LR
    subgraph "QBasedPolicy Implementation"
        QPol["QBasedPolicy{L,E}"]
        LearnerField["learner::L<br/>AbstractLearner"]
        ExplorerField["explorer::E<br/>AbstractExplorer"]
        
        QPol --> LearnerField
        QPol --> ExplorerField
    end
    
    subgraph "Action Selection Flow"
        PlanCall["plan!(policy, env)"]
        ForwardCall["forward(learner, env)"]
        QValues["Q-values array"]
        ExplorerPlan["plan!(explorer, learner, env)"]
        SelectedAction["selected action"]
        
        PlanCall --> ExplorerPlan
        ExplorerPlan --> ForwardCall
        ForwardCall --> QValues
        QValues --> SelectedAction
    end
    
    subgraph "Learning Flow"
        OptimiseCall["optimise!(policy, stage, trajectory)"]
        LearnerOptimise["optimise!(learner, stage, trajectory)"]
        UpdatedQValues["updated Q-function"]
        
        OptimiseCall --> LearnerOptimise
        LearnerOptimise --> UpdatedQValues
    end
```

| Component | Type | Purpose |
|-----------|------|---------|
| `learner` | `AbstractLearner` | Estimates Q-values for state-action pairs |
| `explorer` | `AbstractExplorer` | Selects actions based on Q-values |

Sources: [src/ReinforcementLearningCore/src/policies/q_based_policy.jl:13-26]()

### Learner Component

The learner component implements the value function estimation. The most common implementation is `TDLearner` using temporal difference methods:

```mermaid
graph TB
    subgraph "TDLearner Configuration"
        TDLearner["TDLearner{method, A}"]
        Approximator["approximator::A"]
        Gamma["γ::Float64<br/>discount factor"]
        Alpha["α::Float64<br/>learning rate"]
        NSteps["n::Int<br/>n-step lookahead"]
        Method["method::Symbol<br/>:SARS (Q-learning)"]
        
        TDLearner --> Approximator
        TDLearner --> Gamma
        TDLearner --> Alpha
        TDLearner --> NSteps
        TDLearner --> Method
    end
    
    subgraph "Approximator Types"
        TabQ["TabularQApproximator<br/>for discrete spaces"]
        FluxQ["FluxApproximator<br/>for neural networks"]
        
        Approximator --> TabQ
        Approximator --> FluxQ
    end
    
    subgraph "Update Process"
        SARS["SARS tuple<br/>(state, action, reward, next_state)"]
        BellmanUpdate["bellman_update!<br/>Q(s,a) += α(r + γ max Q(s',a') - Q(s,a))"]
        UpdatedQ["Updated Q-values"]
        
        SARS --> BellmanUpdate
        BellmanUpdate --> UpdatedQ
    end
```

Sources: [src/ReinforcementLearningCore/src/policies/learners/td_learner.jl:21-34](), [src/ReinforcementLearningCore/src/policies/learners/td_learner.jl:47-63]()

### Explorer Component

The explorer determines how actions are selected based on the Q-values provided by the learner. Common exploration strategies include:

| Explorer Type | Description | Use Case |
|---------------|-------------|----------|
| `EpsilonGreedyExplorer` | ε-greedy strategy with random exploration | Balance exploration/exploitation |
| `GreedyExplorer` | Always selects highest Q-value action | Pure exploitation |
| `SoftmaxExplorer` | Probabilistic selection based on Q-values | Smooth exploration |

Sources: [src/ReinforcementLearningCore/src/policies/q_based_policy.jl:30-46]()

## Action Selection Process

The `plan!` method orchestrates the action selection process by coordinating between the learner and explorer:

```mermaid
sequenceDiagram
    participant Env as "Environment"
    participant QPolicy as "QBasedPolicy"
    participant Explorer as "AbstractExplorer"
    participant Learner as "AbstractLearner"
    participant Approximator as "Approximator"
    
    Env->>QPolicy: plan!(policy, env)
    QPolicy->>Explorer: plan!(explorer, learner, env)
    Explorer->>Learner: forward(learner, env)
    Learner->>Env: state(env)
    Learner->>Approximator: forward(approximator, state)
    Approximator-->>Learner: Q-values array
    Learner-->>Explorer: Q-values
    Explorer->>Explorer: apply exploration strategy
    Explorer-->>QPolicy: selected action
    QPolicy-->>Env: action
```

The process supports both minimal and full action sets through different probability calculation methods:

- **MinimalActionSet**: `prob(explorer, forward(learner, env))`
- **FullActionSet**: `prob(explorer, forward(learner, env), legal_action_space_mask(env))`

Sources: [src/ReinforcementLearningCore/src/policies/q_based_policy.jl:30-46]()

## Learning and Optimization

The `QBasedPolicy` delegates learning to its internal learner component. The optimization process typically occurs during the `PostActStage` for temporal difference methods:

```mermaid
graph TB
    subgraph "Optimization Flow"
        Trajectory["Trajectory<br/>SARTS traces"]
        OptimiseCall["optimise!(policy, stage, trajectory)"]
        LearnerOptimise["optimise!(learner, stage, trajectory)"]
        
        Trajectory --> OptimiseCall
        OptimiseCall --> LearnerOptimise
    end
    
    subgraph "TDLearner SARS Processing"
        SARSTrace["SARS trace<br/>{state, action, reward, next_state, terminal}"]
        BellmanEq["Bellman equation<br/>Q(s,a) ← Q(s,a) + α[r + γ max Q(s',a') - Q(s,a)]"]
        TabularUpdate["Update approximator.model[action, state]"]
        
        SARSTrace --> BellmanEq
        BellmanEq --> TabularUpdate
    end
    
    subgraph "Stage-based Optimization"
        PostActStage["PostActStage<br/>after environment step"]
        PreActStage["PreActStage<br/>before action selection"]
        
        LearnerOptimise --> PostActStage
        PostActStage --> SARSTrace
    end
```

The `TDLearner` with `:SARS` method specifically optimizes during `PostActStage` when complete state-action-reward-state transitions are available.

Sources: [src/ReinforcementLearningCore/src/policies/q_based_policy.jl:49](), [src/ReinforcementLearningCore/src/policies/learners/td_learner.jl:85-93]()

## Integration with Flux.jl

The `QBasedPolicy` integrates with Flux.jl's automatic differentiation system through the `@layer` macro, making only the learner component trainable:

```julia
Flux.@layer QBasedPolicy trainable=(learner,)
```

This integration enables the use of neural network approximators within the learner while keeping the explorer parameters separate from gradient-based optimization.

Sources: [src/ReinforcementLearningCore/src/policies/q_based_policy.jl:28]()

## Multi-Agent Support

The `QBasedPolicy` supports multi-agent environments through player-specific `plan!` methods:

```mermaid
graph LR
    subgraph "Single Agent"
        SA_Plan["plan!(policy, env)"]
        SA_Forward["forward(learner, env)"]
        SA_State["state(env)"]
    end
    
    subgraph "Multi-Agent"
        MA_Plan["plan!(policy, env, player)"]
        MA_Forward["forward(learner, env, player)"]
        MA_State["state(env, player)"]
    end
    
    SA_Plan --> SA_Forward
    SA_Forward --> SA_State
    
    MA_Plan --> MA_Forward
    MA_Forward --> MA_State
```

The player parameter enables policies to access player-specific state representations and action spaces in multi-agent scenarios.

Sources: [src/ReinforcementLearningCore/src/policies/q_based_policy.jl:34-36]()

## Usage Patterns

### Basic Q-Learning Setup

```julia
policy = QBasedPolicy(
    learner = TDLearner(
        TabularQApproximator(
            n_state = length(state_space(env)),
            n_action = length(action_space(env))
        ),
        :SARS
    ),
    explorer = EpsilonGreedyExplorer(0.1)
)
```

### Integration with Agent

For learning scenarios, the `QBasedPolicy` must be wrapped in an `Agent` to enable trajectory collection and optimization:

```julia
agent = Agent(
    policy = policy,
    trajectory = trajectory
)
```

This pattern enables the policy to transition from "actor mode" (pure action generation) to "learner mode" (with optimization).

Sources: [docs/src/tutorial.md:60-86](), [docs/src/How_to_write_a_customized_environment.md:152-162]()

---

# Page: Learners and Approximators

# Learners and Approximators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ReinforcementLearningCore/src/policies/learners/abstract_learner.jl](src/ReinforcementLearningCore/src/policies/learners/abstract_learner.jl)
- [src/ReinforcementLearningCore/src/policies/learners/flux_approximator.jl](src/ReinforcementLearningCore/src/policies/learners/flux_approximator.jl)
- [src/ReinforcementLearningCore/src/policies/learners/learners.jl](src/ReinforcementLearningCore/src/policies/learners/learners.jl)
- [src/ReinforcementLearningCore/src/policies/learners/tabular_approximator.jl](src/ReinforcementLearningCore/src/policies/learners/tabular_approximator.jl)
- [src/ReinforcementLearningCore/src/policies/learners/target_network.jl](src/ReinforcementLearningCore/src/policies/learners/target_network.jl)
- [src/ReinforcementLearningCore/test/policies/learners/flux_approximator.jl](src/ReinforcementLearningCore/test/policies/learners/flux_approximator.jl)
- [src/ReinforcementLearningCore/test/policies/learners/learners.jl](src/ReinforcementLearningCore/test/policies/learners/learners.jl)
- [src/ReinforcementLearningCore/test/policies/learners/tabular_approximator.jl](src/ReinforcementLearningCore/test/policies/learners/tabular_approximator.jl)
- [src/ReinforcementLearningCore/test/policies/learners/target_network.jl](src/ReinforcementLearningCore/test/policies/learners/target_network.jl)
- [src/ReinforcementLearningEnvironments/test/environments/examples/stock_trading_env.jl](src/ReinforcementLearningEnvironments/test/environments/examples/stock_trading_env.jl)

</details>



This page documents the learner and approximator subsystem within ReinforcementLearning.jl, which provides function approximation capabilities for policies. Learners implement the `AbstractLearner` interface and serve as the core learning components within policies, particularly `QBasedPolicy`. For information about how learners integrate with the broader policy system, see [Agent Architecture](#5.1) and [Q-based Policies](#5.2).

## AbstractLearner Interface

The `AbstractLearner` type serves as the foundation for all learning components in the framework. It defines the core interface that enables different approximation methods to work seamlessly with the policy system.

```mermaid
graph TB
    subgraph "AbstractLearner Interface"
        AL["AbstractLearner"]
        forward_method["forward(learner, env)"]
        forward_state["forward(learner, state)"]
        optimise_method["optimise!(learner, stage, trajectory)"]
        plan_method["plan!(explorer, learner, env)"]
    end
    
    subgraph "Core Implementations"
        FA["FluxApproximator"]
        TA["TabularApproximator"] 
        TN["TargetNetwork"]
    end
    
    subgraph "Environment Integration"
        AE["AbstractEnv"]
        state_fn["state(env, player)"]
        legal_actions["legal_action_space_mask(env)"]
    end
    
    AL --> FA
    AL --> TA
    AL --> TN
    
    forward_method --> state_fn
    plan_method --> legal_actions
    
    FA --> AE
    TA --> AE
```

The interface provides several key methods:

- `forward(learner, env)` - extracts state from environment and forwards to learner
- `forward(learner, state)` - direct state-to-output mapping (implementation-specific)
- `optimise!(learner, stage, trajectory)` - updates learner parameters from experience
- `plan!(explorer, learner, env, player)` - integrates with exploration strategies

**Sources:** [src/ReinforcementLearningCore/src/policies/learners/abstract_learner.jl:1-40]()

## FluxApproximator

`FluxApproximator` provides neural network-based function approximation using Flux.jl. It wraps a Flux model with an optimizer state and implements the learning interface for deep reinforcement learning algorithms.

### Architecture and Usage

```mermaid
graph LR
    subgraph "FluxApproximator Structure"
        FA["FluxApproximator{M,O}"]
        model["model::M"]
        opt_state["optimiser_state::O"]
    end
    
    subgraph "Flux Integration"
        Chain["Chain"]
        Dense["Dense layers"]
        Adam["Adam optimizer"]
        setup["Flux.setup()"]
    end
    
    subgraph "GPU Support"
        gpu_fn["gpu()"]
        cpu_fn["cpu()"]
        use_gpu["use_gpu parameter"]
    end
    
    FA --> model
    FA --> opt_state
    
    model --> Chain
    Chain --> Dense
    opt_state --> setup
    setup --> Adam
    
    use_gpu --> gpu_fn
    use_gpu --> cpu_fn
```

| Component | Type | Purpose |
|-----------|------|---------|
| `model` | Flux model | Neural network for function approximation |
| `optimiser_state` | Flux optimizer state | Tracks optimizer parameters and gradients |
| `use_gpu` | Boolean | Controls GPU device placement |

The constructor supports both keyword and positional argument styles:

```julia
# Keyword arguments (recommended)
FluxApproximator(; model=chain, optimiser=Adam(), use_gpu=false)

# Positional arguments (legacy)
FluxApproximator(model, optimiser; use_gpu=false)
```

**Sources:** [src/ReinforcementLearningCore/src/policies/learners/flux_approximator.jl:1-48]()

### Forward Pass and Optimization

The `forward` method delegates directly to the underlying Flux model, while `optimise!` uses Flux's optimization system:

- `forward(approximator, args...)` calls `approximator.model(args...)`
- `forward(approximator, env, player)` extracts state and forwards to model
- `optimise!(approximator, grad)` updates model using `Flux.Optimise.update!`

**Sources:** [src/ReinforcementLearningCore/src/policies/learners/flux_approximator.jl:43-47](), [src/ReinforcementLearningCore/test/policies/learners/flux_approximator.jl:1-56]()

## TabularApproximator

`TabularApproximator` provides exact function approximation using lookup tables for discrete state and action spaces. It supports both state-value (V) and state-action value (Q) approximation.

### Types and Constructors

```mermaid
graph TB
    subgraph "TabularApproximator Hierarchy"
        TA["TabularApproximator{A}"]
        TAV["TabularVApproximator"]
        TAQ["TabularQApproximator"]
    end
    
    subgraph "Array Dimensions"
        vec["AbstractVector<br/>(1D → V-values)"]
        mat["AbstractMatrix<br/>(2D → Q-values)"]
    end
    
    subgraph "Constructors"
        v_constr["TabularVApproximator(n_state=N)"]
        q_constr["TabularQApproximator(n_state=N, n_action=M)"]
    end
    
    TA --> TAV
    TA --> TAQ
    
    TAV --> vec
    TAQ --> mat
    
    v_constr --> TAV
    q_constr --> TAQ
```

| Type | Dimensions | Use Case |
|------|------------|----------|
| `TabularVApproximator` | 1D (states) | State-value functions V(s) |
| `TabularQApproximator` | 2D (actions × states) | Action-value functions Q(s,a) |

### Forward Methods

The forward methods provide different access patterns depending on the approximator type:

- `TabularVApproximator`: `forward(app, state)` → scalar value
- `TabularQApproximator`: `forward(app, state)` → action vector
- `TabularQApproximator`: `forward(app, state, action)` → scalar Q-value

**Note:** For Q-approximators, the first dimension represents actions and the second represents states.

**Sources:** [src/ReinforcementLearningCore/src/policies/learners/tabular_approximator.jl:1-55](), [src/ReinforcementLearningCore/test/policies/learners/tabular_approximator.jl:1-26]()

## TargetNetwork

`TargetNetwork` wraps a `FluxApproximator` to implement target networks commonly used in deep Q-learning algorithms. It maintains a separate target model that is updated periodically or via Polyak averaging.

### Target Network Architecture

```mermaid
graph TB
    subgraph "TargetNetwork Components"
        TN["TargetNetwork{M}"]
        network["network::FluxApproximator{M}"]
        target["target::M"]
        sync_freq["sync_freq::Int"]
        rho["ρ::Float32"]
        n_opt["n_optimise::Int"]
    end
    
    subgraph "Update Strategies"
        hard_update["Hard Update<br/>(ρ = 0.0)"]
        polyak["Polyak Averaging<br/>(ρ ≈ 0.999)"]
    end
    
    subgraph "Synchronization Control"
        counter["Update Counter"]
        frequency["sync_freq Trigger"]
    end
    
    TN --> network
    TN --> target
    TN --> sync_freq
    TN --> rho
    TN --> n_opt
    
    rho --> hard_update
    rho --> polyak
    
    n_opt --> counter
    sync_freq --> frequency
```

### Update Mechanisms

| Parameter | Purpose | Common Values |
|-----------|---------|---------------|
| `sync_freq` | Updates between target synchronization | 1 (Polyak), 1000+ (hard update) |
| `ρ` (rho) | Target retention factor | 0.0 (hard), 0.999 (Polyak) |

The target update formula is:
```
θ_target = ρ * θ_target + (1 - ρ) * θ_network
```

Two common usage patterns:
1. **Hard updates**: `ρ = 0.0`, high `sync_freq` - completely replace target periodically
2. **Polyak averaging**: `ρ ≈ 0.999`, `sync_freq = 1` - gradual target updates

### Methods and GPU Support

The `TargetNetwork` provides accessor methods and handles GPU placement:

- `model(target_network)` - returns trainable network model
- `target(target_network)` - returns target model  
- `forward(target_network, args...)` - delegates to network forward
- `optimise!(target_network, grad)` - updates network and conditionally syncs target

GPU support requires the underlying `FluxApproximator` to be GPU-enabled before wrapping.

**Sources:** [src/ReinforcementLearningCore/src/policies/learners/target_network.jl:1-89](), [src/ReinforcementLearningCore/test/policies/learners/target_network.jl:1-103]()

## Learner Integration Patterns

```mermaid
graph LR
    subgraph "Policy System"
        QBP["QBasedPolicy"]
        Agent["Agent"]
        Explorer["AbstractExplorer"]
    end
    
    subgraph "Learner Types"
        FA["FluxApproximator"]
        TA["TabularApproximator"]
        TN["TargetNetwork"]
    end
    
    subgraph "Training Data"
        Trajectory["Trajectory"]
        SARTS["SARTS traces"]
        Batch["Batch sampling"]
    end
    
    QBP --> FA
    QBP --> TA
    QBP --> TN
    
    QBP --> Explorer
    Agent --> QBP
    Agent --> Trajectory
    
    Trajectory --> SARTS
    SARTS --> Batch
    Batch --> FA
    Batch --> TN
```

Learners integrate with the policy system through several key interaction patterns:

1. **Policy Integration**: Learners are embedded in `QBasedPolicy` to provide action-value estimates
2. **Exploration**: The `plan!` method coordinates with explorers to select actions based on learned values
3. **Training**: The `optimise!` method receives batched experience from trajectories for parameter updates
4. **Environment Interaction**: Forward methods automatically handle state extraction from environments

The modular design allows different approximation methods to be used interchangeably based on problem characteristics - tabular methods for small discrete spaces, neural networks for complex high-dimensional problems, and target networks for stable deep Q-learning.

**Sources:** [src/ReinforcementLearningCore/src/policies/learners/abstract_learner.jl:28-39](), [src/ReinforcementLearningCore/test/policies/learners/learners.jl:1-8]()

---

# Page: Multi-Agent Support

# Multi-Agent Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/homepage/guide/index.md](docs/homepage/guide/index.md)
- [docs/src/How_to_use_hooks.md](docs/src/How_to_use_hooks.md)
- [docs/src/non_episodic.md](docs/src/non_episodic.md)
- [src/ReinforcementLearningCore/src/core/hooks.jl](src/ReinforcementLearningCore/src/core/hooks.jl)
- [src/ReinforcementLearningCore/src/core/run.jl](src/ReinforcementLearningCore/src/core/run.jl)
- [src/ReinforcementLearningCore/src/policies/agent/multi_agent.jl](src/ReinforcementLearningCore/src/policies/agent/multi_agent.jl)
- [src/ReinforcementLearningCore/src/policies/random_policy.jl](src/ReinforcementLearningCore/src/policies/random_policy.jl)
- [src/ReinforcementLearningCore/test/core/base.jl](src/ReinforcementLearningCore/test/core/base.jl)
- [src/ReinforcementLearningCore/test/core/hooks.jl](src/ReinforcementLearningCore/test/core/hooks.jl)
- [src/ReinforcementLearningCore/test/policies/multi_agent.jl](src/ReinforcementLearningCore/test/policies/multi_agent.jl)

</details>



This document covers ReinforcementLearning.jl's multi-agent reinforcement learning capabilities, including sequential and simultaneous game support, policy management, and data collection hooks. For information about single-agent policies, see [Agent Architecture](#5.1). For general hook usage patterns, see [Hooks and Data Collection](#3.2).

## Core Multi-Agent Components

ReinforcementLearning.jl provides specialized data structures and execution logic for multi-agent scenarios through three primary components: `MultiAgentPolicy`, `MultiAgentHook`, and `PlayerTuple`.

### MultiAgentPolicy and PlayerTuple

```mermaid
graph TB
    subgraph "Multi-Agent Architecture"
        MAP["MultiAgentPolicy"] --> PT["PlayerTuple&lt;players, T&gt;"]
        PT --> P1["Player(:Cross) → Agent"]
        PT --> P2["Player(:Nought) → Agent"]  
        PT --> P3["Player(1) → RandomPolicy"]
        
        MAP --> |"getindex(policy, player)"| P1
        MAP --> |"iterate(policy)"| P2
        MAP --> |"keys(policy)"| P3
    end
    
    subgraph "PlayerTuple Operations"
        PTO1["PlayerTuple(Player(1) => policy1, Player(2) => policy2)"]
        PTO2["nt[Player(1)] → policy1"]
        PTO3["keys(nt) → (Player(1), Player(2))"]
    end
    
    PTO1 --> PT
    PT --> PTO2
    PT --> PTO3
```

Sources: [src/ReinforcementLearningCore/src/policies/agent/multi_agent.jl:14-42]()

The `PlayerTuple` struct wraps a `NamedTuple` to provide player-indexed access to policies or hooks. `MultiAgentPolicy` contains a `PlayerTuple` of individual policies, allowing each player to use different learning algorithms or exploration strategies.

### MultiAgentHook System

```mermaid
graph TB
    subgraph "Multi-Agent Hook Architecture"
        MAH["MultiAgentHook"] --> PTH["PlayerTuple&lt;players, T&gt;"]
        PTH --> H1["Player(:Cross) → StepsPerEpisode"]
        PTH --> H2["Player(:Nought) → TotalRewardPerEpisode"]
        PTH --> H3["Player(1) → ComposedHook"]
        
        MAH --> |"push!(hook, stage, policy, env)"| Dispatch["Hook Dispatch Logic"]
        Dispatch --> |"for player in players(env)"| H1
        Dispatch --> H2
        Dispatch --> H3
    end
    
    subgraph "Hook Stage Integration"
        PreAct["PreActStage"] --> Dispatch
        PostAct["PostActStage"] --> Dispatch
        PreEpi["PreEpisodeStage"] --> Dispatch
        PostEpi["PostEpisodeStage"] --> Dispatch
    end
```

Sources: [src/ReinforcementLearningCore/src/policies/agent/multi_agent.jl:44-54](), [src/ReinforcementLearningCore/src/policies/agent/multi_agent.jl:246-250]()

The `MultiAgentHook` automatically dispatches hook calls to individual player hooks, enabling per-player data collection and analysis.

## Sequential vs Simultaneous Game Execution

ReinforcementLearning.jl supports two distinct multi-agent execution patterns based on the environment's `DynamicStyle` trait.

### Sequential Game Flow

```mermaid
graph TD
    subgraph "Sequential Multi-Agent Execution"
        Start["reset!(env)"] --> PreEpi["PreEpisodeStage hooks"]
        PreEpi --> PlayerLoop["for player in CurrentPlayerIterator(env)"]
        PlayerLoop --> SelectPolicy["policy = multiagent_policy[player]"]
        SelectPolicy --> SelectHook["hook = multiagent_hook[player]"]
        SelectHook --> PreAct["PreActStage(policy, env)"]
        PreAct --> Plan["plan!(policy, env)"]
        Plan --> Act["act!(env, action)"]
        Act --> PostAct["PostActStage(policy, env)"]
        PostAct --> NextPlayer["next_player!(env)"]
        NextPlayer --> CheckTerm{"is_terminated(env)?"}
        CheckTerm -->|No| PlayerLoop
        CheckTerm -->|Yes| PostEpi["PostEpisodeStage hooks"]
        PostEpi --> End["End Episode"]
    end
```

Sources: [src/ReinforcementLearningCore/src/policies/agent/multi_agent.jl:121-172]()

Sequential games use the `CurrentPlayerIterator` to step through players one at a time. Each player observes the current state, selects an action, and the environment transitions before the next player acts. The `next_player!` function advances the current player after each action.

### Simultaneous Game Flow

```mermaid
graph TD
    subgraph "Simultaneous Multi-Agent Execution"
        Start["reset!(env)"] --> PreEpi["PreEpisodeStage hooks"]
        PreEpi --> CollectActions["Collect actions from all players"]
        CollectActions --> P1["plan!(policy[Player(1)], env)"]
        CollectActions --> P2["plan!(policy[Player(2)], env)"]
        P1 --> Actions["actions = (action1, action2, ...)"]
        P2 --> Actions
        Actions --> Act["act!(env, actions)"]
        Act --> PostAct["PostActStage for all players"]
        PostAct --> CheckTerm{"is_terminated(env)?"}
        CheckTerm -->|No| CollectActions
        CheckTerm -->|Yes| PostEpi["PostEpisodeStage hooks"]
        PostEpi --> End["End Episode"]
    end
```

Sources: [src/ReinforcementLearningCore/src/policies/agent/multi_agent.jl:186-201]()

Simultaneous games collect actions from all players before applying them to the environment. The specialized `plan!` method for `MultiAgentPolicy` returns a tuple of actions from all players.

## Hook Integration for Multi-Agent

The hook system extends seamlessly to multi-agent scenarios with player-specific data collection.

### Hook Dispatch Mechanism

| Hook Type | Single-Agent Signature | Multi-Agent Signature |
|-----------|----------------------|---------------------|
| `AbstractHook` | `push!(hook, stage, policy, env)` | `push!(hook, stage, policy, env, player)` |
| `MultiAgentHook` | N/A | `push!(hook, stage, multiagent_policy, env)` |
| `ComposedHook` | Standard composition | Player-aware composition |

Sources: [src/ReinforcementLearningCore/src/core/hooks.jl:78](), [src/ReinforcementLearningCore/src/policies/agent/multi_agent.jl:252-266]()

The multi-agent hook system maintains backward compatibility by providing default implementations that ignore the player parameter for single-agent hooks.

### Player-Specific Data Collection

```mermaid
graph LR
    subgraph "Multi-Agent Hook Data Flow"
        Env["Environment State"] --> MA_Hook["MultiAgentHook"]
        MA_Hook --> Player1["hook[Player(:Cross)]"]
        MA_Hook --> Player2["hook[Player(:Nought)]"]
        
        Player1 --> Steps1["StepsPerEpisode"]
        Player1 --> Rewards1["RewardsPerEpisode"]
        
        Player2 --> Steps2["StepsPerEpisode"]
        Player2 --> Rewards2["RewardsPerEpisode"]
        
        Steps1 --> Data1["Player-specific metrics"]
        Rewards1 --> Data1
        Steps2 --> Data2["Player-specific metrics"]
        Rewards2 --> Data2
    end
```

Sources: [src/ReinforcementLearningCore/test/policies/multi_agent.jl:88-99]()

Each player can have different hook configurations, enabling targeted data collection and analysis for heterogeneous multi-agent systems.

## Implementation Details

### CurrentPlayerIterator

The `CurrentPlayerIterator` provides a standardized way to iterate through players in sequential environments:

```julia
# Usage pattern from the codebase
for player in CurrentPlayerIterator(env)
    policy = multiagent_policy[player]
    action = plan!(policy, env)
    act!(env, action)
    # Environment automatically advances to next player
end
```

Sources: [src/ReinforcementLearningCore/src/policies/agent/multi_agent.jl:57-70]()

### Player-Aware Agent Operations

Multi-agent agents require player-specific state and trajectory management:

| Operation | Single-Agent | Multi-Agent |
|-----------|--------------|-------------|
| State Access | `state(env)` | `state(env, player)` |
| Reward Access | `reward(env)` | `reward(env, player)` |
| Action Planning | `plan!(policy, env)` | `plan!(policy, env, player)` |
| Trajectory Storage | `push!(trajectory, observation)` | `push!(trajectory, observation_with_player)` |

Sources: [src/ReinforcementLearningCore/src/policies/agent/multi_agent.jl:211-244]()

### Environment Compatibility

Multi-agent policies work with environments that implement:

- `players(env)` - returns collection of players
- `current_player(env)` - returns active player (sequential games)
- `next_player!(env)` - advances current player (sequential games)
- `DynamicStyle(env)` - returns `Sequential` or `Simultaneous`

Sources: [src/ReinforcementLearningCore/test/policies/multi_agent.jl:70-113](), [src/ReinforcementLearningCore/test/policies/multi_agent.jl:120-193]()

## Usage Examples

### Sequential Game Setup (TicTacToe)

```julia
# From test examples
multiagent_policy = MultiAgentPolicy(PlayerTuple(
    Player(:Cross) => Agent(RandomPolicy(), trajectory_1),
    Player(:Nought) => Agent(RandomPolicy(), trajectory_2),
))

multiagent_hook = MultiAgentHook(PlayerTuple(
    Player(:Cross) => StepsPerEpisode(), 
    Player(:Nought) => StepsPerEpisode()
))

run(multiagent_policy, TicTacToeEnv(), StopIfEnvTerminated(), multiagent_hook)
```

Sources: [src/ReinforcementLearningCore/test/policies/multi_agent.jl:83-99]()

### Simultaneous Game Setup (RockPaperScissors)

```julia
# From test examples  
multiagent_policy = MultiAgentPolicy(PlayerTuple(
    Player(1) => Agent(RandomPolicy(), trajectory_1),
    Player(2) => Agent(RandomPolicy(), trajectory_2),
))

run(multiagent_policy, RockPaperScissorsEnv(), StopIfEnvTerminated(), hook)
```

Sources: [src/ReinforcementLearningCore/test/policies/multi_agent.jl:143-172]()

The multi-agent system automatically detects the environment's game type and dispatches to the appropriate execution flow based on the `DynamicStyle` trait.

---

# Page: Neural Networks and Utilities

# Neural Networks and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/homepage/blog/an_introduction_to_reinforcement_learning_jl_design_implementations_thoughts/index.md](docs/homepage/blog/an_introduction_to_reinforcement_learning_jl_design_implementations_thoughts/index.md)
- [docs/src/How_to_implement_a_new_algorithm.md](docs/src/How_to_implement_a_new_algorithm.md)
- [src/ReinforcementLearningCore/src/core/stages.jl](src/ReinforcementLearningCore/src/core/stages.jl)
- [src/ReinforcementLearningCore/src/show.jl](src/ReinforcementLearningCore/src/show.jl)
- [src/ReinforcementLearningCore/src/utils/basic.jl](src/ReinforcementLearningCore/src/utils/basic.jl)
- [src/ReinforcementLearningCore/src/utils/distributions.jl](src/ReinforcementLearningCore/src/utils/distributions.jl)
- [src/ReinforcementLearningCore/src/utils/networks.jl](src/ReinforcementLearningCore/src/utils/networks.jl)
- [src/ReinforcementLearningCore/test/utils/base.jl](src/ReinforcementLearningCore/test/utils/base.jl)
- [src/ReinforcementLearningCore/test/utils/networks.jl](src/ReinforcementLearningCore/test/utils/networks.jl)

</details>



This document covers the neural network components, distribution utilities, and core utility functions that enable deep reinforcement learning in ReinforcementLearning.jl. These components provide GPU-compatible, differentiable implementations of common deep RL building blocks.

For information about policies and learning algorithms that use these components, see [Policies and Learning](#5). For environment implementations, see [Environments](#4).

## Purpose and Scope

The neural networks and utilities module provides:

- **Neural Network Components**: Specialized architectures like `ActorCritic`, `GaussianNetwork`, and `CategoricalNetwork` for policy and value function approximation
- **Distribution Utilities**: GPU-compatible probability density functions and KL divergence calculations for continuous and discrete distributions
- **Core Utility Functions**: Essential algorithms like `discount_rewards`, `generalized_advantage_estimation`, and gradient clipping utilities
- **GPU Support**: CUDA-compatible implementations with proper device management

## Neural Network Architecture Overview

```mermaid
graph TB
    subgraph "Neural Network Components"
        ActorCritic["ActorCritic<br/>🎭 Combined Actor-Critic"]
        GaussianNetwork["GaussianNetwork<br/>📊 Continuous Actions"]
        SoftGaussianNetwork["SoftGaussianNetwork<br/>🔄 SAC-style Actions"]
        CovGaussianNetwork["CovGaussianNetwork<br/>📈 Full Covariance"]
        CategoricalNetwork["CategoricalNetwork<br/>🎯 Discrete Actions"]
        DuelingNetwork["DuelingNetwork<br/>⚔️ Dueling DQN"]
        PerturbationNetwork["PerturbationNetwork<br/>🔀 Action Perturbation"]
        VAE["VAE<br/>🧠 Variational Autoencoder"]
    end
    
    subgraph "Core Functionality"
        PolicyApprox["Policy Approximation<br/>π(a|s)"]
        ValueApprox["Value Approximation<br/>V(s), Q(s,a)"]
        ActionSampling["Action Sampling<br/>Exploration"]
    end
    
    subgraph "Applications"
        PPO["PPO<br/>Policy Optimization"]
        SAC["SAC<br/>Soft Actor-Critic"]
        DQN["DQN<br/>Q-Learning"]
        VAEApps["Offline RL<br/>Behavioral Cloning"]
    end
    
    %% Network to functionality mapping
    ActorCritic --> PolicyApprox
    ActorCritic --> ValueApprox
    GaussianNetwork --> PolicyApprox
    SoftGaussianNetwork --> PolicyApprox
    CovGaussianNetwork --> PolicyApprox
    CategoricalNetwork --> PolicyApprox
    DuelingNetwork --> ValueApprox
    PerturbationNetwork --> ActionSampling
    VAE --> PolicyApprox
    
    %% Functionality to applications
    PolicyApprox --> PPO
    PolicyApprox --> SAC
    ValueApprox --> DQN
    PolicyApprox --> VAEApps
    ActionSampling --> SAC
```

Sources: [src/ReinforcementLearningCore/src/utils/networks.jl:1-606]()

## Neural Network Components

### ActorCritic Architecture

The `ActorCritic` struct combines separate actor and critic networks for policy gradient algorithms:

```mermaid
graph LR
    subgraph "ActorCritic Structure"
        Input["State Input"]
        Actor["actor::A<br/>Neural Network"]
        Critic["critic::C<br/>Neural Network"]
        ActionLogits["Action Logits<br/>(no softmax!)"]
        StateValue["State Value<br/>V(s)"]
    end
    
    Input --> Actor
    Input --> Critic
    Actor --> ActionLogits
    Critic --> StateValue
    
    subgraph "Usage in Algorithms"
        PPOPolicy["PPO Policy"]
        A2CPolicy["A2C Policy"]
    end
    
    ActionLogits --> PPOPolicy
    StateValue --> PPOPolicy
    ActionLogits --> A2CPolicy
    StateValue --> A2CPolicy
```

The actor network must output logits without applying softmax activation, while the critic outputs a scalar state value. Both networks can share parameters through a common base network.

Sources: [src/ReinforcementLearningCore/src/utils/networks.jl:11-21]()

### Gaussian Networks for Continuous Control

#### Standard GaussianNetwork

The `GaussianNetwork` provides parameterized Gaussian distributions for continuous action spaces:

| Component | Purpose | Output |
|-----------|---------|---------|
| `pre` | Shared feature extractor | Hidden representation |
| `μ` | Mean network | Action means |
| `σ` | Standard deviation network | Action std devs |
| `squash` | Action transformation | Bounded actions |

The network supports both sampling and log probability computation with optional action squashing via `tanh` or `identity`:

```mermaid
graph TD
    subgraph "GaussianNetwork Forward Pass"
        State["state::AbstractArray"]
        Pre["pre(state)"]
        Mu["μ(hidden)"]
        Sigma["σ(hidden)"]
        Clamp["clamp(σ, min_σ, max_σ)"]
        Sample["μ + σ * ε<br/>ε ~ N(0,I)"]
        Squash["squash(action)"]
        LogProb["diagnormlogpdf(μ, σ, action)"]
    end
    
    State --> Pre
    Pre --> Mu
    Pre --> Sigma
    Sigma --> Clamp
    Mu --> Sample
    Clamp --> Sample
    Sample --> Squash
    Sample --> LogProb
```

Sources: [src/ReinforcementLearningCore/src/utils/networks.jl:28-117]()

#### SoftGaussianNetwork for SAC

The `SoftGaussianNetwork` implements the reparameterization trick with tanh squashing for Soft Actor-Critic:

- Uses differentiable sampling (no `ignore_derivatives`)
- Applies tanh squashing with log probability correction
- Optimized for SAC-style policy updates

Sources: [src/ReinforcementLearningCore/src/utils/networks.jl:124-202]()

#### CovGaussianNetwork for Full Covariance

The `CovGaussianNetwork` supports multivariate Gaussian policies with full covariance matrices:

- Outputs mean vectors and Cholesky decomposition parameters
- Reconstructs covariance from triangular matrix representation
- Supports batch sampling with proper dimensionality handling

Sources: [src/ReinforcementLearningCore/src/utils/networks.jl:209-344](), [src/ReinforcementLearningCore/src/utils/networks.jl:359-381]()

### Discrete Action Networks

#### CategoricalNetwork

The `CategoricalNetwork` handles discrete action spaces with optional action masking:

| Method | Purpose | Returns |
|--------|---------|---------|
| `(model)(state; is_sampling=false)` | Forward pass | Logits or sampled actions |
| `(model)(state, mask; is_sampling=true)` | Masked sampling | Valid actions only |
| `(model)(state, n_samples)` | Batch sampling | Multiple actions per state |

The network uses the Gumbel-Max trick for differentiable discrete sampling and supports invalid action masking by setting masked logits to `-Inf`.

Sources: [src/ReinforcementLearningCore/src/utils/networks.jl:389-498]()

#### DuelingNetwork

The `DuelingNetwork` implements the Dueling DQN architecture:

```mermaid
graph TB
    subgraph "Dueling Architecture"
        State["State Input"]
        Base["base::B<br/>Shared Features"]
        Val["val::V<br/>State Value"]
        Adv["adv::A<br/>Advantage Values"]
        Combine["val + adv - mean(adv)"]
        QValues["Q-Values"]
    end
    
    State --> Base
    Base --> Val
    Base --> Adv
    Val --> Combine
    Adv --> Combine
    Combine --> QValues
```

The final Q-values are computed as: `Q(s,a) = V(s) + A(s,a) - mean(A(s,·))`

Sources: [src/ReinforcementLearningCore/src/utils/networks.jl:505-523]()

### Specialized Networks

#### PerturbationNetwork

Used for behavioral cloning and offline RL, adds bounded perturbations to actions:

- Combines state and action inputs
- Outputs perturbations in range `[-ϕ, ϕ]`
- Ensures final actions remain in valid bounds `[-1, 1]`

Sources: [src/ReinforcementLearningCore/src/utils/networks.jl:530-556]()

#### Variational Autoencoder (VAE)

Supports generative modeling for offline RL applications:

- Encoder network produces latent mean and variance
- Decoder generates actions from latent codes
- Includes VAE loss computation with reconstruction and KL terms

Sources: [src/ReinforcementLearningCore/src/utils/networks.jl:563-606]()

## Distribution Utilities

The distribution utilities provide GPU-compatible implementations of probability density functions and divergences:

### Probability Density Functions

```mermaid
graph TB
    subgraph "Distribution Functions"
        normlogpdf["normlogpdf<br/>Univariate Normal"]
        diagnormlogpdf["diagnormlogpdf<br/>Diagonal Multivariate Normal"]
        mvnormlogpdf["mvnormlogpdf<br/>Full Multivariate Normal"]
    end
    
    subgraph "KL Divergence Functions"
        normkldivergence["normkldivergence<br/>Univariate KL"]
        diagnormkldivergence["diagnormkldivergence<br/>Diagonal Multivariate KL"]
        mvnormkldivergence["mvnormkldivergence<br/>Full Multivariate KL"]
    end
    
    subgraph "Applications"
        PolicyLoss["Policy Gradient Loss"]
        RegularizationLoss["KL Regularization"]
        VariationalLoss["Variational Bounds"]
    end
    
    normlogpdf --> PolicyLoss
    diagnormlogpdf --> PolicyLoss
    mvnormlogpdf --> PolicyLoss
    normkldivergence --> RegularizationLoss
    diagnormkldivergence --> RegularizationLoss
    mvnormkldivergence --> VariationalLoss
```

All functions include epsilon parameters for numerical stability and support both CPU and GPU arrays.

Sources: [src/ReinforcementLearningCore/src/utils/distributions.jl:1-140]()

### Key Distribution Functions

| Function | Purpose | Input Dimensions |
|----------|---------|------------------|
| `normlogpdf(μ, σ, x)` | Univariate normal log-pdf | Scalars or same-shaped arrays |
| `diagnormlogpdf(μ, σ, x)` | Diagonal multivariate log-pdf | Vectors, matrices, or 3D arrays |
| `mvnormlogpdf(μ, L, x)` | Full multivariate log-pdf | Mean vector, Cholesky L, samples |

The multivariate functions support batch computation across the last dimension and handle both 2D (matrix) and 3D (batched) inputs.

Sources: [src/ReinforcementLearningCore/src/utils/distributions.jl:12-66]()

## Core Utility Functions

### Reward Processing

#### discount_rewards Function

The `discount_rewards` function computes discounted cumulative rewards with support for terminal states:

```mermaid
graph LR
    subgraph "Discount Rewards Computation"
        Rewards["rewards::Vector"]
        Terminal["terminal::Vector{Bool}"]
        Gamma["γ::Float32"]
        Init["init::Float32"]
        
        Process["Backward Pass<br/>R[i] = r[i] + γ*R[i+1]*(!terminal[i])"]
        
        Output["Discounted Returns"]
    end
    
    Rewards --> Process
    Terminal --> Process
    Gamma --> Process
    Init --> Process
    Process --> Output
```

Supports both 1D and 2D arrays with dimension specification (`dims=1` or `dims=2`).

Sources: [src/ReinforcementLearningCore/src/utils/basic.jl:124-235]()

#### generalized_advantage_estimation Function

Implements GAE-λ for policy gradient algorithms:

```julia
# GAE formula: A[i] = δ[i] + (γλ)δ[i+1] + (γλ)²δ[i+2] + ...
# where δ[i] = r[i] + γV[i+1] - V[i]
```

The function processes rewards and value estimates to compute advantage estimates with configurable discount factor `γ` and GAE parameter `λ`.

Sources: [src/ReinforcementLearningCore/src/utils/basic.jl:334-417]()

### Gradient Utilities

#### Gradient Clipping

| Function | Purpose |
|----------|---------|
| `global_norm(gs, ps)` | Compute L2 norm of gradients |
| `clip_by_global_norm!(gs, ps, clip_norm)` | Clip gradients by global norm |

These functions help stabilize training by preventing gradient explosion.

Sources: [src/ReinforcementLearningCore/src/utils/basic.jl:19-29]()

### Array Operations

#### Utility Functions

| Function | Purpose | Use Case |
|----------|---------|----------|
| `find_all_max(x, mask)` | Find all maximum values | Action selection with masking |
| `flatten_batch(x)` | Merge last two dimensions | Batch processing |
| `orthogonal(dims...)` | Generate orthogonal matrices | Weight initialization |

The `find_all_max` function supports GPU arrays and optional boolean masking for valid action selection.

Sources: [src/ReinforcementLearningCore/src/utils/basic.jl:91-121]()

## GPU Support and Extensions

### Device Management

The neural network components integrate with Flux.jl's device management system:

- Support for `gpu()` and `cpu()` transfers
- CUDA-compatible random number generation
- Scalar indexing safety with `CUDA.allowscalar(false)`

### Testing Framework

The test suite validates GPU compatibility across all network types:

```mermaid
graph TB
    subgraph "GPU Testing Strategy"
        CPUTest["CPU Reference Tests"]
        CUDATest["CUDA Compatibility Tests"]
        GradientTest["Gradient Consistency Tests"]
        
        Components["Network Components"]
        
        CPUTest --> Components
        CUDATest --> Components  
        GradientTest --> Components
    end
    
    subgraph "Test Coverage"
        ForwardPass["Forward Pass"]
        BackwardPass["Backward Pass"]
        Sampling["Action Sampling"]
        LogProb["Log Probability"]
    end
    
    Components --> ForwardPass
    Components --> BackwardPass
    Components --> Sampling
    Components --> LogProb
```

The tests ensure that sampling and log probability computations produce identical gradients whether computed separately or together.

Sources: [src/ReinforcementLearningCore/test/utils/networks.jl:1-387]()

### Random Number Generation

All networks support both CPU and GPU random number generators:

- Default: `Random.default_rng()`  
- CUDA: `CUDA.CURAND.RNG()`
- Custom RNG support for reproducibility

The `ignore_derivatives()` wrapper ensures sampling operations don't interfere with gradient computation.

Sources: [src/ReinforcementLearningCore/src/utils/networks.jl:69-70](), [src/ReinforcementLearningCore/test/utils/networks.jl:120]()

---

# Page: Network Components

# Network Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/homepage/blog/an_introduction_to_reinforcement_learning_jl_design_implementations_thoughts/index.md](docs/homepage/blog/an_introduction_to_reinforcement_learning_jl_design_implementations_thoughts/index.md)
- [docs/src/How_to_implement_a_new_algorithm.md](docs/src/How_to_implement_a_new_algorithm.md)
- [src/ReinforcementLearningCore/src/core/stages.jl](src/ReinforcementLearningCore/src/core/stages.jl)
- [src/ReinforcementLearningCore/src/show.jl](src/ReinforcementLearningCore/src/show.jl)
- [src/ReinforcementLearningCore/src/utils/basic.jl](src/ReinforcementLearningCore/src/utils/basic.jl)
- [src/ReinforcementLearningCore/src/utils/distributions.jl](src/ReinforcementLearningCore/src/utils/distributions.jl)
- [src/ReinforcementLearningCore/src/utils/networks.jl](src/ReinforcementLearningCore/src/utils/networks.jl)
- [src/ReinforcementLearningCore/test/utils/networks.jl](src/ReinforcementLearningCore/test/utils/networks.jl)

</details>



This document covers the neural network components and utilities provided by ReinforcementLearning.jl for building deep reinforcement learning algorithms. These components are designed to work seamlessly with Flux.jl and provide GPU-compatible implementations of common network architectures used in RL.

For information about policy structures that use these networks, see [Policies and Learning](#5). For utility functions like reward discounting, see [Utility Functions](#6.2).

## Overview

The network components in ReinforcementLearning.jl provide pre-built architectures for common RL use cases, particularly for handling different action spaces and value function approximation. All components are implemented with GPU compatibility and automatic differentiation support through Flux.jl.

## Core Network Types

### ActorCritic Architecture

The `ActorCritic` struct combines separate networks for policy (actor) and value estimation (critic):

```mermaid
graph TB
    subgraph "ActorCritic Structure"
        AC["ActorCritic"]
        Actor["actor::A"]
        Critic["critic::C"]
    end
    
    subgraph "Usage Pattern"
        State["State Input"]
        AC2["ActorCritic Network"]
        PolicyOut["Policy Logits/Actions"]
        ValueOut["State Value"]
    end
    
    AC --> Actor
    AC --> Critic
    
    State --> AC2
    AC2 --> PolicyOut
    AC2 --> ValueOut
```

**ActorCritic Network Architecture**

Sources: [src/ReinforcementLearningCore/src/utils/networks.jl:11-21]()

The actor component must return logits (without softmax activation), while the critic returns scalar state values. This separation is fundamental to actor-critic algorithms like A2C and PPO.

### DuelingNetwork Architecture

`DuelingNetwork` implements the dueling architecture for Q-value estimation:

```mermaid
graph TB
    subgraph "DuelingNetwork Components"
        DN["DuelingNetwork"]
        Base["base::B"]
        Val["val::V"] 
        Adv["adv::A"]
    end
    
    subgraph "Forward Pass"
        Input["State Input"]
        BaseOut["Base Features"]
        ValOut["State Value (size=1)"]
        AdvOut["Advantage Values (size=actions)"]
        QOut["Q-Values = V + A - mean(A)"]
    end
    
    DN --> Base
    DN --> Val
    DN --> Adv
    
    Input --> BaseOut
    BaseOut --> ValOut
    BaseOut --> AdvOut
    ValOut --> QOut
    AdvOut --> QOut
```

**Dueling Network Forward Pass**

Sources: [src/ReinforcementLearningCore/src/utils/networks.jl:505-522]()

The dueling architecture separates state value estimation from action advantage estimation, which can improve learning stability in value-based methods.

## Distribution Networks

### GaussianNetwork for Continuous Actions

`GaussianNetwork` outputs parameters for Gaussian distributions, commonly used in continuous control:

```mermaid
graph LR
    subgraph "GaussianNetwork Structure"
        GN["GaussianNetwork"]
        Pre["pre::P"]
        Mu["μ::U"]
        Sigma["σ::S"]
        MinSigma["min_σ::Float32"]
        MaxSigma["max_σ::Float32"]
        Squash["squash::F"]
    end
    
    subgraph "Forward Modes"
        StateIn["State Input"]
        PreOut["Shared Features"]
        MuOut["Mean μ"]
        SigmaOut["Std σ (clamped)"]
        SampleOut["Sampled Actions"]
        LogProbOut["Log Probabilities"]
    end
    
    GN --> Pre
    GN --> Mu  
    GN --> Sigma
    GN --> MinSigma
    GN --> MaxSigma
    GN --> Squash
    
    StateIn --> PreOut
    PreOut --> MuOut
    PreOut --> SigmaOut
    MuOut --> SampleOut
    SigmaOut --> SampleOut
    SampleOut --> LogProbOut
```

**GaussianNetwork Architecture and Data Flow**

Sources: [src/ReinforcementLearningCore/src/utils/networks.jl:28-116]()

The network supports multiple operation modes controlled by keyword arguments:
- `is_sampling=false`: Returns μ and σ parameters
- `is_sampling=true`: Returns sampled actions  
- `is_return_log_prob=true`: Additionally returns log probabilities

### CovGaussianNetwork for Multivariate Distributions

`CovGaussianNetwork` handles full covariance matrices for multivariate Gaussian distributions:

| Component | Purpose | Output Dimensions |
|-----------|---------|-------------------|
| `pre` | Shared feature extraction | Variable |
| `μ` | Mean vector network | `(action_size, 1, batch)` |
| `Σ` | Cholesky vector network | `(action_size*(action_size+1)/2, 1, batch)` |

Sources: [src/ReinforcementLearningCore/src/utils/networks.jl:209-343]()

The `Σ` network outputs a flattened vector representing the upper triangular Cholesky decomposition, which is reconstructed into the lower triangular matrix `L` where `Σ = L*L'`.

### CategoricalNetwork for Discrete Actions

`CategoricalNetwork` wraps models for discrete action spaces with support for action masking:

```mermaid
graph TB
    subgraph "CategoricalNetwork Flow"
        CN["CategoricalNetwork"]
        Model["model::P"]
        
        Input["State Input"]
        Logits["Action Logits"]
        Mask["Optional Action Mask"]
        MaskedLogits["Masked Logits (-Inf for invalid)"]
        Sample["Sampled Actions (OneHot)"]
    end
    
    CN --> Model
    Input --> Model
    Model --> Logits
    Logits --> MaskedLogits
    Mask --> MaskedLogits
    MaskedLogits --> Sample
```

**CategoricalNetwork with Action Masking**

Sources: [src/ReinforcementLearningCore/src/utils/networks.jl:387-497]()

Action masking is crucial for environments with invalid actions, setting logits to `-Inf` for masked actions to ensure zero probability.

## Specialized Network Components

### PerturbationNetwork

`PerturbationNetwork` adds bounded noise to actions for exploration:

```mermaid
graph LR
    PN["PerturbationNetwork"] --> Base["base::N"]
    PN --> Phi["ϕ::Float32"]
    
    StateAction["concat(state, action)"] --> Base
    Base --> Noise["tanh(base_output)"]
    Noise --> Scaled["ϕ * noise"]
    Scaled --> Final["clamp(action + scaled, -1, 1)"]
```

**PerturbationNetwork Processing Pipeline**

Sources: [src/ReinforcementLearningCore/src/utils/networks.jl:528-555]()

### VAE (Variational Auto-Encoder)

The `VAE` component supports behavior cloning and offline RL applications:

| Method | Purpose | Returns |
|--------|---------|---------|
| `vae(state, action)` | Encode and reconstruct | `(reconstructed, μ, σ)` |
| `decode(vae, state, z)` | Decode latent to action | `action` |
| `vae_loss(vae, state, action)` | Compute VAE loss | `(recon_loss, kl_loss)` |

Sources: [src/ReinforcementLearningCore/src/utils/networks.jl:561-605]()

## GPU Support and Device Management

All network components support GPU acceleration through Flux.jl's device management:

```mermaid
graph TB
    subgraph "Device Support"
        CPU["CPU Implementation"]
        GPU["GPU Implementation"] 
        DeviceFunc["send_to_device()"]
        RNG["Device-specific RNG"]
    end
    
    subgraph "Testing Framework"
        CPUTest["CPU Tests"]
        CUDATest["CUDA Tests (if available)"]
        ScalarCheck["CUDA.allowscalar(false)"]
    end
    
    CPU --> DeviceFunc
    GPU --> DeviceFunc
    DeviceFunc --> RNG
    
    CPUTest --> ScalarCheck
    CUDATest --> ScalarCheck
```

**GPU Compatibility Architecture**

Sources: [src/ReinforcementLearningCore/test/utils/networks.jl:112-170]()

GPU compatibility is thoroughly tested with `CUDA.allowscalar(false)` to ensure efficient GPU operations without scalar indexing.

## Integration with Distribution Utilities

The network components work closely with distribution utility functions for computing log probabilities:

| Function | Purpose | Used By |
|----------|---------|---------|
| `diagnormlogpdf()` | Diagonal Gaussian log-pdf | `GaussianNetwork` |
| `mvnormlogpdf()` | Multivariate Gaussian log-pdf | `CovGaussianNetwork` |
| `normlogpdf()` | Univariate Gaussian log-pdf | Utility computations |

Sources: [src/ReinforcementLearningCore/src/utils/distributions.jl:1-140]()

These utilities provide GPU-compatible and automatically differentiable implementations that avoid the overhead of `Distributions.jl` structs during training.

## Usage Patterns

Network components are typically used within policy implementations:

```mermaid
graph TB
    subgraph "Policy Integration"
        Policy["AbstractPolicy"]
        Learner["AbstractLearner"] 
        Network["Network Component"]
        Approximator["Approximator"]
    end
    
    subgraph "Training Loop"
        State["Environment State"]
        Forward["Forward Pass"]
        Action["Action Selection"]
        Loss["Loss Computation"]
        Backward["Backward Pass"]
        Update["Parameter Update"]
    end
    
    Policy --> Learner
    Learner --> Approximator
    Approximator --> Network
    
    State --> Forward
    Forward --> Action
    Action --> Loss
    Loss --> Backward
    Backward --> Update
```

**Network Components in RL Training Loop**

Sources: [src/ReinforcementLearningCore/src/utils/networks.jl:1-606](), [src/ReinforcementLearningCore/test/utils/networks.jl:1-387]()

The modular design allows easy composition of different network architectures while maintaining compatibility with the broader ReinforcementLearning.jl ecosystem.

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ReinforcementLearningCore/src/utils/utils.jl](src/ReinforcementLearningCore/src/utils/utils.jl)
- [src/ReinforcementLearningCore/test/utils/base.jl](src/ReinforcementLearningCore/test/utils/base.jl)
- [src/ReinforcementLearningCore/test/utils/utils.jl](src/ReinforcementLearningCore/test/utils/utils.jl)

</details>



This page documents the core utility functions provided by ReinforcementLearning.jl that support mathematical computations, array manipulation, and algorithmic operations commonly used in reinforcement learning. These functions are primarily located in the utils module and provide foundational operations for reward processing, advantage estimation, and tensor manipulation.

For neural network-specific utilities, see [Network Components](#6.1). For GPU-related utilities and framework extensions, see [GPU Support and Extensions](#6.3).

## Overview

The utility functions in ReinforcementLearning.jl fall into several categories:

- **Reward Processing**: Functions for computing discounted rewards and cumulative returns
- **Advantage Estimation**: Implementation of Generalized Advantage Estimation (GAE)
- **Array Operations**: Utilities for tensor manipulation and batch processing
- **Mathematical Helpers**: Functions for finding extrema and statistical operations

## Core Mathematical Functions

### Discount Rewards Computation

The framework provides two main functions for computing discounted rewards:

```mermaid
graph TD
    subgraph "Reward Processing Pipeline"
        R["Raw Rewards<br/>r₁, r₂, ..., rₙ"]
        DR["discount_rewards()"]
        DRR["discount_rewards_reduced()"]
        G["Discounted Returns<br/>G₁, G₂, ..., Gₙ"]
        GR["Reduced Return<br/>G₁"]
    end
    
    subgraph "Parameters"
        Gamma["γ (discount factor)"]
        Init["init (bootstrap value)"]
        Term["terminal (episode boundaries)"]
        Dims["dims (batch dimension)"]
    end
    
    R --> DR
    R --> DRR
    DR --> G
    DRR --> GR
    
    Gamma --> DR
    Gamma --> DRR
    Init --> DR
    Init --> DRR
    Term --> DR
    Term --> DRR
    Dims --> DR
    Dims --> DRR
```

The `discount_rewards` function computes the full sequence of discounted returns, while `discount_rewards_reduced` computes only the first discounted return value. Both functions support:

- **Bootstrap initialization**: Starting with a bootstrap value for incomplete episodes
- **Terminal handling**: Proper boundary handling for episode terminations
- **Batch processing**: Support for 2D reward tensors with configurable dimensions
- **Type stability**: Maintains input type precision throughout computation

### Generalized Advantage Estimation

```mermaid
graph LR
    subgraph "GAE Computation Flow"
        R["Rewards<br/>r₁, r₂, ..., rₙ"]
        V["Value Estimates<br/>V₁, V₂, ..., Vₙ₊₁"]
        TD["TD Errors<br/>δₜ = rₜ + γVₜ₊₁ - Vₜ"]
        GAE["generalized_advantage_estimation()"]
        A["Advantages<br/>Âₜ^(γ,λ)"]
    end
    
    subgraph "Parameters"
        Gamma["γ (discount factor)"]
        Lambda["λ (GAE parameter)"]
        Terminal["terminal (boundaries)"]
    end
    
    R --> TD
    V --> TD
    TD --> GAE
    GAE --> A
    
    Gamma --> GAE
    Lambda --> GAE
    Terminal --> GAE
```

The `generalized_advantage_estimation` function implements the GAE algorithm, which provides a balance between bias and variance in advantage estimation by using an exponentially-weighted average of n-step advantages.

Sources: [src/ReinforcementLearningCore/test/utils/base.jl:104-152]()

## Array Manipulation Functions

### Maximum Value Finding

```mermaid
graph TD
    subgraph "find_all_max Function"
        Input["Input Array<br/>values"]
        Mask["Optional Mask<br/>valid indices"]
        FAM["find_all_max()"]
        MaxVal["Maximum Value"]
        Indices["All Maximum Indices"]
    end
    
    Input --> FAM
    Mask --> FAM
    FAM --> MaxVal
    FAM --> Indices
    
    subgraph "Use Cases"
        QValues["Q-Value Arrays"]
        ActionSelection["Action Selection"]
        PolicyEval["Policy Evaluation"]
    end
    
    MaxVal --> ActionSelection
    Indices --> ActionSelection
```

The `find_all_max` function returns both the maximum value and all indices where this maximum occurs, supporting optional masking for valid actions or states.

### Batch Flattening

The `flatten_batch` function reshapes tensors to flatten batch dimensions while preserving the feature dimensions, commonly used in neural network processing pipelines.

Sources: [src/ReinforcementLearningCore/test/utils/base.jl:16-20](), [src/ReinforcementLearningCore/test/utils/base.jl:2-14]()

## Function Specifications

### discount_rewards

| Parameter | Type | Description |
|-----------|------|-------------|
| `reward` | Array | Reward sequence(s) |
| `γ` | Number | Discount factor (0 ≤ γ ≤ 1) |
| `init` | Number | Bootstrap value (optional) |
| `terminal` | Bool Array | Episode boundaries (optional) |
| `dims` | Integer | Batch dimension for 2D inputs |

**Returns**: Array of discounted cumulative rewards

**Key Features**:
- Supports 1D and 2D reward arrays
- Handles episode boundaries with terminal flags
- Type-stable implementation
- Bootstrap value initialization

### generalized_advantage_estimation

| Parameter | Type | Description |
|-----------|------|-------------|
| `reward` | Array | Reward sequence(s) |
| `values` | Array | Value function estimates |
| `γ` | Number | Discount factor |
| `λ` | Number | GAE parameter (0 ≤ λ ≤ 1) |
| `terminal` | Bool Array | Episode boundaries (optional) |
| `dims` | Integer | Batch dimension for 2D inputs |

**Returns**: Array of advantage estimates

**Mathematical Formula**:
```
Âₜ^(γ,λ) = Σₗ₌₀^∞ (γλ)ˡ δₜ₊ₗ
where δₜ = rₜ + γVₜ₊₁ - Vₜ
```

### find_all_max

| Parameter | Type | Description |
|-----------|------|-------------|
| `values` | Array | Input values |
| `mask` | Bool Array | Valid indices mask (optional) |

**Returns**: Tuple of (maximum_value, indices_array)

Sources: [src/ReinforcementLearningCore/test/utils/base.jl:22-102](), [src/ReinforcementLearningCore/test/utils/base.jl:104-152]()

## Integration with Framework Components

```mermaid
graph TB
    subgraph "Policy Learning Pipeline"
        Env["Environment<br/>rewards, states"]
        Agent["Agent<br/>actions, values"]
        Utils["Utility Functions"]
        Update["Policy Update"]
    end
    
    subgraph "Utility Functions Usage"
        DR["discount_rewards<br/>→ target values"]
        GAE["generalized_advantage_estimation<br/>→ policy gradients"]
        FAM["find_all_max<br/>→ action selection"]
        FB["flatten_batch<br/>→ network input"]
    end
    
    Env --> DR
    Agent --> GAE
    Agent --> FAM
    Agent --> FB
    
    DR --> Update
    GAE --> Update
    FAM --> Agent
    FB --> Agent
    
    subgraph "Core Algorithms"
        AC["Actor-Critic"]
        PPO["PPO"]
        DQN["DQN"]
    end
    
    GAE --> AC
    GAE --> PPO
    DR --> DQN
    FAM --> DQN
```

These utility functions are fundamental building blocks used throughout the framework:

- **Actor-Critic algorithms** rely heavily on `generalized_advantage_estimation` for computing advantages
- **Value-based methods** use `discount_rewards` for target value computation
- **Policy networks** use `find_all_max` for action selection and exploration
- **Neural network processing** uses `flatten_batch` for tensor reshaping

The functions are designed to be composable and efficient, supporting both single-episode and batch processing scenarios common in modern RL implementations.

Sources: [src/ReinforcementLearningCore/src/utils/utils.jl:1-5](), [src/ReinforcementLearningCore/test/utils/utils.jl:1-5]()

---

# Page: GPU Support and Extensions

# GPU Support and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ReinforcementLearningCore/src/utils/utils.jl](src/ReinforcementLearningCore/src/utils/utils.jl)
- [src/ReinforcementLearningCore/test/utils/utils.jl](src/ReinforcementLearningCore/test/utils/utils.jl)

</details>



This document covers GPU acceleration support, device management, and framework extensions in ReinforcementLearning.jl. It explains how the framework leverages Julia's GPU ecosystem for neural network computations and how various extensions integrate with the core architecture.

For information about neural network components that benefit from GPU acceleration, see [Network Components](#6.1). For core utility functions used in GPU computations, see [Utility Functions](#6.2).

## Purpose and Scope

ReinforcementLearning.jl provides GPU support primarily through its integration with Flux.jl and the broader Julia GPU ecosystem. The framework is designed to be device-agnostic, allowing users to seamlessly move between CPU and GPU execution for neural network-based policies and value functions. Extensions enable integration with specialized libraries and frameworks while maintaining the core abstraction interfaces.

## GPU Device Management

The framework leverages Julia's device abstraction to handle GPU operations transparently. Device management occurs primarily at the neural network approximator level, where models and data can be moved between CPU and GPU as needed.

### Device Abstraction Architecture

```mermaid
graph TB
    subgraph "Device Management Layer"
        DeviceAbstraction["Device Abstraction"]
        CPUDevice["CPU Device"]
        CUDADevice["CUDA Device"]
        MetalDevice["Metal Device"] 
    end
    
    subgraph "Neural Network Components"
        FluxApproximator["FluxApproximator"]
        NeuralNetworks["Neural Network Models"]
        Optimizers["Flux Optimizers"]
    end
    
    subgraph "Policy Layer"
        QBasedPolicy["QBasedPolicy"]
        Agent["Agent"]
        Learners["AbstractLearner implementations"]
    end
    
    subgraph "Data Management"
        Trajectory["Trajectory buffers"]
        ExperienceReplay["Experience replay"]
        BatchData["Batch processing"]
    end
    
    DeviceAbstraction --> CPUDevice
    DeviceAbstraction --> CUDADevice  
    DeviceAbstraction --> MetalDevice
    
    FluxApproximator --> DeviceAbstraction
    NeuralNetworks --> FluxApproximator
    Optimizers --> FluxApproximator
    
    QBasedPolicy --> FluxApproximator
    Agent --> QBasedPolicy
    Learners --> FluxApproximator
    
    Trajectory --> BatchData
    ExperienceReplay --> BatchData
    BatchData --> DeviceAbstraction
```

Sources: [src/ReinforcementLearningCore/src/utils/utils.jl:1-5]()

## Neural Network GPU Integration

Neural network components in the framework are built on Flux.jl, which provides automatic GPU support through device abstractions. The `FluxApproximator` serves as the primary interface for GPU-accelerated neural networks.

### FluxApproximator GPU Support

```mermaid
graph LR
    subgraph "FluxApproximator Components"
        Model["Flux.Chain model"]
        Optimizer["Flux optimizer"]
        Device["Device specification"]
    end
    
    subgraph "GPU Operations"
        Forward["Forward pass"]
        Backward["Gradient computation"] 
        Update["Parameter update"]
        DataTransfer["Data transfer"]
    end
    
    subgraph "Network Architectures"
        GaussianNetwork["GaussianNetwork"]
        CategoricalNetwork["CategoricalNetwork"] 
        ActorCritic["ActorCritic"]
        CustomNetworks["Custom architectures"]
    end
    
    Model --> Forward
    Model --> Backward
    Optimizer --> Update
    Device --> DataTransfer
    
    Forward --> GaussianNetwork
    Forward --> CategoricalNetwork
    Forward --> ActorCritic
    Forward --> CustomNetworks
    
    DataTransfer --> Forward
    Backward --> Update
```

The framework automatically handles device placement for:
- Model parameters and buffers
- Input state tensors
- Target value computations
- Gradient calculations

Sources: [src/ReinforcementLearningCore/src/utils/utils.jl:4]()

## Framework Extensions

ReinforcementLearning.jl supports various extensions that enhance functionality while maintaining compatibility with the core interfaces. These extensions include specialized environments, additional algorithms, and performance optimizations.

### Extension Architecture

```mermaid
graph TB
    subgraph "Core Framework" 
        RLBase["ReinforcementLearningBase"]
        RLCore["ReinforcementLearningCore"]
        AbstractInterfaces["Abstract interfaces"]
    end
    
    subgraph "GPU Extensions"
        CUDAExt["CUDA.jl integration"]
        FluxExt["Flux.jl integration"] 
        MLUtilsExt["MLUtils.jl support"]
    end
    
    subgraph "Algorithm Extensions"
        RLZoo["ReinforcementLearningZoo"]
        RLFarm["ReinforcementLearningFarm"]
        CustomAlgorithms["Custom implementations"]
    end
    
    subgraph "Environment Extensions"
        AtariExt["ArcadeLearningEnvironment"]
        GymExt["OpenAI Gym via PyCall"]
        PettingZooExt["PettingZoo environments"]
        OpenSpielExt["OpenSpiel integration"]
    end
    
    subgraph "Utility Extensions"
        DistributionsExt["Distributions.jl"]
        StatsBaseExt["StatsBase.jl"]
        NetworkUtils["Network utilities"]
    end
    
    RLBase --> AbstractInterfaces
    RLCore --> RLBase
    
    CUDAExt --> RLCore
    FluxExt --> RLCore
    MLUtilsExt --> RLCore
    
    RLZoo --> RLCore
    RLFarm --> RLCore
    CustomAlgorithms --> AbstractInterfaces
    
    AtariExt --> RLCore
    GymExt --> RLCore
    PettingZooExt --> RLCore
    OpenSpielExt --> RLCore
    
    DistributionsExt --> RLCore
    StatsBaseExt --> RLCore
    NetworkUtils --> RLCore
```

Sources: [src/ReinforcementLearningCore/src/utils/utils.jl:1-5](), [src/ReinforcementLearningCore/test/utils/utils.jl:1-5]()

## GPU Performance Optimization

The framework implements several strategies to optimize GPU performance for reinforcement learning workloads:

### Memory Management Strategies

| Strategy | Description | Implementation |
|----------|-------------|----------------|
| **Batch Processing** | Process multiple experiences simultaneously | Experience replay buffers |
| **Memory Pooling** | Reuse GPU memory allocations | Trajectory circular buffers |
| **Asynchronous Transfer** | Overlap CPU-GPU data movement | Background data loading |
| **Mixed Precision** | Use Float16 for forward passes | Flux.jl mixed precision |

### Computation Optimization

```mermaid
graph LR
    subgraph "CPU Operations"
        EnvStep["Environment stepping"]
        DataPrep["Data preprocessing"]
        Logging["Metrics logging"]
    end
    
    subgraph "GPU Operations"  
        Forward["Neural network forward"]
        Backward["Gradient computation"]
        Update["Parameter updates"]
        BatchOps["Batch operations"]
    end
    
    subgraph "Synchronization Points"
        ActionSelection["Action selection"]
        TargetUpdate["Target network update"]
        ModelSave["Model checkpointing"]
    end
    
    EnvStep --> DataPrep
    DataPrep --> Forward
    Forward --> ActionSelection
    ActionSelection --> EnvStep
    
    Forward --> Backward
    Backward --> Update
    Update --> BatchOps
    
    Update --> TargetUpdate
    BatchOps --> ModelSave
```

Sources: [src/ReinforcementLearningCore/src/utils/utils.jl:2-4]()

## Extension Development

Creating extensions for ReinforcementLearning.jl involves implementing the core abstract interfaces while adding specialized functionality. Extensions typically follow the pattern of extending base types and providing additional methods.

### Extension Pattern

```mermaid
graph TB
    subgraph "Base Interfaces"
        AbstractPolicy["AbstractPolicy"]
        AbstractEnv["AbstractEnv"]
        AbstractLearner["AbstractLearner"]
        AbstractHook["AbstractHook"]
    end
    
    subgraph "Extension Implementation"
        CustomPolicy["Custom policy type"]
        ExtensionMethods["Extension-specific methods"]
        Integration["Framework integration"]
    end
    
    subgraph "Extension Features"
        GPUSupport["GPU acceleration"]
        SpecializedAlgorithms["Specialized algorithms"]
        ExternalLibs["External library bindings"]
        Performance["Performance optimizations"]
    end
    
    AbstractPolicy --> CustomPolicy
    AbstractLearner --> CustomPolicy
    CustomPolicy --> ExtensionMethods
    ExtensionMethods --> Integration
    
    Integration --> GPUSupport
    Integration --> SpecializedAlgorithms
    Integration --> ExternalLibs
    Integration --> Performance
```

Extensions maintain compatibility by:
- Implementing required abstract methods
- Following the experiment framework lifecycle
- Supporting the hook system for monitoring
- Preserving device abstractions for GPU support

Sources: [src/ReinforcementLearningCore/src/utils/utils.jl:1-5](), [src/ReinforcementLearningCore/test/utils/utils.jl:1-5]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/pipeline.yml](.buildkite/pipeline.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [Project.toml](Project.toml)
- [docs/Project.toml](docs/Project.toml)
- [docs/homepage/Project.toml](docs/homepage/Project.toml)
- [docs/homepage/_layout/foot.html](docs/homepage/_layout/foot.html)
- [docs/homepage/_layout/nav.html](docs/homepage/_layout/nav.html)
- [docs/make.jl](docs/make.jl)
- [src/ReinforcementLearningBase/Project.toml](src/ReinforcementLearningBase/Project.toml)
- [src/ReinforcementLearningFarm/Project.toml](src/ReinforcementLearningFarm/Project.toml)
- [src/ReinforcementLearningFarm/src/ReinforcementLearningFarm.jl](src/ReinforcementLearningFarm/src/ReinforcementLearningFarm.jl)
- [src/ReinforcementLearningFarm/src/algorithms/explorers/epsilon_speedy_explorer.jl](src/ReinforcementLearningFarm/src/algorithms/explorers/epsilon_speedy_explorer.jl)
- [src/ReinforcementLearningFarm/src/hooks/total_reward_per_last_n_episodes.jl](src/ReinforcementLearningFarm/src/hooks/total_reward_per_last_n_episodes.jl)
- [src/ReinforcementLearningFarm/test/runtests.jl](src/ReinforcementLearningFarm/test/runtests.jl)

</details>



This document covers the development infrastructure, testing framework, and CI/CD pipeline for ReinforcementLearning.jl. It provides technical details about how the codebase is tested, documented, and deployed across its modular package architecture.

For information about implementing custom environments and algorithms, see [Creating Custom Environments](#4.4) and [How to implement a new algorithm](#5). For details about the overall package architecture, see [Package Architecture](#1.1).

## Testing Framework Architecture

The ReinforcementLearning.jl ecosystem employs a comprehensive testing strategy that mirrors its modular package structure. Each subpackage maintains its own test suite while supporting integration testing across the entire ecosystem.

### Package-Level Testing Structure

```mermaid
graph TB
    subgraph "Testing Infrastructure"
        RLBase_Tests["ReinforcementLearningBase Tests<br/>src/ReinforcementLearningBase/test/"]
        RLCore_Tests["ReinforcementLearningCore Tests<br/>src/ReinforcementLearningCore/test/"]
        RLEnvs_Tests["ReinforcementLearningEnvironments Tests<br/>src/ReinforcementLearningEnvironments/test/"]
        RLFarm_Tests["ReinforcementLearningFarm Tests<br/>src/ReinforcementLearningFarm/test/"]
    end
    
    subgraph "Test Dependencies"
        Test_Module["Test.jl<br/>Standard Library"]
        POMDPs_Test["POMDPs.jl<br/>POMDP Integration Tests"]
        CUDA_Test["CUDA.jl<br/>GPU Testing"]
        Metal_Test["Metal.jl<br/>Apple GPU Testing"]
    end
    
    subgraph "GPU Testing Setup"
        Preferences["Preferences.jl<br/>GPU Backend Selection"]
        RLFarm_GPU["RLFarm GPU Tests<br/>runtests.jl:4-12"]
    end
    
    subgraph "Test Utilities"
        Hook_Tests["Hook Testing<br/>hooks/hooks.jl"]
        Algorithm_Tests["Algorithm Testing<br/>algorithms/algorithms.jl"]
        Environment_Tests["Environment Testing<br/>Built-in Validators"]
    end
    
    RLBase_Tests --> Test_Module
    RLBase_Tests --> POMDPs_Test
    RLCore_Tests --> Test_Module
    RLEnvs_Tests --> Test_Module
    RLFarm_Tests --> Test_Module
    RLFarm_Tests --> CUDA_Test
    RLFarm_Tests --> Metal_Test
    RLFarm_Tests --> Preferences
    
    Preferences --> RLFarm_GPU
    RLFarm_GPU --> Hook_Tests
    RLFarm_GPU --> Algorithm_Tests
    
    style RLFarm_GPU fill:#f9f9f9
    style Preferences fill:#f0f0f0
```

The testing framework uses conditional GPU backend selection through the `Preferences.jl` system, as shown in [src/ReinforcementLearningFarm/test/runtests.jl:4-12](). On Apple systems, it configures Metal as the GPU backend, while other systems use CUDA.

### Test Hook Implementation

The framework includes specialized testing utilities for reinforcement learning components. For example, the `TotalRewardPerLastNEpisodes` hook demonstrates the testing pattern for RL-specific functionality:

```mermaid
graph LR
    subgraph "Hook Testing Pattern"
        TotalRewardHook["TotalRewardPerLastNEpisodes<br/>total_reward_per_last_n_episodes.jl:11"]
        CircularBuffer["CircularVectorBuffer<br/>:15"]
        StageHandlers["Stage Handlers<br/>:24-45"]
    end
    
    subgraph "Test Stages"
        PreEpisode["PreEpisodeStage<br/>:34"]
        PostAct["PostActStage<br/>:25"]
        PostEpisode["PostEpisodeStage<br/>:41"]
    end
    
    subgraph "Testing Interface"
        AbstractHook["AbstractHook<br/>Base Interface"]
        BaseOperators["Base.push!<br/>Base.getindex<br/>:20-21"]
    end
    
    TotalRewardHook --> CircularBuffer
    TotalRewardHook --> StageHandlers
    StageHandlers --> PreEpisode
    StageHandlers --> PostAct
    StageHandlers --> PostEpisode
    TotalRewardHook --> AbstractHook
    TotalRewardHook --> BaseOperators
```

**Sources:** [src/ReinforcementLearningFarm/src/hooks/total_reward_per_last_n_episodes.jl:1-46](), [src/ReinforcementLearningFarm/test/runtests.jl:1-22]()

## CI/CD Pipeline Architecture

The project uses a dual CI/CD approach with GitHub Actions for standard testing and Buildkite for GPU-accelerated testing.

### GitHub Actions Workflow

```mermaid
graph TB
    subgraph "Trigger Events"
        PR["Pull Request<br/>ci.yml:3-11"]
        Push["Push to main<br/>ci.yml:12-15"]
        Dispatch["Manual Dispatch<br/>ci.yml:16"]
    end
    
    subgraph "Test Jobs"
        RLBase_Job["test-RLBase<br/>ci.yml:18-58"]
        RLCore_Job["test-RLCore<br/>ci.yml:59-104"]
        RLFarm_Job["test-RLFarm<br/>ci.yml:105-151"]
        RLEnvs_Job["test-RLEnvs<br/>ci.yml:152-199"]
        Docs_Job["docs<br/>ci.yml:200-247"]
    end
    
    subgraph "Test Matrix"
        Julia1["Julia 1.x"]
        Ubuntu["ubuntu-latest"]
        MacOS["macOS-latest"]
        X64["x64 architecture"]
    end
    
    subgraph "Changed Files Detection"
        RLBase_Changes["RLBase Changes<br/>ci.yml:43-47"]
        RLCore_Changes["RLCore Changes<br/>ci.yml:84-89"]
        RLFarm_Changes["RLFarm Changes<br/>ci.yml:130-136"]
        RLEnvs_Changes["RLEnvs Changes<br/>ci.yml:177-184"]
    end
    
    subgraph "Coverage & Deploy"
        Coverage["codecov/codecov-action<br/>ci.yml:58"]
        GHPages["peaceiris/actions-gh-pages<br/>ci.yml:240-247"]
    end
    
    PR --> RLBase_Job
    PR --> RLCore_Job
    PR --> RLFarm_Job
    PR --> RLEnvs_Job
    Push --> Docs_Job
    
    RLBase_Job --> RLBase_Changes
    RLCore_Job --> RLCore_Changes
    RLFarm_Job --> RLFarm_Changes
    RLEnvs_Job --> RLEnvs_Changes
    
    RLBase_Job --> Julia1
    RLBase_Job --> Ubuntu
    RLBase_Job --> MacOS
    RLBase_Job --> X64
    
    RLBase_Job --> Coverage
    RLCore_Job --> Coverage
    RLFarm_Job --> Coverage
    RLEnvs_Job --> Coverage
    
    Docs_Job --> GHPages
```

The CI pipeline implements intelligent change detection using `tj-actions/changed-files@v42` to only run tests for modified packages. Each job sets up the complete development environment by developing all interdependent packages as shown in [.github/workflows/ci.yml:94-99]().

### Buildkite GPU Pipeline

```mermaid
graph LR
    subgraph "GPU Testing Pipeline"
        RLCore_GPU["RLCore GPU<br/>pipeline.yml:5-28"]
        RLFarm_GPU["RLFarm GPU<br/>pipeline.yml:29-60"]
    end
    
    subgraph "GPU Infrastructure"
        JuliaGPU_Queue["juliagpu Queue<br/>pipeline.yml:25"]
        CUDA_Wildcard["cuda: '*'<br/>pipeline.yml:26"]
        JuliaCI_Plugin["JuliaCI/julia#v1<br/>pipeline.yml:7"]
        Coverage_Plugin["JuliaCI/julia-coverage#v1<br/>pipeline.yml:33-35"]
    end
    
    subgraph "Test Conditions"
        SkipCondition["!~ /\\[skip tests\\]/<br/>pipeline.yml:27"]
        Timeout["60 minute timeout<br/>pipeline.yml:28"]
    end
    
    subgraph "Package Development"
        DevSetup["Pkg.develop Chain<br/>pipeline.yml:15-19"]
        TestExecution["Pkg.test with coverage<br/>pipeline.yml:22"]
    end
    
    RLCore_GPU --> JuliaGPU_Queue
    RLFarm_GPU --> JuliaGPU_Queue
    RLCore_GPU --> CUDA_Wildcard
    RLFarm_GPU --> CUDA_Wildcard
    
    RLCore_GPU --> JuliaCI_Plugin
    RLFarm_GPU --> Coverage_Plugin
    
    RLCore_GPU --> SkipCondition
    RLFarm_GPU --> SkipCondition
    RLCore_GPU --> Timeout
    RLFarm_GPU --> Timeout
    
    RLCore_GPU --> DevSetup
    RLFarm_GPU --> DevSetup
    DevSetup --> TestExecution
```

**Sources:** [.github/workflows/ci.yml:1-248](), [.buildkite/pipeline.yml:1-61]()

## Documentation System

The documentation system combines Documenter.jl for API documentation with Franklin.jl for the homepage, creating a comprehensive documentation experience.

### Documentation Build Process

```mermaid
graph TB
    subgraph "Documentation Sources"
        README["README.md<br/>Root README"]
        DocsSrc["docs/src/<br/>Manual Content"]
        Guides["docs/src/guides/<br/>How-to Guides"]
        API_Docs["Inline Docstrings<br/>Source Code"]
    end
    
    subgraph "Build Tools"
        Documenter["Documenter.jl<br/>make.jl:2"]
        Franklin["Franklin.jl<br/>Homepage Builder"]
        DemoCards["DemoCards.jl<br/>make.jl:4"]
        NodeJS["NodeJS.jl<br/>Syntax Highlighting"]
    end
    
    subgraph "Build Process"
        ReadmeTransform["README Transform<br/>make.jl:6-13"]
        MakeDocsCall["makedocs()<br/>make.jl:20-50"]
        FranklinBuild["Franklin Build<br/>ci.yml:211-226"]
        SiteAssembly["Site Assembly<br/>ci.yml:238"]
    end
    
    subgraph "Output"
        DocsHTML["docs/build/<br/>API Documentation"]
        HomepageHTML["homepage/__site/<br/>Franklin Site"]
        DeployedSite["JuliaReinforcementLearning.github.io<br/>Final Site"]
    end
    
    README --> ReadmeTransform
    DocsSrc --> MakeDocsCall
    Guides --> MakeDocsCall
    API_Docs --> MakeDocsCall
    
    ReadmeTransform --> MakeDocsCall
    Documenter --> MakeDocsCall
    DemoCards --> MakeDocsCall
    
    Franklin --> FranklinBuild
    NodeJS --> FranklinBuild
    
    MakeDocsCall --> DocsHTML
    FranklinBuild --> HomepageHTML
    DocsHTML --> SiteAssembly
    HomepageHTML --> SiteAssembly
    SiteAssembly --> DeployedSite
```

The documentation build process transforms the root README.md by replacing HTML comment markers as shown in [docs/make.jl:6-13](). The `makedocs()` function configuration includes all major packages in the ecosystem and enables link checking unless explicitly skipped.

### Documentation Structure

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `Documenter.jl` | API documentation generation | [docs/make.jl:20-50]() |
| `Franklin.jl` | Homepage static site generation | [docs/homepage/Project.toml]() |
| `DemoCards.jl` | Interactive examples and tutorials | [docs/make.jl:4]() |
| Navigation | Site navigation structure | [docs/homepage/_layout/nav.html:1-36]() |
| Assets | Custom CSS and favicon | [docs/make.jl:15-18]() |

**Sources:** [docs/make.jl:1-52](), [docs/Project.toml:1-29](), [docs/homepage/Project.toml:1-11](), [docs/homepage/_layout/nav.html:1-36]()

## Development Setup

The development environment setup follows Julia's standard package development practices with specific considerations for the modular architecture.

### Package Development Workflow

```mermaid
graph TB
    subgraph "Local Development"
        Clone["git clone<br/>Repository"]
        PkgDev["Pkg.develop<br/>Local Packages"]
        TestLocal["Pkg.test<br/>Individual Packages"]
    end
    
    subgraph "Package Dependencies"
        RLBase_Dev["Pkg.develop ReinforcementLearningBase<br/>ci.yml:53"]
        RLCore_Dev["Pkg.develop ReinforcementLearningCore<br/>ci.yml:96"]
        RLEnvs_Dev["Pkg.develop ReinforcementLearningEnvironments<br/>ci.yml:97"]
        Meta_Dev["Pkg.develop ReinforcementLearning<br/>ci.yml:98"]
        RLFarm_Dev["Pkg.develop ReinforcementLearningFarm<br/>ci.yml:99"]
    end
    
    subgraph "Version Compatibility"
        Julia16["Julia 1.6+<br/>Project.toml:17"]
        Base_Compat["RLBase 0.13<br/>Project.toml:14"]
        Core_Compat["RLCore 0.15<br/>Project.toml:15"]
        Envs_Compat["RLEnvs 0.9<br/>Project.toml:16"]
    end
    
    subgraph "Development Tools"
        Test_Framework["Test.jl<br/>Testing"]
        Coverage["julia-processcoverage<br/>Coverage Analysis"]
        GPU_Support["CUDA.jl/Metal.jl<br/>GPU Development"]
    end
    
    Clone --> PkgDev
    PkgDev --> RLBase_Dev
    RLBase_Dev --> RLCore_Dev
    RLCore_Dev --> RLEnvs_Dev
    RLEnvs_Dev --> Meta_Dev
    Meta_Dev --> RLFarm_Dev
    
    PkgDev --> Julia16
    Julia16 --> Base_Compat
    Base_Compat --> Core_Compat
    Core_Compat --> Envs_Compat
    
    TestLocal --> Test_Framework
    TestLocal --> Coverage
    TestLocal --> GPU_Support
```

### Project Configuration

The meta-package structure requires careful dependency management across the ecosystem. The root [Project.toml:1-24]() defines the core dependencies and compatibility constraints, while individual packages maintain their own dependencies in their respective `Project.toml` files.

Key development dependencies include:

| Package | Purpose | Version Constraint |
|---------|---------|-------------------|
| `ReinforcementLearningBase` | Core abstractions | `0.13` |
| `ReinforcementLearningCore` | Implementation framework | `0.15` |
| `ReinforcementLearningEnvironments` | Environment ecosystem | `0.9` |
| `Test.jl` | Testing framework | Standard library |
| `CUDA.jl`/`Metal.jl` | GPU support | Optional extras |

### GPU Development Environment

For GPU-accelerated development, the framework supports both CUDA and Metal backends through conditional configuration:

```mermaid
graph LR
    subgraph "GPU Backend Selection"
        Platform_Check["Sys.isapple()<br/>runtests.jl:4"]
        Metal_Config["Metal Backend<br/>runtests.jl:5-8"]
        CUDA_Config["CUDA Backend<br/>runtests.jl:10-12"]
    end
    
    subgraph "Configuration Tools"
        Preferences_Set["set_preferences!<br/>runtests.jl:6"]
        Flux_UUID["Flux GPU Backend<br/>runtests.jl:5"]
        CUDA_Settings["CUDA.allowscalar(false)<br/>runtests.jl:11"]
    end
    
    Platform_Check --> Metal_Config
    Platform_Check --> CUDA_Config
    Metal_Config --> Preferences_Set
    Metal_Config --> Flux_UUID
    CUDA_Config --> CUDA_Settings
```

**Sources:** [Project.toml:1-24](), [src/ReinforcementLearningBase/Project.toml:1-31](), [src/ReinforcementLearningFarm/Project.toml:1-32](), [src/ReinforcementLearningFarm/test/runtests.jl:1-22]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/pipeline.yml](.buildkite/pipeline.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [Project.toml](Project.toml)
- [src/ReinforcementLearningBase/Project.toml](src/ReinforcementLearningBase/Project.toml)
- [src/ReinforcementLearningFarm/Project.toml](src/ReinforcementLearningFarm/Project.toml)
- [src/ReinforcementLearningFarm/src/ReinforcementLearningFarm.jl](src/ReinforcementLearningFarm/src/ReinforcementLearningFarm.jl)
- [src/ReinforcementLearningFarm/src/algorithms/explorers/epsilon_speedy_explorer.jl](src/ReinforcementLearningFarm/src/algorithms/explorers/epsilon_speedy_explorer.jl)
- [src/ReinforcementLearningFarm/src/hooks/total_reward_per_last_n_episodes.jl](src/ReinforcementLearningFarm/src/hooks/total_reward_per_last_n_episodes.jl)
- [src/ReinforcementLearningFarm/test/runtests.jl](src/ReinforcementLearningFarm/test/runtests.jl)

</details>



This document describes the comprehensive testing infrastructure used in ReinforcementLearning.jl, including the CI/CD pipeline, package-specific test configurations, and utilities for testing custom environments and policies. The testing framework ensures code quality across the modular architecture while supporting both CPU and GPU testing scenarios.

For information about creating custom environments that work with this testing framework, see [Creating Custom Environments](#4.4). For details about the development setup process, see [Development Setup](#7.3).

## Testing Architecture Overview

The ReinforcementLearning.jl testing framework is designed around the modular package structure, with separate test suites for each core package and specialized testing for GPU backends.

```mermaid
graph TB
    subgraph "Test Orchestration"
        CI["CI Pipeline<br/>.github/workflows/ci.yml"]
        Buildkite["Buildkite Pipeline<br/>.buildkite/pipeline.yml"]
    end
    
    subgraph "Package Test Suites"
        RLBaseTest["RLBase Tests<br/>test-RLBase job"]
        RLCoreTest["RLCore Tests<br/>test-RLCore job"] 
        RLEnvsTest["RLEnvs Tests<br/>test-RLEnvs job"]
        RLFarmTest["RLFarm Tests<br/>test-RLFarm job"]
    end
    
    subgraph "Test Dependencies"
        TestPkg["Test.jl<br/>Built-in Test Framework"]
        POMDPs["POMDPs.jl<br/>POMDP Testing"]
        CUDA["CUDA.jl<br/>GPU Testing"]
        Metal["Metal.jl<br/>Apple GPU Testing"]
    end
    
    subgraph "Coverage & Reporting"
        JuliaCov["julia-processcoverage"]
        Codecov["codecov/codecov-action"]
    end
    
    subgraph "Test Triggers"
        FileChanges["tj-actions/changed-files"]
        Labels["Integration Test Labels"]
    end
    
    CI --> RLBaseTest
    CI --> RLCoreTest
    CI --> RLEnvsTest
    CI --> RLFarmTest
    
    Buildkite --> RLCoreTest
    Buildkite --> RLFarmTest
    
    RLBaseTest --> TestPkg
    RLBaseTest --> POMDPs
    
    RLCoreTest --> TestPkg
    RLEnvsTest --> TestPkg
    RLFarmTest --> TestPkg
    RLFarmTest --> CUDA
    RLFarmTest --> Metal
    
    RLBaseTest --> JuliaCov
    RLCoreTest --> JuliaCov
    RLEnvsTest --> JuliaCov
    RLFarmTest --> JuliaCov
    
    JuliaCov --> Codecov
    
    FileChanges --> CI
    Labels --> CI
```

Sources: [.github/workflows/ci.yml:1-248](), [.buildkite/pipeline.yml:1-61](), [src/ReinforcementLearningBase/Project.toml:24-30](), [src/ReinforcementLearningFarm/Project.toml:22-31]()

## CI/CD Pipeline Structure

The testing infrastructure uses a two-tier approach with GitHub Actions for standard testing and Buildkite for GPU-accelerated testing.

### GitHub Actions Workflow

The main CI pipeline runs on multiple platforms and Julia versions:

| Platform | Julia Version | Architecture | GPU Support |
|----------|---------------|--------------|-------------|
| ubuntu-latest | 1 | x64 | No |
| macOS-latest | 1 | x64 | No |
| windows-latest | 1 | x64 | Disabled |

### Conditional Testing System

Tests are triggered based on file changes and special labels:

```mermaid
graph LR
    subgraph "Trigger Conditions"
        FileChange["File Changes<br/>tj-actions/changed-files"]
        IntegrationLabel["Integration Test<br/>Pull Request Label"]
    end
    
    subgraph "File Watch Patterns"
        BaseFiles["src/ReinforcementLearningBase/**"]
        CoreFiles["src/ReinforcementLearningCore/**<br/>src/ReinforcementLearningBase/**"]
        EnvFiles["src/ReinforcementLearningEnvironments/**<br/>+ dependencies"]
        FarmFiles["src/ReinforcementLearningFarm/**<br/>+ dependencies"]
    end
    
    subgraph "Test Execution"
        RunBase["test-RLBase"]
        RunCore["test-RLCore"]
        RunEnvs["test-RLEnvs"]
        RunFarm["test-RLFarm"]
    end
    
    FileChange --> BaseFiles
    FileChange --> CoreFiles
    FileChange --> EnvFiles
    FileChange --> FarmFiles
    
    BaseFiles --> RunBase
    CoreFiles --> RunCore
    EnvFiles --> RunEnvs
    FarmFiles --> RunFarm
    
    IntegrationLabel --> RunBase
    IntegrationLabel --> RunCore
    IntegrationLabel --> RunEnvs
    IntegrationLabel --> RunFarm
```

Sources: [.github/workflows/ci.yml:42-50](), [.github/workflows/ci.yml:83-91](), [.github/workflows/ci.yml:176-186](), [.github/workflows/ci.yml:129-138]()

## Package-Specific Test Configuration

Each package in the ReinforcementLearning.jl ecosystem has its own test configuration and dependencies.

### ReinforcementLearningBase Tests

The base package includes fundamental testing utilities and POMDP integration tests:

```julia
# Test dependencies from Project.toml
[extras]
POMDPTools = "7588e00f-9cae-40de-98dc-e0c70c48cdd7"
POMDPs = "a93abf59-7444-517b-a68a-c42f96afdd7d"
Test = "8dfed614-e22c-5e08-85e1-65c5234f0b40"

[targets]
test = ["Test", "POMDPs", "POMDPTools"]
```

### ReinforcementLearningFarm Tests

The Farm package includes specialized GPU testing configurations:

```julia
# GPU backend selection logic
if Sys.isapple()
    flux_uuid = UUID("587475ba-b771-5e3f-ad9e-33799f191a9c")
    set_preferences!(flux_uuid, "gpu_backend" => "Metal")
    using Metal
else
    using CUDA, cuDNN
    CUDA.allowscalar(false)
end
```

Sources: [src/ReinforcementLearningBase/Project.toml:24-30](), [src/ReinforcementLearningFarm/test/runtests.jl:4-12](), [src/ReinforcementLearningFarm/Project.toml:22-31]()

## GPU Testing Infrastructure

The testing framework includes comprehensive GPU support for both NVIDIA and Apple Silicon platforms.

### Buildkite GPU Pipeline

The Buildkite pipeline provides dedicated GPU testing infrastructure:

```mermaid
graph TD
    subgraph "GPU Test Environment"
        BuildkiteAgent["Buildkite Agent<br/>queue: juliagpu"]
        CUDASupport["CUDA Support<br/>cuda: *"]
    end
    
    subgraph "GPU Test Jobs"
        CoreGPU["RLCore GPU Tests<br/>timeout: 60min"]
        FarmGPU["RLFarm GPU Tests<br/>timeout: 60min"]
    end
    
    subgraph "Package Setup"
        DevPkgs["Package Development<br/>Pkg.develop()"]
        TestExec["Test Execution<br/>Pkg.test()"]
    end
    
    BuildkiteAgent --> CoreGPU
    BuildkiteAgent --> FarmGPU
    CUDASupport --> CoreGPU
    CUDASupport --> FarmGPU
    
    CoreGPU --> DevPkgs
    FarmGPU --> DevPkgs
    DevPkgs --> TestExec
```

### Platform-Specific GPU Configuration

The test suite automatically configures appropriate GPU backends:

| Platform | GPU Backend | Configuration |
|----------|-------------|---------------|
| macOS | Metal.jl | `set_preferences!(flux_uuid, "gpu_backend" => "Metal")` |
| Linux/Windows | CUDA.jl | `CUDA.allowscalar(false)` |

Sources: [.buildkite/pipeline.yml:24-27](), [.buildkite/pipeline.yml:52-58](), [src/ReinforcementLearningFarm/test/runtests.jl:4-12]()

## Test Execution Process

The testing framework follows a standardized execution pattern across all packages:

### Package Development Setup

Each test job performs the following setup sequence:

```julia
# Standard package development setup
Pkg.develop(path="src/ReinforcementLearningBase")
Pkg.develop(path="src/ReinforcementLearningCore")
Pkg.develop(path="src/ReinforcementLearningEnvironments")
Pkg.develop(path=".") # Meta-package
Pkg.develop(path="src/ReinforcementLearningFarm")
```

### Test Structure Example

The Farm package demonstrates the standard test organization:

```julia
@testset "ReinforcementLearningFarm.jl" begin
    include("algorithms/algorithms.jl")
    include("hooks/hooks.jl")
end
```

### Coverage Collection

Coverage data is collected and reported using the `julia-processcoverage` action:

```yaml
- uses: julia-actions/julia-processcoverage@v1
  with:
    directories: src/ReinforcementLearningFarm/src
- uses: codecov/codecov-action@v3
```

Sources: [.github/workflows/ci.yml:94-99](), [src/ReinforcementLearningFarm/test/runtests.jl:18-21](), [.github/workflows/ci.yml:148-151]()

## Test Utilities and Hooks

The framework includes specialized testing utilities for reinforcement learning components.

### Hook Testing Example

The `TotalRewardPerLastNEpisodes` hook demonstrates testable RL components:

```julia
struct TotalRewardPerLastNEpisodes{B} <: AbstractHook where {B<:CircularArrayBuffer}
    rewards::B
    
    function TotalRewardPerLastNEpisodes(; max_episodes = 100)
        buffer = CircularVectorBuffer{Float64}(max_episodes)
        new{typeof(buffer)}(buffer)
    end
end
```

### Testing Interface Integration

Hooks implement the standard `push!` interface for different experiment stages:

- `PreEpisodeStage`: Initialize episode tracking
- `PostActStage`: Accumulate rewards  
- `PostEpisodeStage`: Finalize episode data

Sources: [src/ReinforcementLearningFarm/src/hooks/total_reward_per_last_n_episodes.jl:11-18](), [src/ReinforcementLearningFarm/src/hooks/total_reward_per_last_n_episodes.jl:32-37]()

## Running Tests Locally

To run tests locally, follow the same pattern used in the CI pipeline:

### Single Package Testing

```bash
# Test a specific package
julia -e '
    using Pkg;
    Pkg.develop(path="src/ReinforcementLearningBase")
    Pkg.test("ReinforcementLearningBase", coverage=true)'
```

### Full Integration Testing

```bash
# Test with all dependencies
julia -e '
    using Pkg;
    Pkg.develop(path="src/ReinforcementLearningBase")
    Pkg.develop(path="src/ReinforcementLearningCore")
    Pkg.develop(path="src/ReinforcementLearningEnvironments")
    Pkg.develop(path=".")
    Pkg.develop(path="src/ReinforcementLearningFarm")
    Pkg.test("ReinforcementLearningCore", coverage=true)'
```

### GPU Testing Setup

For local GPU testing, ensure proper backend configuration:

```julia
# For Apple Silicon
using Preferences, UUIDs
flux_uuid = UUID("587475ba-b771-5e3f-ad9e-33799f191a9c")
set_preferences!(flux_uuid, "gpu_backend" => "Metal")

# For NVIDIA GPUs
using CUDA
CUDA.allowscalar(false)
```

Sources: [.github/workflows/ci.yml:51-54](), [.github/workflows/ci.yml:94-100](), [src/ReinforcementLearningFarm/test/runtests.jl:4-12]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Project.toml](docs/Project.toml)
- [docs/homepage/Project.toml](docs/homepage/Project.toml)
- [docs/homepage/_layout/foot.html](docs/homepage/_layout/foot.html)
- [docs/homepage/_layout/nav.html](docs/homepage/_layout/nav.html)
- [docs/make.jl](docs/make.jl)

</details>



This document covers the documentation infrastructure for ReinforcementLearning.jl, including the build process, tools, and organization of both the main documentation and project homepage. The documentation system uses a dual approach with Documenter.jl for API documentation and Franklin.jl for the project homepage.

For information about the testing framework, see [Testing Framework](#7.1). For development setup and contribution guidelines, see [Development Setup](#7.3).

## Overview

The ReinforcementLearning.jl documentation system consists of two complementary components that serve different purposes and audiences:

| Component | Tool | Purpose | Location |
|-----------|------|---------|----------|
| Main Documentation | Documenter.jl | API docs, tutorials, guides | `/docs/` |
| Project Homepage | Franklin.jl | Landing page, overview | `/docs/homepage/` |

```mermaid
graph TB
    subgraph "Documentation System Architecture"
        BuildScript["docs/make.jl"]
        DocProject["docs/Project.toml"]
        HomepageProject["docs/homepage/Project.toml"]
        
        subgraph "Main Documentation (Documenter.jl)"
            MakeDocsFunc["makedocs()"]
            IndexMD["docs/src/index.md"]
            TutorialMD["docs/src/tutorial.md"]
            GuidesMD["docs/src/guides/*.md"]
            ManualMD["docs/src/rlbase.md, rlcore.md, rlenvs.md"]
            Assets["docs/src/assets/"]
        end
        
        subgraph "Homepage (Franklin.jl)"
            NavHTML["_layout/nav.html"]
            FootHTML["_layout/foot.html"]
            HomepageContent["homepage content files"]
        end
        
        subgraph "Generated Output"
            DocSite["Documentation Site"]
            Homepage["Project Homepage"]
        end
    end
    
    BuildScript --> MakeDocsFunc
    DocProject --> MakeDocsFunc
    HomepageProject --> Homepage
    
    MakeDocsFunc --> IndexMD
    MakeDocsFunc --> TutorialMD
    MakeDocsFunc --> GuidesMD
    MakeDocsFunc --> ManualMD
    MakeDocsFunc --> Assets
    
    NavHTML --> Homepage
    FootHTML --> Homepage
    HomepageContent --> Homepage
    
    MakeDocsFunc --> DocSite
```

Sources: [docs/make.jl:1-52](), [docs/Project.toml:1-29](), [docs/homepage/Project.toml:1-11]()

## Main Documentation System

The primary documentation is built using Documenter.jl and configured through the `makedocs()` function in the build script.

### Documentation Modules

The documentation system includes multiple ReinforcementLearning.jl packages to provide comprehensive API coverage:

```mermaid
graph LR
    subgraph "makedocs() Configuration"
        ModulesArray["modules = []"]
        RLModule["ReinforcementLearning"]
        RLBaseModule["ReinforcementLearningBase"]
        RLCoreModule["ReinforcementLearningCore"] 
        RLEnvsModule["ReinforcementLearningEnvironments"]
    end
    
    ModulesArray --> RLModule
    ModulesArray --> RLBaseModule
    ModulesArray --> RLCoreModule
    ModulesArray --> RLEnvsModule
```

Sources: [docs/make.jl:21-26]()

### Content Processing

The build system performs automated content processing to prepare documentation files:

```mermaid
flowchart TD
    ReadmeFile["README.md"]
    IndexFile["docs/src/index.md"]
    
    ProcessingStep["String replacement processing"]
    RawHTMLReplace["Replace '<!-- ```@raw html -->' with '```@raw html'"]
    CommentReplace["Replace '<!-- ``` -->' with '```'"]
    
    ReadmeFile --> ProcessingStep
    ProcessingStep --> RawHTMLReplace
    RawHTMLReplace --> CommentReplace
    CommentReplace --> IndexFile
```

This automated processing converts the repository README into the documentation homepage, handling HTML comment syntax for proper rendering.

Sources: [docs/make.jl:6-13]()

### Page Structure

The documentation follows a hierarchical structure defined in the `pages` configuration:

| Section | Purpose | Files |
|---------|---------|-------|
| Home | Main landing page | `index.md` |
| Tutorial | Getting started guide | `tutorial.md` |
| Guides | How-to documentation | Custom environments, algorithms, hooks, episodic vs non-episodic |
| FAQ | Frequently asked questions | `FAQ.md` |
| Tips for Developers | Development guidance | `tips.md` |
| Manual | API reference | `rlbase.md`, `rlcore.md`, `rlenvs.md` |

Sources: [docs/make.jl:33-49]()

### HTML Output Configuration

The documentation uses Documenter.HTML format with specific configurations:

```mermaid
graph TB
    HTMLFormat["Documenter.HTML()"]
    PrettyURLs["prettyurls = true"]
    AssetsConfig["assets = assets"]
    
    subgraph "Assets Array"
        Favicon["assets/favicon.ico"]
        CustomCSS["assets/custom.css"]
    end
    
    HTMLFormat --> PrettyURLs
    HTMLFormat --> AssetsConfig
    AssetsConfig --> Favicon
    AssetsConfig --> CustomCSS
```

Sources: [docs/make.jl:15-18](), [docs/make.jl:27-30]()

## Homepage System

The project homepage uses Franklin.jl, a static site generator, with custom HTML templates and styling.

### Franklin.jl Configuration

The homepage has its own dependency management and build system:

```mermaid
graph TB
    subgraph "Homepage Dependencies"
        FranklinPkg["Franklin.jl"]
        NodeJSPkg["NodeJS.jl"]
        RLPackages["RL packages"]
        OtherDeps["Flux, Plots, Random"]
    end
    
    subgraph "Template System"
        NavTemplate["_layout/nav.html"]
        FootTemplate["_layout/foot.html"]
        BootstrapNav["Bootstrap navbar"]
        CustomStyling["Gradient background styling"]
    end
    
    FranklinPkg --> NavTemplate
    FranklinPkg --> FootTemplate
    NavTemplate --> BootstrapNav
    NavTemplate --> CustomStyling
```

Sources: [docs/homepage/Project.toml:1-11](), [docs/homepage/_layout/nav.html:1-36]()

### Navigation Structure

The homepage navigation provides links to key resources:

| Navigation Item | Target | Purpose |
|-----------------|--------|---------|
| JuliaReinforcementLearning | `/` | Homepage |
| Doc | `/docs/` | Main documentation |
| Github | External | Source code repository |

The navigation uses Bootstrap components with custom gradient styling for visual appeal.

Sources: [docs/homepage/_layout/nav.html:10-34]()

### Footer Attribution

The footer provides comprehensive attribution and licensing information:

```mermaid
graph LR
    subgraph "Attribution Chain"
        Franklin["Franklin.jl"]
        DistillTemplate["DistillTemplate"]
        Documenter["Documenter.jl"]
        ApacheLicense["Apache License 2.0"]
        MITLicense["MIT License"]
    end
    
    subgraph "Contributors"
        JohanniBrea["Johanni Brea (creator)"]
        JunTian["Jun Tian (co-maintainer)"]
        AllContributors["All contributors"]
    end
    
    Franklin --> DistillTemplate
    DistillTemplate --> ApacheLicense
    Franklin --> MITLicense
    Documenter --> MITLicense
```

Sources: [docs/homepage/_layout/foot.html:16-33]()

## Build Process and Dependencies

### Documentation Dependencies

The documentation build process requires numerous packages for different functionalities:

| Category | Packages | Purpose |
|----------|----------|---------|
| Core Documentation | Documenter.jl, DemoCards.jl | Documentation generation |
| RL Framework | ReinforcementLearning packages | API documentation source |
| External Integrations | ArcadeLearningEnvironment, OpenSpiel | Environment documentation |
| Deep Learning | Flux.jl, CUDA.jl | Neural network examples |
| Visualization | Plots.jl, PyPlot.jl, TensorBoardLogger.jl | Plotting and logging |
| Utilities | JLD2.jl, Literate.jl, Markdown.jl | Data handling and processing |

Sources: [docs/Project.toml:1-29]()

### Link Checking

The build system includes optional link validation:

```julia
linkcheck = !("skiplinks" in ARGS)
```

This allows skipping link checking during development by passing the `skiplinks` argument to the build process.

Sources: [docs/make.jl:32]()

## Integration with Repository Structure

The documentation system integrates seamlessly with the repository structure and development workflow:

```mermaid
flowchart TD
    subgraph "Repository Structure"
        RootREADME["README.md"]
        DocsDir["docs/"]
        HomepageDir["docs/homepage/"]
        SrcDirs["Package source directories"]
    end
    
    subgraph "Build Outputs"
        DocSite["Main Documentation Site"]
        HomepageSite["Project Homepage"]
    end
    
    subgraph "CI/CD Integration"
        GithubActions["GitHub Actions"]
        AutoDeploy["Automated deployment"]
    end
    
    RootREADME --> DocSite
    DocsDir --> DocSite
    HomepageDir --> HomepageSite
    SrcDirs --> DocSite
    
    DocSite --> GithubActions
    HomepageSite --> GithubActions
    GithubActions --> AutoDeploy
```

The documentation system automatically pulls content from the main README and package source code, ensuring consistency between the repository and documentation sites.

Sources: [docs/make.jl:6-13](), [docs/make.jl:21-26]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cspell/cspell.json](.cspell/cspell.json)
- [.gitignore](.gitignore)

</details>



This page covers the development environment setup for contributing to ReinforcementLearning.jl, including repository structure, dependency management, development tools, and contribution workflow. For information about testing custom environments and policies, see [Testing Framework](#7.1). For documentation building and organization details, see [Documentation System](#7.2).

## Repository Structure and Package Organization

ReinforcementLearning.jl follows a meta-package architecture where multiple related packages are organized within a single repository. Understanding this structure is essential for development.

### Meta-Package Architecture

```mermaid
graph TD
    subgraph "Repository Root"
        MetaProject["ReinforcementLearning.jl<br/>Meta Package"]
        
        subgraph "Core Packages"
            RLBase["src/ReinforcementLearningBase/<br/>Project.toml + src/"]
            RLCore["src/ReinforcementLearningCore/<br/>Project.toml + src/"]
            RLEnvs["src/ReinforcementLearningEnvironments/<br/>Project.toml + src/"]
        end
        
        subgraph "Extended Packages"
            RLZoo["src/ReinforcementLearningZoo/<br/>Project.toml + src/"]
            RLFarm["src/ReinforcementLearningFarm/<br/>Project.toml + src/"]
            RLExperiments["src/ReinforcementLearningExperiments/<br/>Project.toml + src/"]
            RLDatasets["src/ReinforcementLearningDatasets/<br/>Project.toml + src/"]
        end
        
        subgraph "Development Infrastructure"
            RootProject["Project.toml<br/>Meta Package Definition"]
            GitIgnore[".gitignore<br/>Ignore Patterns"]
            SpellCheck[".cspell/cspell.json<br/>Spell Check Config"]
            DocsConfig["docs/<br/>Documentation Build"]
        end
    end
    
    MetaProject --> RLBase
    MetaProject --> RLCore
    MetaProject --> RLEnvs
    MetaProject --> RLZoo
    MetaProject --> RLFarm
    MetaProject --> RLExperiments
    MetaProject --> RLDatasets
    
    RootProject --> MetaProject
    GitIgnore --> MetaProject
    SpellCheck --> MetaProject
    DocsConfig --> MetaProject
```

**Sources:** [.gitignore:24-35](), [.cspell/cspell.json:1-211]()

### Development File Structure

```mermaid
graph LR
    subgraph "Development Files"
        ProjectToml["Project.toml<br/>Package Definition"]
        ManifestToml["Manifest.toml<br/>Dependency Lock<br/>(Ignored)"]
        LocalPrefs["LocalPreferences.toml<br/>Local Settings<br/>(Ignored)"]
        
        subgraph "Build Artifacts (Ignored)"
            Coverage["*.jl.cov<br/>Coverage Files"]
            Memory["*.jl.mem<br/>Memory Tracking"]
            BuildLog["build.log<br/>Build Output"]
            Checkpoints["checkpoints/<br/>Training State"]
        end
        
        subgraph "Documentation (Ignored)"
            DocsBuild["docs/build/<br/>Generated Docs"]
            IndexMd["docs/src/index.md<br/>Generated Index"]
            Homepage["docs/homepage/__site<br/>Homepage Build"]
            Experiments["docs/experiments<br/>Generated Examples"]
        end
        
        subgraph "IDE Support"
            VSCode[".vscode/*<br/>VS Code Settings<br/>(Ignored)"]
            VimSession["Session.vim<br/>Vim Sessions<br/>(Ignored)"]
            Tags["tags<br/>Editor Tags<br/>(Ignored)"]
        end
    end
```

**Sources:** [.gitignore:8-14](), [.gitignore:23-29](), [.gitignore:30-36](), [.gitignore:37-63]()

## Environment Setup and Dependency Management

### Julia Environment Configuration

The project uses Julia's built-in package manager `Pkg` for dependency management with a multi-package development setup.

| Component | Purpose | File Location |
|-----------|---------|---------------|
| `Project.toml` | Package metadata and dependencies | Root and each `src/*/` directory |
| `Manifest.toml` | Exact dependency versions (ignored) | Generated automatically |
| `LocalPreferences.toml` | Local configuration (ignored) | Generated for local settings |

### Package Development Workflow

```mermaid
graph TD
    subgraph "Development Environment Setup"
        JuliaInstall["Julia Installation<br/>1.6+ Required"]
        
        subgraph "Repository Setup"
            GitClone["git clone<br/>ReinforcementLearning.jl"]
            PkgDev["pkg> dev .<br/>Development Mode"]
            SubPkgDev["pkg> dev src/Package<br/>Individual Package Dev"]
        end
        
        subgraph "Dependency Resolution"
            PkgInstantiate["pkg> instantiate<br/>Install Dependencies"]
            ManifestGen["Manifest.toml<br/>Generated Automatically"]
            DepCache["~/.julia/packages/<br/>Package Cache"]
        end
        
        subgraph "Development Tools"
            Coverage["pkg> test --coverage<br/>Code Coverage"]
            Allocation["julia --track-allocation<br/>Memory Profiling"]
            SpellCheck["cspell **/*.md **/*.jl<br/>Spell Checking"]
        end
    end
    
    JuliaInstall --> GitClone
    GitClone --> PkgDev
    PkgDev --> PkgInstantiate
    PkgInstantiate --> ManifestGen
    ManifestGen --> DepCache
    
    PkgDev --> SubPkgDev
    PkgInstantiate --> Coverage
    PkgInstantiate --> Allocation
    PkgInstantiate --> SpellCheck
```

**Sources:** [.gitignore:30-36](), [.gitignore:8-14](), [.cspell/cspell.json:1-5]()

## Development Tools and Quality Assurance

### Spell Checking Configuration

The project uses `cspell` for consistent spelling across documentation and code comments.

| Configuration | Value | Purpose |
|---------------|-------|---------|
| Language | `"en"` | English spell checking |
| Min Word Length | `5` | Ignore short words |
| Compound Words | `true` | Allow compound words |
| Custom Dictionary | `julia_words.txt` | Julia-specific terms |

**Custom Word Categories in Spell Check:**

```mermaid
graph LR
    subgraph "Custom Dictionary Categories"
        Algorithms["Algorithm Names<br/>QRDQN, MADDPG, SARSA"]
        People["Author Names<br/>Barto, Sutton, Todorov"]
        Technical["Technical Terms<br/>approximator, tensorflow"]
        Julia["Julia Ecosystem<br/>pyplot, flux, pycall"]
        RL["RL Domain<br/>POMDP, isterminal, probs"]
        Environments["Environment Names<br/>atari, mujoco, hanabi"]
    end
    
    subgraph "Ignore Patterns"
        Citations["Citation Syntax<br/>\\dcite{.*}"]
        CodeBlocks["Markdown Code<br/>```...```"]
        InlineCode["Inline Code<br/>`...`"]
        LiquidSyntax["Liquid Tags<br/>{%...%}"]
    end
```

**Sources:** [.cspell/cspell.json:4-187](), [.cspell/cspell.json:203-210]()

### Build and Testing Infrastructure

```mermaid
graph TD
    subgraph "Development Workflow"
        LocalDev["Local Development"]
        
        subgraph "Quality Checks"
            SpellCheck["cspell<br/>Spell Checking"]
            JuliaTest["pkg> test<br/>Unit Tests"]
            Coverage["Code Coverage<br/>*.jl.cov files"]
            MemoryProfile["Memory Profiling<br/>*.jl.mem files"]
        end
        
        subgraph "Build Products (Ignored)"
            BuildLogs["build.log<br/>Build Output"]
            Deps["deps/<br/>Binary Dependencies"]
            Checkpoints["checkpoints/<br/>Training State"]
            TBLogs["tensorboard_logs/<br/>Training Metrics"]
        end
        
        subgraph "Documentation Build"
            Documenter["Documenter.jl<br/>API Documentation"]
            Franklin["Franklin.jl<br/>Homepage"]
            ExperimentDocs["Generated Examples<br/>docs/experiments/"]
        end
    end
    
    LocalDev --> SpellCheck
    LocalDev --> JuliaTest
    JuliaTest --> Coverage
    JuliaTest --> MemoryProfile
    LocalDev --> Documenter
    LocalDev --> Franklin
    
    JuliaTest --> BuildLogs
    LocalDev --> Checkpoints
    LocalDev --> TBLogs
    Documenter --> ExperimentDocs
```

**Sources:** [.gitignore:8-14](), [.gitignore:23-29](), [.gitignore:40-44]()

### IDE and Editor Support

The project provides support for multiple development environments:

| Tool | Configuration | Ignored Files |
|------|---------------|---------------|
| VS Code | `.vscode/*` settings | Yes |
| Vim | `Session.vim`, `Sessionx.vim` | Yes |
| Universal | `tags` files for code navigation | Yes |
| Swap files | Various editor temporary files | Yes |

**Sources:** [.gitignore:37-63]()

## Contributing Workflow and Best Practices

### Git Workflow

```mermaid
graph LR
    subgraph "Repository Management"
        Fork["Fork Repository"]
        Clone["git clone<br/>your-fork"]
        
        subgraph "Development Branch"
            Feature["feature/your-change"]
            Commit["git commit<br/>Atomic Changes"]
            Push["git push origin<br/>feature/your-change"]
        end
        
        subgraph "Quality Gates"
            LocalTest["Local Testing<br/>pkg> test"]
            SpellCheck["Spell Check<br/>cspell check"]
            CoverageCheck["Coverage Report<br/>--coverage flag"]
        end
        
        subgraph "Integration"
            PR["Pull Request"]
            CI["CI Pipeline"]
            Review["Code Review"]
            Merge["Merge to main"]
        end
    end
    
    Fork --> Clone
    Clone --> Feature
    Feature --> Commit
    Commit --> LocalTest
    LocalTest --> SpellCheck
    SpellCheck --> CoverageCheck
    CoverageCheck --> Push
    Push --> PR
    PR --> CI
    CI --> Review
    Review --> Merge
```

### Ignored Files and Clean Development

The `.gitignore` configuration ensures clean repository state by excluding:

| Category | Files | Reason |
|----------|-------|--------|
| Build Artifacts | `*.jl.cov`, `*.jl.mem`, `build.log` | Generated during development |
| Package State | `Manifest.toml`, `LocalPreferences.toml` | Machine-specific |
| Documentation | `docs/build/`, generated markdown | Build products |
| IDE Files | `.vscode/*`, `Session.vim`, `tags` | Personal preferences |
| Dependencies | `deps/`, `node_modules/` | Downloaded/built externally |

**Sources:** [.gitignore:1-65]()

This development setup ensures consistent, reproducible development environments while maintaining clean version control and supporting multiple development workflows within the ReinforcementLearning.jl ecosystem.